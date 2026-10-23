from core import *  # noqa: F401,F403


class SettingsMixin:
    def _settings_defaults(self):
        return {
            "java_path": "",
            "memory_mb": 4096,
            "default_version": "",
            "minimize_on_launch": False,
            "auto_select_last_folder": True,
            "dark_mode": False,
            "wallpaper_path": "",
        }

    def _get_settings(self):
        defaults = self._settings_defaults()
        saved = self._read_config().get("settings")

        if isinstance(saved, dict):
            defaults.update(saved)

        defaults["memory_mb"] = max(
            512,
            min(16384, int(defaults.get("memory_mb") or 4096)),
        )
        return defaults

    def _wallpaper_uri(self, wallpaper_path):
        path = Path(wallpaper_path)

        try:
            stat = path.stat()
            key = (
                str(path),
                stat.st_mtime_ns,
                stat.st_size,
            )
        except Exception:
            key = str(path)

        cached = self._wallpaper_uri_cache.get(key)
        if cached is not None:
            return cached

        uri = _image_data_uri(path)
        self._wallpaper_uri_cache[key] = uri
        return uri

    def get_settings(self):
        settings = self._get_settings()
        wallpaper_path = settings.get("wallpaper_path") or ""
        wallpaper_uri = ""
        wallpaper_name = ""

        if wallpaper_path and Path(wallpaper_path).exists():
            wallpaper_uri = self._wallpaper_uri(wallpaper_path)
            wallpaper_name = Path(wallpaper_path).name

        settings.update(
            {
                "wallpaper_uri": wallpaper_uri,
                "wallpaper_name": wallpaper_name,
            }
        )
        return {**settings, "ok": True}

    def save_settings(self, settings):
        if not isinstance(settings, dict):
            return {"ok": False, "message": "设置数据无效"}

        saved = {
            "java_path": str(settings.get("java_path") or "").strip(),
            "memory_mb": max(
                512,
                min(16384, int(settings.get("memory_mb") or 4096)),
            ),
            "default_version": str(
                settings.get("default_version") or ""
            ).strip(),
            "minimize_on_launch": bool(
                settings.get("minimize_on_launch")
            ),
            "auto_select_last_folder": bool(
                settings.get("auto_select_last_folder", True)
            ),
            "dark_mode": bool(settings.get("dark_mode")),
            "wallpaper_path": str(
                settings.get("wallpaper_path") or ""
            ).strip(),
        }
        data = self._read_config()
        data["settings"] = saved
        self._write_config(data)
        self._wallpaper_uri_cache.clear()
        self._java_choice_cache.clear()
        self._java_candidates_cache = None
        return {**saved, "ok": True, "message": "设置已保存"}

    def browse_java(self):
        try:
            selected = webview.windows[0].create_file_dialog(
                webview.FileDialog.OPEN,
                file_types=("Java 可执行文件 (*.exe)",),
            )
        except Exception as exc:
            return {"ok": False, "message": f"无法打开文件选择器：{exc}"}

        if not selected:
            return {"ok": False, "message": "未选择 Java"}

        return {
            "ok": True,
            "java_path": str(Path(selected[0]).resolve()),
        }

    def browse_wallpaper(self):
        try:
            selected = webview.windows[0].create_file_dialog(
                webview.FileDialog.OPEN,
                file_types=(
                    "图片文件 (*.png;*.jpg;*.jpeg;*.webp;*.gif;*.bmp)",
                ),
            )
        except Exception as exc:
            return {"ok": False, "message": f"无法打开图片选择器：{exc}"}

        if not selected:
            return {"ok": False, "message": "未选择图片"}

        source = Path(selected[0])
        suffix = source.suffix.lower() or ".png"
        allowed = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}

        if suffix not in allowed:
            return {"ok": False, "message": "不支持的图片格式"}

        target = self.config_path.parent / f"wallpaper{suffix}"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        self._wallpaper_uri_cache.clear()

        return {
            "ok": True,
            "wallpaper_path": str(target),
            "wallpaper_name": source.name,
            "wallpaper_uri": self._wallpaper_uri(target),
        }
