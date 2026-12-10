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

