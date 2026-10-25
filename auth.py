import getpass
import json
import os
import subprocess
import threading
import time
import webbrowser
from pathlib import Path

from core import (
    DEVICE_CODE_URL,
    MICROSOFT_CLIENT_ID,
    MICROSOFT_SCOPE,
    MICROSOFT_TOKEN_URL,
    MINECRAFT_ENTITLEMENTS_URL,
    MINECRAFT_LOGIN_URL,
    MINECRAFT_PROFILE_URL,
    MicrosoftAuthError,
    XBL_AUTH_URL,
    XSTS_AUTH_URL,
    _avatar_data_uri,
    _download_file,
    _get_json,
    _hidden_process_kwargs,
    _post_form,
    _post_json,
)


class AuthMixin:
    def _read_saved_account(self):
        account = None

        try:
            account = json.loads(
                self.auth_path.read_text(encoding="utf-8")
            )
        except Exception:
            account = None

        if not isinstance(account, dict):
            data = self._read_config()
            legacy = data.get("account")
            if isinstance(legacy, dict) and legacy.get("display_name"):
                account = {
                    "access_token": legacy.get("access_token", ""),
                    "refresh_token": legacy.get("refresh_token", ""),
                    "expires_at": legacy.get("expires_at", 0),
                    "username": legacy.get("display_name", ""),
                    "uuid": legacy.get("uuid", ""),
                }
                self._save_account(
                    account,
                    legacy_avatar=legacy.get("avatar_path", ""),
                )
                data.pop("account", None)
                self._write_config(data)

        if not isinstance(account, dict) or not account.get("username"):
            return None

        profile = self._read_config().get("account_profile") or {}
        return {
            **account,
            "display_name": account.get("username") or "Player",
            "avatar_path": profile.get("avatar_path", ""),
        }

    def _secure_auth_file(self):
        try:
            os.chmod(self.auth_path, 0o600)
        except Exception:
            pass

        if os.name == "nt":
            try:
                user = getpass.getuser()
                subprocess.run(
                    [
                        "icacls",
                        str(self.auth_path),
                        "/inheritance:r",
                        "/grant:r",
                        f"{user}:F",
                    ],
                    capture_output=True,
                    timeout=15,
                    **_hidden_process_kwargs(),
                )
            except Exception:
                pass

    def _save_account(self, account, legacy_avatar=""):
        self.auth_path.parent.mkdir(parents=True, exist_ok=True)
        auth_data = {
            "access_token": account.get("access_token", ""),
            "refresh_token": account.get("refresh_token", ""),
            "expires_at": account.get("expires_at", 0),
            "username": (
                account.get("username")
                or account.get("display_name")
                or ""
            ),
            "uuid": account.get("uuid", ""),
        }
        self.auth_path.write_text(
            json.dumps(auth_data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        self._secure_auth_file()

        data = self._read_config()
        data["account_profile"] = {
            "avatar_path": (
                account.get("avatar_path")
                or legacy_avatar
                or ""
            )
        }
        data.pop("account", None)
        self._write_config(data)
        self._account_payload_cache = None
        self._avatar_uri_cache.clear()

    def _avatar_uri(self, avatar_path):
        path = Path(avatar_path)

        try:
            stat = path.stat()
            key = (
                str(path),
                stat.st_mtime_ns,
                stat.st_size,
            )
        except Exception:
            key = str(path)

        cached = self._avatar_uri_cache.get(key)
        if cached is not None:
            return cached

        uri = _avatar_data_uri(path)
        if not uri:
            uri = path.as_uri()
        self._avatar_uri_cache[key] = uri
        return uri

    def _account_payload(self, account):
        if not account:
            return {"ok": True, "signed_in": False}

        if self._account_payload_cache is not None:
            return self._account_payload_cache

        avatar_path = account.get("avatar_path") or ""
        avatar_uri = ""

        if avatar_path and Path(avatar_path).exists():
            avatar_uri = self._avatar_uri(avatar_path)

        payload = {
            "ok": True,
            "signed_in": True,
            "display_name": account.get("display_name") or "Player",
            "uuid": account.get("uuid") or "",
            "avatar_path": avatar_uri,
        }
        self._account_payload_cache = payload
        return payload

    def get_account_info(self):
        return self._account_payload(self._read_saved_account())

    def logout_account(self):
        data = self._read_config()
        account = data.pop("account", None)
        profile = data.pop("account_profile", None)
        self._write_config(data)
        self._account_payload_cache = None
        self._avatar_uri_cache.clear()
        try:
            self.auth_path.unlink(missing_ok=True)
        except Exception:
            pass

        avatar_path = ""
        if isinstance(profile, dict):
            avatar_path = profile.get("avatar_path") or ""
        elif isinstance(account, dict):
            avatar_path = account.get("avatar_path") or ""

        if avatar_path:
            try:
                path = Path(avatar_path).resolve()
                if path.parent == self.config_path.parent.resolve():
                    path.unlink(missing_ok=True)
            except Exception:
                pass

        self._set_premium_state("idle", "已退出正版账号")
        return {
            "ok": True,
            "signed_in": False,
            "message": "已退出正版账号",
        }

    def _friendly_auth_error(self, exc):
        text = str(exc)
        code = getattr(exc, "code", "")

        if code == "expired_token":
            return "验证码已过期，请重新发起正版验证"
        if code == "authorization_declined":
            return "你已取消微软授权"
        if code == "slow_down":
            return "微软要求降低轮询频率，请稍候"
        if code == "authorization_pending":
            return "等待微软授权"

        if "AADSTS700016" in text or "AADSTS7000218" in text:
            return (
                "正版验证失败：Azure 应用未开放个人微软账户登录。"
                "请在应用注册中把“支持的账户类型”改为个人 Microsoft 账户，"
                "并在身份验证中开启允许公共客户端流后重试"
            )

        if "HTTP 403" in text or "Invalid app registration" in text:
            return (
                "正版验证失败：微软拒绝了 Minecraft 接口访问（HTTP 403）。"
                "这通常是新建 Azure 应用未获得 Minecraft Java API 权限导致的。"
                "本版本已改用 Minecraft 官方客户端 ID，请重新进行正版验证；"
                "若仍出现 403，请检查微软账号是否已购买 Minecraft Java 版。"
            )

        xerr_codes = {
            "2148916227": "该 Xbox 账号已被封禁，无法进行正版验证",
            "2148916233": "该微软账号还没有 Xbox 档案，请先创建 Xbox 档案后重试",
            "2148916235": "当前地区不支持 Xbox Live，无法进行正版验证",
            "2148916236": "该账号需要完成 Xbox 成人验证后才能正版验证",
            "2148916237": "该账号需要完成 Xbox 成人验证后才能正版验证",
            "2148916238": "该账号是未成年账号，需要加入 Xbox 家庭组后才能正版验证",
        }

        for code, message in xerr_codes.items():
            if f'"{code}"' in text:
                return f"正版验证失败：{message}。请处理 Xbox 账号状态后重试"

        return text

    def _set_premium_state(self, state, message="", error="", account=None):
        with self.premium_login_state.lock:
            self.premium_login_state.state = state
            self.premium_login_state.message = message
            self.premium_login_state.error = error
            self.premium_login_state.account = account

    def start_premium_login(self):
        current = self.premium_login_state.snapshot()

        if current["state"] == "pending":
            return {**current, "ok": True}

        self._set_premium_state("pending", "正在请求微软授权")

        try:
            device = _post_form(
                DEVICE_CODE_URL,
                {
                    "client_id": MICROSOFT_CLIENT_ID,
                    "scope": MICROSOFT_SCOPE,
                    "response_type": "device_code",
                },
            )
        except Exception as exc:
            self._set_premium_state(
                "error",
                "",
                self._friendly_auth_error(exc),
            )
            return {**self.premium_login_state.snapshot(), "ok": False}

        verification_uri = device.get("verification_uri") or (
            "https://microsoft.com/link"
        )

        try:
            webbrowser.open(verification_uri)
        except Exception:
            pass

        message = device.get("message") or (
            f"请在浏览器打开的页面中输入代码 {device.get('user_code', '')}"
        )
        self._set_premium_state("pending", message)

        thread = threading.Thread(
            target=self._premium_login_worker,
            args=(device,),
            daemon=True,
        )
        thread.start()

        return {**self.premium_login_state.snapshot(), "ok": True}

    def get_premium_login_status(self):
        status = self.premium_login_state.snapshot()
        account = status.get("account")

        return {
            **status,
            "account": self._account_payload(account) if account else {},
        }

    def _premium_login_worker(self, device):
        try:
            expires_at = (
                time.time()
                + max(int(device.get("expires_in") or 900), 60)
            )
            interval = max(int(device.get("interval") or 5), 5)
            token = None

            while time.time() < expires_at:
                time.sleep(interval)

                try:
                    token = _post_form(
                        MICROSOFT_TOKEN_URL,
                        {
                            "grant_type": "device_code",
                            "client_id": MICROSOFT_CLIENT_ID,
                            "device_code": device.get("device_code", ""),
                        },
                    )
                    break
                except MicrosoftAuthError as exc:
                    if exc.code == "authorization_pending":
                        continue
                    if exc.code == "slow_down":
                        interval += 5
                        continue
                    raise

            if not token:
                raise RuntimeError("授权已超时，请重新进行正版验证")

            self._complete_microsoft_login(token)
        except Exception as exc:
            self._set_premium_state(
                "error",
                "",
                self._friendly_auth_error(exc),
            )

    def _microsoft_token_to_minecraft(self, microsoft_token):
        xbl = _post_json(
            XBL_AUTH_URL,
            {
                "Properties": {
                    "AuthMethod": "RPS",
                    "SiteName": "user.auth.xboxlive.com",
                    "RpsTicket": f"t={microsoft_token}",
                },
                "RelyingParty": "http://auth.xboxlive.com",
                "TokenType": "JWT",
            },
            headers={"x-xbl-contract-version": "1"},
        )
        xbl_token = xbl["Token"]
        user_hash = xbl["DisplayClaims"]["xui"][0]["uhs"]

        xsts = _post_json(
            XSTS_AUTH_URL,
            {
                "Properties": {
                    "SandboxId": "RETAIL",
                    "UserTokens": [xbl_token],
                },
                "RelyingParty": "rp://api.minecraftservices.com/",
                "TokenType": "JWT",
            },
            headers={"x-xbl-contract-version": "1"},
        )
        xsts_token = xsts["Token"]

        minecraft = _post_json(
            MINECRAFT_LOGIN_URL,
            {
                "identityToken": (
                    f"XBL3.0 x={user_hash};{xsts_token}"
                )
            },
        )

        return (
            minecraft.get("access_token", ""),
            int(minecraft.get("expires_in") or 86400),
        )

    def _complete_microsoft_login(self, token):
        microsoft_token = token.get("access_token", "")

        if not microsoft_token:
            raise RuntimeError("微软未返回访问令牌，请重新验证")

        minecraft_token, expires_in = (
            self._microsoft_token_to_minecraft(microsoft_token)
        )
        auth_headers = {"Authorization": f"Bearer {minecraft_token}"}
        entitlements = _get_json(
            MINECRAFT_ENTITLEMENTS_URL,
            headers=auth_headers,
        )
        owned_items = {
            item.get("name", "")
            for item in entitlements.get("items", [])
        }

        if not (
            "product_minecraft" in owned_items
            or "game_minecraft" in owned_items
        ):
            raise RuntimeError(
                "该微软账号未购买 Minecraft Java 版，无法以正版状态登录"
            )

        profile = _get_json(
            MINECRAFT_PROFILE_URL,
            headers=auth_headers,
        )

        if not profile.get("id") or not profile.get("name"):
            raise RuntimeError("未读取到正版玩家资料，请确认账号已设置 Minecraft 名称")

        skins = profile.get("skins") or []
        skin_url = skins[0].get("url") if skins else ""
        avatar_path = ""

        if skin_url:
            avatar_path = _download_file(
                skin_url,
                self.config_path.parent / "avatar.png",
            )

        account = {
            "display_name": profile["name"],
            "uuid": profile["id"],
            "access_token": minecraft_token,
            "refresh_token": token.get("refresh_token", ""),
            "expires_at": time.time() + expires_in,
            "avatar_path": avatar_path,
        }
        self._save_account(account)
        self._set_premium_state(
            "success",
            "正版验证成功",
            account=account,
        )

    def _refresh_premium_account(self):
        account = self._read_saved_account()

        if not account:
            return None

        if (
            account.get("access_token")
            and account.get("expires_at", 0) > time.time() + 300
        ):
            return account

        refresh_token = account.get("refresh_token")

        if not refresh_token:
            raise RuntimeError("正版登录状态已失效，请重新验证")

        token = _post_form(
            MICROSOFT_TOKEN_URL,
            {
                "client_id": MICROSOFT_CLIENT_ID,
                "grant_type": "refresh_token",
                "refresh_token": refresh_token,
                "scope": MICROSOFT_SCOPE,
            },
        )
        minecraft_token, expires_in = (
            self._microsoft_token_to_minecraft(
                token.get("access_token", "")
            )
        )
        account["access_token"] = minecraft_token
        account["expires_at"] = time.time() + expires_in

        if token.get("refresh_token"):
            account["refresh_token"] = token["refresh_token"]

        self._save_account(account)
        return account
