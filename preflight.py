import ctypes
import json
import os
import time
from pathlib import Path


class PreflightMixin:
    _PREFLIGHT_LEVELS = {"ok": 0, "warn": 1, "block": 2}

    def get_preflight_report(self, version_id=""):
        report = getattr(self, "_preflight_report", None)
        requested = str(version_id or "")

        if (
            isinstance(report, dict)
            and (
                not requested
                or report.get("version_id") == requested
            )
        ):
            return report

        return {
            "ok": False,
            "level": "ok",
            "items": [],
            "checked_at": 0,
            "version_id": requested,
        }

    def run_preflight_check(self, version_id=""):
        requested = str(version_id or "")
        checked_at = int(time.time())
        with self._preflight_snapshot_lock:
            self._preflight_snapshot = None

        try:
            info = self._preflight_info(requested)
            if not info:
                raise RuntimeError(
                    f"未找到游戏版本：{requested or '当前选择'}"
                )

            report_version = str(info.get("version_id") or requested)
            version_data = self._preflight_version_data(info)
            required_java = self._required_java(report_version)
            java_status = self.get_java_status(report_version)
            items = [
                self._preflight_java_item(
                    report_version,
                    required=required_java,
                    status=java_status,
                ),
                self._preflight_memory_item(),
                self._preflight_files_item(info),
                self._preflight_loader_item(
                    info,
                    version_data,
                ),
                self._preflight_content_item(info),
            ][:5]
            level = max(
                (item.get("level", "ok") for item in items),
                key=lambda value: self._PREFLIGHT_LEVELS.get(value, 0),
                default="ok",
            )
            report = {
                "ok": True,
                "level": level,
                "items": items,
                "checked_at": checked_at,
                "version_id": report_version,
            }

            if level != "block":
                with self._preflight_snapshot_lock:
                    self._preflight_snapshot = {
                        "info": info,
                        "version_data": version_data,
                        "required_java": required_java,
                        "java_status": java_status,
                        "expires_at": time.time() + 60,
                    }
        except Exception as exc:
            report = {
                "ok": False,
                "level": "warn",
                "items": [
                    {
                        "level": "warn",
                        "title": "预检未完成",
                        "evidence": [str(exc)],
                        "steps": [
                            "确认游戏文件夹和版本仍然存在，然后重新预检。",
                        ],
                    }
                ],
                "checked_at": checked_at,
                "version_id": requested,
            }

        self._preflight_report = report
        return report

    def _preflight_info(self, version_id):
        if version_id:
            return self._build_import_info(
                self._download_game_root(),
                version_id=version_id,
            )

        return self.imported_info or self._load_imported_info()

    @staticmethod
    def _preflight_version_data(info):
        try:
            value = json.loads(
                Path(info["version_json"]).read_text(encoding="utf-8")
            )
            return value if isinstance(value, dict) else {}
        except Exception:
            return {}

    def _preflight_java_item(
        self,
        version_id,
        required=None,
        status=None,
    ):
        if required is None:
            required = self._required_java(version_id)
        if status is None:
            status = self.get_java_status(version_id)
        state = status.get("state", "")

        if not required:
            return {
                "level": "ok",
                "title": "Java 版本",
                "evidence": ["版本配置未声明 Java 主版本要求。"],
                "steps": ["无需操作。"],
            }

        evidence = [
            f"版本要求 Java {required}。",
            status.get("message") or f"Java 状态：{state}",
        ]
        if status.get("major"):
            evidence.append(
                f"实际 Java {status['major']}：{status.get('path', '')}"
            )

        if state in ("missing", "lower"):
            return {
                "level": "block",
                "title": "Java 版本不满足要求",
                "evidence": evidence,
                "steps": [
                    f"在设置中选择 Java {required} 或更高的兼容版本。",
                    "本机没有可用 Java 时，先使用启动器安装对应运行时。",
                ],
            }

        if state == "higher":
            return {
                "level": "warn",
                "title": "Java 版本高于游戏要求",
                "evidence": evidence,
                "steps": [
                    f"优先切换到 Java {required}，避免加载器兼容问题。",
                ],
            }

        return {
            "level": "ok",
            "title": "Java 版本",
            "evidence": evidence,
            "steps": ["无需操作。"],
        }

    def _preflight_memory_item(self):
        memory_mb = int(self._get_settings().get("memory_mb") or 0)
        total_mb = self._preflight_total_memory_mb()

        if not total_mb:
            return {
                "level": "ok",
                "title": "启动内存",
                "evidence": [
                    f"游戏分配内存：{memory_mb} MB。",
                    "当前平台不支持物理内存检测，已跳过上限比较。",
                ],
                "steps": ["在 Windows 上可检查物理内存上限。"],
            }

        ratio = memory_mb / total_mb
        evidence = [
            f"游戏分配内存：{memory_mb} MB。",
            f"物理内存：{total_mb} MB。",
            f"分配比例：{ratio:.0%}。",
        ]

        if memory_mb < 512 or memory_mb >= total_mb:
            return {
                "level": "block",
                "title": "启动内存配置不合理",
                "evidence": evidence,
                "steps": [
                    "将内存限制调整到物理内存的 80% 以下。",
                    "关闭占用内存较大的程序，或减少大型模组和资源包。",
                ],
            }

        if ratio > 0.8:
            return {
                "level": "warn",
                "title": "启动内存占用偏高",
                "evidence": evidence,
                "steps": [
                    "将内存调整到物理内存的 80% 以下。",
                ],
            }

        return {
            "level": "ok",
            "title": "启动内存",
            "evidence": evidence,
            "steps": ["无需操作。"],
        }

    @staticmethod
    def _preflight_total_memory_mb():
        if os.name != "nt":
            return 0

        class MemoryStatusEx(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        status = MemoryStatusEx()
        status.dwLength = ctypes.sizeof(status)
        try:
            if not ctypes.windll.kernel32.GlobalMemoryStatusEx(
                ctypes.byref(status)
            ):
                return 0
            return int(status.ullTotalPhys // (1024 * 1024))
        except Exception:
            return 0

    @staticmethod
    def _preflight_files_item(info):
        keys = (
            "version_jar",
            "game_root",
            "libraries_root",
            "assets_root",
            "natives",
        )
        missing = []

        for key in keys:
            value = str(info.get(key) or "")
            if not value or not Path(value).exists():
                missing.append(f"{key}：{value or '未配置'}")

        if missing:
            return {
                "level": "block",
                "title": "必要文件缺失",
                "evidence": missing,
                "steps": [
                    "重新下载或补全该版本，确保客户端、依赖库、资源和 natives 都存在。",
                ],
            }

        return {
            "level": "ok",
            "title": "必要文件",
            "evidence": [
                "客户端、游戏目录、依赖库、资源和 natives 均存在。",
            ],
            "steps": ["无需操作。"],
        }

    def _preflight_loader_item(self, info, version_data):
        text = " ".join(
            [
                str(info.get("version_id") or ""),
                str(info.get("main_class") or ""),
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

        if (
            version_data.get("fabricLoaderVersion")
            or "fabric-loader" in text
            or "net.fabricmc" in text
        ):
            detected.append("fabric")
        if "neoforge" in text:
            detected.append("neoforge")
        if "forge" in text and "neoforge" not in text:
            detected.append("forge")
        if "quilt" in text:
            detected.append("quilt")

        detected = list(dict.fromkeys(detected))
        loader = detected[0] if len(detected) == 1 else ""
        game_version = str(
            info.get("game_version")
            or version_data.get("inheritsFrom")
            or version_data.get("clientVersion")
            or info.get("version_id")
            or ""
        )
        evidence = [
            f"游戏版本：{game_version or '未知'}。",
            f"本地检测加载器：{', '.join(detected) if detected else '原版'}。",
        ]

        if len(detected) > 1:
            return {
                "level": "warn",
                "title": "加载器标记冲突",
                "evidence": evidence,
                "steps": [
                    "重新安装同一游戏版本的一种加载器，避免混用安装结果。",
                ],
            }

        supported = {"fabric", "forge", "neoforge"}
        if loader and loader not in supported:
            return {
                "level": "warn",
                "title": "检测到未支持的加载器",
                "evidence": evidence,
                "steps": [
                    "使用 Fabric、Forge 或 NeoForge 重新安装该版本。",
                ],
            }

        cached = self._loader_cache.get(game_version)
        if isinstance(cached, tuple) and len(cached) > 1:
            loader_data = cached[1]
        else:
            loader_data = self._read_loader_cache(game_version)

        if loader and isinstance(loader_data, dict):
            recognized = {
                str(item.get("id") or "").split(":", 1)[0]
                for item in loader_data.get("loaders", [])
                if isinstance(item, dict)
            }
            evidence.append(
                "可用加载器："
                + (", ".join(sorted(recognized)) or "无缓存")
                + "。"
            )
            if recognized and loader not in recognized:
                return {
                    "level": "warn",
                    "title": "加载器与游戏版本不匹配",
                    "evidence": evidence,
                    "steps": [
                        "重新选择与该游戏版本兼容的加载器版本并安装。",
                    ],
                }

        return {
            "level": "ok",
            "title": "加载器与游戏版本",
            "evidence": evidence,
            "steps": ["无需操作。"],
        }

    @staticmethod
    def _preflight_content_item(info):
        version_folder = Path(info["version_folder"])
        folders = (
            ("mods", version_folder / "mods"),
            ("shaderpacks", version_folder / "shaderpacks"),
            ("resourcepacks", version_folder / "resourcepacks"),
        )
        evidence = []
        disabled_total = 0
        conflicts = []

        for label, folder in folders:
            if not folder.is_dir():
                continue

            files = [path for path in folder.iterdir() if path.is_file()]
            disabled = [
                path
                for path in files
                if path.name.lower().endswith(".disabled")
            ]
            disabled_total += len(disabled)
            evidence.append(
                f"{label}：{len(files)} 个文件，{len(disabled)} 个已禁用。"
            )

            groups = {}
            for path in files:
                disabled_file = path.name.lower().endswith(".disabled")
                base = path.name[:-9] if disabled_file else path.name
                groups.setdefault(base.casefold(), []).append(
                    (base, disabled_file)
                )
            for entries in groups.values():
                states = {state for _, state in entries}
                if len(states) > 1:
                    conflicts.append(f"{label}/{entries[0][0]}")

        if conflicts:
            evidence.extend(
                f"同名启用/禁用冲突：{name}" for name in conflicts
            )
            return {
                "level": "warn",
                "title": "本地内容状态异常",
                "evidence": evidence,
                "steps": [
                    "打开该版本的内容管理，保留需要的一个文件并删除重复项。",
                ],
            }

        if disabled_total:
            return {
                "level": "warn",
                "title": "存在已禁用内容",
                "evidence": evidence,
                "steps": [
                    "打开该版本的内容管理，确认是否需要重新启用这些文件。",
                ],
            }

        return {
            "level": "ok",
            "title": "本地内容状态",
            "evidence": evidence or ["未发现 mods、光影或材质包目录。"],
            "steps": ["无需操作。"],
        }
