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

