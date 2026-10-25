import json
import logging
import os
import re
import shutil
import subprocess
import threading
import time
import traceback
import urllib.parse
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import webview

from core import (
    BMCLAPI_BASE,
    DOWNLOAD_ENDPOINTS,
    DownloadCancelled,
    VERSION_MANIFEST_URLS,
    _download_urls,
    _fetch_json_urls,
    _fetch_text_urls,
    _hidden_process_kwargs,
    redact,
)


class DownloadMixin:
    def _version_manifest(self):
        now = time.time()

        if (
            self._manifest_cache
            and now - self._manifest_cache_time < 600
        ):
            return self._manifest_cache

        cache_path = (
            self.config_path.parent
            / "cache"
            / "version_manifest.json"
        )

        manifest = self._read_version_manifest_cache(cache_path)

        if manifest:
            self._manifest_cache = manifest
            self._manifest_cache_time = now
            if not self._manifest_refreshing:
                self._manifest_refreshing = True
                threading.Thread(
                    target=self._refresh_version_manifest,
                    args=(cache_path,),
                    daemon=True,
                ).start()
            return manifest

        manifest = _fetch_json_urls(
            VERSION_MANIFEST_URLS,
            timeout=8,
            attempts=1,
        )
        self._manifest_cache = manifest
        self._manifest_cache_time = now
        self._write_version_manifest_cache(cache_path, manifest)
        return manifest

    def _refresh_version_manifest(self, cache_path):
        try:
            manifest = _fetch_json_urls(
                VERSION_MANIFEST_URLS,
                timeout=8,
                attempts=1,
            )
            self._manifest_cache = manifest
            self._manifest_cache_time = time.time()
            self._write_version_manifest_cache(cache_path, manifest)
        except Exception:
            pass
        finally:
            self._manifest_refreshing = False

    @staticmethod
    def _read_version_manifest_cache(path):
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except Exception:
            return None

        if not isinstance(data, dict):
            return None

        if time.time() - float(data.get("saved_at") or 0) > 2592000:
            return None

        manifest = data.get("manifest")
        return manifest if isinstance(manifest, dict) else None

    @staticmethod
    def _write_version_manifest_cache(path, manifest):
        try:
            path = Path(path)
            path.parent.mkdir(parents=True, exist_ok=True)
            temp = path.with_suffix(".tmp")
            temp.write_text(
                json.dumps(
                    {
                        "saved_at": time.time(),
                        "manifest": manifest,
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            os.replace(temp, path)
        except Exception:
            pass

    def get_minecraft_versions(self):
        manifest = self._version_manifest()
        categories = (
            ("release", "正式版"),
            ("snapshot", "快照版"),
            ("old_beta", "旧版 Beta"),
            ("old_alpha", "旧版 Alpha"),
        )
        groups = []

        for version_type, label in categories:
            versions = [
                {
                    "id": item.get("id", ""),
                    "type": item.get("type", ""),
                    "release_time": item.get("releaseTime", ""),
                }
                for item in manifest.get("versions", [])
                if item.get("type") == version_type and item.get("id")
            ]
            versions.sort(
                key=lambda item: item["release_time"],
                reverse=True,
            )
            groups.append(
                {
                    "id": version_type,
                    "label": label,
                    "versions": versions,
                }
            )

        return {
            "ok": True,
            "source": "BMCLAPI",
            "groups": groups,
        }

    def _fabric_loaders(self, version_id):
        official_url = (
            "https://meta.fabricmc.net/v2/versions/loader/"
            f"{urllib.parse.quote(version_id)}"
        )
        mirror_url = (
            f"{BMCLAPI_BASE}/fabric-meta/v2/versions/loader/"
            f"{urllib.parse.quote(version_id)}"
        )
        loaders = _fetch_json_urls(
            (mirror_url, official_url),
            timeout=8,
            attempts=1,
        )
        result = []

        for item in loaders:
            loader = item.get("loader") or {}
            version = loader.get("version")
            if not version or not loader.get("stable", True):
                continue
            result.append(
                {
                    "id": f"fabric:{version}",
                    "name": "Fabric",
                    "version": version,
                    "description": "主流模组加载器，适合大多数整合包",
                }
            )
            if len(result) >= 8:
                break

        return result

    def _maven_versions(
        self,
        mirror_url,
        official_url,
        attempts=1,
    ):
        for url in (mirror_url, official_url):
            for _attempt in range(max(1, attempts)):
                try:
                    text = _fetch_text_urls(
                        (url,),
                        timeout=6,
                        attempts=1,
                    )
                    versions = re.findall(
                        r"<version>([^<]+)</version>",
                        text,
                        flags=re.IGNORECASE,
                    )
                    if versions:
                        return versions
                except Exception:
                    continue

        return []

    @staticmethod
    def _version_sort_key(value):
        parts = re.split(r"[.\-+]", str(value))
        return tuple(
            (0, int(part))
            if part.isdigit()
            else (1, part.lower())
            for part in parts
        )

    def _forge_loaders(self, version_id):
        matching = []

        try:
            builds = _fetch_json_urls(
                (
                    f"{BMCLAPI_BASE}/forge/minecraft/"
                    f"{urllib.parse.quote(version_id)}",
                ),
                timeout=6,
                attempts=1,
            )
            matching = [
                f"{version_id}-{item['version']}"
                for item in builds
                if isinstance(item, dict) and item.get("version")
            ]
        except Exception:
            matching = []

        if not matching:
            versions = self._maven_versions(
                (
                    f"{BMCLAPI_BASE}/maven/net/minecraftforge/forge/"
                    "maven-metadata.xml"
                ),
                (
                    "https://maven.minecraftforge.net/net/minecraftforge/"
                    "forge/maven-metadata.xml"
                ),
            )
            matching = [
                version
                for version in versions
                if version.startswith(f"{version_id}-")
            ]

        matching = list(dict.fromkeys(matching))
        matching.sort(
            key=self._version_sort_key,
            reverse=True,
        )
        return [
            {
                "id": f"forge:{version}",
                "name": "Forge",
                "version": version,
                "description": "兼容范围广的传统模组加载器",
            }
            for version in matching[:8]
        ]

    def _neoforge_loaders(self, version_id):
        versions = self._maven_versions(
            (
                f"{BMCLAPI_BASE}/maven/net/neoforged/neoforge/"
                "maven-metadata.xml"
            ),
            (
                "https://maven.neoforged.net/releases/net/neoforged/"
                "neoforge/maven-metadata.xml"
            ),
            attempts=2,
        )
        parts = version_id.split(".")
        prefix = (
            f"{parts[1]}.{parts[2]}"
            if len(parts) >= 3
            else f"{parts[1]}.0"
        )
        matching = [
            version
            for version in versions
            if version.startswith(f"{prefix}.")
        ]
        matching.sort(
            key=self._version_sort_key,
            reverse=True,
        )
        return [
            {
                "id": f"neoforge:{version}",
                "name": "NeoForge",
                "version": version,
                "description": "面向新版本 Minecraft 的现代加载器",
            }
            for version in matching[:8]
        ]

    def get_version_loaders(self, version_id):
        cached = self._loader_cache.get(version_id)

        if cached and time.time() - cached[0] < 86400:
            return cached[1]

        disk = self._read_loader_cache(version_id)

        if disk:
            self._loader_cache[version_id] = (time.time(), disk)
            return disk

        loaders = [
            {
                "id": "vanilla",
                "name": "原版",
                "version": "",
                "description": "Minecraft 官方版本，不加载模组",
            }
        ]
        warnings = []
        executor = ThreadPoolExecutor(max_workers=3)
        futures = {
            executor.submit(self._fabric_loaders, version_id): "Fabric",
            executor.submit(self._forge_loaders, version_id): "Forge",
            executor.submit(self._neoforge_loaders, version_id): "NeoForge",
        }

        try:
            for future in as_completed(futures, timeout=10):
                label = futures[future]
                try:
                    loaders.extend(future.result())
                except Exception as exc:
                    warnings.append(f"{label} 获取失败：{exc}")
        except TimeoutError:
            warnings.append("部分加载器信息超时")
        finally:
            executor.shutdown(wait=False)

        result = {
            "ok": True,
            "version_id": version_id,
            "loaders": loaders,
            "warning": "；".join(warnings),
        }
        self._loader_cache[version_id] = (time.time(), result)

        if len(loaders) > 1:
            self._write_loader_cache(
                version_id,
                result,
                partial=bool(warnings),
            )

        return result

    def _loader_cache_path(self, version_id):
        safe = re.sub(r'[<>:"/\\|?*]+', "_", str(version_id))
        return (
            self.config_path.parent
            / "cache"
            / "loaders"
            / f"{safe}.json"
        )

    def _read_loader_cache(self, version_id):
        try:
            data = json.loads(
                self._loader_cache_path(version_id).read_text(
                    encoding="utf-8"
                )
            )
        except Exception:
            return None

        if not isinstance(data, dict):
            return None

        max_age = 600 if data.get("partial") else 86400

        if time.time() - float(data.get("saved_at") or 0) > max_age:
            return None

        result = data.get("result")
        return result if isinstance(result, dict) else None

    def _write_loader_cache(self, version_id, result, partial=False):
        try:
            path = self._loader_cache_path(version_id)
            path.parent.mkdir(parents=True, exist_ok=True)
            temp = path.with_suffix(".tmp")
            temp.write_text(
                json.dumps(
                    {
                        "saved_at": time.time(),
                        "partial": partial,
                        "result": result,
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            os.replace(temp, path)
        except Exception:
            pass

    def _download_game_root(self):
        info = self.imported_info or self._load_imported_info()

        if info and info.get("game_root"):
            root = Path(info["game_root"])
            if root.is_dir():
                return root.resolve()

        return (self.config_path.parent / "minecraft").resolve()

    @staticmethod
    def _library_path(name, classifier=""):
        parts = str(name).split(":")

        if len(parts) < 3:
            return ""

        group, artifact, version = parts[:3]
        file_name = f"{artifact}-{version}"

        if len(parts) > 3 and parts[3]:
            file_name += f"-{parts[3]}"

        if classifier:
            file_name += f"-{classifier}"

        return (
            f"{group.replace('.', '/')}/{artifact}/{version}/"
            f"{file_name}.jar"
        )

    def _library_jobs(self, libraries, libraries_root):
        jobs = []
        native_files = []

        for library in libraries:
            if not self._library_allowed(library):
                continue

            name = library.get("name", "")
            downloads = library.get("downloads") or {}
            artifact = downloads.get("artifact") or {}
            classifiers = downloads.get("classifiers") or {}
            path = artifact.get("path", "")

            if not path and (artifact or not classifiers):
                path = self._library_path(name)

            if path:
                target = libraries_root / path
                jobs.append(
                    {
                        "urls": (
                            f"{DOWNLOAD_ENDPOINTS['libraries'][0]}/{path}",
                            artifact.get("url")
                            or (
                                f"{DOWNLOAD_ENDPOINTS['libraries'][1]}"
                                f"/{path}"
                            ),
                        ),
                        "target": target,
                        "sha1": artifact.get("sha1", ""),
                        "label": f"依赖库 {target.name}",
                    }
                )
                named_classifier = (
                    name.split(":")[3]
                    if len(name.split(":")) > 3
                    else ""
                )
                if named_classifier.startswith("natives-"):
                    native_files.append(
                        {
                            "path": target,
                            "exclude": (
                                library.get("extract") or {}
                            ).get("exclude", []),
                        }
                    )
                    continue

            native_name = (library.get("natives") or {}).get("windows")
            if not native_name:
                continue

            native_artifact = (
                downloads.get("classifiers") or {}
            ).get(native_name) or {}
            native_path = (
                native_artifact.get("path")
                or self._library_path(name, native_name)
            )

            if not native_path:
                continue

            native_target = libraries_root / native_path
            jobs.append(
                {
                    "urls": (
                        (
                            f"{DOWNLOAD_ENDPOINTS['libraries'][0]}"
                            f"/{native_path}"
                        ),
                        native_artifact.get("url")
                        or (
                            f"{DOWNLOAD_ENDPOINTS['libraries'][1]}"
                            f"/{native_path}"
                        ),
                    ),
                    "target": native_target,
                    "sha1": native_artifact.get("sha1", ""),
                    "label": f"运行库 {native_target.name}",
                }
            )
            native_files.append(
                {
                    "path": native_target,
                    "exclude": (library.get("extract") or {}).get(
                        "exclude",
                        [],
                    ),
                }
            )

        return jobs, native_files

    def _asset_jobs(self, asset_index, assets_root):
        jobs = []

        for relative, item in (asset_index.get("objects") or {}).items():
            digest = item.get("hash", "")
            if len(digest) < 2:
                continue
            target = (
                assets_root
                / "objects"
                / digest[:2]
                / digest
            )
            jobs.append(
                {
                    "urls": (
                        f"{DOWNLOAD_ENDPOINTS['assets'][0]}/{digest}",
                        (
                            f"{DOWNLOAD_ENDPOINTS['assets'][1]}/"
                            f"{digest[:2]}/{digest}"
                        ),
                    ),
                    "target": target,
                    "sha1": digest,
                    "label": f"资源文件 {relative}",
                }
            )

        return jobs

    @staticmethod
    def _extract_natives(version_folder, version_id, native_files):
        natives_dir = version_folder / f"{version_id}-natives"
        natives_dir.mkdir(parents=True, exist_ok=True)
        root = natives_dir.resolve()

        for native in native_files:
            archive_path = Path(native["path"])
            if not archive_path.exists():
                continue

            with zipfile.ZipFile(archive_path) as archive:
                for member in archive.infolist():
                    if member.is_dir():
                        continue

                    relative = Path(member.filename)
                    if relative.parts and relative.parts[0] == "META-INF":
                        continue
                    if any(
                        relative.match(pattern)
                        for pattern in native.get("exclude", [])
                    ):
                        continue

                    target = (natives_dir / relative).resolve()
                    if root != target and root not in target.parents:
                        continue

                    target.parent.mkdir(parents=True, exist_ok=True)
                    with archive.open(member) as source:
                        with open(target, "wb") as output:
                            shutil.copyfileobj(source, output)

        return natives_dir

    def _run_download_jobs(self, jobs, workers=10):
        if not jobs:
            return

        unique_jobs = {}
        for job in jobs:
            unique_jobs.setdefault(str(job["target"]), job)
        jobs = list(unique_jobs.values())
        self.download_state.set_total(len(jobs))
        failures = []

        with ThreadPoolExecutor(max_workers=workers) as executor:
            futures = {
                executor.submit(
                    _download_urls,
                    job["urls"],
                    job["target"],
                    job.get("sha1", ""),
                ): job
                for job in jobs
            }

            for future in as_completed(futures):
                job = futures[future]
                try:
                    future.result()
                    self.download_state.advance(job["label"])
                except Exception as exc:
                    failures.append(f"{job['label']}：{exc}")
                    self.download_state.advance(job["label"])

        if failures:
            raise RuntimeError(
                "部分文件下载失败：" + "；".join(failures[:3])
            )

    def _install_version_files(
        self,
        game_root,
        version_id,
        version_json,
        entry,
    ):
        versions_root = game_root / "versions"
        libraries_root = game_root / "libraries"
        assets_root = game_root / "assets"
        version_folder = versions_root / version_id
        version_folder.mkdir(parents=True, exist_ok=True)

        client = (version_json.get("downloads") or {}).get("client") or {}
        client_target = version_folder / f"{version_id}.jar"
        client_job = {
            "urls": (
                f"{BMCLAPI_BASE}/version/{version_id}/client",
                client.get("url", ""),
            ),
            "target": client_target,
            "sha1": client.get("sha1", ""),
            "label": f"客户端 {version_id}.jar",
        }

        library_jobs, native_files = self._library_jobs(
            version_json.get("libraries", []),
            libraries_root,
        )

        asset_index_id = (
            version_json.get("assets")
            or (version_json.get("assetIndex") or {}).get("id")
            or "legacy"
        )
        asset_index_data = {}
        asset_index = version_json.get("assetIndex") or {}

        if asset_index.get("url"):
            index_target = (
                assets_root / "indexes" / f"{asset_index_id}.json"
            )
            _download_urls(
                (asset_index["url"],),
                index_target,
                asset_index.get("sha1", ""),
            )
            asset_index_data = json.loads(
                index_target.read_text(encoding="utf-8")
            )

        logging_config = (
            (version_json.get("logging") or {}).get("client") or {}
        )
        logging_file = logging_config.get("file") or {}
        if logging_file.get("url"):
            _download_urls(
                (logging_file["url"],),
                (
                    assets_root
                    / "log_configs"
                    / logging_file.get("id", "client.xml")
                ),
                logging_file.get("sha1", ""),
            )

        asset_jobs = self._asset_jobs(
            asset_index_data,
            assets_root,
        )
        jobs = [client_job] + library_jobs + asset_jobs
        self._run_download_jobs(jobs, workers=48)
        self._extract_natives(
            version_folder,
            version_id,
            native_files,
        )

        json_target = version_folder / f"{version_id}.json"
        json_target.write_text(
            json.dumps(
                version_json,
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

        return {
            "version_folder": version_folder,
            "version_json": version_json,
            "client_target": client_target,
            "native_files": native_files,
        }

    def _install_fabric_version(
        self,
        game_root,
        base_version,
        base_json,
        base_entry,
        loader_version,
        base_native_files=None,
    ):
        profile_url = (
            f"{BMCLAPI_BASE}/fabric-meta/v2/versions/loader/"
            f"{urllib.parse.quote(base_version)}/"
            f"{urllib.parse.quote(loader_version)}/profile/json"
        )
        official_url = (
            "https://meta.fabricmc.net/v2/versions/loader/"
            f"{urllib.parse.quote(base_version)}/"
            f"{urllib.parse.quote(loader_version)}/profile/json"
        )
        self.download_state.update(
            96,
            f"正在获取 Fabric {loader_version} 配置",
        )
        profile = _fetch_json_urls((official_url, profile_url))
        generated_fabric_id = profile.get("id") or (
            f"fabric-loader-{loader_version}-{base_version}"
        )

        merged = dict(base_json)
        merged["id"] = base_version
        merged["inheritsFrom"] = base_version
        merged["fabricLoaderVersion"] = loader_version
        merged["mainClass"] = profile.get(
            "mainClass",
            base_json.get("mainClass", "net.minecraft.client.main.Main"),
        )
        merged["libraries"] = (
            list(base_json.get("libraries", []))
            + list(profile.get("libraries", []))
        )
        merged["releaseTime"] = profile.get(
            "releaseTime",
            base_json.get("releaseTime", ""),
        )
        merged["time"] = profile.get(
            "time",
            base_json.get("time", ""),
        )

        versions_root = game_root / "versions"
        libraries_root = game_root / "libraries"
        version_folder = versions_root / base_version
        version_folder.mkdir(parents=True, exist_ok=True)

        library_jobs, fabric_native_files = self._library_jobs(
            profile.get("libraries", []),
            libraries_root,
        )
        native_files = list(base_native_files or []) + fabric_native_files
        self.download_state.update(
            96,
            f"正在安装 Fabric {loader_version} 依赖",
        )
        self._run_download_jobs(library_jobs, workers=6)
        self._extract_natives(
            version_folder,
            base_version,
            native_files,
        )

        json_target = version_folder / f"{base_version}.json"
        json_target.write_text(
            json.dumps(merged, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        generated_folder = versions_root / generated_fabric_id
        versions_root_resolved = versions_root.resolve()
        generated_resolved = generated_folder.resolve()
        if (
            generated_folder != version_folder
            and generated_folder.is_dir()
            and generated_resolved.parent == versions_root_resolved
        ):
            allowed_names = {
                f"{generated_fabric_id}.json",
                f"{generated_fabric_id}.jar",
                f"{generated_fabric_id}-natives",
            }
            migratable_names = {
                "mods",
                "config",
                "saves",
                "shaderpacks",
                "resourcepacks",
                ".fabric",
                "logs",
            }
            can_remove = True

            for entry in generated_folder.iterdir():
                if entry.name in allowed_names:
                    continue

                if entry.name not in migratable_names:
                    can_remove = False
                    continue

                target = version_folder / entry.name
                target.mkdir(parents=True, exist_ok=True)

                for child in entry.iterdir():
                    child_target = target / child.name
                    if child.is_dir():
                        shutil.copytree(
                            child,
                            child_target,
                            dirs_exist_ok=True,
                        )
                    elif not child_target.exists():
                        shutil.copy2(child, child_target)

            if can_remove:
                shutil.rmtree(generated_folder)

        self.download_state.update(
            97,
            "正在注册 Fabric 版本",
        )

        return base_version

    def _install_installer_loader(
        self,
        game_root,
        base_version,
        loader_id,
        java_path,
    ):
        loader_name, version = loader_id.split(":", 1)
        if loader_name == "forge":
            artifact_path = (
                "net/minecraftforge/forge/"
                f"{version}/forge-{version}-installer.jar"
            )
            installer_urls = (
                f"{BMCLAPI_BASE}/maven/{artifact_path}",
                (
                    "https://maven.minecraftforge.net/"
                    f"{artifact_path}"
                ),
            )
        elif loader_name == "neoforge":
            artifact_path = (
                "net/neoforged/neoforge/"
                f"{version}/neoforge-{version}-installer.jar"
            )
            installer_urls = (
                f"{BMCLAPI_BASE}/maven/{artifact_path}",
                (
                    "https://maven.neoforged.net/releases/"
                    f"{artifact_path}"
                ),
            )
        else:
            raise RuntimeError("暂不支持该模组加载器")

        installer = (
            self.config_path.parent
            / "cache"
            / Path(artifact_path).name
        )
        launcher_profiles = game_root / "launcher_profiles.json"
        if not launcher_profiles.exists():
            launcher_profiles.write_text(
                json.dumps(
                    {
                        "profiles": {},
                        "settings": {},
                        "version": 3,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
        self.download_state.update(
            93,
            f"正在下载 {loader_name.title()} 安装器",
        )
        _download_urls(installer_urls, installer)

        log_path = self.config_path.parent / "logs" / "loader-install.log"
        install_logger = logging.getLogger("launcher.task.install")
        install_logger.info("%s -> %s", loader_id, game_root)
        self.download_state.update(
            94,
            f"正在安装 {loader_name.title()} {version}",
        )

        try:
            result = subprocess.run(
                [
                    str(java_path),
                    "-jar",
                    str(installer),
                    "--installClient",
                    str(game_root),
                ],
                cwd=str(game_root),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=600,
                **_hidden_process_kwargs(),
            )
        except subprocess.TimeoutExpired as exc:
            install_logger.error(
                "%s 安装器超时：%s",
                loader_name.title(),
                redact(str(exc)),
            )
            raise

        output = (result.stdout or "").rstrip()

        if output:
            install_logger.info("%s", redact(output))

        install_logger.info(
            "%s 安装器返回码 %s",
            loader_name.title(),
            result.returncode,
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"{loader_name.title()} 安装器返回错误码 "
                f"{result.returncode}，请查看 {log_path}"
            )

        versions_root = game_root / "versions"
        candidates = []

        for folder in versions_root.iterdir():
            if not folder.is_dir():
                continue

            for json_path in folder.glob("*.json"):
                try:
                    data = json.loads(
                        json_path.read_text(encoding="utf-8")
                    )
                except Exception:
                    continue

                candidate_id = str(data.get("id") or json_path.stem)
                main_class = str(data.get("mainClass") or "").lower()
                if data.get("inheritsFrom") != base_version:
                    continue
                if loader_name not in candidate_id.lower() and loader_name not in main_class:
                    continue
                candidates.append((json_path.stat().st_mtime_ns, candidate_id))

        if not candidates:
            raise RuntimeError(
                f"{loader_name.title()} 安装完成，但未找到版本配置"
            )

        candidates.sort(reverse=True)
        installed_id = candidates[0][1]
        installed_json = (
            versions_root / installed_id / f"{installed_id}.json"
        )
        base_json_path = (
            versions_root / base_version / f"{base_version}.json"
        )

        try:
            generated_json = json.loads(
                installed_json.read_text(encoding="utf-8")
            )
            base_json = json.loads(
                base_json_path.read_text(encoding="utf-8")
            )
            merged = dict(base_json)
            merged.update(generated_json)
            merged["id"] = installed_id
            merged["inheritsFrom"] = base_version

            library_map = {}
            for library in (
                list(base_json.get("libraries", []))
                + list(generated_json.get("libraries", []))
            ):
                name = str(library.get("name", ""))
                key = name
                if key:
                    library_map[key] = library
            merged["libraries"] = list(library_map.values())

            merged_arguments = {}
            base_arguments = base_json.get("arguments") or {}
            child_arguments = generated_json.get("arguments") or {}
            for key in ("jvm", "game"):
                merged_arguments[key] = (
                    list(base_arguments.get(key, []))
                    + list(child_arguments.get(key, []))
                )
            merged["arguments"] = merged_arguments
            installed_json.write_text(
                json.dumps(
                    merged,
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
        except Exception as exc:
            raise RuntimeError(
                f"{loader_name.title()} 版本配置合并失败：{exc}"
            )

        base_jar = (
            game_root
            / "versions"
            / base_version
            / f"{base_version}.jar"
        )
        installed_folder = versions_root / installed_id
        installed_jar = installed_folder / f"{installed_id}.jar"
        base_natives = (
            game_root
            / "versions"
            / base_version
            / f"{base_version}-natives"
        )
        installed_natives = (
            installed_folder / f"{installed_id}-natives"
        )

        if base_jar.exists() and not installed_jar.exists():
            shutil.copyfile(base_jar, installed_jar)

        if base_natives.is_dir():
            installed_natives.mkdir(parents=True, exist_ok=True)
            shutil.copytree(
                base_natives,
                installed_natives,
                dirs_exist_ok=True,
            )

        return installed_id

    def _register_installed_version(self, game_root, version_id):
        info = self._build_import_info(
            game_root,
            version_id=version_id,
        )

        if not info:
            return None

        data = self._read_config()
        existing = self._find_imported_entry(data, game_root)
        info = self._prepare_folder_entry(
            info,
            existing,
            selected_version_id=version_id,
        )
        self._upsert_imported(info)
        self.imported_info = info
        return info

    def start_version_download(
        self,
        version_id,
        loader_id,
        target_root="",
    ):
        current = self.download_state.snapshot()

        if current["running"]:
            return {
                "ok": False,
                "message": "已有下载任务正在进行",
            }

        if not version_id:
            return {"ok": False, "message": "未选择 Minecraft 版本"}

        if (
            loader_id != "vanilla"
            and not loader_id.startswith("fabric:")
            and not loader_id.startswith("forge:")
            and not loader_id.startswith("neoforge:")
        ):
            return {"ok": False, "message": "暂不支持该模组加载器"}

        thread = threading.Thread(
            target=self._download_worker,
            args=(version_id, loader_id, target_root),
            daemon=True,
        )
        thread.start()
        return {"ok": True, "message": "已开始下载"}

    def _download_worker(self, version_id, loader_id, target_root=""):
        self.download_state.begin(f"正在获取 Minecraft {version_id}")

        try:
            manifest = self._version_manifest()
            entry = next(
                (
                    item
                    for item in manifest.get("versions", [])
                    if item.get("id") == version_id
                ),
                None,
            )

            if not entry:
                raise RuntimeError("未找到该 Minecraft 版本")

            version_json_path = (
                self.config_path.parent
                / "cache"
                / "version-json"
                / f"{version_id}.json"
            )
            urls = (
                entry.get("url", ""),
                f"{BMCLAPI_BASE}/version/{version_id}/json",
            )
            _download_urls(
                urls,
                version_json_path,
                entry.get("sha1", ""),
            )
            version_json = json.loads(
                version_json_path.read_text(encoding="utf-8")
            )
            game_root = (
                Path(str(target_root)).resolve()
                if str(target_root or "").strip()
                else self._download_game_root()
            )
            game_root.mkdir(parents=True, exist_ok=True)

            self.download_state.update(
                5,
                f"正在下载原版 {version_id}",
            )
            base_install = self._install_version_files(
                game_root,
                version_id,
                version_json,
                entry,
            )

            java_config = version_json.get("javaVersion") or {}
            required_java = int(
                java_config.get("majorVersion") or 0
            )
            if required_java:
                java = self._ensure_java_runtime(
                    java_config.get("component", ""),
                    required_java,
                )
            else:
                java = self._find_java()

            installed_id = version_id

            if loader_id.startswith("fabric:"):
                loader_version = loader_id.split(":", 1)[1]
                self.download_state.update(
                    96,
                    f"正在安装 Fabric {loader_version}",
                )
                installed_id = self._install_fabric_version(
                    game_root,
                    version_id,
                    version_json,
                    entry,
                    loader_version,
                    base_install.get("native_files", []),
                )
            elif loader_id.startswith(
                ("forge:", "neoforge:")
            ):
                installed_id = self._install_installer_loader(
                    game_root,
                    version_id,
                    loader_id,
                    java,
                )

            info = self._register_installed_version(
                game_root,
                installed_id,
            )
            result = {
                "version_id": installed_id,
                "game_root": str(game_root),
                "source_folder": str(info.get("source_folder"))
                if info
                else str(game_root),
                "display_name": info.get("display_name", installed_id)
                if info
                else installed_id,
            }
            self.download_state.finish(
                result,
                f"{installed_id} 下载完成",
            )
        except DownloadCancelled:
            self.download_state.cancel()
        except Exception as exc:
            try:
                logging.getLogger("launcher.task.download").error(
                    "%s / %s\n%s",
                    version_id,
                    loader_id,
                    redact(traceback.format_exc()),
                )
            except Exception:
                pass
            self.download_state.fail(exc)

    def get_download_status(self):
        return self.download_state.snapshot()

    def cancel_download(self):
        if not self.download_state.snapshot()["running"]:
            return {"ok": False, "message": "没有进行中的下载"}
        self.download_state.cancel()
        return {"ok": True, "message": "已取消"}

    def choose_download_folder(self, category):
        try:
            if category in (
                "mods",
                "shaders",
                "resourcepacks",
            ):
                context = self._content_context()
                folder = {
                    "mods": "mods",
                    "shaders": "shaderpacks",
                    "resourcepacks": "resourcepacks",
                }[category]
                default = context["version_folder"] / folder
            else:
                default = self._download_game_root()
        except Exception:
            default = self.config_path.parent / "minecraft"

        try:
            default.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass

        try:
            window = webview.windows[0] if webview.windows else None
            if window is None:
                return {"ok": False, "message": "窗口不可用"}
            result = window.create_file_dialog(
                webview.FOLDER_DIALOG,
                directory=str(default),
                allow_multiple=False,
            )
        except Exception as exc:
            return {
                "ok": False,
                "message": f"无法打开文件夹选择器：{exc}",
            }

        if not result:
            return {
                "ok": False,
                "cancelled": True,
                "message": "未选择保存位置",
            }

        path = result[0] if isinstance(result, (list, tuple)) else result
        return {"ok": True, "path": str(path)}
