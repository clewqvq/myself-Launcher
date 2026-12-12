const preflightOverlay = document.querySelector(".preflight-overlay");
const preflightList = document.querySelector(".preflight-list");
const preflightTitle = document.querySelector(".preflight-title");
const preflightSummary = document.querySelector(".preflight-summary");
const preflightLevel = document.querySelector(".preflight-level");
const preflightCancelButton = document.querySelector(".preflight-cancel");
const preflightConfirmButton = document.querySelector(".preflight-confirm");
let preflightPromptResolve = null;
let preflightCloseTimer = null;
let preflightPreviousFocus = null;

function preflightNormalizeLevel(value) {
  return ["ok", "warn", "block"].includes(value) ? value : "warn";
}

function preflightReportSummary(report) {
  const level = preflightNormalizeLevel(report?.level);
  if (report?.ok === false) {
    return "预检未完成，你仍可确认后继续启动。";
  }
  if (level === "block") {
    return "检测到可能阻止游戏启动的问题。";
  }
  return "检测到需要确认的启动风险。";
}

function preflightAppendEntries(container, label, values) {
  const entries = (Array.isArray(values) ? values : [])
    .map((value) => String(value || "").trim())
    .filter(Boolean);

  if (!entries.length) {
    return;
  }

  const group = document.createElement("div");
  group.className = "preflight-item-group";
  const heading = document.createElement("span");
  heading.className = "preflight-item-label";
  heading.textContent = label;
  const list = document.createElement("ul");
  list.className = "preflight-item-list";

  entries.forEach((value) => {
    const item = document.createElement("li");
    item.textContent = value;
    list.appendChild(item);
  });

  group.append(heading, list);
  container.appendChild(group);
}

function preflightCreateItem(value) {
  const level = preflightNormalizeLevel(value?.level);
  const card = document.createElement("article");
  card.className = `preflight-item preflight-item--${level}`;

  const head = document.createElement("div");
  head.className = "preflight-item-head";
  const badge = document.createElement("span");
  badge.className = "preflight-item-badge";
  badge.textContent = {
    block: "阻断",
    warn: "注意",
    ok: "正常",
  }[level];
  const title = document.createElement("strong");
  title.className = "preflight-item-title";
  title.textContent = String(value?.title || "检查项");
  head.append(badge, title);
  card.appendChild(head);

  preflightAppendEntries(card, "依据", value?.evidence);
  preflightAppendEntries(card, "建议", value?.steps);
  return card;
}

function preflightFinish(approved) {
  if (!preflightPromptResolve) {
    return;
  }

  const resolve = preflightPromptResolve;
  const previousFocus = preflightPreviousFocus;
  preflightPromptResolve = null;
  preflightOverlay.classList.remove("is-open");
  window.clearTimeout(preflightCloseTimer);

  const reduceMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)"
  ).matches;
  preflightCloseTimer = window.setTimeout(
    () => {
      preflightOverlay.hidden = true;
      preflightOverlay.setAttribute("aria-hidden", "true");
      if (previousFocus?.focus) {
        previousFocus.focus();
      }
      resolve(approved);
    },
    reduceMotion ? 0 : 180
  );
}

function preflightShowReport(report) {
  const level = preflightNormalizeLevel(report?.level);
  const items = (Array.isArray(report?.items) ? report.items : [])
    .slice(0, 5);
  const visibleItems = items.length
    ? items
    : [
        {
          level,
          title: "预检没有返回可用详情",
          evidence: ["预检接口未返回检查项。"],
          steps: ["确认游戏文件夹仍然存在，然后重新启动游戏。"],
        },
      ];

  preflightOverlay.dataset.level = level;
  preflightLevel.textContent = {
    block: "需要处理",
    warn: "建议确认",
    ok: "可以启动",
  }[level];
  preflightTitle.textContent =
    level === "block" ? "发现启动问题" : "启动前确认";
  preflightSummary.textContent = preflightReportSummary(report);
  preflightConfirmButton.textContent =
    level === "block" ? "仍要启动" : "继续启动";
  preflightConfirmButton.classList.toggle("is-danger", level === "block");
  preflightList.replaceChildren(...visibleItems.map(preflightCreateItem));
  preflightPreviousFocus = document.activeElement;
  preflightOverlay.hidden = false;
  preflightOverlay.setAttribute("aria-hidden", "false");

  window.requestAnimationFrame(() => {
    preflightOverlay.classList.add("is-open");
    preflightCancelButton.focus();
  });

  return new Promise((resolve) => {
    preflightPromptResolve = resolve;
  });
}

async function preflightConfirmLaunch() {
  if (!window.pywebview?.api?.run_preflight_check) {
    return true;
  }

  setLaunchStatus("正在预检");
  let report;

  try {
    report = await window.pywebview.api.run_preflight_check();
  } catch (error) {
    report = {
      ok: false,
      level: "warn",
      items: [
        {
          level: "warn",
          title: "预检未完成",
          evidence: [error?.message || String(error)],
          steps: ["确认启动器接口正常后重试，或确认后继续启动。"],
        },
      ],
    };
  }

  if (report?.ok !== false && preflightNormalizeLevel(report?.level) === "ok") {
    return true;
  }

  return preflightShowReport(report);
}

preflightCancelButton.addEventListener("click", () => {
  preflightFinish(false);
});
preflightConfirmButton.addEventListener("click", () => {
  preflightFinish(true);
});
preflightOverlay.addEventListener("click", (event) => {
  if (event.target === preflightOverlay) {
    preflightFinish(false);
  }
});
document.addEventListener("keydown", (event) => {
  if (preflightOverlay.hidden) {
    return;
  }

  if (event.key === "Escape") {
    event.preventDefault();
    preflightFinish(false);
    return;
  }

  if (event.key !== "Tab") {
    return;
  }

  const focusable = Array.from(
    preflightOverlay.querySelectorAll("button:not([disabled])")
  );
  const first = focusable[0];
  const last = focusable[focusable.length - 1];

  if (event.shiftKey && document.activeElement === first) {
    event.preventDefault();
    last.focus();
  } else if (!event.shiftKey && document.activeElement === last) {
    event.preventDefault();
    first.focus();
  }
});
