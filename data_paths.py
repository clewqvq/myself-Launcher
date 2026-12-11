import json
import os
import shutil
import sys
from pathlib import Path


DATA_DIR_NAME = "MinecraftLauncher-Data"
DATA_MARKER_NAME = "launcher-data.json"
MIGRATION_SUFFIX = ".migrating"


def _legacy_data_dir():
    base = Path(os.environ.get("APPDATA") or Path.home())
    return (base / "MinecraftLauncher").resolve()


def _program_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def _is_usable(path):
    try:
        if path.exists():
            return path.is_dir() and os.access(path, os.W_OK)
        probe = path.parent
        while not probe.exists() and probe != probe.parent:
            probe = probe.parent
        return probe.is_dir() and os.access(probe, os.W_OK)
    except OSError:
        return False


def resolve_data_dir():
    requested = os.environ.get("MCL_DATA_DIR")
    if requested:
        candidate = Path(requested).expanduser().resolve()
    else:
        candidate = _program_dir().parent / DATA_DIR_NAME

    return candidate if _is_usable(candidate) else _legacy_data_dir()


def resolve_config_path():
    return resolve_data_dir() / "config.json"


def _write_marker(directory):
    (directory / DATA_MARKER_NAME).write_text(
        json.dumps({"version": 1}, indent=2),
        encoding="utf-8",
    )


def _remap_config_paths(value, old_root, new_root):
    old_root = old_root.resolve()
    new_root = new_root.resolve()

    if isinstance(value, dict):
        return {
            key: _remap_config_paths(item, old_root, new_root)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [
            _remap_config_paths(item, old_root, new_root)
            for item in value
        ]
    if not isinstance(value, str):
        return value

    try:
        path = Path(value)
        if not path.is_absolute():
            return value
        relative = path.resolve().relative_to(old_root)
    except (OSError, ValueError):
        return value

    return str(new_root / relative)


def migrate_legacy_data(data_dir):
    data_dir = Path(data_dir).resolve()
    legacy_dir = _legacy_data_dir()
    marker = data_dir / DATA_MARKER_NAME

    if marker.exists():
        return data_dir

    if data_dir == legacy_dir:
        try:
            data_dir.mkdir(parents=True, exist_ok=True)
            _write_marker(data_dir)
            return data_dir
        except Exception:
            return legacy_dir

    legacy_config = legacy_dir / "config.json"
    if not legacy_config.is_file():
        try:
            data_dir.mkdir(parents=True, exist_ok=True)
            _write_marker(data_dir)
            return data_dir
        except Exception:
            return legacy_dir

    temp_dir = data_dir.with_name(data_dir.name + MIGRATION_SUFFIX)
    try:
        if temp_dir.exists():
            shutil.rmtree(temp_dir)
        if data_dir.exists():
            if any(data_dir.iterdir()):
                return legacy_dir
            data_dir.rmdir()

        data_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(legacy_dir, temp_dir)

        config_path = temp_dir / "config.json"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        config = _remap_config_paths(config, legacy_dir, data_dir)
        config_path.write_text(
            json.dumps(config, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        _write_marker(temp_dir)
        temp_dir.rename(data_dir)
        return data_dir
    except Exception:
        try:
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
        except Exception:
            pass
        return legacy_dir
