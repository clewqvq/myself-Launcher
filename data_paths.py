import os
import sys
from pathlib import Path


DATA_DIR_NAME = "MinecraftLauncher-Data"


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
