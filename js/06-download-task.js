async function handleContentDownload(item, versionId = "") {
  if (!window.pywebview?.api?.start_content_download) {
    return;
  }

  let targetDir = "";

  if (window.pywebview?.api?.choose_download_folder) {
    const chosen =
      await window.pywebview.api.choose_download_folder(
        selectedDownloadCategory
      );

    if (chosen?.cancelled) {
      return;
    }

    targetDir = chosen?.ok ? chosen.path || "" : "";
  }

  downloadConfirmButton.hidden = true;
  downloadFinished = false;
  showDownloadPanel(downloadProgressPanel);
  downloadCancelButton.hidden = false;
  downloadCancelButton.disabled = false;
  updateDownloadProgress({
    progress: 1,
    message: `准备下载 ${item.title}`,
  });
  syncDownloadRing({
    progress: 1,
    message: `准备下载 ${item.title}`,
    error: "",
    running: true,
  });

  try {
    const result =
      await window.pywebview.api.start_content_download(
        selectedDownloadCategory,
        item.source,
        item.project_id,
        item.title,
        item.slug || "",
        readContentGameVersion(),
        versionId,
        targetDir
      );

    if (!result.ok) {
      throw new Error(result.message || "无法开始下载");
    }

    startDownloadPolling();
  } catch (error) {
    downloadCancelButton.hidden = true;
    downloadProgressMessage.textContent =
      error?.message || "无法开始下载";
  }
}

function selectDownloadCategory(category) {
  selectedDownloadCategory = category;
  selectedDownloadVersionId = "";
  selectedDownloadLoaderId = "";
  downloadFinished = false;
  downloadConfirmButton.hidden = true;
  downloadConfirmButton.disabled = true;
  downloadConfirmButton.textContent = "确定";

  downloadCategoryButtons.forEach((button) => {
    button.classList.toggle(
      "is-active",
      button.dataset.downloadCategory === category
    );
  });

  const label = DOWNLOAD_CATEGORY_LABELS[category] || "下载";
  downloadTitle.textContent = label;

  if (category === "vanilla") {
    showDownloadPanel(downloadCatalogPanel);
    if (!downloadCatalog.length) {
      loadDownloadCatalog();
    }
    return;
  }

  if (
    ["mods", "shaders", "resourcepacks"].includes(category)
  ) {
    downloadSearchInput.value = "";
    contentSearchPage = 1;
    readContentGameVersion();
    showDownloadPanel(downloadBrowserPanel);
    loadContentSearch(1);
    return;
  }

  downloadPlaceholderTitle.textContent = label;
  downloadPlaceholderPanel.dataset.category = category;
  showDownloadPanel(downloadPlaceholderPanel);
}

function openDownloadCenter() {
  closeCornerPanel();
  closeAccountMenu();
  launcher.dataset.view = "download";
  selectDownloadCategory("vanilla");

  if (!downloadCatalog.length) {
    loadDownloadCatalog();
  }
}

function createLoaderOption(loader) {
  const item = document.createElement("button");
  item.type = "button";
  item.className = "loader-option";
  item.dataset.loaderId = loader.id;

  const name = document.createElement("strong");
  name.textContent = loader.version
    ? `${loader.name} ${loader.version}`
    : loader.name;
  const description = document.createElement("span");
  description.textContent = loader.description || "";
  item.append(name, description);

  item.addEventListener("click", () => {
    selectedDownloadLoaderId = loader.id;
    loaderOptionList
      .querySelectorAll(".loader-option")
      .forEach((option) => {
        option.classList.toggle(
          "is-active",
          option.dataset.loaderId === loader.id
        );
      });
    downloadConfirmButton.hidden = false;
    downloadConfirmButton.disabled = false;
  });

  return item;
}

async function openLoaderSelection(versionId) {
  if (!window.pywebview?.api?.get_version_loaders) {
    return;
  }

  selectedDownloadVersionId = versionId;
  selectedDownloadLoaderId = "";
  selectedDownloadVersion.textContent = versionId;
  loaderOptionList.replaceChildren();
  downloadTitle.textContent = "选择加载器";
  downloadConfirmButton.hidden = true;
  downloadConfirmButton.disabled = true;
  showDownloadPanel(downloadLoaderPanel);

  loaderOptionList.appendChild(
    createLoaderOption({
      id: "vanilla",
      name: "原版",
      version: "",
      description: "Minecraft 官方版本，不加载模组",
    })
  );

  const loading = document.createElement("div");
  loading.className = "download-loading";
  loading.textContent = "正在加载";
  loaderOptionList.appendChild(loading);

  try {
    const result =
      await window.pywebview.api.get_version_loaders(versionId);

    if (!result.ok) {
      throw new Error(result.message || "读取加载器失败");
    }

    loaderOptionList.replaceChildren();

    for (const loader of result.loaders) {
      loaderOptionList.appendChild(createLoaderOption(loader));
    }
  } catch (error) {
    loaderOptionList.replaceChildren();
    const message = document.createElement("div");
    message.className = "download-loading";
    message.textContent = error?.message || "读取加载器失败";
    loaderOptionList.appendChild(message);
  }
}

function updateDownloadProgress(status) {
  const progress = Math.max(
    0,
    Math.min(100, Number(status.progress) || 0)
  );
  const message = status.message || "正在下载";

  if (progress !== lastDownloadProgress) {
    lastDownloadProgress = progress;
    downloadProgressFill.style.width = `${progress}%`;
    downloadProgressPercent.textContent = `${progress}%`;
  }

  if (message !== lastDownloadMessage) {
    lastDownloadMessage = message;
    downloadProgressMessage.textContent = message;
  }
}

function scheduleDownloadRingReset() {
  clearTimeout(downloadRingResetTimer);
  downloadRingResetTimer = setTimeout(() => {
    downloadRingVisible = false;
    updateLaunchRing(0);
  }, 5000);
}

function syncDownloadRing(status) {
  activeDownloadTask = status;
  downloadRingVisible = true;
  clearTimeout(downloadRingResetTimer);
  updateLaunchRing(status.progress || 0);
  launchRingButton.classList.toggle(
    "is-active",
    Boolean(status.running)
  );

  if (!status.running) {
    scheduleDownloadRingReset();
  }
}

function openDownloadTaskView() {
  if (!activeDownloadTask) {
    return;
  }

  closeCornerPanel();
  closeAccountMenu();
  launcher.dataset.view = "download";
  showDownloadPanel(downloadProgressPanel);
  updateDownloadProgress(activeDownloadTask);
  downloadCancelButton.hidden = !activeDownloadTask.running;
  downloadCancelButton.disabled = false;
  downloadConfirmButton.hidden = Boolean(activeDownloadTask.running);
  downloadConfirmButton.disabled = Boolean(activeDownloadTask.running);

  if (!activeDownloadTask.running && activeDownloadTask.progress >= 100) {
    downloadFinished = true;
    downloadConfirmButton.textContent = "完成";
  } else if (activeDownloadTask.error) {
    downloadFinished = false;
    downloadConfirmButton.textContent = "重试";
  }
}

async function pollDownloadStatus() {
  if (!window.pywebview?.api?.get_download_status) {
    return;
  }

  try {
    const status =
      await window.pywebview.api.get_download_status();
    updateDownloadProgress(status);
    syncDownloadRing(status);
    setLaunchStatus(status.error || status.message || "正在下载", Boolean(status.error));
    downloadCancelButton.hidden = !status.running;
    downloadCancelButton.disabled = false;

    if (status.cancelled) {
      clearInterval(downloadPollTimer);
      downloadPollTimer = null;
      downloadCancelButton.hidden = true;
      downloadConfirmButton.hidden = false;
      downloadConfirmButton.disabled = false;
      downloadConfirmButton.textContent = "重试";
      downloadFinished = false;
      return;
    }

    if (status.error) {
      clearInterval(downloadPollTimer);
      downloadPollTimer = null;
      downloadCancelButton.hidden = true;
      downloadConfirmButton.hidden = false;
      downloadConfirmButton.disabled = false;
      downloadConfirmButton.textContent = "重试";
      downloadFinished = false;
      return;
    }

    if (!status.running && status.progress >= 100) {
      clearInterval(downloadPollTimer);
      downloadPollTimer = null;
      downloadCancelButton.hidden = true;
      downloadFinished = true;
      downloadConfirmButton.hidden = false;
      downloadConfirmButton.disabled = false;
      downloadConfirmButton.textContent = "完成";
      await loadAppState();
    }
  } catch {
    // Keep polling while the native downloader is processing.
  }
}

async function startSelectedDownload() {
  if (downloadFinished) {
    launcher.dataset.view = "home";
    return;
  }

  if (
    !selectedDownloadVersionId ||
    !selectedDownloadLoaderId
  ) {
    return;
  }

  if (!window.pywebview?.api?.start_version_download) {
    downloadProgressMessage.textContent = "仅 exe 支持下载";
    return;
  }

  let targetRoot = "";

  if (window.pywebview?.api?.choose_download_folder) {
    const chosen =
      await window.pywebview.api.choose_download_folder("vanilla");

    if (chosen?.cancelled) {
      return;
    }

    targetRoot = chosen?.ok ? chosen.path || "" : "";
  }

  downloadConfirmButton.hidden = true;
  showDownloadPanel(downloadProgressPanel);
  downloadCancelButton.hidden = false;
  downloadCancelButton.disabled = false;
  updateDownloadProgress({
    progress: 1,
    message: "正在准备下载",
  });
  syncDownloadRing({
    progress: 1,
    message: "正在准备下载",
    error: "",
    running: true,
  });

  try {
    const result =
      await window.pywebview.api.start_version_download(
        selectedDownloadVersionId,
        selectedDownloadLoaderId,
        targetRoot
      );

    if (!result.ok) {
      throw new Error(result.message || "无法开始下载");
    }

    startDownloadPolling();
  } catch (error) {
    downloadProgressMessage.textContent =
      error?.message || "无法开始下载";
    downloadConfirmButton.hidden = false;
    downloadConfirmButton.disabled = false;
    downloadConfirmButton.textContent = "重试";
  }
}

function handleDownloadBack() {
  if (!downloadDetailPanel.hidden) {
    showDownloadPanel(downloadBrowserPanel);
    return;
  }

  if (!downloadLoaderPanel.hidden) {
    selectedDownloadVersionId = "";
    selectedDownloadLoaderId = "";
    downloadTitle.textContent =
      DOWNLOAD_CATEGORY_LABELS[selectedDownloadCategory] || "原版";
    downloadConfirmButton.hidden = true;
    showDownloadPanel(downloadCatalogPanel);
    return;
  }

  downloadCancelButton.hidden = true;
  launcher.dataset.view = "home";
}

