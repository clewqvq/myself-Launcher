import base64
import getpass
import glob
import hashlib
import json
import logging
import os
import platform
import re
import shlex
import shutil
import ssl
import subprocess
import sys
import threading
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
import zipfile
from collections import deque
from concurrent.futures import (
    FIRST_COMPLETED,
    ThreadPoolExecutor,
    as_completed,
    wait,
)
from html import unescape
from pathlib import Path
from logging.handlers import RotatingFileHandler

try:
    import winreg
except ImportError:
    winreg = None

import webview

try:
    import certifi
except ImportError:
    certifi = None


MICROSOFT_CLIENT_ID = "00000000402b5328"
MICROSOFT_SCOPE = "service::user.auth.xboxlive.com::MBI_SSL"
DEVICE_CODE_URL = "https://login.live.com/oauth20_connect.srf"
MICROSOFT_TOKEN_URL = "https://login.live.com/oauth20_token.srf"
XBL_AUTH_URL = "https://user.auth.xboxlive.com/user/authenticate"
XSTS_AUTH_URL = "https://xsts.auth.xboxlive.com/xsts/authorize"
MINECRAFT_LOGIN_URL = (
    "https://api.minecraftservices.com/authentication/login_with_xbox"
)
MINECRAFT_PROFILE_URL = "https://api.minecraftservices.com/minecraft/profile"
MINECRAFT_ENTITLEMENTS_URL = (
    "https://api.minecraftservices.com/entitlements/mcstore"
)
BMCLAPI_BASE = "https://bmclapi2.bangbang93.com"
MCIM_BASE = "https://mod.mcimirror.top"
CURSEFORGE_GAME_ID = 432
DOWNLOAD_ENDPOINTS = {
    "manifest": (
        "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json",
        f"{BMCLAPI_BASE}/mc/game/version_manifest_v2.json",
    ),
    "libraries": (
        f"{BMCLAPI_BASE}/maven",
        "https://libraries.minecraft.net",
    ),
    "assets": (
        f"{BMCLAPI_BASE}/assets",
        "https://resources.download.minecraft.net",
    ),
    "maven": (
        f"{BMCLAPI_BASE}/maven",
        "https://maven.minecraftforge.net",
    ),
}
MODRINTH_PROJECT_TYPE = {
    "mods": "mod",
    "shaders": "shader",
    "resourcepacks": "resourcepack",
}
JAVA_RUNTIME_MANIFEST_URL = (
    "https://launchermeta.mojang.com/v1/products/java-runtime/"
    "2ec0cc96c44e5a76b9c8b7c39df7210883d12871/all.json"
)
VERSION_MANIFEST_URLS = (
    *DOWNLOAD_ENDPOINTS["manifest"],
)


class MicrosoftAuthError(RuntimeError):
    def __init__(self, message, code=""):
        super().__init__(message)
        self.code = code


def _request_json(url, form=None, payload=None, headers=None):
    request_headers = {"Accept": "application/json"}
    data = None
    method = "GET"

    if form is not None:
        method = "POST"
        data = urllib.parse.urlencode(form).encode("utf-8")
        request_headers["Content-Type"] = "application/x-www-form-urlencoded"
    elif payload is not None:
        method = "POST"
        data = json.dumps(payload).encode("utf-8")
        request_headers["Content-Type"] = "application/json"

    if headers:
        request_headers.update(headers)

    request = urllib.request.Request(
        url,
        data=data,
        headers=request_headers,
        method=method,
    )
    context = None

    if certifi is not None:
        context = ssl.create_default_context(cafile=certifi.where())

    for attempt in range(3):
        try:
            with urllib.request.urlopen(
                request,
                timeout=30,
                context=context,
            ) as response:
                raw = response.read().decode("utf-8", errors="replace")
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="replace")
            _log_http_error(url, exc.code, raw)

            try:
                body = json.loads(raw)
            except Exception:
                body = {"error": "http_error", "error_description": raw}

            message = (
                body.get("error_description")
                or body.get("message")
                or raw.strip()
                or f"HTTP {exc.code}"
            )
            detail = str(message)[:500]
            raise MicrosoftAuthError(
                f"{url} 返回 HTTP {exc.code}：{detail}",
                body.get("error", str(exc.code)),
            ) from exc
        except (urllib.error.URLError, TimeoutError, ConnectionResetError) as exc:
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
                continue

            reason = getattr(exc, "reason", None) or exc
            raise MicrosoftAuthError(
                f"无法连接微软服务：{reason}，请检查网络后重试"
            ) from exc


def _post_form(url, fields):
    return _request_json(url, form=fields)


def _post_json(url, payload, headers=None):
    return _request_json(url, payload=payload, headers=headers)


def _get_json(url, headers=None):
    return _request_json(url, headers=headers)


_LOGGING_LOCK = threading.Lock()
_LOGGING_READY = False

_JSON_SECRET_RE = re.compile(
    (
        r'("(?:access_token|refresh_token|accessToken|refreshToken)"'
        r"\s*:\s*)\"[^\"]*\""
    ),
    re.IGNORECASE,
)
_QUERY_SECRET_RE = re.compile(
    r"([?&](?:access_token|refresh_token|code)=)[^&\s\"']+",
    re.IGNORECASE,
)
_BEARER_SECRET_RE = re.compile(
    r"(Authorization:\s*Bearer\s+)\S+",
    re.IGNORECASE,
)


def redact(text):
    if text is None:
        return ""

    text = str(text)
    text = _JSON_SECRET_RE.sub(r'\1"***"', text)
    text = _QUERY_SECRET_RE.sub(r"\1***", text)
    text = _BEARER_SECRET_RE.sub(r"\1***", text)
    return text


def _build_rotating_handler(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(
        path,
        maxBytes=2 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    handler.setFormatter(
        logging.Formatter(
            "[%(asctime)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )
    return handler


def setup_logging(log_dir):
    global _LOGGING_READY

    if _LOGGING_READY:
        return

    with _LOGGING_LOCK:
        if _LOGGING_READY:
            return

        handlers = []

        try:
            log_dir = Path(log_dir)
            mapping = {
                "launcher.auth": "auth.log",
                "launcher.game": "latest.log",
                "launcher.task.install": "loader-install.log",
                "launcher.task.download": "download.log",
            }

            for name, filename in mapping.items():
                handlers.append(
                    (
                        name,
                        _build_rotating_handler(log_dir / filename),
                    )
                )

            for name, handler in handlers:
                logger = logging.getLogger(name)
                logger.setLevel(logging.INFO)
                logger.propagate = False
                if logger.handlers:
                    handler.close()
                else:
                    logger.addHandler(handler)

            parent = logging.getLogger("launcher.task")
            parent.setLevel(logging.INFO)
            parent.propagate = False
            _LOGGING_READY = True
        except Exception:
            for _, handler in handlers:
                try:
                    handler.close()
                except Exception:
                    pass


def _log_http_error(url, status, raw):
    try:
        logging.getLogger("launcher.auth").info(
            "%s -> HTTP %s\n%s",
            redact(url),
            status,
            redact(raw),
        )
    except Exception:
        pass


def _network_context():
    if certifi is None:
        return None
    return ssl.create_default_context(cafile=certifi.where())


_SOURCE_HEALTH = {}
_SOURCE_HEALTH_LOCK = threading.Lock()
_DOWNLOAD_CANCEL = threading.Event()


class DownloadCancelled(RuntimeError):
    pass


def _source_host(url):
    try:
        return urllib.parse.urlsplit(url).netloc.lower()
    except Exception:
        return ""


def _rank_urls(urls):
    unique = list(dict.fromkeys(url for url in urls if url))
    now = time.time()

    def score(url):
        with _SOURCE_HEALTH_LOCK:
            entry = _SOURCE_HEALTH.get(_source_host(url))
        if not entry or now - entry[1] > 900:
            return 0
        return entry[0]

    return sorted(unique, key=score, reverse=True)


def _record_source(url, ok):
    host = _source_host(url)
    if not host:
        return

    with _SOURCE_HEALTH_LOCK:
        score = _SOURCE_HEALTH.get(host, (0, 0))[0]
        score = min(score + 2, 10) if ok else max(score - 3, -10)
        _SOURCE_HEALTH[host] = (score, time.time())


def _hidden_process_kwargs():
    if os.name == "nt" and hasattr(subprocess, "CREATE_NO_WINDOW"):
        return {
            "creationflags": subprocess.CREATE_NO_WINDOW,
        }
    return {}


def _send_to_recycle_bin(path):
    if os.name != "nt":
        raise RuntimeError("仅支持 Windows 回收站")

    import ctypes
    from ctypes import wintypes

    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [
            ("hwnd", wintypes.HWND),
            ("wFunc", wintypes.UINT),
            ("pFrom", wintypes.LPCWSTR),
            ("pTo", wintypes.LPCWSTR),
            ("fFlags", ctypes.c_uint16),
            ("fAnyOperationsAborted", wintypes.BOOL),
            ("hNameMappings", ctypes.c_void_p),
            ("lpszProgressTitle", wintypes.LPCWSTR),
        ]

    operation = SHFILEOPSTRUCTW()
    operation.wFunc = 3  # FO_DELETE
    operation.pFrom = str(Path(path).resolve()) + "\0"
    operation.fFlags = 0x0040 | 0x0010 | 0x0004
    result = ctypes.windll.shell32.SHFileOperationW(
        ctypes.byref(operation)
    )

    if result != 0 or operation.fAnyOperationsAborted:
        raise RuntimeError(f"无法移入回收站（代码 {result}）")


def _fetch_json_urls(urls, timeout=12, attempts=2, rank=True):
    last_error = None

    ordered_urls = (
        _rank_urls(urls)
        if rank
        else list(dict.fromkeys(url for url in urls if url))
    )

    for url in ordered_urls:
        for attempt in range(max(1, attempts)):
            try:
                request = urllib.request.Request(
                    url,
                    headers={
                        "Accept": "application/json",
                        "User-Agent": "MinecraftLauncher/1.0",
                    },
                )
                with urllib.request.urlopen(
                    request,
                    timeout=timeout,
                    context=_network_context(),
                ) as response:
                    raw = response.read().decode("utf-8", errors="replace")
                    _record_source(url, True)
                    return json.loads(raw)
            except Exception as exc:
                last_error = exc
                _record_source(url, False)
                if attempt + 1 < attempts:
                    time.sleep(0.8)

    raise RuntimeError(f"无法读取下载信息：{last_error}")


def _fetch_text_urls(urls, timeout=12, attempts=2):
    last_error = None

    for url in _rank_urls(urls):
        for attempt in range(max(1, attempts)):
            try:
                request = urllib.request.Request(
                    url,
                    headers={"User-Agent": "MinecraftLauncher/1.0"},
                )
                with urllib.request.urlopen(
                    request,
                    timeout=timeout,
                    context=_network_context(),
                ) as response:
                    text = response.read().decode(
                        "utf-8",
                        errors="replace",
                    )
                    _record_source(url, True)
                    return text
            except Exception as exc:
                last_error = exc
                _record_source(url, False)
                if attempt + 1 < attempts:
                    time.sleep(0.8)

    raise RuntimeError(f"无法读取下载信息：{last_error}")


def _download_urls(urls, target, sha1="", progress_callback=None):
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.exists() and target.stat().st_size > 0:
        if not sha1:
            return str(target)

        digest = hashlib.sha1(target.read_bytes()).hexdigest()
        if digest.lower() == sha1.lower():
            return str(target)

    last_error = None
    candidates = _rank_urls(urls)

    # 单一来源失败时再试一次，多来源则直接切换更快
    if len(candidates) == 1:
        candidates = candidates * 2

    for index, url in enumerate(candidates):
        if _DOWNLOAD_CANCEL.is_set():
            raise DownloadCancelled("已取消")

        part = target.with_suffix(
            f"{target.suffix}.{index}.part"
        )

        try:
            request = urllib.request.Request(
                url,
                headers={"User-Agent": "MinecraftLauncher/1.0"},
            )
            digest = hashlib.sha1()

            with urllib.request.urlopen(
                request,
                timeout=12,
                context=_network_context(),
            ) as response, open(part, "wb") as output:
                total_size = int(
                    response.headers.get("Content-Length") or 0
                )
                downloaded = 0
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    output.write(chunk)
                    digest.update(chunk)
                    downloaded += len(chunk)
                    if _DOWNLOAD_CANCEL.is_set():
                        raise DownloadCancelled("已取消")
                    if progress_callback:
                        progress_callback(downloaded, total_size)

            if sha1 and digest.hexdigest().lower() != sha1.lower():
                raise RuntimeError("下载文件校验失败")

            os.replace(part, target)
            _record_source(url, True)
            return str(target)
        except DownloadCancelled:
            try:
                part.unlink(missing_ok=True)
            except Exception:
                pass
            raise
        except Exception as exc:
            last_error = exc
            _record_source(url, False)
            try:
                part.unlink(missing_ok=True)
            except Exception:
                pass

    raise RuntimeError(f"下载失败：{target.name}（{last_error}）")


def download(url, dest, expected_sha1=""):
    return _download_urls(
        (url,),
        dest,
        expected_sha1,
    )


def download_with_fallback(urls, dest, expected_sha1=""):
    return _download_urls(
        urls,
        dest,
        expected_sha1,
    )


def _download_file(url, target):
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)

    try:
        context = None

        if certifi is not None:
            context = ssl.create_default_context(cafile=certifi.where())

        request = urllib.request.Request(
            url,
            headers={"User-Agent": "MinecraftLauncher/1.0"},
        )

        with urllib.request.urlopen(
            request,
            timeout=30,
            context=context,
        ) as response, open(target, "wb") as output:
            shutil.copyfileobj(response, output)

        return str(target)
    except Exception:
        return ""


def _avatar_data_uri(path):
    try:
        path = Path(path)
        suffix = path.suffix.lower()
        mime = "image/jpeg" if suffix in (".jpg", ".jpeg") else "image/png"
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{encoded}"
    except Exception:
        return ""


def _image_data_uri(path):
    mime_by_suffix = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".gif": "image/gif",
        ".bmp": "image/bmp",
    }

    try:
        path = Path(path)
        mime = mime_by_suffix.get(path.suffix.lower(), "image/png")
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{encoded}"
    except Exception:
        return ""


class LaunchState:
    def __init__(self):
        self._lock = threading.Lock()
        self.progress = 0
        self.message = ""
        self.error = ""
        self.process = None
        self.state = "idle"
        self._log_lines = deque(maxlen=500)
        self._log_revision = 0

    def update(self, progress, message, error=""):
        with self._lock:
            self.progress = progress
            self.message = message
            self.error = error

    def set_state(self, state):
        with self._lock:
            self.state = state

    def reset_log(self):
        with self._lock:
            self._log_lines.clear()
            self._log_revision += 1

    def append_log(self, line):
        with self._lock:
            self._log_lines.append(str(line).rstrip())
            self._log_revision += 1

    def set_process(self, process):
        with self._lock:
            self.process = process

    def get_log(self):
        with self._lock:
            return {
                "revision": self._log_revision,
                "lines": list(self._log_lines),
            }

    def snapshot(self):
        with self._lock:
            running = self.process is not None and self.process.poll() is None
            return {
                "progress": self.progress,
                "message": self.message,
                "error": self.error,
                "running": running,
                "state": self.state,
                "log_revision": self._log_revision,
            }


class DownloadState:
    def __init__(self):
        self._lock = threading.Lock()
        self.progress = 0
        self.message = ""
        self.error = ""
        self.running = False
        self.cancelled = False
        self.result = None
        self.completed = 0
        self.total = 0

    def begin(self, message):
        _DOWNLOAD_CANCEL.clear()
        with self._lock:
            self.progress = 1
            self.message = message
            self.error = ""
            self.running = True
            self.cancelled = False
            self.result = None
            self.completed = 0
            self.total = 0

    def set_total(self, total):
        with self._lock:
            self.total = max(int(total), 1)
            self.completed = 0
            self.progress = max(self.progress, 3)

    def advance(self, message="", amount=1):
        with self._lock:
            self.completed += amount
            if self.total:
                ratio = min(self.completed / self.total, 1)
                next_progress = min(
                    96,
                    max(4, round(ratio * 90) + 6),
                )
                self.progress = max(self.progress, next_progress)
            if message:
                self.message = message

    def update(self, progress, message):
        with self._lock:
            self.progress = max(0, min(100, int(progress)))
            self.message = message

    def finish(self, result, message):
        with self._lock:
            self.progress = 100
            self.message = message
            self.error = ""
            self.running = False
            self.cancelled = False
            self.result = result

    def fail(self, error):
        with self._lock:
            self.progress = 0
            self.message = "下载失败"
            self.error = str(error)
            self.running = False
            self.cancelled = False
            self.result = None

    def cancel(self):
        _DOWNLOAD_CANCEL.set()

        with self._lock:
            if not self.running:
                return
            self.progress = 0
            self.message = "已取消"
            self.error = ""
            self.running = False
            self.cancelled = True
            self.result = None

    def snapshot(self):
        with self._lock:
            return {
                "progress": self.progress,
                "message": self.message,
                "error": self.error,
                "running": self.running,
                "cancelled": self.cancelled,
                "result": self.result,
                "completed": self.completed,
                "total": self.total,
            }


class PremiumLoginState:
    def __init__(self):
        self.lock = threading.Lock()
        self.state = "idle"
        self.message = ""
        self.error = ""
        self.account = None

    def snapshot(self):
        with self.lock:
            return {
                "state": self.state,
                "message": self.message,
                "error": self.error,
                "account": self.account,
            }



__all__ = [
    name
    for name in globals()
    if not name.startswith('__')
]
