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

