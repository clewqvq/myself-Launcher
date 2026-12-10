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

