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

