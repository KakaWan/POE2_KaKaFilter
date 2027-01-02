/**
 * KaKaInteractionLock — Reusable, low-coupling interaction lock module.
 *
 * Supports multiple concurrent lock reasons (e.g. "updating" for temporary browse-only mode
 * during price refresh/filter generation, and "server_stopped" for permanent read-only mode).
 *
 * While locked:
 *   - All mutation/edit controls are disabled (preserving pre-existing disabled states via
 *     a `data-kaka-lock-owned` attribute so releasing a temporary lock restores exact states).
 *   - Read-only navigation (tabs, subviews, scrolling, search/filter inputs, language toggle,
 *     and read-only info modals) stays 100% interactive.
 */
(function initKaKaInteractionLock(global) {
  "use strict";

  const EDIT_CONTROL_SELECTORS = [
    "#globalLeagueSelect",
    "#btnResetAll",
    "#btnUpdatePrices",
    ".js-refresh-prices",
    "#btnSyncBaseItems",
    "#btnImportFilter",
    "#btnAddRule",
    "#btnManageRuleSections",
    "#bulkRuleSection",
    "#btnBulkRuleSection",
    "#btnAddStage",
    "#btnAddTier",
    "#btnResetTiers",
    "#btnAddUniqueTier",
    "#btnResetUniqueTiers",
    "#tierEditorDeleteBtn",
    "#btnResetMarketPage",
    "#btnResetTabletsPage",
    "#btnResetUniquesPage",
    "#btnResetRulesPage",
    "#btnResetStagesPage",
    "#outputDirInput",
    "#chkSettingsReplaceSounds",
    "#idleTimeoutInput",
    "[data-idle-preset]",
    "#btnCheckAppUpdate",
    "#chkAutoCheckUpdate",
    "#updateDownloadDirInput",
    "#btnPickUpdateDir",
    "#btnOpenUpdateDir",
    "#btnSettingsDownloadUpdate",
    "#btnSettingsOpenDownloaded",
    "[data-update-dir-preset]",
    "[data-mcb-stage-val]",
    "[data-mcb-stage-unit]",
    "[data-market-reset-auto]",
    "#btnBulkMarketStageShow",
    "#btnBulkMarketStageHide",
    "#btnBulkMarketResetAuto",
    "[data-item-mode]",
    "[data-item-floor-tier]",
    "[data-item-tier]",
    "[data-market-stage]",
    "[data-market-restore]",
    "[data-market-sound]",
    "[data-market-minimap]",
    "[data-tablet-mode]",
    "[data-tablet-tier]",
    "[data-unique-stage]",
    "[data-unique-reset-auto]",
    "[data-unique-minimap]",
    "[data-unique-sound]",
    "[data-unique-floor-tier]",
    "#btnBulkUniqueStageShow",
    "#btnBulkUniqueStageHide",
    "#btnBulkUniqueResetAuto",
    "#bulkUniqueFloor",
    "#btnBulkUniqueFloor",
    "#bulkUniqueSound",
    "#btnBulkUniqueSound",
    "#btnBulkUniqueMinimap",
    "[data-rule-field]",
    "[data-rule-color]",
    "[data-rule-preset]",
    "[data-rule-minimap]",
    "[data-rule-stage]",
    "[data-rule-edit-cond]",
    "[data-rule-del]",
    "[data-rule-menu]",
    "[data-tier-field]",
    "[data-tier-minimap]",
    "[data-wheel-field]",
    "[data-tier-alpha]",
    "[data-tier-check]",
    "[data-tier-swatch]",
    "[data-tier-preset]",
    "[data-tier-del]",
    "[data-play-sound]",
    "[data-quick-dir]",
    "#chkAllStages",
    "[data-stage-bulk-chk]",
    "[data-stage-check]",
    "[data-stage-field]",
    "[data-stage-clone]",
    "[data-stage-del]",
    "[data-preview-stage]",
    ".bulk-chk",
    ".bulk-bar select",
    ".bulk-bar input",
    ".bulk-bar button",
  ];

  const HARD_LOCK_EXTRA_SELECTORS = ["#btnStopServer"];
  const LOCK_ATTR = "data-kaka-lock-owned";

  const activeReasons = new Map();
  const listeners = new Set();

  function isLocked(reason) {
    if (reason) return activeReasons.has(String(reason));
    return activeReasons.size > 0;
  }

  function getReasons() {
    return Array.from(activeReasons.keys());
  }

  function getReasonMeta(reason) {
    return activeReasons.get(String(reason)) || null;
  }

  function _selectorList() {
    if (activeReasons.has("server_stopped")) {
      return EDIT_CONTROL_SELECTORS.concat(HARD_LOCK_EXTRA_SELECTORS).join(",");
    }
    return EDIT_CONTROL_SELECTORS.join(",");
  }

  function _syncBodyClasses() {
    const body = document.body;
    if (!body) return;
    body.classList.toggle("is-interaction-locked", activeReasons.size > 0);
    body.classList.toggle("is-updating-lock", activeReasons.has("updating") && !activeReasons.has("server_stopped"));
    body.classList.toggle("is-server-stopped", activeReasons.has("server_stopped"));

    const banner = document.getElementById("updatingLockBanner");
    if (banner) {
      const showUpdating = activeReasons.has("updating") && !activeReasons.has("server_stopped");
      banner.classList.toggle("hidden", !showUpdating);
      const meta = activeReasons.get("updating");
      const textEl = document.getElementById("updatingLockBannerText");
      if (textEl && meta && meta.message) {
        textEl.textContent = String(meta.message);
      }
    }
  }

  function apply(scopeRoot) {
    const root = scopeRoot || document;
    if (!root || typeof root.querySelectorAll !== "function") return;

    if (activeReasons.size > 0) {
      const nodes = root.querySelectorAll(_selectorList());
      for (let i = 0; i < nodes.length; i++) {
        const el = nodes[i];
        if (!el.disabled) {
          el.setAttribute(LOCK_ATTR, "1");
          el.disabled = true;
        }
      }
    } else {
      const owned = root.querySelectorAll("[" + LOCK_ATTR + "='1']");
      for (let i = 0; i < owned.length; i++) {
        const el = owned[i];
        el.disabled = false;
        el.removeAttribute(LOCK_ATTR);
      }
    }

    if (global.KaKaSelect && typeof global.KaKaSelect.sync === "function") {
      global.KaKaSelect.sync(root);
    }
  }

  function _notify() {
    _syncBodyClasses();
    const snapshot = {
      locked: activeReasons.size > 0,
      reasons: getReasons(),
    };
    listeners.forEach(function (fn) {
      try {
        fn(snapshot);
      } catch (_err) {
        // Ignore subscriber errors
      }
    });
  }

  function acquire(reason, meta) {
    const key = String(reason || "default").trim();
    if (!key) return;
    activeReasons.set(key, meta || {});
    apply(document);
    _notify();
  }

  function release(reason) {
    const key = String(reason || "default").trim();
    if (!activeReasons.has(key)) return;
    activeReasons.delete(key);
    apply(document);
    _notify();
  }

  function onChange(fn) {
    if (typeof fn !== "function") return function () {};
    listeners.add(fn);
    return function () {
      listeners.delete(fn);
    };
  }

  global.KaKaInteractionLock = {
    acquire: acquire,
    release: release,
    isLocked: isLocked,
    getReasons: getReasons,
    getReasonMeta: getReasonMeta,
    apply: apply,
    onChange: onChange,
  };
})(window);
