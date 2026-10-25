import gzip
import hashlib
import re
from datetime import datetime
from pathlib import Path

import webview


class CrashMixin:
    def get_crash_log_index(self):
        entries = []
        paths = {}
        seen_hashes = {}

        try:
            folders = self.get_imported_folders().get("folders", [])
        except Exception as exc:
            return {"ok": False, "message": str(exc)}

        for folder in folders:
            source_folder = folder.get("source_folder") or ""

            if not source_folder:
                continue

            try:
                versions = self.get_versions(source_folder).get(
                    "versions",
                    [],
                )
            except Exception:
                continue

            for version in versions:
                version_folder = Path(
                    version.get("version_folder") or ""
                )

                if not version_folder.is_dir():
                    continue

                for entry in self._scan_version_logs(
                    version_folder,
                    version,
                ):
                    digest = entry.pop("_digest", "")
                    existing = seen_hashes.get(digest)

                    if existing and existing["_priority"] <= entry["_priority"]:
                        continue

                    if existing:
                        entries.remove(existing)
                        paths.pop(existing["id"], None)

                    if digest:
                        seen_hashes[digest] = entry

                    entries.append(entry)
                    paths[entry["id"]] = {
                        "path": Path(entry.pop("_path")),
                        "type": entry["type"],
                        "type_label": entry["type_label"],
                        "name": entry["name"],
                    }

        self._crash_log_paths = paths
        grouped = {}

        for entry in entries:
            grouped.setdefault(entry["date"], {}).setdefault(
                entry["version_key"],
                [],
            ).append(entry)

        dates = []

        for date in sorted(grouped, reverse=True):
            versions = []

            for version_entries in grouped[date].values():
                version_entries.sort(
                    key=lambda item: (
                        item["sort_time"],
                        item["name"].lower(),
                    ),
                    reverse=True,
                )
                first = version_entries[0]
                versions.append(
                    {
                        "version_id": first["version_id"],
                        "display_name": first["display_name"],
                        "logs": [
                            {
                                key: value
                                for key, value in entry.items()
                                if not key.startswith("_")
                                and key not in ("version_key",)
                            }
                            for entry in version_entries
                        ],
                    }
                )

            versions.sort(
                key=lambda item: item["display_name"].casefold(),
                reverse=True,
            )
            dates.append({"date": date, "versions": versions})

        return {
            "ok": True,
            "dates": dates,
            "total": len(entries),
        }

    def _scan_version_logs(self, version_folder, version):
        entries = []
        type_sources = (
            (
                version_folder / "crash-reports",
                "*.txt",
                "crash",
                "崩溃报告",
                0,
            ),
            (
                version_folder / "logs",
                "*.log",
                "log",
                "运行日志",
                1,
            ),
            (
                version_folder / "logs",
                "*.log.gz",
                "log",
                "运行日志",
                1,
            ),
        )

        for directory, pattern, type_id, type_label, priority in type_sources:
            if not directory.is_dir():
                continue

            for path in directory.glob(pattern):
                if not path.is_file():
                    continue

                try:
                    stat = path.stat()
                    date = self._crash_log_date(path, type_id)
                    modified = datetime.fromtimestamp(
                        stat.st_mtime
                    ).strftime("%Y-%m-%d %H:%M:%S")
                    digest = ""

                    if stat.st_size <= 2 * 1024 * 1024:
                        digest = hashlib.sha1(
                            path.read_bytes()
                        ).hexdigest()

                    log_id = hashlib.sha1(
                        (
                            str(path.resolve())
                            + str(stat.st_mtime_ns)
                        ).encode("utf-8")
                    ).hexdigest()[:16]
                    entries.append(
                        {
                            "id": log_id,
                            "name": path.name,
                            "type": type_id,
                            "type_label": type_label,
                            "date": date,
                            "modified": modified,
                            "time": datetime.fromtimestamp(
                                stat.st_mtime
                            ).strftime("%H:%M:%S"),
                            "size": stat.st_size,
                            "sort_time": stat.st_mtime,
                            "version_id": version.get(
                                "version_id",
                                "",
                            ),
                            "display_name": version.get(
                                "display_name",
                                "",
                            )
                            or version.get("version_id", ""),
                            "version_key": (
                                f"{version_folder.resolve()}|"
                                f"{version.get('version_id', '')}"
                            ),
                            "_path": str(path),
                            "_digest": digest,
                            "_priority": priority,
                        }
                    )
                except Exception:
                    continue

        return entries

    @staticmethod
    def _crash_log_date(path, log_type):
        if log_type == "crash":
            try:
                with path.open(
                    "r",
                    encoding="utf-8",
                    errors="replace",
                ) as handle:
                    head = handle.read(4096)
                match = re.search(
                    r"^Time:\s*(\d{4}-\d{2}-\d{2})",
                    head,
                    flags=re.MULTILINE,
                )

                if match:
                    return match.group(1)
            except Exception:
                pass

        match = re.search(r"(\d{4}-\d{2}-\d{2})", path.name)

        if match:
            return match.group(1)

        return datetime.fromtimestamp(
            path.stat().st_mtime
        ).strftime("%Y-%m-%d")

    def get_crash_log(self, log_id):
        info = getattr(self, "_crash_log_paths", {}).get(log_id)

        if not info:
            self.get_crash_log_index()
            info = getattr(self, "_crash_log_paths", {}).get(log_id)

        if not info:
            return {"ok": False, "message": "日志不存在或已被移动"}

        path = info["path"]

        try:
            data = self._read_crash_log_bytes(path)
            content = data.decode("utf-8", errors="replace")
        except Exception as exc:
            return {"ok": False, "message": f"读取日志失败：{exc}"}

        return {
            "ok": True,
            "id": log_id,
            "name": info["name"],
            "type": info["type"],
            "type_label": info["type_label"],
            "content": content,
            "advice": self._analyze_crash_log(content),
        }

    def export_crash_log(self, log_id):
        info = getattr(self, "_crash_log_paths", {}).get(log_id)

        if not info:
            self.get_crash_log_index()
            info = getattr(self, "_crash_log_paths", {}).get(log_id)

        if not info:
            return {"ok": False, "message": "日志不存在或已被移动"}

        path = info["path"]
        name = path.name[:-3] if path.name.endswith(".gz") else path.name

        try:
            window = webview.windows[0] if webview.windows else None
            selected = window.create_file_dialog(
                webview.FileDialog.SAVE,
                directory=str(path.parent),
                save_filename=name,
                file_types=("日志文件 (*.log;*.txt)", "所有文件 (*.*)"),
            ) if window else None
        except Exception as exc:
            return {"ok": False, "message": f"无法打开保存对话框：{exc}"}

        if not selected:
            return {
                "ok": False,
                "cancelled": True,
                "message": "未选择保存位置",
            }

        target = Path(
            selected[0] if isinstance(selected, (list, tuple)) else selected
        )

        if not target.suffix:
            target = target.with_suffix(".log")

        try:
            target.write_bytes(self._read_crash_log_bytes(path))
        except Exception as exc:
            return {"ok": False, "message": f"导出失败：{exc}"}

        return {"ok": True, "path": str(target)}

    @staticmethod
    def _read_crash_log_bytes(path):
        if path.suffix.lower() == ".gz":
            with gzip.open(path, "rb") as handle:
                return handle.read()

        return path.read_bytes()

    def _analyze_crash_log(self, content):
        lines = content.splitlines()
        rules = []

        oom = self._crash_evidence(
            lines,
            r"OutOfMemoryError|Java heap space|GC overhead limit exceeded",
        )

        if oom:
            rules.append(
                {
                    "title": "Java 内存不足",
                    "evidence": oom,
                    "steps": [
                        "在设置中提高启动内存，并确认使用 64 位 Java。",
                        "减少同时加载的大型模组、资源包或光影后重试。",
                    ],
                }
            )

        class_version = self._crash_evidence(
            lines,
            r"UnsupportedClassVersionError|class file version \d+",
        )

        if class_version:
            match = re.search(
                r"class file version (\d+)",
                "\n".join(class_version),
                flags=re.IGNORECASE,
            )
            required = {
                52: "8",
                55: "11",
                61: "17",
                65: "21",
                69: "25",
            }.get(int(match.group(1)) if match else 0)
            steps = [
                "在设置中切换到与游戏版本要求的 Java 主版本一致的 Java。",
            ]

            if required:
                steps.insert(
                    0,
                    f"该日志要求的 Java 主版本为 {required}，请安装并使用 Java {required} 或更高的兼容版本。",
                )

            rules.append(
                {
                    "title": "Java 版本不匹配",
                    "evidence": class_version,
                    "steps": steps,
                }
            )

        mod = self._crash_suspect_mod(lines)
        mixin = self._crash_evidence(
            lines,
            r"Mixin apply failed|MixinTransformerError|mixin.*failed",
        )

        if mixin:
            steps = [
                "先备份 mods 文件夹，再暂时禁用或更新日志堆栈中涉及的模组。",
                "确认该模组支持当前游戏版本和加载器版本。",
            ]

            if mod:
                steps.insert(0, f"优先检查模组：{mod}。")

            rules.append(
                {
                    "title": "模组 Mixin 注入失败",
                    "evidence": mixin,
                    "steps": steps,
                }
            )

        class_error = self._crash_evidence(
            lines,
            r"NoClassDefFoundError|ClassNotFoundException",
        )

        if class_error:
            rules.append(
                {
                    "title": "模组缺少依赖或类",
                    "evidence": class_error,
                    "steps": [
                        "确认报错类所属模组的前置依赖已经安装，并检查依赖版本是否匹配。",
                        "如果模组文件损坏，删除后重新下载该模组及其依赖。",
                    ],
                }
            )

        method_error = self._crash_evidence(
            lines,
            r"NoSuchMethodError|NoSuchFieldError|IncompatibleClassChangeError",
        )

        if method_error:
            rules.append(
                {
                    "title": "模组 API 不兼容",
                    "evidence": method_error,
                    "steps": [
                        "将堆栈中涉及的模组更新到支持当前游戏版本和加载器版本的版本。",
                        "如果更新后仍报错，移除不兼容模组并检查其替代版本。",
                    ],
                }
            )

        duplicate = self._crash_evidence(
            lines,
            r"DuplicateModsFoundException|duplicate mod",
        )

        if duplicate:
            rules.append(
                {
                    "title": "存在重复模组",
                    "evidence": duplicate,
                    "steps": [
                        "检查 mods 文件夹，删除同一模组的重复 jar，只保留与当前版本匹配的一份。",
                    ],
                }
            )

        resolution = self._crash_evidence(
            lines,
            r"ModResolutionException|Incompatible mod set|"
            r"Missing or unsupported mandatory dependencies",
        )

        if resolution:
            rules.append(
                {
                    "title": "模组依赖缺失或版本冲突",
                    "evidence": resolution,
                    "steps": [
                        "根据日志中的 Missing/Incompatible 项安装对应依赖。",
                        "把冲突模组调整为同一游戏版本和加载器版本后重试。",
                    ],
                }
            )

        graphics = self._crash_evidence(
            lines,
            r"GLFW error|Pixel format not accelerated|OpenGL",
        )

        if graphics:
            rules.append(
                {
                    "title": "OpenGL 或显卡驱动错误",
                    "evidence": graphics,
                    "steps": [
                        "更新显卡驱动，并先移除光影和图形类模组再启动。",
                        "确认游戏不是在远程桌面、虚拟机或无硬件加速的环境中运行。",
                    ],
                }
            )

        permission = self._crash_evidence(
            lines,
            r"AccessDeniedException|Permission denied|Access is denied",
        )

        if permission:
            rules.append(
                {
                    "title": "文件访问权限不足",
                    "evidence": permission,
                    "steps": [
                        "确认游戏目录和日志目录对当前用户可读写。",
                        "检查杀毒软件或受保护目录是否阻止了游戏写入文件。",
                    ],
                }
            )

        corrupt = self._crash_evidence(
            lines,
            r"ZipException|invalid LOC header|corrupt",
        )

        if corrupt:
            rules.append(
                {
                    "title": "Jar 或资源文件损坏",
                    "evidence": corrupt,
                    "steps": [
                        "删除报错文件并重新下载对应模组或重新安装游戏版本。",
                    ],
                }
            )

        world = self._crash_evidence(
            lines,
            r"Exception ticking world|Ticking entity|Ticking block entity",
        )

        if world:
            steps = [
                "先备份世界存档，再根据堆栈中的模组包名禁用或更新可疑模组。",
            ]

            if mod:
                steps.insert(0, f"优先检查模组：{mod}。")

            rules.append(
                {
                    "title": "世界 tick 阶段的模组异常",
                    "evidence": world,
                    "steps": steps,
                }
            )

        if rules:
            return {"matched": True, "items": rules[:3]}

        description = next(
            (
                line.strip()
                for line in lines
                if line.strip().startswith("Description:")
            ),
            "",
        )
        caused = next(
            (
                line.strip()
                for line in lines
                if "Caused by:" in line
            ),
            "",
        )
        evidence = [line for line in (description, caused) if line]

        return {
            "matched": False,
            "items": [
                {
                    "title": "无法确定具体原因",
                    "evidence": evidence,
                    "steps": [
                        "该日志中没有出现可确定原因的已知崩溃特征。",
                        "请保留完整日志，并将 Description 和第一条 Caused by 提供给整合包或模组作者进一步定位。",
                    ],
                }
            ],
        }

    @staticmethod
    def _crash_evidence(lines, pattern, limit=3):
        regex = re.compile(pattern, re.IGNORECASE)
        return [
            line.strip()
            for line in lines
            if regex.search(line)
        ][:limit]

    @staticmethod
    def _crash_suspect_mod(lines):
        for line in lines:
            match = re.search(
                r"[/\\]mods[/\\]([^/\\]+?\.jar)",
                line,
                flags=re.IGNORECASE,
            )

            if match:
                return Path(match.group(1)).stem

        for line in lines:
            match = re.search(
                r"(?:from mod|modid)\s*[:= ]\s*([a-z0-9_.-]+)",
                line,
                flags=re.IGNORECASE,
            )

            if match:
                return match.group(1)

        return ""
