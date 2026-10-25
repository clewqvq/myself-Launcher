import glob
import json
import os
import platform
import re
import shutil
import subprocess
import time
from pathlib import Path

try:
    import winreg
except ImportError:
    winreg = None

from core import (
    JAVA_RUNTIME_MANIFEST_URL,
    _fetch_json_urls,
    _hidden_process_kwargs,
)


class JavaMixin:
    def _java_major_version(self, java_path):
        cache_key = str(java_path)
        cached = self._java_version_cache.get(cache_key)
        if cached and time.time() - cached[0] < 300:
            return cached[1]

        try:
            result = subprocess.run(
                [str(java_path), "-version"],
                capture_output=True,
                timeout=8,
                **_hidden_process_kwargs(),
            )
            output = (
                result.stdout + result.stderr
            ).decode("utf-8", errors="replace")
            match = re.search(
                r'version "(\d+)(?:\.(\d+))?',
                output,
            )

            if not match:
                self._java_version_cache[cache_key] = (time.time(), 0)
                return 0

            major = int(match.group(1))
            if major == 1 and match.group(2):
                major = int(match.group(2))
            self._java_version_cache[cache_key] = (time.time(), major)
            return major
        except Exception:
            self._java_version_cache[cache_key] = (time.time(), 0)
            return 0

    def _ensure_java_runtime(self, component, required_major):
        if not required_major:
            return None

        runtime_root = (
            self.config_path.parent
            / "runtime"
            / (component or f"java-{required_major}")
        )
        java_path = runtime_root / "bin" / "java.exe"

        if (
            java_path.exists()
            and self._java_major_version(java_path) >= required_major
        ):
            return java_path

        component_name = component or {
            8: "java-runtime-alpha",
            16: "java-runtime-beta",
            17: "java-runtime-gamma",
            21: "java-runtime-delta",
            25: "java-runtime-epsilon",
        }.get(required_major, "")

        if not component_name:
            raise RuntimeError(
                f"未找到 Java {required_major} 的自动安装配置"
            )

        runtime_manifest = _fetch_json_urls(
            (JAVA_RUNTIME_MANIFEST_URL,),
        )
        platform_key = (
            "windows-arm64"
            if platform.machine().lower() in ("arm64", "aarch64")
            else "windows-x64"
        )
        entries = (
            runtime_manifest.get(platform_key, {})
            .get(component_name, [])
        )

        if not entries:
            raise RuntimeError(
                f"当前平台没有可用的 Java {required_major} 运行时"
            )

        entry = entries[0]
        manifest_url = (
            (entry.get("manifest") or {}).get("url", "")
        )

        if not manifest_url:
            raise RuntimeError(
                f"Java {required_major} 运行时清单地址无效"
            )

        runtime_files = _fetch_json_urls((manifest_url,))
        jobs = []
        root = runtime_root.resolve()

        for relative_name, item in (
            runtime_files.get("files") or {}
        ).items():
            if item.get("type") != "file":
                continue

            raw = (item.get("downloads") or {}).get("raw") or {}
            if not raw.get("url"):
                continue

            relative = Path(relative_name)
            target = (runtime_root / relative).resolve()
            if root != target and root not in target.parents:
                continue

            jobs.append(
                {
                    "urls": (raw["url"],),
                    "target": target,
                    "sha1": raw.get("sha1", ""),
                    "label": f"Java 运行时 {relative.name}",
                }
            )

        self.download_state.update(
            96,
            f"正在准备 Java {required_major} 运行时",
        )
        self._run_download_jobs(jobs, workers=32)

        if (
            not java_path.exists()
            or self._java_major_version(java_path) < required_major
        ):
            raise RuntimeError(
                f"Java {required_major} 运行时安装失败"
            )

        return java_path

    def _registry_java_homes(self):
        if winreg is None:
            return []

        homes = []
        roots = (
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\JavaSoft"),
            (
                winreg.HKEY_LOCAL_MACHINE,
                r"SOFTWARE\WOW6432Node\JavaSoft",
            ),
        )

        for hive, root in roots:
            for product in (
                "Java Runtime Environment",
                "Java Development Kit",
            ):
                try:
                    with winreg.OpenKey(hive, f"{root}\\{product}") as key:
                        current, _ = winreg.QueryValueEx(
                            key,
                            "CurrentVersion",
                        )
                    with winreg.OpenKey(
                        hive,
                        f"{root}\\{product}\\{current}",
                    ) as key:
                        home, _ = winreg.QueryValueEx(key, "JavaHome")
                        homes.append(Path(home))
                except Exception:
                    continue

        return homes

    def _java_candidates(self):
        if (
            self._java_candidates_cache is not None
            and time.time() - self._java_candidates_cache_time < 60
        ):
            return self._java_candidates_cache

        candidates = []
        configured = self._get_settings().get("java_path")
        if configured:
            candidates.append(Path(configured))

        java_home = os.environ.get("JAVA_HOME")
        if java_home:
            candidates.append(Path(java_home) / "bin" / "java.exe")

        for home in self._registry_java_homes():
            candidates.append(home / "bin" / "java.exe")

        patterns = (
            r"C:\Program Files\Eclipse Adoptium\*\bin\java.exe",
            r"C:\Program Files\Eclipse Foundation\*\bin\java.exe",
            r"C:\Program Files\Amazon Corretto\*\bin\java.exe",
            r"C:\Program Files\Microsoft\jdk-*\bin\java.exe",
            r"C:\Program Files\Zulu\*\bin\java.exe",
            r"C:\Program Files\BellSoft\*\bin\java.exe",
            r"C:\Program Files\Java\*\bin\java.exe",
            r"C:\Program Files\*\bin\java.exe",
            r"I:\hmcl\bin\java.exe",
            r"I:\ModrinthApp\meta\java_versions\*\bin\java.exe",
        )

        for pattern in patterns:
            candidates.extend(
                Path(path)
                for path in glob.glob(pattern)
            )

        candidates.extend(
            Path(path)
            for path in glob.glob(
                str(
                    self.config_path.parent
                    / "runtime"
                    / "*"
                    / "bin"
                    / "java.exe"
                )
            )
        )

        which = shutil.which("javaw") or shutil.which("java")
        if which:
            candidates.append(Path(which))

        unique = []
        seen = set()
        for candidate in candidates:
            try:
                key = str(candidate.resolve()).lower()
            except Exception:
                key = str(candidate).lower()
            if key in seen or not candidate.exists():
                continue
            seen.add(key)
            unique.append(candidate)

        self._java_candidates_cache = unique
        self._java_candidates_cache_time = time.time()
        return unique

    def _java_label(self, java_path):
        text = str(java_path).lower()
        if "minecraftlauncher" in text and "runtime" in text:
            return "Mojang"
        labels = (
            ("temurin", "Temurin"),
            ("adoptium", "Temurin"),
            ("corretto", "Corretto"),
            ("microsoft", "Microsoft"),
            ("zulu", "Zulu"),
            ("bellsoft", "Liberica"),
            ("hmcl", "HMCL"),
        )
        for needle, label in labels:
            if needle in text:
                return label
        return "Java"

    @staticmethod
    def _select_java(records, required):
        if required:
            exact = [item for item in records if item[0] == required]
            if exact:
                return exact[0], "exact"

            higher = sorted(
                (item for item in records if item[0] > required),
                key=lambda item: item[0],
            )
            if higher:
                return higher[0], "higher"

            lower = sorted(
                (item for item in records if item[0] < required),
                key=lambda item: item[0],
                reverse=True,
            )
            if lower:
                return lower[0], "lower"
            return None, "missing"

        return (records[0], "available") if records else (None, "missing")

    def _required_java(self, version_id=""):
        info = None
        if version_id:
            info = self._build_import_info(
                self._download_game_root(),
                version_id=version_id,
            )
        if not info:
            info = self.imported_info or self._load_imported_info()

        if not info:
            return 0

        try:
            data = json.loads(
                Path(info["version_json"]).read_text(encoding="utf-8")
            )
            return int(
                (data.get("javaVersion") or {}).get("majorVersion")
                or 0
            )
        except Exception:
            return 0

    def get_java_status(self, version_id=""):
        required = self._required_java(version_id)
        records = []
        for candidate in self._java_candidates():
            major = self._java_major_version(candidate)
            if major:
                records.append((major, candidate))

        selected, state = self._select_java(records, required)

        if not selected:
            return {
                "ok": False,
                "state": "missing",
                "required": required,
                "message": (
                    f"需要 Java {required}，点击安装"
                    if required
                    else "未找到 Java"
                ),
                "install_url": (
                    "https://adoptium.net/temurin/releases/"
                    + (
                        f"?version={required}&os=windows&arch=x64"
                        if required
                        else "?os=windows&arch=x64"
                    )
                ),
            }

        major, path = selected
        label = self._java_label(path)

        if state == "exact":
            message = f"已找到 Java {major} ({label})"
        elif state == "higher":
            message = (
                f"需要 Java {required}，当前将使用 Java "
                f"{major} ({label})"
            )
        elif state == "lower":
            message = (
                f"需要 Java {required}，当前仅有 Java "
                f"{major}，可能导致无法启动"
            )
        else:
            message = f"已找到 Java {major} ({label})"

        return {
            "ok": state in ("exact", "higher", "available"),
            "state": state,
            "required": required,
            "major": major,
            "path": str(path),
            "label": label,
            "message": message,
        }

    def install_java(self, version_id=""):
        status = self.get_java_status(version_id)
        required = int(status.get("required") or 0)

        if not required:
            return status
        if status.get("state") in ("exact", "higher"):
            return status

        try:
            java = self._ensure_java_runtime("", required)
            self._java_candidates_cache = None
            self._java_choice_cache.clear()
            self._java_version_cache.pop(str(java), None)
            return {
                **self.get_java_status(version_id),
                "path": str(java),
                "message": f"Java {required} 已安装",
            }
        except Exception as exc:
            return {
                **status,
                "ok": False,
                "error": str(exc),
            }

    def _find_java(self, required_major=0):
        cached = self._java_choice_cache.get(required_major)
        if (
            cached
            and Path(cached).exists()
            and time.time() - self._java_choice_cache.get(
                f"{required_major}:time",
                time.time(),
            ) < 300
        ):
            return Path(cached)

        records = []

        for candidate in self._java_candidates():
            major = self._java_major_version(candidate)
            if major:
                records.append((major, candidate))

        selected, state = self._select_java(records, required_major)

        if required_major and state == "missing":
            runtime = self._ensure_java_runtime("", required_major)
            if runtime:
                selected = (required_major, runtime)

        if not selected:
            return None

        chosen = selected[1]
        self._java_choice_cache[required_major] = str(chosen)
        self._java_choice_cache[f"{required_major}:time"] = time.time()
        return chosen

    @staticmethod
    def _performance_jvm_args(memory_mb):
        return [
            f"-Xms{min(memory_mb, 2048)}m",
            f"-Xmx{memory_mb}m",
            "-XX:+UseG1GC",
            "-XX:+ParallelRefProcEnabled",
            "-XX:MaxGCPauseMillis=200",
            "-XX:+UnlockExperimentalVMOptions",
            "-XX:+DisableExplicitGC",
            "-XX:G1NewSizePercent=30",
            "-XX:G1MaxNewSizePercent=40",
            "-XX:G1HeapRegionSize=8M",
            "-XX:G1ReservePercent=20",
            "-XX:G1HeapWastePercent=5",
            "-XX:G1MixedGCCountTarget=4",
            "-XX:InitiatingHeapOccupancyPercent=15",
            "-XX:G1MixedGCLiveThresholdPercent=90",
            "-XX:G1RSetUpdatingPauseTimePercent=5",
            "-XX:SurvivorRatio=32",
            "-XX:MaxTenuringThreshold=1",
            "-Dusing.aikars.flags=https://mcflags.emc.gs",
            "-Daikars.new.flags=true",
        ]
