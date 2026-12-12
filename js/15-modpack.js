const modpackCornerButton = document.createElement("button");
modpackCornerButton.className = "corner-item corner-modpack-button";
modpackCornerButton.type = "button";
modpackCornerButton.title = "导入整合包";
modpackCornerButton.setAttribute("aria-label", "导入整合包");

function modpackAppendIcon() {
  const namespace = "http://www.w3.org/2000/svg";
  const icon = document.createElementNS(namespace, "svg");
  icon.setAttribute("width", "28");
  icon.setAttribute("height", "28");
  icon.setAttribute("viewBox", "0 0 24 24");
  icon.setAttribute("fill", "none");
  icon.setAttribute("aria-hidden", "true");

  const outline = document.createElementNS(namespace, "path");
  outline.setAttribute(
    "d",
    "M4 7.5 12 3l8 4.5v9L12 21l-8-4.5v-9Z"
  );
  outline.setAttribute("stroke", "currentColor");
  outline.setAttribute("stroke-width", "1.8");
  outline.setAttribute("stroke-linejoin", "round");

  const divider = document.createElementNS(namespace, "path");
  divider.setAttribute(
    "d",
    "m4 7.5 8 4.5 8-4.5M12 12v9"
  );
  divider.setAttribute("stroke", "currentColor");
  divider.setAttribute("stroke-width", "1.8");
  divider.setAttribute("stroke-linejoin", "round");

  icon.append(outline, divider);
  modpackCornerButton.appendChild(icon);
}

modpackAppendIcon();
cornerCrashButton.after(modpackCornerButton);
const modpackPlaceholders = cornerPanel.querySelectorAll(
  ".corner-placeholder"
);
if (modpackPlaceholders.length) {
  const modpackPlaceholder =
    modpackPlaceholders[modpackPlaceholders.length - 1];
  modpackPlaceholder.hidden = true;
  modpackPlaceholder.style.display = "none";
}

const modpackOverlay = document.createElement("div");
modpackOverlay.className = "preflight-overlay";
modpackOverlay.hidden = true;
modpackOverlay.setAttribute("aria-hidden", "true");

const modpackPanel = document.createElement("section");
modpackPanel.className = "preflight-panel";
modpackPanel.setAttribute("role", "dialog");
modpackPanel.setAttribute("aria-modal", "true");
modpackPanel.setAttribute("aria-labelledby", "modpack-import-title");

const modpackHead = document.createElement("div");
modpackHead.className = "preflight-head";
const modpackHeading = document.createElement("div");
modpackHeading.className = "preflight-heading";
const modpackKicker = document.createElement("span");
modpackKicker.className = "preflight-kicker";
modpackKicker.textContent = "整合包";
const modpackTitle = document.createElement("h2");
modpackTitle.className = "preflight-title";
modpackTitle.id = "modpack-import-title";
modpackTitle.textContent = "导入整合包";
modpackHeading.append(modpackKicker, modpackTitle);
const modpackLevel = document.createElement("span");
modpackLevel.className = "preflight-level";
modpackLevel.textContent = "选择文件";
modpackHead.append(modpackHeading, modpackLevel);

const modpackSummary = document.createElement("p");
modpackSummary.className = "preflight-summary";
modpackSummary.textContent = "选择 .mrpack 或 CurseForge 整合包后先预览，再开始导入。";

const modpackList = document.createElement("div");
modpackList.className = "preflight-list";
modpackList.style.flexDirection = "column";

const modpackActions = document.createElement("div");
modpackActions.className = "preflight-actions";
const modpackCloseButton = document.createElement("button");
modpackCloseButton.className = "preflight-cancel";
modpackCloseButton.type = "button";
modpackCloseButton.textContent = "关闭";
const modpackChooseButton = document.createElement("button");
modpackChooseButton.className = "preflight-confirm modpack-choose";
modpackChooseButton.type = "button";
modpackChooseButton.textContent = "选择文件";
const modpackStartButton = document.createElement("button");
modpackStartButton.className = "preflight-confirm modpack-start";
modpackStartButton.type = "button";
modpackStartButton.textContent = "开始导入";
modpackStartButton.hidden = true;
modpackActions.append(
  modpackCloseButton,
  modpackChooseButton,
  modpackStartButton
);

modpackPanel.append(
  modpackHead,
  modpackSummary,
  modpackList,
  modpackActions
);
modpackOverlay.appendChild(modpackPanel);
launcher.appendChild(modpackOverlay);

let modpackCurrentPath = "";
let modpackLastReport = null;
let modpackPollTimer = null;
let modpackCloseTimer = null;
let modpackPreviousFocus = null;
let modpackRunning = false;

function modpackText(tag, className, value) {
  const element = document.createElement(tag);
  element.className = className;
  element.textContent = String(value ?? "");
  return element;
}

function modpackFormatBytes(value) {
  const bytes = Math.max(0, Number(value) || 0);
  if (bytes < 1024) {
    return `${bytes} B`;
  }
  if (bytes < 1024 * 1024) {
    return `${(bytes / 1024).toFixed(1)} KB`;
  }
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

function modpackAppendGroup(card, label, values) {
  const entries = (Array.isArray(values) ? values : [values])
    .map((value) => String(value ?? "").trim())
    .filter(Boolean);

  if (!entries.length) {
    return;
  }

  const group = document.createElement("div");
  group.className = "preflight-item-group";
  group.appendChild(
    modpackText("span", "preflight-item-label", label)
  );
  const list = document.createElement("ul");
  list.className = "preflight-item-list";

  for (const value of entries) {
    const item = document.createElement("li");
    item.textContent = value;
    list.appendChild(item);
  }

  group.appendChild(list);
  card.appendChild(group);
}

function modpackCreateCard(level, badge, title) {
  const card = document.createElement("article");
  card.className = `preflight-item preflight-item--${level}`;
  card.style.width = "100%";
  const head = document.createElement("div");
  head.className = "preflight-item-head";
  head.append(
    modpackText("span", "preflight-item-badge", badge),
    modpackText("strong", "preflight-item-title", title)
  );
  card.appendChild(head);
  return card;
}

function modpackLoaderLabel(report) {
  const loaders = Array.isArray(report?.loaders)
    ? report.loaders.filter(Boolean)
    : [];
  return report?.loader_raw || loaders.join(", ") || "原版";
}

function modpackReportCard(report) {
  const canImport = Boolean(report?.can_import);
  const warnings = Array.isArray(report?.warnings)
    ? report.warnings
    : [];
  const level = canImport
    ? warnings.length
      ? "warn"
      : "ok"
    : "block";
  const badge = canImport
    ? warnings.length
      ? "可以导入"
      : "准备就绪"
    : "无法导入";
  const card = modpackCreateCard(
    level,
    badge,
    report?.name || "整合包预览"
  );
  modpackAppendGroup(card, "版本与加载器", [
    `Minecraft：${report?.mc_version || "未知"}`,
    `加载器：${modpackLoaderLabel(report)}`,
    `目标版本：${report?.version_id || "未知"}`,
    `格式：${report?.format === "curseforge" ? "CurseForge" : "Modrinth MRPack"}`,
  ]);
  modpackAppendGroup(card, "内容", [
    `待下载文件：${Number(report?.file_count) || 0}`,
    `声明大小：${modpackFormatBytes(report?.total_size)}`,
    `覆盖文件：${Number(report?.override_count) || 0}`,
  ]);
  modpackAppendGroup(card, "提示", warnings);

  const files = Array.isArray(report?.files) ? report.files : [];
  const visibleFiles = files.slice(0, 8).map((item) => {
    const path = item?.path || `文件 ${item?.file_id || ""}`;
    const size = Number(item?.size) || 0;
    return size ? `${path} · ${modpackFormatBytes(size)}` : path;
  });
  if (files.length > visibleFiles.length) {
    visibleFiles.push(`另有 ${files.length - visibleFiles.length} 个文件`);
  }
  modpackAppendGroup(card, "文件清单", visibleFiles);
  return { card, level };
}

function modpackSetLevel(level, label) {
  const normalized = ["ok", "warn", "block"].includes(level)
    ? level
    : "warn";
  modpackOverlay.dataset.level = normalized;
  modpackLevel.textContent = label;
}

function modpackRenderLoading(message) {
  modpackLevel.textContent = "解析中";
  modpackSummary.textContent = message;
  const card = modpackCreateCard("ok", "解析", "正在读取整合包");
  modpackAppendGroup(card, "当前步骤", [message]);
  modpackList.replaceChildren(card);
}

function modpackRenderReport(report) {
  modpackLastReport = report;
  const rendered = modpackReportCard(report);
  modpackList.replaceChildren(rendered.card);
  modpackSetLevel(
    rendered.level,
    report?.can_import ? "可以导入" : "需要处理"
  );
  modpackTitle.textContent = "整合包预览";
  modpackSummary.textContent = report?.can_import
    ? "整合包解析完成。确认预览内容后即可开始原子导入。"
    : "当前整合包不能导入。请根据提示补齐版本或更换整合包。";
  modpackStartButton.hidden = !report?.can_import;
  modpackChooseButton.hidden = false;
  modpackChooseButton.textContent = "重新选择";
  modpackCloseButton.textContent = "关闭";
}

function modpackRenderError(message, title = "导入失败") {
  const card = modpackCreateCard("block", "失败", title);
  modpackAppendGroup(card, "原因", [message || "未知错误"]);
  modpackAppendGroup(card, "建议", [
    "确认整合包未损坏，所需 Minecraft 与加载器版本已安装后重试。",
  ]);
  modpackList.replaceChildren(card);
  modpackSetLevel("block", "导入失败");
  modpackTitle.textContent = "整合包导入";
  modpackSummary.textContent = "本次导入没有修改现有版本。";
  modpackStartButton.hidden = true;
  modpackChooseButton.hidden = false;
  modpackChooseButton.textContent = "重新选择";
  modpackCloseButton.textContent = "关闭";
}

function modpackRenderStatus(status) {
  const progress = Math.max(
    0,
    Math.min(100, Number(status?.progress) || 0)
  );
  const phase = status?.phase || "importing";
  const running = Boolean(status?.running);
  const card = modpackCreateCard(
    phase === "failed" ? "block" : phase === "cancelled" ? "warn" : "ok",
    `${progress}%`,
    status?.message || "正在导入整合包"
  );
  const track = document.createElement("div");
  track.className = "download-progress-track";
  const fill = document.createElement("div");
  fill.className = "download-progress-fill";
  fill.style.width = `${progress}%`;
  track.style.margin = "8px auto 0";
  track.appendChild(fill);
  card.appendChild(track);
  modpackAppendGroup(card, "进度", [
    status?.error ||
      (phase === "cancelled" && running
        ? "正在清理临时文件"
        : status?.message || "正在处理"),
  ]);
  modpackList.replaceChildren(card);
  modpackSetLevel(
    phase === "failed" ? "block" : phase === "cancelled" ? "warn" : "ok",
    phase === "failed"
      ? "导入失败"
      : phase === "cancelled"
        ? "正在取消"
        : "正在导入"
  );
  modpackSummary.textContent =
    "导入完成前不会替换现有版本；失败或取消会清理临时文件。";
  modpackStartButton.hidden = true;
  modpackChooseButton.hidden = true;
  modpackCloseButton.textContent = running ? "取消导入" : "关闭";
}

function modpackRenderCompleted(status) {
  const result = status?.result || {};
  const card = modpackCreateCard(
    "ok",
    "完成",
    result.display_name || result.version_id || "整合包已导入"
  );
  modpackAppendGroup(card, "版本", [
    `版本 ID：${result.version_id || ""}`,
    `游戏目录：${result.game_root || ""}`,
  ]);
  if (result.backup_path) {
    modpackAppendGroup(card, "旧版本备份", [result.backup_path]);
  }
  modpackList.replaceChildren(card);
  modpackSetLevel("ok", "导入完成");
  modpackTitle.textContent = "整合包导入完成";
  modpackSummary.textContent = "新版本已加入启动器，可以直接选择并启动。";
  modpackStartButton.hidden = true;
  modpackChooseButton.hidden = false;
  modpackChooseButton.textContent = "再导入一个";
  modpackCloseButton.textContent = "完成";

  if (result.display_name || result.version_id) {
    currentVersion = result.display_name || result.version_id;
    renderVersion(currentVersion);
  }
  Promise.all([
    refreshFolderState(),
    loadAccount(),
  ])
    .then(() => refreshVersionState())
    .catch(() => {});
  setLaunchStatus(status.message || "整合包导入完成");
}

function modpackSchedulePoll(delay = 180) {
  window.clearTimeout(modpackPollTimer);
  modpackPollTimer = window.setTimeout(modpackPoll, delay);
}

async function modpackPoll() {
  modpackPollTimer = null;
  if (!window.pywebview?.api?.get_modpack_import_status) {
    return;
  }

  try {
    const status =
      await window.pywebview.api.get_modpack_import_status();
    modpackRunning = Boolean(status?.running);
    modpackRenderStatus(status);

    if (status?.running) {
      modpackSchedulePoll();
      return;
    }

    modpackSetBusy(false);
    if (status?.phase === "completed") {
      modpackRenderCompleted(status);
    } else if (status?.phase === "failed") {
      modpackRenderError(status.error || status.message);
    } else if (status?.phase === "cancelled") {
      modpackSetLevel("warn", "已取消");
      modpackTitle.textContent = "整合包导入已取消";
      modpackSummary.textContent = "临时文件已清理，现有版本没有被修改。";
      modpackChooseButton.hidden = false;
      modpackChooseButton.textContent = "重新选择";
      modpackCloseButton.textContent = "关闭";
      setLaunchStatus("已取消整合包导入");
    }
  } catch (error) {
    modpackRenderError(error?.message || "无法读取导入状态");
  }
}

function modpackSetBusy(running) {
  modpackRunning = Boolean(running);
  modpackChooseButton.disabled = modpackRunning;
  modpackStartButton.disabled = modpackRunning;
}

async function modpackChooseFile() {
  if (!window.pywebview?.api?.choose_modpack_file) {
    modpackRenderError("浏览器预览不支持整合包导入，请使用 exe。");
    return;
  }

  modpackChooseButton.disabled = true;
  let selected;
  try {
    selected = await window.pywebview.api.choose_modpack_file();
  } catch (error) {
    modpackChooseButton.disabled = false;
    modpackRenderError(error?.message || "无法打开文件选择器");
    return;
  }

  if (!selected?.ok) {
    modpackChooseButton.disabled = false;
    if (!selected?.cancelled) {
      modpackRenderError(selected?.message || "未选择整合包");
    }
    return;
  }

  modpackCurrentPath = selected.path || "";
  modpackLastReport = null;
  modpackStartButton.hidden = true;
  modpackRenderLoading("正在解析整合包，不会写入游戏目录。");

  try {
    const report =
      await window.pywebview.api.inspect_modpack(
        modpackCurrentPath
      );
    modpackChooseButton.disabled = false;
    if (!report?.ok) {
      modpackRenderError(
        (report?.warnings || []).join("；") || "整合包解析失败",
        "无法解析整合包"
      );
      return;
    }
    modpackRenderReport(report);
  } catch (error) {
    modpackChooseButton.disabled = false;
    modpackRenderError(
      error?.message || "整合包解析失败",
      "无法解析整合包"
    );
  }
}

async function modpackStartImport() {
  if (
    !modpackCurrentPath ||
    !modpackLastReport?.can_import ||
    !window.pywebview?.api?.start_modpack_import
  ) {
    return;
  }

  modpackSetBusy(true);
  modpackStartButton.hidden = true;
  modpackChooseButton.hidden = true;
  modpackCloseButton.textContent = "取消导入";

  try {
    const result =
      await window.pywebview.api.start_modpack_import(
        modpackCurrentPath
      );
    if (!result?.ok) {
      modpackSetBusy(false);
      modpackRenderError(result?.message || "无法开始导入");
      return;
    }
    modpackSchedulePoll(0);
  } catch (error) {
    modpackSetBusy(false);
    modpackRenderError(error?.message || "无法开始导入");
  }
}

async function modpackCancelImport() {
  if (!window.pywebview?.api?.cancel_modpack_import) {
    return;
  }

  modpackCloseButton.disabled = true;
  try {
    await window.pywebview.api.cancel_modpack_import();
    modpackSchedulePoll(0);
  } finally {
    modpackCloseButton.disabled = false;
  }
}

async function modpackCloseOverlay() {
  if (modpackRunning) {
    await modpackCancelImport();
    return;
  }

  window.clearTimeout(modpackPollTimer);
  modpackPollTimer = null;
  modpackOverlay.classList.remove("is-open");
  window.clearTimeout(modpackCloseTimer);
  const reduceMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)"
  ).matches;
  modpackCloseTimer = window.setTimeout(
    () => {
      modpackOverlay.hidden = true;
      modpackOverlay.setAttribute("aria-hidden", "true");
      modpackPreviousFocus?.focus?.();
    },
    reduceMotion ? 0 : 180
  );
}

function modpackOpenOverlay() {
  closeCornerPanel();
  modpackPreviousFocus = document.activeElement;
  modpackTitle.textContent = "导入整合包";
  modpackSummary.textContent =
    "选择 .mrpack 或 CurseForge 整合包后先预览，再开始导入。";
  modpackLevel.textContent = "选择文件";
  modpackStartButton.hidden = true;
  modpackChooseButton.hidden = false;
  modpackChooseButton.disabled = false;
  modpackChooseButton.textContent = "选择文件";
  modpackCloseButton.textContent = "关闭";

  if (!modpackLastReport && !modpackRunning) {
    const card = modpackCreateCard(
      "ok",
      "准备",
      "先选择整合包文件"
    );
    modpackAppendGroup(card, "支持格式", [
      "Modrinth .mrpack",
      "CurseForge 导出 .zip",
    ]);
    modpackList.replaceChildren(card);
  }

  modpackOverlay.hidden = false;
  modpackOverlay.setAttribute("aria-hidden", "false");
  window.requestAnimationFrame(() => {
    modpackOverlay.classList.add("is-open");
    modpackChooseButton.focus();
  });

  if (
    modpackRunning &&
    window.pywebview?.api?.get_modpack_import_status
  ) {
    modpackSchedulePoll(0);
  }
}

modpackCornerButton.addEventListener("click", modpackOpenOverlay);
modpackChooseButton.addEventListener("click", modpackChooseFile);
modpackStartButton.addEventListener("click", modpackStartImport);
modpackCloseButton.addEventListener("click", modpackCloseOverlay);
modpackOverlay.addEventListener("click", (event) => {
  if (event.target === modpackOverlay) {
    modpackCloseOverlay();
  }
});
document.addEventListener("keydown", (event) => {
  if (modpackOverlay.hidden) {
    return;
  }

  if (event.key === "Escape") {
    event.preventDefault();
    modpackCloseOverlay();
    return;
  }

  if (event.key !== "Tab") {
    return;
  }

  const focusable = Array.from(
    modpackOverlay.querySelectorAll("button:not([disabled])")
  ).filter((button) => !button.hidden);
  const first = focusable[0];
  const last = focusable[focusable.length - 1];
  if (!first || !last) {
    return;
  }
  if (event.shiftKey && document.activeElement === first) {
    event.preventDefault();
    last.focus();
  } else if (!event.shiftKey && document.activeElement === last) {
    event.preventDefault();
    first.focus();
  }
});
