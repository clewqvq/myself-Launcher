import json
import os
import re
import time
from pathlib import Path

import webview


class VersionsMixin:
    def _normalize_folder_entry(self, folder):
        folder = dict(folder)
        folder["selected_version_id"] = (
            folder.get("selected_version_id")
            or folder.get("version_id")
            or ""
        )

        names = folder.get("version_names")
        names = dict(names) if isinstance(names, dict) else {}
        version_id = folder.get("version_id")

        if version_id and not names.get(version_id):
            names[version_id] = (
                folder.get("display_name")
                or version_id
            )

        folder["version_names"] = names
        folder["display_name"] = (
            names.get(folder["selected_version_id"])
            or names.get(version_id or "")
            or folder.get("display_name")
            or folder.get("version_id")
            or ""
        )
        return folder

    def _get_imported_folders(self, data):
        folders = data.get("imported_folders")

        if isinstance(folders, list):
            return [self._normalize_folder_entry(folder) for folder in folders]

        legacy = data.get("imported")

        if isinstance(legacy, dict):
            legacy = dict(legacy)
            legacy.setdefault(
                "source_folder",
                legacy.get("game_root") or legacy.get("version_folder") or "",
            )
            return [self._normalize_folder_entry(legacy)]

        return []

    def _migrate_imported_list(self, data):
        changed = False
        raw_folders = data.get("imported_folders")
        folders = self._get_imported_folders(data)

        if raw_folders != folders:
            data["imported_folders"] = folders
            changed = True

        if not data.get("selected_folder") and folders:
            data["selected_folder"] = folders[0].get("source_folder", "")
            changed = True

        if changed:
            self._write_config(data)

        return data

    def _find_imported_entry(self, data, source_folder):
        target = os.path.normcase(str(Path(source_folder).resolve()))

        for folder in self._get_imported_folders(data):
            source = folder.get("source_folder", "")
            if source and os.path.normcase(str(source)) == target:
                return folder

        return None

    def _upsert_imported(self, info):
        info = self._normalize_folder_entry(info)
        data = self._read_config()
        data = self._migrate_imported_list(data)
        folders = data.get("imported_folders", [])
        target = os.path.normcase(str(info["source_folder"]))
        replaced = False

        for index, folder in enumerate(folders):
            source = folder.get("source_folder", "")
            if source and os.path.normcase(str(source)) == target:
                folders[index] = info
                replaced = True
                break

        if not replaced:
            folders.append(info)

        data["imported_folders"] = folders
        data["selected_folder"] = info["source_folder"]
        data["version"] = info.get("display_name") or info.get("version_id")
        self._write_config(data)

    def load_version(self):
        data = self._migrate_imported_list(self._read_config())
        folders = data.get("imported_folders", [])
        selected = data.get("selected_folder")

        for folder in folders:
            if folder.get("source_folder") == selected:
                version_id = (
                    folder.get("selected_version_id")
                    or folder.get("version_id")
                )
                names = folder.get("version_names", {})
                value = (
                    names.get(version_id or "")
                    or folder.get("display_name")
                    or folder.get("version_id")
                )
                if value:
                    return value

        value = data.get("version")

        if isinstance(value, str) and value.strip():
            return value.strip()

        default_version = self._get_settings().get("default_version")
        if default_version:
            return str(default_version)

        return None

    def save_version(self, value):
        data = self._read_config()
        data = self._migrate_imported_list(data)
        value = str(value)
        selected = data.get("selected_folder")

        for folder in data.get("imported_folders", []):
            if folder.get("source_folder") == selected:
                version_id = (
                    folder.get("selected_version_id")
                    or folder.get("version_id")
                )
                names = folder.get("version_names", {})
                if version_id:
                    names[version_id] = value
                    folder["version_names"] = names
                folder["display_name"] = value

        data["version"] = value
        self._write_config(data)
        return True

    def _load_imported_info(self):
        if not self._get_settings().get("auto_select_last_folder", True):
            return self.imported_info

        data = self._migrate_imported_list(self._read_config())
        folders = data.get("imported_folders", [])
        selected = data.get("selected_folder")

        for folder in folders:
            if folder.get("source_folder") == selected:
                return folder

        if folders:
            return folders[0]

        legacy = data.get("imported")
        return legacy if isinstance(legacy, dict) else None

    def get_imported_folders(self):
        data = self._migrate_imported_list(self._read_config())
        folders = data.get("imported_folders", [])
        selected = data.get("selected_folder") or ""

        return {
            "ok": True,
            "selected_folder": selected,
            "folders": [
                {
                    "source_folder": folder.get("source_folder", ""),
                    "folder_name": Path(
                        folder.get("source_folder", "")
                    ).name
                    or folder.get("display_name", "")
                    or folder.get("version_id", ""),
                    "version_id": folder.get("version_id", ""),
                    "selected_version_id": folder.get(
                        "selected_version_id"
                    )
                    or folder.get("version_id", ""),
                    "display_name": folder.get("display_name")
                    or folder.get("version_id", ""),
                }
                for folder in folders
            ],
        }

    def _discover_versions(self, selected):
        selected = Path(selected).resolve()
        cache_key = str(selected)
        version_root = selected / "versions"
        if selected.name == "versions":
            version_root = selected
        signature = []
        for folder in (selected, version_root):
            try:
                signature.append(
                    (str(folder), folder.stat().st_mtime_ns)
                )
            except Exception:
                signature.append((str(folder), None))
        signature = tuple(signature)
        cached = self._version_cache.get(cache_key)

        if (
            cached
            and time.time() - cached[0] < 30
            and len(cached) > 2
            and cached[2] == signature
        ):
            return cached[1]

        candidates = []

        def add_candidate(folder):
            folder = Path(folder)
            if not folder.is_dir():
                return

            for json_path in folder.glob("*.json"):
                jar_path = folder / f"{json_path.stem}.jar"
                if jar_path.exists():
                    try:
                        data = json.loads(
                            json_path.read_text(encoding="utf-8")
                        )
                    except Exception:
                        data = {}
                    candidates.append((folder, json_path, jar_path, data))

        add_candidate(selected)

        if version_root.is_dir():
            for child in version_root.iterdir():
                add_candidate(child)

        candidates.sort(key=lambda candidate: candidate[0].name.lower())
        self._version_cache[cache_key] = (
            time.time(),
            candidates,
            signature,
        )
        return candidates

    def _discover_version_folder(self, selected, preferred_version=None):
        candidates = self._discover_versions(selected)

        if not candidates:
            return None

        for folder, json_path, jar_path, data in candidates:
            if preferred_version and data.get("id") == preferred_version:
                return folder, json_path, jar_path, data

        return max(
            candidates,
            key=lambda candidate: candidate[1].stat().st_mtime_ns,
        )

    def _read_account(self, game_root):
        username = "Player"
        profile_id = "00000000-0000-0000-0000-000000000000"

        try:
            data = json.loads(
                (game_root / "launcher_profiles.json").read_text(encoding="utf-8")
            )
            auth_database = data.get("authenticationDatabase", {})

            for account in auth_database.values():
                if account.get("username"):
                    username = account["username"]

                profiles = account.get("profiles", {})
                for uid, profile in profiles.items():
                    if profile.get("displayName"):
                        username = profile["displayName"]
                    profile_id = uid

            selected_user = data.get("selectedUser", {})
            if selected_user.get("profile"):
                profile_id = selected_user["profile"]
        except Exception:
            pass

        return username, profile_id

    def import_folder(self):
        try:
            selected = webview.windows[0].create_file_dialog(
                webview.FileDialog.FOLDER,
                directory=str(Path.home()),
            )
        except Exception as exc:
            return {"ok": False, "message": f"无法打开文件夹选择器：{exc}"}

        if not selected:
            return {"ok": False, "message": "未选择文件夹"}

        return self.import_path(Path(selected[0]))

    def _build_import_info(
        self,
        selected,
        version_id=None,
        preferred_version=None,
    ):
        selected = Path(selected).resolve()
        found = None

        if version_id is not None:
            for (
                version_folder,
                version_json_path,
                version_jar_path,
                version_data,
            ) in self._discover_versions(selected):
                candidate_id = (
                    version_data.get("id")
                    or version_json_path.stem
                )
                if candidate_id == version_id:
                    found = (
                        version_folder,
                        version_json_path,
                        version_jar_path,
                        version_data,
                    )
                    break
        else:
            found = self._discover_version_folder(
                selected,
                preferred_version,
            )

        if not found:
            return None

        version_folder, version_json_path, version_jar_path, version_data = found
        version_id = version_data.get("id") or version_json_path.stem

        if version_folder.parent.name == "versions":
            game_root = version_folder.parent.parent
        elif selected.name == "versions":
            game_root = selected.parent
        elif (selected / "versions").is_dir():
            game_root = selected
        else:
            game_root = selected

        game_root = Path(game_root).resolve()
        libraries_root = game_root / "libraries"
        assets_root = game_root / "assets"
        natives = version_folder / f"{version_id}-natives"

        if not natives.is_dir():
            natives = version_folder / "natives"

        asset_index = (
            version_data.get("assets")
            or version_data.get("assetIndex", {}).get("id")
            or "legacy"
        )
        username, profile_id = self._read_account(game_root)

        return {
            "source_folder": str(selected),
            "version_id": version_id,
            "game_version": self._minecraft_version(
                version_data,
                version_id,
            ),
            "version_folder": str(version_folder),
            "version_json": str(version_json_path),
            "version_jar": str(version_jar_path),
            "game_root": str(game_root),
            "libraries_root": str(libraries_root),
            "assets_root": str(assets_root),
            "asset_index": asset_index,
            "natives": str(natives),
            "main_class": version_data.get(
                "mainClass", "net.minecraft.client.main.Main"
            ),
            "username": username,
            "uuid": profile_id,
            "display_name": version_id,
        }

    def _prepare_folder_entry(
        self,
        info,
        existing,
        selected_version_id=None,
    ):
        names = dict(existing.get("version_names", {})) if existing else {}
        version_id = info["version_id"]

        if not names.get(version_id):
            names[version_id] = (
                existing.get("display_name")
                if existing
                and existing.get("version_id") == version_id
                and existing.get("display_name")
                else version_id
            )

        if selected_version_id is None:
            selected_version_id = version_id
            if (
                existing
                and existing.get("selected_version_id") == version_id
            ):
                selected_version_id = existing["selected_version_id"]

        info["version_names"] = names
        info["selected_version_id"] = selected_version_id
        info["display_name"] = (
            names.get(selected_version_id)
            or names.get(version_id)
            or version_id
        )
        return info

    def import_path(self, selected):
        selected = Path(selected).resolve()
        data = self._read_config()
        existing = self._find_imported_entry(data, selected)
        preferred_version = (
            existing.get("selected_version_id")
            or existing.get("version_id")
            if existing
            else None
        )
        info = self._build_import_info(
            selected,
            preferred_version=preferred_version,
        )

        if not info:
            return {
                "ok": False,
                "message": "未找到游戏版本配置，请选择包含 versions 或版本 json+jar 的文件夹",
            }

        info = self._prepare_folder_entry(info, existing)

        self._upsert_imported(info)
        self.imported_info = info
        return {
            **info,
            "ok": True,
            "message": f"已导入 {info['display_name']}",
        }

    def select_folder(self, source_folder):
        selected = Path(source_folder).resolve()
        data = self._read_config()
        existing = self._find_imported_entry(data, selected)
        preferred_version = (
            existing.get("selected_version_id")
            or existing.get("version_id")
            if existing
            else None
        )
        info = self._build_import_info(
            selected,
            preferred_version=preferred_version,
        )

        if not info:
            return {
                "ok": False,
                "message": "未找到游戏版本配置，请选择包含 versions 或版本 json+jar 的文件夹",
            }

        info = self._prepare_folder_entry(info, existing)

        self._upsert_imported(info)
        self.imported_info = info
        return {
            **info,
            "ok": True,
            "message": f"已切换到 {info['display_name']}",
        }

    def get_versions(self, source_folder):
        selected = Path(source_folder).resolve()
        data = self._migrate_imported_list(self._read_config())
        existing = self._find_imported_entry(data, selected)
        names = dict(existing.get("version_names", {})) if existing else {}
        selected_version_id = (
            existing.get("selected_version_id")
            or existing.get("version_id")
            if existing
            else ""
        )

        versions = []
        selected_game_version = ""

        for (
            version_folder,
            version_json_path,
            _version_jar_path,
            version_data,
        ) in self._discover_versions(selected):
            version_id = (
                version_data.get("id")
                or version_json_path.stem
            )
            game_version = self._minecraft_version(
                version_data,
                version_id,
            )
            if version_id == selected_version_id:
                selected_game_version = game_version
            versions.append(
                {
                    "version_id": version_id,
                    "game_version": game_version,
                    "version_folder": str(version_folder),
                    "display_name": names.get(version_id, version_id),
                }
            )

        if not selected_game_version and versions:
            selected_game_version = versions[0]["game_version"]

        return {
            "ok": True,
            "selected_version_id": selected_version_id or "",
            "game_version": selected_game_version,
            "versions": versions,
        }

    def select_version(self, source_folder, version_id):
        selected = Path(source_folder).resolve()
        data = self._read_config()
        existing = self._find_imported_entry(data, selected)

        if not existing:
            return {"ok": False, "message": "请先导入该文件夹"}

        info = self._build_import_info(
            selected,
            version_id=version_id,
        )

        if not info:
            return {
                "ok": False,
                "message": "未找到该游戏版本，请确认版本 json 和 jar 仍然存在",
            }

        info = self._prepare_folder_entry(
            info,
            existing,
            selected_version_id=version_id,
        )
        self._upsert_imported(info)
        self.imported_info = info
        return {
            **info,
            "ok": True,
            "message": f"已切换到 {info['display_name']}",
        }

    @staticmethod
    def _minecraft_version(version_data, version_id):
        for key in ("clientVersion", "inheritsFrom"):
            value = str(version_data.get(key) or "").strip()
            if value:
                return value

        match = re.search(r"\d+\.\d+(?:\.\d+)?", str(version_id or ""))
        return match.group(0) if match else str(version_id or "")
