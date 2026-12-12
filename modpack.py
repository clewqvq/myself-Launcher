import hashlib
import json
import logging
import os
import re
import shutil
import stat
import threading
import time
import uuid
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import PurePosixPath
from pathlib import Path

import webview

from core import (
    DownloadCancelled,
    _DOWNLOAD_CANCEL,
    _download_urls,
    redact,
)


MAX_MODPACK_BYTES = 512 * 1024 * 1024
SUPPORTED_MODPACK_LOADERS = {
    "vanilla",
    "fabric",
    "forge",
    "neoforge",
}
MODPACK_LOADER_KEYS = {
    "fabric-loader": "fabric",
    "forge": "forge",
    "neoforge": "neoforge",
    "quilt-loader": "quilt",
}
_MODPACK_STATE_LOCK = threading.Lock()


class ModpackError(RuntimeError):
    pass


class _ModpackImportState:
    def __init__(self):
        self._lock = threading.Lock()
        self.phase = "idle"
        self.progress = 0
        self.message = ""
        self.error = ""
        self.result = None
        self.running = False
        self.cancelled = False

    def begin(self, message):
        with self._lock:
            self.phase = "inspecting"
            self.progress = 1
            self.message = message
            self.error = ""
            self.result = None
            self.running = True
            self.cancelled = False

    def update(self, phase, progress, message):
        with self._lock:
            self.phase = phase
            self.progress = max(0, min(99, int(progress)))
            self.message = message

    def finish(self, result, message):
        with self._lock:
            self.phase = "completed"
            self.progress = 100
            self.message = message
            self.error = ""
            self.result = result
            self.cancelled = False

    def fail(self, error):
        with self._lock:
            self.phase = "failed"
            self.progress = 0
            self.message = "整合包导入失败"
            self.error = str(error)
            self.result = None
            self.cancelled = False

    def cancel(self):
        with self._lock:
            if not self.running:
                return
            self.phase = "cancelled"
            self.progress = 0
            self.message = "已取消"
            self.error = ""
            self.result = None
            self.cancelled = True

    def stop(self):
        with self._lock:
            self.running = False

    def snapshot(self):
        with self._lock:
            return {
                "phase": self.phase,
                "progress": self.progress,
                "message": self.message,
                "error": self.error,
                "result": self.result,
                "running": self.running,
                "cancelled": self.cancelled,
            }


class ModpackMixin:
    def start_modpack_import(self, path, options=None):
        state = self._modpack_state()
        if state.snapshot()["running"]:
            return {"ok": False, "message": "已有整合包导入任务"}
        if self.download_state.snapshot()["running"]:
            return {"ok": False, "message": "已有下载任务正在进行"}

        report = self.inspect_modpack(path)
        if not report.get("ok") or not report.get("can_import"):
            message = "；".join(report.get("warnings") or [])
            return {
                "ok": False,
                "message": message or "当前整合包无法导入",
            }

        _DOWNLOAD_CANCEL.clear()
        state.begin("正在准备导入")
        thread = threading.Thread(
            target=self._modpack_import_worker,
            args=(str(path), report, options or {}),
            daemon=True,
        )
        thread.start()
        return {"ok": True, "message": "已开始导入"}

    def get_modpack_import_status(self):
        return self._modpack_state().snapshot()

    def cancel_modpack_import(self):
        state = self._modpack_state()
        if not state.snapshot()["running"]:
            return {"ok": False, "message": "没有进行中的整合包导入"}
        _DOWNLOAD_CANCEL.set()
        state.cancel()
        return {"ok": True, "message": "已取消"}

    def _modpack_state(self):
        state = getattr(self, "_modpack_import_state", None)
        if state is not None:
            return state
        with _MODPACK_STATE_LOCK:
            state = getattr(self, "_modpack_import_state", None)
            if state is None:
                state = _ModpackImportState()
                self._modpack_import_state = state
        return state

    def _modpack_import_worker(self, path, report, options):
        state = self._modpack_state()
        temp_root = (
            self.config_path.parent
            / "cache"
            / "modpack_tmp"
            / uuid.uuid4().hex
        )
        build_root = temp_root / "build"
        target_root = self._modpack_game_root_readonly()
        target_id = str(report["version_id"])
        target_folder = target_root / "versions" / target_id
        backup_folder = None

        try:
            state.update("inspecting", 3, "正在复核整合包")
            fresh = self.inspect_modpack(path)
            if not fresh.get("ok") or not fresh.get("can_import"):
                raise ModpackError(
                    "；".join(fresh.get("warnings") or [])
                    or "整合包复核失败"
                )
            report = fresh
            target_id = str(report["version_id"])
            target_folder = target_root / "versions" / target_id

            build_root.mkdir(parents=True, exist_ok=True)
            state.update("preparing", 6, "正在创建版本文件")
            self._modpack_create_version(report, build_root)

            if report["format"] == "mrpack":
                self._modpack_download_mrpack(
                    Path(path),
                    report,
                    build_root,
                    state,
                )
            else:
                self._modpack_download_curseforge(
                    report,
                    build_root,
                    state,
                )

            self._modpack_check_cancel()
            state.update("overrides", 90, "正在应用整合包覆盖文件")
            self._modpack_extract_overrides(
                Path(path),
                report,
                build_root,
            )
            self._modpack_check_cancel()
            self._modpack_validate_build_size(build_root)

            target_folder.parent.mkdir(parents=True, exist_ok=True)
            if target_folder.exists():
                backup_root = (
                    self.config_path.parent
                    / "cache"
                    / "modpack_backups"
                )
                backup_root.mkdir(parents=True, exist_ok=True)
                backup_folder = backup_root / (
                    f"{target_id}.backup-"
                    f"{time.strftime('%Y%m%d-%H%M%S')}"
                )
                if backup_folder.exists():
                    backup_folder = backup_root / (
                        f"{backup_folder.name}-{uuid.uuid4().hex[:6]}"
                    )
                state.update("backup", 93, "正在备份同名版本")
                shutil.move(str(target_folder), str(backup_folder))

            state.update(
                "finalizing",
                96,
                "正在复制整合包到游戏目录",
            )
            try:
                shutil.move(str(build_root), str(target_folder))
                self._modpack_invalidate_version_cache(target_root)
                info = self._build_import_info(
                    target_root,
                    version_id=target_id,
                )
                if not info:
                    raise ModpackError("导入后无法识别新版本")
                data = self._read_config()
                existing = self._find_imported_entry(data, target_root)
                info = self._prepare_folder_entry(
                    info,
                    existing,
                    selected_version_id=target_id,
                )
                self._upsert_imported(info)
                self.imported_info = info
            except Exception:
                if target_folder.exists():
                    shutil.rmtree(target_folder, ignore_errors=True)
                if backup_folder and backup_folder.exists():
                    shutil.move(str(backup_folder), str(target_folder))
                raise

            result = {
                "version_id": target_id,
                "display_name": info.get("display_name") or target_id,
                "version_folder": str(target_folder),
                "game_root": str(target_root),
                "backup_path": str(backup_folder) if backup_folder else "",
            }
            state.finish(result, f"{target_id} 导入完成")
        except DownloadCancelled:
            state.cancel()
        except Exception as exc:
            try:
                logging.getLogger("launcher.task.download").error(
                    "整合包导入失败：%s",
                    redact(f"{path}\n{exc}"),
                )
            except Exception:
                pass
            state.fail(exc)
        finally:
            try:
                if temp_root.exists():
                    shutil.rmtree(temp_root, ignore_errors=True)
            except Exception:
                pass
            state.stop()

    def _modpack_create_version(self, report, build_root):
        source_json = Path(report["local_version_json"])
        source_jar = Path(report["local_version_jar"])
        if not source_json.is_file() or not source_jar.is_file():
            raise ModpackError("本地加载器版本文件不存在")

        version_data = json.loads(source_json.read_text(encoding="utf-8"))
        target_id = str(report["version_id"])
        version_data["id"] = target_id
        version_data["clientVersion"] = str(report["mc_version"])
        version_data["modpackName"] = str(report["name"])
        (build_root / f"{target_id}.json").write_text(
            json.dumps(version_data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        shutil.copy2(source_jar, build_root / f"{target_id}.jar")

    def _modpack_download_mrpack(
        self,
        path,
        report,
        build_root,
        state,
    ):
        files = [
            item
            for item in report.get("files") or []
            if item.get("path")
            and item.get("downloads")
            and item.get("sha1")
        ]
        total = max(len(files), 1)

        def download(item):
            self._modpack_check_cancel()
            relative = self._modpack_safe_path(item["path"])
            if relative is None:
                raise ModpackError(f"下载路径不安全：{item['path']}")
            target = build_root / relative
            if (
                relative.parent == PurePosixPath(".")
                and relative.name in (
                    f"{report['version_id']}.json",
                    f"{report['version_id']}.jar",
                )
            ):
                raise ModpackError("整合包文件不能覆盖版本配置")
            _download_urls(
                item["downloads"],
                target,
                item["sha1"],
            )
            digest = hashlib.sha1(target.read_bytes()).hexdigest()
            if digest.lower() != str(item["sha1"]).lower():
                raise ModpackError(f"SHA1 校验失败：{relative}")
            return relative.as_posix()

        if not files:
            return

        with ThreadPoolExecutor(max_workers=min(6, len(files))) as executor:
            futures = {
                executor.submit(download, item): item for item in files
            }
            for index, future in enumerate(as_completed(futures), 1):
                self._modpack_check_cancel()
                future.result()
                state.update(
                    "downloading",
                    10 + round(index / total * 75),
                    f"正在下载整合包文件 {index}/{total}",
                )

    def _modpack_download_curseforge(self, report, build_root, state):
        files = [
            item
            for item in report.get("files") or []
            if item.get("project_id") and item.get("file_id")
        ]
        total = max(len(files), 1)
        loader = report["loaders"][0] if report.get("loaders") else ""
        if loader == "vanilla":
            loader = ""

        for index, item in enumerate(files, 1):
            self._modpack_check_cancel()
            file_info = self._content_file_curseforge(
                "mods",
                item["project_id"],
                report["mc_version"],
                loader,
                item["file_id"],
            )
            url = self._modpack_http_url(file_info.get("url"))
            if not url:
                raise ModpackError(
                    f"CurseForge 文件 {item['file_id']} 无下载地址"
                )
            sha1 = str(file_info.get("sha1") or "")
            if not sha1:
                raise ModpackError(
                    f"CurseForge 文件 {item['file_id']} 缺少 SHA1"
                )
            file_name = Path(
                str(file_info.get("file_name") or "")
            ).name or f"{item['project_id']}-{item['file_id']}.jar"
            target = build_root / "mods" / file_name
            if target.exists():
                target = target.with_name(
                    f"{target.stem}-{item['file_id']}{target.suffix}"
                )
            _download_urls(
                (url,),
                target,
                sha1,
            )
            state.update(
                "downloading",
                10 + round(index / total * 75),
                f"正在下载 CurseForge 文件 {index}/{total}",
            )

    def _modpack_extract_overrides(self, path, report, build_root):
        with zipfile.ZipFile(path) as archive:
            entries, _ = self._modpack_safe_entries(archive)
            prefix = str(report.get("overrides_dir") or "overrides").strip("/")
            prefix = f"{prefix}/"
            reserved = {
                f"{report['version_id']}.json",
                f"{report['version_id']}.jar",
            }

            for name, item in entries.items():
                if not name.startswith(prefix):
                    continue
                relative_name = name[len(prefix):]
                relative = self._modpack_safe_path(relative_name)
                if relative is None:
                    raise ModpackError(
                        f"overrides 路径不安全：{relative_name}"
                    )
                if relative.as_posix() in reserved:
                    raise ModpackError("overrides 不能覆盖版本配置")
                self._modpack_check_cancel()
                target = build_root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(item))

    def _modpack_invalidate_version_cache(self, game_root):
        keys = {
            os.path.normcase(os.path.abspath(game_root)),
            os.path.normcase(os.path.abspath(Path(game_root) / "versions")),
        }
        for key in list(self._version_cache):
            if os.path.normcase(os.path.abspath(key)) in keys:
                self._version_cache.pop(key, None)

    def _modpack_check_cancel(self):
        if (
            _DOWNLOAD_CANCEL.is_set()
            or self._modpack_state().snapshot()["cancelled"]
        ):
            raise DownloadCancelled("已取消")

    def choose_modpack_file(self):
        try:
            window = webview.windows[0] if webview.windows else None
            if window is None:
                return {"ok": False, "message": "窗口不可用"}
            selected = window.create_file_dialog(
                webview.FileDialog.OPEN,
                allow_multiple=False,
                file_types=(
                    "Minecraft 整合包 (*.mrpack;*.zip)",
                    "所有文件 (*.*)",
                ),
            )
        except Exception as exc:
            return {
                "ok": False,
                "message": f"无法打开文件选择器：{exc}",
            }

        if not selected:
            return {
                "ok": False,
                "cancelled": True,
                "message": "未选择整合包",
            }

        path = selected[0] if isinstance(selected, (list, tuple)) else selected
        return {"ok": True, "path": str(path)}

    def inspect_modpack(self, path):
        try:
            return self._modpack_inspect(Path(path))
        except Exception as exc:
            return self._modpack_error_report(str(exc))

    @staticmethod
    def _modpack_error_report(message):
        return {
            "ok": False,
            "format": "",
            "name": "",
            "mc_version": "",
            "loaders": [],
            "file_count": 0,
            "total_size": 0,
            "override_count": 0,
            "warnings": [str(message)],
            "can_import": False,
            "files": [],
        }

    def _modpack_inspect(self, path):
        path = Path(path).resolve()
        if not path.is_file():
            raise ModpackError("整合包文件不存在")
        if path.suffix.lower() not in (".mrpack", ".zip"):
            raise ModpackError("仅支持 .mrpack 或 .zip 整合包")

        with zipfile.ZipFile(path) as archive:
            entries, total_size = self._modpack_safe_entries(archive)

            if "modrinth.index.json" in entries:
                return self._modpack_inspect_mrpack(
                    archive,
                    entries,
                    total_size,
                    path,
                )
            if "manifest.json" in entries:
                return self._modpack_inspect_curseforge(
                    archive,
                    entries,
                    total_size,
                    path,
                )

        raise ModpackError("未找到 modrinth.index.json 或 manifest.json")

    def _modpack_safe_entries(self, archive):
        entries = {}
        total_size = 0

        for item in archive.infolist():
            if item.is_dir():
                continue

            relative = self._modpack_safe_path(item.filename)
            if relative is None:
                raise ModpackError(
                    f"整合包包含不安全路径：{item.filename}"
                )

            mode = (item.external_attr >> 16) & 0o170000
            if mode and mode != stat.S_IFREG:
                continue

            total_size += int(item.file_size or 0)
            if total_size > MAX_MODPACK_BYTES:
                raise ModpackError("整合包解压后超过 512 MB 限制")
            entries[relative.as_posix()] = item

        return entries, total_size

    @staticmethod
    def _modpack_validate_build_size(build_root):
        total_size = 0
        for path in Path(build_root).rglob("*"):
            if path.is_file():
                total_size += int(path.stat().st_size)
                if total_size > MAX_MODPACK_BYTES:
                    raise ModpackError(
                        "整合包下载与覆盖文件合计超过 512 MB 限制"
                    )

    @staticmethod
    def _modpack_safe_path(value):
        text = str(value or "").replace("\\", "/").strip()
        if (
            not text
            or text.startswith("/")
            or re.match(r"^[A-Za-z]:", text)
        ):
            return None

        path = PurePosixPath(text)
        if any(part in ("", ".", "..") for part in path.parts):
            return None
        return path

    def _modpack_inspect_mrpack(
        self,
        archive,
        entries,
        archive_size,
        path,
    ):
        try:
            data = json.loads(
                archive.read(entries["modrinth.index.json"])
            )
        except Exception as exc:
            raise ModpackError(f"无法读取 modrinth.index.json：{exc}")

        if not isinstance(data, dict):
            raise ModpackError("modrinth.index.json 格式无效")
        if int(data.get("formatVersion") or 0) != 1:
            raise ModpackError(
                f"不支持的 MRPack 格式版本：{data.get('formatVersion')}"
            )
        if str(data.get("game") or "minecraft") != "minecraft":
            raise ModpackError("整合包目标游戏不是 Minecraft")

        dependencies = data.get("dependencies")
        if not isinstance(dependencies, dict):
            raise ModpackError("MRPack 缺少 dependencies")
        mc_version = str(dependencies.get("minecraft") or "").strip()
        if not mc_version:
            raise ModpackError("MRPack 缺少 Minecraft 版本")

        loader_family, loader_raw, loader_error = (
            self._modpack_mrpack_loader(dependencies)
        )
        files = []
        warnings = []
        skipped = 0

        for item in data.get("files") or []:
            if not isinstance(item, dict):
                continue
            client_env = str(
                (item.get("env") or {}).get("client") or ""
            ).lower()
            if client_env == "unsupported":
                skipped += 1
                continue

            relative = self._modpack_safe_path(item.get("path"))
            if relative is None:
                raise ModpackError(
                    f"MRPack 文件路径不安全：{item.get('path')}"
                )

            sha1 = str((item.get("hashes") or {}).get("sha1") or "").lower()
            downloads = [
                str(url)
                for url in (item.get("downloads") or [])
                if self._modpack_http_url(url)
            ]
            if not sha1:
                warnings.append(f"{relative.as_posix()} 缺少 SHA1")
            if not downloads:
                warnings.append(f"{relative.as_posix()} 没有 HTTP 下载地址")

            files.append(
                {
                    "path": relative.as_posix(),
                    "sha1": sha1,
                    "size": int(item.get("fileSize") or 0),
                    "downloads": downloads,
                }
            )

        if skipped:
            warnings.append(f"已跳过 {skipped} 个仅服务端文件")

        override_prefix = "overrides/"
        override_count = sum(
            1
            for name in entries
            if name.startswith(override_prefix)
        )

        return self._modpack_finish_report(
            format_name="mrpack",
            path=path,
            name=str(data.get("name") or data.get("versionId") or "整合包"),
            version_id=str(data.get("versionId") or ""),
            mc_version=mc_version,
            loader_family=loader_family,
            loader_raw=loader_raw,
            loader_error=loader_error,
            files=files,
            total_size=sum(item["size"] for item in files),
            archive_size=archive_size,
            override_count=override_count,
            overrides_dir="overrides",
            warnings=warnings,
        )

    def _modpack_inspect_curseforge(
        self,
        archive,
        entries,
        archive_size,
        path,
    ):
        try:
            data = json.loads(archive.read(entries["manifest.json"]))
        except Exception as exc:
            raise ModpackError(f"无法读取 manifest.json：{exc}")

        if not isinstance(data, dict):
            raise ModpackError("manifest.json 格式无效")
        if str(data.get("manifestType") or "") != "minecraftModpack":
            raise ModpackError("不是 CurseForge Minecraft 整合包")

        minecraft = data.get("minecraft") or {}
        mc_version = str(minecraft.get("version") or "").strip()
        if not mc_version:
            raise ModpackError("CurseForge 整合包缺少 Minecraft 版本")

        loader_family, loader_raw, loader_error = (
            self._modpack_curseforge_loader(
                minecraft.get("modLoaders") or []
            )
        )
        overrides_name = str(
            data.get("overrides") or "overrides"
        ).replace("\\", "/").strip("/")
        override_path = self._modpack_safe_path(overrides_name)
        if override_path is None:
            raise ModpackError("CurseForge overrides 目录不安全")

        files = []
        skipped_optional = 0
        for item in data.get("files") or []:
            if not isinstance(item, dict):
                continue
            required = bool(item.get("required", True))
            if not required:
                skipped_optional += 1
            files.append(
                {
                    "project_id": str(item.get("projectID") or ""),
                    "file_id": str(item.get("fileID") or ""),
                    "required": required,
                }
            )

        required_files = [item for item in files if item["required"]]
        override_prefix = f"{override_path.as_posix()}/"
        override_count = sum(
            1
            for name in entries
            if name.startswith(override_prefix)
        )
        warnings = [
            "CurseForge 文件将在导入时通过现有镜像解析下载地址",
        ]
        if skipped_optional:
            warnings.append(
                f"已跳过 {skipped_optional} 个可选文件"
            )

        return self._modpack_finish_report(
            format_name="curseforge",
            path=path,
            name=str(data.get("name") or "CurseForge 整合包"),
            version_id=str(data.get("version") or ""),
            mc_version=mc_version,
            loader_family=loader_family,
            loader_raw=loader_raw,
            loader_error=loader_error,
            files=required_files,
            total_size=0,
            archive_size=archive_size,
            override_count=override_count,
            overrides_dir=override_path.as_posix(),
            warnings=warnings,
        )

    def _modpack_mrpack_loader(self, dependencies):
        raw = []
        families = []
        unknown = []

        for key, value in dependencies.items():
            if key == "minecraft":
                continue
            text = f"{key}={value}"
            raw.append(text)
            family = MODPACK_LOADER_KEYS.get(str(key))
            if family:
                families.append(family)
            else:
                unknown.append(text)

        if unknown:
            return unknown[0], ", ".join(raw), unknown[0]
        if len(set(families)) > 1:
            return "", ", ".join(raw), f"多个加载器冲突：{', '.join(raw)}"
        if not families:
            return "vanilla", "vanilla", ""
        return families[0], ", ".join(raw), ""

    def _modpack_curseforge_loader(self, values):
        raw = []
        families = []
        invalid = []

        for value in values:
            text = (
                str(value.get("id") or "")
                if isinstance(value, dict)
                else str(value or "")
            ).strip()
            if not text:
                continue
            raw.append(text)
            if "-" not in text:
                invalid.append(text)
                continue
            prefix = text.split("-", 1)[0].lower()
            family = MODPACK_LOADER_KEYS.get(
                f"{prefix}-loader",
                prefix,
            )
            families.append(family)

        if invalid:
            return "", ", ".join(raw), f"无法解析加载器标识：{', '.join(invalid)}"
        if len(set(families)) > 1:
            return "", ", ".join(raw), f"多个加载器冲突：{', '.join(raw)}"
        if not families:
            return "vanilla", "vanilla", ""
        return families[0], ", ".join(raw), ""

    def _modpack_finish_report(
        self,
        format_name,
        path,
        name,
        version_id,
        mc_version,
        loader_family,
        loader_raw,
        loader_error,
        files,
        total_size,
        archive_size,
        override_count,
        overrides_dir,
        warnings,
    ):
        warnings = list(warnings)
        loaders = [loader_family] if loader_family else []
        can_import = True
        local_match = None

        if loader_error:
            can_import = False
            warnings.append(loader_error)
        elif loader_family not in SUPPORTED_MODPACK_LOADERS:
            can_import = False
            warnings.append(
                f"启动器尚未适配 {loader_raw or loader_family}，"
                "请升级启动器或用其他启动器打开"
            )
        else:
            local_match = self._modpack_find_local_version(
                mc_version,
                loader_family,
            )
            if not local_match:
                can_import = False
                warnings.append(
                    f"未安装 Minecraft {mc_version} 的 "
                    f"{loader_family} 版本；请先通过下载中心"
                    "（start_version_download）完成安装"
                )
            elif local_match.get("loader_version"):
                warnings.append(
                    "将使用本地加载器版本 "
                    f"{local_match['loader_version']} 导入"
                )

        target_id = self._modpack_target_id(
            version_id or name,
            mc_version,
            loader_family,
        )
        try:
            target_folder = (
                self._modpack_game_root_readonly()
                / "versions"
                / target_id
            )
        except Exception:
            target_folder = self.config_path.parent / "minecraft" / "versions" / target_id
        if target_folder.exists():
            warnings.append(
                f"目标版本 {target_id} 已存在，导入时将备份并覆盖"
            )

        for item in files:
            if not item.get("sha1") and format_name == "mrpack":
                can_import = False
            if not item.get("downloads") and format_name == "mrpack":
                can_import = False

        return {
            "ok": True,
            "format": format_name,
            "name": name,
            "version_id": target_id,
            "mc_version": mc_version,
            "loaders": loaders,
            "loader_raw": loader_raw,
            "file_count": len(files),
            "total_size": int(total_size),
            "archive_size": int(archive_size),
            "override_count": int(override_count),
            "overrides_dir": overrides_dir,
            "warnings": warnings,
            "can_import": bool(can_import),
            "files": files,
            "source_path": str(path),
            "local_version_id": (
                local_match.get("version_id") if local_match else ""
            ),
            "local_version_folder": (
                str(local_match.get("version_folder"))
                if local_match
                else ""
            ),
            "local_version_json": (
                str(local_match.get("version_json"))
                if local_match
                else ""
            ),
            "local_version_jar": (
                str(local_match.get("version_jar"))
                if local_match
                else ""
            ),
        }

    def _modpack_game_root_readonly(self):
        info = self.imported_info
        if isinstance(info, dict) and info.get("game_root"):
            root = Path(info["game_root"])
            if root.is_dir():
                return root.resolve()

        try:
            data = self._read_config()
            folders = data.get("imported_folders")
            if not isinstance(folders, list):
                legacy = data.get("imported")
                folders = [legacy] if isinstance(legacy, dict) else []
            selected = str(data.get("selected_folder") or "")
            entries = [
                item
                for item in folders
                if isinstance(item, dict)
            ]
            entry = next(
                (
                    item
                    for item in entries
                    if str(item.get("source_folder") or "") == selected
                ),
                entries[0] if entries else None,
            )
            if entry:
                root = Path(
                    str(
                        entry.get("game_root")
                        or entry.get("source_folder")
                        or ""
                    )
                )
                if root.is_dir():
                    return root.resolve()
        except Exception:
            pass

        return (self.config_path.parent / "minecraft").resolve()

    def _modpack_find_local_version(self, mc_version, loader_family):
        seen_sources = set()
        candidate_infos = []

        if isinstance(self.imported_info, dict):
            candidate_infos.append(self.imported_info)

        try:
            data = self._read_config()
            for folder in self._get_imported_folders(data):
                source = str(folder.get("source_folder") or "")
                if not source:
                    continue
                key = os.path.normcase(os.path.abspath(source))
                if key in seen_sources:
                    continue
                seen_sources.add(key)
                try:
                    candidates = self._discover_versions(source)
                except Exception:
                    continue
                for (
                    version_folder,
                    version_json,
                    version_jar,
                    version_data,
                ) in candidates:
                    version_id = (
                        version_data.get("id") or version_json.stem
                    )
                    candidate_infos.append(
                        {
                            "version_id": version_id,
                            "version_folder": str(version_folder),
                            "version_json": str(version_json),
                            "version_jar": str(version_jar),
                            "version_data": version_data,
                        }
                    )
        except Exception:
            pass

        for info in candidate_infos:
            version_data = info.get("version_data")
            if not isinstance(version_data, dict):
                try:
                    version_data = json.loads(
                        Path(info["version_json"]).read_text(
                            encoding="utf-8"
                        )
                    )
                except Exception:
                    continue

            version_id = str(
                info.get("version_id")
                or version_data.get("id")
                or ""
            )
            game_version = self._minecraft_version(
                version_data,
                version_id,
            )
            detected, loader_version = self._modpack_detect_loader(
                version_data,
                version_id,
                str(info.get("main_class") or ""),
            )
            detected_family = detected[0] if len(detected) == 1 else ""
            if loader_family == "vanilla":
                detected_family = detected_family or "vanilla"

            if (
                str(game_version) == str(mc_version)
                and detected_family == loader_family
            ):
                return {
                    **info,
                    "version_data": version_data,
                    "loader_version": loader_version,
                }

        return None

    @staticmethod
    def _modpack_detect_loader(
        version_data,
        version_id,
        main_class="",
    ):
        text = " ".join(
            [
                str(version_id or ""),
                str(main_class or ""),
                str(version_data.get("id") or ""),
                str(version_data.get("mainClass") or ""),
                " ".join(
                    str(library.get("name") or "")
                    for library in version_data.get("libraries", [])
                    if isinstance(library, dict)
                ),
            ]
        ).lower()
        detected = []
        loader_version = ""

        if (
            version_data.get("fabricLoaderVersion")
            or "fabric-loader" in text
            or "net.fabricmc" in text
        ):
            detected.append("fabric")
            loader_version = str(
                version_data.get("fabricLoaderVersion") or ""
            )
        if "neoforge" in text:
            detected.append("neoforge")
        if "forge" in text and "neoforge" not in text:
            detected.append("forge")
        if "quilt" in text:
            detected.append("quilt")

        if not loader_version:
            match = re.search(
                r"(?:fabric-loader|forge|neoforge)[-_]"
                r"(\d[\w.+-]*)",
                text,
            )
            if match:
                loader_version = match.group(1)

        return list(dict.fromkeys(detected)), loader_version

    @staticmethod
    def _modpack_http_url(value):
        text = str(value or "").strip()
        return text if re.match(r"^https?://", text, re.I) else ""

    @staticmethod
    def _modpack_target_id(name, mc_version, loader_family):
        value = str(name or "modpack").strip()
        value = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", value)
        value = value.strip(" .")[:72] or "modpack"
        suffix = str(mc_version or "").strip()
        if loader_family and loader_family != "vanilla":
            suffix = f"{suffix}-{loader_family}".strip("-")
        return f"{value}-{suffix}" if suffix else value
