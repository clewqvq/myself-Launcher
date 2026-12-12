import json
import os
import sys
import threading
from pathlib import Path

import webview

from core import (
    DownloadState,
    LaunchState,
    PremiumLoginState,
    setup_logging,
)
from settings import SettingsMixin
from auth import AuthMixin
from versions import VersionsMixin
from download import DownloadMixin
from content import ContentMixin
from java import JavaMixin
from launch import LaunchMixin
from crash import CrashMixin
from preflight import PreflightMixin
from modpack import ModpackMixin
from data_paths import (
    ensure_data_dir,
    migrate_legacy_data,
    resolve_data_dir,
)

class Api(
    SettingsMixin,
    AuthMixin,
    VersionsMixin,
    DownloadMixin,
    ContentMixin,
    JavaMixin,
    LaunchMixin,
    CrashMixin,
    PreflightMixin,
    ModpackMixin,
):
    def __init__(self, config_path=None):
        if config_path is None:
            data_dir = migrate_legacy_data(resolve_data_dir())
            config_path = data_dir / "config.json"
        else:
            config_path = Path(config_path)
            data_dir = config_path.parent

        try:
            ensure_data_dir(data_dir)
        except Exception:
            pass

        self.config_path = Path(config_path)
        try:
            setup_logging(self.config_path.parent / "logs")
        except Exception:
            pass
        self.auth_path = (
            self.config_path.parent / "accounts" / "auth.json"
        )
        try:
            if self.auth_path.exists():
                self._secure_auth_file()
        except Exception:
            pass
        self.imported_info = None
        self.launch_state = LaunchState()
        self.download_state = DownloadState()
        self.premium_login_state = PremiumLoginState()
        self._config_cache = None
        self._settings_cache = None
        self._settings_cache_time = 0
        self._settings_cache_lock = threading.Lock()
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
        self._translation_inflight = set()
        self._translation_lock = threading.Lock()
        self._translation_path = (
            self.config_path.parent / "translations.json"
        )
        self._translation_loaded = False
        self._content_search_cache = {}
        self._content_disk_cache = None
        self._content_version_cache = {}
        self._content_version_disk_cache = None
        self._modrinth_versions_cache = {}
        self._curseforge_files_cache = {}
        self._loader_cache = {}
        self._java_version_cache = {}
        self._java_version_cache_loaded = False
        self._java_version_cache_lock = threading.Lock()
        self._java_choice_cache = {}
        self._java_candidates_cache = None
        self._java_candidates_cache_time = 0
        self._preflight_snapshot = None
        self._preflight_snapshot_lock = threading.Lock()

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
