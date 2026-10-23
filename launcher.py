import json
import os
import sys
from pathlib import Path

import webview

from core import *
from settings import SettingsMixin
from auth import AuthMixin
from versions import VersionsMixin
from download import DownloadMixin
from content import ContentMixin
from java import JavaMixin

class Api(SettingsMixin, AuthMixin, VersionsMixin, DownloadMixin, ContentMixin, JavaMixin):
    def __init__(self, config_path=None):
        if config_path is None:
            base = Path(os.environ.get("APPDATA") or Path.home())
            config_path = base / "MinecraftLauncher" / "config.json"

        self.config_path = Path(config_path)
        try:
            setup_logging(self.config_path.parent / "logs")
        except Exception:
            pass
        self.auth_path = (
            self.config_path.parent / "accounts" / "auth.json"
        )
        self.imported_info = None
        self.launch_state = LaunchState()
        self.download_state = DownloadState()
        self.premium_login_state = PremiumLoginState()
        self._config_cache = None
        self._avatar_uri_cache = {}
        self._wallpaper_uri_cache = {}
        self._account_payload_cache = None
        self._version_cache = {}
        self._manifest_cache = None
        self._manifest_cache_time = 0
        self._manifest_refreshing = False
        self._translation_cache = {}
        self._query_translation_cache = {}
        self._translation_misses = set()
        self._translation_path = (
            self.config_path.parent / "translations.json"
        )
        self._translation_loaded = False
        self._content_search_cache = {}
        self._content_disk_cache = None
        self._loader_cache = {}
        self._java_version_cache = {}
        self._java_choice_cache = {}
        self._java_candidates_cache = None
        self._java_candidates_cache_time = 0

    def _read_config(self):
        if self._config_cache is not None:
            return self._config_cache

        try:
            self._config_cache = json.loads(
                self.config_path.read_text(encoding="utf-8")
            )
            return self._config_cache
        except Exception:
            self._config_cache = {}
            return self._config_cache

    def _write_config(self, data):
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.config_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        self._config_cache = data

    @staticmethod
    def _library_allowed(library):
        rules = library.get("rules")

        if not rules:
            return True

        allowed = False

        for rule in rules:
            os_name = (rule.get("os") or {}).get("name")
            if os_name and os_name != "windows":
                continue
            allowed = rule.get("action") == "allow"

        return allowed

    def _build_launch_command(self, info):
        version_json = json.loads(
            Path(info["version_json"]).read_text(encoding="utf-8")
        )
        libraries_root = Path(info["libraries_root"])
        classpath = [info["version_jar"]]

        for library in version_json.get("libraries", []):
            if not self._library_allowed(library):
                continue

            name_parts = str(library.get("name", "")).split(":")
            if (
                len(name_parts) > 3
                and name_parts[3].startswith("natives-")
            ):
                continue

            artifact_path = (
                library.get("downloads", {}).get("artifact", {}).get("path")
            )

            if artifact_path:
                library_file = libraries_root / artifact_path
            else:
                if len(name_parts) < 3:
                    continue

                group, artifact, version = name_parts[:3]
                file_name = f"{artifact}-{version}"

                if len(name_parts) > 3 and name_parts[3]:
                    file_name += f"-{name_parts[3]}"

                artifact_path = (
                    f"{group.replace('.', '/')}/{artifact}/{version}/{file_name}.jar"
                )
                library_file = libraries_root / artifact_path

            if not library_file.exists():
                continue

            classpath.append(str(library_file))

        required_java = int(
            (version_json.get("javaVersion") or {}).get(
                "majorVersion"
            )
            or 0
        )
        java = self._find_java(required_java)
        if not java:
            raise RuntimeError("未找到可用的 Java")

        memory_mb = self._get_settings().get("memory_mb", 4096)
        natives = info["natives"]
        premium_account = self._refresh_premium_account()

        if premium_account:
            username = premium_account.get("display_name") or info["username"]
            profile_id = premium_account.get("uuid") or info["uuid"]
            access_token = premium_account.get("access_token", "0")
            client_id = ""
            xuid = ""
            user_type = "msa"
        else:
            username = info["username"]
            profile_id = info["uuid"]
            access_token = "0"
            client_id = info["uuid"]
            xuid = ""
            user_type = "legacy"

        variables = {
            "auth_player_name": username,
            "version_name": info["version_id"],
            "game_directory": info["version_folder"],
            "assets_root": info["assets_root"],
            "game_assets": info["assets_root"],
            "assets_index_name": info["asset_index"],
            "auth_uuid": profile_id,
            "auth_access_token": access_token,
            "auth_session": access_token,
            "clientid": client_id,
            "auth_xuid": xuid,
            "user_type": user_type,
            "version_type": "release",
            "natives_directory": natives,
            "launcher_name": "MinecraftLauncher",
            "launcher_version": "1.0",
            "classpath": os.pathsep.join(classpath),
            "classpath_separator": os.pathsep,
            "library_directory": str(libraries_root),
            "resolution_width": "854",
            "resolution_height": "480",
        }
        arguments = version_json.get("arguments") or {}
        has_modern_arguments = bool(
            arguments.get("jvm") or arguments.get("game")
        )

        if has_modern_arguments:
            jvm_args = self._resolve_version_arguments(
                arguments.get("jvm", []),
                variables,
            )
            game_args = self._resolve_version_arguments(
                arguments.get("game", []),
                variables,
            )

            if (
                "forge" in str(info["version_id"]).lower()
                or "forge" in str(info["main_class"]).lower()
            ):
                jvm_args.insert(
                    0,
                    f"-DlegacyClassPath={os.pathsep.join(classpath)}",
                )

            return [
                str(java),
                *self._performance_jvm_args(memory_mb),
                *jvm_args,
                info["main_class"],
                *game_args,
            ], Path(info["version_folder"])

        minecraft_arguments = version_json.get("minecraftArguments")
        if minecraft_arguments:
            game_args = [
                self._expand_version_argument(
                    value,
                    variables,
                )
                for value in shlex.split(minecraft_arguments)
            ]
            return [
                str(java),
                *self._performance_jvm_args(memory_mb),
                f"-Djava.library.path={natives}",
                f"-Djna.tmpdir={natives}",
                f"-Dorg.lwjgl.system.SharedLibraryExtractPath={natives}",
                f"-Dio.netty.native.workdir={natives}",
                "-cp",
                os.pathsep.join(classpath),
                info["main_class"],
                *game_args,
            ], Path(info["version_folder"])

        if (
            "forge" in str(info["version_id"]).lower()
            or "forge" in str(info["main_class"]).lower()
        ):
            raise RuntimeError("Forge 版本缺少启动参数")

        args = [
            str(java),
            *self._performance_jvm_args(memory_mb),
            f"-Djava.library.path={natives}",
            f"-Djna.tmpdir={natives}",
            f"-Dorg.lwjgl.system.SharedLibraryExtractPath={natives}",
            f"-Dio.netty.native.workdir={natives}",
            "-Dminecraft.launcher.brand=MinecraftLauncher",
            "-Dminecraft.launcher.version=1.0",
            "-cp",
            os.pathsep.join(classpath),
            "-DFabricMcEmu= net.minecraft.client.main.Main ",
            info["main_class"],
            "--username",
            username,
            "--version",
            info["version_id"],
            "--gameDir",
            info["version_folder"],
            "--assetsDir",
            info["assets_root"],
            "--assetIndex",
            info["asset_index"],
            "--uuid",
            profile_id,
            "--accessToken",
            access_token,
            "--clientId",
            client_id,
            "--xuid",
            xuid,
            "--userType",
            user_type,
            "--versionType",
            "release",
        ]

        return args, Path(info["version_folder"])

    @staticmethod
    def _rules_allow(rules):
        if not rules:
            return True

        allowed = False

        for rule in rules:
            os_rule = rule.get("os") or {}
            os_name = os_rule.get("name")
            if os_name and os_name != "windows":
                continue

            arch = os_rule.get("arch")
            if arch and arch not in ("x86_64", "amd64"):
                continue

            features = rule.get("features") or {}
            if any(bool(value) for value in features.values()):
                continue

            allowed = rule.get("action") == "allow"

        return allowed

    @staticmethod
    def _expand_version_argument(value, variables):
        return re.sub(
            r"\$\{([^}]+)\}",
            lambda match: str(
                variables.get(match.group(1), "")
            ),
            str(value),
        )

    def _resolve_version_arguments(self, arguments, variables):
        result = []

        for argument in arguments or []:
            if isinstance(argument, str):
                result.append(
                    self._expand_version_argument(
                        argument,
                        variables,
                    )
                )
                continue

            if not isinstance(argument, dict):
                continue
            if not self._rules_allow(argument.get("rules")):
                continue

            values = argument.get("value", [])
            if isinstance(values, str):
                values = [values]

            for value in values:
                result.append(
                    self._expand_version_argument(
                        value,
                        variables,
                    )
                )

        return result

    def launch_game(self):
        info = self.imported_info or self._load_imported_info()

        if not info:
            return {"ok": False, "message": "请先导入文件夹"}

        if self.launch_state.process and self.launch_state.process.poll() is None:
            return {"ok": False, "message": "游戏已经在启动"}

        self.imported_info = info
        self.launch_state.reset_log()
        self.launch_state.set_state("launching")
        self.launch_state.update(2, "准备启动")
        thread = threading.Thread(
            target=self._launch_worker,
            args=(info,),
            daemon=True,
        )
        thread.start()

        return {"ok": True}

    def stop_game(self):
        process = self.launch_state.process

        if process is None or process.poll() is not None:
            return {"ok": False, "message": "游戏未在运行"}

        self.launch_state.set_state("stopping")
        self.launch_state.update(95, "正在关闭游戏")
        thread = threading.Thread(
            target=self._stop_worker,
            args=(process,),
            daemon=True,
        )
        thread.start()

        return {"ok": True}

    def _stop_worker(self, process):
        try:
            process.terminate()

            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
        except Exception:
            try:
                process.kill()
            except Exception:
                pass

        self.launch_state.set_state("stopped")
        self.launch_state.update(0, "游戏已关闭")

    def get_launch_status(self):
        snapshot = self.launch_state.snapshot()
        if (
            snapshot["state"] == "running"
            and not snapshot["running"]
        ):
            self.launch_state.set_state("stopped")
            snapshot["state"] = "stopped"
        return snapshot

    def get_launch_log(self):
        return self.launch_state.get_log()

    def _stream_process_output(self, process, log_path):
        try:
            logger = logging.getLogger("launcher.game")

            for line in process.stdout:
                raw_line = line.rstrip()
                self.launch_state.append_log(raw_line)
                logger.info("%s", redact(raw_line))
        except Exception as exc:
            self.launch_state.append_log(f"[launcher] 日志读取失败：{exc}")

    def _launch_worker(self, info):
        try:
            self.launch_state.set_state("launching")
            self.launch_state.update(8, "正在解析版本配置")
            json.loads(Path(info["version_json"]).read_text(encoding="utf-8"))

            self.launch_state.update(20, "正在检查游戏文件")
            for key in (
                "version_jar",
                "game_root",
                "libraries_root",
                "assets_root",
                "natives",
            ):
                if not Path(info[key]).exists():
                    raise RuntimeError(f"缺少必要文件：{info[key]}")

            self.launch_state.update(45, "正在构建启动参数")
            args, cwd = self._build_launch_command(info)

            self.launch_state.update(75, "正在启动 Minecraft")
            log_path = self.config_path.parent / "logs" / "latest.log"
            logging.getLogger("launcher.game").info(
                "===== %s | %s =====",
                info.get("display_name")
                or info.get("version_id")
                or "unknown",
                time.strftime("%Y-%m-%d %H:%M:%S"),
            )
            process_kwargs = _hidden_process_kwargs()

            process = subprocess.Popen(
                args,
                cwd=str(cwd),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                text=True,
                encoding="utf-8",
                errors="replace",
                **process_kwargs,
            )

            self.launch_state.set_process(process)
            self.launch_state.set_state("running")
            self.launch_state.update(100, "游戏已启动")

            if self._get_settings().get("minimize_on_launch"):
                try:
                    webview.windows[0].minimize()
                except Exception:
                    pass

            threading.Thread(
                target=self._stream_process_output,
                args=(process, log_path),
                daemon=True,
            ).start()
        except Exception as exc:
            self.launch_state.set_state("stopped")
            self.launch_state.update(0, "启动失败", str(exc))
















def resource_path(relative_path):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relative_path)


if __name__ == "__main__":
    api = Api()

    webview.create_window(
        "Minecraft Launcher",
        resource_path("index.html"),
        width=1280,
        height=720,
        min_size=(960, 640),
        background_color="#ffffff",
        js_api=api,
    )
    webview.start()
