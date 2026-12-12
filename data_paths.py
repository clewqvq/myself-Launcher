import json
import os
import shutil
import sys
from pathlib import Path


DATA_DIR_NAME = "MinecraftLauncher-Data"
DATA_MARKER_NAME = "launcher-data.json"
MIGRATION_SUFFIX = ".migrating"
CURRENT_SCHEMA_VERSION = 1
MIGRATIONS = {}
DATA_SUBDIRS = (
    "accounts",
    "cache",
    "logs",
    "runtime",
    "trash",
    "minecraft",
)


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


def _write_json_atomic(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(path.name + ".tmp")
    temp_path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    os.replace(temp_path, path)


def _write_marker(directory, schema_version=None, data_root=None):
    _write_json_atomic(
        directory / DATA_MARKER_NAME,
        {
            "schema_version": (
                CURRENT_SCHEMA_VERSION
                if schema_version is None
                else schema_version
            ),
            "data_root": str(
                directory.resolve() if data_root is None else data_root
            ),
        },
    )


def _read_marker(directory):
    try:
        value = json.loads(
            (directory / DATA_MARKER_NAME).read_text(encoding="utf-8")
        )
    except Exception:
        value = {}

    schema_version = value.get("schema_version")
    if isinstance(schema_version, bool) or not isinstance(
        schema_version,
        int,
    ):
        legacy_version = value.get("version")
        schema_version = (
            legacy_version
            if isinstance(legacy_version, int)
            and not isinstance(legacy_version, bool)
            else 1
        )

    data_root = value.get("data_root")
    if not isinstance(data_root, str) or not data_root.strip():
        data_root = None

    return schema_version, data_root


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


def ensure_data_dir(data_dir):
    data_dir = Path(data_dir).expanduser().resolve()
    schema_version, previous_root = _read_marker(data_dir)

    try:
        data_dir.mkdir(parents=True, exist_ok=True)
        for name in DATA_SUBDIRS:
            try:
                (data_dir / name).mkdir(parents=True, exist_ok=True)
            except Exception:
                pass
    except Exception:
        return {
            "schema_version": schema_version,
            "data_root": str(data_dir),
        }

    config_path = data_dir / "config.json"
    config = None
    config_available = config_path.is_file()
    if config_available:
        try:
            config = json.loads(config_path.read_text(encoding="utf-8"))
        except Exception:
            config_available = False

    migrated_schema = schema_version
    if schema_version < CURRENT_SCHEMA_VERSION and config_available:
        while migrated_schema < CURRENT_SCHEMA_VERSION:
            migrate = MIGRATIONS.get(migrated_schema)
            if migrate is None:
                break
            try:
                updated = migrate(data_dir, config)
                if updated is None:
                    updated = config
                if not isinstance(updated, dict):
                    raise TypeError("migration must return a dict")
                _write_json_atomic(config_path, updated)
                config = updated
                migrated_schema += 1
            except Exception:
                break

    current_root = str(data_dir)
    root_updated = previous_root is None
    if previous_root is not None:
        old_root = Path(previous_root).expanduser()
        try:
            old_root = old_root.resolve()
        except OSError:
            old_root = old_root.absolute()

        if old_root == data_dir:
            root_updated = True
        elif config_available:
            try:
                remapped = _remap_config_paths(
                    config,
                    old_root,
                    data_dir,
                )
                if remapped != config:
                    _write_json_atomic(config_path, remapped)
                    config = remapped
                root_updated = True
            except Exception:
                root_updated = False
        elif not config_path.exists():
            root_updated = True

    marker_root = current_root if root_updated else previous_root
    marker = {
        "schema_version": migrated_schema,
        "data_root": marker_root,
    }
    try:
        if migrated_schema != schema_version or marker_root != previous_root:
            _write_marker(
                data_dir,
                migrated_schema,
                marker_root,
            )
    except Exception:
        pass

    return marker


def migrate_legacy_data(data_dir):
    data_dir = Path(data_dir).resolve()
    legacy_dir = _legacy_data_dir()
    marker = data_dir / DATA_MARKER_NAME

    if marker.exists():
        return data_dir

    if data_dir == legacy_dir:
        try:
            data_dir.mkdir(parents=True, exist_ok=True)
            _write_marker(
                data_dir,
                CURRENT_SCHEMA_VERSION,
                data_dir,
            )
            return data_dir
        except Exception:
            return legacy_dir

    legacy_config = legacy_dir / "config.json"
    if not legacy_config.is_file():
        try:
            data_dir.mkdir(parents=True, exist_ok=True)
            _write_marker(
                data_dir,
                CURRENT_SCHEMA_VERSION,
                data_dir,
            )
            return data_dir
        except Exception:
            return legacy_dir

    temp_dir = data_dir.with_name(data_dir.name + MIGRATION_SUFFIX)
    try:
        if temp_dir.exists():
            shutil.rmtree(temp_dir)
        if data_dir.exists():
            if any(data_dir.iterdir()):
                _write_marker(
                    data_dir,
                    CURRENT_SCHEMA_VERSION,
                    data_dir,
                )
                return data_dir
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

        _write_marker(
            temp_dir,
            CURRENT_SCHEMA_VERSION,
            data_dir,
        )
        temp_dir.rename(data_dir)
        return data_dir
    except Exception:
        try:
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
        except Exception:
            pass
        return legacy_dir
