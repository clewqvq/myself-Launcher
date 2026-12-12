function startDownloadPolling() {
  clearInterval(downloadPollTimer);
  downloadPollTimer = setInterval(pollDownloadStatus, 600);
  pollDownloadStatus();
}

const LOADER_LABELS = {
  "": "原版",
  vanilla: "原版",
  fabric: "Fabric",
  forge: "Forge",
  neoforge: "NeoForge",
  quilt: "Quilt",
};

function loaderLabel(value) {
  return LOADER_LABELS[value] || value || "原版";
}

function addDetailOption(container, value, label, active, handler) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = `download-detail-option${
    active ? " is-active" : ""
  }`;
  button.dataset.value = value;
  button.textContent = label;
  button.addEventListener("click", handler);
  container.appendChild(button);
}

function renderDetailOptions() {
  const gameVersions = Array.from(
    new Set(
      detailVersions.flatMap((item) => item.game_versions || [])
    )
  );
  gameVersions.sort((a, b) =>
    String(b).localeCompare(String(a), undefined, { numeric: true })
  );

  if (detailCurrentGameVersion) {
    const index = gameVersions.indexOf(detailCurrentGameVersion);
    if (index > 0) {
      gameVersions.splice(index, 1);
      gameVersions.unshift(detailCurrentGameVersion);
    }
  }

  if (!gameVersions.includes(selectedDetailGameVersion)) {
    selectedDetailGameVersion = gameVersions[0] || "";
  }

  detailGameVersions.replaceChildren();
  gameVersions.slice(0, 24).forEach((value) => {
    addDetailOption(
      detailGameVersions,
      value,
      value,
      value === selectedDetailGameVersion,
      () => {
        selectedDetailGameVersion = value;
        selectedDetailVersion = null;
        renderDetailOptions();
      }
    );
  });

  const scoped = detailVersions.filter(
    (item) =>
      !selectedDetailGameVersion ||
      (item.game_versions || []).includes(selectedDetailGameVersion)
  );
  const pool = scoped.length ? scoped : detailVersions;
  const loaders = Array.from(
    new Set(pool.flatMap((item) => item.loaders || []))
  );

  if (!loaders.includes(selectedDetailLoader)) {
    selectedDetailLoader = loaders.includes(detailCurrentLoader)
      ? detailCurrentLoader
      : loaders[0] || "";
  }

  detailLoaders.replaceChildren();
  loaders.forEach((value) => {
    addDetailOption(
      detailLoaders,
      value,
      loaderLabel(value),
      value === selectedDetailLoader,
      () => {
        selectedDetailLoader = value;
        selectedDetailVersion = null;
        renderDetailOptions();
      }
    );
  });

  const matches = pool
    .filter(
      (item) =>
        !selectedDetailLoader ||
        (item.loaders || []).includes(selectedDetailLoader)
    )
    .sort((a, b) =>
      String(b.date || "").localeCompare(String(a.date || ""))
    );

  if (
    !matches.some(
      (item) => item.version_id === selectedDetailVersion?.version_id
    )
  ) {
    selectedDetailVersion = matches[0] || null;
  }

  detailModVersions.replaceChildren();

  if (!matches.length) {
    const empty = document.createElement("span");
    empty.className = "download-detail-target";
    empty.textContent = "无可用版本";
    detailModVersions.appendChild(empty);
  }

  matches.slice(0, 30).forEach((item) => {
    addDetailOption(
      detailModVersions,
      item.version_id,
      item.version_name || item.file_name || item.version_id,
      item.version_id === selectedDetailVersion?.version_id,
      () => {
        selectedDetailVersion = item;
        renderDetailOptions();
      }
    );
  });

  downloadDetailDownload.disabled = !selectedDetailVersion;
}

async function openContentDetail(item) {
  if (!window.pywebview?.api?.get_content_versions) {
    return;
  }

  detailItem = item;
  detailVersions = [];
  selectedDetailVersion = null;
  selectedDetailGameVersion = "";
  selectedDetailLoader = "";
  downloadDetailTitle.textContent = contentDisplayTitle(item);
  downloadDetailTarget.textContent = "";
  detailGameVersions.replaceChildren();
  detailLoaders.replaceChildren();
  detailModVersions.replaceChildren();
  downloadDetailDownload.disabled = true;
  showDownloadPanel(downloadDetailPanel);

  const loading = document.createElement("span");
  loading.className = "download-detail-target";
  loading.textContent = "正在加载";
  detailModVersions.appendChild(loading);

  const cacheKey = [
    selectedSourceFolder,
    selectedVersionId,
    selectedDownloadCategory,
    item.source,
    item.project_id,
  ].join("|");
  const cached = contentDetailCache.get(cacheKey);

  if (cached) {
    detailVersions = cached.items || [];
    detailTargetDir = cached.target_dir || "";
    detailCurrentGameVersion =
      cached.current_game_version || selectedGameVersion || "";
    detailCurrentLoader = cached.current_loader || "";
    downloadDetailTarget.textContent = detailTargetDir
      ? `保存到 ${detailTargetDir}`
      : "请先导入游戏版本";
    renderDetailOptions();
    return;
  }

  try {
    const result =
      await window.pywebview.api.get_content_versions(
        selectedDownloadCategory,
        item.source,
        item.project_id,
        readContentGameVersion(),
        ""
      );

    if (!result.ok) {
      throw new Error(result.message || "读取模组版本失败");
    }

    detailVersions = result.items || [];
    detailTargetDir = result.target_dir || "";
    detailCurrentGameVersion =
      result.current_game_version || selectedGameVersion || "";
    detailCurrentLoader = result.current_loader || "";
    downloadDetailTarget.textContent = detailTargetDir
      ? `保存到 ${detailTargetDir}`
      : "请先导入游戏版本";
    contentDetailCache.set(cacheKey, result);
    renderDetailOptions();
  } catch (error) {
    detailModVersions.replaceChildren();
    const message = document.createElement("span");
    message.className = "download-detail-target";
    message.textContent = error?.message || "读取模组版本失败";
    detailModVersions.appendChild(message);
  }
}

function showConfirm(message, action) {
  confirmMessage.textContent = message;
  pendingDownloadAction = action;
  confirmDialog.hidden = false;
  confirmYes.focus();
}

function closeConfirm() {
  confirmDialog.hidden = true;
  pendingDownloadAction = null;
}

function startDetailDownload() {
  if (selectedDetailVersion) {
    handleContentDownload(detailItem, selectedDetailVersion.version_id);
  }
}

function requestDetailDownload() {
  if (!detailItem || !selectedDetailVersion) {
    return;
  }

  const messages = [];

  if (
    detailCurrentGameVersion &&
    selectedDetailGameVersion &&
    detailCurrentGameVersion !== selectedDetailGameVersion
  ) {
    messages.push(
      `当前游戏版本为${detailCurrentGameVersion}，与${detailItem.title}的${selectedDetailGameVersion}版本不匹配，是否下载`
    );
  }

  if (
    selectedDownloadCategory === "mods" &&
    detailCurrentLoader &&
    selectedDetailLoader &&
    detailCurrentLoader !== selectedDetailLoader
  ) {
    messages.push(
      `当前游戏加载器为${loaderLabel(detailCurrentLoader)}，与${detailItem.title}的${loaderLabel(selectedDetailLoader)}加载器不匹配，是否下载`
    );
  }

  if (messages.length) {
    showConfirm(messages.join("；"), startDetailDownload);
    return;
  }

  startDetailDownload();
}

