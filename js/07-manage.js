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

