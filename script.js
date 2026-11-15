const launcher = document.querySelector(".launcher");
const versionChip = document.querySelector(".version-name");
const versionHero = document.querySelector(".version-hero");
const renameButton = document.querySelector(".rename-button");
const renameRow = document.querySelector(".rename-row");
const renameInput = document.querySelector(".rename-input");
const importButton = document.querySelector(".import-button");
const playButton = document.querySelector(".play-button");
const launchRingFill = document.querySelector(".launch-ring-fill");
const launchRingButton = document.querySelector(".launch-ring-button");
const launchStatus = document.querySelector(".launch-status");
const launchLogPanel = document.querySelector(".launch-log-panel");
const launchLogOutput = document.querySelector(".launch-log-output");
const folderList = document.querySelector(".folder-list");
const versionList = document.querySelector(".version-list");
const downloadView = document.querySelector(".download-view");
const downloadCategoryButtons = document.querySelectorAll(
  ".download-category-button"
);
const downloadBackButton = document.querySelector(
  ".download-back-button"
);
const downloadTitle = document.querySelector(".download-title");
const downloadLoading = document.querySelector(".download-loading");
const versionCategoryList = document.querySelector(
  ".version-category-list"
);
const downloadCatalogPanel = document.querySelector(
  ".download-catalog-panel"
);
const downloadLoaderPanel = document.querySelector(
  ".download-loader-panel"
);
const downloadBrowserPanel = document.querySelector(
  ".download-browser-panel"
);
const downloadSearchInput = document.querySelector(
  ".download-search-input"
);
const downloadVersionInput = document.querySelector(
  ".download-version-input"
);
const downloadVersionOptions = document.querySelector(
  ".download-version-options"
);
const downloadSearchButton = document.querySelector(
  ".download-search-button"
);
const downloadResultList = document.querySelector(
  ".download-result-list"
);
const downloadPagePrevButtons = document.querySelectorAll(
  ".download-page-prev"
);
const downloadPageNextButtons = document.querySelectorAll(
  ".download-page-next"
);
const downloadPageLabels = document.querySelectorAll(
  ".download-page-label"
);
const selectedDownloadVersion = document.querySelector(
  ".selected-download-version"
);
const loaderOptionList = document.querySelector(".loader-option-list");
const downloadPlaceholderPanel = document.querySelector(
  ".download-placeholder-panel"
);
const downloadDetailPanel = document.querySelector(
  ".download-detail-panel"
);
const downloadDetailTitle = document.querySelector(
  ".download-detail-title"
);
const downloadDetailTarget = document.querySelector(
  ".download-detail-target"
);
const detailGameVersions = document.querySelector(
  ".detail-game-versions"
);
const detailLoaders = document.querySelector(".detail-loaders");
const detailModVersions = document.querySelector(
  ".detail-mod-versions"
);
const downloadDetailBack = document.querySelector(
  ".download-detail-back"
);
const downloadDetailDownload = document.querySelector(
  ".download-detail-download"
);
const downloadCancelButton = document.querySelector(
  ".download-cancel-button"
);
const confirmDialog = document.querySelector(".confirm-dialog");
const confirmMessage = document.querySelector(".confirm-message");
const confirmYes = document.querySelector(".confirm-yes");
const confirmNo = document.querySelector(".confirm-no");
const contentManageButton = document.querySelector(
  ".content-manage-button"
);
const manageBack = document.querySelector(".manage-back");
const manageVersion = document.querySelector(".manage-version");
const manageTabs = document.querySelectorAll(".manage-tab");
const manageList = document.querySelector(".manage-list");
const manageMenu = document.querySelector(".manage-menu");
const manageMenuDetail = document.querySelector(".manage-menu-detail");
const manageMenuDelete = document.querySelector(".manage-menu-delete");
const manageMenuToggle = document.querySelector(".manage-menu-toggle");
const manageDetailDialog = document.querySelector(
  ".manage-detail-dialog"
);
const manageDetailName = document.querySelector(".manage-detail-name");
const manageDetailEnglish = document.querySelector(
  ".manage-detail-english"
);
const manageDetailMeta = document.querySelector(".manage-detail-meta");
const manageDetailPath = document.querySelector(".manage-detail-path");
const manageDetailToggle = document.querySelector(
  ".manage-detail-toggle"
);
const manageDetailDelete = document.querySelector(
  ".manage-detail-delete"
);
const manageDetailClose = document.querySelector(
  ".manage-detail-close"
);
const downloadPlaceholderTitle = document.querySelector(
  ".download-placeholder-title"
);
const downloadProgressPanel = document.querySelector(
  ".download-progress-panel"
);
const downloadProgressFill = document.querySelector(
  ".download-progress-fill"
);
const downloadProgressPercent = document.querySelector(
  ".download-progress-percent"
);
const downloadProgressMessage = document.querySelector(
  ".download-progress-message"
);
const downloadConfirmButton = document.querySelector(
  ".download-confirm-button"
);
const playerName = document.querySelector(".player-name");
const playerAvatar = document.querySelector(".player-avatar");
const accountMenu = document.querySelector(".account-menu");
const verifyPremiumButton = document.querySelector(".verify-premium-button");
const logoutAccountButton = document.querySelector(
  ".logout-account-button"
);
const cornerTile = document.querySelector(".corner-tile");
const cornerMenu = document.querySelector(".corner-menu");
const cornerPanel = document.querySelector(".corner-panel");
const cornerSettingsButton = document.querySelector(
  ".corner-settings-button"
);
const cornerDownloadButton = document.querySelector(
  ".corner-download-button"
);
const cornerCrashButton = document.querySelector(
  ".corner-crash-button"
);
const crashBack = document.querySelector(".crash-back");
const crashCount = document.querySelector(".crash-count");
const crashDateList = document.querySelector(".crash-date-list");
const crashVersionList = document.querySelector(
  ".crash-version-list"
);
const crashLogList = document.querySelector(".crash-log-list");
const crashLogDialog = document.querySelector(
  ".crash-log-dialog"
);
const crashLogName = document.querySelector(".crash-log-name");
const crashLogMeta = document.querySelector(".crash-log-meta");
const crashLogContent = document.querySelector(
  ".crash-log-content"
);
const crashAdviceList = document.querySelector(
  ".crash-advice-list"
);
const crashLogExport = document.querySelector(
  ".crash-log-export"
);
const crashLogClose = document.querySelector(
  ".crash-log-close"
);
const settingsView = document.querySelector(".settings-view");
const settingsHero = document.querySelector(".settings-hero");
const settingsSidebar = document.querySelector(".settings-sidebar");
const settingsNavItems = document.querySelectorAll(".settings-nav-item");
const settingsGeneralPanel = document.querySelector(
  ".settings-general-panel"
);
const settingsPersonalizationPanel = document.querySelector(
  ".settings-personalization-panel"
);
const settingsJavaPath = document.querySelector(".settings-java-path");
const settingsJavaStatus = document.querySelector(
  ".settings-java-status"
);
const settingsMemory = document.querySelector(".settings-memory");
const settingsDefaultVersion = document.querySelector(
  ".settings-default-version"
);
const settingsMinimize = document.querySelector(".settings-minimize");
const settingsAutoFolder = document.querySelector(".settings-auto-folder");
const settingsDarkMode = document.querySelector(".settings-dark-mode");
const settingsButtonOpacity = document.querySelector(
  ".settings-button-opacity"
);
const settingsPanelOpacity = document.querySelector(
  ".settings-panel-opacity"
);
const settingsPanelBlur = document.querySelector(
  ".settings-panel-blur"
);
const settingsWallpaperDim = document.querySelector(
  ".settings-wallpaper-dim"
);
const settingsWallpaperBlur = document.querySelector(
  ".settings-wallpaper-blur"
);
const settingsReduceMotion = document.querySelector(
  ".settings-reduce-motion"
);
const settingsSegments = document.querySelectorAll(
  ".settings-segmented"
);
const settingsSwatches = document.querySelectorAll(
  ".settings-swatch"
);
const settingsWallpaperPath = document.querySelector(
  ".settings-wallpaper-path"
);
const settingsWallpaperPreview = document.querySelector(
  ".settings-wallpaper-preview"
);
const settingsWallpaperButton = document.querySelector(
  ".settings-wallpaper-button"
);
const settingsBrowseButton = document.querySelector(
  ".settings-browse-button"
);
const saveSettingsButton = document.querySelector(".save-settings-button");
const settingsStatus = document.querySelector(".settings-status");

let currentVersion = "1.21.4";
let isEditing = false;
let isGameRunning = false;
let stopRequested = false;
let isCornerPanelOpen = false;
let cornerPanelCloseTimer = null;
let selectedWallpaperPath = "";
let selectedWallpaperUri = "";
let premiumLoginPending = false;
let premiumPollTimer = null;
let launchPollTimer = null;
let launchPollInFlight = false;
let lastLaunchPollState = "";
let importedFolders = [];
let selectedSourceFolder = "";
let importedVersions = [];
let selectedVersionId = "";
let selectedGameVersion = "";
let folderSelectPending = false;
let versionSelectPending = false;
let nativeBootstrapped = false;
let downloadCatalog = [];
let selectedDownloadCategory = "vanilla";
let selectedDownloadVersionId = "";
let selectedDownloadLoaderId = "";
let downloadPollTimer = null;
let downloadFinished = false;
let activeDownloadTask = null;
let downloadRingVisible = false;
let downloadRingResetTimer = null;
let lastRingProgress = null;
let lastLaunchStatusMessage = null;
let lastLaunchStatusError = null;
let launchSuccessShown = false;
let launchStatusFadeTimer = null;
let launchStatusClearTimer = null;
let lastDownloadProgress = null;
let lastDownloadMessage = null;
let lastLaunchLogRevision = -1;
let currentJavaStatus = null;
let contentSearchPage = 1;
let contentSearchHasMore = false;
let contentSearchPending = false;
let contentGameVersion = "";
let contentVersionManual = false;
const contentTranslations = new Map();
let detailItem = null;
let detailVersions = [];
let detailTargetDir = "";
let detailCurrentGameVersion = "";
let detailCurrentLoader = "";
let selectedDetailGameVersion = "";
let selectedDetailLoader = "";
let selectedDetailVersion = null;
const contentDetailCache = new Map();
let pendingDownloadAction = null;
let manageCategory = "mods";
let manageFolder = "";
let manageItems = [];
let manageSelectedItem = null;
let manageMenuItem = null;
let crashIndex = [];
let selectedCrashDate = "";
let selectedCrashVersionKey = "";
let selectedCrashLogId = "";
const STORAGE_KEY = "minecraft-launcher-version";
const SETTINGS_STORAGE_KEY = "minecraft-launcher-settings";

async function saveVersion(value) {
  if (window.pywebview?.api?.save_version) {
    try {
      await window.pywebview.api.save_version(value);
      return;
    } catch {
      // Fall through to browser storage when the native bridge is unavailable.
    }
  }

  try {
    localStorage.setItem(STORAGE_KEY, value);
  } catch {
    // Storage can be unavailable in restricted file contexts.
  }
}

async function loadSavedVersion() {
  let saved = null;

  if (window.pywebview?.api?.load_version) {
    try {
      saved = await window.pywebview.api.load_version();
    } catch {
      saved = null;
    }
  }

  if (!saved) {
    try {
      saved = localStorage.getItem(STORAGE_KEY);
    } catch {
      saved = null;
    }
  }

  if (saved && String(saved).trim()) {
    currentVersion = String(saved).trim();
    renderVersion(currentVersion);
  }
}

function formatVersion(value) {
  const text = String(value ?? "");

  return text.length > 12 ? `${text.slice(0, 12)}...` : text;
}

function renderVersion(value = currentVersion) {
  const display = formatVersion(value);

  versionChip.textContent = display;
  versionHero.textContent = display;

  if (!isEditing) {
    renameInput.value = currentVersion;
  }
}

function renderAccount(account) {
  if (account?.signed_in) {
    playerName.textContent = account.display_name || "Player";
    renderPremiumAvatar(account.avatar_path || "assets/player-avatar.png");
    logoutAccountButton.hidden = false;
  } else {
    playerName.textContent = "Steve";
    playerAvatar.src = "assets/player-avatar.png";
    logoutAccountButton.hidden = true;
  }
}

function renderPremiumAvatar(src) {
  const image = new Image();

  image.onload = () => {
    try {
      const sourceSize = Math.max(
        1,
        Math.floor(image.naturalWidth / 8)
      );
      const sourceX = sourceSize;
      const sourceY = sourceSize;
      const canvas = document.createElement("canvas");
      canvas.width = 128;
      canvas.height = 128;

      const context = canvas.getContext("2d");
      context.imageSmoothingEnabled = false;
      context.drawImage(
        image,
        sourceX,
        sourceY,
        sourceSize,
        sourceSize,
        0,
        0,
        128,
        128
      );
      playerAvatar.src = canvas.toDataURL("image/png");
    } catch {
      playerAvatar.src = "assets/player-avatar.png";
    }
  };

  image.onerror = () => {
    playerAvatar.src = "assets/player-avatar.png";
  };

  image.src = src;
}

async function loadAccount() {
  if (!window.pywebview?.api?.get_account_info) {
    return;
  }

  try {
    const result = await window.pywebview.api.get_account_info();
    renderAccount(result);
  } catch {
    // Keep the default player when the native account API is unavailable.
  }
}

function positionAccountMenu() {
  const rect = playerAvatar.getBoundingClientRect();
  const menuWidth = accountMenu.offsetWidth || 136;
  let left = rect.right + 14;

  if (left + menuWidth > window.innerWidth - 12) {
    left = Math.max(12, window.innerWidth - menuWidth - 12);
  }

  accountMenu.style.left = `${left}px`;
  accountMenu.style.top = `${rect.top + rect.height / 2}px`;
}

function openAccountMenu() {
  positionAccountMenu();
  accountMenu.classList.add("is-open");
  requestAnimationFrame(() => positionAccountMenu());
}

function toggleAccountMenu() {
  if (accountMenu.classList.contains("is-open")) {
    closeAccountMenu();
  } else {
    openAccountMenu();
  }
}

function closeAccountMenu() {
  accountMenu.classList.remove("is-open");
}

function openCornerPanel() {
  closeAccountMenu();
  clearTimeout(cornerPanelCloseTimer);
  isCornerPanelOpen = true;
  cornerPanel.classList.add("is-open");
  cornerTile.setAttribute("aria-expanded", "true");
}

function closeCornerPanel() {
  clearTimeout(cornerPanelCloseTimer);
  isCornerPanelOpen = false;
  cornerPanel.classList.remove("is-open");
  cornerTile.setAttribute("aria-expanded", "false");
}

function hexToRgba(hex, alpha) {
  const value = String(hex || "").replace("#", "");

  if (!/^[0-9a-f]{6}$/i.test(value)) {
    return `rgba(88, 169, 242, ${alpha})`;
  }

  const red = parseInt(value.slice(0, 2), 16);
  const green = parseInt(value.slice(2, 4), 16);
  const blue = parseInt(value.slice(4, 6), 16);
  return `rgba(${red}, ${green}, ${blue}, ${alpha})`;
}

function activeSettingValue(name) {
  return (
    document.querySelector(
      `.settings-segmented[data-setting="${name}"] .is-active`
    )?.dataset.settingValue || ""
  );
}

function updateRangeLabel(input, suffix) {
  const row = input.closest(".settings-range-row");
  const label = row?.querySelector(".settings-range-value");

  if (label) {
    label.textContent = `${input.value}${suffix}`;
  }

  const minimum = Number(input.min) || 0;
  const maximum = Number(input.max) || 100;
  const progress =
    maximum > minimum
      ? ((Number(input.value) - minimum) / (maximum - minimum)) * 100
      : 0;
  input.style.setProperty("--range-progress", `${progress}%`);
}

function collectVisualSettings() {
  const accent =
    document.querySelector(".settings-swatch.is-active")?.dataset
      .settingValue || "#58a9f2";

  return {
    button_opacity:
      (Number(settingsButtonOpacity.value) || 85) / 100,
    panel_opacity:
      (Number(settingsPanelOpacity.value) || 65) / 100,
    panel_blur: Number(settingsPanelBlur.value) || 0,
    shadow_strength:
      activeSettingValue("shadow-strength") || "standard",
    corner_radius:
      activeSettingValue("corner-radius") || "medium",
    accent_color: accent,
    motion_speed:
      activeSettingValue("motion-speed") || "normal",
    reduce_motion: settingsReduceMotion.checked,
    wallpaper_dim: Number(settingsWallpaperDim.value) || 0,
    wallpaper_blur: Number(settingsWallpaperBlur.value) || 0,
    background_tone:
      activeSettingValue("background-tone") || "cool",
  };
}

function applyVisualSettings(settings = {}) {
  const root = document.documentElement;
  const visual = {
    ...collectVisualSettings(),
    ...settings,
  };
  const accent = visual.accent_color || "#58a9f2";

  root.style.setProperty(
    "--btn-alpha",
    String(visual.button_opacity ?? 0.85)
  );
  root.style.setProperty(
    "--panel-alpha",
    String(visual.panel_opacity ?? 0.65)
  );
  root.style.setProperty(
    "--panel-blur",
    `${Number(visual.panel_blur ?? 18)}px`
  );
  root.style.setProperty(
    "--wallpaper-dim",
    String(Number(visual.wallpaper_dim ?? 0) / 100)
  );
  root.style.setProperty(
    "--wallpaper-blur",
    `${Number(visual.wallpaper_blur ?? 0)}px`
  );
  root.style.setProperty("--accent", accent);
  root.style.setProperty(
    "--accent-soft",
    hexToRgba(accent, 0.16)
  );
  root.style.setProperty(
    "--glass-bg-blue",
    hexToRgba(accent, 0.16)
  );
  root.dataset.shadow = visual.shadow_strength || "standard";
  root.dataset.corner = visual.corner_radius || "medium";
  root.dataset.motion = visual.motion_speed || "normal";
  root.dataset.reduceMotion = visual.reduce_motion
    ? "true"
    : "false";
  root.dataset.tone = visual.background_tone || "cool";
}

function syncVisualControls(settings) {
  settingsButtonOpacity.value = String(
    Math.round(Number(settings.button_opacity ?? 0.85) * 100)
  );
  settingsPanelOpacity.value = String(
    Math.round(Number(settings.panel_opacity ?? 0.65) * 100)
  );
  settingsPanelBlur.value = String(
    Number(settings.panel_blur ?? 18)
  );
  settingsWallpaperDim.value = String(
    Number(settings.wallpaper_dim ?? 0)
  );
  settingsWallpaperBlur.value = String(
    Number(settings.wallpaper_blur ?? 0)
  );
  settingsReduceMotion.checked = Boolean(settings.reduce_motion);

  const segmentValues = {
    "background-tone": settings.background_tone || "cool",
    "shadow-strength": settings.shadow_strength || "standard",
    "corner-radius": settings.corner_radius || "medium",
    "motion-speed": settings.motion_speed || "normal",
  };

  settingsSegments.forEach((container) => {
    const value = segmentValues[container.dataset.setting];
    container.querySelectorAll("button").forEach((button) => {
      button.classList.toggle(
        "is-active",
        button.dataset.settingValue === value
      );
    });
  });

  settingsSwatches.forEach((button) => {
    button.classList.toggle(
      "is-active",
      button.dataset.settingValue ===
        (settings.accent_color || "#58a9f2")
    );
  });

  updateRangeLabel(settingsButtonOpacity, "%");
  updateRangeLabel(settingsPanelOpacity, "%");
  updateRangeLabel(settingsPanelBlur, "px");
  updateRangeLabel(settingsWallpaperDim, "%");
  updateRangeLabel(settingsWallpaperBlur, "px");
}

function applySettings(settings) {
  if (!settings) {
    return;
  }

  document.documentElement.dataset.theme = settings.dark_mode
    ? "dark"
    : "light";
  syncVisualControls(settings);
  applyVisualSettings(settings);
  settingsJavaPath.value = settings.java_path || "";
  settingsMemory.value = settings.memory_mb || 4096;
  settingsDefaultVersion.value = settings.default_version || "";
  settingsMinimize.checked = Boolean(settings.minimize_on_launch);
  settingsAutoFolder.checked = Boolean(
    settings.auto_select_last_folder ?? true
  );
  settingsDarkMode.checked = Boolean(settings.dark_mode);
  selectedWallpaperPath = settings.wallpaper_path || "";
  selectedWallpaperUri = settings.wallpaper_uri || "";

  if (selectedWallpaperUri) {
    launcher.style.backgroundImage = `url("${selectedWallpaperUri}")`;
    settingsWallpaperPreview.style.backgroundImage =
      `url("${selectedWallpaperUri}")`;
    settingsWallpaperPath.value =
      settings.wallpaper_name ||
      selectedWallpaperPath.split(/[\\/]/).pop() ||
      "已设置壁纸";
  } else {
    launcher.style.backgroundImage = "";
    settingsWallpaperPreview.style.backgroundImage = "";
    settingsWallpaperPath.value = "";
  }

  document.documentElement.dataset.wallpaper =
    selectedWallpaperUri ? "true" : "false";
}

async function loadSettings() {
  let settings = null;

  if (window.pywebview?.api?.get_settings) {
    try {
      settings = await window.pywebview.api.get_settings();
    } catch {
      settings = null;
    }
  }

  if (!settings) {
    try {
      settings = JSON.parse(localStorage.getItem(SETTINGS_STORAGE_KEY));
    } catch {
      settings = null;
    }
  }

  applySettings(settings);
}

function renderJavaStatus(status) {
  currentJavaStatus = status;
  settingsJavaStatus.textContent = status?.message || "未找到 Java";
  settingsJavaStatus.classList.toggle(
    "is-ok",
    status?.state === "exact" || status?.state === "higher"
  );
  settingsJavaStatus.classList.toggle(
    "is-warning",
    status?.state === "lower" || status?.state === "missing"
  );
  settingsJavaStatus.title =
    status?.state === "missing" ? "点击安装 Java" : "";
}

async function refreshJavaStatus() {
  if (!window.pywebview?.api?.get_java_status) {
    return;
  }

  try {
    const status = await window.pywebview.api.get_java_status(
      selectedVersionId || currentVersion
    );
    renderJavaStatus(status);
  } catch {
    renderJavaStatus({
      state: "missing",
      message: "Java 状态检测失败",
    });
  }
}

async function installRequiredJava() {
  if (
    !currentJavaStatus ||
    currentJavaStatus.state !== "missing" ||
    !window.pywebview?.api?.install_java
  ) {
    return;
  }

  settingsJavaStatus.textContent = "正在安装 Java...";

  try {
    const status = await window.pywebview.api.install_java(
      selectedVersionId || currentVersion
    );
    renderJavaStatus(status);
  } catch (error) {
    renderJavaStatus({
      state: "missing",
      message: error?.message || "Java 安装失败",
    });
  }
}

async function saveSettings() {
  const settings = {
    java_path: settingsJavaPath.value.trim(),
    memory_mb: Number(settingsMemory.value) || 4096,
    default_version: settingsDefaultVersion.value.trim(),
    minimize_on_launch: settingsMinimize.checked,
    auto_select_last_folder: settingsAutoFolder.checked,
    dark_mode: settingsDarkMode.checked,
    wallpaper_path: selectedWallpaperPath,
    wallpaper_uri: selectedWallpaperUri,
    ...collectVisualSettings(),
  };

  if (window.pywebview?.api?.save_settings) {
    try {
      const result = await window.pywebview.api.save_settings(settings);
      settingsStatus.textContent = result.message || "设置已保存";
      applySettings(settings);
      await loadAppState();
      return;
    } catch (error) {
      settingsStatus.textContent = error?.message || "设置保存失败";
      return;
    }
  }

  try {
    localStorage.setItem(
      SETTINGS_STORAGE_KEY,
      JSON.stringify(settings)
    );
    settingsStatus.textContent = "设置已保存";
  } catch {
    settingsStatus.textContent = "设置保存失败";
  }
}

async function handleBrowseJava() {
  if (!window.pywebview?.api?.browse_java) {
    settingsStatus.textContent = "仅 exe 支持选择";
    return;
  }

  try {
    const result = await window.pywebview.api.browse_java();

    if (result.ok) {
      settingsJavaPath.value = result.java_path || "";
      settingsStatus.textContent = "已选择 Java";
    } else {
      settingsStatus.textContent = result.message || "未选择 Java";
    }
  } catch (error) {
    settingsStatus.textContent = error?.message || "选择 Java 失败";
  }
}

async function handleChangeWallpaper() {
  if (!window.pywebview?.api?.browse_wallpaper) {
    settingsStatus.textContent = "仅 exe 支持更换";
    return;
  }

  try {
    const result = await window.pywebview.api.browse_wallpaper();

    if (result.ok) {
      selectedWallpaperPath = result.wallpaper_path || "";
      selectedWallpaperUri = result.wallpaper_uri || "";
      launcher.style.backgroundImage =
        `url("${selectedWallpaperUri}")`;
      settingsWallpaperPreview.style.backgroundImage =
        `url("${selectedWallpaperUri}")`;
      settingsWallpaperPath.value =
        result.wallpaper_name || "已设置壁纸";
      document.documentElement.dataset.wallpaper = "true";
      settingsStatus.textContent = "保存后生效";
    } else {
      settingsStatus.textContent = result.message || "未选择图片";
    }
  } catch (error) {
    settingsStatus.textContent = error?.message || "更换壁纸失败";
  }
}

function activateSettingsTab(tab) {
  settingsNavItems.forEach((item) => {
    item.classList.toggle(
      "is-active",
      item.dataset.settingsTab === tab
    );
  });
  settingsGeneralPanel.hidden = tab !== "general";
  settingsPersonalizationPanel.hidden = tab !== "personalization";
}

function openSettings() {
  closeCornerPanel();
  settingsStatus.textContent = "";
  activateSettingsTab("general");
  launcher.dataset.view = "settings";
  loadSettings();
  refreshJavaStatus();
}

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

function formatManageSize(size) {
  const value = Number(size) || 0;

  if (value >= 1048576) {
    return `${(value / 1048576).toFixed(1)} MB`;
  }

  if (value >= 1024) {
    return `${(value / 1024).toFixed(1)} KB`;
  }

  return `${value} B`;
}

function closeManageMenu() {
  manageMenu.hidden = true;
  manageMenuItem = null;
}

function closeManageDetail() {
  manageDetailDialog.hidden = true;
  manageSelectedItem = null;
}

function renderManageList() {
  manageList.replaceChildren();

  if (!manageItems.length) {
    const empty = document.createElement("span");
    empty.className = "manage-empty";
    empty.textContent = "暂无内容";
    manageList.appendChild(empty);
    return;
  }

  for (const item of manageItems) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = `manage-item${
      item.disabled ? " is-disabled" : ""
    }`;

    const copy = document.createElement("span");
    copy.className = "manage-item-copy";
    const name = document.createElement("strong");
    name.className = "manage-item-name";
    name.textContent = item.chinese_name || item.english_name;
    copy.appendChild(name);

    if (item.chinese_name) {
      const english = document.createElement("span");
      english.className = "manage-item-english";
      english.textContent = item.english_name;
      copy.appendChild(english);
    }

    const state = document.createElement("span");
    state.className = "manage-item-state";
    state.textContent = item.disabled ? "已禁用" : "";
    button.append(copy, state);

    button.addEventListener("click", () => openManageDetail(item));
    button.addEventListener("contextmenu", (event) => {
      event.preventDefault();
      showManageMenu(event.clientX, event.clientY, item);
    });
    manageList.appendChild(button);
  }
}

async function loadManageList() {
  manageList.replaceChildren();
  const loading = document.createElement("span");
  loading.className = "manage-empty";
  loading.textContent = "正在加载";
  manageList.appendChild(loading);

  if (!window.pywebview?.api?.list_version_content) {
    manageList.replaceChildren();
    return;
  }

  try {
    const result =
      await window.pywebview.api.list_version_content(manageCategory);

    if (!result.ok) {
      throw new Error(result.message || "读取版本内容失败");
    }

    manageFolder = result.folder || "";
    manageItems = result.items || [];
    renderManageList();
  } catch (error) {
    manageList.replaceChildren();
    const message = document.createElement("span");
    message.className = "manage-empty";
    message.textContent = error?.message || "读取版本内容失败";
    manageList.appendChild(message);
  }
}

function selectManageCategory(category) {
  manageCategory = category;
  manageTabs.forEach((button) => {
    button.classList.toggle(
      "is-active",
      button.dataset.manageCategory === category
    );
  });
  loadManageList();
}

function openManageView() {
  closeCornerPanel();
  closeAccountMenu();
  closeManageMenu();
  closeManageDetail();
  manageVersion.textContent = currentVersion || selectedGameVersion || "";
  launcher.dataset.view = "manage";
  selectManageCategory("mods");
}

function showManageMenu(x, y, item) {
  manageMenuItem = item;
  manageMenuToggle.textContent = item.disabled ? "启用" : "禁用";
  manageMenu.hidden = false;
  const rect = manageMenu.getBoundingClientRect();
  manageMenu.style.left = `${Math.max(
    12,
    Math.min(x, window.innerWidth - rect.width - 12)
  )}px`;
  manageMenu.style.top = `${Math.max(
    12,
    Math.min(y, window.innerHeight - rect.height - 12)
  )}px`;
}

function openManageDetail(item) {
  manageSelectedItem = item;
  manageDetailName.textContent =
    item.chinese_name || item.english_name;
  manageDetailEnglish.textContent = item.chinese_name
    ? item.english_name
    : "";
  manageDetailMeta.textContent = `${formatManageSize(
    item.size
  )} · ${item.disabled ? "已禁用" : "已启用"}`;
  manageDetailPath.textContent = manageFolder
    ? `${manageFolder}\\${item.file}`
    : item.file;
  manageDetailToggle.textContent = item.disabled ? "启用" : "禁用";
  manageDetailDialog.hidden = false;
}

async function toggleManageItem(item) {
  if (!item || !window.pywebview?.api?.toggle_version_content) {
    return;
  }

  await window.pywebview.api.toggle_version_content(
    manageCategory,
    item.file
  );
  closeManageDetail();
  loadManageList();
}

function deleteManageItem(item) {
  if (!item || !window.pywebview?.api?.delete_version_content) {
    return;
  }

  showConfirm("删除后将移到回收站，是否继续", async () => {
    await window.pywebview.api.delete_version_content(
      manageCategory,
      item.file
    );
    closeManageDetail();
    loadManageList();
  });
}

function appendCrashEmpty(container, text) {
  container.replaceChildren();
  const empty = document.createElement("span");
  empty.className = "crash-empty";
  empty.textContent = text;
  container.appendChild(empty);
}

function findCrashVersion() {
  const dateEntry = crashIndex.find(
    (item) => item.date === selectedCrashDate
  );
  const version = dateEntry?.versions.find(
    (item) =>
      `${item.version_id}|${item.display_name}` ===
      selectedCrashVersionKey
  );
  return { dateEntry, version };
}

function findCrashLogEntry(logId) {
  for (const dateEntry of crashIndex) {
    for (const version of dateEntry.versions || []) {
      const log = version.logs.find((item) => item.id === logId);
      if (log) {
        return log;
      }
    }
  }
  return null;
}

function renderCrashLogs() {
  crashLogList.replaceChildren();
  const { version } = findCrashVersion();

  if (!version || !version.logs.length) {
    appendCrashEmpty(crashLogList, "该版本当天没有日志");
    return;
  }

  for (const log of version.logs) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = `crash-log-item${
      log.id === selectedCrashLogId ? " is-active" : ""
    }`;
    const name = document.createElement("strong");
    name.className = "crash-log-name";
    name.textContent = log.name;
    const meta = document.createElement("span");
    meta.className = "crash-log-meta";
    meta.textContent = `${log.type_label} · ${log.time} · ${formatManageSize(
      log.size
    )}`;
    button.append(name, meta);
    button.addEventListener("click", () => openCrashLog(log.id));
    crashLogList.appendChild(button);
  }
}

function renderCrashVersions() {
  crashVersionList.replaceChildren();
  const { dateEntry } = findCrashVersion();
  const versions = dateEntry?.versions || [];

  if (!versions.length) {
    selectedCrashVersionKey = "";
    selectedCrashLogId = "";
    appendCrashEmpty(crashVersionList, "该日期没有游戏版本");
    renderCrashLogs();
    return;
  }

  if (
    !versions.some(
      (item) =>
        `${item.version_id}|${item.display_name}` ===
        selectedCrashVersionKey
    )
  ) {
    selectedCrashVersionKey = `${versions[0].version_id}|${versions[0].display_name}`;
    selectedCrashLogId = "";
  }

  for (const version of versions) {
    const key = `${version.version_id}|${version.display_name}`;
    const button = document.createElement("button");
    button.type = "button";
    button.className = `crash-version-item${
      key === selectedCrashVersionKey ? " is-active" : ""
    }`;
    button.textContent = version.display_name;
    button.title = `${version.display_name} · ${version.logs.length} 条日志`;
    button.addEventListener("click", () => {
      selectedCrashVersionKey = key;
      selectedCrashLogId = "";
      renderCrashVersions();
      renderCrashLogs();
    });
    crashVersionList.appendChild(button);
  }
}

function renderCrashDates() {
  crashDateList.replaceChildren();

  if (!crashIndex.length) {
    appendCrashEmpty(crashDateList, "没有找到游戏日志");
    appendCrashEmpty(crashVersionList, "没有可显示的版本");
    appendCrashEmpty(crashLogList, "没有可显示的日志");
    return;
  }

  if (!crashIndex.some((item) => item.date === selectedCrashDate)) {
    selectedCrashDate = crashIndex[0].date;
    selectedCrashVersionKey = "";
    selectedCrashLogId = "";
  }

  for (const dateEntry of crashIndex) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = `crash-date-item${
      dateEntry.date === selectedCrashDate ? " is-active" : ""
    }`;
    button.textContent = dateEntry.date;
    button.addEventListener("click", () => {
      selectedCrashDate = dateEntry.date;
      selectedCrashVersionKey = "";
      selectedCrashLogId = "";
      renderCrashDates();
      renderCrashVersions();
      renderCrashLogs();
    });
    crashDateList.appendChild(button);
  }
}

async function loadCrashLogs() {
  appendCrashEmpty(crashDateList, "正在加载");
  appendCrashEmpty(crashVersionList, "");
  appendCrashEmpty(crashLogList, "");
  crashCount.textContent = "";

  if (!window.pywebview?.api?.get_crash_log_index) {
    appendCrashEmpty(crashDateList, "仅 exe 支持读取游戏日志");
    return;
  }

  try {
    const result = await window.pywebview.api.get_crash_log_index();

    if (!result.ok) {
      throw new Error(result.message || "读取日志索引失败");
    }

    crashIndex = Array.isArray(result.dates) ? result.dates : [];
    crashCount.textContent = result.total
      ? `${result.total} 条日志`
      : "";
    selectedCrashDate = "";
    selectedCrashVersionKey = "";
    selectedCrashLogId = "";
    renderCrashDates();
    renderCrashVersions();
    renderCrashLogs();
  } catch (error) {
    crashIndex = [];
    crashCount.textContent = "";
    appendCrashEmpty(
      crashDateList,
      error?.message || "读取日志索引失败"
    );
    appendCrashEmpty(crashVersionList, "");
    appendCrashEmpty(crashLogList, "");
  }
}

function renderCrashAdvice(advice) {
  crashAdviceList.replaceChildren();
  const items = Array.isArray(advice?.items) ? advice.items : [];

  for (const item of items) {
    const card = document.createElement("div");
    card.className = "crash-advice-item";
    const title = document.createElement("strong");
    title.textContent = item.title || "处理建议";
    card.appendChild(title);

    if (item.evidence?.length) {
      const evidence = document.createElement("p");
      evidence.className = "crash-advice-evidence";
      evidence.textContent = item.evidence.join("\n");
      card.appendChild(evidence);
    }

    if (item.steps?.length) {
      const steps = document.createElement("ol");
      steps.className = "crash-advice-steps";

      for (const step of item.steps) {
        const line = document.createElement("li");
        line.textContent = step;
        steps.appendChild(line);
      }

      card.appendChild(steps);
    }

    crashAdviceList.appendChild(card);
  }
}

function closeCrashLogDialog() {
  crashLogDialog.hidden = true;
}

async function openCrashLog(logId) {
  if (!window.pywebview?.api?.get_crash_log) {
    return;
  }

  selectedCrashLogId = logId;
  renderCrashLogs();
  const entry = findCrashLogEntry(logId);
  crashLogName.textContent = entry?.name || "日志";
  crashLogMeta.textContent = entry
    ? `${entry.type_label} · ${entry.modified} · ${formatManageSize(
        entry.size
      )}`
    : "";
  crashLogContent.textContent = "正在读取日志...";
  crashAdviceList.replaceChildren();
  crashLogDialog.hidden = false;

  try {
    const result = await window.pywebview.api.get_crash_log(logId);

    if (!result.ok) {
      throw new Error(result.message || "读取日志失败");
    }

    crashLogName.textContent = result.name || entry?.name || "日志";
    crashLogMeta.textContent = entry
      ? `${entry.type_label} · ${entry.modified} · ${formatManageSize(
          entry.size
        )}`
      : result.type_label || "";
    crashLogContent.textContent = result.content || "";
    renderCrashAdvice(result.advice);
  } catch (error) {
    crashLogContent.textContent =
      error?.message || "读取日志失败";
    crashAdviceList.replaceChildren();
  }
}

async function exportCrashLog() {
  if (
    !selectedCrashLogId ||
    !window.pywebview?.api?.export_crash_log
  ) {
    return;
  }

  try {
    const result =
      await window.pywebview.api.export_crash_log(
        selectedCrashLogId
      );

    if (result.ok) {
      crashLogMeta.textContent = `已导出到 ${result.path}`;
    } else if (!result.cancelled) {
      crashLogMeta.textContent =
        result.message || "导出失败";
    }
  } catch (error) {
    crashLogMeta.textContent =
      error?.message || "导出失败";
  }
}

function openCrashView() {
  closeCornerPanel();
  closeAccountMenu();
  closeCrashLogDialog();
  launcher.dataset.view = "crash";
  loadCrashLogs();
}

function updateVerifyButton() {
  verifyPremiumButton.disabled = premiumLoginPending;
  verifyPremiumButton.textContent = premiumLoginPending
    ? "验证中..."
    : "正版验证";
}

async function handlePremiumLogin() {
  if (!window.pywebview?.api?.start_premium_login) {
    setLaunchStatus("仅 exe 支持验证", true);
    return;
  }

  premiumLoginPending = true;
  updateVerifyButton();
  setLaunchStatus("正在打开授权页");

  try {
    const result = await window.pywebview.api.start_premium_login();

    if (result.state === "error") {
      premiumLoginPending = false;
      updateVerifyButton();
      setLaunchStatus(
        result.error || result.message || "正版验证失败",
        true
      );
      return;
    }

    setLaunchStatus(result.message || "请在浏览器完成授权");
    startPremiumStatusPolling();
  } catch (error) {
    premiumLoginPending = false;
    updateVerifyButton();
    setLaunchStatus(error?.message || "正版验证失败", true);
  }
}

async function handleLogoutAccount() {
  if (!window.pywebview?.api?.logout_account) {
    setLaunchStatus("仅 exe 支持退出", true);
    return;
  }

  logoutAccountButton.disabled = true;
  logoutAccountButton.textContent = "退出中...";

  try {
    const result = await window.pywebview.api.logout_account();

    if (result.ok) {
      renderAccount({ signed_in: false });
      closeAccountMenu();
      setLaunchStatus(result.message || "已退出正版账号");
    } else {
      setLaunchStatus(result.message || "退出账号失败", true);
    }
  } catch (error) {
    setLaunchStatus(error?.message || "退出账号失败", true);
  } finally {
    logoutAccountButton.disabled = false;
    logoutAccountButton.textContent = "退出账号";
  }
}

function startPremiumStatusPolling() {
  clearInterval(premiumPollTimer);

  premiumPollTimer = setInterval(async () => {
    if (
      !premiumLoginPending ||
      !window.pywebview?.api?.get_premium_login_status
    ) {
      clearInterval(premiumPollTimer);
      return;
    }

    try {
      const status =
        await window.pywebview.api.get_premium_login_status();

      if (status.state === "success") {
        premiumLoginPending = false;
        updateVerifyButton();
        clearInterval(premiumPollTimer);
        await loadAccount();
        setLaunchStatus(status.message || "正版验证成功");
      } else if (status.state === "error") {
        premiumLoginPending = false;
        updateVerifyButton();
        clearInterval(premiumPollTimer);
        setLaunchStatus(
          status.error || status.message || "正版验证失败",
          true
        );
      } else {
        setLaunchStatus(status.message || "等待微软授权");
      }
    } catch {
      // Keep polling while the native bridge is processing the login.
    }
  }, 1500);
}

function createSidebarItem({
  className,
  labelClass,
  label,
  title = "",
  dataset = {},
  active = false,
  busy = false,
  onClick,
}) {
  const item = document.createElement("button");
  item.type = "button";
  item.className = className;
  item.title = title;

  if (active) {
    item.classList.add("is-active");
  }

  if (busy) {
    item.classList.add("is-busy");
  }

  Object.entries(dataset).forEach(([key, value]) => {
    item.dataset[key] = value;
  });

  const labelNode = document.createElement("span");
  labelNode.className = labelClass;
  labelNode.textContent = label;
  item.appendChild(labelNode);
  item.addEventListener("click", onClick);
  return item;
}

function syncSidebarState(
  container,
  itemClass,
  datasetKey,
  activeValue,
  busy
) {
  if (!container) {
    return;
  }

  container.toggleAttribute("aria-busy", busy);

  container.querySelectorAll(`.${itemClass}`).forEach((item) => {
    const isActive = item.dataset[datasetKey] === activeValue;
    item.classList.toggle("is-active", isActive);
    item.classList.toggle("is-busy", busy && isActive);
  });
}

function syncFolderSidebarState() {
  syncSidebarState(
    folderList,
    "folder-item",
    "sourceFolder",
    selectedSourceFolder,
    folderSelectPending
  );
}

function syncVersionSidebarState() {
  syncSidebarState(
    versionList,
    "version-sidebar-item",
    "versionId",
    selectedVersionId,
    versionSelectPending
  );
}

function renderFolderSidebar() {
  if (!folderList) {
    return;
  }

  folderList.replaceChildren();
  folderList.toggleAttribute("aria-busy", folderSelectPending);

  for (const folder of importedFolders) {
    if (!folder.source_folder) {
      continue;
    }

    const label =
      folder.folder_name ||
      folder.display_name ||
      folder.version_id ||
      folder.source_folder;
    const item = createSidebarItem({
      className: "folder-item",
      labelClass: "folder-name",
      label,
      title: folder.source_folder,
      dataset: { sourceFolder: folder.source_folder },
      active: folder.source_folder === selectedSourceFolder,
      busy:
        folderSelectPending &&
        folder.source_folder === selectedSourceFolder,
      onClick: () => handleFolderSelect(folder.source_folder),
    });
    folderList.appendChild(item);
  }
}

function renderVersionSidebar() {
  if (!versionList) {
    return;
  }

  versionList.replaceChildren();
  versionList.toggleAttribute("aria-busy", versionSelectPending);

  for (const version of importedVersions) {
    if (!version.version_id) {
      continue;
    }

    const item = createSidebarItem({
      className: "version-sidebar-item",
      labelClass: "version-sidebar-label",
      label: version.display_name || version.version_id,
      title: version.version_folder || version.version_id,
      dataset: { versionId: version.version_id },
      active: version.version_id === selectedVersionId,
      busy:
        versionSelectPending &&
        version.version_id === selectedVersionId,
      onClick: () => handleVersionSelect(version.version_id),
    });
    versionList.appendChild(item);
  }
}

async function refreshFolderState() {
  if (!window.pywebview?.api?.get_imported_folders) {
    return;
  }

  try {
    const result = await window.pywebview.api.get_imported_folders();

    importedFolders = Array.isArray(result.folders) ? result.folders : [];
    selectedSourceFolder = result.selected_folder || "";
    renderFolderSidebar();
  } catch {
    // Keep the current sidebar state when the native bridge is unavailable.
  }
}

async function refreshVersionState() {
  if (!window.pywebview?.api?.get_versions || !selectedSourceFolder) {
    importedVersions = [];
    selectedVersionId = "";
    selectedGameVersion = "";
    syncContentVersionFromSelection();
    renderVersionSidebar();
    return;
  }

  try {
    const result = await window.pywebview.api.get_versions(
      selectedSourceFolder
    );

    importedVersions = Array.isArray(result.versions)
      ? result.versions
      : [];
    selectedVersionId = result.selected_version_id || "";
    selectedGameVersion = result.game_version || "";
    syncContentVersionFromSelection();
    renderVersionSidebar();
  } catch {
    // Keep the current version list when the native bridge is unavailable.
  }
}

async function loadAppState() {
  if (!window.pywebview?.api?.get_imported_folders) {
    return;
  }

  try {
    await refreshFolderState();
    await Promise.all([
      refreshVersionState(),
      window.pywebview.api.load_version().then((saved) => {
        if (saved && String(saved).trim()) {
          currentVersion = String(saved).trim();
          renderVersion(currentVersion);
        }
      }),
      loadAccount(),
      refreshJavaStatus(),
    ]);

    if (selectedGameVersion) {
      Promise.resolve(
        window.pywebview.api.get_version_loaders(selectedGameVersion)
      ).catch(() => {});
    }
  } catch {
    // Ignore transient startup failures; the UI keeps its default state.
  }
}

async function handleVersionSelect(versionId) {
  if (
    !window.pywebview?.api?.select_version ||
    !selectedSourceFolder ||
    !versionId ||
    versionSelectPending ||
    folderSelectPending
  ) {
    return;
  }

  const previousVersionId = selectedVersionId;
  versionSelectPending = true;
  selectedVersionId = versionId;
  syncVersionSidebarState();

  if (isEditing) {
    isEditing = false;
    renameRow.classList.remove("is-editing");
    renameInput.blur();
  }

  setLaunchStatus("检测版本");

  try {
    const result = await window.pywebview.api.select_version(
      selectedSourceFolder,
      versionId
    );

    if (result.ok) {
      versionSelectPending = false;
      currentVersion =
        result.display_name || result.version_id || currentVersion;
      renderVersion(currentVersion);
      refreshJavaStatus();
      syncVersionSidebarState();
      await refreshVersionState();
      setLaunchStatus(result.message || "已切换版本");
    } else {
      versionSelectPending = false;
      selectedVersionId = previousVersionId;
      syncVersionSidebarState();
      setLaunchStatus(result.message || "未找到游戏版本", true);
    }
  } catch (error) {
    versionSelectPending = false;
    selectedVersionId = previousVersionId;
    syncVersionSidebarState();
    setLaunchStatus(error?.message || "切换版本失败", true);
  }
}

async function handleFolderSelect(sourceFolder) {
  if (
    !window.pywebview?.api?.select_folder ||
    !sourceFolder ||
    folderSelectPending ||
    versionSelectPending
  ) {
    return;
  }

  const previousSourceFolder = selectedSourceFolder;
  folderSelectPending = true;
  selectedSourceFolder = sourceFolder;
  syncFolderSidebarState();

  if (isEditing) {
    isEditing = false;
    renameRow.classList.remove("is-editing");
    renameInput.blur();
  }

  setLaunchStatus("检测文件");

  try {
    const result = await window.pywebview.api.select_folder(sourceFolder);

    if (result.ok) {
      folderSelectPending = false;
      selectedSourceFolder = result.source_folder || sourceFolder;
      currentVersion =
        result.display_name || result.version_id || currentVersion;
      renderVersion(currentVersion);
      refreshJavaStatus();
      syncFolderSidebarState();
      await Promise.all([
        refreshFolderState(),
        refreshVersionState(),
      ]);
      setLaunchStatus(result.message || "已切换文件夹");
    } else {
      folderSelectPending = false;
      selectedSourceFolder = previousSourceFolder;
      syncFolderSidebarState();
      setLaunchStatus(result.message || "未找到游戏文件", true);
    }
  } catch (error) {
    folderSelectPending = false;
    selectedSourceFolder = previousSourceFolder;
    syncFolderSidebarState();
    setLaunchStatus(error?.message || "切换失败", true);
  }
}

function getTextRect(element) {
  const range = document.createRange();

  if (element.firstChild) {
    range.selectNodeContents(element.firstChild);
  } else {
    range.selectNodeContents(element);
  }

  return range.getBoundingClientRect();
}

function animateVersionOpen() {
  closeCornerPanel();
  const sourceRect = getTextRect(versionChip);

  launcher.dataset.view = "version";

  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    return;
  }

  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      const targetRect = getTextRect(versionHero);
      const dx =
        sourceRect.left +
        sourceRect.width / 2 -
        (targetRect.left + targetRect.width / 2);
      const dy =
        sourceRect.top +
        sourceRect.height / 2 -
        (targetRect.top + targetRect.height / 2);
      const scaleX = sourceRect.width / targetRect.width;
      const scaleY = sourceRect.height / targetRect.height;

      versionHero.getAnimations().forEach((animation) => animation.cancel());

      versionHero.animate(
        [
          {
            transform: `translate(${dx}px, ${dy}px) scale(${scaleX}, ${scaleY})`,
            opacity: 0.25,
          },
          {
            transform: "translate(0px, 0px) scale(1, 1)",
            opacity: 1,
          },
        ],
        {
          duration: 700,
          easing: "cubic-bezier(0.22, 0.61, 0.36, 1)",
          fill: "both",
        }
      );
    });
  });
}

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

  if (shouldShow) {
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

function springMotionEnabled() {
  return (
    document.documentElement.dataset.reduceMotion !== "true" &&
    !window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );
}

let activeSpringButton = null;
let activeSpringPointer = null;

document.addEventListener("pointerdown", (event) => {
  if (event.button !== 0 || !springMotionEnabled()) {
    return;
  }

  const button = event.target.closest("button");

  if (
    !button ||
    button.disabled ||
    button.matches(
      ".play-button, .launch-ring-button, .corner-tile, .settings-swatch"
    )
  ) {
    return;
  }

  if (button._springReleaseTimer) {
    clearTimeout(button._springReleaseTimer);
    button._springReleaseTimer = null;
  }

  button.classList.remove("spring-release");
  button.style.removeProperty("--spring-release-duration");
  activeSpringButton = button;
  activeSpringPointer = {
    id: event.pointerId,
    lastY: event.clientY,
    lastTime: performance.now(),
    velocityY: 0,
  };
  button.classList.add("spring-active");
  button.style.setProperty("--spring-scale", "0.96");

  try {
    button.setPointerCapture(event.pointerId);
  } catch {
    // Pointer capture is best-effort.
  }
});

document.addEventListener(
  "pointermove",
  (event) => {
    if (
      !activeSpringButton ||
      !activeSpringPointer ||
      event.pointerId !== activeSpringPointer.id
    ) {
      return;
    }

    const now = performance.now();
    const elapsed = Math.max(
      (now - activeSpringPointer.lastTime) / 1000,
      0.001
    );
    const deltaY = event.clientY - activeSpringPointer.lastY;
    activeSpringPointer.velocityY =
      0.65 * (deltaY / elapsed) +
      0.35 * activeSpringPointer.velocityY;
    activeSpringPointer.lastY = event.clientY;
    activeSpringPointer.lastTime = now;
  },
  { passive: true }
);

function releaseSpringButton(event) {
  if (
    !activeSpringButton ||
    !activeSpringPointer ||
    (event.pointerId !== undefined &&
      event.pointerId !== activeSpringPointer.id)
  ) {
    return;
  }

  const button = activeSpringButton;
  const releaseVelocity = Math.max(
    -2.2,
    Math.min(2.2, -activeSpringPointer.velocityY * 0.001)
  );
  const pointerId = activeSpringPointer.id;
  activeSpringButton = null;
  activeSpringPointer = null;

  try {
    button.releasePointerCapture(pointerId);
  } catch {
    // Pointer capture is best-effort.
  }

  if (!springMotionEnabled()) {
    button.classList.remove("spring-active", "spring-release");
    button.style.removeProperty("--spring-scale");
    button.style.removeProperty("--spring-release-duration");
    return;
  }

  const duration = Math.round(
    Math.max(180, Math.min(380, 260 - releaseVelocity * 35))
  );
  button.style.setProperty(
    "--spring-release-duration",
    `${duration}ms`
  );
  button.classList.add("spring-release");
  if (button._springReleaseTimer) {
    clearTimeout(button._springReleaseTimer);
  }
  button._springReleaseTimer = setTimeout(() => {
    button.classList.remove("spring-active", "spring-release");
    button.style.removeProperty("--spring-scale");
    button.style.removeProperty("--spring-release-duration");
    button._springReleaseTimer = null;
  }, duration + 80);
}

document.addEventListener("pointerup", releaseSpringButton);
document.addEventListener("pointercancel", releaseSpringButton);

function attachBoundaryBounce(element) {
  if (element._springBound) {
    return;
  }

  element._springBound = true;
  let offset = 0;
  let velocity = 0;
  let frameId = null;
  let previous = performance.now();

  const setOffset = () => {
    element.style.transform = `translate3d(0, ${offset.toFixed(2)}px, 0)`;
  };

  const settle = () => {
    offset = 0;
    velocity = 0;
    if (frameId) {
      cancelAnimationFrame(frameId);
      frameId = null;
    }
    element.style.removeProperty("transform");
    element.classList.remove("spring-bouncing");
  };

  const frame = (now) => {
    const delta = Math.min((now - previous) / 1000, 1 / 30);
    previous = now;
    const stiffness = 180;
    const damping = 2 * Math.sqrt(stiffness);
    velocity += (-stiffness * offset - damping * velocity) * delta;
    offset += velocity * delta;

    if (Math.abs(offset) < 0.08 && Math.abs(velocity) < 0.08) {
      settle();
      return;
    }

    setOffset();
    frameId = requestAnimationFrame(frame);
  };

  element.addEventListener(
    "wheel",
    (event) => {
      if (
        !springMotionEnabled() ||
        element.scrollHeight <= element.clientHeight + 1
      ) {
        return;
      }

      const atTop = element.scrollTop <= 0;
      const atBottom =
        element.scrollTop + element.clientHeight >=
        element.scrollHeight - 1;
      const pullingUp = atTop && event.deltaY < 0;
      const pullingDown = atBottom && event.deltaY > 0;

      if (!pullingUp && !pullingDown) {
        return;
      }

      event.preventDefault();
      offset = Math.max(
        -28,
        Math.min(28, offset + event.deltaY * 0.16)
      );
      velocity = Math.max(
        -600,
        Math.min(
          600,
          velocity + event.deltaY * 2.4
        )
      );
      previous = performance.now();
      element.classList.add("spring-bouncing");
      setOffset();

      if (!frameId) {
        frameId = requestAnimationFrame(frame);
      }
    },
    { passive: false }
  );
}

document
  .querySelectorAll(
    ".crash-column, .settings-panel, .download-panel-stack, " +
      ".manage-content, .folder-sidebar, .version-sidebar, " +
      ".crash-log-content, .crash-advice"
  )
  .forEach(attachBoundaryBounce);
