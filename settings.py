import re
import shutil
import time
from pathlib import Path

import webview

from core import _image_data_uri


class SettingsMixin:
    @staticmethod
    def _setting_number(value, minimum, maximum, default, decimals=0):
        try:
            number = float(value)
        except (TypeError, ValueError):
            number = default

        number = max(minimum, min(maximum, number))
        return round(number, decimals) if decimals else int(round(number))

    @staticmethod
    def _setting_choice(value, allowed, default):
        return value if value in allowed else default

    def _normalize_visual_settings(self, values):
        return {
            "button_opacity": self._setting_number(
                values.get("button_opacity"),
                0.4,
                1.0,
                0.85,
                2,
            ),
            "panel_opacity": self._setting_number(
                values.get("panel_opacity"),
                0.3,
                0.95,
                0.65,
                2,
            ),
            "panel_blur": self._setting_number(
                values.get("panel_blur"),
                0,
                30,
                18,
            ),
            "shadow_strength": self._setting_choice(
                values.get("shadow_strength"),
                ("soft", "standard", "strong"),
                "standard",
            ),
            "corner_radius": self._setting_choice(
                values.get("corner_radius"),
                ("small", "medium", "large"),
                "medium",
            ),
            "accent_color": (
                str(values.get("accent_color") or "").lower()
                if re.fullmatch(
                    r"#[0-9a-fA-F]{6}",
                    str(values.get("accent_color") or ""),
                )
                else "#58a9f2"
            ),
            "motion_speed": self._setting_choice(
                values.get("motion_speed"),
                ("slow", "normal", "fast"),
                "normal",
            ),
            "reduce_motion": bool(values.get("reduce_motion")),
            "wallpaper_dim": self._setting_number(
                values.get("wallpaper_dim"),
                0,
                80,
                0,
            ),
            "wallpaper_blur": self._setting_number(
                values.get("wallpaper_blur"),
                0,
                20,
                0,
            ),
            "background_tone": self._setting_choice(
                values.get("background_tone"),
                ("cool", "neutral", "warm"),
                "cool",
            ),
        }

    def _settings_defaults(self):
        return {
            "java_path": "",
            "memory_mb": 4096,
            "default_version": "",
            "minimize_on_launch": False,
            "auto_select_last_folder": True,
            "dark_mode": False,
            "wallpaper_path": "",
            "button_opacity": 0.85,
            "panel_opacity": 0.65,
            "panel_blur": 18,
            "shadow_strength": "standard",
            "corner_radius": "medium",
            "accent_color": "#58a9f2",
            "motion_speed": "normal",
            "reduce_motion": False,
            "wallpaper_dim": 0,
            "wallpaper_blur": 0,
            "background_tone": "cool",
        }

    def _get_settings(self):
        now = time.time()
        cached = self._settings_cache

        if cached and now - self._settings_cache_time < 3:
            return dict(cached)

        with self._settings_cache_lock:
            now = time.time()
            cached = self._settings_cache
            if cached and now - self._settings_cache_time < 3:
                return dict(cached)

            defaults = self._settings_defaults()
            saved = self._read_config().get("settings")

            if isinstance(saved, dict):
                defaults.update(saved)

            defaults.update(self._normalize_visual_settings(defaults))
            defaults["memory_mb"] = max(
                512,
                min(16384, int(defaults.get("memory_mb") or 4096)),
            )
            self._settings_cache = defaults
            self._settings_cache_time = now
            return dict(defaults)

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
        saved.update(self._normalize_visual_settings(settings))
        data = self._read_config()
        data["settings"] = saved
        self._write_config(data)
        with self._settings_cache_lock:
            self._settings_cache = None
            self._settings_cache_time = 0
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
