const launchLogCloseButton = document.createElement("button");
launchLogCloseButton.type = "button";
launchLogCloseButton.className = "launch-log-close";
launchLogCloseButton.textContent = "×";
launchLogCloseButton.title = "关闭日志窗口";
launchLogCloseButton.setAttribute("aria-label", "关闭日志窗口");
launchLogPanel.appendChild(launchLogCloseButton);
let launchLogDismissed = false;

function launchLogHide() {
  launchLogDismissed = true;
  launchLogPanel.hidden = true;
  launchStatus.classList.add("is-log-dismissed");
  launchStatus.title = "显示游戏日志";
}

function launchLogShow() {
  launchLogDismissed = false;
  launchLogPanel.hidden = false;
  launchStatus.classList.remove("is-log-dismissed");
  launchStatus.removeAttribute("title");
}

launchLogCloseButton.addEventListener("click", launchLogHide);
launchStatus.addEventListener("click", () => {
  if (launchLogDismissed) {
    launchLogShow();
  }
});

versionChip.addEventListener("click", () => {
  animateVersionOpen();
});

versionHero.addEventListener("click", () => {
  versionHero.getAnimations().forEach((animation) => animation.cancel());
  launcher.dataset.view = "home";
});

function startRename() {
  isEditing = true;
  renameInput.value = currentVersion;
  renameRow.classList.add("is-editing");
  requestAnimationFrame(() => renameInput.focus());
}

async function commitRename() {
  if (!isEditing) {
    return;
  }

  isEditing = false;

  const nextVersion = renameInput.value.trim();

  if (nextVersion) {
    currentVersion = nextVersion;
  }

  renderVersion(currentVersion);
  renameRow.classList.remove("is-editing");
  renameInput.blur();
  await saveVersion(currentVersion);
  await Promise.all([
    refreshFolderState(),
    refreshVersionState(),
  ]);
}

renameButton.addEventListener("click", startRename);

renameInput.addEventListener("input", () => {
  renderVersion(renameInput.value.trim() || currentVersion);
});

renameInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter") {
    commitRename();
  }
});

renameInput.addEventListener("blur", commitRename);

cornerDownloadButton.addEventListener("click", openDownloadCenter);
cornerCrashButton.addEventListener("click", openCrashView);
launchRingButton.addEventListener("click", openDownloadTaskView);
downloadBackButton.addEventListener("click", handleDownloadBack);
downloadConfirmButton.addEventListener(
  "click",
  startSelectedDownload
);
downloadDetailBack.addEventListener("click", () => {
  showDownloadPanel(downloadBrowserPanel);
});
downloadDetailDownload.addEventListener(
  "click",
  requestDetailDownload
);
confirmYes.addEventListener("click", () => {
  const action = pendingDownloadAction;
  closeConfirm();
  if (action) {
    action();
  }
});
confirmNo.addEventListener("click", closeConfirm);
downloadCancelButton.addEventListener("click", async () => {
  if (!window.pywebview?.api?.cancel_download) {
    return;
  }

  downloadCancelButton.disabled = true;

  try {
    await window.pywebview.api.cancel_download();
  } catch {
    downloadCancelButton.disabled = false;
  }
});

contentManageButton.addEventListener("click", openManageView);
manageBack.addEventListener("click", () => {
  launcher.dataset.view = "version";
  closeManageMenu();
  closeManageDetail();
});
manageTabs.forEach((button) => {
  button.addEventListener("click", () => {
    selectManageCategory(button.dataset.manageCategory);
  });
});
manageMenuDetail.addEventListener("click", () => {
  const item = manageMenuItem;
  closeManageMenu();
  if (item) {
    openManageDetail(item);
  }
});
manageMenuDelete.addEventListener("click", () => {
  const item = manageMenuItem;
  closeManageMenu();
  deleteManageItem(item);
});
manageMenuToggle.addEventListener("click", () => {
  const item = manageMenuItem;
  closeManageMenu();
  toggleManageItem(item);
});
manageDetailToggle.addEventListener("click", () => {
  toggleManageItem(manageSelectedItem);
});
manageDetailDelete.addEventListener("click", () => {
  deleteManageItem(manageSelectedItem);
});
manageDetailClose.addEventListener("click", closeManageDetail);
crashBack.addEventListener("click", () => {
  launcher.dataset.view = "home";
  closeCrashLogDialog();
});
crashLogClose.addEventListener("click", closeCrashLogDialog);
crashLogExport.addEventListener("click", exportCrashLog);
crashLogDialog.addEventListener("click", (event) => {
  if (event.target === crashLogDialog) {
    closeCrashLogDialog();
  }
});
document.addEventListener("click", (event) => {
  if (!manageMenu.hidden && !manageMenu.contains(event.target)) {
    closeManageMenu();
  }
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    closeManageMenu();
    closeManageDetail();
    closeConfirm();
    closeCrashLogDialog();
  }
});

downloadCategoryButtons.forEach((button) => {
  button.addEventListener("click", () => {
    if (downloadPollTimer) {
      return;
    }
    selectDownloadCategory(button.dataset.downloadCategory);
  });
});

downloadSearchButton.addEventListener("click", () => {
  loadContentSearch(1);
});

downloadSearchInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter") {
    loadContentSearch(1);
  }
});

downloadVersionInput.addEventListener("change", () => {
  contentGameVersion = downloadVersionInput.value.trim();
  contentVersionManual = true;
  loadContentSearch(1);
});

downloadVersionInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter") {
    event.preventDefault();
    contentGameVersion = downloadVersionInput.value.trim();
    contentVersionManual = true;
    loadContentSearch(1);
  }
});

downloadPagePrevButtons.forEach((button) => {
  button.addEventListener("click", () => {
    if (contentSearchPage > 1) {
      loadContentSearch(contentSearchPage - 1);
    }
  });
});

downloadPageNextButtons.forEach((button) => {
  button.addEventListener("click", () => {
    if (contentSearchHasMore) {
      loadContentSearch(contentSearchPage + 1);
    }
  });
});

playerAvatar.addEventListener("contextmenu", (event) => {
  event.preventDefault();
  openAccountMenu();
});

playerAvatar.addEventListener("click", () => {
  toggleAccountMenu();
});

verifyPremiumButton.addEventListener("click", () => {
  closeAccountMenu();
  handlePremiumLogin();
});

logoutAccountButton.addEventListener("click", () => {
  handleLogoutAccount();
});

cornerMenu.addEventListener("mouseenter", openCornerPanel);
cornerMenu.addEventListener("mouseleave", () => {
  cornerPanelCloseTimer = setTimeout(closeCornerPanel, 180);
});
cornerPanel.addEventListener("mouseenter", () => {
  clearTimeout(cornerPanelCloseTimer);
});
cornerTile.addEventListener("click", openCornerPanel);
cornerSettingsButton.addEventListener("click", openSettings);

settingsHero.addEventListener("click", () => {
  launcher.dataset.view = "home";
});

settingsNavItems.forEach((item) => {
  item.addEventListener("click", () => {
    activateSettingsTab(item.dataset.settingsTab);
  });
});

settingsBrowseButton.addEventListener("click", handleBrowseJava);
settingsWallpaperButton.addEventListener("click", handleChangeWallpaper);
saveSettingsButton.addEventListener("click", saveSettings);
settingsJavaStatus.addEventListener("click", installRequiredJava);
settingsJavaStatus.addEventListener("keydown", (event) => {
  if (event.key === "Enter" || event.key === " ") {
    event.preventDefault();
    installRequiredJava();
  }
});

settingsDarkMode.addEventListener("change", () => {
  document.documentElement.dataset.theme = settingsDarkMode.checked
    ? "dark"
    : "light";
  if (selectedWallpaperUri) {
    launcher.style.backgroundImage = `url("${selectedWallpaperUri}")`;
  } else {
    launcher.style.backgroundImage = "";
  }
  applyVisualSettings(collectVisualSettings());
});

[
  [settingsButtonOpacity, "%"],
  [settingsPanelOpacity, "%"],
  [settingsPanelBlur, "px"],
  [settingsWallpaperDim, "%"],
  [settingsWallpaperBlur, "px"],
].forEach(([input, suffix]) => {
  input.addEventListener("input", () => {
    updateRangeLabel(input, suffix);
    applyVisualSettings(collectVisualSettings());
  });
});

settingsSegments.forEach((container) => {
  container.querySelectorAll("button").forEach((button) => {
    button.addEventListener("click", () => {
      container.querySelectorAll("button").forEach((item) => {
        item.classList.toggle("is-active", item === button);
      });
      applyVisualSettings(collectVisualSettings());
    });
  });
});

settingsSwatches.forEach((button) => {
  button.addEventListener("click", () => {
    settingsSwatches.forEach((item) => {
      item.classList.toggle("is-active", item === button);
    });
    applyVisualSettings(collectVisualSettings());
  });
});

settingsReduceMotion.addEventListener("change", () => {
  applyVisualSettings(collectVisualSettings());
});

document.addEventListener("click", (event) => {
  if (
    isCornerPanelOpen &&
    !cornerPanel.contains(event.target) &&
    event.target !== cornerTile
  ) {
    closeCornerPanel();
  }
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && isCornerPanelOpen) {
    closeCornerPanel();
  }
});

document.addEventListener("click", (event) => {
  if (
    !accountMenu.contains(event.target) &&
    event.target !== playerAvatar
  ) {
    closeAccountMenu();
  }
});

document.addEventListener("contextmenu", (event) => {
  if (
    accountMenu.classList.contains("is-open") &&
    !accountMenu.contains(event.target) &&
    event.target !== playerAvatar
  ) {
    closeAccountMenu();
  }
});

window.addEventListener("resize", () => {
  if (accountMenu.classList.contains("is-open")) {
    positionAccountMenu();
  }
});

renderVersion(currentVersion);

async function bootstrapNative() {
  if (nativeBootstrapped || !window.pywebview?.api?.get_imported_folders) {
    return;
  }

  nativeBootstrapped = true;
  await Promise.all([loadAppState(), loadSettings()]);
  startLaunchPolling();
}

function bootstrapApp() {
  if (window.pywebview?.api?.get_imported_folders) {
    bootstrapNative();
    return;
  }

  window.addEventListener("pywebviewready", bootstrapNative);
  loadSavedVersion();
  loadSettings();
}

bootstrapApp();

function setLaunchStatus(message, isError = false) {
  if (
    message === lastLaunchStatusMessage &&
    isError === lastLaunchStatusError
  ) {
    return;
  }

  lastLaunchStatusMessage = message;
  lastLaunchStatusError = isError;

  if (message) {
    launchStatus.textContent = message;
    launchStatus.classList.toggle("is-error", isError);
    launchStatus.classList.add("is-visible");
  } else {
    launchStatus.textContent = "";
    launchStatus.classList.remove("is-error", "is-visible");
  }
}

function flashLaunchStatus(message, duration = 5000) {
  clearTimeout(launchStatusFadeTimer);
  clearTimeout(launchStatusClearTimer);
  setLaunchStatus(message);
  launchStatusFadeTimer = setTimeout(() => {
    launchStatus.classList.remove("is-visible");
    lastLaunchStatusMessage = null;
    launchStatusClearTimer = setTimeout(() => {
      if (!launchStatus.classList.contains("is-visible")) {
        launchStatus.textContent = "";
      }
    }, 450);
  }, duration);
}

function updateLaunchRing(progress) {
  const clamped = Math.max(0, Math.min(100, Number(progress) || 0));

  if (clamped === lastRingProgress) {
    return;
  }

  lastRingProgress = clamped;
  const circumference = 2 * Math.PI * 24;

  launchRingFill.style.strokeDashoffset = String(
    circumference * (1 - clamped / 100)
  );
}

async function handleImport() {
  if (!window.pywebview?.api?.import_folder) {
    setLaunchStatus("仅 exe 支持导入", true);
    return;
  }

  setLaunchStatus("正在导入");

  try {
    const result = await window.pywebview.api.import_folder();

    if (result.ok) {
      selectedSourceFolder = result.source_folder || "";
      currentVersion =
        result.display_name || result.version_id || currentVersion;
      renderVersion(currentVersion);
      await saveVersion(currentVersion);
      await refreshFolderState();
      await Promise.all([
        refreshVersionState(),
        loadAccount(),
      ]);
      setLaunchStatus(result.message || "已导入文件夹");
    } else {
      setLaunchStatus(result.message || "导入失败", true);
    }
  } catch (error) {
    setLaunchStatus(error?.message || "导入失败", true);
  }
}

async function handleLaunch() {
  if (!window.pywebview?.api?.launch_game) {
    setLaunchStatus("仅 exe 支持启动", true);
    return;
  }

  const preflightApproved = await preflightConfirmLaunch();
  if (!preflightApproved) {
    setLaunchStatus("已取消启动");
    return;
  }

  setLaunchStatus("准备启动");

  try {
    const result = await window.pywebview.api.launch_game();

    if (!result.ok) {
      setLaunchStatus(result.message || "启动失败", true);
    } else {
      stopRequested = false;
      isGameRunning = true;
      playButton.classList.add("is-running");
      playButton.setAttribute("aria-label", "关闭游戏");
    }
  } catch (error) {
    setLaunchStatus(error?.message || "启动失败", true);
  }
}

async function handlePlayButton() {
  if (isGameRunning) {
    if (!window.pywebview?.api?.stop_game) {
      setLaunchStatus("仅 exe 支持关闭", true);
      return;
    }

    setLaunchStatus("正在关闭");

    try {
      const result = await window.pywebview.api.stop_game();

      if (!result.ok) {
        setLaunchStatus(result.message || "关闭失败", true);
      } else {
        stopRequested = true;
        isGameRunning = false;
        playButton.classList.remove("is-running");
        playButton.setAttribute("aria-label", "开始游戏");
      }
    } catch (error) {
      setLaunchStatus(error?.message || "关闭失败", true);
    }

    return;
  }

  await handleLaunch();
}

async function updateLaunchLog(status) {
  const shouldShow =
    status.state === "launching" ||
    status.state === "running" ||
    status.state === "stopping";

  if (shouldShow && !launchLogDismissed) {
    launchLogPanel.hidden = false;
  }

  if (!window.pywebview?.api?.get_launch_log) {
    return;
  }

  try {
    const log = await window.pywebview.api.get_launch_log();
    if (log.revision === lastLaunchLogRevision) {
      return;
    }

    lastLaunchLogRevision = log.revision;
    launchLogOutput.textContent = (log.lines || []).join("\n");
    launchLogOutput.scrollTop = launchLogOutput.scrollHeight;
  } catch {
    // Ignore transient log polling failures.
  }
}

async function pollLaunchStatus() {
  if (!window.pywebview?.api?.get_launch_status) {
    return null;
  }

  try {
    const status = await window.pywebview.api.get_launch_status();
    const progress = Number(status.progress || 0);
    const hasError = Boolean(status.error);
    const state = status.state || "";
    let nextGameRunning;

    if (hasError) {
      stopRequested = false;
      nextGameRunning = false;
    } else if (stopRequested) {
      if (!status.running && (progress === 0 || progress >= 100)) {
        stopRequested = false;
      }
      nextGameRunning = false;
    } else {
      const idle = !status.running && progress === 0;
      const exited = !status.running && progress >= 100;
      nextGameRunning = !idle && !exited;
    }

    if (nextGameRunning !== isGameRunning) {
      isGameRunning = nextGameRunning;
      playButton.classList.toggle("is-running", isGameRunning);
      playButton.setAttribute(
        "aria-label",
        isGameRunning ? "关闭游戏" : "开始游戏"
      );
    }

    if (state === "running") {
      if (!launchSuccessShown) {
        launchSuccessShown = true;
        flashLaunchStatus("游戏启动成功", 5000);
      }
    } else if (
      state === "stopped" &&
      (launchSuccessShown || status.message === "游戏已关闭")
    ) {
      launchSuccessShown = false;
      clearTimeout(launchStatusFadeTimer);
      clearTimeout(launchStatusClearTimer);
      setLaunchStatus("");
    }

    if (!downloadRingVisible) {
      updateLaunchRing(status.progress || 0);

      if (status.error) {
        setLaunchStatus(status.error, true);
      } else if (state !== "running" && state !== "stopped") {
        setLaunchStatus(status.message);
      }
    }

    const wasActive = ["launching", "running", "stopping"].includes(
      lastLaunchPollState
    );
    const isActive = ["launching", "running", "stopping"].includes(state);

    if (isActive && !wasActive) {
      launchLogDismissed = false;
      launchStatus.classList.remove("is-log-dismissed");
      launchStatus.removeAttribute("title");
    }

    if (isActive || (wasActive && state === "stopped")) {
      await updateLaunchLog(status);
    }

    lastLaunchPollState = state;
    return status;
  } catch {
    // Ignore transient polling failures.
    return null;
  }
}

async function runLaunchPoll() {
  launchPollTimer = null;

  if (
    launchPollInFlight ||
    !window.pywebview?.api?.get_launch_status
  ) {
    return;
  }

  launchPollInFlight = true;

  try {
    const status = await pollLaunchStatus();
    const active = ["launching", "running", "stopping"].includes(
      status?.state || ""
    );
    launchPollTimer = setTimeout(
      runLaunchPoll,
      active ? 250 : 1200
    );
  } finally {
    launchPollInFlight = false;
  }
}

function startLaunchPolling() {
  if (
    !window.pywebview?.api?.get_launch_status ||
    launchPollTimer ||
    launchPollInFlight
  ) {
    return;
  }

  launchPollTimer = setTimeout(runLaunchPoll, 0);
}

importButton.addEventListener("click", handleImport);
playButton.addEventListener("click", handlePlayButton);

