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

