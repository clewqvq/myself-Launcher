import json
import logging
import os
import re
import shlex
import subprocess
import threading
import time
from pathlib import Path

import webview

from core import _hidden_process_kwargs, redact


class LaunchMixin:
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

    def _preflight_snapshot_for(self, info):
        with self._preflight_snapshot_lock:
            snapshot = self._preflight_snapshot

        if (
            not isinstance(snapshot, dict)
            or snapshot.get("expires_at", 0) <= time.time()
        ):
            return None

        snapshot_info = snapshot.get("info")
        if not isinstance(snapshot_info, dict):
            return None

        for key in (
            "version_id",
            "version_json",
            "version_jar",
            "game_root",
            "version_folder",
        ):
            current = str(info.get(key) or "")
            saved = str(snapshot_info.get(key) or "")
            if key in ("version_json", "version_jar", "game_root", "version_folder"):
                try:
                    current = os.path.normcase(os.path.abspath(current))
                    saved = os.path.normcase(os.path.abspath(saved))
                except Exception:
                    pass
            if current != saved:
                return None

        return snapshot

    def _find_snapshot_java(self, snapshot, required_java):
        status = snapshot.get("java_status")
        if not isinstance(status, dict):
            return None
        if int(status.get("required") or 0) != required_java:
            return None

        path_text = str(status.get("path") or "")
        if not path_text:
            return None

        path = Path(path_text)
        if not path.is_file():
            return None

        try:
            major = self._java_major_version(path)
        except Exception:
            return None

        if not major or major != int(status.get("major") or 0):
            return None

        return path

    def _build_launch_command(self, info, version_data=None):
        snapshot = self._preflight_snapshot_for(info)
        version_json = (
            version_data
            if isinstance(version_data, dict)
            else snapshot.get("version_data")
            if (
                isinstance(snapshot, dict)
                and isinstance(snapshot.get("version_data"), dict)
                and snapshot["version_data"]
            )
            else json.loads(
                Path(info["version_json"]).read_text(encoding="utf-8")
            )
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
        java = (
            self._find_snapshot_java(snapshot, required_java)
            if snapshot
            else None
        )
        if not java:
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
            snapshot = self._preflight_snapshot_for(info)
            version_data = (
                snapshot.get("version_data")
                if (
                    isinstance(snapshot, dict)
                    and isinstance(snapshot.get("version_data"), dict)
                    and snapshot["version_data"]
                )
                else json.loads(
                    Path(info["version_json"]).read_text(encoding="utf-8")
                )
            )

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
            args, cwd = self._build_launch_command(
                info,
                version_data=version_data,
            )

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
