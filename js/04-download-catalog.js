const DOWNLOAD_CATEGORY_LABELS = {
  vanilla: "原版",
  mods: "模组",
  shaders: "光影",
  resourcepacks: "材质包",
  datapacks: "数据包",
};

function formatDownloadDate(value) {
  if (!value) {
    return "";
  }

  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) {
    return value.slice(0, 10);
  }

  return parsed.toLocaleDateString("zh-CN");
}

function showDownloadPanel(panel) {
  downloadCatalogPanel.hidden = panel !== downloadCatalogPanel;
  downloadLoaderPanel.hidden = panel !== downloadLoaderPanel;
  downloadBrowserPanel.hidden = panel !== downloadBrowserPanel;
  downloadPlaceholderPanel.hidden =
    panel !== downloadPlaceholderPanel;
  downloadProgressPanel.hidden =
    panel !== downloadProgressPanel;
  downloadDetailPanel.hidden =
    panel !== downloadDetailPanel;
}

function appendDownloadVersions(list, versions) {
  if (list.dataset.rendered === "true") {
    return;
  }

  list.dataset.rendered = "true";
  const fragment = document.createDocumentFragment();

  for (const version of versions) {
    const item = document.createElement("button");
    item.type = "button";
    item.className = "download-version-button";
    item.dataset.versionId = version.id;

    const versionLabel = document.createElement("span");
    versionLabel.className = "download-version-id";
    versionLabel.textContent = version.id;

    const date = document.createElement("span");
    date.className = "download-version-date";
    date.textContent = formatDownloadDate(version.release_time);

    item.append(versionLabel, date);
    item.addEventListener("click", () => {
      openLoaderSelection(version.id);
    });
    fragment.appendChild(item);
  }

  list.appendChild(fragment);
}

function renderDownloadCatalog() {
  versionCategoryList.replaceChildren();
  downloadLoading.classList.add("is-hidden");
  const fragment = document.createDocumentFragment();

  downloadCatalog.forEach((group, index) => {
    const details = document.createElement("details");
    details.className = "version-category-group";
    details.open = index === 0;

    const summary = document.createElement("summary");
    const label = document.createElement("span");
    label.textContent = group.label;
    const count = document.createElement("span");
    count.className = "version-category-count";
    count.textContent = String(group.versions.length);
    summary.append(label, count);

    const list = document.createElement("div");
    list.className = "download-version-list";
    details.append(summary, list);

    details.addEventListener("toggle", () => {
      if (details.open) {
        appendDownloadVersions(list, group.versions);
      }
    });

    if (details.open) {
      appendDownloadVersions(list, group.versions);
    }

    fragment.appendChild(details);
  });

  versionCategoryList.appendChild(fragment);
}

async function loadDownloadCatalog() {
  if (!window.pywebview?.api?.get_minecraft_versions) {
    downloadLoading.textContent = "仅 exe 支持下载";
    downloadLoading.classList.remove("is-hidden");
    versionCategoryList.replaceChildren();
    return;
  }

  downloadLoading.textContent = "正在加载";
  downloadLoading.classList.remove("is-hidden");

  try {
    const result =
      await window.pywebview.api.get_minecraft_versions();

    if (!result.ok) {
      throw new Error(result.message || "读取版本列表失败");
    }

    downloadCatalog = Array.isArray(result.groups)
      ? result.groups
      : [];
    renderDownloadVersionOptions();
    renderDownloadCatalog();
  } catch (error) {
    downloadLoading.textContent =
      error?.message || "读取版本列表失败";
    downloadLoading.classList.remove("is-hidden");
    versionCategoryList.replaceChildren();
  }
}

function formatDownloadCount(value) {
  const count = Number(value) || 0;

  if (count >= 100000000) {
    return `${(count / 100000000).toFixed(1)}亿`;
  }

  if (count >= 10000) {
    return `${(count / 10000).toFixed(1)}万`;
  }

  return String(count);
}

function contentDisplayTitle(item) {
  const translation = contentTranslations.get(
    `${item.source}:${item.project_id}`
  );
  return translation ? `[${translation}] ${item.title}` : item.title;
}

function applyContentTranslations(translations) {
  let changed = false;

  Object.entries(translations || {}).forEach(([key, value]) => {
    if (!value || contentTranslations.get(key) === value) {
      return;
    }

    contentTranslations.set(key, value);
    changed = true;
  });

  if (!changed) {
    return;
  }

  downloadResultList
    .querySelectorAll(".download-result-item")
    .forEach((button) => {
      const translation = contentTranslations.get(
        button.dataset.resultKey
      );

      if (!translation) {
        return;
      }

      const title = button.querySelector(".download-result-title");

      if (title) {
        title.textContent = `[${translation}] ${button.dataset.title}`;
      }
    });
}

async function updateContentTranslations(items) {
  if (
    !window.pywebview?.api?.get_content_translations ||
    !items.length
  ) {
    return;
  }

  const translateBatch = async (batch, attempts = 30) => {
    if (!batch.length) {
      return;
    }

    try {
      const result =
        await window.pywebview.api.get_content_translations(
          batch.map((item) => ({
            source: item.source,
            project_id: item.project_id,
            title: item.title,
            slug: item.slug || "",
          }))
        );

      if (result?.ok) {
        applyContentTranslations(result.translations || {});

        if (Number(result.pending) > 0 && attempts > 0) {
          setTimeout(
            () => translateBatch(batch, attempts - 1),
            700
          );
        }
      }
    } catch {
      // 译名获取失败时保留英文原名。
    }
  };

  await translateBatch(items.slice(0, 10));
  translateBatch(items.slice(10));
}

function renderDownloadVersionOptions() {
  if (!downloadVersionOptions) {
    return;
  }

  const ids = [];

  downloadCatalog.forEach((group) => {
    (group.versions || []).forEach((version) => {
      if (version.id) {
        ids.push(version.id);
      }
    });
  });

  const fragment = document.createDocumentFragment();

  ids.forEach((id) => {
    const option = document.createElement("option");
    option.value = id;
    fragment.appendChild(option);
  });

  downloadVersionOptions.replaceChildren(fragment);

  if (!contentGameVersion) {
    contentGameVersion = defaultContentGameVersion(ids[0] || "");
  }

  if (!downloadVersionInput.value) {
    downloadVersionInput.value = contentGameVersion;
  }
}

function mcVersionFromText(value) {
  const match = String(value || "").match(/\d+\.\d+(?:\.\d+)?/);
  return match ? match[0] : "";
}

function defaultContentGameVersion(fallback = "") {
  return (
    selectedGameVersion ||
    mcVersionFromText(selectedVersionId) ||
    mcVersionFromText(currentVersion) ||
    fallback
  );
}

function readContentGameVersion() {
  const value = downloadVersionInput.value.trim();

  if (value) {
    contentGameVersion = value;
  } else if (!contentGameVersion) {
    contentGameVersion = defaultContentGameVersion();
    downloadVersionInput.value = contentGameVersion;
  }

  return contentGameVersion;
}

function syncContentVersionFromSelection() {
  if (contentVersionManual || !downloadVersionInput) {
    return;
  }

  contentGameVersion = defaultContentGameVersion();
  downloadVersionInput.value = contentGameVersion;
}

function renderContentResults(items) {
  downloadResultList.replaceChildren();

  if (!items.length) {
    const empty = document.createElement("div");
    empty.className = "download-browser-status";
    empty.textContent = "无结果";
    downloadResultList.appendChild(empty);
    return;
  }

  const fragment = document.createDocumentFragment();

  for (const item of items) {
    const resultKey = `${item.source}:${item.project_id}`;
    const button = document.createElement("button");
    button.type = "button";
    button.className = "download-result-item";
    button.dataset.source = item.source;
    button.dataset.projectId = item.project_id;
    button.dataset.resultKey = resultKey;
    button.dataset.title = item.title;
    button.dataset.slug = item.slug || "";

    const icon = document.createElement("span");
    icon.className = "download-result-icon";
    if (item.icon_url) {
      icon.style.backgroundImage = `url("${item.icon_url}")`;
    }

    const copy = document.createElement("span");
    copy.className = "download-result-copy";
    const title = document.createElement("strong");
    title.className = "download-result-title";
    title.textContent = contentDisplayTitle(item);
    const description = document.createElement("span");
    description.className = "download-result-description";
    description.textContent = item.description || "";
    copy.append(title, description);

    const meta = document.createElement("span");
    meta.className = "download-result-meta";
    const source = document.createElement("span");
    source.className = "download-result-source";
    source.textContent = item.source_label;
    const downloads = document.createElement("span");
    downloads.className = "download-result-downloads";
    downloads.title = "下载量";
    downloads.textContent = formatDownloadCount(item.downloads);
    meta.append(source, downloads);

    button.append(icon, copy, meta);
    button.addEventListener("click", () => {
      openContentDetail(item);
    });
    fragment.appendChild(button);
  }

  downloadResultList.appendChild(fragment);
}

function updateContentPagination() {
  downloadPageLabels.forEach((label) => {
    label.textContent = `第 ${contentSearchPage} 页`;
  });
  downloadPagePrevButtons.forEach((button) => {
    button.disabled = contentSearchPage <= 1 || contentSearchPending;
  });
  downloadPageNextButtons.forEach((button) => {
    button.disabled = !contentSearchHasMore || contentSearchPending;
  });
}

async function loadContentSearch(page = 1) {
  if (
    !window.pywebview?.api?.search_content ||
    !["mods", "shaders", "resourcepacks"].includes(
      selectedDownloadCategory
    )
  ) {
    return;
  }

  contentSearchPending = true;
  contentSearchPage = Math.max(1, page);
  updateContentPagination();
  downloadResultList.replaceChildren();
  const status = document.createElement("div");
  status.className = "download-browser-status";
  status.textContent = "正在加载";
  downloadResultList.appendChild(status);

  try {
    const result = await window.pywebview.api.search_content(
      selectedDownloadCategory,
      downloadSearchInput.value.trim(),
      readContentGameVersion(),
      "",
      contentSearchPage
    );

    if (!result.ok) {
      throw new Error(result.message || "读取内容列表失败");
    }

    const items = result.items || [];
    contentSearchHasMore = Boolean(result.has_more);
    renderContentResults(items);
    updateContentTranslations(items);
  } catch (error) {
    downloadResultList.replaceChildren();
    const message = document.createElement("div");
    message.className = "download-browser-status";
    message.textContent = error?.message || "读取内容列表失败";
    downloadResultList.appendChild(message);
    contentSearchHasMore = false;
  } finally {
    contentSearchPending = false;
    updateContentPagination();
  }
}

