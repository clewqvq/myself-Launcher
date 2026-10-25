import json
import os
import re
import shutil
import threading
import time
import urllib.parse
from concurrent.futures import (
    FIRST_COMPLETED,
    ThreadPoolExecutor,
    as_completed,
    wait,
)
from html import unescape
from pathlib import Path

from core import (
    CURSEFORGE_GAME_ID,
    DownloadCancelled,
    MCIM_BASE,
    MODRINTH_PROJECT_TYPE,
    _fetch_json_urls,
    _fetch_text_urls,
    _send_to_recycle_bin,
)


class ContentMixin:
    def _content_context(self):
        info = self.imported_info or self._load_imported_info()

        if not info:
            raise RuntimeError("请先导入游戏文件夹")

        version_json_path = Path(info.get("version_json", ""))
        version_data = {}
        if version_json_path.exists():
            try:
                version_data = json.loads(
                    version_json_path.read_text(encoding="utf-8")
                )
            except Exception:
                version_data = {}

        version_id = (
            info.get("version_id")
            or version_data.get("id")
            or ""
        )
        main_class = (
            info.get("main_class")
            or version_data.get("mainClass")
            or ""
        ).lower()
        version_lower = version_id.lower()
        loader = ""

        if version_data.get("fabricLoaderVersion"):
            loader = "fabric"
        elif "neoforge" in version_lower or "neoforge" in main_class:
            loader = "neoforge"
        elif "forge" in version_lower or "forge" in main_class:
            loader = "forge"

        return {
            "info": info,
            "game_version": (
                info.get("game_version") or version_id
            ),
            "loader": loader,
            "game_root": Path(info["game_root"]),
            "version_folder": Path(info["version_folder"]),
        }

    def _mcmod_english_name(self, query):
        query = str(query or "").strip()

        if not query:
            return ""

        if query in self._query_translation_cache:
            return self._query_translation_cache[query]

        self._load_translation_cache()

        for key, value in self._translation_cache.items():
            if value == query and re.search(r"[a-z]", key):
                self._query_translation_cache[query] = key
                return key

        for candidate in self._mcmod_fetch_names(query):
            match = re.search(r"\(([^()]*)\)", candidate)

            if not match:
                continue

            english = re.sub(r"<[^>]+>", " ", match.group(1))
            english = re.sub(r"\s+", " ", english).strip()

            if english and re.search(r"[A-Za-z]", english):
                self._query_translation_cache[query] = english
                return english

        self._query_translation_cache[query] = ""
        return ""

    def _mcmod_translation(self, title, slug=""):
        keys = [
            value.strip().lower()
            for value in (slug, title)
            if value and value.strip()
        ]

        self._load_translation_cache()

        for key in keys:
            if key in self._translation_cache:
                return self._translation_cache[key]

        queries = []

        for value in (slug, title):
            text = str(value or "").strip()
            if text and text not in queries:
                queries.append(text)

        for query in queries:
            names = self._mcmod_fetch_names(query)

            if not names:
                continue

            translation = self._mcmod_chinese_name(
                names,
                title or query,
                slug or query,
            )

            if translation:
                for key in keys:
                    self._translation_cache[key] = translation
                self._save_translation_cache()
                return translation

            # 页面正常但没有中文名，换关键词也不会改变结果
            break

        # ponytail: 空结果也落盘缓存，避免每次开启动器都重新请求；
        # 译名后续新增时删掉 translations.json 即可刷新
        for key in keys:
            self._translation_cache.setdefault(key, "")
            self._translation_misses.add(key)
        self._save_translation_cache()

        return ""

    def _load_translation_cache(self):
        if self._translation_loaded:
            return

        self._translation_loaded = True

        try:
            data = json.loads(
                self._translation_path.read_text(encoding="utf-8")
            )
        except Exception:
            return

        if not isinstance(data, dict):
            return

        for key, value in (data.get("names") or {}).items():
            if isinstance(value, str) and value:
                self._translation_cache.setdefault(key, value)

        for key in data.get("missing") or []:
            if isinstance(key, str) and key:
                self._translation_cache.setdefault(key, "")
                self._translation_misses.add(key)

    def _save_translation_cache(self):
        try:
            self._translation_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )
            self._translation_path.write_text(
                json.dumps(
                    {
                        "names": {
                            key: value
                            for key, value in self._translation_cache.items()
                            if value
                        },
                        "missing": sorted(self._translation_misses),
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
        except Exception:
            pass

    @staticmethod
    def _mcmod_fetch_names(query):
        for attempt in range(2):
            try:
                url = (
                    "https://www.mcmod.cn/s?key="
                    + urllib.parse.quote(str(query))
                )
                html = _fetch_text_urls((url,), timeout=10)
            except Exception:
                html = ""

            names = ContentMixin._mcmod_candidates(html) if html else []

            if names:
                return names

            if attempt == 0:
                time.sleep(0.3)

        return []

    @staticmethod
    def _mcmod_candidates(html):
        entries = re.findall(
            (
                r'href="(?:https?:)?//www\.mcmod\.cn/class/'
                r'\d+\.html"[^>]*>(.*?)</a>'
            ),
            html,
            flags=re.IGNORECASE | re.DOTALL,
        )

        names = []

        for raw in entries:
            text = unescape(re.sub(r"<[^>]+>", " ", raw))
            text = re.sub(r"\s+", " ", text).strip()
            if text and not text.startswith("www.mcmod.cn"):
                names.append(text)

        return names

    @staticmethod
    def _mcmod_chinese_name(names, title, slug):
        target = re.sub(r"[^a-z0-9]", "", str(title or "").lower())
        slug_target = re.sub(r"[^a-z0-9]", "", str(slug or "").lower())

        for candidate in names:
            key = re.sub(r"[^a-z0-9]", "", candidate.lower())

            if (
                target
                and target not in key
                and (not slug_target or slug_target not in key)
            ):
                continue

            name = candidate.split("(", 1)[0].strip()

            if name.startswith("[") and "]" in name:
                name = name.split("]", 1)[1].strip()

            if name and re.search(r"[\u4e00-\u9fff]", name):
                return name

        return ""

    @staticmethod
    def _safe_content_name(value):
        text = re.sub(r'[<>:"/\\|?*]+', "", str(value or ""))
        text = re.sub(r"\s+", "-", text.strip())
        return text or "content"

    def _search_modrinth(
        self,
        category,
        query,
        game_version,
        loader,
        limit,
    ):
        project_type = MODRINTH_PROJECT_TYPE[category]
        facets = [[f"project_type:{project_type}"]]

        if game_version:
            facets.append([f"versions:{game_version}"])

        if category == "mods" and loader:
            facets.append([f"categories:{loader}"])

        params = urllib.parse.urlencode(
            {
                "query": query or "",
                "limit": limit,
                "offset": 0,
                "index": "downloads",
                "facets": json.dumps(facets, separators=(",", ":")),
            }
        )
        data = _fetch_json_urls(
            (
                f"{MCIM_BASE}/modrinth/v2/search?{params}",
                f"https://api.modrinth.com/v2/search?{params}",
            ),
            timeout=6,
            attempts=1,
        )
        results = []
        exact_slug = str(query or "").strip().lower()

        for hit in data.get("hits", []):
            project_id = hit.get("project_id")
            if not project_id:
                continue
            title = hit.get("title") or project_id
            slug = hit.get("slug") or ""
            searchable = (
                f"{title} {slug} {hit.get('description', '')}".lower()
            )
            if query and query.lower() not in searchable:
                continue
            results.append(
                {
                    "source": "modrinth",
                    "source_label": "Modrinth",
                    "project_id": project_id,
                    "slug": slug,
                    "title": title,
                    "description": hit.get("description") or "",
                    "downloads": int(hit.get("downloads") or 0),
                    "icon_url": hit.get("icon_url") or "",
                    "versions": hit.get("versions") or [],
                }
            )

        if exact_slug and not any(
            item["slug"].lower() == exact_slug
            for item in results
        ):
            try:
                exact = _fetch_json_urls(
                    (
                        f"{MCIM_BASE}/modrinth/v2/project/"
                        f"{urllib.parse.quote(exact_slug)}",
                        (
                            "https://api.modrinth.com/v2/project/"
                            f"{urllib.parse.quote(exact_slug)}"
                        ),
                    ),
                    timeout=8,
                    attempts=1,
                )
                if exact.get("project_type") == project_type:
                    results.append(
                        {
                            "source": "modrinth",
                            "source_label": "Modrinth",
                            "project_id": exact.get("id"),
                            "slug": exact.get("slug") or exact_slug,
                            "title": exact.get("title") or exact_slug,
                            "description": exact.get("description") or "",
                            "downloads": int(
                                exact.get("downloads") or 0
                            ),
                            "icon_url": exact.get("icon_url") or "",
                            "versions": exact.get("game_versions") or [],
                        }
                    )
            except Exception:
                pass

        return results, int(data.get("total_hits") or len(results))

    def _search_curseforge(
        self,
        category,
        query,
        game_version,
        loader,
        limit,
    ):
        class_ids = {
            "mods": 6,
            "shaders": 6552,
            "resourcepacks": 12,
        }
        loader_types = {
            "forge": 1,
            "fabric": 4,
            "quilt": 5,
            "neoforge": 6,
        }
        params = {
            "gameId": CURSEFORGE_GAME_ID,
            "searchFilter": query or "",
            "classId": class_ids[category],
            "gameVersion": game_version,
            "pageSize": limit,
            "index": 0,
            "sortField": 2,
            "sortOrder": "desc",
        }

        if category == "mods" and loader in loader_types:
            params["modLoaderType"] = loader_types[loader]

        url = (
            f"{MCIM_BASE}/curseforge/v1/mods/search?"
            + urllib.parse.urlencode(params)
        )
        data = _fetch_json_urls((url,), timeout=6, attempts=1)
        results = []

        for item in data.get("data", []):
            project_id = item.get("id")
            if not project_id:
                continue
            title = item.get("name") or str(project_id)
            slug = item.get("slug") or ""
            searchable = f"{title} {slug}".lower()
            if query and query.lower() not in searchable:
                continue
            logo = item.get("logo") or {}
            results.append(
                {
                    "source": "curseforge",
                    "source_label": "CurseForge",
                    "project_id": str(project_id),
                    "slug": slug,
                    "title": title,
                    "description": item.get("summary") or "",
                    "downloads": int(item.get("downloadCount") or 0),
                    "icon_url": logo.get("url") or "",
                    "versions": [
                        value.get("gameVersion")
                        for value in item.get("latestFilesIndexes", [])
                        if value.get("gameVersion")
                    ],
                }
            )

        pagination = data.get("pagination") or {}
        return results, int(
            pagination.get("totalCount") or len(results)
        )

    def _content_cache_path(self):
        return (
            self.config_path.parent
            / "cache"
            / "content_search.json"
        )

    def _load_content_disk_cache(self):
        if self._content_disk_cache is not None:
            return self._content_disk_cache

        try:
            data = json.loads(
                self._content_cache_path().read_text(
                    encoding="utf-8"
                )
            )
        except Exception:
            data = {}

        self._content_disk_cache = (
            data if isinstance(data, dict) else {}
        )
        return self._content_disk_cache

    def _save_content_disk_cache(self):
        try:
            cache = self._load_content_disk_cache()

            if len(cache) > 120:
                ordered = sorted(
                    cache.items(),
                    key=lambda item: (
                        item[1].get("saved_at", 0)
                        if isinstance(item[1], dict)
                        else 0
                    ),
                )
                self._content_disk_cache = dict(ordered[-120:])

            path = self._content_cache_path()
            path.parent.mkdir(parents=True, exist_ok=True)
            temp = path.with_suffix(".tmp")
            temp.write_text(
                json.dumps(
                    self._content_disk_cache,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            os.replace(temp, path)
        except Exception:
            pass

    def search_content(
        self,
        category,
        query,
        game_version,
        loader,
        page,
    ):
        if category not in MODRINTH_PROJECT_TYPE:
            return {
                "ok": False,
                "message": "该分类暂不支持在线搜索",
            }

        page = max(int(page or 1), 1)
        cache_key = (
            category,
            str(query or "").strip().lower(),
            str(game_version or ""),
            str(loader or ""),
            page,
        )
        cached = self._content_search_cache.get(cache_key)
        if cached and time.time() - cached[0] < 300:
            return cached[1]

        disk_key = "|".join(str(value) for value in cache_key)
        disk_entry = self._load_content_disk_cache().get(disk_key)

        if isinstance(disk_entry, dict):
            response = disk_entry.get("response")
            age = time.time() - float(
                disk_entry.get("saved_at") or 0
            )
            if response and age < 86400:
                self._content_search_cache[cache_key] = (
                    time.time(),
                    response,
                )
                return response

        search_query = str(query or "").strip()

        if search_query and re.search(r"[\u4e00-\u9fff]", search_query):
            english = self._mcmod_english_name(search_query)
            if english:
                search_query = english

        if not loader:
            try:
                loader = self._content_context().get("loader", "")
            except Exception:
                loader = ""

        page_size = 20
        fetch_count = min(page * page_size, 200)
        results = []
        totals = []

        executor = ThreadPoolExecutor(max_workers=2)
        futures = [
            executor.submit(
                self._search_modrinth,
                category,
                search_query,
                game_version,
                loader,
                fetch_count,
            ),
            executor.submit(
                self._search_curseforge,
                category,
                search_query,
                game_version,
                loader,
                fetch_count,
            ),
        ]
        succeeded = 0
        deadline = time.time() + 6
        pending = set(futures)
        first_success_at = None

        try:
            # 慢源不让用户干等：首个源成功后最多再等 1.2 秒
            while pending and time.time() < deadline:
                timeout = deadline - time.time()

                if first_success_at is not None:
                    timeout = min(
                        timeout,
                        max(
                            0.1,
                            first_success_at + 1.2 - time.time(),
                        ),
                    )

                done, pending = wait(
                    pending,
                    timeout=timeout,
                    return_when=FIRST_COMPLETED,
                )

                if not done:
                    break

                for future in done:
                    try:
                        items, total = future.result()
                    except Exception:
                        continue
                    succeeded += 1
                    results.extend(items)
                    totals.append(total)
                    if first_success_at is None:
                        first_success_at = time.time()

                if (
                    first_success_at is not None
                    and time.time() >= first_success_at + 1.2
                ):
                    break
        finally:
            executor.shutdown(wait=False)

        if not succeeded and not results:
            return {
                "ok": False,
                "message": "内容源连接超时，请稍后重试",
            }

        deduped = {}
        for item in results:
            key = (
                item.get("slug") or item.get("title", "")
            ).strip().lower()
            current = deduped.get(key)
            if not current or item["downloads"] > current["downloads"]:
                deduped[key] = item

        ordered = sorted(
            deduped.values(),
            key=lambda item: item["downloads"],
            reverse=True,
        )
        start = (page - 1) * page_size
        items = ordered[start:start + page_size]
        total = max(totals or [len(ordered)])

        response = {
            "ok": True,
            "page": page,
            "page_size": page_size,
            "total": total,
            "has_more": page * page_size < total,
            "items": items,
        }
        self._content_search_cache[cache_key] = (
            time.time(),
            response,
        )
        self._load_content_disk_cache()[disk_key] = {
            "saved_at": time.time(),
            "response": response,
        }
        self._save_content_disk_cache()

        for item in items[:2]:
            if (
                item.get("source") == "modrinth"
                and item.get("project_id")
            ):
                threading.Thread(
                    target=self._modrinth_versions,
                    args=(item["project_id"],),
                    daemon=True,
                ).start()

        return response

    def _modrinth_versions(self, project_id):
        key = str(project_id)
        cached = self._modrinth_versions_cache.get(key)

        if cached and time.time() - cached[0] < 86400:
            return cached[1]

        project = urllib.parse.quote(key)
        versions = _fetch_json_urls(
            (
                f"https://api.modrinth.com/v2/project/{project}/version",
                f"{MCIM_BASE}/modrinth/v2/project/{project}/version",
            ),
            timeout=6,
            attempts=1,
            rank=False,
        )
        self._modrinth_versions_cache[key] = (
            time.time(),
            versions,
        )
        return versions

    def _curseforge_files(self, project_id):
        key = str(project_id)
        cached = self._curseforge_files_cache.get(key)

        if cached and time.time() - cached[0] < 86400:
            return cached[1]

        url = (
            f"{MCIM_BASE}/curseforge/v1/mods/"
            f"{urllib.parse.quote(key)}/files?pageSize=50"
        )
        data = _fetch_json_urls(
            (url,),
            timeout=6,
            attempts=1,
        )
        files = data.get("data", [])
        self._curseforge_files_cache[key] = (
            time.time(),
            files,
        )
        return files

    def _content_version_cache_path(self):
        return (
            self.config_path.parent
            / "cache"
            / "content_versions.json"
        )

    def _load_content_version_disk_cache(self):
        if self._content_version_disk_cache is not None:
            return self._content_version_disk_cache

        try:
            data = json.loads(
                self._content_version_cache_path().read_text(
                    encoding="utf-8"
                )
            )
        except Exception:
            data = {}

        self._content_version_disk_cache = (
            data if isinstance(data, dict) else {}
        )
        return self._content_version_disk_cache

    def _save_content_version_disk_cache(self):
        try:
            cache = self._load_content_version_disk_cache()

            if len(cache) > 40:
                ordered = sorted(
                    cache.items(),
                    key=lambda item: (
                        item[1].get("saved_at", 0)
                        if isinstance(item[1], dict)
                        else 0
                    ),
                )
                self._content_version_disk_cache = dict(
                    ordered[-40:]
                )

            path = self._content_version_cache_path()
            path.parent.mkdir(parents=True, exist_ok=True)
            temp = path.with_suffix(".tmp")
            temp.write_text(
                json.dumps(
                    self._content_version_disk_cache,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            os.replace(temp, path)
        except Exception:
            pass

    def get_content_versions(
        self,
        category,
        source,
        project_id,
        game_version,
        loader,
    ):
        if category not in MODRINTH_PROJECT_TYPE:
            return {"ok": False, "message": "该分类暂不支持"}

        if source not in ("modrinth", "curseforge"):
            return {"ok": False, "message": "未知的下载源"}

        cache_key = f"{source}:{project_id}"
        items = None
        cached = self._content_version_cache.get(cache_key)

        if cached and time.time() - cached[0] < 86400:
            items = cached[1]

        if items is None:
            disk_entry = (
                self._load_content_version_disk_cache().get(cache_key)
            )

            if (
                isinstance(disk_entry, dict)
                and isinstance(disk_entry.get("items"), list)
                and time.time()
                - float(disk_entry.get("saved_at") or 0)
                < 86400
            ):
                items = disk_entry["items"]
                self._content_version_cache[cache_key] = (
                    time.time(),
                    items,
                )

        if items is None:
            items = []

            if source == "modrinth":
                for version in self._modrinth_versions(project_id):
                    files = version.get("files") or []
                    primary = next(
                        (
                            item
                            for item in files
                            if item.get("primary")
                        ),
                        files[0] if files else None,
                    )
                    if not primary:
                        continue
                    items.append(
                        {
                            "version_id": version.get("id", ""),
                            "version_name": (
                                version.get("version_number")
                                or version.get("name")
                                or ""
                            ),
                            "game_versions": version.get(
                                "game_versions"
                            )
                            or [],
                            "loaders": version.get("loaders") or [],
                            "file_name": primary.get("filename") or "",
                            "date": version.get("date_published") or "",
                        }
                    )
            else:
                loader_names = {
                    "Forge": "forge",
                    "Fabric": "fabric",
                    "NeoForge": "neoforge",
                    "Quilt": "quilt",
                }

                for item in self._curseforge_files(project_id):
                    game_versions = item.get("gameVersions") or []
                    items.append(
                        {
                            "version_id": str(item.get("id") or ""),
                            "version_name": (
                                item.get("displayName")
                                or item.get("fileName")
                                or ""
                            ),
                            "game_versions": [
                                value
                                for value in game_versions
                                if re.match(r"^\d+\.\d+", value)
                            ],
                            "loaders": [
                                loader_names[value]
                                for value in game_versions
                                if value in loader_names
                            ],
                            "file_name": item.get("fileName") or "",
                            "date": item.get("fileDate") or "",
                        }
                    )

            self._content_version_cache[cache_key] = (
                time.time(),
                items,
            )
            disk = self._load_content_version_disk_cache()
            disk[cache_key] = {
                "saved_at": time.time(),
                "items": items,
            }
            self._save_content_version_disk_cache()

        items.sort(
            key=lambda item: item.get("date") or "",
            reverse=True,
        )

        target_dir = ""
        current_game_version = ""
        current_loader = ""

        try:
            context = self._content_context()
            current_game_version = context["game_version"]
            current_loader = context["loader"]
            folder = {
                "mods": "mods",
                "shaders": "shaderpacks",
                "resourcepacks": "resourcepacks",
            }[category]
            target_dir = str(context["version_folder"] / folder)
        except Exception:
            pass

        return {
            "ok": True,
            "items": items,
            "target_dir": target_dir,
            "game_version": game_version,
            "loader": loader,
            "current_game_version": current_game_version,
            "current_loader": current_loader,
        }

    def _version_content_folder(self, category):
        folder_name = {
            "mods": "mods",
            "shaders": "shaderpacks",
            "resourcepacks": "resourcepacks",
        }.get(category)

        if not folder_name:
            raise RuntimeError("不支持的分类")

        context = self._content_context()
        return context["version_folder"] / folder_name

    def list_version_content(self, category):
        try:
            folder = self._version_content_folder(category)
        except Exception as exc:
            return {"ok": False, "message": str(exc)}

        self._load_translation_cache()
        items = []

        if folder.is_dir():
            for path in sorted(folder.iterdir()):
                if not path.is_file():
                    continue

                name = path.name
                disabled = name.lower().endswith(".disabled")
                base = name[:-9] if disabled else name

                if Path(base).suffix.lower() not in (".jar", ".zip"):
                    continue

                stem = Path(base).stem
                bracket = re.match(r"^\[([^\]]+)\]", stem)
                chinese = bracket.group(1).strip() if bracket else ""
                english = re.sub(
                    r"^\[[^\]]+\]",
                    "",
                    stem,
                ).strip()

                if not chinese:
                    lowered = english.lower()
                    for key, value in self._translation_cache.items():
                        if value and key and key in lowered:
                            chinese = value
                            break

                items.append(
                    {
                        "file": name,
                        "english_name": english or stem,
                        "chinese_name": "" if chinese == english else chinese,
                        "disabled": disabled,
                        "size": path.stat().st_size,
                    }
                )

        return {
            "ok": True,
            "folder": str(folder),
            "items": items,
        }

    def toggle_version_content(self, category, filename):
        try:
            folder = self._version_content_folder(category)
        except Exception as exc:
            return {"ok": False, "message": str(exc)}

        path = folder / Path(str(filename)).name

        if not path.is_file():
            return {"ok": False, "message": "文件不存在"}

        if path.name.lower().endswith(".disabled"):
            target = path.with_name(path.name[:-9])
        else:
            target = path.with_name(path.name + ".disabled")

        try:
            path.rename(target)
        except Exception as exc:
            return {"ok": False, "message": str(exc)}

        return {
            "ok": True,
            "file": target.name,
            "disabled": target.name.lower().endswith(".disabled"),
        }

    def delete_version_content(self, category, filename):
        try:
            folder = self._version_content_folder(category)
        except Exception as exc:
            return {"ok": False, "message": str(exc)}

        path = folder / Path(str(filename)).name

        if not path.is_file():
            return {"ok": False, "message": "文件不存在"}

        try:
            _send_to_recycle_bin(path)
        except Exception:
            trash = self.config_path.parent / "trash"
            trash.mkdir(parents=True, exist_ok=True)
            target = trash / f"{int(time.time())}-{path.name}"
            try:
                shutil.move(str(path), str(target))
            except Exception as exc:
                return {"ok": False, "message": str(exc)}

        return {"ok": True, "file": path.name}

    def _cached_translation(self, title, slug):
        for value in (slug, title):
            key = str(value or "").strip().lower()
            if key and key in self._translation_cache:
                return self._translation_cache[key]
        return None

    def _translation_worker(self, entries):
        try:
            with ThreadPoolExecutor(max_workers=2) as executor:
                futures = [
                    executor.submit(
                        self._mcmod_translation,
                        title,
                        slug,
                    )
                    for _, (title, slug) in entries
                ]

                for future in as_completed(futures):
                    try:
                        future.result()
                    except Exception:
                        continue

            self._save_translation_cache()
        finally:
            with self._translation_lock:
                for key, _ in entries:
                    self._translation_inflight.discard(key)

    def get_content_translations(self, items, wait=False):
        if not isinstance(items, list):
            return {
                "ok": True,
                "translations": {},
                "pending": 0,
            }

        self._load_translation_cache()

        unique = {}
        for item in items:
            if not isinstance(item, dict):
                continue
            key = f"{item.get('source', '')}:{item.get('project_id', '')}"
            title = item.get("title") or ""
            slug = item.get("slug") or ""
            if key and title:
                unique[key] = (title, slug)

        translations = {}
        pending = []

        for key, (title, slug) in unique.items():
            translated = self._cached_translation(title, slug)

            if translated is None:
                pending.append((key, (title, slug)))
            elif translated:
                translations[key] = translated

        if wait and pending:
            for key, (title, slug) in pending:
                translation = self._mcmod_translation(title, slug)
                if translation:
                    translations[key] = translation
            pending = []
        elif pending:
            with self._translation_lock:
                new_entries = [
                    entry
                    for entry in pending
                    if entry[0] not in self._translation_inflight
                ]

                for key, _ in new_entries:
                    self._translation_inflight.add(key)

            if new_entries:
                threading.Thread(
                    target=self._translation_worker,
                    args=(new_entries,),
                    daemon=True,
                ).start()

        return {
            "ok": True,
            "translations": translations,
            "pending": len(pending),
        }

    def _content_file_modrinth(
        self,
        category,
        project_id,
        game_version,
        loader,
        version_id="",
    ):
        versions = self._modrinth_versions(project_id)
        compatible = []

        for version in versions:
            if version_id:
                if version.get("id") != version_id:
                    continue
                compatible.append(version)
                continue

            if game_version and game_version not in version.get(
                "game_versions",
                [],
            ):
                continue

            if (
                category == "mods"
                and loader
                and loader not in version.get("loaders", [])
            ):
                continue

            compatible.append(version)

        compatible.sort(
            key=lambda item: item.get("date_published", ""),
            reverse=True,
        )

        if not compatible:
            raise RuntimeError(
                "未找到所选模组版本"
                if version_id
                else "没有找到兼容当前版本的文件"
            )

        version = compatible[0]
        files = version.get("files") or []
        file_info = next(
            (item for item in files if item.get("primary")),
            files[0] if files else None,
        )

        if not file_info:
            raise RuntimeError("项目没有可下载文件")

        return {
            "url": file_info.get("url", ""),
            "sha1": (file_info.get("hashes") or {}).get("sha1", ""),
            "file_name": file_info.get("filename", ""),
            "version": version.get("version_number", ""),
        }

    def _content_file_curseforge(
        self,
        category,
        project_id,
        game_version,
        loader,
        version_id="",
    ):
        compatible = []
        loader_names = {
            "forge": "Forge",
            "fabric": "Fabric",
            "neoforge": "NeoForge",
            "quilt": "Quilt",
        }

        for item in self._curseforge_files(project_id):
            game_versions = item.get("gameVersions") or []
            if version_id:
                if str(item.get("id")) != str(version_id):
                    continue
                compatible.append(item)
                continue

            if game_version and game_version not in game_versions:
                continue

            if (
                category == "mods"
                and loader
                and loader_names.get(loader)
                not in game_versions
            ):
                continue

            compatible.append(item)

        compatible.sort(
            key=lambda item: item.get("fileDate", ""),
            reverse=True,
        )

        if not compatible:
            raise RuntimeError(
                "未找到所选模组版本"
                if version_id
                else "没有找到兼容当前版本的文件"
            )

        file_info = compatible[0]
        sha1 = ""
        for item in file_info.get("hashes", []):
            if item.get("algo") == 1:
                sha1 = item.get("value", "")
                break

        return {
            "url": file_info.get("downloadUrl", ""),
            "sha1": sha1,
            "file_name": file_info.get("fileName", ""),
            "version": file_info.get("displayName", ""),
        }

    def start_content_download(
        self,
        category,
        source,
        project_id,
        title,
        slug,
        game_version="",
        version_id="",
        target_dir="",
    ):
        current = self.download_state.snapshot()
        if current["running"]:
            return {"ok": False, "message": "已有下载任务正在进行"}

        thread = threading.Thread(
            target=self._content_download_worker,
            args=(
                category,
                source,
                str(project_id),
                title,
                slug,
                game_version,
                version_id,
                target_dir,
            ),
            daemon=True,
        )
        thread.start()
        return {"ok": True, "message": "已开始下载"}

    def _content_download_worker(
        self,
        category,
        source,
        project_id,
        title,
        slug,
        game_version="",
        version_id="",
        target_dir="",
    ):
        self.download_state.begin(f"正在获取 {title}")

        try:
            context = self._content_context()
            game_version = (
                str(game_version or "").strip()
                or context["game_version"]
            )
            loader = context["loader"]

            if source == "modrinth":
                file_info = self._content_file_modrinth(
                    category,
                    project_id,
                    game_version,
                    loader,
                    version_id,
                )
            elif source == "curseforge":
                file_info = self._content_file_curseforge(
                    category,
                    project_id,
                    game_version,
                    loader,
                    version_id,
                )
            else:
                raise RuntimeError("未知的下载源")

            if not file_info.get("url"):
                raise RuntimeError("文件下载地址为空")

            translation = self._mcmod_translation(title, slug)
            english_name = self._safe_content_name(slug or title)
            prefix = (
                f"[{self._safe_content_name(translation)}]"
                if translation
                else ""
            )
            suffix = Path(file_info.get("file_name", "")).suffix
            if not suffix:
                suffix = Path(
                    urllib.parse.urlparse(
                        file_info["url"]
                    ).path
                ).suffix or ".jar"

            raw_version = (
                file_info.get("version")
                or Path(file_info.get("file_name", "")).stem
                or "latest"
            )
            if str(raw_version).lower().endswith(suffix.lower()):
                raw_version = str(raw_version)[:-len(suffix)]

            if game_version and game_version in str(raw_version):
                tail = str(raw_version).split(game_version, 1)[1]
                raw_version = tail.lstrip("-_.") or str(raw_version)

            file_version = self._safe_content_name(raw_version)

            target_folder = (
                Path(str(target_dir)).expanduser()
                if str(target_dir or "").strip()
                else context["version_folder"] / {
                    "mods": "mods",
                    "shaders": "shaderpacks",
                    "resourcepacks": "resourcepacks",
                }[category]
            )
            target_folder.mkdir(parents=True, exist_ok=True)

            filename = (
                f"{prefix}{english_name}-{game_version}-"
                f"{file_version}{suffix}"
            )
            target = target_folder / filename
            self.download_state.update(
                10,
                f"正在下载 {title}",
            )
            self._run_download_jobs(
                [
                    {
                        "urls": (file_info["url"],),
                        "target": target,
                        "sha1": file_info.get("sha1", ""),
                        "label": f"下载 {filename}",
                    }
                ],
                workers=1,
            )
            result = {
                "category": category,
                "path": str(target),
                "filename": filename,
                "game_version": game_version,
                "loader": loader,
            }
            self.download_state.finish(
                result,
                f"{filename} 下载完成",
            )
        except DownloadCancelled:
            self.download_state.cancel()
        except Exception as exc:
            self.download_state.fail(exc)
