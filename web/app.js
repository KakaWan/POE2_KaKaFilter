/* KaKa Filter Studio SPA — Streamlined Minimal UI */
(() => {
  "use strict";

  const TEXT_SWATCHES = [
    { hex: "#ffffff", rgb: "255 255 255", name: "纯白", name_en: "Pure White" },
    { hex: "#140c00", rgb: "20 12 0", name: "极深黑", name_en: "Deep Black" },
    { hex: "#fff5dc", rgb: "255 245 220", name: "暖象牙", name_en: "Warm Ivory" },
    { hex: "#fff050", rgb: "255 240 80", name: "耀眼金", name_en: "Bright Gold" },
    { hex: "#fff4a8", rgb: "255 244 168", name: "亮流金", name_en: "Light Gold" },
    { hex: "#dc0018", rgb: "220 0 24", name: "炽红", name_en: "Crimson Red" },
    { hex: "#70ec8a", rgb: "112 236 138", name: "翡翠绿", name_en: "Emerald Green" },
    { hex: "#bac2ce", rgb: "186 194 206", name: "浅石板", name_en: "Light Slate" },
  ];

  const BORDER_SWATCHES = [
    { hex: "#ffbe00", rgb: "255 190 0", name: "耀金", name_en: "Bright Gold" },
    { hex: "#ffffff", rgb: "255 255 255", name: "纯白", name_en: "Pure White" },
    { hex: "#ee8cff", rgb: "238 140 255", name: "亮粉紫", name_en: "Bright Violet" },
    { hex: "#9bfffa", rgb: "155 255 250", name: "亮青白", name_en: "Bright Cyan" },
    { hex: "#6ed4ff", rgb: "110 212 255", name: "亮天蓝", name_en: "Sky Blue" },
    { hex: "#f8a444", rgb: "248 164 68", name: "亮琥珀", name_en: "Bright Amber" },
    { hex: "#3ed29b", rgb: "62 210 155", name: "翡翠", name_en: "Emerald" },
    { hex: "#565e6c", rgb: "86 94 108", name: "石板灰", name_en: "Slate Grey" },
  ];

  const BG_SWATCHES = [
    { hex: "#fffffa", rgb: "255 255 250", name: "圣白", name_en: "Sacred White" },
    { hex: "#e01220", rgb: "224 18 32", name: "炽红", name_en: "Crimson Red" },
    { hex: "#7c18d4", rgb: "124 24 212", name: "霓虹紫", name_en: "Neon Purple" },
    { hex: "#ffc612", rgb: "255 198 18", name: "耀眼金", name_en: "Bright Gold" },
    { hex: "#0094bc", rgb: "0 148 188", name: "亮青碧", name_en: "Vivid Cyan" },
    { hex: "#1862ce", rgb: "24 98 206", name: "鲜宝蓝", name_en: "Royal Blue" },
    { hex: "#804412", rgb: "128 68 18", name: "暖琥珀", name_en: "Warm Amber" },
    { hex: "#181c22", rgb: "24 28 34", name: "暗石板", name_en: "Dark Slate" },
  ];

  const POE_COLOR_HEX = {
    Red: "#ef4444",
    Pink: "#f472b6",
    Purple: "#c084fc",
    Orange: "#fb923c",
    Yellow: "#facc15",
    Green: "#4ade80",
    Cyan: "#22d3ee",
    Blue: "#60a5fa",
    White: "#f8fafc",
    Grey: "#9ca3af",
    Brown: "#b45309",
  };

  const THEME_PRESETS = {
    t0: {
      text_color: "220 0 24",
      border_color: "255 190 0",
      background_color: "255 255 250 255",
      minimap_size: "0",
      minimap_color: "Red",
      minimap_shape: "Star",
      play_effect: "Red",
    },
    redgold: {
      text_color: "255 240 80",
      border_color: "255 215 48",
      background_color: "224 18 32 255",
      minimap_size: "0",
      minimap_color: "Red",
      minimap_shape: "Star",
      play_effect: "Red",
    },
    purplegold: {
      text_color: "255 244 168",
      border_color: "238 140 255",
      background_color: "124 24 212 255",
      minimap_size: "0",
      minimap_color: "Purple",
      minimap_shape: "Star",
      play_effect: "Purple",
    },
    gold: {
      text_color: "20 12 0",
      border_color: "255 255 255",
      background_color: "255 198 18 255",
      minimap_size: "0",
      minimap_color: "Yellow",
      minimap_shape: "Star",
      play_effect: "Yellow",
    },
    cyan: {
      text_color: "255 255 255",
      border_color: "155 255 250",
      background_color: "0 148 188 255",
      minimap_size: "0",
      minimap_color: "Cyan",
      minimap_shape: "Star",
      play_effect: "Cyan",
    },
    coldblue: {
      text_color: "255 255 255",
      border_color: "110 212 255",
      background_color: "24 98 206 255",
      minimap_size: "1",
      minimap_color: "Blue",
      minimap_shape: "Star",
      play_effect: "Blue",
    },
    classic: {
      text_color: "255 245 220",
      border_color: "248 164 68",
      background_color: "128 68 18 248",
      minimap_size: "1",
      minimap_color: "Orange",
      minimap_shape: "Circle",
      play_effect: "Orange Temp",
    },
    muted: {
      text_color: "186 194 206",
      border_color: "86 94 108",
      background_color: "24 28 34 215",
      minimap_size: "",
      minimap_color: "",
      minimap_shape: "",
      play_effect: "",
    },
  };

  const state = {
    lang: localStorage.getItem("kaka_lang") || "zh",
    activeTab: "workbench",
    activeSubview: "market",
    config: null,
    prices: null,
    rateLimit: { allowed: true, remaining_seconds: 0 },
    dropdowns: null,
    soundFiles: [],
    categoryDefaultSounds: {},
    valueTieredVoiceCategories: new Set(),
    knownItemSounds: {},
    defaultMarketStageOverrides: {},
    detectedDirs: [],
    resolvedOutputDir: "",
    baseItemsCatalog: { classes: [], items: [] },
    editingRuleId: null,
    creatingNewRule: false,
    ruleCondStageId: localStorage.getItem("kaka_rule_cond_stage") || "",
    condBuilderRows: [],
    condBuilderActiveScope: "",
    condBuilderStageRows: {},
    condBuilderInitialStages: {},
    condBuilderDirtyStages: new Set(),
    condExpandedChips: new Set(),
    condCopyPopoverOpen: false,
    customDraftBaseTypes: [],
    mergingRuleSection: null,
    menuRuleId: null,
    moveRuleId: null,
    moveRuleMode: "to",
    minimapTarget: null,
    minimapDraft: { size: "", color: "", shape: "" },
    selectedMarket: new Set(),
    bulkMarketStages: new Set(["campaign", "endgame", "late", "speed"]),
    marketCutoffSidebarCollapsed: false,
    uniqueSidebarCollapsed: false,
    sidebarTab: { market: "cutoffs", uniques: "tiers" },
    editingTierTarget: null,
    marketStageDetail: null,
    selectedTablets: new Set(),
    selectedUniques: new Set(),
    bulkUniqueStages: new Set(["campaign", "endgame", "late", "speed"]),
    uniqueGroupOrder: ["饰品", "腰带", "珠宝", "药剂与咒符", "圣物", "武器", "副手", "护甲"],
    offlineUniqueItems: [],
    explicitModsCatalog: [],
    explicitModMap: new Map(),
    selectedRules: new Set(),
    selectedStages: new Set(),
    visibleMarketIds: [],
    visibleTabletIds: [],
    visibleUniqueIds: [],
    visibleRuleIds: [],
    expandedGroups: { market: new Set(), tablets: new Set(), uniques: new Set(), rules: new Set() },
    expandedGroupsInited: { market: false, tablets: false, uniques: false, rules: false },
    groupItemsMap: { market: new Map(), tablets: new Map(), uniques: new Map(), rules: new Map() },
    groupBuckets: { market: new Map(), tablets: new Map(), uniques: new Map(), rules: new Map() },
    groupHasFilter: { market: false, tablets: false, uniques: false, rules: false },
    soundIndexCache: { filesRef: null, exactSet: null, stemBest: null, subEntries: null },
    lastCheckedIdx: { market: null, tablets: null, uniques: null, rules: null },
    confirmCallback: null,
    cooldownTimer: null,
    autoSaveTimer: null,
    heartbeatTimer: null,
    tabClientId: `tab_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 8)}`,
    guideTab: "start",
    licenseText: "",
    appVersion: "0.4.1",
    githubReleasesUrl: "https://github.com/KakaWan/POE2_KaKaFilter/releases",
    updateDownloadPresets: [],
    resolvedUpdateDir: "",
    appUpdate: {
      current_version: "0.4.1",
      release: null,
      download: { status: "idle", filename: "", dest_dir: "", dest_path: "", downloaded_bytes: 0, total_bytes: 0, percent: 0, error: "" },
    },
    checkingAppUpdate: false,
    pickingUpdateDir: false,
    updatePollTimer: null,
    updating: false,
    serverStopped: false,
  };

  const $ = (id) => document.getElementById(id);

  function t(key, vars = {}) {
    const dict = window.KAKA_I18N[state.lang] || window.KAKA_I18N.zh;
    let val = dict[key] !== undefined ? dict[key] : key;
    if (typeof val === "string") {
      Object.entries(vars).forEach(([k, v]) => {
        val = val.replaceAll(`{${k}}`, String(v));
      });
    }
    return val;
  }

  function showToast(msg, type = "success", durationMs = 5500, prominent = false) {
    const el = document.createElement("div");
    el.className = `toast toast-${type}${prominent ? " toast-prominent" : ""}`;
    el.textContent = msg;
    $("toastContainer").appendChild(el);

    let timer = null;
    const dismiss = () => {
      if (el.dataset.dismissed) return;
      el.dataset.dismissed = "1";
      el.classList.add("toast-leaving");
      setTimeout(() => el.remove(), 280);
    };
    const schedule = (ms) => {
      if (timer) clearTimeout(timer);
      timer = setTimeout(dismiss, ms);
    };
    el.addEventListener("click", dismiss);
    el.addEventListener("mouseenter", () => { if (timer) clearTimeout(timer); });
    el.addEventListener("mouseleave", () => schedule(2000));
    schedule(durationMs);
  }

  function isCustomRule(rule) {
    return Boolean(rule && (String(rule.id || "").startsWith("rule_custom_") || rule.is_custom));
  }

  function isPinnedLastRule(rule) {
    return Boolean(rule && String(rule.id || "") === "rule_0230");
  }

  function openConfirmDialog(title, body, okLabel, onConfirm, extraOption = null) {
    $("confirmModalTitle").textContent = title;
    $("confirmModalBody").textContent = body;
    $("confirmModalOk").textContent = okLabel || t("btnConfirm");
    const optWrap = $("confirmModalOptWrap");
    const optChk = $("confirmModalOptChk");
    const optLbl = $("confirmModalOptLabel");
    if (optWrap && optChk && optLbl) {
      if (extraOption && extraOption.label) {
        optChk.checked = Boolean(extraOption.checked);
        optLbl.textContent = extraOption.label;
        optWrap.classList.remove("hidden");
      } else {
        optChk.checked = false;
        optLbl.textContent = "";
        optWrap.classList.add("hidden");
      }
    }
    state.confirmCallback = onConfirm;
    $("confirmModal").classList.remove("hidden");
  }

  function closeConfirmDialog() {
    state.confirmCallback = null;
    const optWrap = $("confirmModalOptWrap");
    if (optWrap) optWrap.classList.add("hidden");
    $("confirmModal").classList.add("hidden");
  }

  function escapeHtml(str) {
    return String(str ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  /* ---- Debounced Silent Auto-Save & Immediate Flush ---- */
  function saveConfigNow() {
    if (!state.config || state.serverStopped) return Promise.resolve();
    if (state.autoSaveTimer) {
      clearTimeout(state.autoSaveTimer);
      state.autoSaveTimer = null;
    }
    return apiRequest("/api/config", {
      method: "POST",
      body: JSON.stringify(state.config),
    }).catch(() => {});
  }

  function scheduleAutoSave() {
    if (!state.config || state.serverStopped) return;
    if (state.autoSaveTimer) clearTimeout(state.autoSaveTimer);
    state.autoSaveTimer = setTimeout(() => {
      state.autoSaveTimer = null;
      if (state.serverStopped) return;
      apiRequest("/api/config", {
        method: "POST",
        body: JSON.stringify(state.config),
      }).catch(() => {});
    }, 500);
  }

  /* ---- Modular Interaction Lock (Updating Browse-Only & Server-Stopped Read-Only) ---- */
  function isEditLocked() {
    return Boolean(
      state.serverStopped ||
        state.updating ||
        (window.KaKaInteractionLock && window.KaKaInteractionLock.isLocked())
    );
  }

  function closeEditingModals() {
    closeConfirmDialog();
    closeRuleModal();
    closeRuleRowMenu();
    closeMoveRuleModal();
    closeMinimapModal();
    closeUpdateConfirmModal();
    closeNewStageModal();
    if ($("tierEditorModal")) $("tierEditorModal").classList.add("hidden");
    if ($("ruleSectionsModal")) $("ruleSectionsModal").classList.add("hidden");
    if (window.KaKaSelect) window.KaKaSelect.close();
  }

  function flushActiveInputBeforeAction() {
    const active = document.activeElement;
    if (active && typeof active.blur === "function" && active !== document.body) {
      active.blur();
    }
    if (state.autoSaveTimer) {
      clearTimeout(state.autoSaveTimer);
      state.autoSaveTimer = null;
    }
  }

  function enterReadOnlyMode() {
    if (state.serverStopped) return;
    state.serverStopped = true;
    if (state.autoSaveTimer) {
      clearTimeout(state.autoSaveTimer);
      state.autoSaveTimer = null;
    }
    if (state.cooldownTimer) {
      clearInterval(state.cooldownTimer);
      state.cooldownTimer = null;
    }
    if (state.heartbeatTimer) {
      clearInterval(state.heartbeatTimer);
      state.heartbeatTimer = null;
    }
    if (state.updatePollTimer) {
      clearInterval(state.updatePollTimer);
      state.updatePollTimer = null;
    }
    closeEditingModals();
    if ($("folderPickerOverlay")) $("folderPickerOverlay").classList.add("hidden");
    $("previewModal").classList.add("hidden");
    document.querySelector(".app-shell").classList.add("server-stopped");
    const stopBtn = $("btnStopServer");
    if (stopBtn) {
      stopBtn.classList.remove("is-running");
      stopBtn.classList.add("is-stopped");
    }
    $("stoppedBanner").classList.remove("hidden");
    if (window.KaKaInteractionLock) {
      window.KaKaInteractionLock.acquire("server_stopped");
    } else {
      applyReadOnlyLock();
    }
  }

  function applyReadOnlyLock(scopeRoot = document) {
    if (window.KaKaInteractionLock) {
      window.KaKaInteractionLock.apply(scopeRoot);
    }
  }

  /* ---- Color Helpers ---- */
  function rgbStrToHex(str, fallback = "#ffffff") {
    if (!str) return fallback;
    const nums = String(str).trim().split(/\s+/).map(Number);
    if (nums.length < 3 || nums.some((n) => Number.isNaN(n))) return fallback;
    const clamp = (n) => Math.max(0, Math.min(255, Math.round(n)));
    return (
      "#" +
      [clamp(nums[0]), clamp(nums[1]), clamp(nums[2])]
        .map((n) => n.toString(16).padStart(2, "0"))
        .join("")
    );
  }

  function rgbStrAlpha(str, fallback = 255) {
    if (!str) return fallback;
    const nums = String(str).trim().split(/\s+/).map(Number);
    if (nums.length >= 4 && !Number.isNaN(nums[3])) {
      return Math.max(0, Math.min(255, Math.round(nums[3])));
    }
    return fallback;
  }

  function hexToRgbStr(hex, alpha = null) {
    const clean = (hex || "#ffffff").replace("#", "");
    const r = parseInt(clean.slice(0, 2), 16) || 0;
    const g = parseInt(clean.slice(2, 4), 16) || 0;
    const b = parseInt(clean.slice(4, 6), 16) || 0;
    return alpha === null ? `${r} ${g} ${b}` : `${r} ${g} ${b} ${alpha}`;
  }

  function poeColorToCss(str, fallback = "rgba(18,18,22,0.9)") {
    if (!str) return fallback;
    const nums = String(str).trim().split(/\s+/).map(Number);
    if (nums.length < 3 || nums.some((n) => Number.isNaN(n))) return fallback;
    const a = nums.length >= 4 ? (nums[3] / 255).toFixed(2) : "1";
    return `rgba(${nums[0]}, ${nums[1]}, ${nums[2]}, ${a})`;
  }

  function clampFontSize(val, fallback = 36) {
    if (val === "" || val === null || val === undefined) return fallback;
    const n = Number(val);
    if (Number.isNaN(n)) return fallback;
    return Math.max(0, Math.min(100, Math.round(n)));
  }

  function renderDropStyle(obj, scale = 0.43) {
    const tc = poeColorToCss(obj.text_color, "#eceae4");
    const bc = poeColorToCss(obj.border_color, "#666");
    const bg = poeColorToCss(obj.background_color, "rgba(18,18,22,0.92)");
    const rawFs = clampFontSize(obj.font_size, 36);
    const fs = Math.max(11, Math.min(26, Math.round((rawFs || 36) * scale)));
    return `color:${tc};border-color:${bc};background:${bg};font-size:${fs}px;`;
  }

  function buildSwatchPickerHtml(swatches, currentStr, dataAttr, fieldName, includeAlpha = false) {
    const curHex = rgbStrToHex(currentStr, "#ffffff").toLowerCase();
    const alpha = includeAlpha ? rgbStrAlpha(currentStr, 255) : null;
    const chips = swatches
      .map((sw) => {
        const swLabel = state.lang === "en" ? sw.name_en || sw.name : sw.name;
        return `<button type="button" class="swatch-btn ${curHex === sw.hex ? "active" : ""}" style="background:${
          sw.hex
        };" title="${escapeHtml(swLabel)}" ${dataAttr}="${fieldName}" data-swatch-rgb="${sw.rgb}"></button>`;
      })
      .join("");
    const alphaHtml = includeAlpha
      ? `<input type="range" min="0" max="255" style="width:54px;" data-tier-alpha="${fieldName}" value="${alpha}" title="Alpha ${alpha}" />`
      : "";
    return `
      <div class="color-swatches" title="${escapeHtml(t("tipColorControl"))}">
        ${chips}
        <input type="color" class="color-wheel" data-wheel-field="${fieldName}" value="${curHex}" title="${escapeHtml(t("tipColorControl"))}" />
        ${alphaHtml}
      </div>`;
  }

  function playSound(filename) {
    if (!filename) return;
    const player = $("soundPlayer");
    player.src = `/sounds/${encodeURIComponent(filename)}`;
    player.currentTime = 0;
    player.play().catch(() => {});
  }

  /* ---- API Helper ---- */
  async function apiRequest(url, options = {}) {
    let res;
    try {
      res = await fetch(url, {
        headers: { "Content-Type": "application/json" },
        ...options,
      });
    } catch (netErr) {
      // Network failure to localhost indicates the local server has stopped
      enterReadOnlyMode();
      throw netErr;
    }
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const err = new Error(data.error || `HTTP ${res.status}`);
      err.status = res.status;
      err.data = data;
      throw err;
    }
    return data;
  }

  /* ---- Price & Tier Calculation ---- */
  function getAvailableUnits() {
    const avail = (state.dropdowns && state.dropdowns.available_price_units) || ["e", "c", "d"];
    return avail.length ? avail : ["d"];
  }

  function toExalted(value, unit) {
    const u = String(unit || "e").toLowerCase();
    if (u === "d") return Number(value) * ((state.prices && state.prices.divine_to_exalted) || 500);
    if (u === "c") return Number(value) * ((state.prices && state.prices.chaos_to_exalted) || 30);
    return Number(value);
  }

  function getSortedTiers() {
    const tiers = (state.config && state.config.price_tiers) || [];
    return [...tiers].sort((a, b) => toExalted(b.min_value, b.unit) - toExalted(a.min_value, a.unit));
  }

  function getSortedUniqueTiers() {
    const tiers =
      (state.config && Array.isArray(state.config.unique_tiers) && state.config.unique_tiers.length
        ? state.config.unique_tiers
        : state.config && state.config.price_tiers) || [];
    return [...tiers].sort((a, b) => toExalted(b.min_value, b.unit) - toExalted(a.min_value, a.unit));
  }

  function resolveTierFromList(item, sorted) {
    if (!sorted.length) return null;
    if (item.price_e == null && item.price_c == null && item.price_d == null) return null;
    const effE =
      item.price_e != null
        ? Number(item.price_e)
        : item.price_d != null
        ? toExalted(item.price_d, "d")
        : toExalted(item.price_c, "c");

    for (const tier of sorted) {
      if (effE < toExalted(tier.min_value, tier.unit)) continue;
      if (tier.max_value != null && String(tier.max_value).trim() !== "") {
        const maxNum = Number(tier.max_value);
        if (!Number.isNaN(maxNum) && maxNum > 0 && effE >= toExalted(maxNum, tier.max_unit || tier.unit)) {
          continue;
        }
      }
      return tier;
    }
    return sorted[sorted.length - 1];
  }

  function resolveItemTier(item) {
    return resolveTierFromList(item, getSortedTiers());
  }

  function resolveUniquePriceTier(item) {
    return resolveTierFromList(item, getSortedUniqueTiers());
  }

  function formatUnitLabel(u) {
    if (u === "d") return t("unitD");
    if (u === "c") return t("unitC");
    return t("unitE");
  }

  function buildUnitOptionsHtml(selectedUnit) {
    const units = getAvailableUnits();
    const eff = units.includes(selectedUnit) ? selectedUnit : units[0];
    return units
      .map((u) => `<option value="${u}" ${u === eff ? "selected" : ""}>${escapeHtml(formatUnitLabel(u))}</option>`)
      .join("");
  }

  const AUDIO_EXT_ORDER = [".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac", ".wma"];
  const GENERIC_TIER_SOUND_STEMS = new Set([
    "有价值物品",
    "高价值物品",
    "超高价值物品",
    "有掉落哦",
    "有你想要的东西",
    "请更新过滤器",
  ]);
  const ITEM_LEVEL_SUFFIX_RE = /\s*[\(（][^\)）]+[\)）]\s*$/;

  function normalizeSoundName(raw) {
    const cleaned = String(raw || "").replace(/\\/g, "/").trim();
    return cleaned.includes("/") ? cleaned.slice(cleaned.lastIndexOf("/") + 1).trim() : cleaned;
  }

  function getSoundIndex() {
    const files = state.soundFiles || [];
    const cache = state.soundIndexCache;
    if (cache.filesRef === files && cache.stemBest) {
      return cache;
    }
    const exactSet = new Set(files);
    const stemBest = new Map();
    const sortedFiles = [...files].sort();
    for (const ext of AUDIO_EXT_ORDER) {
      for (const avail of sortedFiles) {
        const aDot = avail.lastIndexOf(".");
        if (aDot <= 0) continue;
        if (avail.slice(aDot).toLowerCase() === ext) {
          const st = avail.slice(0, aDot).toLowerCase();
          if (!stemBest.has(st)) stemBest.set(st, avail);
        }
      }
    }
    for (const avail of sortedFiles) {
      const aDot = avail.lastIndexOf(".");
      if (aDot > 0) {
        const st = avail.slice(0, aDot).toLowerCase();
        if (!stemBest.has(st)) stemBest.set(st, avail);
      }
    }
    const subEntries = [];
    for (const [stemLower, fname] of stemBest.entries()) {
      const origStem = fname.slice(0, fname.lastIndexOf("."));
      if (origStem.length < 3 || GENERIC_TIER_SOUND_STEMS.has(origStem)) continue;
      subEntries.push({ stemLower, origLen: origStem.length, fname });
    }
    subEntries.sort((a, b) => b.origLen - a.origLen);
    cache.filesRef = files;
    cache.exactSet = exactSet;
    cache.stemBest = stemBest;
    cache.subEntries = subEntries;
    return cache;
  }

  function matchExactSoundByStem(targetName) {
    const cleaned = normalizeSoundName(targetName);
    if (!cleaned) return "";
    const idx = getSoundIndex();
    if (!idx.exactSet.size) return "";
    if (idx.exactSet.has(cleaned)) return cleaned;
    const dot = cleaned.lastIndexOf(".");
    const stem = (dot > 0 ? cleaned.slice(0, dot) : cleaned).toLowerCase();
    return stem ? idx.stemBest.get(stem) || "" : "";
  }

  function matchSoundForItemName(itemName, allowSubstring = false) {
    const name = String(itemName || "").trim();
    const idx = getSoundIndex();
    if (!name || !idx.exactSet.size) return "";
    const exact = matchExactSoundByStem(name);
    if (exact) return exact;
    const stripped = name.replace(ITEM_LEVEL_SUFFIX_RE, "").trim();
    if (stripped && stripped !== name) {
      const exactStripped = matchExactSoundByStem(stripped);
      if (exactStripped) return exactStripped;
    }
    if (!allowSubstring) return "";
    const targetLower = (stripped || name).toLowerCase();
    const entries = idx.subEntries;
    for (let i = 0; i < entries.length; i++) {
      if (targetLower.endsWith(entries[i].stemLower)) {
        return entries[i].fname;
      }
    }
    return "";
  }

  function buildBaseSoundMap() {
    const soundMap = { ...(state.knownItemSounds || {}) };
    for (const r of (state.config && state.config.rules) || []) {
      const sf = normalizeSoundName(r.sound_file || "");
      if (!sf) continue;
      const bts = r.base_types || [];
      if (bts.length === 1) {
        soundMap[bts[0]] = sf;
      } else {
        for (const bt of bts) {
          if (!soundMap[bt]) soundMap[bt] = sf;
        }
      }
    }
    return soundMap;
  }

  function resolveEffectiveMarketTier(item, ov, sortedTiers) {
    const autoTier = resolveItemTier(item) || sortedTiers[sortedTiers.length - 1] || null;
    if (ov && ov.mode === "stage_select") {
      const floorTid = ov.min_tier_id || ov.tier_id || "";
      if (floorTid) {
        const floorTier = sortedTiers.find((tr) => tr.id === floorTid);
        if (floorTier && autoTier) {
          const autoIdx = sortedTiers.findIndex((tr) => tr.id === autoTier.id);
          const floorIdx = sortedTiers.findIndex((tr) => tr.id === floorTier.id);
          return floorIdx >= 0 && (autoIdx < 0 || floorIdx < autoIdx) ? floorTier : autoTier;
        }
        if (floorTier) return floorTier;
      }
      return autoTier;
    }
    if (ov && (ov.mode === "fixed_show" || ov.mode === "pin_tier") && ov.tier_id) {
      const pinned = sortedTiers.find((tr) => tr.id === ov.tier_id);
      if (pinned) return pinned;
    }
    return autoTier;
  }

  function buildBaseSoundPatterns() {
    const patterns = [];
    for (const r of state.config.rules || []) {
      if (r.base_type_exact) continue;
      const sf = normalizeSoundName(r.sound_file || "");
      if (!sf) continue;
      const classes = (r.classes || []).map((c) => String(c || "").trim().toLowerCase()).filter(Boolean);
      for (const bt of r.base_types || []) {
        if (typeof bt === "string" && (bt.endsWith(" ") || bt.startsWith(" "))) {
          patterns.push({ pat: bt, classes, sf });
        }
      }
    }
    return patterns;
  }

  const RUNE_UNIQUE_BASETYPES = new Set([
    "Serle's Triumph",
    "Cadigan's Epiphany",
    "Astrid's Creativity",
    "Emergent Vigour",
    "Emergent Possibility",
    "Emergent Protection",
    "Emergent Instinct",
    "Uhtred's Sidereus",
    "Kolr's Hunt",
    "Vorana's Carnage",
    "Thrud's Might",
    "Medved's Tending",
    "Katla's Gloom",
    "Aldur's Legacy",
    "Passion of Aldur",
    "Breath of Aldur",
    "Ire of Aldur",
    "Betrayal of Aldur",
  ]);

  function inferVoiceCategory(item) {
    const eng = String((item && item.engname) || "").trim();
    const low = eng.toLowerCase();
    const cat = String((item && item.category) || "").trim();

    if (low.includes("catalyst")) return "催化剂";
    if (low.includes("wombgift")) return "孕育赠礼";
    if (low === "verisium") return "通货仓库";
    if (low.includes("verisium") || low.includes("alloy")) return "合金通货";
    if (low.includes("starlit ore")) return "星辉矿石";
    if (low.includes("crest of the")) return "先驱徽记";
    if (low.startsWith("thaumaturgic flux")) return "秘术溶剂";
    if (low.endsWith(" flux")) return "溶剂";
    if (low.includes("liquid ")) return "液化情感";
    if (low.includes("essence")) return "精华";
    if (low.startsWith("omen of ") || low.includes("'s saga")) return "预兆";
    if (low.includes("soul core")) return "灵核";
    if (low.includes("thesis")) return "圣典";
    if ((low.includes("idol") && eng !== "Idol of Estazunti") || low.startsWith("carved ")) return "雕像";
    if (low.includes("gaze")) return "凝视";
    if (low.includes("raven-touched")) return "渡鸦之触";
    if (low.includes("rune") || RUNE_UNIQUE_BASETYPES.has(eng) || cat === "符文") return "符文";
    if (eng === "Sacred Bloom") return "灵核";
    if (
      [
        "Simulacrum",
        "Simulacrum Splinter",
        "Breachstone",
        "Breach Splinter",
        "Breachlord Sac",
        "Kulemak's Invitation",
        "Raven's Reflection",
        "Shattered Triskelion",
        "The Triskelion Reforged",
        "Sevira's First Signet",
        "Sevira's Second Signet",
        "Sevira's Third Signet",
        "Petition Splinter",
        "An Audience with the King",
        "Call of the Shadows",
        "Head of the King",
        "Expedition Logbook",
      ].includes(eng)
    ) {
      return "地图碎片";
    }
    if (cat === "宝石" || cat === "血脉辅助宝石") return "血脉辅助宝石";
    if (cat === "深渊" || cat === "深渊通货") return "深渊通货";
    if (cat === "征服者" || cat === "征服者通货") return "征服者通货";
    if (cat === "阿兹里神庙" || cat === "神庙通货") return "神庙通货";
    if (cat === "碎片" || cat === "地图碎片") return "地图碎片";
    if (cat === "未切割的宝石" || cat === "技能宝石") return "技能宝石";
    if (cat === "通货" || cat === "通货仓库") return "通货仓库";
    if (cat === "惊悸迷雾") return "液化情感";
    if (cat === "裂隙") return "催化剂";
    if (cat === "驱灵仪式") return "预兆";
    if (cat === "先祖秘藏") return "合金通货";
    return cat;
  }

  function inferItemClassForSound(item) {
    const vcat = inferVoiceCategory(item);
    const eng = String((item && item.engname) || "");
    if (vcat === "符文" || vcat === "灵核" || vcat === "雕像" || vcat === "圣典" || vcat === "凝视" || vcat === "渡鸦之触") {
      return "augment";
    }
    if (vcat === "预兆") return "omen";
    if (vcat === "血脉辅助宝石") return "support gems";
    if (eng.includes("Rune") || eng.includes("Soul Core") || (eng.includes("Idol") && eng !== "Idol of Estazunti")) return "augment";
    return "stackable currency";
  }

  function resolveTierVoiceLevel(tier, tIdx) {
    const valid = ["jackpot", "ultra", "high", "mid", "low"];
    const raw = String((tier && tier.voice_level) || "").trim().toLowerCase();
    if (valid.includes(raw)) return raw;
    const tid = String((tier && tier.id) || "");
    if (tid === "tier_d100" || tid === "tier_d30") return "jackpot";
    if (tid === "tier_d10") return "ultra";
    if (tid === "tier_d1") return "high";
    if (tid === "tier_c1") return "mid";
    if (tid === "tier_low") return "low";
    if (tIdx <= 1) return "jackpot";
    if (tIdx === 2) return "ultra";
    if (tIdx === 3) return "high";
    if (tIdx === 4) return "mid";
    return "low";
  }

  function pickHigherFamilySound(primarySound, candidateSound, catSounds) {
    if (!catSounds || !primarySound || !candidateSound) return primarySound || candidateSound || "";
    const rankByStem = {};
    ["low", "mid", "high", "ultra", "jackpot"].forEach((k, rank) => {
      const f = catSounds[k];
      if (f) {
        const stem = f.replace(/\.[^.]+$/, "").toLowerCase();
        rankByStem[stem] = Math.max(rankByStem[stem] ?? -1, rank);
      }
    });
    const pStem = primarySound.replace(/\.[^.]+$/, "").toLowerCase();
    const cStem = candidateSound.replace(/\.[^.]+$/, "").toLowerCase();
    if (pStem in rankByStem && cStem in rankByStem) {
      return rankByStem[cStem] > rankByStem[pStem] ? candidateSound : primarySound;
    }
    return primarySound;
  }

  function resolveMarketAutoSound(item, tier, baseSoundMap, tierRank, baseSoundPatterns) {
    if (!tier) return "";
    const tierMode = String(tier.sound_mode || "keep").toLowerCase();
    if (tierMode === "none") return "";
    if (tierMode === "custom") {
      return matchExactSoundByStem(tier.sound_file || "") || normalizeSoundName(tier.sound_file || "");
    }
    const tIdx = tierRank.get(tier.id) ?? 0;
    const voiceCat = inferVoiceCategory(item);
    const catSounds = (state.categoryDefaultSounds || {})[voiceCat];
    const voiceLevel = resolveTierVoiceLevel(tier, tIdx);
    const tierCatSound = catSounds
      ? catSounds[voiceLevel] || catSounds.jackpot || catSounds.ultra || catSounds.high || catSounds.mid || catSounds.low || ""
      : "";
    const isValueTieredCat = state.valueTieredVoiceCategories && state.valueTieredVoiceCategories.has(voiceCat);

    // 1. Direct Chinese item-name exact match first (preserves 神圣石/萃取石/神圣之花/破损三耀之火 etc.;
    // skips bare category name inside Track-A so high-priced 星辉矿石 gets 优质/高价/超级/极品星辉矿石)
    const direct = matchSoundForItemName(item.item_name || "", false);
    if (direct) {
      const lowStem = catSounds && catSounds.low ? catSounds.low.replace(/\.[^.]+$/, "").toLowerCase() : "";
      const dirStem = direct.replace(/\.[^.]+$/, "").toLowerCase();
      if (!(isValueTieredCat && lowStem && dirStem === lowStem)) {
        return direct;
      }
    }

    // 1B. Explicit curated single-item sound map (KNOWN_ITEM_SOUNDS) wins over generic Track-A category voice
    // (e.g. Liquid Verisium -> 卓越维金.mp3 instead of 合金.mp3).
    const knownHit = (state.knownItemSounds || {})[item.engname];
    if (knownHit) {
      return matchExactSoundByStem(knownHit) || normalizeSoundName(knownHit);
    }

    // 2. Track-A: Unified 5-tier live-price-driven category voice (极品/超级/高价/优质/基础)
    if (isValueTieredCat && tierCatSound) {
      return matchExactSoundByStem(tierCatSound) || tierCatSound;
    }

    // 3. Track-B: Non-value-tiered categories (baseSoundMap -> substring patterns -> family match -> category fallback)
    const bsmHit = baseSoundMap[item.engname];
    if (bsmHit) {
      return matchExactSoundByStem(bsmHit) || bsmHit;
    }
    const patterns = baseSoundPatterns || buildBaseSoundPatterns();
    const eng = String(item.engname || "");
    const itemCls = inferItemClassForSound(item);
    for (const p of patterns) {
      if (!eng.includes(p.pat)) continue;
      if (p.classes.length && itemCls && !p.classes.includes(itemCls)) continue;
      const chosen = pickHigherFamilySound(p.sf, tierCatSound, catSounds);
      return matchExactSoundByStem(chosen) || chosen;
    }
    const family = matchSoundForItemName(item.item_name || "", true);
    if (family) {
      const lowStem = catSounds && catSounds.low ? catSounds.low.replace(/\.[^.]+$/, "").toLowerCase() : "";
      const famStem = family.replace(/\.[^.]+$/, "").toLowerCase();
      if (!(catSounds && voiceLevel !== "low" && lowStem && famStem === lowStem && catSounds.mid !== catSounds.low)) {
        return family;
      }
    }
    if (tierCatSound) {
      return matchExactSoundByStem(tierCatSound) || tierCatSound;
    }
    // 4. Price-tier fallback sound ("" on tier_low)
    const tf = normalizeSoundName(tier.sound_file || "");
    return tf ? matchExactSoundByStem(tf) || tf : "";
  }

  function resolveMarketEffectiveSound(item, tier, ov, baseSoundMap, tierRank, baseSoundPatterns) {
    const autoSound = resolveMarketAutoSound(item, tier, baseSoundMap, tierRank, baseSoundPatterns);
    const ovSoundMode = String((ov && ov.sound_mode) || "auto").toLowerCase();
    if (ovSoundMode === "none") {
      return { selectValue: "__none__", effectiveFile: "", autoFile: autoSound, isCustom: true, isMuted: true };
    }
    if (ovSoundMode === "custom" && ov && ov.sound_file) {
      const resolved = matchExactSoundByStem(ov.sound_file) || normalizeSoundName(ov.sound_file);
      return { selectValue: resolved, effectiveFile: resolved, autoFile: autoSound, isCustom: true, isMuted: false };
    }
    return { selectValue: "__auto__", effectiveFile: autoSound, autoFile: autoSound, isCustom: false, isMuted: !autoSound };
  }

  function findStageDefaultRuleForBaseType(engname) {
    return (state.config.rules || []).find(
      (r) =>
        r.price_mode === "stage_default" &&
        (r.base_types || []).includes(engname) &&
        !(r.extra_conditions || []).length
    );
  }

  function resolveMarketEffectiveMinimap(tier, ov, engname = "") {
    if (ov && ov.minimap_override) {
      const sz = ov.minimap_size === null || ov.minimap_size === undefined ? "" : String(ov.minimap_size);
      return {
        size: sz,
        color: sz ? ov.minimap_color || "Yellow" : "",
        shape: sz ? ov.minimap_shape || "Star" : "",
        isCustom: true,
      };
    }
    // When an item is styled by a dedicated stage_default rule (e.g. 点金石 / 瓦尔宝珠 / 崇高石)
    // and not pinned to a different tier, display that rule's minimap icon accurately.
    const isPinnedMode = ov && (ov.mode === "fixed_show" || ov.mode === "pin_tier");
    const stageRule = !isPinnedMode && engname ? findStageDefaultRuleForBaseType(engname) : null;
    const src = stageRule || tier;
    const sz = src && src.minimap_size !== null && src.minimap_size !== undefined ? String(src.minimap_size) : "";
    return {
      size: sz,
      color: sz ? (src && src.minimap_color) || "Yellow" : "",
      shape: sz ? (src && src.minimap_shape) || "Star" : "",
      isCustom: false,
    };
  }

  function hasAnyMarketOverride(ov) {
    if (!ov) return false;
    const mode = String(ov.mode || "auto");
    if (mode === "fixed_hide" || mode === "fixed_show" || mode === "pin_tier" || mode === "stage_select") return true;
    if (ov.min_tier_id || ov.tier_id) return true;
    const sm = String(ov.sound_mode || "auto").toLowerCase();
    if (sm === "none" || (sm === "custom" && ov.sound_file)) return true;
    if (ov.minimap_override) return true;
    return false;
  }

  function cleanupMarketOverride(eng) {
    const map = state.config.item_overrides || {};
    const ov = map[eng];
    if (!ov) return;
    if (!hasAnyMarketOverride(ov)) {
      delete map[eng];
    }
  }

  function buildMarketSoundOptionsHtml(selectedVal, autoSoundFile) {
    const autoLabel = autoSoundFile
      ? t("marketSoundAutoFmt", { name: autoSoundFile })
      : t("marketSoundAutoMute");
    const opts = [
      `<option value="__auto__" ${selectedVal === "__auto__" ? "selected" : ""}>${escapeHtml(autoLabel)}</option>`,
      `<option value="__none__" ${selectedVal === "__none__" ? "selected" : ""}>${escapeHtml(t("marketSoundMute"))}</option>`,
    ];
    state.soundFiles.forEach((f) => {
      opts.push(`<option value="${escapeHtml(f)}" ${f === selectedVal ? "selected" : ""}>${escapeHtml(f)}</option>`);
    });
    if (selectedVal && selectedVal !== "__auto__" && selectedVal !== "__none__" && !state.soundFiles.includes(selectedVal)) {
      opts.push(`<option value="${escapeHtml(selectedVal)}" selected>${escapeHtml(selectedVal)}</option>`);
    }
    return opts.join("");
  }

  function buildSoundOptionsHtml(selectedFile) {
    const opts = [`<option value="">${escapeHtml(t("noSound"))}</option>`];
    state.soundFiles.forEach((f) => {
      opts.push(`<option value="${escapeHtml(f)}" ${f === selectedFile ? "selected" : ""}>${escapeHtml(f)}</option>`);
    });
    return opts.join("");
  }

  function buildLazyOptionHtml(value, label) {
    return `<option value="${escapeHtml(value)}" selected>${escapeHtml(label)}</option>`;
  }

  function hydrateLazySelectOptions(selectEl) {
    const kind = selectEl && selectEl.dataset && selectEl.dataset.lazyOptions;
    if (!kind) return;
    const curVal = selectEl.value;
    if (kind === "market-sound") {
      const autoFile = selectEl.dataset.autoSound || "";
      selectEl.innerHTML = buildMarketSoundOptionsHtml(curVal, autoFile);
      selectEl.value = curVal;
    } else if (kind === "rule-sound") {
      selectEl.innerHTML = buildSoundOptionsHtml(curVal);
      if (curVal && !state.soundFiles.includes(curVal)) {
        selectEl.insertAdjacentHTML("beforeend", `<option value="${escapeHtml(curVal)}" selected>${escapeHtml(curVal)}</option>`);
      }
      selectEl.value = curVal;
    } else if (kind === "play-effect") {
      const effects = (state.dropdowns && state.dropdowns.play_effects) || [""];
      selectEl.innerHTML = effects
        .map((p) => `<option value="${escapeHtml(p)}" ${curVal === p ? "selected" : ""}>${escapeHtml(formatPlayEffectLabel(p))}</option>`)
        .join("");
      selectEl.value = curVal;
    } else if (kind === "rule-preset") {
      const presetsDict = t("presets") || {};
      selectEl.innerHTML =
        `<option value="">${escapeHtml(t("lblCustomStyle"))}</option>` +
        Object.keys(THEME_PRESETS)
          .map((k) => `<option value="${k}" ${curVal === k ? "selected" : ""}>${escapeHtml(presetsDict[k] || k)}</option>`)
          .join("");
      selectEl.value = curVal;
    }
  }

  function syncTableStickyHeaderHeight() {
    document.querySelectorAll(".table-scrollbox").forEach((box) => {
      const thead = box.querySelector("table.data-table > thead");
      if (!thead) return;
      const h = Math.round(thead.getBoundingClientRect().height);
      if (h > 0) {
        box.style.setProperty("--thead-h", `${h}px`);
      }
    });
  }

  function formatMinimapSizeLabel(val) {
    const map = t("minimapSizes") || {};
    const key = val === null || val === undefined ? "" : String(val);
    return map[key] !== undefined ? map[key] : key || t("noIcon");
  }

  function formatMinimapColorLabel(val) {
    if (!val) return "-";
    const map = t("poeColors") || {};
    return map[val] || val;
  }

  function formatMinimapShapeLabel(val) {
    if (!val) return "-";
    const map = t("minimapShapes") || {};
    return map[val] || val;
  }

  function formatPlayEffectLabel(val) {
    if (!val) return t("noBeam");
    const parts = String(val).trim().split(/\s+/);
    const colorKey = parts[0] || "";
    const isTemp = parts.slice(1).some((p) => p.toLowerCase() === "temp");
    const colorText = formatMinimapColorLabel(colorKey);
    const suffix = isTemp ? t("beamTemp") : t("beamPermanent");
    return `${colorText} (${suffix})`;
  }

  function renderMinimapIconSvg(shape, color, size, pxOverride = null) {
    const szStr = size === null || size === undefined ? "" : String(size);
    if (!szStr) {
      const px = pxOverride || 16;
      return `<svg width="${px}" height="${px}" viewBox="0 0 24 24" aria-hidden="true">
        <circle cx="12" cy="12" r="8.5" fill="none" stroke="#64748b" stroke-width="1.6" stroke-dasharray="3 2.5"/>
        <line x1="6.5" y1="17.5" x2="17.5" y2="6.5" stroke="#64748b" stroke-width="1.6" stroke-linecap="round"/>
      </svg>`;
    }
    const px = pxOverride || (szStr === "0" ? 20 : szStr === "1" ? 16 : 13);
    const fill = POE_COLOR_HEX[color] || "#facc15";
    const stroke = color === "White" ? "#0f172a" : "rgba(0,0,0,0.68)";
    let body = "";
    switch (shape) {
      case "Star":
        body = `<polygon points="12,2 14.9,8.4 21.8,9.2 16.6,13.9 18,20.8 12,17.4 6,20.8 7.4,13.9 2.2,9.2 9.1,8.4" fill="${fill}" stroke="${stroke}" stroke-width="1.3" stroke-linejoin="round"/>`;
        break;
      case "Diamond":
        body = `<polygon points="12,2.2 21.2,12 12,21.8 2.8,12" fill="${fill}" stroke="${stroke}" stroke-width="1.3" stroke-linejoin="round"/>`;
        break;
      case "Circle":
        body = `<circle cx="12" cy="12" r="8.6" fill="${fill}" stroke="${stroke}" stroke-width="1.3"/>`;
        break;
      case "Square":
        body = `<rect x="4" y="4" width="16" height="16" rx="1.6" fill="${fill}" stroke="${stroke}" stroke-width="1.3"/>`;
        break;
      case "Triangle":
        body = `<polygon points="12,2.8 21.4,19.8 2.6,19.8" fill="${fill}" stroke="${stroke}" stroke-width="1.3" stroke-linejoin="round"/>`;
        break;
      case "Hexagon":
        body = `<polygon points="12,2.2 20.5,7.1 20.5,16.9 12,21.8 3.5,16.9 3.5,7.1" fill="${fill}" stroke="${stroke}" stroke-width="1.3" stroke-linejoin="round"/>`;
        break;
      case "Cross":
        body = `<polygon points="9,2.8 15,2.8 15,9 21.2,9 21.2,15 15,15 15,21.2 9,21.2 9,15 2.8,15 2.8,9 9,9" fill="${fill}" stroke="${stroke}" stroke-width="1.3" stroke-linejoin="round"/>`;
        break;
      case "Moon":
        body = `<path d="M15.8 3.2A9 9 0 1 0 20.8 17.5A7.2 7.2 0 1 1 15.8 3.2Z" fill="${fill}" stroke="${stroke}" stroke-width="1.3" stroke-linejoin="round"/>`;
        break;
      case "Raindrop":
        body = `<path d="M12 2.4C12 2.4 19.6 10.6 19.6 15A7.6 7.6 0 0 1 4.4 15C4.4 10.6 12 2.4 12 2.4Z" fill="${fill}" stroke="${stroke}" stroke-width="1.3" stroke-linejoin="round"/>`;
        break;
      case "Kite":
        body = `<polygon points="12,2 19.6,9.5 12,22 4.4,9.5" fill="${fill}" stroke="${stroke}" stroke-width="1.3" stroke-linejoin="round"/>`;
        break;
      case "Pentagon":
        body = `<polygon points="12,2.2 21.2,9 17.7,20.2 6.3,20.2 2.8,9" fill="${fill}" stroke="${stroke}" stroke-width="1.3" stroke-linejoin="round"/>`;
        break;
      case "UpsideDownHouse":
        body = `<polygon points="3.5,4 20.5,4 20.5,14.2 12,21.5 3.5,14.2" fill="${fill}" stroke="${stroke}" stroke-width="1.3" stroke-linejoin="round"/>`;
        break;
      default:
        body = `<circle cx="12" cy="12" r="8.2" fill="${fill}" stroke="${stroke}" stroke-width="1.3"/>`;
        break;
    }
    return `<svg width="${px}" height="${px}" viewBox="0 0 24 24" aria-hidden="true">${body}</svg>`;
  }

  function formatMinimapSummaryText(size, color, shape) {
    const sz = size === null || size === undefined ? "" : String(size);
    if (!sz) return t("minimapNoneText");
    return `${formatMinimapSizeLabel(sz)} · ${formatMinimapColorLabel(color || "Yellow")} · ${formatMinimapShapeLabel(shape || "Star")}`;
  }

  function formatItemPricePair(item, unit) {
    if (item.price_e == null && item.price_c == null && item.price_d == null) {
      return { primary: t("statusNoData"), secondary: "" };
    }
    const fmtE = item.price_e != null ? `${Number(item.price_e).toFixed(item.price_e >= 10 ? 1 : 2)} E` : "-";
    const fmtC = item.price_c != null ? `${Number(item.price_c).toFixed(item.price_c >= 10 ? 1 : 2)} C` : "-";
    const fmtD = item.price_d != null ? `${Number(item.price_d).toFixed(item.price_d >= 1 ? 2 : 4)} D` : "-";
    if (unit === "d") return { primary: fmtD, secondary: item.price_c != null ? `${fmtC} / ${fmtE}` : fmtE };
    if (unit === "c") return { primary: fmtC, secondary: item.price_d != null ? `${fmtD} / ${fmtE}` : fmtE };
    return { primary: fmtE, secondary: item.price_c != null ? `${fmtC} / ${fmtD}` : fmtD };
  }

  function formatTierRangeLabel(tier) {
    const minStr = `${tier.min_value}${String(tier.unit || "e").toUpperCase()}`;
    if (tier.max_value != null && String(tier.max_value).trim() !== "") {
      return `${minStr} ~ ${tier.max_value}${String(tier.max_unit || tier.unit || "e").toUpperCase()}`;
    }
    return `>= ${minStr}`;
  }

  function formatTierPreviewText(tier) {
    const nm = state.lang === "en" ? tier.name_en || tier.name_zh : tier.name_zh || tier.name_en;
    const rng = formatTierRangeLabel(tier);
    if (/[<>~]|>=|<=/.test(nm)) return nm;
    return `${nm} (${rng})`;
  }

  /* ---- Interactive Column Drag-Resizing for All Data Tables ---- */
  function initColumnResizers() {
    document.querySelectorAll("table.resizable-table").forEach((table) => {
      const headers = table.querySelectorAll("thead th");
      headers.forEach((th, idx) => {
        if (idx === headers.length - 1 || th.querySelector(".col-resizer")) return;
        const handle = document.createElement("span");
        handle.className = "col-resizer";
        handle.title = state.lang === "en" ? "Drag to resize column" : "左右拖拽调整列宽";
        th.appendChild(handle);

        handle.addEventListener("mousedown", (e) => {
          e.preventDefault();
          const startX = e.clientX;
          const startW = th.getBoundingClientRect().width;
          handle.classList.add("resizing");
          document.body.style.cursor = "col-resize";

          const onMove = (mv) => {
            const newW = Math.max(68, Math.round(startW + (mv.clientX - startX)));
            th.style.width = `${newW}px`;
            if (window.KaKaUI) window.KaKaUI.syncAutoTextareas(table);
          };
          const onUp = () => {
            handle.classList.remove("resizing");
            document.body.style.cursor = "";
            document.removeEventListener("mousemove", onMove);
            document.removeEventListener("mouseup", onUp);
            if (window.KaKaUI) window.KaKaUI.syncAutoTextareas(table);
          };
          document.addEventListener("mousemove", onMove);
          document.addEventListener("mouseup", onUp);
        });
      });
    });
  }
  function applyStaticI18n() {
    document.documentElement.lang = state.lang === "en" ? "en" : "zh-CN";
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      el.textContent = t(el.dataset.i18n);
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      el.placeholder = t(el.dataset.i18nPlaceholder);
    });
    document.querySelectorAll("[data-i18n-title]").forEach((el) => {
      el.title = t(el.dataset.i18nTitle);
    });
    // Sync explicit [ 中文 | EN ] active button highlight
    document.querySelectorAll(".lang-opt").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.lang === state.lang);
    });
    initColumnResizers();
  }

  function renderHeader() {
    // Season dropdown (positioned left of Price Unit)
    const ds = (state.config.data_sources = state.config.data_sources || {});
    const curLeague = ds.intl_league || "auto";
    const leagues = (state.dropdowns && state.dropdowns.available_leagues) || ["Conquerors of Wraeclast", "Standard"];
    const lgOpts = [`<option value="auto" ${curLeague === "auto" ? "selected" : ""}>${escapeHtml(t("leagueAuto"))}</option>`];
    leagues.forEach((lg) => {
      lgOpts.push(`<option value="${escapeHtml(lg)}" ${curLeague === lg ? "selected" : ""}>${escapeHtml(lg)}</option>`);
    });
    if (curLeague !== "auto" && !leagues.includes(curLeague)) {
      lgOpts.push(`<option value="${escapeHtml(curLeague)}" selected>${escapeHtml(curLeague)}</option>`);
    }
    $("globalLeagueSelect").innerHTML = lgOpts.join("");

    // Price unit dropdown (default to Divine "d")
    const unitSel = $("globalUnitSelect");
    const avail = getAvailableUnits();
    const fallbackUnit = avail.includes("d") ? "d" : avail[0];
    const curUnit = avail.includes(state.config.display_unit) ? state.config.display_unit : fallbackUnit;
    state.config.display_unit = curUnit;
    unitSel.innerHTML = buildUnitOptionsHtml(curUnit);
    unitSel.disabled = avail.length <= 1;

    if (state.prices && state.prices.divine_to_exalted) {
      const d = state.prices.divine_to_exalted;
      const c = state.prices.chaos_to_exalted;
      $("headerRatePill").innerHTML = c
        ? `1D = <strong>${d}E</strong> · 1C = <strong>${c}E</strong>`
        : `1D = <strong>${d}E</strong>`;
      $("workbenchMeta").textContent = t("workbenchUpdatedFmt", { time: state.prices.fetched_at_iso || "-" });
    } else {
      $("headerRatePill").textContent = t("workbenchNoData");
      $("workbenchMeta").textContent = t("workbenchNoData");
    }

    $("countMarket").textContent = String((state.prices && state.prices.items ? state.prices.items.length : 0));
    const td = (state.prices && state.prices.tablets) || {};
    $("countTablets").textContent = String(
      (td.whole_tablets ? td.whole_tablets.length : 0) +
        (td.unique_bases ? td.unique_bases.length : 0) +
        (td.affixes ? td.affixes.length : 0)
    );
    if ($("countUniques")) {
      $("countUniques").textContent = String(countDistinctUniques(getUniqueItemsList()));
    }
    $("countRules").textContent = String((state.config.rules || []).length);

    updateCooldownButton();
  }

  function countDistinctUniques(list) {
    const names = new Set();
    let fallback = 0;
    (list || []).forEach((entry) => {
      const us = entry && Array.isArray(entry.uniques) ? entry.uniques : [];
      if (us.length) {
        us.forEach((u) => {
          const k = String((u && (u.u_en || u.u_zh)) || "").trim();
          if (k) names.add(k);
        });
      } else {
        fallback += 1;
      }
    });
    return names.size + fallback;
  }

  function switchMainTab(tab) {
    const nextTab = tab === "settings" ? "settings" : "workbench";
    state.activeTab = nextTab;
    document.querySelectorAll(".tab-panel").forEach((p) => {
      p.classList.toggle("active", p.id === `panel-${nextTab}`);
    });
    const settingsBtn = $("btnToggleSettings");
    if (settingsBtn) {
      settingsBtn.classList.toggle("active", nextTab === "settings");
    }
    if (nextTab === "workbench") {
      syncTableStickyHeaderHeight();
    }
    if (state.dockCtrl) requestAnimationFrame(() => state.dockCtrl.syncPosition());
  }

  function updateCooldownButton() {
    const btn = $("btnUpdatePrices");
    const lbl = $("btnUpdatePricesText");
    const refreshBtns = document.querySelectorAll(".js-refresh-prices");
    const setRefreshLabel = (text) => {
      refreshBtns.forEach((b) => {
        const span = b.querySelector(".js-refresh-prices-text");
        if (span) span.textContent = text;
        else b.textContent = text;
      });
    };

    if (state.serverStopped) {
      if (btn) {
        btn.disabled = true;
        btn.classList.remove("is-expanded");
      }
      refreshBtns.forEach((b) => {
        b.disabled = true;
        b.classList.remove("is-expanded");
      });
      return;
    }
    if (state.updating) {
      if (btn) {
        btn.disabled = true;
        btn.classList.add("is-expanded");
      }
      if (lbl) lbl.textContent = t("btnUpdating");
      refreshBtns.forEach((b) => {
        b.disabled = true;
        b.classList.remove("is-expanded");
      });
      setRefreshLabel(t("btnRefreshing"));
      return;
    }
    const rem = Math.ceil(state.rateLimit.remaining_seconds || 0);
    if (rem > 0) {
      if (btn) {
        btn.disabled = true;
        btn.classList.add("is-expanded");
      }
      if (lbl) lbl.textContent = t("btnUpdateCooldown", { s: rem });
      refreshBtns.forEach((b) => {
        b.disabled = true;
        b.classList.remove("is-expanded");
      });
      setRefreshLabel(t("btnUpdateCooldown", { s: rem }));
    } else {
      if (btn) {
        btn.disabled = false;
        btn.classList.remove("is-expanded");
      }
      if (lbl) lbl.textContent = t("btnUpdatePrices");
      refreshBtns.forEach((b) => {
        b.disabled = false;
        b.classList.remove("is-expanded");
      });
      setRefreshLabel(t("btnRefreshPrices"));
    }
  }

  function startCooldownTicker() {
    if (state.cooldownTimer) clearInterval(state.cooldownTimer);
    state.cooldownTimer = setInterval(() => {
      if ((state.rateLimit.remaining_seconds || 0) > 0) {
        state.rateLimit.remaining_seconds = Math.max(0, state.rateLimit.remaining_seconds - 1);
        updateCooldownButton();
      }
    }, 1000);
  }

  /* ---- SUBVIEW 1A: Market Prices ---- */
  function populateMarketFilters() {
    const cats = (state.prices && state.prices.categories) || [];
    const catSel = $("marketCategoryFilter");
    const curCat = catSel.value;
    catSel.innerHTML =
      `<option value="">${escapeHtml(t("allCategories"))}</option>` +
      cats.map((c) => `<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`).join("");
    if (cats.includes(curCat)) catSel.value = curCat;

    const tierSel = $("marketTierFilter");
    const curTier = tierSel.value;
    tierSel.innerHTML =
      `<option value="">${escapeHtml(t("allTiers"))}</option>` +
      getSortedTiers()
        .map((tr) => `<option value="${tr.id}">${escapeHtml(state.lang === "en" ? tr.name_en || tr.name_zh : tr.name_zh)}</option>`)
        .join("");
    if (curTier) tierSel.value = curTier;

    const ovSel = $("marketOverrideFilter");
    const curOv = ovSel.value;
    ovSel.innerHTML = `
      <option value="">${escapeHtml(t("allOverrides"))}</option>
      <option value="auto_cutoff">${escapeHtml(t("onlyAutoCutoff"))}</option>
      <option value="default_stage">${escapeHtml(t("onlyDefaultStage"))}</option>
      <option value="manual_stage">${escapeHtml(t("onlyManualStage"))}</option>
      <option value="has_hidden">${escapeHtml(t("onlyHasHidden"))}</option>
      <option value="all_shown">${escapeHtml(t("onlyAllShown"))}</option>
      <option value="has_floor">${escapeHtml(t("onlyHasFloor"))}</option>
      <option value="custom_media">${escapeHtml(t("onlyCustomMedia"))}</option>
    `;
    if (curOv) ovSel.value = curOv;
  }

  function buildShortUnitOptionsHtml(selectedUnit) {
    const cur = String(selectedUnit || "e").toLowerCase();
    const avail = getAvailableUnits();
    const labels = { e: "E", c: "C", d: "D" };
    return avail
      .map((u) => `<option value="${u}" ${u === cur ? "selected" : ""}>${labels[u] || u.toUpperCase()}</option>`)
      .join("");
  }

  function isStrictPriceStage(stageObj) {
    return Boolean(stageObj && (stageObj.strict_price_currency || stageObj.id === "price_only"));
  }

  function getStageEffectiveCutoff(stageObj) {
    const rawDefVal = Math.max(0, Number((stageObj && stageObj.min_price) || 0));
    const active = Boolean(stageObj && stageObj.hide_below_min !== false && rawDefVal > 0);
    const minPrice = active ? rawDefVal : 0;
    const unit = String((stageObj && stageObj.min_price_unit) || "e").toLowerCase();
    const cutoffE = minPrice > 0 ? toExalted(minPrice, unit) : 0;
    return {
      minPrice,
      unit,
      cutoffE,
      label: minPrice > 0 ? `${minPrice}${unit.toUpperCase()}` : t("cutoffShowAllTag"),
    };
  }

  function renderMarketStageDetailBar(showCountsOpt, hideCountsOpt) {
    const bar = $("marketStageDetailBar");
    if (!bar) return;
    const det = state.marketStageDetail;
    const stagesArr = getConfiguredStages();
    const st = det ? stagesArr.find((s) => s.id === det.stageId) : null;
    if (!det || !st) {
      if (state.marketStageDetail) state.marketStageDetail = null;
      bar.classList.add("hidden");
      return;
    }
    const items = (state.prices && state.prices.items) || [];
    let showN = showCountsOpt ? showCountsOpt[st.id] : null;
    let hideN = hideCountsOpt ? hideCountsOpt[st.id] : null;
    if (showN == null || hideN == null) {
      showN = 0;
      hideN = 0;
      items.forEach((it) => {
        const stInfo = getMarketItemStageState(it, stagesArr);
        if (stInfo.stages[st.id]) showN++;
        else hideN++;
      });
    }
    const eff = getStageEffectiveCutoff(st);
    const isStrict = isStrictPriceStage(st);
    const stageFullName = `${st.order}. ${getStageDisplayName(st)}`;
    $("sdbStageTitle").textContent = t("sdbTitleFmt", { stage: stageFullName });
    $("sdbStageMeta").textContent = eff.minPrice > 0 ? t("sdbMetaCutoffFmt", { val: eff.label }) : t("sdbMetaAllText");
    const strictEl = $("sdbStrictTag");
    if (strictEl) strictEl.classList.toggle("hidden", !isStrict);
    $("sdbTabHidden").textContent = t("sdbTabHiddenFmt", { n: hideN });
    $("sdbTabShown").textContent = t("sdbTabShownFmt", { n: showN });
    $("sdbTabAll").textContent = t("sdbTabAllFmt", { n: showN + hideN });
    bar.querySelectorAll("[data-sdb-view]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.sdbView === det.view);
    });
    bar.classList.remove("hidden");
  }

  function syncSidebarModeTabs(kind) {
    const activeTab = (state.sidebarTab && state.sidebarTab[kind]) || (kind === "uniques" ? "tiers" : "cutoffs");
    document.querySelectorAll(`[data-sidebar-kind="${kind}"][data-sidebar-tab]`).forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.sidebarTab === activeTab);
    });
    document.querySelectorAll(`[data-sidebar-kind="${kind}"][data-sidebar-pane]`).forEach((pane) => {
      pane.classList.toggle("hidden", pane.dataset.sidebarPane !== activeTab);
    });
  }

  function renderUniqueCutoffSidebar() {
    const sidebar = $("uniqueSidebar");
    const toggleBtn = $("btnToggleUniqueSidebar");
    if (sidebar) sidebar.classList.toggle("hidden", Boolean(state.uniqueSidebarCollapsed));
    if (toggleBtn) {
      toggleBtn.textContent = state.uniqueSidebarCollapsed ? t("btnShowCutoffSidebar") : t("btnHideCutoffSidebar");
    }
    syncSidebarModeTabs("uniques");
    const listEl = $("uniqueCutoffStageList");
    if (!listEl) return;

    const stagesArr = getConfiguredStages();
    const uItems = getUniqueItemsList();
    const unitDisabled = Boolean(state.serverStopped || getAvailableUnits().length <= 1);
    const showCounts = {};
    const hideCounts = {};
    stagesArr.forEach((s) => {
      showCounts[s.id] = 0;
      hideCounts[s.id] = 0;
    });
    uItems.forEach((entry) => {
      const stInfo = getUniqueStageState(entry, stagesArr);
      stagesArr.forEach((s) => {
        if (stInfo.stages[s.id]) showCounts[s.id]++;
        else hideCounts[s.id]++;
      });
    });

    const hideSuffix = t("cutoffHideSuffix");
    listEl.innerHTML = stagesArr
      .map((s) => {
        const nm = `${s.order}. ${getStageDisplayName(s)}`;
        const eff = getStageEffectiveCutoff(s);
        const isAllShow = eff.minPrice <= 0;
        const isStrict = isStrictPriceStage(s);
        const statusLabel = isAllShow
          ? t("cutoffStatusAll")
          : t("cutoffStatusFilterFmt", { val: `${eff.minPrice}${eff.unit.toUpperCase()}` });
        return `
        <div class="mcb-stage-card ${isAllShow ? "is-all-show" : ""} ${isStrict ? "is-strict-price" : ""}" data-mcb-stage-card="${escapeHtml(
          s.id
        )}">
          <div class="mcb-card-top">
            <span class="mcb-card-name-wrap">
              <span class="mcb-card-name">${escapeHtml(nm)}</span>
              ${isStrict ? `<span class="mcb-strict-badge">${escapeHtml(t("mcbStrictBadge"))}</span>` : ""}
            </span>
            <span class="mcb-card-status">${escapeHtml(statusLabel)}</span>
          </div>
          <div class="mcb-card-input-row">
            <span>${escapeHtml(t("cutoffBelowPrefix"))}</span>
            <input class="input mcb-num" type="number" step="0.1" min="0" max="999999" data-mcb-stage-val="${escapeHtml(s.id)}" value="${eff.minPrice}" ${
          state.serverStopped ? "disabled" : ""
        } />
            <select class="select mcb-unit" data-native-select="1" data-mcb-stage-unit="${escapeHtml(s.id)}" ${
          unitDisabled ? "disabled" : ""
        }>${buildShortUnitOptionsHtml(eff.unit)}</select>
            <span>${escapeHtml(isAllShow ? t("cutoffShowAllTag") : hideSuffix)}</span>
          </div>
          <div class="mcb-card-stats">
            <span>${escapeHtml(t("cutoffStageStatsFmt", { showN: showCounts[s.id] || 0, hideN: hideCounts[s.id] || 0 }))}</span>
          </div>
        </div>`;
      })
      .join("");
  }

  function renderMarketCutoffSidebar() {
    const sidebar = $("marketCutoffSidebar");
    const toggleBtn = $("btnToggleCutoffSidebar");
    if (sidebar) sidebar.classList.toggle("hidden", Boolean(state.marketCutoffSidebarCollapsed));
    if (toggleBtn) {
      toggleBtn.textContent = state.marketCutoffSidebarCollapsed ? t("btnShowCutoffSidebar") : t("btnHideCutoffSidebar");
    }
    syncSidebarModeTabs("market");
    const listEl = $("marketCutoffStageList");
    if (!listEl) return;

    const stagesArr = getConfiguredStages();
    const items = (state.prices && state.prices.items) || [];
    const unitDisabled = Boolean(state.serverStopped || getAvailableUnits().length <= 1);

    // Precompute live Show/Hide stats per stage in one pass
    const showCounts = {};
    const hideCounts = {};
    stagesArr.forEach((s) => {
      showCounts[s.id] = 0;
      hideCounts[s.id] = 0;
    });
    items.forEach((it) => {
      const stInfo = getMarketItemStageState(it, stagesArr);
      stagesArr.forEach((s) => {
        if (stInfo.stages[s.id]) showCounts[s.id]++;
        else hideCounts[s.id]++;
      });
    });

    const activeDetailSid = state.marketStageDetail ? state.marketStageDetail.stageId : null;
    const hideSuffix = t("cutoffHideSuffix");
    listEl.innerHTML = stagesArr
      .map((s) => {
        const nm = `${s.order}. ${getStageDisplayName(s)}`;
        const eff = getStageEffectiveCutoff(s);
        const isAllShow = eff.minPrice <= 0;
        const isStrict = isStrictPriceStage(s);
        const isDetailAct = activeDetailSid === s.id;
        const statusLabel = isAllShow
          ? t("cutoffStatusAll")
          : t("cutoffStatusFilterFmt", { val: `${eff.minPrice}${eff.unit.toUpperCase()}` });
        return `
        <div class="mcb-stage-card ${isAllShow ? "is-all-show" : ""} ${isStrict ? "is-strict-price" : ""} ${
          isDetailAct ? "is-detail-active" : ""
        }" data-mcb-stage-card="${escapeHtml(s.id)}">
          <div class="mcb-card-top">
            <span class="mcb-card-name-wrap">
              <span class="mcb-card-name">${escapeHtml(nm)}</span>
              ${isStrict ? `<span class="mcb-strict-badge">${escapeHtml(t("mcbStrictBadge"))}</span>` : ""}
            </span>
            <span class="mcb-card-status">${escapeHtml(statusLabel)}</span>
          </div>
          <div class="mcb-card-input-row">
            <span>${escapeHtml(t("cutoffBelowPrefix"))}</span>
            <input class="input mcb-num" type="number" step="0.1" min="0" max="999999" data-mcb-stage-val="${escapeHtml(s.id)}" value="${eff.minPrice}" ${
          state.serverStopped ? "disabled" : ""
        } />
            <select class="select mcb-unit" data-native-select="1" data-mcb-stage-unit="${escapeHtml(s.id)}" ${
          unitDisabled ? "disabled" : ""
        }>${buildShortUnitOptionsHtml(eff.unit)}</select>
            <span>${escapeHtml(isAllShow ? t("cutoffShowAllTag") : hideSuffix)}</span>
          </div>
          <div class="mcb-card-stats">
            <span>${escapeHtml(t("cutoffStageStatsFmt", { showN: showCounts[s.id] || 0, hideN: hideCounts[s.id] || 0 }))}</span>
            <button type="button" class="mcb-detail-btn ${isDetailAct ? "active" : ""}" data-mcb-stage-detail="${escapeHtml(
          s.id
        )}" title="${escapeHtml(t("tipStageDetailBtn"))}">${escapeHtml(
          isDetailAct ? t("btnCloseDetailShort") : t("btnStageDetail")
        )}</button>
          </div>
        </div>`;
      })
      .join("");
    renderMarketStageDetailBar(showCounts, hideCounts);
  }

  function buildMarketStageCellInnerHtml(it, stInfo, activeStages, unit) {
    const hasPrice = it && (it.price_e != null || it.price_d != null);
    const priceLabel = it ? formatItemPricePair(it, unit).primary : "-";
    const focusSid = state.marketStageDetail ? state.marketStageDetail.stageId : null;
    const pillsHtml = activeStages
      .map((st) => {
        const sid = st.id;
        const isOn = Boolean(stInfo.stages[sid]);
        const stName = getStageDisplayName(st);
        const actText = isOn ? t("actionShow") : t("actionHide");
        const isStrict = isStrictPriceStage(st);
        const isFocus = focusSid === sid;
        let tipText = "";
        if (isStrict) {
          const eff = getStageEffectiveCutoff(st);
          if (eff.cutoffE <= 0) {
            tipText = t("marketStageStrictAllTipFmt", { stage: stName });
          } else if (!hasPrice) {
            tipText = t("marketStageStrictNoPriceTipFmt", { stage: stName });
          } else if (isOn) {
            tipText = t("marketStageStrictShowTipFmt", { stage: stName, price: priceLabel, cutoff: eff.label });
          } else {
            tipText = t("marketStageStrictHideTipFmt", { stage: stName, price: priceLabel, cutoff: eff.label });
          }
          return `<button type="button" class="stage-pill ${isOn ? "on" : "off"} strict-locked ${
            isFocus ? "detail-focus" : ""
          }" data-strict-stage="1" data-stage-id="${escapeHtml(sid)}" title="${escapeHtml(
            tipText
          )}" disabled>${escapeHtml(getStageShortLabel(st))}</button>`;
        }
        if (stInfo.isManual) {
          tipText = t("marketStageManualTipFmt", { stage: stName, act: actText });
        } else if (!hasPrice) {
          tipText = t("marketStageLiveNoPriceTipFmt", { stage: stName });
        } else {
          const eff = getStageEffectiveCutoff(st);
          if (eff.cutoffE <= 0) {
            tipText = t("marketStageLiveAllTipFmt", { stage: stName });
          } else if (isOn) {
            tipText = t("marketStageLiveShowTipFmt", { stage: stName, price: priceLabel, cutoff: eff.label });
          } else {
            tipText = t("marketStageLiveHideTipFmt", { stage: stName, price: priceLabel, cutoff: eff.label });
          }
        }
        return `<button type="button" class="stage-pill ${isOn ? "on" : "off"} ${
          isFocus ? "detail-focus" : ""
        }" data-market-stage="${escapeHtml(it.engname)}" data-stage-id="${escapeHtml(sid)}" title="${escapeHtml(
          tipText
        )}" ${state.serverStopped ? "disabled" : ""}>${escapeHtml(getStageShortLabel(st))}</button>`;
      })
      .join("");

    const isModifiedFromDefault = Boolean(stInfo.isUserManual || (stInfo.hasDefaultPreset && !stInfo.isManual));
    const modeHtml = isModifiedFromDefault
      ? `<span class="stage-mode-tag is-manual" title="${escapeHtml(t("tipStageModeManual"))}">${escapeHtml(
          t("stageModeManualTag")
        )}</span><button type="button" class="btn-reset-auto" data-market-reset-auto="${escapeHtml(
          it.engname
        )}" title="${escapeHtml(
          stInfo.hasDefaultPreset ? t("tipResetItemDefault") : t("tipResetItemAuto")
        )}" ${state.serverStopped ? "disabled" : ""}>↺</button>`
      : "";
    return `<div class="stage-pills">${pillsHtml}</div>${modeHtml}`;
  }

  function refreshMarketRowStageCellInPlace(tr, it) {
    if (!tr || !it) return;
    const wrap = tr.querySelector(".stage-pills-wrap");
    if (!wrap) return;
    const activeStages = getConfiguredStages();
    const unit = state.config.display_unit || "d";
    const stInfo = getMarketItemStageState(it, activeStages);
    wrap.innerHTML = buildMarketStageCellInnerHtml(it, stInfo, activeStages, unit);
  }

  function refreshAllExpandedMarketRowsInPlace() {
    const tbody = $("marketTableBody");
    if (!tbody) return;
    const items = (state.prices && state.prices.items) || [];
    const byEng = new Map(items.map((x) => [x.engname, x]));
    tbody.querySelectorAll("tr[data-market-eng]").forEach((tr) => {
      const it = byEng.get(tr.dataset.marketEng);
      if (it) refreshMarketRowStageCellInPlace(tr, it);
    });
  }

  function computeLiveAutoStagesMap(item) {
    const stMap = {};
    const allStages = getConfiguredStages();
    const hasPrice = Boolean(item && (item.price_e != null || item.price_d != null));
    const effE = hasPrice ? getItemPriceExalted(item) : 0;
    allStages.forEach((s) => {
      if (!hasPrice) {
        stMap[s.id] = true;
      } else {
        const eff = getStageEffectiveCutoff(s);
        stMap[s.id] = eff.cutoffE <= 0 || effE >= eff.cutoffE;
      }
    });
    return stMap;
  }

  function hasDedicatedRuleForBaseType(engname) {
    return (state.config.rules || []).some(
      (r) =>
        (r.base_types || []).length === 1 &&
        r.base_types[0] === engname &&
        (r.price_mode === "fixed_show" || r.price_mode === "fixed_hide" || String(r.id || "").startsWith("rule_custom_"))
    );
  }

  const MARKET_CATEGORY_ORDER = [
    "通货",
    "精华",
    "惊悸迷雾",
    "裂隙",
    "深渊",
    "阿兹里神庙",
    "碎片",
    "符文",
    "驱灵仪式",
    "灵核",
    "雕像",
    "未切割的宝石",
    "先祖秘藏",
    "宝石",
    "征服者",
  ];

  function getItemPriceExalted(it) {
    if (!it) return 0;
    if (it.price_e != null) return Number(it.price_e) || 0;
    if (it.price_d != null) return toExalted(it.price_d, "d");
    if (it.price_c != null) return toExalted(it.price_c, "c");
    return 0;
  }

  function getMarketItemStageState(itOrEng, activeStages) {
    const isObj = Boolean(itOrEng && typeof itOrEng === "object");
    const eng = isObj ? itOrEng.engname : String(itOrEng || "");
    const item = isObj
      ? itOrEng
      : ((state.prices && state.prices.items) || []).find((x) => x.engname === eng) || null;
    const ov = ((state.config && state.config.item_overrides) || {})[eng] || null;
    const mode = ov ? String(ov.mode || "auto") : "auto";
    const isFixedHide = mode === "fixed_hide";
    const isFixedShow = mode === "fixed_show" || mode === "pin_tier";
    const isManualStage = mode === "stage_select" && Boolean(ov && ov.stages);
    const isManual = isFixedHide || isFixedShow || isManualStage;
    const defOv = (state.defaultMarketStageOverrides || {})[eng] || null;
    const hasDefaultPreset = Boolean(defOv && defOv.mode === "stage_select" && defOv.stages);
    let isDefaultPreset = false;
    if (isManualStage && hasDefaultPreset && !isFixedHide && !isFixedShow) {
      const defStages = defOv.stages;
      isDefaultPreset = Object.keys(defStages).every(
        (k) => Boolean(ov.stages[k]) === Boolean(defStages[k])
      );
    }
    const isUserManual = isManual && !isDefaultPreset;
    const hasPrice = Boolean(item && (item.price_e != null || item.price_d != null));
    const effE = hasPrice ? getItemPriceExalted(item) : 0;
    const stages = {};
    activeStages.forEach((s) => {
      if (isStrictPriceStage(s)) {
        const eff = getStageEffectiveCutoff(s);
        stages[s.id] = eff.cutoffE <= 0 ? true : hasPrice && effE >= eff.cutoffE;
      } else if (isFixedHide) {
        stages[s.id] = false;
      } else if (isFixedShow) {
        stages[s.id] = true;
      } else if (isManualStage && s.id in ov.stages) {
        stages[s.id] = Boolean(ov.stages[s.id]);
      } else if (!hasPrice) {
        stages[s.id] = true;
      } else {
        const eff = getStageEffectiveCutoff(s);
        stages[s.id] = eff.cutoffE <= 0 || effE >= eff.cutoffE;
      }
    });
    const hasAnyHidden = activeStages.some((s) => !stages[s.id]);
    const floorId = ov ? String(ov.min_tier_id || (ov.mode === "pin_tier" || ov.mode === "fixed_show" ? ov.tier_id || "" : "")) : "";
    const hasCustomMedia = Boolean(
      ov &&
        (ov.minimap_override ||
          String(ov.sound_mode || "auto").toLowerCase() === "none" ||
          (String(ov.sound_mode || "auto").toLowerCase() === "custom" && ov.sound_file))
    );
    return {
      ov,
      stages,
      isFixedHide,
      isManual,
      isDefaultPreset,
      isUserManual,
      hasDefaultPreset,
      hasAnyHidden,
      floorId,
      hasCustomMedia,
    };
  }

  function updateGroupToggleButton(kind, btnId, groupKeys, forceExpanded) {
    const btn = $(btnId);
    if (!btn) return;
    if (!groupKeys.length) {
      btn.disabled = true;
      btn.textContent = t("btnExpandAllGroups");
      return;
    }
    btn.disabled = false;
    const expSet = state.expandedGroups[kind];
    const allOpen = forceExpanded || groupKeys.every((k) => expSet.has(k));
    btn.textContent = allOpen ? t("btnCollapseAllGroups") : t("btnExpandAllGroups");
    btn.dataset.allExpanded = allOpen ? "1" : "0";
  }

  function syncGroupHeaderCheckboxes(kind) {
    const tbodyId =
      kind === "market"
        ? "marketTableBody"
        : kind === "tablets"
        ? "tabletsTableBody"
        : kind === "uniques"
        ? "uniquesTableBody"
        : "rulesTableBody";
    const tbody = $(tbodyId);
    if (!tbody) return;
    const m = _bulkMeta(kind);
    const grpMap = state.groupItemsMap[kind];
    tbody.querySelectorAll(`input[data-group-chk="${kind}"]`).forEach((cb) => {
      const gk = cb.dataset.groupKey;
      const ids = (grpMap && grpMap.get(gk)) || [];
      if (!ids.length) {
        cb.checked = false;
        cb.indeterminate = false;
        return;
      }
      let cnt = 0;
      ids.forEach((id) => {
        if (m.set.has(id)) cnt++;
      });
      cb.checked = cnt === ids.length;
      cb.indeterminate = cnt > 0 && cnt < ids.length;
      const badge = tbody.querySelector(`[data-group-sel-badge="${CSS.escape(gk)}"]`);
      if (badge) {
        badge.textContent = cnt > 0 ? t("groupSelectedFmt", { n: cnt }) : "";
        badge.classList.toggle("hidden", cnt === 0);
      }
    });
  }

  function buildMarketRenderContext() {
    const unit = state.config.display_unit || "d";
    const sortedTiers = getSortedTiers();
    const activeStages = getConfiguredStages();
    const baseSoundMap = buildBaseSoundMap();
    const baseSoundPatterns = buildBaseSoundPatterns();
    const tierRank = new Map(sortedTiers.map((tr, i) => [tr.id, i]));
    const sizeShortMap = t("minimapSizeShort") || { "": "-", "0": "L", "1": "M", "2": "S" };
    return { unit, sortedTiers, activeStages, baseSoundMap, baseSoundPatterns, tierRank, sizeShortMap };
  }

  function renderMarketGroupRowsHtml(cat, list, startIdx, ctx) {
    const { unit, sortedTiers, activeStages, baseSoundMap, baseSoundPatterns, tierRank, sizeShortMap } = ctx;
    const rowsHtml = [];
    let globalIdx = startIdx;
    list.forEach((it) => {
      const idx = globalIdx++;
      const isSel = state.selectedMarket.has(it.engname);
      const tier = resolveItemTier(it);
      const stInfo = getMarketItemStageState(it, activeStages);
      const ov = stInfo.ov || { mode: "auto" };
      const effTier = resolveEffectiveMarketTier(it, ov, sortedTiers);
      const { primary, secondary } = formatItemPricePair(it, unit);

      const tierTag = tier
        ? `<span class="poe-drop-mini" style="${renderDropStyle(tier, 0.3)};cursor:pointer;" data-open-tier-kind="market" data-open-tier-id="${escapeHtml(
            tier.id
          )}" title="${escapeHtml(t("tipEditTierCard"))}">${escapeHtml(
            state.lang === "en" ? tier.name_en || tier.name_zh : tier.name_zh
          )}</span>`
        : `<span style="color:var(--text-muted);">-</span>`;

      const soundInfo = resolveMarketEffectiveSound(it, effTier, ov, baseSoundMap, tierRank, baseSoundPatterns);
      const soundCls = soundInfo.isCustom
        ? soundInfo.isMuted
          ? "sound-muted-override"
          : "sound-custom-override"
        : "";
      const soundSelectedLabel =
        soundInfo.selectValue === "__auto__"
          ? soundInfo.autoFile
            ? t("marketSoundAutoFmt", { name: soundInfo.autoFile })
            : t("marketSoundAutoMute")
          : soundInfo.selectValue === "__none__"
          ? t("marketSoundMute")
          : soundInfo.selectValue;

      const mmInfo = resolveMarketEffectiveMinimap(effTier, ov, it.engname);
      const hasMm = mmInfo.size !== "";
      const mmSvg = renderMinimapIconSvg(mmInfo.shape || "Star", mmInfo.color || "Yellow", mmInfo.size, 15);
      const mmShort = mmInfo.isCustom ? sizeShortMap[mmInfo.size] || "-" : t("marketMinimapInheritTag");
      const mmTip = `${t("tipMarketMinimapBtn")} (${
        mmInfo.isCustom
          ? formatMinimapSummaryText(mmInfo.size, mmInfo.color, mmInfo.shape)
          : `${t("marketMinimapInheritedStatus")} · ${formatMinimapSummaryText(mmInfo.size, mmInfo.color, mmInfo.shape)}`
      })`;

      const stageCellInnerHtml = buildMarketStageCellInnerHtml(it, stInfo, activeStages, unit);

      let floorCellHtml = "";
      if (stInfo.isFixedHide) {
        floorCellHtml = `<div class="inline-pair"><span class="tag">${escapeHtml(
          t("legacyFixedHideTag")
        )}</span><button type="button" class="btn btn-sm" data-market-restore="${escapeHtml(
          it.engname
        )}">${escapeHtml(t("btnRestoreStageDirect"))}</button></div>`;
      } else {
        const curFloor = stInfo.floorId;
        const floorOpts = [
          `<option value="" ${!curFloor ? "selected" : ""}>${escapeHtml(t("marketFloorTierAuto"))}</option>`,
          ...sortedTiers.map((tr) => {
            const nm = state.lang === "en" ? tr.name_en || tr.name_zh : tr.name_zh;
            const shortNm = nm.split(" ")[0];
            return `<option value="${tr.id}" ${tr.id === curFloor ? "selected" : ""}>${escapeHtml(
              t("marketFloorTierFmt", { name: shortNm })
            )}</option>`;
          }),
        ].join("");
        floorCellHtml = `<select class="select-cell market-floor-select ${
          curFloor ? "mode-stage-select" : ""
        }" data-item-floor-tier="${escapeHtml(it.engname)}" title="${escapeHtml(
          t("tipMarketFloorTier")
        )}">${floorOpts}</select>`;
      }

      const displayName = state.lang === "en" ? it.engname : it.item_name;
      const clsHint = it.inferred_class ? ` · ${it.inferred_class}` : "";
      const hoverName = `${state.lang === "en" ? it.item_name : it.engname}${clsHint}`;

      rowsHtml.push(`
      <tr class="${isSel ? "row-selected" : ""}" data-group-parent="${escapeHtml(cat)}" data-market-eng="${escapeHtml(it.engname)}">
        <td class="col-chk"><input type="checkbox" class="bulk-chk" data-bulk-kind="market" data-bulk-id="${escapeHtml(
          it.engname
        )}" data-bulk-idx="${idx}" ${isSel ? "checked" : ""} /></td>
        <td class="row-idx">${idx + 1}</td>
        <td>
          <div class="item-cell" title="${escapeHtml(hoverName)}">
            ${
              it.icon
                ? `<img class="item-icon" src="${escapeHtml(it.icon)}"${
                    it.icon_fallback ? ` data-fallback-src="${escapeHtml(it.icon_fallback)}"` : ""
                  } referrerpolicy="no-referrer" loading="lazy" alt="" onerror="if(this.dataset.fallbackSrc&&this.src!==this.dataset.fallbackSrc){this.src=this.dataset.fallbackSrc;this.removeAttribute('data-fallback-src');}else{this.style.visibility='hidden';}" />`
                : `<div class="item-icon"></div>`
            }
            <div class="item-title">${escapeHtml(displayName)}</div>
          </div>
        </td>
        <td>
          <div class="price-main">${escapeHtml(primary)}</div>
          <div class="price-sub">${escapeHtml(secondary)}</div>
        </td>
        <td>${tierTag}</td>
        <td><div class="stage-pills-wrap">${stageCellInnerHtml}</div></td>
        <td>
          <div class="market-media-cell">
            <button type="button" class="minimap-trigger-btn ${hasMm ? "has-icon" : ""} ${
        mmInfo.isCustom ? "is-custom-override" : "is-inherited"
      }" data-market-minimap="${escapeHtml(it.engname)}" title="${escapeHtml(mmTip)}">${mmSvg}<span>${escapeHtml(
        mmShort
      )}</span></button>
            <select class="select-cell market-sound-select ${soundCls}" data-market-sound="${escapeHtml(
        it.engname
      )}" data-lazy-options="market-sound" data-auto-sound="${escapeHtml(
        soundInfo.autoFile || ""
      )}" title="${escapeHtml(t("tipMarketSoundSelect"))}">${buildLazyOptionHtml(
        soundInfo.selectValue,
        soundSelectedLabel
      )}</select>
            <button class="btn-play" type="button" data-play-sound="${escapeHtml(
              soundInfo.effectiveFile || ""
            )}" title="${escapeHtml(t("tipPlaySoundBtn"))}" ${soundInfo.effectiveFile ? "" : "disabled"}>${escapeHtml(
        t("btnPlay")
      )}</button>
          </div>
        </td>
        <td>${floorCellHtml}</td>
      </tr>`);
    });
    return rowsHtml.join("");
  }

  function renderMarketTable() {
    renderMarketCutoffSidebar();
    const items = (state.prices && state.prices.items) || [];
    const ctx = buildMarketRenderContext();
    const { unit, activeStages } = ctx;

    if (!items.length) {
      state.visibleMarketIds = [];
      state.groupItemsMap.market = new Map();
      state.groupBuckets.market = new Map();
      state.groupHasFilter.market = false;
      $("marketTableBody").innerHTML = `<tr><td colspan="8" style="text-align:center;padding:42px;color:var(--text-muted);">${escapeHtml(
        t("noPriceYet")
      )}</td></tr>`;
      $("marketFilterMeta").textContent = "";
      updateGroupToggleButton("market", "btnToggleMarketGroups", [], false);
      updateBulkBarUI("market");
      return;
    }

    const q = ($("marketSearch").value || "").trim().toLowerCase();
    const catF = $("marketCategoryFilter").value;
    const tierF = $("marketTierFilter").value;
    const ovF = $("marketOverrideFilter").value;
    const det = state.marketStageDetail;
    const hasDetailFilter = Boolean(det && activeStages.some((s) => s.id === det.stageId));
    const hasActiveFilter = Boolean(q || catF || tierF || ovF || hasDetailFilter);
    state.groupHasFilter.market = hasActiveFilter;

    const filtered = items.filter((it) => {
      if (catF && it.category !== catF) return false;
      const stInfo = getMarketItemStageState(it, activeStages);
      if (hasDetailFilter) {
        const stShown = Boolean(stInfo.stages[det.stageId]);
        if (det.view === "hidden" && stShown) return false;
        if (det.view === "shown" && !stShown) return false;
      }
      if (ovF === "auto_cutoff" && stInfo.isManual) return false;
      if (ovF === "default_stage" && !stInfo.isDefaultPreset) return false;
      if (ovF === "manual_stage" && !stInfo.isUserManual) return false;
      if (ovF === "has_hidden" && !stInfo.hasAnyHidden) return false;
      if (ovF === "all_shown" && stInfo.hasAnyHidden) return false;
      if (ovF === "has_floor" && !stInfo.floorId) return false;
      if (ovF === "custom_media" && !stInfo.hasCustomMedia) return false;
      const matched = resolveItemTier(it);
      if (tierF && (!matched || matched.id !== tierF)) return false;
      if (q && !`${it.item_name} ${it.engname} ${it.category} ${it.inferred_class || ""}`.toLowerCase().includes(q)) return false;
      return true;
    });

    // Group filtered items cleanly by category
    const catBuckets = new Map();
    filtered.forEach((it) => {
      const cat = it.category || "未分类";
      if (!catBuckets.has(cat)) catBuckets.set(cat, []);
      catBuckets.get(cat).push(it);
    });
    const sortedCats = Array.from(catBuckets.keys()).sort((a, b) => {
      const ia = MARKET_CATEGORY_ORDER.indexOf(a);
      const ib = MARKET_CATEGORY_ORDER.indexOf(b);
      if (ia >= 0 && ib >= 0) return ia - ib;
      if (ia >= 0) return -1;
      if (ib >= 0) return 1;
      const maxA = Math.max(...catBuckets.get(a).map(getItemPriceExalted));
      const maxB = Math.max(...catBuckets.get(b).map(getItemPriceExalted));
      return maxB - maxA || a.localeCompare(b);
    });

    if (!state.expandedGroupsInited.market && sortedCats.length) {
      state.expandedGroups.market.add(sortedCats[0]);
      state.expandedGroupsInited.market = true;
    }

    const orderedVisibleIds = [];
    const grpMap = new Map();
    const bucketMeta = new Map();
    let runIdx = 0;
    sortedCats.forEach((cat) => {
      const list = catBuckets.get(cat) || [];
      const ids = list.map((x) => x.engname);
      grpMap.set(cat, ids);
      bucketMeta.set(cat, { list, startIdx: runIdx });
      runIdx += list.length;
      orderedVisibleIds.push(...ids);
    });
    state.groupItemsMap.market = grpMap;
    state.groupBuckets.market = bucketMeta;
    state.visibleMarketIds = orderedVisibleIds;
    $("marketFilterMeta").textContent = t("countRowsFmt", { n: filtered.length });
    updateGroupToggleButton("market", "btnToggleMarketGroups", sortedCats, hasActiveFilter);

    if (!sortedCats.length) {
      $("marketTableBody").innerHTML = `<tr><td colspan="8" style="text-align:center;padding:36px;color:var(--text-muted);">${escapeHtml(
        t("selectNoMatch")
      )}</td></tr>`;
      updateBulkBarUI("market");
      return;
    }

    const htmlParts = [];
    sortedCats.forEach((cat) => {
      const { list, startIdx } = bucketMeta.get(cat);
      const isExpanded = hasActiveFilter || state.expandedGroups.market.has(cat);
      const topItem = list[0];
      const topPriceText = topItem ? formatItemPricePair(topItem, unit).primary : "-";
      let selCnt = 0;
      let manualCnt = 0;
      list.forEach((it) => {
        if (state.selectedMarket.has(it.engname)) selCnt++;
        const stInfo = getMarketItemStageState(it, activeStages);
        if (stInfo.isUserManual) manualCnt++;
      });

      htmlParts.push(`
        <tr class="group-header-row ${isExpanded ? "" : "collapsed"}" data-group-toggle="market" data-group-key="${escapeHtml(cat)}">
          <td class="col-chk"><input type="checkbox" class="bulk-chk" data-group-chk="market" data-group-key="${escapeHtml(cat)}" ${
        selCnt === list.length && list.length > 0 ? "checked" : ""
      } title="${escapeHtml(t("tipSelectAllVisible"))}" /></td>
          <td colspan="7" class="group-header-cell">
            <div class="group-header-inner">
              <div class="group-header-left">
                <span class="group-chevron">▾</span>
                <span class="group-title">${escapeHtml(cat)}</span>
                <span class="group-count-pill">${escapeHtml(t("groupCountFmt", { n: list.length }))}</span>
                <span class="tag">${escapeHtml(t("groupTopPriceFmt", { price: topPriceText }))}</span>
                ${
                  manualCnt > 0
                    ? `<span class="group-manual-pill">${escapeHtml(t("groupManualCountFmt", { n: manualCnt }))}</span>`
                    : ""
                }
                <span class="tag tag-gold ${selCnt > 0 ? "" : "hidden"}" data-group-sel-badge="${escapeHtml(cat)}">${
        selCnt > 0 ? escapeHtml(t("groupSelectedFmt", { n: selCnt })) : ""
      }</span>
              </div>
              <div class="group-header-right">
                <span class="group-toggle-hint" data-group-hint="1">${escapeHtml(
                  isExpanded ? t("groupClickCollapseHint") : t("groupClickExpandHint")
                )}</span>
              </div>
            </div>
          </td>
        </tr>`);

      if (isExpanded) {
        htmlParts.push(renderMarketGroupRowsHtml(cat, list, startIdx, ctx));
      }
    });

    $("marketTableBody").innerHTML = htmlParts.join("");
    updateBulkBarUI("market");
    if (window.KaKaSelect) window.KaKaSelect.sync($("marketTableBody"));
    syncTableStickyHeaderHeight();
  }

  /* ---- SUBVIEW 1B: Tablets & Affixes ---- */
  function buildUnifiedTabletRows() {
    const td = (state.prices && state.prices.tablets) || {};
    const rows = [];
    const rMap = t("rarityMap");
    (td.unique_bases || []).forEach((ub) => {
      rows.push({
        id: `unique_base:${ub.base_en}`,
        kind: "unique_tablet",
        rarity: "unique",
        title_zh: ub.top_unique_name,
        title_en: ub.top_unique_en,
        subtitle_zh: (ub.uniques || []).map((u) => u.name).join(" / ") || ub.base_name,
        subtitle_en: (ub.uniques || []).map((u) => u.name_en).join(" / ") || ub.base_en,
        base_en: ub.base_en,
        base_zh: ub.base_name,
        price_e: ub.price_e,
        price_c: ub.price_c ?? null,
        price_d: ub.price_d,
      });
    });
    (td.whole_tablets || []).forEach((wt) => {
      const rZh = rMap[wt.rarity] || wt.rarity;
      rows.push({
        id: wt.id,
        kind: "whole_tablet",
        rarity: wt.rarity,
        title_zh: `${wt.name}（${rZh}）`,
        title_en: `${wt.name_en} (${wt.rarity})`,
        subtitle_zh: "",
        subtitle_en: "",
        base_en: wt.base_en,
        base_zh: wt.base_name,
        price_e: wt.price_e,
        price_c: wt.price_c ?? null,
        price_d: wt.price_d,
      });
    });
    (td.affixes || []).forEach((af) => {
      rows.push({
        id: af.id,
        kind: "tablet_affix",
        rarity: af.rarity,
        title_zh: af.name,
        title_en: af.name_en,
        subtitle_zh: af.text || af.text_en || "",
        subtitle_en: af.text_en || af.text || "",
        base_en: af.tablet_en,
        base_zh: af.tablet_name,
        price_e: af.price_e,
        price_c: af.price_c ?? null,
        price_d: af.price_d,
      });
    });
    rows.sort((a, b) => (b.price_e || 0) - (a.price_e || 0));
    return rows;
  }

  function cloneConditionRows(rows) {
    return (rows || []).map((row) => ({
      logic: row.logic || "AND",
      type: String(row.type || "Raw"),
      op: row.op || ">=",
      value: row.value !== undefined ? row.value : "",
      values: Array.isArray(row.values) ? [...row.values] : [],
      exact: row.exact !== undefined ? Boolean(row.exact) : true,
      count: row.count !== undefined ? row.count : "",
      mods: row.mods !== undefined ? String(row.mods) : "",
    }));
  }

  function parseRuleStageToConditionRows(rule, stageId) {
    const scr = rule && rule.stage_condition_rows;
    if (scr && typeof scr === "object" && Array.isArray(scr[stageId]) && scr[stageId].length) {
      return cloneConditionRows(scr[stageId]).map((row, idx) => ({
        ...row,
        logic: idx === 0 ? "AND" : String(row.logic || "AND").toUpperCase() === "OR" ? "OR" : "AND",
      }));
    }
    const sc = rule && rule.stage_conditions;
    if (sc && typeof sc === "object" && Array.isArray(sc[stageId]) && sc[stageId].length) {
      const virtualRule = {
        ...rule,
        condition_rows: null,
        rarities: [],
        extra_conditions: sc[stageId],
      };
      return parseRuleToConditionRows(virtualRule);
    }
    return null;
  }

  function cleanConditionRowsList(rows) {
    return (rows || []).filter(isCondRowNonEmpty).map((row, idx) => ({
      logic: idx === 0 ? "AND" : String(row.logic || "AND").toUpperCase() === "OR" ? "OR" : "AND",
      type: String(row.type || "Raw"),
      op: row.op || ">=",
      value: row.value !== undefined ? row.value : "",
      values: Array.isArray(row.values) ? [...row.values] : undefined,
      exact: row.exact !== undefined ? Boolean(row.exact) : undefined,
      count: row.count !== undefined ? row.count : undefined,
      mods: row.mods !== undefined ? String(row.mods) : undefined,
    }));
  }

  function summarizeConditionRowsToLegacy(cleanedRows) {
    const allBts = [];
    const allCls = [];
    const summaryExtra = [];
    let summaryExact = false;
    let summaryRarities = null;
    (cleanedRows || []).forEach((row) => {
      if (row.type === "BaseType") {
        if (row.exact) summaryExact = true;
        (row.values || []).forEach((v) => { if (!allBts.includes(v)) allBts.push(v); });
      } else if (row.type === "Class") {
        (row.values || []).forEach((v) => { if (!allCls.includes(v)) allCls.push(v); });
      } else if (row.type === "Rarity") {
        if (!summaryRarities) summaryRarities = [...(row.values || [])];
        const rl = formatRarityListToLine(row.values || []);
        if (rl && !summaryExtra.includes(rl)) summaryExtra.push(rl);
      } else if (BOOL_COND_KEYS.includes(row.type)) {
        const line = `${row.type} ${String(row.value).toLowerCase() === "false" ? "False" : "True"}`;
        if (!summaryExtra.includes(line)) summaryExtra.push(line);
      } else if (row.type === "HasExplicitMod") {
        const mods = String(row.mods || "").trim();
        const line = row.count !== "" && row.count != null
          ? `HasExplicitMod ${row.op || ">="} ${Math.max(1, Math.round(Number(row.count)))} ${mods}`
          : `HasExplicitMod ${mods}`;
        if (mods && !summaryExtra.includes(line)) summaryExtra.push(line);
      } else if (row.type === "Raw") {
        const line = String(row.value || "").trim();
        if (line && !summaryExtra.includes(line)) summaryExtra.push(line);
      } else {
        const line = formatNumericCondLine(row.type, row.op || ">=", Number(row.value));
        if (!summaryExtra.includes(line)) summaryExtra.push(line);
      }
    });
    return { allBts, allCls, summaryExtra, summaryExact, summaryRarities };
  }

  function populateTabletFilters() {
    const kSel = $("tabletKindFilter");
    const curK = kSel.value;
    kSel.innerHTML = `
      <option value="">${escapeHtml(t("allTabletKinds"))}</option>
      <option value="unique_tablet">${escapeHtml(t("kindUniqueTablet"))}</option>
      <option value="whole_tablet">${escapeHtml(t("kindWholeTablet"))}</option>
      <option value="tablet_affix">${escapeHtml(t("kindTabletAffix"))}</option>
    `;
    if (curK) kSel.value = curK;

    const rMap = t("rarityMap");
    const rSel = $("tabletRarityFilter");
    const curR = rSel.value;
    rSel.innerHTML = `
      <option value="">${escapeHtml(t("allRarities"))}</option>
      <option value="unique">${escapeHtml(rMap.unique || "Unique")}</option>
      <option value="rare">${escapeHtml(rMap.rare || "Rare")}</option>
      <option value="magic">${escapeHtml(rMap.magic || "Magic")}</option>
      <option value="normal">${escapeHtml(rMap.normal || "Normal")}</option>
    `;
    if (curR) rSel.value = curR;

    const oSel = $("tabletOverrideFilter");
    const curO = oSel.value;
    oSel.innerHTML = `
      <option value="">${escapeHtml(t("allOverrides"))}</option>
      <option value="pinned">${escapeHtml(t("onlyPinned"))}</option>
    `;
    if (curO) oSel.value = curO;
  }

  function renderTabletGroupRowsHtml(groupKey, list, startIdx) {
    const overrides = state.config.tablet_overrides || {};
    const unit = state.config.display_unit || "d";
    const sortedTiers = getSortedTiers();
    const rMap = t("rarityMap");
    let globalIdx = startIdx;
    const rowsHtml = [];
    list.forEach((r) => {
      const idx = globalIdx++;
      const isSel = state.selectedTablets.has(r.id);
      const tier = resolveItemTier(r);
      const ov = overrides[r.id] || { mode: "auto", tier_id: tier ? tier.id : "" };
      const { primary, secondary } = formatItemPricePair(r, unit);
      const mainTitle = state.lang === "en" ? r.title_en : r.title_zh;
      const hoverTitle = state.lang === "en" ? r.title_zh : r.title_en;
      const subText = state.lang === "en" ? r.subtitle_en : r.subtitle_zh;
      const baseDisp = state.lang === "en" ? r.base_en : r.base_zh;
      const baseHover = state.lang === "en" ? r.base_zh : r.base_en;

      const kindTag =
        r.kind === "unique_tablet"
          ? `<span class="tag tag-gold">${escapeHtml(t("kindUniqueTablet"))}</span>`
          : r.kind === "whole_tablet"
          ? `<span class="tag tag-ok">${escapeHtml(t("kindWholeTablet"))}</span>`
          : `<span class="tag">${escapeHtml(t("kindTabletAffix"))}</span>`;

      const tierTag = tier
        ? `<span class="poe-drop-mini" style="${renderDropStyle(tier, 0.3)};cursor:pointer;" data-open-tier-kind="market" data-open-tier-id="${escapeHtml(
            tier.id
          )}" title="${escapeHtml(t("tipEditTierCard"))}">${escapeHtml(
            state.lang === "en" ? tier.name_en || tier.name_zh : tier.name_zh
          )}</span>`
        : `<span style="color:var(--text-muted);">-</span>`;

      const modeCls =
        ov.mode === "fixed_show" || ov.mode === "pin_tier"
          ? "mode-fixed-show"
          : ov.mode === "fixed_hide"
          ? "mode-fixed-hide"
          : "mode-auto";

      const tierPicker =
        ov.mode === "fixed_show" || ov.mode === "pin_tier"
          ? `<select class="select-cell" data-tablet-tier="${escapeHtml(r.id)}">
              ${sortedTiers
                .map(
                  (tr) =>
                    `<option value="${tr.id}" ${tr.id === (ov.tier_id || (tier && tier.id)) ? "selected" : ""}>${escapeHtml(
                      state.lang === "en" ? tr.name_en || tr.name_zh : tr.name_zh
                    )}</option>`
                )
                .join("")}
            </select>`
          : "";

      rowsHtml.push(`
      <tr class="${isSel ? "row-selected" : ""}" data-group-parent="${escapeHtml(groupKey)}">
        <td class="col-chk"><input type="checkbox" class="bulk-chk" data-bulk-kind="tablets" data-bulk-id="${escapeHtml(r.id)}" data-bulk-idx="${idx}" ${isSel ? "checked" : ""} /></td>
        <td class="row-idx">${idx + 1}</td>
        <td>
          <div style="display:flex;flex-direction:column;gap:3px;">
            ${kindTag}
            <span class="item-sub">${escapeHtml(rMap[r.rarity] || r.rarity)}</span>
          </div>
        </td>
        <td title="${escapeHtml(hoverTitle)}">
          <div class="item-title">${escapeHtml(mainTitle)}</div>
          ${subText ? `<div class="item-sub">${escapeHtml(subText)}</div>` : ""}
        </td>
        <td title="${escapeHtml(baseHover)}">${escapeHtml(baseDisp)}</td>
        <td>
          <div class="price-main">${escapeHtml(primary)}</div>
          <div class="price-sub">${escapeHtml(secondary)}</div>
        </td>
        <td>${tierTag}</td>
        <td>
          <div class="inline-pair" style="flex-wrap:wrap;">
            <select class="select-cell ${modeCls}" data-tablet-mode="${escapeHtml(r.id)}" title="${escapeHtml(t("tipItemOverride"))}">
              <option value="auto" ${ov.mode === "auto" ? "selected" : ""}>${escapeHtml(t("itemModeAuto"))}</option>
              <option value="fixed_show" ${ov.mode === "fixed_show" ? "selected" : ""}>${escapeHtml(t("itemModeFixedShow"))}</option>
              <option value="fixed_hide" ${ov.mode === "fixed_hide" ? "selected" : ""}>${escapeHtml(t("itemModeFixedHide"))}</option>
              <option value="pin_tier" ${ov.mode === "pin_tier" ? "selected" : ""}>${escapeHtml(t("itemModePinTier"))}</option>
            </select>
            ${tierPicker}
          </div>
        </td>
      </tr>`);
    });
    return rowsHtml.join("");
  }

  function renderTabletsTable() {
    const rows = buildUnifiedTabletRows();
    const overrides = state.config.tablet_overrides || {};
    const unit = state.config.display_unit || "d";

    if (!rows.length) {
      state.visibleTabletIds = [];
      state.groupItemsMap.tablets = new Map();
      state.groupBuckets.tablets = new Map();
      state.groupHasFilter.tablets = false;
      $("tabletsTableBody").innerHTML = `<tr><td colspan="8" style="text-align:center;padding:42px;color:var(--text-muted);">${escapeHtml(
        t("noTabletYet")
      )}</td></tr>`;
      $("tabletFilterMeta").textContent = "";
      updateGroupToggleButton("tablets", "btnToggleTabletGroups", [], false);
      updateBulkBarUI("tablets");
      return;
    }

    const q = ($("tabletSearch").value || "").trim().toLowerCase();
    const kindF = $("tabletKindFilter").value;
    const rarF = $("tabletRarityFilter").value;
    const ovF = $("tabletOverrideFilter").value;
    const hasActiveFilter = Boolean(q || kindF || rarF || ovF);
    state.groupHasFilter.tablets = hasActiveFilter;

    const filtered = rows.filter((r) => {
      if (kindF && r.kind !== kindF) return false;
      if (rarF && r.rarity !== rarF) return false;
      const ov = overrides[r.id] || { mode: "auto" };
      if (ovF === "pinned" && (!ov.mode || ov.mode === "auto")) return false;
      if (q && !`${r.title_zh} ${r.title_en} ${r.subtitle_zh} ${r.subtitle_en} ${r.base_zh} ${r.base_en}`.toLowerCase().includes(q)) {
        return false;
      }
      return true;
    });

    const kindDefs = [
      { key: "unique_tablet", label: t("kindUniqueTablet") },
      { key: "whole_tablet", label: t("kindWholeTablet") },
      { key: "tablet_affix", label: t("kindTabletAffix") },
    ];
    const kindBuckets = new Map();
    filtered.forEach((r) => {
      if (!kindBuckets.has(r.kind)) kindBuckets.set(r.kind, []);
      kindBuckets.get(r.kind).push(r);
    });
    const presentGroups = kindDefs.filter((kd) => (kindBuckets.get(kd.key) || []).length > 0);
    const groupKeys = presentGroups.map((g) => g.key);

    if (!state.expandedGroupsInited.tablets && groupKeys.length) {
      state.expandedGroups.tablets.add(groupKeys[0]);
      state.expandedGroupsInited.tablets = true;
    }

    const orderedVisibleIds = [];
    const grpMap = new Map();
    const bucketMeta = new Map();
    let runIdx = 0;
    presentGroups.forEach((g) => {
      const list = kindBuckets.get(g.key) || [];
      const ids = list.map((x) => x.id);
      grpMap.set(g.key, ids);
      bucketMeta.set(g.key, { list, startIdx: runIdx });
      runIdx += list.length;
      orderedVisibleIds.push(...ids);
    });
    state.groupItemsMap.tablets = grpMap;
    state.groupBuckets.tablets = bucketMeta;
    state.visibleTabletIds = orderedVisibleIds;
    $("tabletFilterMeta").textContent = t("countRowsFmt", { n: filtered.length });
    updateGroupToggleButton("tablets", "btnToggleTabletGroups", groupKeys, hasActiveFilter);

    if (!presentGroups.length) {
      $("tabletsTableBody").innerHTML = `<tr><td colspan="8" style="text-align:center;padding:36px;color:var(--text-muted);">${escapeHtml(
        t("selectNoMatch")
      )}</td></tr>`;
      updateBulkBarUI("tablets");
      return;
    }

    const htmlParts = [];
    presentGroups.forEach((g) => {
      const { list, startIdx } = bucketMeta.get(g.key);
      const isExpanded = hasActiveFilter || state.expandedGroups.tablets.has(g.key);
      const topRow = list[0];
      const topPriceText = topRow ? formatItemPricePair(topRow, unit).primary : "-";
      let selCnt = 0;
      list.forEach((r) => {
        if (state.selectedTablets.has(r.id)) selCnt++;
      });

      htmlParts.push(`
        <tr class="group-header-row ${isExpanded ? "" : "collapsed"}" data-group-toggle="tablets" data-group-key="${escapeHtml(g.key)}">
          <td class="col-chk"><input type="checkbox" class="bulk-chk" data-group-chk="tablets" data-group-key="${escapeHtml(g.key)}" ${
        selCnt === list.length && list.length > 0 ? "checked" : ""
      } title="${escapeHtml(t("tipSelectAllVisible"))}" /></td>
          <td colspan="7" class="group-header-cell">
            <div class="group-header-inner">
              <div class="group-header-left">
                <span class="group-chevron">▾</span>
                <span class="group-title">${escapeHtml(g.label)}</span>
                <span class="group-count-pill">${escapeHtml(t("groupCountFmt", { n: list.length }))}</span>
                <span class="tag">${escapeHtml(t("groupTopPriceFmt", { price: topPriceText }))}</span>
                <span class="tag tag-gold ${selCnt > 0 ? "" : "hidden"}" data-group-sel-badge="${escapeHtml(g.key)}">${
        selCnt > 0 ? escapeHtml(t("groupSelectedFmt", { n: selCnt })) : ""
      }</span>
              </div>
              <div class="group-header-right">
                <span data-group-hint="1">${escapeHtml(isExpanded ? t("groupClickCollapseHint") : t("groupClickExpandHint"))}</span>
              </div>
            </div>
          </td>
        </tr>`);

      if (isExpanded) {
        htmlParts.push(renderTabletGroupRowsHtml(g.key, list, startIdx));
      }
    });

    $("tabletsTableBody").innerHTML = htmlParts.join("");
    updateBulkBarUI("tablets");
    if (window.KaKaSelect) window.KaKaSelect.sync($("tabletsTableBody"));
    syncTableStickyHeaderHeight();
  }

  /* ---- SUBVIEW 1B-2: Unique Equipment (Unified Cutoffs + Per-Row Controls) ---- */
  function getUniqueItemsList() {
    if (state.prices && Array.isArray(state.prices.unique_items) && state.prices.unique_items.length) {
      return state.prices.unique_items;
    }
    return Array.isArray(state.offlineUniqueItems) ? state.offlineUniqueItems : [];
  }

  function cleanupUniqueOverride(baseEn) {
    const map = state.config && state.config.unique_overrides;
    if (!map || !map[baseEn]) return;
    if (!hasAnyMarketOverride(map[baseEn])) {
      delete map[baseEn];
    }
  }

  function pickUniqueAutoSound(entry, tier) {
    const tid = String((tier && tier.id) || "");
    const vl = String((tier && tier.voice_level) || "").toLowerCase();
    const grp = String((entry && entry.group) || "");
    const cls = String((entry && entry.cls) || "").toLowerCase();
    let cand = (tier && tier.sound_file) || "传奇装备.mp3";
    if (grp === "珠宝" || cls === "jewels") {
      cand = "传奇珠宝.mp3";
    } else if (cls === "charms") {
      cand = "传奇咒符.mp3";
    } else if (["life flasks", "mana flasks", "flasks", "flask"].includes(cls)) {
      cand = "传奇药剂.mp3";
    } else if (cls === "relics" || grp === "圣物") {
      cand = "传奇遗物.mp3";
    } else if (["utier_d30", "utier_d10", "tier_d100", "tier_d30", "tier_d10"].includes(tid) || ["jackpot", "ultra"].includes(vl)) {
      cand = "超级传奇.mp3";
    } else if (["utier_d1", "tier_d1"].includes(tid) || vl === "high") {
      cand = "高级传奇.mp3";
    } else if (["utier_c1", "tier_c1"].includes(tid) || vl === "mid") {
      cand = "进阶传奇.mp3";
    } else {
      cand = (tier && tier.sound_file) || "传奇装备.mp3";
    }
    const avail = state.soundFiles || [];
    if (!avail.length || avail.includes(cand)) return cand;
    for (const fb of ["传奇装备.mp3", "进阶传奇.mp3", "高级传奇.mp3", "超级传奇.mp3"]) {
      if (avail.includes(fb)) return fb;
    }
    return "";
  }

  const LEGACY_TO_UNIQUE_TIER = {
    utier_d30: "utier_d10",
    tier_d100: "utier_d10",
    tier_d30: "utier_d10",
    tier_d10: "utier_d10",
    tier_d1: "utier_d1",
    tier_c1: "utier_c1",
    tier_low: "utier_low",
  };

  function lookupUniqueTier(tid, tierById) {
    if (!tid) return null;
    if (tierById.has(tid)) return tierById.get(tid);
    const mapped = LEGACY_TO_UNIQUE_TIER[tid];
    return mapped && tierById.has(mapped) ? tierById.get(mapped) : null;
  }

  function resolveUniqueAutoTier(entry, sortedTiers, tierById) {
    if (!sortedTiers.length) return null;
    if (entry && (entry.price_e != null || entry.price_d != null || entry.price_c != null)) {
      return resolveUniquePriceTier(entry) || sortedTiers[sortedTiers.length - 1];
    }
    const fbId = String((entry && entry.fallback_tier_id) || "utier_low");
    return lookupUniqueTier(fbId, tierById) || sortedTiers[sortedTiers.length - 1];
  }

  function resolveUniqueEffectiveTier(entry, ov, sortedTiers, tierById, tierRank) {
    const autoTier = resolveUniqueAutoTier(entry, sortedTiers, tierById);
    if (!ov) return autoTier;
    const floorId = String(ov.min_tier_id || ov.tier_id || "").trim();
    const floorTier = floorId ? lookupUniqueTier(floorId, tierById) : null;
    if (!floorTier) return autoTier;
    if (ov.mode === "pin_tier") return floorTier;
    if (!autoTier) return floorTier;
    const autoIdx = tierRank.has(autoTier.id) ? tierRank.get(autoTier.id) : sortedTiers.length;
    const floorIdx = tierRank.has(floorTier.id) ? tierRank.get(floorTier.id) : sortedTiers.length;
    return floorIdx < autoIdx ? floorTier : autoTier;
  }

  function resolveUniqueEffectiveSound(entry, effTier, ov) {
    const autoFile = pickUniqueAutoSound(entry, effTier);
    const tierMode = String((effTier && effTier.sound_mode) || "keep").toLowerCase();
    const effectiveAuto =
      tierMode === "none" ? "" : tierMode === "custom" ? String((effTier && effTier.sound_file) || "") : autoFile;
    const ovSm = String((ov && ov.sound_mode) || "auto").toLowerCase();
    if (ovSm === "none") {
      return { selectValue: "__none__", effectiveFile: "", autoFile: effectiveAuto, isCustom: true, isMuted: true };
    }
    if (ovSm === "custom" && ov && ov.sound_file) {
      return {
        selectValue: ov.sound_file,
        effectiveFile: ov.sound_file,
        autoFile: effectiveAuto,
        isCustom: true,
        isMuted: false,
      };
    }
    return {
      selectValue: "__auto__",
      effectiveFile: effectiveAuto,
      autoFile: effectiveAuto,
      isCustom: false,
      isMuted: !effectiveAuto,
    };
  }

  function getUniqueStageState(entry, activeStages) {
    const baseEn = entry.base_en;
    const ov = ((state.config && state.config.unique_overrides) || {})[baseEn] || null;
    const mode = ov ? String(ov.mode || "auto") : "auto";
    const isFixedHide = mode === "fixed_hide";
    const isFixedShow = mode === "fixed_show" || mode === "pin_tier";
    const isManualStage = mode === "stage_select" && Boolean(ov && ov.stages);
    const isUserManual = isFixedHide || isFixedShow || isManualStage;
    const hasPrice = entry.price_e != null || entry.price_d != null;
    const effE = hasPrice ? getItemPriceExalted(entry) : 0;
    const fbTid = String(entry.fallback_tier_id || "utier_low");
    const fbNorm = LEGACY_TO_UNIQUE_TIER[fbTid] || fbTid;
    const defStages = entry.default_stages || {};
    const stages = {};
    activeStages.forEach((s) => {
      const eff = getStageEffectiveCutoff(s);
      if (isStrictPriceStage(s)) {
        if (hasPrice) {
          stages[s.id] = eff.cutoffE <= 0 || effE >= eff.cutoffE;
        } else {
          stages[s.id] = eff.cutoffE <= 0 || ["utier_d30", "utier_d10", "utier_d1"].includes(fbNorm);
        }
      } else if (isFixedHide) {
        stages[s.id] = false;
      } else if (isFixedShow) {
        stages[s.id] = true;
      } else if (isManualStage && s.id in ov.stages) {
        stages[s.id] = Boolean(ov.stages[s.id]);
      } else if (hasPrice) {
        stages[s.id] = eff.cutoffE <= 0 || effE >= eff.cutoffE;
      } else {
        stages[s.id] = s.id in defStages ? Boolean(defStages[s.id]) : eff.cutoffE <= 0;
      }
    });
    const hasAnyHidden = activeStages.some((s) => !stages[s.id]);
    const floorId = ov ? String(ov.min_tier_id || ov.tier_id || "") : "";
    const hasCustomMedia = Boolean(
      ov &&
        (ov.minimap_override ||
          String(ov.sound_mode || "auto").toLowerCase() === "none" ||
          (String(ov.sound_mode || "auto").toLowerCase() === "custom" && ov.sound_file))
    );
    return { ov, stages, isUserManual, isFixedHide, hasPrice, hasAnyHidden, floorId, hasCustomMedia };
  }

  function buildUniqueStageCellInnerHtml(entry, stInfo, activeStages, unit) {
    const baseEn = entry.base_en;
    const priceLabel = stInfo.hasPrice ? formatItemPricePair(entry, unit).primary : t("statusNoData");
    const pills = activeStages
      .map((s) => {
        const on = Boolean(stInfo.stages[s.id]);
        const strict = isStrictPriceStage(s);
        const stName = getStageDisplayName(s);
        const eff = getStageEffectiveCutoff(s);
        let tip = "";
        if (strict) {
          if (eff.cutoffE <= 0) {
            tip = t("marketStageStrictAllTipFmt", { stage: stName });
          } else if (stInfo.hasPrice) {
            tip = on
              ? t("marketStageStrictShowTipFmt", { stage: stName, price: priceLabel, cutoff: eff.label })
              : t("marketStageStrictHideTipFmt", { stage: stName, price: priceLabel, cutoff: eff.label });
          } else if (on) {
            tip = t("uniqueStageStrictProtectedTipFmt", { stage: stName });
          } else {
            tip = t("marketStageStrictNoPriceTipFmt", { stage: stName });
          }
          return `<button type="button" class="stage-pill ${on ? "on" : "off"} strict-locked" data-strict-stage="1" data-stage-id="${escapeHtml(
            s.id
          )}" title="${escapeHtml(tip)}" disabled>${escapeHtml(getStageShortLabel(s))}</button>`;
        }
        if (stInfo.isUserManual) {
          tip = t("marketStageManualTipFmt", { stage: stName, act: on ? t("actionShow") : t("actionHide") });
        } else if (stInfo.hasPrice) {
          if (eff.cutoffE <= 0) {
            tip = t("marketStageLiveAllTipFmt", { stage: stName });
          } else {
            tip = on
              ? t("marketStageLiveShowTipFmt", { stage: stName, price: priceLabel, cutoff: eff.label })
              : t("marketStageLiveHideTipFmt", { stage: stName, price: priceLabel, cutoff: eff.label });
          }
        } else {
          tip = on
            ? t("uniqueStageDefaultShowTipFmt", { stage: stName })
            : t("uniqueStageDefaultHideTipFmt", { stage: stName });
        }
        return `<button type="button" class="stage-pill ${on ? "on" : "off"}" data-unique-stage="${escapeHtml(
          baseEn
        )}" data-stage-id="${escapeHtml(s.id)}" title="${escapeHtml(tip)}" ${
          state.serverStopped ? "disabled" : ""
        }>${escapeHtml(getStageShortLabel(s))}</button>`;
      })
      .join("");
    const badgeHtml = stInfo.isUserManual
      ? `<span class="stage-mode-tag is-manual" title="${escapeHtml(t("tipStageModeManual"))}">${escapeHtml(
          t("stageModeManualTag")
        )}</span><button type="button" class="btn-reset-auto" data-unique-reset-auto="${escapeHtml(
          baseEn
        )}" title="${escapeHtml(t("tipResetItemAuto"))}" ${state.serverStopped ? "disabled" : ""}>↺</button>`
      : "";
    return `<div class="stage-pills">${pills}</div>${badgeHtml}`;
  }

  function populateUniqueFilters() {
    const grpSel = $("uniqueGroupFilter");
    if (!grpSel) return;
    const curGrp = grpSel.value;
    const groups = state.uniqueGroupOrder || ["饰品", "腰带", "珠宝", "药剂与咒符", "圣物", "武器", "副手", "护甲"];
    grpSel.innerHTML = [
      `<option value="">${escapeHtml(t("uniqueAllGroups"))}</option>`,
      ...groups.map((g) => `<option value="${escapeHtml(g)}">${escapeHtml(g)}</option>`),
    ].join("");
    grpSel.value = curGrp;

    const tierSel = $("uniqueTierFilter");
    const curTier = tierSel.value;
    const sortedTiers = getSortedUniqueTiers();
    tierSel.innerHTML = [
      `<option value="">${escapeHtml(t("allTiers"))}</option>`,
      ...sortedTiers.map(
        (tr) => `<option value="${tr.id}">${escapeHtml(state.lang === "en" ? tr.name_en || tr.name_zh : tr.name_zh)}</option>`
      ),
    ].join("");
    tierSel.value = curTier;

    const ovSel = $("uniqueOverrideFilter");
    const curOv = ovSel.value;
    ovSel.innerHTML = `
      <option value="">${escapeHtml(t("allOverrides"))}</option>
      <option value="priced_only">${escapeHtml(t("uniqueFilterPricedOnly"))}</option>
      <option value="multi_base">${escapeHtml(t("uniqueFilterMultiBase"))}</option>
      <option value="manual_stage">${escapeHtml(t("onlyManualStage"))}</option>
      <option value="has_hidden">${escapeHtml(t("onlyHasHidden"))}</option>
      <option value="all_shown">${escapeHtml(t("onlyAllShown"))}</option>
      <option value="has_floor">${escapeHtml(t("onlyHasFloor"))}</option>
      <option value="custom_media">${escapeHtml(t("onlyCustomMedia"))}</option>`;
    ovSel.value = curOv;
  }

  function buildUniqueRenderContext() {
    const unit = state.config.display_unit || "d";
    const sortedTiers = getSortedUniqueTiers();
    const tierById = new Map(sortedTiers.map((tr) => [tr.id, tr]));
    const tierRank = new Map(sortedTiers.map((tr, i) => [tr.id, i]));
    const activeStages = getConfiguredStages();
    const sizeShortMap = t("minimapSizeShort") || { "": "-", "0": "L", "1": "M", "2": "S" };
    return { unit, sortedTiers, tierById, tierRank, activeStages, sizeShortMap };
  }

  function renderUniqueGroupRowsHtml(grp, list, startIdx, ctx) {
    const { unit, sortedTiers, tierById, tierRank, activeStages, sizeShortMap } = ctx;
    const rowsHtml = [];
    let globalIdx = startIdx;
    list.forEach((entry) => {
      const idx = globalIdx++;
      const baseEn = entry.base_en;
      const isSel = state.selectedUniques.has(baseEn);
      const stInfo = getUniqueStageState(entry, activeStages);
      const ov = stInfo.ov || { mode: "auto" };
      const autoTier = resolveUniqueAutoTier(entry, sortedTiers, tierById);
      const effTier = resolveUniqueEffectiveTier(entry, ov, sortedTiers, tierById, tierRank);

      const { primary: pMain, secondary: pSub } = formatItemPricePair(entry, unit);
      const priceHtml = `<div class="price-main">${escapeHtml(pMain)}</div><div class="price-sub">${escapeHtml(pSub)}</div>`;

      const displayTier = effTier || autoTier;
      const tierTag = displayTier
        ? `<span class="poe-drop-mini" style="${renderDropStyle(displayTier, 0.3)};cursor:pointer;" data-open-tier-kind="uniques" data-open-tier-id="${escapeHtml(
            displayTier.id
          )}" title="${escapeHtml(t("tipEditTierCard"))}">${escapeHtml(
            state.lang === "en" ? displayTier.name_en || displayTier.name_zh : displayTier.name_zh
          )}</span>`
        : `<span style="color:var(--text-muted);">-</span>`;

      const soundInfo = resolveUniqueEffectiveSound(entry, displayTier, ov);
      const soundCls = soundInfo.isCustom
        ? soundInfo.isMuted
          ? "sound-muted-override"
          : "sound-custom-override"
        : "";
      const soundSelectedLabel =
        soundInfo.selectValue === "__auto__"
          ? soundInfo.autoFile
            ? t("marketSoundAutoFmt", { name: soundInfo.autoFile })
            : t("marketSoundAutoMute")
          : soundInfo.selectValue === "__none__"
          ? t("marketSoundMute")
          : soundInfo.selectValue;

      const mmInfo = resolveMarketEffectiveMinimap(displayTier, ov, "");
      const hasMm = mmInfo.size !== "";
      const mmSvg = renderMinimapIconSvg(mmInfo.shape || "Star", mmInfo.color || "Yellow", mmInfo.size, 15);
      const mmShort = mmInfo.isCustom ? sizeShortMap[mmInfo.size] || "-" : t("marketMinimapInheritTag");
      const mmTip = `${t("tipMarketMinimapBtn")} (${
        mmInfo.isCustom
          ? formatMinimapSummaryText(mmInfo.size, mmInfo.color, mmInfo.shape)
          : `${t("marketMinimapInheritedStatus")} · ${formatMinimapSummaryText(mmInfo.size, mmInfo.color, mmInfo.shape)}`
      })`;

      const stageCellInnerHtml = buildUniqueStageCellInnerHtml(entry, stInfo, activeStages, unit);

      const curFloor = stInfo.floorId;
      const floorOpts = [
        `<option value="" ${!curFloor ? "selected" : ""}>${escapeHtml(t("marketFloorTierAuto"))}</option>`,
        ...sortedTiers.map((tr) => {
          const nm = state.lang === "en" ? tr.name_en || tr.name_zh : tr.name_zh;
          const shortNm = nm.split(" ")[0];
          return `<option value="${tr.id}" ${tr.id === curFloor ? "selected" : ""}>${escapeHtml(
            t("marketFloorTierFmt", { name: shortNm })
          )}</option>`;
        }),
      ].join("");

      const topUniqueName =
        state.lang === "en"
          ? entry.top_unique_en || entry.base_en
          : entry.top_unique_zh || entry.base_zh || entry.base_en;
      const baseSubLabel =
        state.lang === "en"
          ? `${entry.base_en}${entry.cls ? ` · ${entry.cls}` : ""}`
          : `${entry.base_zh || entry.base_en} (${entry.base_en})${entry.cls_zh ? ` · ${entry.cls_zh}` : ""}`;
      const uList = Array.isArray(entry.uniques) ? entry.uniques : [];
      const uHover = uList
        .map((u) => {
          const nm = state.lang === "en" ? u.u_en || u.u_zh : u.u_zh || u.u_en;
          const pStr = u.price_e != null ? ` (${formatItemPricePair(u, unit).primary})` : "";
          return `• ${nm}${pStr}`;
        })
        .join("\n");
      const fullTitleHover = `${baseSubLabel}${uHover ? `\n${uHover}` : ""}`;

      rowsHtml.push(`
      <tr class="${isSel ? "row-selected" : ""}" data-group-parent="${escapeHtml(grp)}" data-unique-base="${escapeHtml(baseEn)}">
        <td class="col-chk"><input type="checkbox" class="bulk-chk" data-bulk-kind="uniques" data-bulk-id="${escapeHtml(
          baseEn
        )}" data-bulk-idx="${idx}" ${isSel ? "checked" : ""} /></td>
        <td class="row-idx">${idx + 1}</td>
        <td>
          <div class="unique-name-cell" title="${escapeHtml(fullTitleHover)}">
            ${
              entry.icon
                ? `<img class="item-icon" src="${escapeHtml(entry.icon)}" referrerpolicy="no-referrer" loading="lazy" alt="" onerror="this.style.visibility='hidden';" />`
                : ""
            }
            <div class="unique-name-text">
              <div class="unique-top-line">
                <span class="unique-title">${escapeHtml(topUniqueName)}</span>
                ${
                  (entry.unique_count || uList.length) > 1
                    ? `<span class="unique-multi-pill">${escapeHtml(
                        t("uniqueSharedBaseFmt", { n: entry.unique_count || uList.length })
                      )}</span>`
                    : ""
                }
              </div>
              <div class="unique-base-sub">${escapeHtml(baseSubLabel)}</div>
            </div>
          </div>
        </td>
        <td>${priceHtml}</td>
        <td>${tierTag}</td>
        <td><div class="stage-pills-wrap">${stageCellInnerHtml}</div></td>
        <td>
          <div class="market-media-cell">
            <button type="button" class="minimap-trigger-btn ${hasMm ? "has-icon" : ""} ${
        mmInfo.isCustom ? "is-custom-override" : "is-inherited"
      }" data-unique-minimap="${escapeHtml(baseEn)}" title="${escapeHtml(mmTip)}">${mmSvg}<span>${escapeHtml(
        mmShort
      )}</span></button>
            <select class="select-cell market-sound-select ${soundCls}" data-unique-sound="${escapeHtml(
        baseEn
      )}" data-lazy-options="market-sound" data-auto-sound="${escapeHtml(
        soundInfo.autoFile || ""
      )}" title="${escapeHtml(t("tipMarketSoundSelect"))}">${buildLazyOptionHtml(
        soundInfo.selectValue,
        soundSelectedLabel
      )}</select>
            <button class="btn-play" type="button" data-play-sound="${escapeHtml(
              soundInfo.effectiveFile || ""
            )}" title="${escapeHtml(t("tipPlaySoundBtn"))}" ${soundInfo.effectiveFile ? "" : "disabled"}>${escapeHtml(
        t("btnPlay")
      )}</button>
          </div>
        </td>
        <td>
          <select class="select-cell market-floor-select ${curFloor ? "mode-stage-select" : ""}" data-unique-floor-tier="${escapeHtml(
        baseEn
      )}" title="${escapeHtml(t("tipUniqueFloorTier"))}">${floorOpts}</select>
        </td>
      </tr>`);
    });
    return rowsHtml.join("");
  }

  function refreshUniqueRowStageCellInPlace(tr, entry) {
    if (!tr || !entry) return;
    const activeStages = getConfiguredStages();
    const unit = state.config.display_unit || "d";
    const stInfo = getUniqueStageState(entry, activeStages);
    const wrap = tr.querySelector(".stage-pills-wrap");
    if (wrap) {
      wrap.innerHTML = buildUniqueStageCellInnerHtml(entry, stInfo, activeStages, unit);
    }
  }

  function renderUniquesTable() {
    renderUniqueCutoffSidebar();
    const tbody = $("uniquesTableBody");
    if (!tbody) return;
    const items = getUniqueItemsList();
    const ctx = buildUniqueRenderContext();
    const { unit, sortedTiers, tierById, tierRank, activeStages } = ctx;

    if (!items.length) {
      state.visibleUniqueIds = [];
      state.groupItemsMap.uniques = new Map();
      state.groupBuckets.uniques = new Map();
      state.groupHasFilter.uniques = false;
      tbody.innerHTML = `<tr><td colspan="8" style="text-align:center;padding:42px;color:var(--text-muted);">${escapeHtml(
        t("uniqueNoDataYet")
      )}</td></tr>`;
      if ($("uniqueFilterMeta")) $("uniqueFilterMeta").textContent = "";
      updateGroupToggleButton("uniques", "btnToggleUniqueGroups", [], false);
      updateBulkBarUI("uniques");
      return;
    }

    const q = (($("uniqueSearch") && $("uniqueSearch").value) || "").trim().toLowerCase();
    const grpF = ($("uniqueGroupFilter") && $("uniqueGroupFilter").value) || "";
    const tierF = ($("uniqueTierFilter") && $("uniqueTierFilter").value) || "";
    const ovF = ($("uniqueOverrideFilter") && $("uniqueOverrideFilter").value) || "";
    const hasActiveFilter = Boolean(q || grpF || tierF || ovF);
    state.groupHasFilter.uniques = hasActiveFilter;

    const filtered = items.filter((entry) => {
      if (grpF && entry.group !== grpF) return false;
      const stInfo = getUniqueStageState(entry, activeStages);
      if (ovF === "priced_only" && !stInfo.hasPrice) return false;
      if (ovF === "multi_base" && (entry.unique_count || (entry.uniques || []).length) <= 1) return false;
      if (ovF === "manual_stage" && !stInfo.isUserManual) return false;
      if (ovF === "has_hidden" && !stInfo.hasAnyHidden) return false;
      if (ovF === "all_shown" && stInfo.hasAnyHidden) return false;
      if (ovF === "has_floor" && !stInfo.floorId) return false;
      if (ovF === "custom_media" && !stInfo.hasCustomMedia) return false;
      const effTier = resolveUniqueEffectiveTier(entry, stInfo.ov, sortedTiers, tierById, tierRank);
      if (tierF && (!effTier || effTier.id !== tierF)) return false;
      if (q) {
        const uHay = (entry.uniques || []).map((u) => `${u.u_zh || ""} ${u.u_en || ""}`).join(" ");
        const hay = `${entry.base_zh || ""} ${entry.base_en || ""} ${entry.cls_zh || ""} ${entry.cls || ""} ${
          entry.group || ""
        } ${uHay}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    const groupOrder = state.uniqueGroupOrder || ["饰品", "腰带", "珠宝", "药剂与咒符", "圣物", "武器", "副手", "护甲"];
    const grpBuckets = new Map();
    filtered.forEach((entry) => {
      const g = entry.group || "护甲";
      if (!grpBuckets.has(g)) grpBuckets.set(g, []);
      grpBuckets.get(g).push(entry);
    });
    const sortedGroups = Array.from(grpBuckets.keys()).sort((a, b) => {
      const ia = groupOrder.indexOf(a);
      const ib = groupOrder.indexOf(b);
      if (ia >= 0 && ib >= 0) return ia - ib;
      if (ia >= 0) return -1;
      if (ib >= 0) return 1;
      return a.localeCompare(b);
    });

    if (!state.expandedGroupsInited.uniques && sortedGroups.length) {
      state.expandedGroups.uniques.add(sortedGroups[0]);
      state.expandedGroupsInited.uniques = true;
    }

    const orderedVisibleIds = [];
    const grpMap = new Map();
    const bucketMeta = new Map();
    let runIdx = 0;
    sortedGroups.forEach((g) => {
      const list = grpBuckets.get(g) || [];
      const ids = list.map((x) => x.base_en);
      grpMap.set(g, ids);
      bucketMeta.set(g, { list, startIdx: runIdx });
      runIdx += list.length;
      orderedVisibleIds.push(...ids);
    });
    state.groupItemsMap.uniques = grpMap;
    state.groupBuckets.uniques = bucketMeta;
    state.visibleUniqueIds = orderedVisibleIds;
    if ($("uniqueFilterMeta")) {
      $("uniqueFilterMeta").textContent = t("countRowsFmt", { n: countDistinctUniques(filtered) });
    }
    updateGroupToggleButton("uniques", "btnToggleUniqueGroups", sortedGroups, hasActiveFilter);

    if (!sortedGroups.length) {
      tbody.innerHTML = `<tr><td colspan="8" style="text-align:center;padding:36px;color:var(--text-muted);">${escapeHtml(
        t("selectNoMatch")
      )}</td></tr>`;
      updateBulkBarUI("uniques");
      return;
    }

    const htmlParts = [];
    sortedGroups.forEach((g) => {
      const { list, startIdx } = bucketMeta.get(g);
      const isExpanded = hasActiveFilter || state.expandedGroups.uniques.has(g);
      const topPriced = list.find((x) => x.price_e != null || x.price_d != null);
      const topPriceText = topPriced ? formatItemPricePair(topPriced, unit).primary : t("statusNoData");
      let selCnt = 0;
      let manualCnt = 0;
      list.forEach((entry) => {
        if (state.selectedUniques.has(entry.base_en)) selCnt++;
        if (getUniqueStageState(entry, activeStages).isUserManual) manualCnt++;
      });

      htmlParts.push(`
        <tr class="group-header-row ${isExpanded ? "" : "collapsed"}" data-group-toggle="uniques" data-group-key="${escapeHtml(g)}">
          <td class="col-chk"><input type="checkbox" class="bulk-chk" data-group-chk="uniques" data-group-key="${escapeHtml(g)}" ${
        selCnt === list.length && list.length > 0 ? "checked" : ""
      } title="${escapeHtml(t("tipSelectAllVisible"))}" /></td>
          <td colspan="7" class="group-header-cell">
            <div class="group-header-inner">
              <div class="group-header-left">
                <span class="group-chevron">▾</span>
                <span class="group-title">${escapeHtml(g)}</span>
                <span class="group-count-pill">${escapeHtml(t("groupCountFmt", { n: countDistinctUniques(list) }))}</span>
                <span class="tag">${escapeHtml(t("groupTopPriceFmt", { price: topPriceText }))}</span>
                ${
                  manualCnt > 0
                    ? `<span class="group-manual-pill">${escapeHtml(t("groupManualCountFmt", { n: manualCnt }))}</span>`
                    : ""
                }
                <span class="tag tag-gold ${selCnt > 0 ? "" : "hidden"}" data-group-sel-badge="${escapeHtml(g)}">${
        selCnt > 0 ? escapeHtml(t("groupSelectedFmt", { n: selCnt })) : ""
      }</span>
              </div>
              <div class="group-header-right">
                <span class="group-toggle-hint" data-group-hint="1">${escapeHtml(
                  isExpanded ? t("groupClickCollapseHint") : t("groupClickExpandHint")
                )}</span>
              </div>
            </div>
          </td>
        </tr>`);

      if (isExpanded) {
        htmlParts.push(renderUniqueGroupRowsHtml(g, list, startIdx, ctx));
      }
    });

    tbody.innerHTML = htmlParts.join("");
    updateBulkBarUI("uniques");
    if (window.KaKaSelect) window.KaKaSelect.sync(tbody);
    syncTableStickyHeaderHeight();
  }

  /* ---- SUBVIEW 1C: Filter Rules Table & Unified AND/OR Condition Builder Helpers ---- */
  const NUMERIC_COND_SPECS = {
    StackSize: { min: 1, max: 999999, defaultOp: ">=", defaultVal: 5 },
    ItemLevel: { min: 1, max: 100, defaultOp: ">=", defaultVal: 82 },
    Quality: { min: 0, max: 100, defaultOp: ">=", defaultVal: 15 },
    Sockets: { min: 0, max: 6, defaultOp: ">=", defaultVal: 2 },
    AreaLevel: { min: 1, max: 100, defaultOp: "<", defaultVal: 65 },
    WaystoneTier: { min: 1, max: 16, defaultOp: ">=", defaultVal: 15 },
    UnidentifiedItemTier: { min: 1, max: 5, defaultOp: ">=", defaultVal: 4 },
    HasExplicitMod: { min: 1, max: 6, defaultOp: ">=", defaultVal: 2 },
    Width: { min: 1, max: 4, defaultOp: "==", defaultVal: 1 },
    Height: { min: 1, max: 4, defaultOp: "==", defaultVal: 2 },
  };

  const BOOL_COND_KEYS = ["Corrupted", "Identified", "Mirrored", "TwiceCorrupted", "IsVaalUnique"];
  const COND_TYPE_ORDER = [
    "BaseType",
    "Class",
    "Rarity",
    "ItemLevel",
    "StackSize",
    "Quality",
    "Sockets",
    "UnidentifiedItemTier",
    "AreaLevel",
    "WaystoneTier",
    "Width",
    "Height",
    "Corrupted",
    "Identified",
    "Mirrored",
    "TwiceCorrupted",
    "IsVaalUnique",
    "HasExplicitMod",
    "Raw",
  ];
  const NUMERIC_OPS = [
    { val: ">=", label: "≥" },
    { val: "<=", label: "≤" },
    { val: "==", label: "=" },
    { val: ">", label: ">" },
    { val: "<", label: "<" },
  ];

  function createDefaultCondRow(type = "BaseType", logic = "AND") {
    if (type === "BaseType") return { logic, type: "BaseType", values: [], exact: true };
    if (type === "Class") return { logic, type: "Class", values: [] };
    if (type === "Rarity") return { logic, type: "Rarity", values: ["Rare"] };
    if (BOOL_COND_KEYS.includes(type)) return { logic, type, value: "True" };
    if (type === "HasExplicitMod") return { logic, type: "HasExplicitMod", op: ">=", count: 1, mods: "" };
    if (type === "Raw") return { logic, type: "Raw", value: "" };
    const spec = NUMERIC_COND_SPECS[type] || { defaultOp: ">=", defaultVal: 1 };
    return { logic, type, op: spec.defaultOp || ">=", value: spec.defaultVal ?? 1 };
  }

  function parseRuleToConditionRows(rule) {
    if (Array.isArray(rule.condition_rows) && rule.condition_rows.length) {
      return rule.condition_rows.map((row, idx) => ({
        logic: idx === 0 ? "AND" : String(row.logic || "AND").toUpperCase() === "OR" ? "OR" : "AND",
        type: String(row.type || "Raw"),
        op: row.op || ">=",
        value: row.value !== undefined ? row.value : "",
        values: Array.isArray(row.values) ? [...row.values] : [],
        exact: row.exact !== undefined ? Boolean(row.exact) : true,
        count: row.count !== undefined ? row.count : "",
        mods: row.mods !== undefined ? String(row.mods) : "",
      }));
    }

    const rows = [];
    const classes = (rule.classes || []).filter((c) => String(c || "").trim());
    if (classes.length) {
      rows.push({ logic: "AND", type: "Class", values: [...classes] });
    }
    const baseTypes = (rule.base_types || []).filter((b) => String(b || "").trim());
    if (baseTypes.length) {
      rows.push({ logic: "AND", type: "BaseType", values: [...baseTypes], exact: Boolean(rule.base_type_exact) });
    }

    let rarityAdded = false;
    if (Array.isArray(rule.rarities) && rule.rarities.length > 0 && rule.rarities.length < 4) {
      rows.push({ logic: "AND", type: "Rarity", values: [...rule.rarities] });
      rarityAdded = true;
    }

    (rule.extra_conditions || []).forEach((line) => {
      const s = String(line || "").trim();
      if (!s) return;
      const parsedRar = parseRarityLineToList(s);
      if (parsedRar) {
        if (!rarityAdded && parsedRar.length < 4) {
          rows.push({ logic: "AND", type: "Rarity", values: parsedRar });
          rarityAdded = true;
        }
        return;
      }
      const mBool = s.match(/^(Corrupted|Identified|Mirrored|TwiceCorrupted|IsVaalUnique)\s+(True|False)$/i);
      if (mBool) {
        const key = BOOL_COND_KEYS.find((k) => k.toLowerCase() === mBool[1].toLowerCase()) || mBool[1];
        rows.push({ logic: "AND", type: key, value: mBool[2].toLowerCase() === "false" ? "False" : "True" });
        return;
      }
      const mMod = s.match(/^HasExplicitMod\s*(?:(>=|<=|==|=|>|<)\s*(\d+)\s+)?(.+)$/i);
      if (mMod) {
        rows.push({
          logic: "AND",
          type: "HasExplicitMod",
          op: mMod[1] === "=" ? "==" : mMod[1] || ">=",
          count: mMod[2] ? Number(mMod[2]) : "",
          mods: (mMod[3] || "").trim(),
        });
        return;
      }
      const mNum = s.match(/^(StackSize|ItemLevel|Quality|Sockets|AreaLevel|WaystoneTier|UnidentifiedItemTier|Width|Height)\s*(>=|<=|==|=|>|<)?\s*(\d+)$/i);
      if (mNum) {
        const key = Object.keys(NUMERIC_COND_SPECS).find((k) => k.toLowerCase() === mNum[1].toLowerCase()) || mNum[1];
        const rawOp = (mNum[2] || "").trim();
        const op = rawOp === "=" || rawOp === "" ? "==" : rawOp;
        rows.push({ logic: "AND", type: key, op, value: Number(mNum[3]) });
        return;
      }
      rows.push({ logic: "AND", type: "Raw", value: s });
    });

    return rows;
  }

  function cloneConditionRows(rows) {
    return (rows || []).map((row) => ({
      logic: row.logic || "AND",
      type: String(row.type || "Raw"),
      op: row.op || ">=",
      value: row.value !== undefined ? row.value : "",
      values: Array.isArray(row.values) ? [...row.values] : [],
      exact: row.exact !== undefined ? Boolean(row.exact) : true,
      count: row.count !== undefined ? row.count : "",
      mods: row.mods !== undefined ? String(row.mods) : "",
    }));
  }

  function parseRuleStageToConditionRows(rule, stageId) {
    const scr = rule && rule.stage_condition_rows;
    if (scr && typeof scr === "object" && Array.isArray(scr[stageId]) && scr[stageId].length) {
      return cloneConditionRows(scr[stageId]).map((row, idx) => ({
        ...row,
        logic: idx === 0 ? "AND" : String(row.logic || "AND").toUpperCase() === "OR" ? "OR" : "AND",
      }));
    }
    const sc = rule && rule.stage_conditions;
    if (sc && typeof sc === "object" && Array.isArray(sc[stageId]) && sc[stageId].length) {
      const virtualRule = {
        ...rule,
        condition_rows: null,
        rarities: [],
        extra_conditions: sc[stageId],
      };
      return parseRuleToConditionRows(virtualRule);
    }
    return null;
  }

  function cleanConditionRowsList(rows) {
    return (rows || []).filter(isCondRowNonEmpty).map((row, idx) => ({
      logic: idx === 0 ? "AND" : String(row.logic || "AND").toUpperCase() === "OR" ? "OR" : "AND",
      type: String(row.type || "Raw"),
      op: row.op || ">=",
      value: row.value !== undefined ? row.value : "",
      values: Array.isArray(row.values) ? [...row.values] : undefined,
      exact: row.exact !== undefined ? Boolean(row.exact) : undefined,
      count: row.count !== undefined ? row.count : undefined,
      mods: row.mods !== undefined ? String(row.mods) : undefined,
    }));
  }

  function summarizeConditionRowsToLegacy(cleanedRows) {
    const allBts = [];
    const allCls = [];
    const summaryExtra = [];
    let summaryExact = false;
    let summaryRarities = null;
    (cleanedRows || []).forEach((row) => {
      if (row.type === "BaseType") {
        if (row.exact) summaryExact = true;
        (row.values || []).forEach((v) => { if (!allBts.includes(v)) allBts.push(v); });
      } else if (row.type === "Class") {
        (row.values || []).forEach((v) => { if (!allCls.includes(v)) allCls.push(v); });
      } else if (row.type === "Rarity") {
        if (!summaryRarities) summaryRarities = [...(row.values || [])];
        const rl = formatRarityListToLine(row.values || []);
        if (rl && !summaryExtra.includes(rl)) summaryExtra.push(rl);
      } else if (BOOL_COND_KEYS.includes(row.type)) {
        const line = `${row.type} ${String(row.value).toLowerCase() === "false" ? "False" : "True"}`;
        if (!summaryExtra.includes(line)) summaryExtra.push(line);
      } else if (row.type === "HasExplicitMod") {
        const mods = String(row.mods || "").trim();
        const line = row.count !== "" && row.count != null
          ? `HasExplicitMod ${row.op || ">="} ${Math.max(1, Math.round(Number(row.count)))} ${mods}`
          : `HasExplicitMod ${mods}`;
        if (mods && !summaryExtra.includes(line)) summaryExtra.push(line);
      } else if (row.type === "Raw") {
        const line = String(row.value || "").trim();
        if (line && !summaryExtra.includes(line)) summaryExtra.push(line);
      } else {
        const line = formatNumericCondLine(row.type, row.op || ">=", Number(row.value));
        if (!summaryExtra.includes(line)) summaryExtra.push(line);
      }
    });
    return { allBts, allCls, summaryExtra, summaryExact, summaryRarities };
  }

  function isCondRowNonEmpty(row) {
    if (!row || !row.type) return false;
    if (row.type === "BaseType" || row.type === "Class") return Array.isArray(row.values) && row.values.length > 0;
    if (row.type === "Rarity") return Array.isArray(row.values) && row.values.length > 0 && row.values.length < 4;
    if (BOOL_COND_KEYS.includes(row.type)) return true;
    if (row.type === "HasExplicitMod") return Boolean(String(row.mods || "").trim());
    if (row.type === "Raw") return Boolean(String(row.value || "").trim());
    return row.value !== "" && row.value !== null && row.value !== undefined && !Number.isNaN(Number(row.value));
  }

  function splitRowsIntoOrBranches(rows) {
    const branches = [];
    let cur = [];
    (rows || []).forEach((row, idx) => {
      if (idx > 0 && String(row.logic || "AND").toUpperCase() === "OR" && cur.length) {
        branches.push(cur);
        cur = [row];
      } else {
        cur.push(row);
      }
    });
    if (cur.length) branches.push(cur);
    return branches.map((br) => br.filter(isCondRowNonEmpty)).filter((br) => br.length > 0);
  }

  function parseModNamesString(rawStr) {
    const s = String(rawStr || "").trim();
    if (!s) return [];
    const out = [];
    const seen = new Set();
    const quoted = Array.from(s.matchAll(/"([^"]+)"/g)).map((m) => m[1].trim());
    const parts = quoted.length ? quoted : s.split(/[,;\n]+/).map((x) => x.trim());
    parts.forEach((p) => {
      if (p && !seen.has(p)) {
        seen.add(p);
        out.push(p);
      }
    });
    return out;
  }

  function formatModNamesArrayToRaw(list) {
    return (list || [])
      .map((x) => String(x || "").trim().replaceAll('"', ""))
      .filter(Boolean)
      .map((x) => `"${x}"`)
      .join(" ");
  }

  function formatExplicitModShort(enName) {
    const m = state.explicitModMap && state.explicitModMap.get(String(enName || "").toLowerCase());
    if (!m || state.lang === "en") return enName;
    return m.zh || enName;
  }

  function formatExplicitModChipLabel(enName) {
    const m = state.explicitModMap && state.explicitModMap.get(String(enName || "").toLowerCase());
    if (!m) return enName;
    if (state.lang === "en") return `${m.en} (${m.desc})`;
    return `${m.zh} · ${m.desc}`;
  }

  function formatSingleCondRowBrief(row, marketMap, baseCatalogMap) {
    const labels = t("condLabels") || {};
    const fmtBt = (bt) => {
      const m = marketMap && marketMap.get(bt);
      if (m && m.item_name) return m.item_name;
      const b = baseCatalogMap && baseCatalogMap.get(bt);
      if (b && b.zh) return b.zh;
      return bt;
    };
    const fmtCls = (c) => (state.lang === "en" ? c : POE2_CLASS_ZH_MAP.get(c) || c);

    if (row.type === "BaseType") {
      const vals = row.values || [];
      const names = vals.slice(0, 2).map(fmtBt).join("、");
      return `${names}${vals.length > 2 ? ` (+${vals.length - 2})` : ""}`;
    }
    if (row.type === "Class") {
      const vals = row.values || [];
      return vals.slice(0, 2).map(fmtCls).join("、") + (vals.length > 2 ? ` (+${vals.length - 2})` : "");
    }
    if (row.type === "Rarity") {
      return (row.values || [])
        .map((k) => (state.lang === "en" ? (RARITY_LABELS[k] || { en: k }).en : (RARITY_LABELS[k] || { zh: k }).zh.split("(")[0]))
        .join("/");
    }
    if (BOOL_COND_KEYS.includes(row.type)) {
      const lbl = labels[row.type] || row.type;
      const isTrue = String(row.value).toLowerCase() !== "false";
      return `${lbl}:${isTrue ? (state.lang === "en" ? "Y" : "是") : (state.lang === "en" ? "N" : "否")}`;
    }
    if (row.type === "HasExplicitMod") {
      const lbl = labels.HasExplicitMod || "词缀";
      const opSym = row.op === ">=" ? "≥" : row.op === "<=" ? "≤" : row.op === "==" ? "=" : row.op || "";
      const cntPart = row.count !== "" && row.count != null ? `${opSym}${row.count} ` : "";
      const modsList = parseModNamesString(row.mods);
      if (modsList.length) {
        const names = modsList.slice(0, 2).map(formatExplicitModShort).join("、");
        return `${lbl} ${cntPart}${names}${modsList.length > 2 ? ` (+${modsList.length - 2})` : ""}`;
      }
      const modShort = String(row.mods || "").replaceAll('"', "").slice(0, 16);
      return `${lbl} ${cntPart}${modShort}${String(row.mods || "").length > 18 ? "…" : ""}`;
    }
    if (row.type === "Raw") {
      const s = String(row.value || "");
      return s.length > 24 ? `${s.slice(0, 24)}…` : s;
    }
    const lbl = labels[row.type] || row.type;
    const opSym = row.op === ">=" ? "≥" : row.op === "<=" ? "≤" : row.op === "==" ? "=" : row.op || "";
    return `${lbl} ${opSym} ${row.value}`;
  }

  function canonicalCondRowKey(row) {
    if (!row || !row.type) return "";
    const lg = String(row.logic || "AND").toUpperCase();
    if (row.type === "BaseType") {
      return `${lg}|BaseType|${row.exact ? "1" : "0"}|${[...(row.values || [])].sort().join("\x1f")}`;
    }
    if (row.type === "Class") {
      return `${lg}|Class|${[...(row.values || [])].sort().join("\x1f")}`;
    }
    if (row.type === "Rarity") {
      return `${lg}|Rarity|${[...(row.values || [])].sort().join(",")}`;
    }
    if (BOOL_COND_KEYS.includes(row.type)) {
      return `${lg}|${row.type}|${String(row.value).toLowerCase() === "false" ? "False" : "True"}`;
    }
    if (row.type === "HasExplicitMod") {
      return `${lg}|HasExplicitMod|${row.op || ">="}|${row.count ?? ""}|${String(row.mods || "").trim()}`;
    }
    if (row.type === "Raw") {
      return `${lg}|Raw|${String(row.value || "").trim()}`;
    }
    return `${lg}|${row.type}|${row.op || ">="}|${row.value ?? ""}`;
  }

  function formatCompactBoolLabel(row) {
    const isTrue = String(row.value).toLowerCase() !== "false";
    if (state.lang !== "en") {
      if (row.type === "Corrupted") return isTrue ? "已腐化" : "未腐化";
      if (row.type === "Identified") return isTrue ? "已鉴定" : "未鉴定";
      if (row.type === "Mirrored") return isTrue ? "已复制" : "未复制";
      if (row.type === "TwiceCorrupted") return isTrue ? "双腐化" : "非双腐";
      if (row.type === "IsVaalUnique") return isTrue ? "瓦尔传奇" : "非瓦尔传奇";
    } else {
      if (row.type === "Corrupted") return isTrue ? "Corrupted" : "Uncorrupted";
      if (row.type === "Identified") return isTrue ? "Identified" : "Unidentified";
      if (row.type === "Mirrored") return isTrue ? "Mirrored" : "Unmirrored";
    }
    const labels = t("condLabels") || {};
    const lbl = labels[row.type] || row.type;
    return `${lbl}:${isTrue ? (state.lang === "en" ? "Y" : "是") : (state.lang === "en" ? "N" : "否")}`;
  }

  function getActiveRuleCondStageId() {
    const stages = getConfiguredStages();
    if (!stages.length) return "endgame";
    if (state.ruleCondStageId && stages.some((s) => s.id === state.ruleCondStageId)) {
      return state.ruleCondStageId;
    }
    const fallback = (stages.find((s) => s.id === "endgame") || stages[0]).id;
    state.ruleCondStageId = fallback;
    return fallback;
  }

  function populateRuleCondStageSelect() {
    const sel = $("ruleCondStageSelect");
    if (!sel) return;
    const stages = getConfiguredStages();
    const activeId = getActiveRuleCondStageId();
    sel.innerHTML = stages
      .map((st) => `<option value="${escapeHtml(st.id)}" ${st.id === activeId ? "selected" : ""}>${escapeHtml(getStageDisplayName(st))}</option>`)
      .join("");
    sel.value = activeId;
    if (window.KaKaSelect) window.KaKaSelect.syncOne(sel);
  }

  function getEffectiveStageConditionRows(rule, stageId) {
    if (!rule) return [];
    const sRows = stageId ? parseRuleStageToConditionRows(rule, stageId) : null;
    if (sRows && sRows.length) return sRows;
    return parseRuleToConditionRows(rule);
  }

  function formatStageCardBrief(rows, marketMap, baseCatalogMap) {
    const clean = (rows || []).filter(isCondRowNonEmpty);
    const branches = splitRowsIntoOrBranches(clean);
    if (!branches.length) return t("condAllItemsTag");
    if (branches.length > 1) return t("condStageOrCountFmt", { n: branches.length });
    const first = branches[0];
    const metrics = first.filter((r) => NUMERIC_COND_SPECS[r.type] || r.type === "HasExplicitMod");
    if (metrics.length) {
      return metrics
        .slice(0, 2)
        .map((r) => formatSingleCondRowBrief(r, marketMap, baseCatalogMap))
        .join(" · ");
    }
    const rarOrBool = first.filter((r) => r.type === "Rarity" || BOOL_COND_KEYS.includes(r.type));
    if (rarOrBool.length) {
      return rarOrBool
        .slice(0, 2)
        .map((r) => (BOOL_COND_KEYS.includes(r.type) ? formatCompactBoolLabel(r) : formatSingleCondRowBrief(r, marketMap, baseCatalogMap)))
        .join(" · ");
    }
    return formatSingleCondRowBrief(first[0], marketMap, baseCatalogMap);
  }

  function summarizeRuleConditionsHtml(rule, marketMap, baseCatalogMap, stageId, stageObj, isStageShown, marketHintHtml = "") {
    const effRows = getEffectiveStageConditionRows(rule, stageId).filter(isCondRowNonEmpty);
    const branches = splitRowsIntoOrBranches(effRows);
    const stageName = stageObj ? getStageDisplayName(stageObj) : stageId;
    const cardTip = t("condCardStageOnlyTipFmt", { stage: stageName });

    const renderBranchChips = (br) =>
      br
        .map((row) => {
          const brief = BOOL_COND_KEYS.includes(row.type)
            ? formatCompactBoolLabel(row)
            : formatSingleCondRowBrief(row, marketMap, baseCatalogMap);
          if (row.type === "BaseType" || row.type === "Class") {
            return `<span class="rc-chip rc-chip-target" title="${escapeHtml(brief)}">${escapeHtml(brief)}</span>`;
          }
          if (row.type === "Rarity") {
            const primaryRar = (row.values && row.values[0]) || "Normal";
            const cls = (row.values || []).length === 1 ? `rc-chip-rar-${primaryRar}` : "rc-chip-rar-multi";
            return `<span class="rc-chip ${cls}">${escapeHtml(brief)}</span>`;
          }
          if (NUMERIC_COND_SPECS[row.type]) {
            if (row.type === "HasExplicitMod") {
              const fullModsTip = parseModNamesString(row.mods)
                .map((en) => {
                  const m = state.explicitModMap && state.explicitModMap.get(en.toLowerCase());
                  return m ? `${m.zh} · ${m.desc} (${m.en})` : en;
                })
                .join("\n");
              return `<span class="rc-chip rc-chip-metric" title="${escapeHtml(fullModsTip || brief)}">${escapeHtml(brief)}</span>`;
            }
            return `<span class="rc-chip rc-chip-metric">${escapeHtml(brief)}</span>`;
          }
          return `<span class="rc-chip rc-chip-flag" title="${escapeHtml(brief)}">${escapeHtml(brief)}</span>`;
        })
        .join("");

    const mainChips = [];
    if (!branches.length) {
      mainChips.push(
        `<span class="cond-badge cond-badge-catchall" title="${escapeHtml(t("condCatchAllTip"))}">${escapeHtml(
          t("condCatchAllBadge")
        )}</span>`
      );
    } else {
      branches.forEach((br, bIdx) => {
        if (bIdx > 0) {
          mainChips.push(`<span class="rc-chip rc-chip-or">${escapeHtml(t("condLogicOr"))}</span>`);
        }
        mainChips.push(renderBranchChips(br));
      });
    }
    if (marketHintHtml) {
      mainChips.push(marketHintHtml);
    }
    if (!isStageShown) {
      mainChips.push(`<span class="rc-chip rc-chip-hidden-stage">${escapeHtml(t("condStageHiddenPill"))}</span>`);
    }

    return `
      <div class="rule-cond-card ${!isStageShown ? "is-stage-hidden" : ""}" data-rule-edit-cond="${escapeHtml(
        rule.id
      )}" data-rule-edit-stage="${escapeHtml(stageId)}" title="${escapeHtml(cardTip)}">
        <div class="rc-body">
          <div class="rc-row-main">${mainChips.join("")}</div>
        </div>
        <button class="rc-edit-icon" type="button" data-rule-edit-cond="${escapeHtml(rule.id)}" data-rule-edit-stage="${escapeHtml(
          stageId
        )}" title="${escapeHtml(cardTip)}">✎</button>
      </div>`;
  }

  function parseNumericCondLine(line) {
    const s = String(line || "").trim();
    const m = s.match(/^(StackSize|ItemLevel|Quality|Sockets|AreaLevel|UnidentifiedItemTier|HasExplicitMod|Width|Height)\s*(>=|<=|==|=|>|<)?\s*(\d+)(.*)$/i);
    if (!m) return null;
    const key = Object.keys(NUMERIC_COND_SPECS).find((k) => k.toLowerCase() === m[1].toLowerCase());
    if (!key) return null;
    return {
      key,
      op: (m[2] || "").trim(),
      value: Number(m[3]),
      tail: m[4] || "",
    };
  }

  function formatNumericCondLine(key, op, value, tail = "") {
    const spec = NUMERIC_COND_SPECS[key] || { min: 0, max: 999999 };
    const clamped = Math.max(spec.min, Math.min(spec.max, Math.round(Number(value) || 0)));
    const opPart = op ? ` ${op}` : "";
    return `${key}${opPart} ${clamped}${tail}`;
  }

  function getConfiguredStages() {
    return (state.config && Array.isArray(state.config.stages) && state.config.stages) || [];
  }

  function getStageIds() {
    return getConfiguredStages().map((s) => s.id);
  }

  function getStageDisplayName(stage) {
    if (!stage) return "";
    return state.lang === "en" ? stage.name_en || stage.name_zh || stage.id : stage.name_zh || stage.name_en || stage.id;
  }

  function getStageShortLabel(stage) {
    if (!stage) return "?";
    if (stage.short_label) return stage.short_label;
    const map = t("stageShort") || {};
    if (map[stage.id]) return map[stage.id];
    const disp = getStageDisplayName(stage);
    return state.lang === "en" ? disp.slice(0, 2) : disp.slice(0, 1);
  }

  function buildAllStageActionsObj(action = "Show") {
    const obj = {};
    getStageIds().forEach((sid) => {
      obj[sid] = action;
    });
    return obj;
  }

  function extractRuleNumericFields(rule) {
    const stageKeys = getStageIds();
    const baseConds = rule.extra_conditions || [];
    const stageCondsMap = rule.stage_conditions || {};
    const fields = new Map();

    const scanList = (list, stageId) => {
      (list || []).forEach((line, idx) => {
        const parsed = parseNumericCondLine(line);
        if (!parsed) return;
        if (!fields.has(parsed.key)) {
          fields.set(parsed.key, {
            key: parsed.key,
            op: parsed.op,
            tail: parsed.tail,
            baseVal: null,
            stageVals: {},
          });
        }
        const entry = fields.get(parsed.key);
        if (stageId === null) {
          entry.baseVal = parsed.value;
          if (!entry.op) entry.op = parsed.op;
          if (!entry.tail) entry.tail = parsed.tail;
        } else {
          entry.stageVals[stageId] = parsed.value;
        }
      });
    };

    scanList(baseConds, null);
    stageKeys.forEach((sid) => {
      if (Array.isArray(stageCondsMap[sid])) {
        scanList(stageCondsMap[sid], sid);
      }
    });

    const result = [];
    fields.forEach((entry) => {
      const hasPerStage = Object.keys(entry.stageVals).length > 0;
      const effectiveByStage = {};
      stageKeys.forEach((sid) => {
        effectiveByStage[sid] = entry.stageVals[sid] !== undefined ? entry.stageVals[sid] : entry.baseVal;
      });
      const distinctVals = [...new Set(stageKeys.map((sid) => effectiveByStage[sid]).filter((v) => v !== null && v !== undefined))];
      result.push({
        ...entry,
        hasPerStage: hasPerStage && distinctVals.length > 1,
        effectiveByStage,
        distinctVals,
      });
    });
    return result;
  }

  function formatRuleNumericBadgesHtml(rule) {
    const fields = extractRuleNumericFields(rule);
    if (!fields.length) return "";
    const labels = t("condLabels") || {};
    const stagesArr = getConfiguredStages();
    return `<div class="cond-badge-list">${fields
      .map((f) => {
        const lbl = labels[f.key] || f.key;
        const opSym = f.op === ">=" ? "≥" : f.op === "<=" ? "≤" : f.op || "";
        const valStr = f.distinctVals.join("/");
        if (f.hasPerStage) {
          const detail = stagesArr
            .map((st) => {
              const v = f.effectiveByStage[st.id];
              return v !== null && v !== undefined ? `${getStageShortLabel(st)}:${opSym}${v}` : null;
            })
            .filter(Boolean)
            .join(" · ");
          const tip = t("condStagedBreakdownTipFmt", { detail });
          return `<span class="cond-badge cond-badge-staged" title="${escapeHtml(tip)}">${escapeHtml(lbl)}${
            opSym ? " " + opSym : ""
          } ${escapeHtml(valStr)}</span>`;
        }
        return `<span class="cond-badge">${escapeHtml(lbl)}${opSym ? " " + opSym : ""} ${escapeHtml(valStr)}</span>`;
      })
      .join("")}</div>`;
  }

  function formatRuleStageConditionBrief(condLines) {
    const labels = t("condLabels") || {};
    const parts = [];
    (condLines || []).forEach((line) => {
      const s = String(line || "").trim();
      if (!s) return;
      const rars = parseRarityLineToList(s);
      if (rars && rars.length && rars.length < 4) {
        parts.push(
          rars
            .map((k) => (state.lang === "en" ? (RARITY_LABELS[k] || { en: k }).en : (RARITY_LABELS[k] || { zh: k }).zh.split("(")[0]))
            .join("/")
        );
        return;
      }
      const pNum = parseNumericCondLine(s);
      if (pNum) {
        const lbl = labels[pNum.key] || pNum.key;
        const opSym = pNum.op === ">=" ? "≥" : pNum.op === "<=" ? "≤" : pNum.op || "";
        parts.push(`${lbl}${opSym ? " " + opSym : ""} ${pNum.value}`);
        return;
      }
      const mBool = s.match(/^(Corrupted|Identified|Mirrored|TwiceCorrupted|IsVaalUnique)\s+(True|False)$/i);
      if (mBool) {
        const key = BOOL_COND_KEYS.find((k) => k.toLowerCase() === mBool[1].toLowerCase()) || mBool[1];
        const lbl = labels[key] || key;
        const isT = mBool[2].toLowerCase() !== "false";
        parts.push(`${lbl}:${isT ? (state.lang === "en" ? "Y" : "是") : (state.lang === "en" ? "N" : "否")}`);
        return;
      }
      parts.push(s.length > 26 ? `${s.slice(0, 26)}…` : s);
    });
    return parts.join(", ");
  }

  function buildRuleStagePillTitle(rule, st, act) {
    const stName = getStageDisplayName(st);
    const isPinnedAlert = Boolean(rule && rule.id === "rule_0230");
    const actText =
      act === "Show"
        ? t("actionShow")
        : isPinnedAlert
        ? t("pinnedLastOffAct")
        : t("actionHide");
    const sc = rule && rule.stage_conditions;
    if (sc && Object.keys(sc).length > 0) {
      const lines = Array.isArray(sc[st.id]) ? sc[st.id] : rule.extra_conditions || [];
      const brief = formatRuleStageConditionBrief(lines);
      if (brief) {
        return t("ruleStageCondTipFmt", { stage: stName, act: actText, cond: brief });
      }
    }
    const scr = rule && rule.stage_condition_rows;
    if (scr && Array.isArray(scr[st.id]) && scr[st.id].length) {
      const brief = scr[st.id]
        .slice(0, 4)
        .map((row) => {
          if (row.type === "BaseType") return `${(row.values || []).slice(0, 2).join("/")}${row.values && row.values.length > 2 ? "…" : ""}`;
          if (row.type === "Class") return `${(row.values || []).slice(0, 2).join("/")}${row.values && row.values.length > 2 ? "…" : ""}`;
          if (row.type === "Rarity") return (row.values || []).join("/");
          if (row.type === "HasExplicitMod") return `Mod ${row.op || ">="} ${row.count || 1}`;
          if (row.type === "Raw") return String(row.value || "").slice(0, 24);
          if (BOOL_COND_KEYS.includes(row.type)) return `${row.type}:${row.value}`;
          return `${row.type} ${row.op || ">="} ${row.value ?? ""}`.trim();
        })
        .filter(Boolean)
        .join(", ");
      if (brief) {
        return t("ruleStageCondTipFmt", { stage: stName, act: actText, cond: brief });
      }
    }
    return `${stName}: ${actText}`;
  }

  const POE2_CLASS_CATALOG = [
    { en: "Currency", zh: "通货" },
    { en: "Stackable Currency", zh: "可堆叠通货" },
    { en: "Tablet", zh: "先驱碑牌" },
    { en: "Waystones", zh: "引路石" },
    { en: "Map Fragments", zh: "地图碎片" },
    { en: "Breachstones", zh: "裂隙石" },
    { en: "Pinnacle Keys", zh: "巅峰钥匙" },
    { en: "Vault Keys", zh: "宝库钥匙" },
    { en: "Wombgifts", zh: "孕育赠礼" },
    { en: "Expedition Logbook", zh: "探险日志" },
    { en: "Socketable", zh: "符文 / 镶嵌物" },
    { en: "Augment", zh: "符文 / 增幅器" },
    { en: "Omen", zh: "预兆" },
    { en: "Jewels", zh: "珠宝" },
    { en: "Gem", zh: "宝石" },
    { en: "Skill Gem", zh: "技能宝石" },
    { en: "Support Gem", zh: "辅助宝石" },
    { en: "Skill Gems", zh: "技能宝石" },
    { en: "Support Gems", zh: "辅助宝石" },
    { en: "Spirit Gems", zh: "精魂宝石" },
    { en: "Uncut Skill Gems", zh: "未雕刻技能宝石" },
    { en: "Uncut Support Gems", zh: "未雕刻辅助宝石" },
    { en: "Uncut Spirit Gems", zh: "未雕刻精魂宝石" },
    { en: "Body Armours", zh: "胸甲" },
    { en: "Helmets", zh: "头盔" },
    { en: "Helmet", zh: "头盔" },
    { en: "Gloves", zh: "手套" },
    { en: "Boots", zh: "鞋子" },
    { en: "Shields", zh: "盾牌" },
    { en: "Tower Shields", zh: "塔盾" },
    { en: "Crest Shields", zh: "纹章盾" },
    { en: "Targes", zh: "圆盾" },
    { en: "Bucklers", zh: "轻盾" },
    { en: "Foci", zh: "法器" },
    { en: "Quivers", zh: "箭袋" },
    { en: "Rings", zh: "戒指" },
    { en: "Amulets", zh: "项链" },
    { en: "Belts", zh: "腰带" },
    { en: "Bows", zh: "弓" },
    { en: "Crossbows", zh: "弩" },
    { en: "Wands", zh: "法杖" },
    { en: "Staves", zh: "长杖" },
    { en: "Sceptres", zh: "权杖" },
    { en: "Quarterstaves", zh: "细杖" },
    { en: "Spears", zh: "长矛" },
    { en: "Flails", zh: "链锤" },
    { en: "Talismans", zh: "魔符" },
    { en: "Traps", zh: "陷阱" },
    { en: "One Hand Maces", zh: "单手锤" },
    { en: "Two Hand Maces", zh: "双手锤" },
    { en: "One Hand Swords", zh: "单手剑" },
    { en: "Two Hand Swords", zh: "双手剑" },
    { en: "One Hand Axes", zh: "单手斧" },
    { en: "Two Hand Axes", zh: "双手斧" },
    { en: "One Hand", zh: "单手武器" },
    { en: "Two Hand", zh: "双手武器" },
    { en: "Daggers", zh: "匕首" },
    { en: "Claws", zh: "爪" },
    { en: "Flask", zh: "药剂" },
    { en: "Flasks", zh: "药剂" },
    { en: "Life Flasks", zh: "生命药剂" },
    { en: "Mana Flasks", zh: "魔力药剂" },
    { en: "Charms", zh: "护符" },
    { en: "Relics", zh: "圣物" },
    { en: "Trial Coins", zh: "试炼硬币" },
    { en: "Inscribed Ultimatum", zh: "铭刻通牒" },
    { en: "Quest Items", zh: "任务物品" },
    { en: "Instance Local Items", zh: "副本专属物品" },
  ];

  const POE2_CLASS_ZH_MAP = new Map(POE2_CLASS_CATALOG.map((c) => [c.en, c.zh]));

  const RARITY_OPTIONS = [
    { val: "", zh: "不限稀有度", en: "Any Rarity" },
    { val: "Rarity == Normal", zh: "普通（白装）", en: "Normal" },
    { val: "Rarity == Magic", zh: "魔法（蓝装）", en: "Magic" },
    { val: "Rarity == Rare", zh: "稀有（黄装）", en: "Rare" },
    { val: "Rarity == Unique", zh: "传奇（暗金）", en: "Unique" },
    { val: "Rarity >= Magic", zh: "魔法及以上（蓝/黄/暗金）", en: "Magic or Higher" },
    { val: "Rarity >= Rare", zh: "稀有及以上（黄/暗金）", en: "Rare or Higher" },
  ];

  const RARITY_KEYS = ["Normal", "Magic", "Rare", "Unique"];
  const RARITY_LABELS = {
    Normal: { zh: "普通(白装)", en: "Normal" },
    Magic: { zh: "魔法(蓝装)", en: "Magic" },
    Rare: { zh: "稀有(黄装)", en: "Rare" },
    Unique: { zh: "传奇(暗金)", en: "Unique" },
  };

  function parseRarityLineToList(line) {
    const s = String(line || "").trim();
    if (!/^Rarity\s+/i.test(s)) return null;
    const rest = s.replace(/^Rarity\s+/i, "").trim();
    const mOp = rest.match(/^(>=|<=|==|=|>|<)\s*(Normal|Magic|Rare|Unique)$/i);
    if (mOp) {
      const op = mOp[1];
      const idx = RARITY_KEYS.findIndex((k) => k.toLowerCase() === mOp[2].toLowerCase());
      if (idx < 0) return null;
      if (op === "==" || op === "=") return [RARITY_KEYS[idx]];
      if (op === ">=") return RARITY_KEYS.slice(idx);
      if (op === "<=") return RARITY_KEYS.slice(0, idx + 1);
      if (op === ">") return RARITY_KEYS.slice(idx + 1);
      if (op === "<") return RARITY_KEYS.slice(0, idx);
    }
    const tokens = rest.split(/\s+/).map((tok) => RARITY_KEYS.find((k) => k.toLowerCase() === tok.toLowerCase())).filter(Boolean);
    return tokens.length ? [...new Set(tokens)] : null;
  }

  function formatRarityListToLine(list) {
    const clean = RARITY_KEYS.filter((k) => (list || []).includes(k));
    if (!clean.length || clean.length === RARITY_KEYS.length) return "";
    if (clean.length === 1) return `Rarity == ${clean[0]}`;
    const key = clean.join(",");
    if (key === "Normal,Magic") return "Rarity <= Magic";
    if (key === "Normal,Magic,Rare") return "Rarity <= Rare";
    if (key === "Magic,Rare,Unique") return "Rarity >= Magic";
    if (key === "Rare,Unique") return "Rarity >= Rare";
    return `Rarity ${clean.join(" ")}`;
  }

  function getFullClassCatalog() {
    const remote = (state.baseItemsCatalog && state.baseItemsCatalog.classes) || [];
    if (remote.length) return remote;
    return POE2_CLASS_CATALOG.map((c) => ({ en: c.en, zh: c.zh, grp: "" }));
  }

  function buildKnownBaseTypeCatalog() {
    const byEn = new Map();
    // 1. Complete bundled POE2 equipment & item catalog (2,900+ entries from RePoE2 MIT + Official CN/EN Trade2 APIs)
    const remoteItems = (state.baseItemsCatalog && state.baseItemsCatalog.items) || [];
    remoteItems.forEach((it) => {
      if (!it || !it.en) return;
      byEn.set(it.en, {
        en: it.en,
        zh: it.zh || it.en,
        tw: it.tw || "",
        cls: it.cls || "",
        cls_filter: it.cls_filter || it.cls || "",
        cls_zh: it.cls_zh || it.cls || "",
        grp: it.grp || "",
        lvl: Number(it.lvl || 0),
      });
    });
    // 2. Overlay live CN market names (latest season currencies/materials)
    if (state.prices && Array.isArray(state.prices.items)) {
      state.prices.items.forEach((it) => {
        if (!it.engname) return;
        const prev = byEn.get(it.engname);
        byEn.set(it.engname, {
          en: it.engname,
          zh: it.item_name || (prev && prev.zh) || it.engname,
          tw: (prev && prev.tw) || "",
          cls: (prev && prev.cls) || it.inferred_class || "",
          cls_filter: (prev && prev.cls_filter) || it.inferred_class || "",
          cls_zh: (prev && prev.cls_zh) || it.category || "",
          grp: (prev && prev.grp) || "通货与材料",
          lvl: (prev && prev.lvl) || 0,
        });
      });
    }
    // 3. Tablets
    const tablets = (state.prices && state.prices.tablets) || {};
    (tablets.whole_tablets || []).forEach((wt) => {
      if (wt.base_en && !byEn.has(wt.base_en)) {
        byEn.set(wt.base_en, { en: wt.base_en, zh: wt.name || wt.base_en, tw: "", cls: "Tablet", cls_filter: "Tablet", cls_zh: "先驱碑牌", grp: "地图与碑牌", lvl: 0 });
      }
    });
    (tablets.unique_bases || []).forEach((ub) => {
      if (ub.base_en && !byEn.has(ub.base_en)) {
        byEn.set(ub.base_en, { en: ub.base_en, zh: ub.base_name || ub.base_en, tw: "", cls: "Tablet", cls_filter: "Tablet", cls_zh: "暗金碑牌", grp: "地图与碑牌", lvl: 0 });
      }
    });
    return [...byEn.values()];
  }

  function isRuleControlledByPriceTiers(r) {
    // Custom user rules are ALWAYS shown and editable in the rules table (never hidden by market filter!)
    if (String(r.id || "").startsWith("rule_custom_")) return false;
    const pm = r.price_mode || "stage_default";
    if (!r.is_market_linked) return false;
    // Strictly respect price_mode: only "auto" (跟随物价) is driven by Price Tiers!
    if (pm !== "auto") return false;
    const conds = (r.extra_conditions || []).filter((c) => c && !/^StackSize\s*>=\s*1$/i.test(c.trim()));
    return conds.length === 0;
  }

  function buildMarketLookup() {
    const map = new Map();
    if (state.prices && state.prices.items) {
      state.prices.items.forEach((it) => map.set(it.engname, it));
    }
    return map;
  }

  function ensureCustomRuleSections() {
    if (!state.config) return [];
    if (!Array.isArray(state.config.custom_rule_sections)) {
      state.config.custom_rule_sections = [];
    }
    const seen = new Set();
    state.config.custom_rule_sections = state.config.custom_rule_sections
      .map((s) => String(s || "").trim())
      .filter((s) => {
        if (!s || seen.has(s)) return false;
        seen.add(s);
        return true;
      });
    return state.config.custom_rule_sections;
  }

  function getOrderedRuleSections() {
    const rules = (state.config && state.config.rules) || [];
    const out = [];
    const seen = new Set();
    rules.forEach((r) => {
      const s = String(r.section || "未分组").trim() || "未分组";
      if (!seen.has(s)) {
        seen.add(s);
        out.push(s);
      }
    });
    ensureCustomRuleSections().forEach((s) => {
      if (!seen.has(s)) {
        seen.add(s);
        out.push(s);
      }
    });
    return out;
  }

  function reindexRulesOrder() {
    const rules = (state.config && state.config.rules) || [];
    rules.forEach((r, idx) => {
      r.order = idx;
    });
  }

  function relocateRuleToSection(ruleObj, targetSec, isNewRule = false) {
    const sec = String(targetSec || "").trim() || "自定义规则";
    const rules = (state.config && state.config.rules) || [];
    if (!isNewRule) {
      const curIdx = rules.indexOf(ruleObj);
      if (curIdx >= 0) rules.splice(curIdx, 1);
    }
    ruleObj.section = sec;
    const firstIdx = rules.findIndex((r) => (String(r.section || "未分组").trim() || "未分组") === sec);
    if (firstIdx >= 0) {
      rules.splice(firstIdx, 0, ruleObj);
    } else {
      rules.unshift(ruleObj);
    }
    const customSecs = ensureCustomRuleSections();
    const cIdx = customSecs.indexOf(sec);
    if (cIdx >= 0) customSecs.splice(cIdx, 1);
    reindexRulesOrder();
  }

  function addCustomRuleSection(rawName) {
    const name = String(rawName || "").trim();
    if (!name) return null;
    if (getOrderedRuleSections().includes(name)) {
      showToast(t("toastSectionExistsFmt", { name }), "warn");
      return null;
    }
    ensureCustomRuleSections().push(name);
    scheduleAutoSave();
    populateRuleFilters();
    populateBulkBarOptions();
    showToast(t("toastSectionCreatedFmt", { name }), "success");
    return name;
  }

  function moveRuleSectionBlock(secName, dir) {
    const sections = getOrderedRuleSections();
    const idx = sections.indexOf(secName);
    const targetIdx = idx + dir;
    if (idx < 0 || targetIdx < 0 || targetIdx >= sections.length) return false;

    const rules = (state.config && state.config.rules) || [];
    const bySec = new Map(sections.map((s) => [s, []]));
    rules.forEach((r) => {
      const s = String(r.section || "未分组").trim() || "未分组";
      if (!bySec.has(s)) bySec.set(s, []);
      bySec.get(s).push(r);
    });

    const swapped = [...sections];
    const tmp = swapped[idx];
    swapped[idx] = swapped[targetIdx];
    swapped[targetIdx] = tmp;

    const nextRules = [];
    const nextCustom = [];
    swapped.forEach((s) => {
      const bucket = bySec.get(s) || [];
      if (bucket.length) {
        bucket.forEach((r) => nextRules.push(r));
      } else {
        nextCustom.push(s);
      }
    });
    state.config.rules = nextRules;
    state.config.custom_rule_sections = nextCustom;
    reindexRulesOrder();
    scheduleAutoSave();
    populateRuleFilters();
    populateBulkBarOptions();
    renderRulesTable();
    renderRuleSectionsModal();
    showToast(t("toastSectionMovedFmt", { name: secName }), "success");
    return true;
  }

  function renameRuleSection(oldName, rawNewName) {
    const newName = String(rawNewName || "").trim();
    if (!newName || newName === oldName) {
      renderRuleSectionsModal();
      return;
    }
    if (getOrderedRuleSections().includes(newName)) {
      showToast(t("toastSectionExistsFmt", { name: newName }), "warn");
      renderRuleSectionsModal();
      return;
    }
    ((state.config && state.config.rules) || []).forEach((r) => {
      const cur = String(r.section || "未分组").trim() || "未分组";
      if (cur === oldName) r.section = newName;
    });
    const customSecs = ensureCustomRuleSections();
    const ci = customSecs.indexOf(oldName);
    if (ci >= 0) customSecs[ci] = newName;
    if (state.expandedGroups.rules.has(oldName)) {
      state.expandedGroups.rules.delete(oldName);
      state.expandedGroups.rules.add(newName);
    }
    const secSel = $("ruleSectionFilter");
    if (secSel && secSel.value === oldName) secSel.value = newName;
    if (state.mergingRuleSection === oldName) state.mergingRuleSection = newName;

    scheduleAutoSave();
    populateRuleFilters();
    populateBulkBarOptions();
    renderRulesTable();
    renderRuleSectionsModal();
    showToast(t("toastSectionRenamedFmt", { old: oldName, name: newName }), "success");
  }

  function mergeOrDeleteRuleSection(secName, mergeTarget) {
    const rules = (state.config && state.config.rules) || [];
    const customSecs = ensureCustomRuleSections();
    const matching = [];
    const remaining = [];
    rules.forEach((r) => {
      const cur = String(r.section || "未分组").trim() || "未分组";
      if (cur === secName && !isPinnedLastRule(r)) matching.push(r);
      else remaining.push(r);
    });

    const ci = customSecs.indexOf(secName);
    if (ci >= 0) customSecs.splice(ci, 1);

    if (mergeTarget && mergeTarget !== secName) {
      matching.forEach((r) => {
        r.section = mergeTarget;
      });
      let insertAt = 0;
      for (let i = remaining.length - 1; i >= 0; i--) {
        if ((String(remaining[i].section || "未分组").trim() || "未分组") === mergeTarget) {
          insertAt = i + 1;
          break;
        }
      }
      remaining.splice(insertAt, 0, ...matching);
      state.config.rules = remaining;
      const dstCi = customSecs.indexOf(mergeTarget);
      if (dstCi >= 0 && matching.length > 0) customSecs.splice(dstCi, 1);
      state.expandedGroups.rules.add(mergeTarget);
      reindexRulesOrder();
      state.mergingRuleSection = null;
      const secSel = $("ruleSectionFilter");
      if (secSel && secSel.value === secName) secSel.value = mergeTarget;
      scheduleAutoSave();
      populateRuleFilters();
      populateBulkBarOptions();
      renderHeader();
      renderRulesTable();
      renderRuleSectionsModal();
      showToast(t("toastSectionMergedFmt", { src: secName, n: matching.length, dst: mergeTarget }), "success");
      return;
    }

    matching.forEach((r) => state.selectedRules.delete(r.id));
    state.config.rules = remaining;
    reindexRulesOrder();
    state.mergingRuleSection = null;
    const secSel = $("ruleSectionFilter");
    if (secSel && secSel.value === secName) secSel.value = "";
    scheduleAutoSave();
    populateRuleFilters();
    populateBulkBarOptions();
    renderHeader();
    renderRulesTable();
    renderRuleSectionsModal();
    showToast(t("toastSectionDeletedFmt", { name: secName }), "success");
  }

  function populateRuleFilters() {
    const sections = getOrderedRuleSections();
    const secSel = $("ruleSectionFilter");
    const curSec = secSel.value;
    secSel.innerHTML =
      `<option value="">${escapeHtml(t("allSections"))}</option>` +
      sections.map((s) => `<option value="${escapeHtml(s)}">${escapeHtml(s)}</option>`).join("");
    if (sections.includes(curSec)) secSel.value = curSec;

    const modeSel = $("ruleModeFilter");
    const prevMode = modeSel.dataset.initialized ? modeSel.value : "";
    modeSel.dataset.initialized = "1";
    modeSel.innerHTML = `
      <option value="">${escapeHtml(t("allModes"))}</option>
      <option value="non_market">${escapeHtml(t("modeNonMarketOnly"))}</option>
      <option value="tier_controlled">${escapeHtml(t("modeTierControlled"))}</option>
      <option value="fixed_show">${escapeHtml(t("modeFixedShow"))}</option>
      <option value="fixed_hide">${escapeHtml(t("modeFixedHide"))}</option>
    `;
    modeSel.value = prevMode;
    populateRuleCondStageSelect();
  }

  function buildRuleRenderContext() {
    const marketMap = buildMarketLookup();
    const unit = state.config.display_unit || "d";
    const configuredStages = getConfiguredStages();
    const activeCondStageId = getActiveRuleCondStageId();
    const activeCondStageObj = configuredStages.find((s) => s.id === activeCondStageId) || configuredStages[0] || null;
    const baseCatalogMap = new Map(
      ((state.baseItemsCatalog && state.baseItemsCatalog.items) || []).map((x) => [x.en, x])
    );
    const sizeShortMap = t("minimapSizeShort") || { "": "无", "0": "大", "1": "中", "2": "小" };
    return { marketMap, unit, configuredStages, activeCondStageId, activeCondStageObj, baseCatalogMap, sizeShortMap };
  }

  function renderRuleGroupRowsHtml(groupKey, items, ctx) {
    const { marketMap, unit, configuredStages, activeCondStageId, activeCondStageObj, baseCatalogMap, sizeShortMap } = ctx;
    const rowsHtml = [];
    items.forEach(({ r, idx }) => {
      const isPinnedLast = isPinnedLastRule(r);
      const isSel = !isPinnedLast && state.selectedRules.has(r.id);
      const pm = isPinnedLast ? "fixed_show" : r.price_mode || "stage_default";
      const modeCls =
        pm === "fixed_show" ? "mode-fixed-show" : pm === "fixed_hide" ? "mode-fixed-hide" : pm === "auto" ? "mode-auto" : "";
      const locked = isPinnedLast || pm === "fixed_show" || pm === "fixed_hide";

      const pills = configuredStages
        .map((st) => {
          const sid = st.id;
          const act = isPinnedLast
            ? "Show"
            : pm === "fixed_show"
            ? "Show"
            : pm === "fixed_hide"
            ? "Hide"
            : (r.stage_actions && r.stage_actions[sid]) || r.action || "Show";
          const tip = isPinnedLast ? t("tipPinnedLastTag") : buildRuleStagePillTitle(r, st, act);
          return `<button type="button" class="stage-pill ${act === "Show" ? "on" : "off"} ${
            locked ? "locked" : ""
          }" data-rule-stage="${r.id}" data-stage-id="${escapeHtml(sid)}" ${locked ? "disabled" : ""} title="${escapeHtml(
            tip
          )}">${escapeHtml(getStageShortLabel(st))}</button>`;
        })
        .join("");

      let marketHint = "";
      const hits = (r.base_types || []).map((bt) => marketMap.get(bt)).filter(Boolean);
      if (hits.length) {
        const vals = hits
          .map((h) => (unit === "d" ? h.price_d : unit === "c" ? h.price_c : h.price_e))
          .filter((v) => v != null);
        if (vals.length) {
          const hi = Math.max(...vals);
          const lo = Math.min(...vals);
          const prec = unit === "d" ? 2 : 1;
          const uLbl = unit.toUpperCase();
          const txt = Math.abs(hi - lo) < 0.01 ? `${hi.toFixed(prec)}${uLbl}` : `${lo.toFixed(prec)}~${hi.toFixed(prec)}${uLbl}`;
          marketHint = `<span class="tag tag-gold">${txt}</span>`;
        }
      }

      const activeStageAct =
        pm === "fixed_show"
          ? "Show"
          : pm === "fixed_hide"
          ? "Hide"
          : (r.stage_actions && r.stage_actions[activeCondStageId]) || r.action || "Show";
      const condSummaryHtml = isPinnedLast
        ? `<div class="rule-cond-card is-pinned-locked"><span class="rule-cond-tag">${escapeHtml(
            t("condAllItemsTag")
          )}</span><span class="rule-cond-locked-hint">${escapeHtml(t("pinnedLastCondHint"))}</span></div>`
        : summarizeRuleConditionsHtml(
            r,
            marketMap,
            baseCatalogMap,
            activeCondStageId,
            activeCondStageObj,
            activeStageAct === "Show",
            marketHint
          );
      const tierDriven = isRuleControlledByPriceTiers(r);
      const hasMinimap = r.minimap_size !== "" && r.minimap_size !== null && r.minimap_size !== undefined;
      const ruleMinimapSvg = renderMinimapIconSvg(
        r.minimap_shape || "Star",
        r.minimap_color || "Yellow",
        hasMinimap ? String(r.minimap_size) : "",
        15
      );
      const ruleMinimapShort = sizeShortMap[hasMinimap ? String(r.minimap_size) : ""] || "-";
      const ruleMinimapTip = `${t("tipRuleMinimapBtn")} (${formatMinimapSummaryText(
        hasMinimap ? String(r.minimap_size) : "",
        r.minimap_color,
        r.minimap_shape
      )})`;
      const curPlayEffect = r.play_effect || "";
      const curSoundFile = r.sound_file || "";
      const styleCellHtml = tierDriven
        ? `<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
            <button type="button" class="btn btn-sm" data-jump-colors="1" title="${escapeHtml(t("tipTierControlled"))}">${escapeHtml(t("lblTierControlled"))}</button>
          </div>`
        : `<div style="display:flex;flex-direction:column;gap:5px;">
            <div class="inline-pair" style="flex-wrap:wrap;">
              <span class="poe-drop-mini" style="${renderDropStyle(r, 0.31)}">${escapeHtml((r.title || "Item").slice(0, 12))}</span>
              <select class="select-cell" data-rule-preset="${r.id}" data-lazy-options="rule-preset" title="${escapeHtml(t("lblQuickPreset"))}">${buildLazyOptionHtml("", t("lblCustomStyle"))}</select>
              <input type="color" class="color-wheel" title="${escapeHtml(t("lblTextColor"))}" data-rule-color="text_color" value="${rgbStrToHex(r.text_color, "#ffffff")}" />
              <input type="color" class="color-wheel" title="${escapeHtml(t("lblBorderColor"))}" data-rule-color="border_color" value="${rgbStrToHex(r.border_color, "#ffffff")}" />
              <input type="color" class="color-wheel" title="${escapeHtml(t("lblBgColor"))}" data-rule-color="background_color" value="${rgbStrToHex(r.background_color, "#121216")}" />
              <input class="input-cell" style="width:54px;text-align:center;" type="number" min="0" max="100" step="1" data-rule-field="font_size" value="${clampFontSize(r.font_size, 36)}" title="0 ~ 100" />
            </div>
            <div class="inline-pair" style="flex-wrap:wrap;">
              <button type="button" class="minimap-trigger-btn ${hasMinimap ? "has-icon" : ""}" data-rule-minimap="${r.id}" title="${escapeHtml(ruleMinimapTip)}">${ruleMinimapSvg}<span>${escapeHtml(ruleMinimapShort)}</span></button>
              <select class="select-cell" style="max-width:112px;" data-rule-field="play_effect" data-lazy-options="play-effect" title="${escapeHtml(t("lblBeam"))}">${buildLazyOptionHtml(curPlayEffect, formatPlayEffectLabel(curPlayEffect))}</select>
              <select class="select-cell" style="max-width:155px;" data-rule-field="sound_file" data-lazy-options="rule-sound" title="${escapeHtml(t("lblSound"))}">${buildLazyOptionHtml(curSoundFile, curSoundFile || t("noSound"))}</select>
              <button class="btn-play" type="button" data-play-sound="${escapeHtml(curSoundFile)}" title="${escapeHtml(t("tipPlaySoundBtn"))}">${escapeHtml(t("btnPlay"))}</button>
            </div>
          </div>`;

      const isCustom = isCustomRule(r);
      const customTagHtml = isCustom
        ? `<span class="tag-custom-rule" title="${escapeHtml(t("tipCustomRuleTag"))}">${escapeHtml(t("tagCustomRule"))}</span>`
        : isPinnedLast
        ? `<span class="tag-pinned-last" title="${escapeHtml(t("tipPinnedLastTag"))}">${escapeHtml(t("tagPinnedLast"))}</span>`
        : "";
      const rowClasses = [isSel ? "row-selected" : "", isCustom ? "is-custom-rule" : ""].filter(Boolean).join(" ");

      rowsHtml.push(`
      <tr data-rule-id="${r.id}" data-group-parent="${escapeHtml(groupKey)}" class="${rowClasses}">
        <td class="col-chk"><input type="checkbox" class="bulk-chk" data-bulk-kind="rules" data-bulk-id="${escapeHtml(r.id)}" data-bulk-idx="${idx}" ${isSel ? "checked" : ""} ${isPinnedLast ? "disabled" : ""} /></td>
        <td class="row-idx">${idx + 1}</td>
        <td><input class="input-cell" maxlength="10" data-rule-field="section" value="${escapeHtml(r.section || "")}" ${isPinnedLast ? "disabled" : ""} /></td>
        <td data-rule-note-target="${escapeHtml(r.id)}"><div class="rule-name-cell">${customTagHtml}<textarea class="input-cell rule-title-textarea auto-grow-textarea" rows="1" maxlength="150" data-single-line-submit="1" data-rule-field="title" data-rule-note-target="${escapeHtml(r.id)}" ${isPinnedLast ? "disabled" : ""}>${escapeHtml(r.title || "")}</textarea></div></td>
        <td>
          <select class="select-cell ${modeCls}" data-rule-field="price_mode" title="${escapeHtml(
            isPinnedLast ? t("tipPinnedLastTag") : t("tipRuleMode")
          )}" ${isPinnedLast ? "disabled" : ""}>
            <option value="auto" ${pm === "auto" ? "selected" : ""}>${escapeHtml(t("modeAuto"))}</option>
            <option value="stage_default" ${pm === "stage_default" ? "selected" : ""}>${escapeHtml(t("modeStageDefault"))}</option>
            <option value="fixed_show" ${pm === "fixed_show" ? "selected" : ""}>${escapeHtml(t("modeFixedShow"))}</option>
            <option value="fixed_hide" ${pm === "fixed_hide" ? "selected" : ""}>${escapeHtml(t("modeFixedHide"))}</option>
          </select>
        </td>
        <td><div class="stage-pills">${pills}</div></td>
        <td>${condSummaryHtml}</td>
        <td>${styleCellHtml}</td>
        <td style="text-align:center;">
          <button class="btn-more" type="button" data-rule-menu="${r.id}" title="${escapeHtml(t("colOps"))}">⋯</button>
        </td>
      </tr>`);
    });
    return rowsHtml.join("");
  }

  function renderRulesTable() {
    const rules = state.config.rules || [];
    const q = ($("ruleSearch").value || "").trim().toLowerCase();
    const secF = $("ruleSectionFilter").value;
    const modeF = $("ruleModeFilter").value;

    const hasActiveFilter = Boolean(q || secF || modeF);
    state.groupHasFilter.rules = hasActiveFilter;
    const filtered = rules.filter((r) => {
      if (secF && r.section !== secF) return false;
      const tierDriven = isRuleControlledByPriceTiers(r);
      if (modeF === "non_market" && tierDriven) return false;
      if (modeF === "tier_controlled" && !tierDriven) return false;
      if ((modeF === "fixed_show" || modeF === "fixed_hide") && (r.price_mode || "stage_default") !== modeF) return false;
      if (q) {
        const hay = `${r.section} ${r.title} ${(r.classes || []).join(" ")} ${(r.base_types || []).join(" ")}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    // Group rules into contiguous section runs so exact top-to-bottom POE2 priority order is 100% preserved
    const ruleGroups = [];
    const seenSecCount = new Map();
    filtered.forEach((r, flatIdx) => {
      const secName = String(r.section || "未分组");
      const lastG = ruleGroups[ruleGroups.length - 1];
      if (lastG && lastG.section === secName) {
        lastG.items.push({ r, idx: flatIdx });
      } else {
        const occ = (seenSecCount.get(secName) || 0) + 1;
        seenSecCount.set(secName, occ);
        const key = occ === 1 ? secName : `${secName}#${occ}`;
        ruleGroups.push({ key, section: secName, items: [{ r, idx: flatIdx }] });
      }
    });

    const groupKeys = ruleGroups.map((g) => g.key);
    if (!state.expandedGroupsInited.rules && groupKeys.length) {
      state.expandedGroups.rules.add(groupKeys[0]);
      state.expandedGroupsInited.rules = true;
    }

    const grpMap = new Map();
    const bucketMeta = new Map();
    ruleGroups.forEach((g) => {
      grpMap.set(
        g.key,
        g.items.filter((x) => !isPinnedLastRule(x.r)).map((x) => x.r.id)
      );
      bucketMeta.set(g.key, { items: g.items });
    });
    state.groupItemsMap.rules = grpMap;
    state.groupBuckets.rules = bucketMeta;
    $("countRules").textContent = String(rules.length);
    $("ruleFilterMeta").textContent = t("countRowsFmt", { n: filtered.length });
    state.visibleRuleIds = filtered.filter((r) => !isPinnedLastRule(r)).map((r) => r.id);
    updateGroupToggleButton("rules", "btnToggleRuleGroups", groupKeys, hasActiveFilter);

    if (!ruleGroups.length) {
      $("rulesTableBody").innerHTML = `<tr><td colspan="9" style="text-align:center;padding:36px;color:var(--text-muted);">${escapeHtml(
        t("selectNoMatch")
      )}</td></tr>`;
      updateBulkBarUI("rules");
      return;
    }

    const ctx = buildRuleRenderContext();
    const htmlParts = [];
    ruleGroups.forEach((g) => {
      const isExpanded = hasActiveFilter || state.expandedGroups.rules.has(g.key);
      const fromNo = g.items[0].idx + 1;
      const toNo = g.items[g.items.length - 1].idx + 1;
      let selCnt = 0;
      g.items.forEach(({ r }) => {
        if (state.selectedRules.has(r.id)) selCnt++;
      });

      htmlParts.push(`
        <tr class="group-header-row ${isExpanded ? "" : "collapsed"}" data-group-toggle="rules" data-group-key="${escapeHtml(g.key)}">
          <td class="col-chk"><input type="checkbox" class="bulk-chk" data-group-chk="rules" data-group-key="${escapeHtml(g.key)}" ${
        selCnt === g.items.length && g.items.length > 0 ? "checked" : ""
      } title="${escapeHtml(t("tipSelectAllVisible"))}" /></td>
          <td colspan="8" class="group-header-cell">
            <div class="group-header-inner">
              <div class="group-header-left">
                <span class="group-chevron">▾</span>
                <span class="group-title">${escapeHtml(g.section)}</span>
                <span class="group-count-pill">${escapeHtml(t("groupCountFmt", { n: g.items.length }))}</span>
                <span class="tag">${escapeHtml(t("groupPriorityRangeFmt", { from: fromNo, to: toNo }))}</span>
                <span class="tag tag-gold ${selCnt > 0 ? "" : "hidden"}" data-group-sel-badge="${escapeHtml(g.key)}">${
        selCnt > 0 ? escapeHtml(t("groupSelectedFmt", { n: selCnt })) : ""
      }</span>
              </div>
              <div class="group-header-right">
                <span data-group-hint="1">${escapeHtml(isExpanded ? t("groupClickCollapseHint") : t("groupClickExpandHint"))}</span>
              </div>
            </div>
          </td>
        </tr>`);

      if (isExpanded) {
        htmlParts.push(renderRuleGroupRowsHtml(g.key, g.items, ctx));
      }
    });

    $("rulesTableBody").innerHTML = htmlParts.join("");
    updateBulkBarUI("rules");
    if (window.KaKaSelect) window.KaKaSelect.sync($("rulesTableBody"));
    if (window.KaKaUI) requestAnimationFrame(() => window.KaKaUI.syncAutoTextareas($("rulesTableBody")));
    syncTableStickyHeaderHeight();
  }

  /* ---- Batch Selection & Bulk Action Bar Helpers ---- */
  function _bulkMeta(kind) {
    if (kind === "market") {
      return {
        set: state.selectedMarket,
        visible: state.visibleMarketIds,
        bar: $("marketBulkBar"),
        count: $("marketBulkCount"),
        chkAll: $("chkAllMarket"),
      };
    }
    if (kind === "tablets") {
      return {
        set: state.selectedTablets,
        visible: state.visibleTabletIds,
        bar: $("tabletsBulkBar"),
        count: $("tabletsBulkCount"),
        chkAll: $("chkAllTablets"),
      };
    }
    if (kind === "uniques") {
      return {
        set: state.selectedUniques,
        visible: state.visibleUniqueIds,
        bar: $("uniquesBulkBar"),
        count: $("uniquesBulkCount"),
        chkAll: $("chkAllUniques"),
      };
    }
    return {
      set: state.selectedRules,
      visible: state.visibleRuleIds,
      bar: $("rulesBulkBar"),
      count: $("rulesBulkCount"),
      chkAll: $("chkAllRules"),
    };
  }

  function updateBulkBarUI(kind) {
    const m = _bulkMeta(kind);
    if (!m.bar || !m.count || !m.chkAll) return;
    const n = m.set.size;
    m.bar.classList.toggle("hidden", n === 0);
    m.count.textContent = t("bulkSelectedFmt", { n });
    const vis = m.visible || [];
    if (!vis.length) {
      m.chkAll.checked = false;
      m.chkAll.indeterminate = false;
    } else {
      let visSelected = 0;
      vis.forEach((id) => {
        if (m.set.has(id)) visSelected++;
      });
      m.chkAll.checked = visSelected === vis.length;
      m.chkAll.indeterminate = visSelected > 0 && visSelected < vis.length;
    }
    syncGroupHeaderCheckboxes(kind);
    if (n > 0 && window.KaKaSelect) {
      window.KaKaSelect.sync(m.bar);
    }
  }

  function populateBulkBarOptions() {
    const sortedTiers = getSortedTiers();
    const tierOptsHtml = sortedTiers
      .map((tr) => `<option value="${tr.id}">${escapeHtml(state.lang === "en" ? tr.name_en || tr.name_zh : tr.name_zh)}</option>`)
      .join("");
    const overrideModeHtml = `
      <option value="auto">${escapeHtml(t("itemModeAuto"))}</option>
      <option value="fixed_show">${escapeHtml(t("itemModeFixedShow"))}</option>
      <option value="fixed_hide">${escapeHtml(t("itemModeFixedHide"))}</option>
      <option value="pin_tier">${escapeHtml(t("itemModePinTier"))}</option>`;

    const bmFloor = $("bulkMarketFloor");
    if (bmFloor) {
      const prevF = bmFloor.options.length ? bmFloor.value : "";
      const floorOptsHtml = [
        `<option value="">${escapeHtml(t("marketFloorTierAuto"))}</option>`,
        ...sortedTiers.map((tr) => {
          const nm = state.lang === "en" ? tr.name_en || tr.name_zh : tr.name_zh;
          const shortNm = nm.split(" ")[0];
          return `<option value="${tr.id}">${escapeHtml(t("marketFloorTierFmt", { name: shortNm }))}</option>`;
        }),
      ].join("");
      bmFloor.innerHTML = floorOptsHtml;
      bmFloor.value = Array.from(bmFloor.options).some((o) => o.value === prevF) ? prevF : "";
    }

    const bmSound = $("bulkMarketSound");
    if (bmSound) {
      const prevS = bmSound.value || "__auto__";
      const sOpts = [
        `<option value="__auto__">${escapeHtml(t("marketSoundBulkAuto"))}</option>`,
        `<option value="__none__">${escapeHtml(t("marketSoundMute"))}</option>`,
        ...state.soundFiles.map((f) => `<option value="${escapeHtml(f)}">${escapeHtml(f)}</option>`),
      ];
      bmSound.innerHTML = sOpts.join("");
      bmSound.value = prevS;
    }

    const bmStagePills = $("bulkMarketStagePills");
    if (bmStagePills) {
      const editableStages = getConfiguredStages().filter((s) => !isStrictPriceStage(s));
      const validIds = new Set(editableStages.map((s) => s.id));
      state.bulkMarketStages.forEach((sid) => {
        if (!validIds.has(sid)) state.bulkMarketStages.delete(sid);
      });
      bmStagePills.innerHTML = editableStages
        .map((st) => {
          const active = state.bulkMarketStages.has(st.id);
          const fullName = `${st.order}. ${getStageDisplayName(st)}`;
          return `<button type="button" class="bulk-stage-pill ${active ? "active" : ""}" data-bulk-stage-toggle="${escapeHtml(
            st.id
          )}" title="${escapeHtml(fullName)}">${escapeHtml(getStageShortLabel(st))}</button>`;
        })
        .join("");
    }

    const btMode = $("bulkTabletMode");
    const btTier = $("bulkTabletTier");
    const btTierWrap = $("bulkTabletTierWrap");
    if (btMode && btTier) {
      const prevM = btMode.value || "fixed_hide";
      const prevT = btTier.value;
      btMode.innerHTML = overrideModeHtml;
      btMode.value = prevM;
      btTier.innerHTML = tierOptsHtml;
      if (prevT) btTier.value = prevT;
      if (btTierWrap) btTierWrap.classList.toggle("hidden", btMode.value !== "fixed_show" && btMode.value !== "pin_tier");
    }

    const buFloor = $("bulkUniqueFloor");
    if (buFloor) {
      const sortedUTiers = getSortedUniqueTiers();
      const prevF = buFloor.options.length ? buFloor.value : "";
      const floorOptsHtml = [
        `<option value="">${escapeHtml(t("marketFloorTierAuto"))}</option>`,
        ...sortedUTiers.map((tr) => {
          const nm = state.lang === "en" ? tr.name_en || tr.name_zh : tr.name_zh;
          const shortNm = nm.split(" ")[0];
          return `<option value="${tr.id}">${escapeHtml(t("marketFloorTierFmt", { name: shortNm }))}</option>`;
        }),
      ].join("");
      buFloor.innerHTML = floorOptsHtml;
      buFloor.value = Array.from(buFloor.options).some((o) => o.value === prevF) ? prevF : "";
    }
    const buSound = $("bulkUniqueSound");
    if (buSound) {
      const prevS = buSound.value || "__auto__";
      buSound.innerHTML = [
        `<option value="__auto__">${escapeHtml(t("marketSoundBulkAuto"))}</option>`,
        `<option value="__none__">${escapeHtml(t("marketSoundMute"))}</option>`,
        ...state.soundFiles.map((f) => `<option value="${escapeHtml(f)}">${escapeHtml(f)}</option>`),
      ].join("");
      buSound.value = prevS;
    }
    const buStagePills = $("bulkUniqueStagePills");
    if (buStagePills) {
      const editableStages = getConfiguredStages().filter((s) => !isStrictPriceStage(s));
      const validIds = new Set(editableStages.map((s) => s.id));
      state.bulkUniqueStages.forEach((sid) => {
        if (!validIds.has(sid)) state.bulkUniqueStages.delete(sid);
      });
      buStagePills.innerHTML = editableStages
        .map((st) => {
          const active = state.bulkUniqueStages.has(st.id);
          const fullName = `${st.order}. ${getStageDisplayName(st)}`;
          return `<button type="button" class="bulk-stage-pill ${active ? "active" : ""}" data-bulk-unique-stage-toggle="${escapeHtml(
            st.id
          )}" title="${escapeHtml(fullName)}">${escapeHtml(getStageShortLabel(st))}</button>`;
        })
        .join("");
    }

    const brSection = $("bulkRuleSection");
    if (brSection) {
      const sections = getOrderedRuleSections();
      const prevSec = brSection.value;
      brSection.innerHTML = sections
        .map((s) => `<option value="${escapeHtml(s)}">${escapeHtml(s)}</option>`)
        .join("");
      if (prevSec && sections.includes(prevSec)) brSection.value = prevSec;
    }

    const brMode = $("bulkRuleMode");
    if (brMode) {
      const prev = brMode.value || "fixed_show";
      brMode.innerHTML = `
        <option value="auto">${escapeHtml(t("modeAuto"))}</option>
        <option value="stage_default">${escapeHtml(t("modeStageDefault"))}</option>
        <option value="fixed_show">${escapeHtml(t("modeFixedShow"))}</option>
        <option value="fixed_hide">${escapeHtml(t("modeFixedHide"))}</option>`;
      brMode.value = prev;
    }

    const brStage = $("bulkRuleStage");
    const brStageAct = $("bulkRuleStageAct");
    if (brStage && brStageAct) {
      const stagesArr = getConfiguredStages();
      const prevS = brStage.value || "all_stages";
      const prevA = brStageAct.value || "Show";
      const stageOpts = stagesArr
        .map((st) => `<option value="${escapeHtml(st.id)}">${escapeHtml(`${st.order}. ${getStageDisplayName(st)}`)}</option>`)
        .join("");
      brStage.innerHTML = `<option value="all_stages">${escapeHtml(t("bulkAllStagesFmt", { n: stagesArr.length }))}</option>${stageOpts}`;
      brStage.value = prevS === "all_stages" || stagesArr.some((s) => s.id === prevS) ? prevS : "all_stages";
      brStageAct.innerHTML = `
        <option value="Show">${escapeHtml(t("actionShow"))}</option>
        <option value="Hide">${escapeHtml(t("actionHide"))}</option>`;
      brStageAct.value = prevA;
    }

    const brPreset = $("bulkRulePreset");
    if (brPreset) {
      const prev = brPreset.value || "gold";
      const presetsDict = t("presets");
      brPreset.innerHTML = Object.keys(THEME_PRESETS)
        .map((k) => `<option value="${k}">${escapeHtml(presetsDict[k] || k)}</option>`)
        .join("");
      brPreset.value = prev;
    }

    const brSound = $("bulkRuleSound");
    if (brSound) {
      const prev = brSound.value;
      brSound.innerHTML = buildSoundOptionsHtml(prev || "");
    }
  }

  /* ---- Reusable Sidebar Price Tier Cards & Tier Style Editor Modal (Currency & Uniques) ---- */
  function getTiersArrayByKind(kind) {
    if (!state.config) return [];
    if (kind === "uniques") {
      if (!Array.isArray(state.config.unique_tiers)) state.config.unique_tiers = [];
      return state.config.unique_tiers;
    }
    if (!Array.isArray(state.config.price_tiers)) state.config.price_tiers = [];
    return state.config.price_tiers;
  }

  function renderTierSidebarList(kind) {
    const tiers = getTiersArrayByKind(kind);
    const listEl = $(kind === "uniques" ? "uniqueTiersList" : "marketTiersList");
    const cntEl = $(kind === "uniques" ? "uniqueTiersCount" : "marketTiersCount");
    if (cntEl) cntEl.textContent = String(tiers.length);
    if (!listEl) return;

    listEl.innerHTML = tiers
      .map((tier) => {
        const previewTxt = formatTierPreviewText(tier);
        const hasMm = tier.minimap_size !== "" && tier.minimap_size != null;
        const mmSvg = hasMm
          ? renderMinimapIconSvg(tier.minimap_shape || "Star", tier.minimap_color || "Yellow", String(tier.minimap_size), 14)
          : "";
        const sndTxt = tier.sound_file || t("noSound");
        return `
        <div class="sidebar-tier-card" data-stc-kind="${escapeHtml(kind)}" data-stc-id="${escapeHtml(tier.id)}" title="${escapeHtml(
          t("tipEditTierCard")
        )}">
          <div class="stc-top">
            <div class="stc-preview-pill" style="${renderDropStyle(tier, 0.3)}">${escapeHtml(previewTxt)}</div>
          </div>
          <div class="stc-meta">
            <div class="stc-meta-left">
              ${mmSvg}
              <span>${escapeHtml(formatTierRangeLabel(tier))}</span>
              <span>·</span>
              <span class="stc-sound" title="${escapeHtml(sndTxt)}">${escapeHtml(sndTxt)}</span>
            </div>
            <div class="stc-ops">
              <button type="button" class="btn btn-xs" data-stc-edit="${escapeHtml(tier.id)}" data-stc-kind="${escapeHtml(
          kind
        )}">${escapeHtml(t("btnEditShort"))}</button>
            </div>
          </div>
        </div>`;
      })
      .join("");
  }

  function renderTiers() {
    renderTierSidebarList("market");
    renderTierSidebarList("uniques");
    if (state.editingTierTarget && $("tierEditorModal") && !$("tierEditorModal").classList.contains("hidden")) {
      renderTierEditorModal();
    }
  }

  function openTierEditorModal(kind, tierId) {
    if (isEditLocked()) return;
    const tiers = getTiersArrayByKind(kind);
    const tier = tiers.find((tr) => tr.id === tierId);
    if (!tier) return;
    state.editingTierTarget = { kind, id: tierId };
    renderTierEditorModal();
    $("tierEditorModal").classList.remove("hidden");
  }

  function closeTierEditorModal() {
    state.editingTierTarget = null;
    if ($("tierEditorModal")) $("tierEditorModal").classList.add("hidden");
  }

  function renderTierEditorModal() {
    const tgt = state.editingTierTarget;
    if (!tgt) return;
    const tiers = getTiersArrayByKind(tgt.kind);
    const idx = tiers.findIndex((tr) => tr.id === tgt.id);
    const tier = tiers[idx];
    if (!tier) {
      closeTierEditorModal();
      return;
    }
    const dd = state.dropdowns;
    const presetsDict = t("presets");
    const nameVal = state.lang === "en" ? tier.name_en || tier.name_zh : tier.name_zh || tier.name_en;
    $("tierEditorModalTitle").textContent = `${t("modalTierEditorTitle")} · ${nameVal}`;
    const delBtn = $("tierEditorDeleteBtn");
    if (delBtn) delBtn.disabled = tiers.length <= 1 || state.serverStopped;

    const presetChips = Object.keys(THEME_PRESETS)
      .map(
        (pk) =>
          `<button type="button" class="preset-chip" data-tier-preset="${pk}">${escapeHtml(presetsDict[pk] || pk)}</button>`
      )
      .join("");
    const tierSoundOpts = [
      `<option value="" ${!tier.sound_file ? "selected" : ""}>${escapeHtml(t("tierNoSoundOpt"))}</option>`,
      ...state.soundFiles.map(
        (f) => `<option value="${escapeHtml(f)}" ${f === tier.sound_file ? "selected" : ""}>${escapeHtml(f)}</option>`
      ),
    ].join("");
    const showVoiceLevel = tgt.kind !== "uniques";

    $("tierEditorModalBody").innerHTML = `
      <div class="tier-editor-preview-bar">
        <div class="poe-drop" id="tierEditorPreviewDrop" style="${renderDropStyle(tier, 0.42)}">${escapeHtml(
      formatTierPreviewText(tier)
    )}</div>
      </div>
      <div class="tier-controls-rows" style="gap:10px;">
        <div class="tier-row-top" style="grid-template-columns: 1.5fr 1.1fr 0.75fr 1fr ${showVoiceLevel ? "1.1fr" : ""};">
          <div class="ctrl">
            <label>${escapeHtml(t("colAutoTier"))}</label>
            <input class="input" style="font-weight:600;" maxlength="20" data-tier-field="${state.lang === "en" ? "name_en" : "name_zh"}" value="${escapeHtml(
      nameVal
    )}" />
          </div>
          <div class="ctrl" title="${escapeHtml(t("tipMinThreshold"))}">
            <label>${escapeHtml(t("lblThreshold"))}</label>
            <div class="inline-pair">
              <input class="input" style="width:70px;" type="number" step="0.1" min="0" max="999999" data-tier-field="min_value" value="${tier.min_value}" />
              <select class="select" style="flex:1;" data-tier-field="unit" ${
                getAvailableUnits().length <= 1 ? "disabled" : ""
              }>${buildUnitOptionsHtml(tier.unit)}</select>
            </div>
          </div>
          <div class="ctrl" title="${escapeHtml(t("tipFontSize"))}">
            <label>${escapeHtml(t("lblFontSize"))}</label>
            <input class="input" style="width:82px;text-align:center;" type="number" min="0" max="100" step="1" data-tier-field="font_size" value="${clampFontSize(
              tier.font_size,
              40
            )}" />
          </div>
          <div class="ctrl" title="${escapeHtml(t("tipBeamSelect"))}">
            <label>${escapeHtml(t("lblBeam"))}</label>
            <select class="select" data-tier-field="play_effect">
              ${dd.play_effects
                .map((p) => `<option value="${escapeHtml(p)}" ${tier.play_effect === p ? "selected" : ""}>${escapeHtml(formatPlayEffectLabel(p))}</option>`)
                .join("")}
            </select>
          </div>
          ${
            showVoiceLevel
              ? `<div class="ctrl" title="${escapeHtml(t("tipTierVoiceLevel"))}">
                  <label>${escapeHtml(t("lblTierVoiceLevel"))}</label>
                  <select class="select" data-tier-field="voice_level">
                    ${(dd.voice_levels || ["jackpot", "ultra", "high", "mid", "low"])
                      .map((vl) => {
                        const curVl = resolveTierVoiceLevel(tier, idx);
                        const lblMap = t("voiceLevelLabels") || {};
                        return `<option value="${escapeHtml(vl)}" ${curVl === vl ? "selected" : ""}>${escapeHtml(lblMap[vl] || vl)}</option>`;
                      })
                      .join("")}
                  </select>
                </div>`
              : ""
          }
        </div>

        <div class="ctrl">
          <label>${escapeHtml(t("lblQuickPreset"))}</label>
          <div class="tier-preset-strip">${presetChips}</div>
        </div>

        <div class="tier-row-colors">
          <div class="ctrl">
            <label>${escapeHtml(t("lblTextColor"))}</label>
            ${buildSwatchPickerHtml(TEXT_SWATCHES, tier.text_color, "data-tier-swatch", "text_color", false)}
          </div>
          <div class="ctrl">
            <label>${escapeHtml(t("lblBorderColor"))}</label>
            ${buildSwatchPickerHtml(BORDER_SWATCHES, tier.border_color, "data-tier-swatch", "border_color", false)}
          </div>
          <div class="ctrl">
            <label>${escapeHtml(t("lblBgColor"))}</label>
            ${buildSwatchPickerHtml(BG_SWATCHES, tier.background_color, "data-tier-swatch", "background_color", true)}
          </div>
        </div>

        <div class="tier-row-media">
          <div class="ctrl">
            <label>${escapeHtml(t("lblIcon"))}</label>
            <div class="inline-pair">
              <button type="button" class="minimap-trigger-btn ${
                tier.minimap_size !== "" && tier.minimap_size != null ? "has-icon" : ""
              }" data-tier-minimap="${escapeHtml(tier.id)}" data-tier-kind="${escapeHtml(tgt.kind)}" title="${escapeHtml(
      t("tipRuleMinimapBtn")
    )}" style="min-width:34px;padding:0 6px;">${renderMinimapIconSvg(
      tier.minimap_shape || "Star",
      tier.minimap_color || "Yellow",
      tier.minimap_size !== "" && tier.minimap_size != null ? String(tier.minimap_size) : "",
      16
    )}</button>
              <select class="select" style="width:88px;" data-tier-field="minimap_size">
                <option value="" ${tier.minimap_size === "" ? "selected" : ""}>${escapeHtml(formatMinimapSizeLabel(""))}</option>
                <option value="0" ${tier.minimap_size === "0" ? "selected" : ""}>${escapeHtml(formatMinimapSizeLabel("0"))}</option>
                <option value="1" ${tier.minimap_size === "1" ? "selected" : ""}>${escapeHtml(formatMinimapSizeLabel("1"))}</option>
                <option value="2" ${tier.minimap_size === "2" ? "selected" : ""}>${escapeHtml(formatMinimapSizeLabel("2"))}</option>
              </select>
              <select class="select" style="flex:1;" data-tier-field="minimap_color">
                ${dd.minimap_colors
                  .map((c) => `<option value="${escapeHtml(c)}" ${tier.minimap_color === c ? "selected" : ""}>${escapeHtml(formatMinimapColorLabel(c))}</option>`)
                  .join("")}
              </select>
              <select class="select" style="flex:1;" data-tier-field="minimap_shape">
                ${dd.minimap_shapes
                  .map((s) => `<option value="${escapeHtml(s)}" ${tier.minimap_shape === s ? "selected" : ""}>${escapeHtml(formatMinimapShapeLabel(s))}</option>`)
                  .join("")}
              </select>
            </div>
          </div>

          <div class="ctrl" title="${escapeHtml(t("tipTierSoundMode"))}">
            <label>${escapeHtml(t("lblSound"))}</label>
            <div class="inline-pair">
              <select class="select" style="flex:1;min-width:160px;" data-tier-field="sound_file">${tierSoundOpts}</select>
              <button class="btn-play" type="button" data-play-sound="${escapeHtml(tier.sound_file || "")}" title="${escapeHtml(
      t("tipPlaySoundBtn")
    )}" ${tier.sound_file ? "" : "disabled"}>${escapeHtml(t("btnPlay"))}</button>
            </div>
          </div>
        </div>

        <div>
          <label class="checkbox-label" title="${escapeHtml(t("tipDisableDropSound"))}">
            <input type="checkbox" data-tier-check="disable_drop_sound" ${tier.disable_drop_sound ? "checked" : ""} />
            <span>${escapeHtml(t("lblDisableDrop"))}</span>
          </label>
        </div>
      </div>`;
    if (window.KaKaSelect) window.KaKaSelect.sync($("tierEditorModalBody"));
  }

  function formatAutoPathForInput(rawVal) {
    const s = String(rawVal || "").trim();
    return !s || s.toLowerCase() === "auto" ? "" : s;
  }

  function getEffectiveResolvedOutputPath() {
    const raw = String((state.config && state.config.output_dir) || "auto").trim() || "auto";
    const matchedPreset = state.detectedDirs.find((d) => d.path === raw);
    return (matchedPreset && matchedPreset.resolved) || (raw.toLowerCase() !== "auto" ? raw : state.resolvedOutputDir) || "-";
  }

  function syncReplaceSoundsUI() {
    const replace = Boolean(state.config && state.config.replace_sounds_on_update);
    const hintText = replace ? t("soundSyncHintReplace") : t("soundSyncHintKeep");
    const chkSet = $("chkSettingsReplaceSounds");
    if (chkSet) chkSet.checked = replace;
    const hintSet = $("soundSyncModeHint");
    if (hintSet) hintSet.textContent = hintText;
    const chkConf = $("chkConfirmReplaceSounds");
    if (chkConf) chkConf.checked = replace;
    const hintConf = $("updateConfirmSoundHint");
    if (hintConf) hintConf.textContent = hintText;
    const outLine = $("updateConfirmOutputLine");
    if (outLine) outLine.textContent = t("modalUpdateOutputFmt", { path: getEffectiveResolvedOutputPath() });
  }

  function getConfiguredIdleTimeoutMinutes() {
    const raw = state.config && state.config.idle_timeout_minutes;
    const n = Number(raw);
    if (raw === undefined || raw === null || Number.isNaN(n)) return 30;
    return Math.max(0, Math.min(1440, Math.round(n)));
  }

  function renderIdleTimeoutSettings() {
    const mins = getConfiguredIdleTimeoutMinutes();
    const inp = $("idleTimeoutInput");
    if (inp && document.activeElement !== inp) {
      inp.value = String(mins);
    }
    const hint = $("idleTimeoutHint");
    if (hint) {
      hint.textContent = mins > 0 ? t("idleTimeoutHintFmt", { m: mins }) : t("idleTimeoutHintNever");
    }
    document.querySelectorAll("[data-idle-preset]").forEach((btn) => {
      btn.classList.toggle("active", Number(btn.dataset.idlePreset) === mins);
    });
  }

  /* ---- TAB 3: Simplified Stages & Settings ---- */
  function renderSettings() {
    if ($("outputDirInput") && document.activeElement !== $("outputDirInput")) {
      $("outputDirInput").value = formatAutoPathForInput(state.config.output_dir);
    }
    $("soundStatusHint").textContent = t("soundHintFmt", { n: state.soundFiles.length });
    const displayResolved = getEffectiveResolvedOutputPath();
    $("resolvedOutputHint").textContent = t("resolvedOutputFmt", { path: displayResolved || "-" });
    syncReplaceSoundsUI();
    renderIdleTimeoutSettings();

    $("quickDirs").innerHTML = state.detectedDirs
      .map(
        (d) =>
          `<button class="btn btn-sm" type="button" data-quick-dir="${escapeHtml(d.path)}" title="${escapeHtml(
            d.resolved || d.path
          )}">${escapeHtml(state.lang === "en" ? d.label_en : d.label_zh)}</button>`
      )
      .join("");

    renderAppUpdateUI();

    // Pure Filter Stage Management (CRUD + Batch Selection, cutoffs moved to Market left sidebar)
    renderMarketCutoffSidebar();
    const stagesArr = getConfiguredStages();
    const validIds = new Set(stagesArr.map((s) => s.id));
    Array.from(state.selectedStages).forEach((sid) => {
      if (!validIds.has(sid)) state.selectedStages.delete(sid);
    });
    const maxStages = (state.dropdowns && state.dropdowns.max_stages) || 10;
    if ($("countStages")) $("countStages").textContent = String(stagesArr.length);
    const limitHint = $("stagesLimitHint");
    if (limitHint) limitHint.textContent = t("stagesLimitFmt", { cur: stagesArr.length, max: maxStages });
    const btnAddStage = $("btnAddStage");
    if (btnAddStage) {
      const full = stagesArr.length >= maxStages;
      btnAddStage.disabled = Boolean(state.serverStopped || full);
      btnAddStage.title = full ? t("tipAddStageFull") : t("tipAddStage");
    }
    const fullStages = stagesArr.length >= maxStages;
    $("stagesList").innerHTML = stagesArr
      .map((s, idx) => {
        const isSel = state.selectedStages.has(s.id);
        const curName = state.lang === "en" ? s.name_en || s.name_zh || "" : s.name_zh || s.name_en || "";
        const curShort = getStageShortLabel(s);
        const curDesc = state.lang === "en" ? s.description_en || s.description_zh || "" : s.description_zh || s.description_en || "";
        const nameField = state.lang === "en" ? "name_en" : "name_zh";
        const descField = state.lang === "en" ? "description_en" : "description_zh";
        const delBtnHtml = s.is_custom
          ? `<button class="btn btn-sm btn-danger-text" type="button" data-stage-del="${escapeHtml(s.id)}" title="${escapeHtml(t("tipStageDeleteBtn"))}">${escapeHtml(t("btnDelete"))}</button>`
          : "";
        return `
        <div class="stage-row ${isSel ? "row-selected" : ""}" data-stage-idx="${idx}" data-stage-id="${escapeHtml(s.id)}">
          <input type="checkbox" class="bulk-chk" data-stage-bulk-chk="${escapeHtml(s.id)}" ${isSel ? "checked" : ""} />
          <label class="checkbox-label" title="${escapeHtml(t("tipStageEnabled"))}">
            <input type="checkbox" data-stage-check="enabled" ${s.enabled ? "checked" : ""} />
            <span>${escapeHtml(t("lblEnabled"))}</span>
          </label>
          <div class="stage-name-wrap">
            <input class="input" style="height:28px;font-weight:600;" type="text" maxlength="16" data-stage-field="${nameField}" value="${escapeHtml(curName)}" placeholder="${escapeHtml(t("phStageName"))}" />
            <span class="stage-title-file">${escapeHtml(s.filename)}</span>
          </div>
          <input class="input" style="height:28px;text-align:center;" type="text" maxlength="2" data-stage-field="short_label" value="${escapeHtml(curShort)}" placeholder="${escapeHtml(t("phStageShort"))}" title="${escapeHtml(t("lblNewStageShort"))}" />
          <input class="input" style="height:28px;" type="text" maxlength="100" data-stage-field="${descField}" value="${escapeHtml(curDesc)}" placeholder="${escapeHtml(t("phStageDesc"))}" />
          <div class="stage-row-actions">
            <button class="btn btn-sm" type="button" data-preview-stage="${escapeHtml(s.id)}" title="${escapeHtml(t("tipPreviewStageBtn"))}">${escapeHtml(t("btnPreview"))}</button>
            <button class="btn btn-sm" type="button" data-stage-clone="${escapeHtml(s.id)}" title="${escapeHtml(t("tipStageCloneBtn"))}" ${fullStages ? "disabled" : ""}>${escapeHtml(t("btnStageClone"))}</button>
            ${delBtnHtml}
          </div>
        </div>`;
      })
      .join("");
    updateStagesBulkBarUI();
  }

  function updateStagesBulkBarUI() {
    const stagesArr = getConfiguredStages();
    const selN = state.selectedStages.size;
    const bar = $("stagesBulkBar");
    const cnt = $("stagesBulkCount");
    const chkAll = $("chkAllStages");
    if (bar) bar.classList.toggle("hidden", selN === 0);
    if (cnt) cnt.textContent = t("stagesBulkSelectedFmt", { n: selN });
    if (chkAll) {
      chkAll.checked = stagesArr.length > 0 && selN === stagesArr.length;
      chkAll.indeterminate = selN > 0 && selN < stagesArr.length;
    }
  }

  function renderAll() {
    applyStaticI18n();
    renderHeader();
    populateMarketFilters();
    renderMarketTable();
    populateTabletFilters();
    renderTabletsTable();
    populateUniqueFilters();
    renderUniquesTable();
    populateRuleFilters();
    renderRulesTable();
    renderTiers();
    renderSettings();
    populateBulkBarOptions();
    updateBulkBarUI("market");
    updateBulkBarUI("tablets");
    updateBulkBarUI("uniques");
    updateBulkBarUI("rules");
    if ($("guideModal") && !$("guideModal").classList.contains("hidden")) {
      renderGuideModal();
    }
    if ($("priorityModal") && !$("priorityModal").classList.contains("hidden")) {
      renderPriorityModal();
    }
    if ($("changelogModal") && !$("changelogModal").classList.contains("hidden")) {
      renderChangelogModal();
    }
    if ($("minimapModal") && !$("minimapModal").classList.contains("hidden")) {
      renderMinimapModal();
    }
    if ($("updateConfirmModal") && !$("updateConfirmModal").classList.contains("hidden")) {
      syncReplaceSoundsUI();
    }
    applyReadOnlyLock();
    if (window.KaKaSelect) window.KaKaSelect.sync(document);
    if (window.KaKaUI) requestAnimationFrame(() => window.KaKaUI.syncAutoTextareas(document));
    if (state.dockCtrl) requestAnimationFrame(() => state.dockCtrl.syncPosition());
  }

  /* ---- Event Bindings ---- */
  function bindEvents() {
    // Settings gear icon toggle & Brand/Back-to-Workbench navigation
    const btnToggleSettings = $("btnToggleSettings");
    if (btnToggleSettings) {
      btnToggleSettings.addEventListener("click", () => {
        switchMainTab(state.activeTab === "settings" ? "workbench" : "settings");
      });
    }
    const brandHomeBtn = $("brandHomeBtn");
    if (brandHomeBtn) {
      brandHomeBtn.addEventListener("click", () => switchMainTab("workbench"));
    }
    const btnBackToWorkbench = $("btnBackToWorkbench");
    if (btnBackToWorkbench) {
      btnBackToWorkbench.addEventListener("click", () => switchMainTab("workbench"));
    }

    // Workbench segmented subviews
    document.querySelectorAll(".seg-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.activeSubview = btn.dataset.subview;
        document.querySelectorAll(".seg-btn").forEach((b) => b.classList.toggle("active", b === btn));
        document.querySelectorAll(".subview").forEach((v) => v.classList.toggle("active", v.id === `subview-${state.activeSubview}`));
        $("workbenchInner").classList.toggle("wide-mode", state.activeSubview === "rules");
        syncTableStickyHeaderHeight();
        if (window.KaKaUI) requestAnimationFrame(() => window.KaKaUI.syncAutoTextareas(document));
        if (state.dockCtrl) requestAnimationFrame(() => state.dockCtrl.syncPosition());
      });
    });

    const toggleTableGroupInPlace = (kind, grpRow, gk) => {
      const expSet = state.expandedGroups[kind];
      const wasExpanded = !grpRow.classList.contains("collapsed");
      const btnId =
        kind === "market"
          ? "btnToggleMarketGroups"
          : kind === "tablets"
          ? "btnToggleTabletGroups"
          : kind === "uniques"
          ? "btnToggleUniqueGroups"
          : "btnToggleRuleGroups";
      const allKeys = Array.from((state.groupItemsMap[kind] && state.groupItemsMap[kind].keys()) || []);
      const hintSpan = grpRow.querySelector('[data-group-hint="1"]');

      if (wasExpanded) {
        expSet.delete(gk);
        const scrollbox = grpRow.closest(".table-scrollbox");
        const prevScrollTop = scrollbox ? scrollbox.scrollTop : 0;
        const theadH = scrollbox ? parseFloat(getComputedStyle(scrollbox).getPropertyValue("--thead-h")) || 36 : 36;
        grpRow.classList.add("collapsed");
        if (hintSpan) hintSpan.textContent = t("groupClickExpandHint");
        let cur = grpRow.nextElementSibling;
        while (cur && cur.dataset.groupParent === gk) {
          const nxt = cur.nextElementSibling;
          cur.remove();
          cur = nxt;
        }
        if (scrollbox && prevScrollTop > 0) {
          const grpTop = grpRow.offsetTop;
          if (prevScrollTop > grpTop - theadH) {
            scrollbox.scrollTop = Math.max(0, grpTop - theadH);
          }
        }
      } else {
        expSet.add(gk);
        grpRow.classList.remove("collapsed");
        if (hintSpan) hintSpan.textContent = t("groupClickCollapseHint");
        const bucket = state.groupBuckets[kind] && state.groupBuckets[kind].get(gk);
        if (bucket) {
          let rowsHtml = "";
          if (kind === "market") {
            rowsHtml = renderMarketGroupRowsHtml(gk, bucket.list, bucket.startIdx, buildMarketRenderContext());
          } else if (kind === "tablets") {
            rowsHtml = renderTabletGroupRowsHtml(gk, bucket.list, bucket.startIdx);
          } else if (kind === "uniques") {
            rowsHtml = renderUniqueGroupRowsHtml(gk, bucket.list, bucket.startIdx, buildUniqueRenderContext());
          } else {
            rowsHtml = renderRuleGroupRowsHtml(gk, bucket.items, buildRuleRenderContext());
          }
          if (rowsHtml) {
            grpRow.insertAdjacentHTML("afterend", rowsHtml);
            const inserted = [];
            let cur = grpRow.nextElementSibling;
            while (cur && cur.dataset.groupParent === gk) {
              inserted.push(cur);
              cur = cur.nextElementSibling;
            }
            if (window.KaKaSelect && inserted.length) {
              window.KaKaSelect.syncNodes(inserted);
            }
            if (window.KaKaUI && inserted.length) {
              inserted.forEach((tr) => window.KaKaUI.syncAutoTextareas(tr));
            }
            if (isEditLocked() && inserted.length) {
              inserted.forEach((tr) => applyReadOnlyLock(tr));
            }
          }
        }
      }
      updateGroupToggleButton(kind, btnId, allKeys, false);
      syncTableStickyHeaderHeight();
    };

    // ---- Batch Selection Checkboxes (Select All Visible + Shift+Click Range Select) ----
    const bindTableSelection = (kind, tbodyId, chkAllId) => {
      const chkAll = $(chkAllId);
      const tbody = $(tbodyId);
      if (chkAll) {
        chkAll.addEventListener("change", () => {
          if (state.serverStopped) return;
          const m = _bulkMeta(kind);
          if (chkAll.checked) {
            m.visible.forEach((id) => m.set.add(id));
          } else {
            m.visible.forEach((id) => m.set.delete(id));
          }
          state.lastCheckedIdx[kind] = null;
          if (kind === "market") renderMarketTable();
          else if (kind === "tablets") renderTabletsTable();
          else if (kind === "uniques") renderUniquesTable();
          else renderRulesTable();
        });
      }
      if (tbody) {
        tbody.addEventListener("click", (e) => {
          const grpChk = e.target.closest(`input[data-group-chk="${kind}"]`);
          if (grpChk) {
            e.stopPropagation();
            if (state.serverStopped) return;
            const gk = grpChk.dataset.groupKey;
            const ids = (state.groupItemsMap[kind] && state.groupItemsMap[kind].get(gk)) || [];
            const m = _bulkMeta(kind);
            if (grpChk.checked) {
              ids.forEach((id) => m.set.add(id));
            } else {
              ids.forEach((id) => m.set.delete(id));
            }
            tbody.querySelectorAll(`input[data-bulk-kind="${kind}"]`).forEach((box) => {
              const bid = box.dataset.bulkId;
              const isSel = m.set.has(bid);
              box.checked = isSel;
              const tr = box.closest("tr");
              if (tr) tr.classList.toggle("row-selected", isSel);
            });
            updateBulkBarUI(kind);
            return;
          }
          const grpRow = e.target.closest(`tr[data-group-toggle="${kind}"]`);
          if (grpRow) {
            const gk = grpRow.dataset.groupKey;
            toggleTableGroupInPlace(kind, grpRow, gk);
            return;
          }
          const cb = e.target.closest(`input[data-bulk-kind="${kind}"]`);
          if (!cb || state.serverStopped) return;
          const m = _bulkMeta(kind);
          const id = cb.dataset.bulkId;
          const idx = Number(cb.dataset.bulkIdx);
          const checked = cb.checked;

          if (e.shiftKey && state.lastCheckedIdx[kind] !== null && !Number.isNaN(idx)) {
            const lo = Math.min(state.lastCheckedIdx[kind], idx);
            const hi = Math.max(state.lastCheckedIdx[kind], idx);
            for (let i = lo; i <= hi; i++) {
              const targetId = m.visible[i];
              if (!targetId) continue;
              if (checked) m.set.add(targetId);
              else m.set.delete(targetId);
            }
            tbody.querySelectorAll(`input[data-bulk-kind="${kind}"]`).forEach((box) => {
              const bid = box.dataset.bulkId;
              const isSel = m.set.has(bid);
              box.checked = isSel;
              const tr = box.closest("tr");
              if (tr) tr.classList.toggle("row-selected", isSel);
            });
          } else {
            if (checked) m.set.add(id);
            else m.set.delete(id);
            const tr = cb.closest("tr");
            if (tr) tr.classList.toggle("row-selected", checked);
          }
          state.lastCheckedIdx[kind] = idx;
          updateBulkBarUI(kind);
        });
      }
    };
    bindTableSelection("market", "marketTableBody", "chkAllMarket");
    bindTableSelection("tablets", "tabletsTableBody", "chkAllTablets");
    bindTableSelection("uniques", "uniquesTableBody", "chkAllUniques");
    bindTableSelection("rules", "rulesTableBody", "chkAllRules");

    const bindGroupToggleAll = (kind, btnId, renderFn) => {
      const btn = $(btnId);
      if (!btn) return;
      btn.addEventListener("click", () => {
        const keys = Array.from((state.groupItemsMap[kind] && state.groupItemsMap[kind].keys()) || []);
        if (!keys.length) return;
        const expSet = state.expandedGroups[kind];
        const allOpen = keys.every((k) => expSet.has(k));
        if (allOpen) {
          keys.forEach((k) => expSet.delete(k));
        } else {
          keys.forEach((k) => expSet.add(k));
        }
        renderFn();
        applyReadOnlyLock();
      });
    };
    bindGroupToggleAll("market", "btnToggleMarketGroups", renderMarketTable);
    bindGroupToggleAll("tablets", "btnToggleTabletGroups", renderTabletsTable);
    bindGroupToggleAll("uniques", "btnToggleUniqueGroups", renderUniquesTable);
    bindGroupToggleAll("rules", "btnToggleRuleGroups", renderRulesTable);

    // ---- Bulk Actions: Market ----
    const syncOverrideTierVisibility = (modeId, wrapId) => {
      const mEl = $(modeId);
      const wEl = $(wrapId);
      if (!mEl || !wEl) return;
      const showTier = mEl.value === "fixed_show" || mEl.value === "pin_tier";
      wEl.classList.toggle("hidden", !showTier);
      if (window.KaKaSelect) window.KaKaSelect.sync(mEl.parentElement);
    };
    $("btnBulkMarketClear").addEventListener("click", () => {
      state.selectedMarket.clear();
      renderMarketTable();
    });
    const getSelectedOptionLabel = (selId) => {
      const el = $(selId);
      if (!el || el.selectedIndex < 0) return "";
      const opt = el.options[el.selectedIndex];
      return opt ? opt.textContent.trim() : el.value;
    };

    const btnBulkMarketFloor = $("btnBulkMarketFloor");
    if (btnBulkMarketFloor) {
      btnBulkMarketFloor.addEventListener("click", () => {
        if (state.serverStopped || !state.selectedMarket.size) return;
        const floorChoice = ($("bulkMarketFloor") && $("bulkMarketFloor").value) || "";
        const count = state.selectedMarket.size;
        const detail = `${t("colMarketFloor")} → ${getSelectedOptionLabel("bulkMarketFloor")}`;
        openConfirmDialog(
          t("confirmBulkEditTitle"),
          t("confirmBulkEditBody", { n: count, detail }),
          t("btnConfirm"),
          () => {
            state.config.item_overrides = state.config.item_overrides || {};
            const allStages = getConfiguredStages();
            state.selectedMarket.forEach((eng) => {
              const stInfo = getMarketItemStageState(eng, allStages);
              const prev = { ...(state.config.item_overrides[eng] || {}) };
              const nextOv = { ...prev, mode: "stage_select", stages: { ...stInfo.stages } };
              delete nextOv.tier_id;
              if (floorChoice) nextOv.min_tier_id = floorChoice;
              else delete nextOv.min_tier_id;
              state.config.item_overrides[eng] = nextOv;
              cleanupMarketOverride(eng);
            });
            scheduleAutoSave();
            renderMarketTable();
            applyReadOnlyLock();
            showToast(t("toastBulkApplied", { n: count }), "success");
          }
        );
      });
    }

    const bmStagePillsEl = $("bulkMarketStagePills");
    if (bmStagePillsEl) {
      bmStagePillsEl.addEventListener("click", (e) => {
        const pill = e.target.closest("button[data-bulk-stage-toggle]");
        if (!pill || state.serverStopped) return;
        const sid = pill.dataset.bulkStageToggle;
        if (state.bulkMarketStages.has(sid)) state.bulkMarketStages.delete(sid);
        else state.bulkMarketStages.add(sid);
        pill.classList.toggle("active", state.bulkMarketStages.has(sid));
      });
    }

    const runBulkMarketStageAction = (targetShow) => {
      if (state.serverStopped || !state.selectedMarket.size) return;
      const allStages = getConfiguredStages();
      const editableStages = allStages.filter((s) => !isStrictPriceStage(s));
      const pickedStages = editableStages.filter((s) => state.bulkMarketStages.has(s.id));
      if (!pickedStages.length) {
        showToast(t("toastSelectAtLeastOneStage"), "warn");
        return;
      }
      const count = state.selectedMarket.size;
      const pickedLabel = pickedStages.map((s) => getStageDisplayName(s)).join(" / ");
      const actLabel = targetShow ? t("btnBulkStageShow") : t("btnBulkStageHide");
      const detail = `${actLabel} [${pickedLabel}]`;
      openConfirmDialog(
        t("confirmBulkEditTitle"),
        t("confirmBulkEditBody", { n: count, detail }),
        t("btnConfirm"),
        () => {
          state.config.item_overrides = state.config.item_overrides || {};
          state.selectedMarket.forEach((eng) => {
            const stInfo = getMarketItemStageState(eng, allStages);
            const prev = { ...(state.config.item_overrides[eng] || {}) };
            const stMap = {};
            editableStages.forEach((s) => {
              stMap[s.id] = state.bulkMarketStages.has(s.id) ? Boolean(targetShow) : Boolean(stInfo.stages[s.id]);
            });
            delete prev.tier_id;
            state.config.item_overrides[eng] = { ...prev, mode: "stage_select", stages: stMap };
            cleanupMarketOverride(eng);
          });
          scheduleAutoSave();
          renderMarketTable();
          renderSettings();
          applyReadOnlyLock();
          showToast(t("toastBulkApplied", { n: count }), "success");
        }
      );
    };
    const btnBulkMarketStageShow = $("btnBulkMarketStageShow");
    if (btnBulkMarketStageShow) {
      btnBulkMarketStageShow.addEventListener("click", () => runBulkMarketStageAction(true));
    }
    const btnBulkMarketStageHide = $("btnBulkMarketStageHide");
    if (btnBulkMarketStageHide) {
      btnBulkMarketStageHide.addEventListener("click", () => runBulkMarketStageAction(false));
    }

    const resetMarketItemStageToDefault = (eng) => {
      state.config.item_overrides = state.config.item_overrides || {};
      const prev = state.config.item_overrides[eng];
      const defOv = (state.defaultMarketStageOverrides || {})[eng] || null;
      if (defOv && defOv.mode === "stage_select" && defOv.stages) {
        const next = { ...(prev || {}), mode: "stage_select", stages: { ...defOv.stages } };
        delete next.tier_id;
        if (defOv.min_tier_id && !next.min_tier_id) next.min_tier_id = defOv.min_tier_id;
        state.config.item_overrides[eng] = next;
      } else if (prev) {
        const next = { ...prev, mode: "auto" };
        delete next.stages;
        delete next.tier_id;
        state.config.item_overrides[eng] = next;
        cleanupMarketOverride(eng);
      }
    };

    const btnBulkMarketResetAuto = $("btnBulkMarketResetAuto");
    if (btnBulkMarketResetAuto) {
      btnBulkMarketResetAuto.addEventListener("click", () => {
        if (state.serverStopped || !state.selectedMarket.size) return;
        const count = state.selectedMarket.size;
        openConfirmDialog(
          t("confirmBulkEditTitle"),
          t("confirmBulkEditBody", { n: count, detail: t("btnBulkResetAuto") }),
          t("btnConfirm"),
          () => {
            state.selectedMarket.forEach((eng) => {
              resetMarketItemStageToDefault(eng);
            });
            scheduleAutoSave();
            renderMarketTable();
            renderMarketCutoffSidebar();
            applyReadOnlyLock();
            showToast(t("toastBulkResetAuto", { n: count }), "success");
          }
        );
      });
    }

    const btnBulkMarketSound = $("btnBulkMarketSound");
    if (btnBulkMarketSound) {
      btnBulkMarketSound.addEventListener("click", () => {
        if (state.serverStopped || !state.selectedMarket.size) return;
        const val = $("bulkMarketSound").value || "__auto__";
        const count = state.selectedMarket.size;
        const detail = `${t("lblSound")} → ${getSelectedOptionLabel("bulkMarketSound")}`;
        openConfirmDialog(
          t("confirmBulkEditTitle"),
          t("confirmBulkEditBody", { n: count, detail }),
          t("btnConfirm"),
          () => {
            state.config.item_overrides = state.config.item_overrides || {};
            state.selectedMarket.forEach((eng) => {
              const prev = { mode: "auto", ...(state.config.item_overrides[eng] || {}) };
              if (val === "__auto__") {
                delete prev.sound_mode;
                delete prev.sound_file;
                delete prev.sound_volume;
              } else if (val === "__none__") {
                prev.sound_mode = "none";
                delete prev.sound_file;
                prev.sound_volume = 0;
              } else {
                prev.sound_mode = "custom";
                prev.sound_file = val;
                prev.sound_volume = 300;
              }
              state.config.item_overrides[eng] = prev;
              cleanupMarketOverride(eng);
            });
            scheduleAutoSave();
            renderMarketTable();
            applyReadOnlyLock();
            showToast(t("toastBulkApplied", { n: count }), "success");
          }
        );
      });
    }

    const btnBulkMarketMinimap = $("btnBulkMarketMinimap");
    if (btnBulkMarketMinimap) {
      btnBulkMarketMinimap.addEventListener("click", () => {
        if (state.serverStopped || !state.selectedMarket.size) return;
        openMinimapModal({ kind: "bulk_market" });
      });
    }

    // ---- Bulk Actions: Tablets ----
    $("bulkTabletMode").addEventListener("change", () => syncOverrideTierVisibility("bulkTabletMode", "bulkTabletTierWrap"));
    $("btnBulkTabletClear").addEventListener("click", () => {
      state.selectedTablets.clear();
      renderTabletsTable();
    });
    $("btnBulkTabletApply").addEventListener("click", () => {
      if (state.serverStopped || !state.selectedTablets.size) return;
      const mode = $("bulkTabletMode").value || "auto";
      const tierId = $("bulkTabletTier").value || (getSortedTiers()[0] && getSortedTiers()[0].id) || "";
      const count = state.selectedTablets.size;
      const modeLbl = getSelectedOptionLabel("bulkTabletMode");
      const tierLbl = mode === "fixed_show" || mode === "pin_tier" ? ` (${getSelectedOptionLabel("bulkTabletTier")})` : "";
      openConfirmDialog(
        t("confirmBulkEditTitle"),
        t("confirmBulkEditBody", { n: count, detail: `${modeLbl}${tierLbl}` }),
        t("btnConfirm"),
        () => {
          state.config.tablet_overrides = state.config.tablet_overrides || {};
          state.selectedTablets.forEach((tid) => {
            if (mode === "auto") {
              delete state.config.tablet_overrides[tid];
            } else {
              state.config.tablet_overrides[tid] = { mode, tier_id: tierId };
            }
          });
          scheduleAutoSave();
          renderTabletsTable();
          showToast(t("toastBulkApplied", { n: count }), "success");
        }
      );
    });

    // ---- Bulk Actions: Unique Equipment ----
    if ($("btnBulkUniqueClear")) {
      $("btnBulkUniqueClear").addEventListener("click", () => {
        state.selectedUniques.clear();
        renderUniquesTable();
      });
    }
    if ($("bulkUniqueStagePills")) {
      $("bulkUniqueStagePills").addEventListener("click", (e) => {
        const pill = e.target.closest("[data-bulk-unique-stage-toggle]");
        if (!pill) return;
        const sid = pill.dataset.bulkUniqueStageToggle;
        if (state.bulkUniqueStages.has(sid)) {
          state.bulkUniqueStages.delete(sid);
        } else {
          state.bulkUniqueStages.add(sid);
        }
        pill.classList.toggle("active", state.bulkUniqueStages.has(sid));
      });
    }
    const applyBulkUniqueStages = (showFlag) => {
      if (state.serverStopped || !state.selectedUniques.size) return;
      const targetStageIds = Array.from(state.bulkUniqueStages);
      if (!targetStageIds.length) {
        showToast(t("toastSelectAtLeastOneStage"), "warn");
        return;
      }
      const allStages = getConfiguredStages();
      const stageNames = targetStageIds
        .map((sid) => {
          const s = allStages.find((x) => x.id === sid);
          return s ? getStageDisplayName(s) : sid;
        })
        .join(" / ");
      const count = state.selectedUniques.size;
      const actLabel = showFlag ? t("actionShow") : t("actionHide");
      openConfirmDialog(
        t("confirmBulkEditTitle"),
        t("confirmBulkEditBody", { n: count, detail: `${stageNames} → ${actLabel}` }),
        t("btnConfirm"),
        () => {
          state.config.unique_overrides = state.config.unique_overrides || {};
          const uByBase = new Map(getUniqueItemsList().map((x) => [x.base_en, x]));
          state.selectedUniques.forEach((baseEn) => {
            const entry = uByBase.get(baseEn);
            const stInfo = entry ? getUniqueStageState(entry, allStages) : { stages: {} };
            const prev = { ...(state.config.unique_overrides[baseEn] || {}) };
            const stMap = {};
            allStages.forEach((s) => {
              if (!isStrictPriceStage(s)) stMap[s.id] = Boolean(stInfo.stages[s.id]);
            });
            targetStageIds.forEach((sid) => {
              stMap[sid] = Boolean(showFlag);
            });
            delete prev.tier_id;
            state.config.unique_overrides[baseEn] = { ...prev, mode: "stage_select", stages: stMap };
            cleanupUniqueOverride(baseEn);
          });
          scheduleAutoSave();
          renderUniquesTable();
          applyReadOnlyLock();
          showToast(t("toastBulkApplied", { n: count }), "success");
        }
      );
    };
    if ($("btnBulkUniqueStageShow")) $("btnBulkUniqueStageShow").addEventListener("click", () => applyBulkUniqueStages(true));
    if ($("btnBulkUniqueStageHide")) $("btnBulkUniqueStageHide").addEventListener("click", () => applyBulkUniqueStages(false));
    if ($("btnBulkUniqueResetAuto")) {
      $("btnBulkUniqueResetAuto").addEventListener("click", () => {
        if (state.serverStopped || !state.selectedUniques.size) return;
        const count = state.selectedUniques.size;
        openConfirmDialog(
          t("confirmBulkEditTitle"),
          t("confirmBulkEditBody", { n: count, detail: t("btnBulkResetAuto") }),
          t("btnConfirm"),
          () => {
            state.config.unique_overrides = state.config.unique_overrides || {};
            state.selectedUniques.forEach((baseEn) => {
              const prev = state.config.unique_overrides[baseEn];
              if (!prev) return;
              prev.mode = "auto";
              delete prev.stages;
              delete prev.tier_id;
              cleanupUniqueOverride(baseEn);
            });
            scheduleAutoSave();
            renderUniquesTable();
            applyReadOnlyLock();
            showToast(t("toastBulkResetAuto", { n: count }), "success");
          }
        );
      });
    }
    if ($("btnBulkUniqueFloor")) {
      $("btnBulkUniqueFloor").addEventListener("click", () => {
        if (state.serverStopped || !state.selectedUniques.size) return;
        const count = state.selectedUniques.size;
        const floorId = $("bulkUniqueFloor").value;
        const detail = `${t("bulkFloorLabel")}${getSelectedOptionLabel("bulkUniqueFloor")}`;
        openConfirmDialog(
          t("confirmBulkEditTitle"),
          t("confirmBulkEditBody", { n: count, detail }),
          t("btnConfirm"),
          () => {
            state.config.unique_overrides = state.config.unique_overrides || {};
            state.selectedUniques.forEach((baseEn) => {
              const prev = { mode: "auto", ...(state.config.unique_overrides[baseEn] || {}) };
              delete prev.tier_id;
              if (floorId) prev.min_tier_id = floorId;
              else delete prev.min_tier_id;
              state.config.unique_overrides[baseEn] = prev;
              cleanupUniqueOverride(baseEn);
            });
            scheduleAutoSave();
            renderUniquesTable();
            applyReadOnlyLock();
            showToast(t("toastBulkApplied", { n: count }), "success");
          }
        );
      });
    }
    if ($("btnBulkUniqueSound")) {
      $("btnBulkUniqueSound").addEventListener("click", () => {
        if (state.serverStopped || !state.selectedUniques.size) return;
        const count = state.selectedUniques.size;
        const val = $("bulkUniqueSound").value;
        const detail = `${t("lblSound")} → ${getSelectedOptionLabel("bulkUniqueSound")}`;
        openConfirmDialog(
          t("confirmBulkEditTitle"),
          t("confirmBulkEditBody", { n: count, detail }),
          t("btnConfirm"),
          () => {
            state.config.unique_overrides = state.config.unique_overrides || {};
            state.selectedUniques.forEach((baseEn) => {
              const prev = { mode: "auto", ...(state.config.unique_overrides[baseEn] || {}) };
              if (val === "__auto__") {
                delete prev.sound_mode;
                delete prev.sound_file;
                delete prev.sound_volume;
              } else if (val === "__none__") {
                prev.sound_mode = "none";
                delete prev.sound_file;
                prev.sound_volume = 0;
              } else {
                prev.sound_mode = "custom";
                prev.sound_file = val;
                prev.sound_volume = 300;
              }
              state.config.unique_overrides[baseEn] = prev;
              cleanupUniqueOverride(baseEn);
            });
            scheduleAutoSave();
            renderUniquesTable();
            applyReadOnlyLock();
            showToast(t("toastBulkApplied", { n: count }), "success");
          }
        );
      });
    }
    if ($("btnBulkUniqueMinimap")) {
      $("btnBulkUniqueMinimap").addEventListener("click", () => {
        if (state.serverStopped || !state.selectedUniques.size) return;
        openMinimapModal({ kind: "bulk_uniques" });
      });
    }

    // ---- Unique Equipment Filters & Row Events ----
    ["uniqueSearch", "uniqueGroupFilter", "uniqueTierFilter", "uniqueOverrideFilter"].forEach((id) => {
      const el = $(id);
      if (el) {
        el.addEventListener(id === "uniqueSearch" ? "input" : "change", () => {
          renderUniquesTable();
          applyReadOnlyLock();
        });
      }
    });
    if ($("uniquesTableBody")) {
      $("uniquesTableBody").addEventListener("click", (e) => {
        const openTierEl = e.target.closest("[data-open-tier-id]");
        if (openTierEl) {
          if (!state.serverStopped) openTierEditorModal(openTierEl.dataset.openTierKind || "uniques", openTierEl.dataset.openTierId);
          return;
        }
        const resetBtn = e.target.closest("[data-unique-reset-auto]");
        if (resetBtn) {
          if (state.serverStopped) return;
          const baseEn = resetBtn.dataset.uniqueResetAuto;
          state.config.unique_overrides = state.config.unique_overrides || {};
          const prev = state.config.unique_overrides[baseEn];
          if (prev) {
            prev.mode = "auto";
            delete prev.stages;
            delete prev.tier_id;
            cleanupUniqueOverride(baseEn);
          }
          scheduleAutoSave();
          const entry = getUniqueItemsList().find((x) => x.base_en === baseEn);
          refreshUniqueRowStageCellInPlace(resetBtn.closest("tr"), entry);
          return;
        }
        const playBtn = e.target.closest("[data-play-sound]");
        if (playBtn) {
          if (!playBtn.disabled && playBtn.dataset.playSound) playSound(playBtn.dataset.playSound);
          return;
        }
        const mmBtn = e.target.closest("[data-unique-minimap]");
        if (mmBtn) {
          if (!state.serverStopped) openMinimapModal({ kind: "unique_item", id: mmBtn.dataset.uniqueMinimap });
          return;
        }
        const stBtn = e.target.closest("[data-unique-stage]");
        if (stBtn) {
          if (state.serverStopped || stBtn.disabled) return;
          const baseEn = stBtn.dataset.uniqueStage;
          const sid = stBtn.dataset.stageId;
          const allStages = getConfiguredStages();
          const targetStage = allStages.find((s) => s.id === sid);
          if (isStrictPriceStage(targetStage)) return;
          const entry = getUniqueItemsList().find((x) => x.base_en === baseEn);
          if (!entry) return;
          const stInfo = getUniqueStageState(entry, allStages);
          state.config.unique_overrides = state.config.unique_overrides || {};
          const prev = { ...(state.config.unique_overrides[baseEn] || {}) };
          const stMap = {};
          allStages.forEach((s) => {
            if (!isStrictPriceStage(s)) stMap[s.id] = Boolean(stInfo.stages[s.id]);
          });
          stMap[sid] = !Boolean(stMap[sid]);
          delete prev.tier_id;
          state.config.unique_overrides[baseEn] = { ...prev, mode: "stage_select", stages: stMap };
          cleanupUniqueOverride(baseEn);
          scheduleAutoSave();
          refreshUniqueRowStageCellInPlace(stBtn.closest("tr"), entry);
          return;
        }
      });

      $("uniquesTableBody").addEventListener("change", (e) => {
        if (state.serverStopped) return;
        state.config.unique_overrides = state.config.unique_overrides || {};
        if (e.target.dataset.uniqueFloorTier) {
          const baseEn = e.target.dataset.uniqueFloorTier;
          const prev = { mode: "auto", ...(state.config.unique_overrides[baseEn] || {}) };
          delete prev.tier_id;
          if (e.target.value) prev.min_tier_id = e.target.value;
          else delete prev.min_tier_id;
          state.config.unique_overrides[baseEn] = prev;
          cleanupUniqueOverride(baseEn);
          scheduleAutoSave();
          renderUniquesTable();
          applyReadOnlyLock();
        } else if (e.target.dataset.uniqueSound) {
          const baseEn = e.target.dataset.uniqueSound;
          const val = e.target.value;
          const prev = { mode: "auto", ...(state.config.unique_overrides[baseEn] || {}) };
          if (val === "__auto__") {
            delete prev.sound_mode;
            delete prev.sound_file;
            delete prev.sound_volume;
          } else if (val === "__none__") {
            prev.sound_mode = "none";
            delete prev.sound_file;
            prev.sound_volume = 0;
          } else {
            prev.sound_mode = "custom";
            prev.sound_file = val;
            prev.sound_volume = 300;
          }
          state.config.unique_overrides[baseEn] = prev;
          cleanupUniqueOverride(baseEn);
          scheduleAutoSave();
          renderUniquesTable();
          applyReadOnlyLock();
        }
      });
    }

    // ---- Bulk Actions: Rules ----
    $("btnBulkRuleClear").addEventListener("click", () => {
      state.selectedRules.clear();
      renderRulesTable();
    });
    const getSelectedRules = () => (state.config.rules || []).filter((r) => state.selectedRules.has(r.id) && !isPinnedLastRule(r));

    $("btnBulkRuleSection").addEventListener("click", () => {
      if (state.serverStopped) return;
      const targets = getSelectedRules();
      if (!targets.length) return;
      const targetSec = ($("bulkRuleSection").value || "").trim();
      if (!targetSec) return;
      const detail = `${t("colSection")} → ${targetSec}`;
      openConfirmDialog(
        t("confirmBulkEditTitle"),
        t("confirmBulkEditBody", { n: targets.length, detail }),
        t("btnConfirm"),
        () => {
          const targetIds = new Set(targets.map((r) => r.id));
          const rules = state.config.rules || [];
          const moved = [];
          const rest = [];
          rules.forEach((r) => {
            if (targetIds.has(r.id)) {
              r.section = targetSec;
              moved.push(r);
            } else {
              rest.push(r);
            }
          });
          const firstIdx = rest.findIndex((r) => (String(r.section || "未分组").trim() || "未分组") === targetSec);
          if (firstIdx >= 0) {
            rest.splice(firstIdx, 0, ...moved);
          } else {
            rest.unshift(...moved);
          }
          state.config.rules = rest;
          const customSecs = ensureCustomRuleSections();
          const ci = customSecs.indexOf(targetSec);
          if (ci >= 0) customSecs.splice(ci, 1);
          reindexRulesOrder();
          state.expandedGroups.rules.add(targetSec);
          scheduleAutoSave();
          populateRuleFilters();
          populateBulkBarOptions();
          renderRulesTable();
          showToast(t("toastBulkApplied", { n: moved.length }), "success");
        }
      );
    });

    $("btnBulkRuleMode").addEventListener("click", () => {
      if (state.serverStopped) return;
      const targets = getSelectedRules();
      if (!targets.length) return;
      const mode = $("bulkRuleMode").value || "stage_default";
      const detail = `${t("colPriceMode")} → ${getSelectedOptionLabel("bulkRuleMode")}`;
      openConfirmDialog(
        t("confirmBulkEditTitle"),
        t("confirmBulkEditBody", { n: targets.length, detail }),
        t("btnConfirm"),
        () => {
          targets.forEach((r) => {
            r.price_mode = mode;
          });
          scheduleAutoSave();
          renderRulesTable();
          showToast(t("toastBulkApplied", { n: targets.length }), "success");
        }
      );
    });

    $("btnBulkRuleStage").addEventListener("click", () => {
      if (state.serverStopped) return;
      const targets = getSelectedRules();
      if (!targets.length) return;
      const stageChoice = $("bulkRuleStage").value || "all_stages";
      const act = $("bulkRuleStageAct").value || "Show";
      const stageTargets = stageChoice === "all_stages" ? getStageIds() : [stageChoice];
      const detail = `${getSelectedOptionLabel("bulkRuleStage")} → ${getSelectedOptionLabel("bulkRuleStageAct")}`;
      openConfirmDialog(
        t("confirmBulkEditTitle"),
        t("confirmBulkEditBody", { n: targets.length, detail }),
        t("btnConfirm"),
        () => {
          targets.forEach((r) => {
            r.stage_actions = r.stage_actions || {};
            stageTargets.forEach((sid) => {
              r.stage_actions[sid] = act;
            });
          });
          scheduleAutoSave();
          renderRulesTable();
          showToast(t("toastBulkApplied", { n: targets.length }), "success");
        }
      );
    });

    $("btnBulkRulePreset").addEventListener("click", () => {
      if (state.serverStopped) return;
      const targets = getSelectedRules();
      if (!targets.length) return;
      const presetKey = $("bulkRulePreset").value;
      const preset = THEME_PRESETS[presetKey];
      if (!preset) return;
      const detail = `${t("lblQuickPreset")} → ${getSelectedOptionLabel("bulkRulePreset")}`;
      openConfirmDialog(
        t("confirmBulkEditTitle"),
        t("confirmBulkEditBody", { n: targets.length, detail }),
        t("btnConfirm"),
        () => {
          targets.forEach((r) => {
            Object.assign(r, preset);
          });
          scheduleAutoSave();
          renderRulesTable();
          showToast(t("toastBulkApplied", { n: targets.length }), "success");
        }
      );
    });

    $("btnBulkRuleFont").addEventListener("click", () => {
      if (state.serverStopped) return;
      const targets = getSelectedRules();
      if (!targets.length) return;
      const raw = ($("bulkRuleFontSize").value || "").trim();
      if (raw === "") return;
      const sz = clampFontSize(raw, 36);
      const detail = `${t("phBulkFont")} → ${sz}`;
      openConfirmDialog(
        t("confirmBulkEditTitle"),
        t("confirmBulkEditBody", { n: targets.length, detail }),
        t("btnConfirm"),
        () => {
          targets.forEach((r) => {
            r.font_size = sz;
          });
          scheduleAutoSave();
          renderRulesTable();
          showToast(t("toastBulkApplied", { n: targets.length }), "success");
        }
      );
    });

    $("btnBulkRuleSound").addEventListener("click", () => {
      if (state.serverStopped) return;
      const targets = getSelectedRules();
      if (!targets.length) return;
      const sf = $("bulkRuleSound").value || "";
      const detail = `${t("lblSound")} → ${getSelectedOptionLabel("bulkRuleSound")}`;
      openConfirmDialog(
        t("confirmBulkEditTitle"),
        t("confirmBulkEditBody", { n: targets.length, detail }),
        t("btnConfirm"),
        () => {
          targets.forEach((r) => {
            r.sound_file = sf;
            r.sound_volume = sf ? 300 : 0;
          });
          scheduleAutoSave();
          renderRulesTable();
          showToast(t("toastBulkApplied", { n: targets.length }), "success");
        }
      );
    });

    const btnBulkIcon = $("btnBulkRuleIcon");
    if (btnBulkIcon) {
      btnBulkIcon.addEventListener("click", () => {
        if (state.serverStopped) return;
        const targets = getSelectedRules();
        if (!targets.length) return;
        openMinimapModal({ kind: "bulk_rules" });
      });
    }

    $("btnBulkRuleDelete").addEventListener("click", () => {
      if (state.serverStopped) return;
      const targets = getSelectedRules();
      if (!targets.length) return;
      const count = targets.length;
      openConfirmDialog(
        t("confirmBulkDeleteTitle"),
        t("confirmBulkDeleteBody", { n: count }),
        t("btnBulkDelete"),
        () => {
          const delIds = new Set(targets.map((r) => r.id));
          state.config.rules = state.config.rules.filter((r) => !delIds.has(r.id));
          state.selectedRules.clear();
          scheduleAutoSave();
          renderHeader();
          populateRuleFilters();
          renderRulesTable();
          showToast(t("toastBulkDeleted", { n: count }), "success");
        }
      );
    });

    // Explicit [ 中文 | EN ] language switcher (never backwards!)
    document.querySelectorAll(".lang-opt").forEach((btn) => {
      btn.addEventListener("click", () => {
        const targetLang = btn.dataset.lang;
        if (targetLang === state.lang) return;
        state.lang = targetLang;
        localStorage.setItem("kaka_lang", state.lang);
        if (state.config) {
          state.config.language = state.lang;
          scheduleAutoSave();
        }
        renderAll();
      });
    });

    // Season selector (left of Price Unit)
    $("globalLeagueSelect").addEventListener("change", (e) => {
      state.config.data_sources = state.config.data_sources || {};
      state.config.data_sources.intl_league = e.target.value;
      scheduleAutoSave();
    });

    // Price unit selector (browsable even in read-only mode)
    $("globalUnitSelect").addEventListener("change", (e) => {
      state.config.display_unit = e.target.value;
      scheduleAutoSave();
      renderMarketTable();
      renderTabletsTable();
      renderRulesTable();
      applyReadOnlyLock();
    });

    // Top-bar Reset All button (with 2-step confirmation + optional custom-rules toggle)
    $("btnResetAll").addEventListener("click", () => {
      if (isEditLocked()) return;
      const customCount = ((state.config && state.config.rules) || []).filter(isCustomRule).length;
      const optLabel = customCount > 0
        ? t("chkResetDeleteCustomFmt", { n: customCount })
        : t("chkResetDeleteCustomZero");
      openConfirmDialog(
        t("confirmResetAllTitle"),
        t("confirmResetAllBody"),
        t("btnConfirmReset"),
        async (deleteCustom) => {
          try {
            const res = await apiRequest("/api/reset", {
              method: "POST",
              body: JSON.stringify({ delete_custom_rules: Boolean(deleteCustom) }),
            });
            state.config = res.config;
            if (res.resolved_output_dir) state.resolvedOutputDir = res.resolved_output_dir;
            if (res.resolved_update_download_dir) state.resolvedUpdateDir = res.resolved_update_download_dir;
            state.lang = (state.config && state.config.language) || "zh";
            try {
              localStorage.removeItem("kaka_lang");
            } catch (_e) {}
            const gen = await apiRequest("/api/generate", {
              method: "POST",
              body: JSON.stringify({ config: state.config }),
            });
            if (gen.resolved_output_dir) state.resolvedOutputDir = gen.resolved_output_dir;
            renderAll();
            const keptCount = ((state.config && state.config.rules) || []).filter(isCustomRule).length;
            const msg = !deleteCustom && keptCount > 0
              ? t("toastResetAllKeptCustomFmt", { n: keptCount })
              : t("toastResetAll");
            showToast(msg, "success", 8000, true);
          } catch (err) {
            showToast(err.message, "error");
          }
        },
        { label: optLabel, checked: false }
      );
    });

    // Update market prices & generate (opens confirmation dialog with synced sound replace option)
    $("btnUpdatePrices").addEventListener("click", () => {
      if (state.updating || state.serverStopped) return;
      openUpdateConfirmModal();
    });

    const onReplaceSoundsToggle = (checked) => {
      if (state.serverStopped || !state.config) return;
      state.config.replace_sounds_on_update = Boolean(checked);
      syncReplaceSoundsUI();
      scheduleAutoSave();
    };
    const chkSetReplace = $("chkSettingsReplaceSounds");
    if (chkSetReplace) {
      chkSetReplace.addEventListener("change", (e) => onReplaceSoundsToggle(e.target.checked));
    }
    const chkConfReplace = $("chkConfirmReplaceSounds");
    if (chkConfReplace) {
      chkConfReplace.addEventListener("change", (e) => onReplaceSoundsToggle(e.target.checked));
    }
    $("updateConfirmClose").addEventListener("click", closeUpdateConfirmModal);
    $("updateConfirmCancel").addEventListener("click", closeUpdateConfirmModal);
    $("updateConfirmModal").addEventListener("click", (e) => {
      if (e.target === $("updateConfirmModal")) closeUpdateConfirmModal();
    });
    $("updateConfirmOk").addEventListener("click", async () => {
      closeUpdateConfirmModal();
      await executeUpdatePricesAndGenerate();
    });

    // Refresh prices only (global floating dock button, shares 5s rate limit, browse-only lock while running)
    document.querySelectorAll(".js-refresh-prices").forEach((btn) => {
      btn.addEventListener("click", async () => {
        if (isEditLocked()) return;
        flushActiveInputBeforeAction();
        closeEditingModals();
        state.updating = true;
        if (window.KaKaInteractionLock) {
          window.KaKaInteractionLock.acquire("updating", { message: t("updatingLockRefreshingText") });
        }
        updateCooldownButton();
        try {
          const res = await apiRequest("/api/refresh-prices", {
            method: "POST",
            body: JSON.stringify({ config: state.config }),
          });
          state.prices = res.prices;
          state.rateLimit = res.rate_limit || { allowed: false, remaining_seconds: 5 };
          if (state.prices && state.prices.available_units) {
            state.dropdowns.available_price_units = state.prices.available_units;
          }
          const intlH = (state.prices && state.prices.source_health && state.prices.source_health.intl_fallback) || {};
          if (intlH.available_leagues && intlH.available_leagues.length) {
            state.dropdowns.available_leagues = intlH.available_leagues;
          }
          renderAll();
          showToast(t("toastRefreshed", { items: state.prices.item_count || 0 }), "success", 6500, true);
        } catch (err) {
          if (err.status === 429 && err.data) {
            state.rateLimit = err.data.rate_limit || { allowed: false, remaining_seconds: err.data.remaining_seconds || 5 };
            showToast(t("toastRateLimit", { s: Math.ceil(state.rateLimit.remaining_seconds || 1) }), "warn");
          } else {
            showToast(err.message, "error");
          }
        } finally {
          state.updating = false;
          if (window.KaKaInteractionLock) {
            window.KaKaInteractionLock.release("updating");
          }
          updateCooldownButton();
          applyReadOnlyLock();
        }
      });
    });

    // Manual Stop Server button (with confirmation dialog & read-only lock)
    const btnStop = $("btnStopServer");
    if (btnStop) {
      btnStop.addEventListener("click", () => {
        if (state.serverStopped) return;
        openConfirmDialog(t("confirmStopTitle"), t("confirmStopBody"), t("btnStopServer"), async () => {
          try {
            if (state.autoSaveTimer && state.config) {
              clearTimeout(state.autoSaveTimer);
              state.autoSaveTimer = null;
              await apiRequest("/api/config", {
                method: "POST",
                body: JSON.stringify(state.config),
              }).catch(() => {});
            }
            await apiRequest("/api/shutdown", { method: "POST", body: "{}" });
          } catch (_) {
            // Connection may close immediately as server shuts down
          }
          enterReadOnlyMode();
          showToast(t("toastServerStopped"), "info", 6500, true);
        });
      });
    }

    // Tab lifecycle heartbeat & real user-activity tracking (resets idle timer accurately on every interaction)
    let tabLeaveSent = false;
    let hasUnsentActivity = false;
    let lastPingAt = Date.now();
    const sendTabHeartbeat = () => {
      if (state.serverStopped) return;
      const userActive = hasUnsentActivity;
      hasUnsentActivity = false;
      if (userActive) lastPingAt = Date.now();
      fetch("/api/client-heartbeat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ client_id: state.tabClientId, user_active: userActive }),
      }).catch(() => enterReadOnlyMode());
    };
    sendTabHeartbeat();
    state.heartbeatTimer = setInterval(sendTabHeartbeat, 4000);

    const notifyTabLeave = () => {
      if (tabLeaveSent || state.serverStopped) return;
      tabLeaveSent = true;
      const payload = JSON.stringify({ client_id: state.tabClientId });
      try {
        if (navigator.sendBeacon) {
          navigator.sendBeacon("/api/client-leave", new Blob([payload], { type: "application/json" }));
          return;
        }
      } catch (_) {}
      fetch("/api/client-leave", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: payload,
        keepalive: true,
      }).catch(() => {});
    };
    window.addEventListener("pagehide", notifyTabLeave);
    window.addEventListener("beforeunload", notifyTabLeave);

    // Real user interaction tracker: immediately pings server (10s throttle) AND marks
    // hasUnsentActivity so the 4s heartbeat resets the server idle timer within <= 4s.
    const onUserActivity = () => {
      if (state.serverStopped) return;
      const now = Date.now();
      if (now - lastPingAt >= 10000) {
        lastPingAt = now;
        hasUnsentActivity = false;
        fetch("/api/ping", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: "{}",
        }).catch(() => enterReadOnlyMode());
      } else {
        hasUnsentActivity = true;
      }
    };
    ["pointerdown", "click", "keydown", "input", "change", "wheel", "touchstart"].forEach((evt) =>
      document.addEventListener(evt, onUserActivity, { passive: true })
    );

    // Confirm modal actions
    $("confirmModalCancel").addEventListener("click", closeConfirmDialog);
    $("confirmModalOk").addEventListener("click", () => {
      const cb = state.confirmCallback;
      const optChk = $("confirmModalOptChk");
      const optChecked = Boolean(optChk && optChk.checked);
      closeConfirmDialog();
      if (cb) cb(optChecked);
    });

    // Left Live Cutoff & Tier Sidebars (Market + Uniques reusable switch & live cutoff sync)
    document.querySelectorAll("[data-sidebar-tab]").forEach((tabBtn) => {
      tabBtn.addEventListener("click", () => {
        const kind = tabBtn.dataset.sidebarKind;
        const tab = tabBtn.dataset.sidebarTab;
        if (!kind || !tab) return;
        state.sidebarTab[kind] = tab;
        syncSidebarModeTabs(kind);
      });
    });

    const btnToggleSidebar = $("btnToggleCutoffSidebar");
    if (btnToggleSidebar) {
      btnToggleSidebar.addEventListener("click", () => {
        state.marketCutoffSidebarCollapsed = !state.marketCutoffSidebarCollapsed;
        renderMarketCutoffSidebar();
        syncTableStickyHeaderHeight();
      });
    }
    const btnToggleUniqueSidebar = $("btnToggleUniqueSidebar");
    if (btnToggleUniqueSidebar) {
      btnToggleUniqueSidebar.addEventListener("click", () => {
        state.uniqueSidebarCollapsed = !state.uniqueSidebarCollapsed;
        renderUniqueCutoffSidebar();
        syncTableStickyHeaderHeight();
      });
    }
    const handleStageCutoffChange = (e) => {
      if (state.serverStopped) return;
      const sid = e.target.dataset.mcbStageVal || e.target.dataset.mcbStageUnit;
      if (!sid) return;
      const st = getConfiguredStages().find((s) => s.id === sid);
      if (!st) return;
      const card = e.target.closest("[data-mcb-stage-card]");
      const valInp = card ? card.querySelector("[data-mcb-stage-val]") : null;
      const unitSel = card ? card.querySelector("[data-mcb-stage-unit]") : null;
      if (valInp) st.min_price = Math.max(0, Number(valInp.value) || 0);
      if (unitSel && unitSel.value) st.min_price_unit = unitSel.value;
      st.hide_below_min = st.min_price > 0;
      scheduleAutoSave();
      if (state.marketStageDetail && state.marketStageDetail.stageId === sid) {
        renderMarketTable();
      } else {
        renderMarketCutoffSidebar();
        refreshAllExpandedMarketRowsInPlace();
      }
      renderUniquesTable();
      applyReadOnlyLock();
    };
    const mcbList = $("marketCutoffStageList");
    if (mcbList) {
      mcbList.addEventListener("click", (e) => {
        const detBtn = e.target.closest("[data-mcb-stage-detail]");
        if (!detBtn) return;
        const sid = detBtn.dataset.mcbStageDetail;
        if (state.marketStageDetail && state.marketStageDetail.stageId === sid) {
          state.marketStageDetail = null;
        } else {
          const allStages = getConfiguredStages();
          const items = (state.prices && state.prices.items) || [];
          let hideN = 0;
          items.forEach((it) => {
            if (!getMarketItemStageState(it, allStages).stages[sid]) hideN++;
          });
          state.marketStageDetail = { stageId: sid, view: hideN > 0 ? "hidden" : "shown" };
        }
        renderMarketTable();
        applyReadOnlyLock();
      });
      mcbList.addEventListener("change", handleStageCutoffChange);
    }
    const ucbList = $("uniqueCutoffStageList");
    if (ucbList) {
      ucbList.addEventListener("change", handleStageCutoffChange);
    }

    const sdbBar = $("marketStageDetailBar");
    if (sdbBar) {
      sdbBar.addEventListener("click", (e) => {
        const tabBtn = e.target.closest("[data-sdb-view]");
        if (!tabBtn || !state.marketStageDetail) return;
        const nextView = tabBtn.dataset.sdbView;
        if (state.marketStageDetail.view === nextView) return;
        state.marketStageDetail.view = nextView;
        renderMarketTable();
        applyReadOnlyLock();
      });
    }
    const btnCloseDetail = $("btnCloseStageDetail");
    if (btnCloseDetail) {
      btnCloseDetail.addEventListener("click", () => {
        state.marketStageDetail = null;
        renderMarketTable();
        applyReadOnlyLock();
      });
    }

    $("marketTableBody").addEventListener("click", (e) => {
      const openTierEl = e.target.closest("[data-open-tier-id]");
      if (openTierEl) {
        if (!state.serverStopped) openTierEditorModal(openTierEl.dataset.openTierKind || "market", openTierEl.dataset.openTierId);
        return;
      }
      const resetAutoBtn = e.target.closest("[data-market-reset-auto]");
      if (resetAutoBtn) {
        if (state.serverStopped) return;
        const eng = resetAutoBtn.dataset.marketResetAuto;
        const itemObj = ((state.prices && state.prices.items) || []).find((x) => x.engname === eng);
        resetMarketItemStageToDefault(eng);
        scheduleAutoSave();
        refreshMarketRowStageCellInPlace(resetAutoBtn.closest("tr"), itemObj);
        renderMarketCutoffSidebar();
        return;
      }
      const playBtn = e.target.closest("[data-play-sound]");
      if (playBtn) {
        if (!playBtn.disabled && playBtn.dataset.playSound) playSound(playBtn.dataset.playSound);
        return;
      }
      const mmBtn = e.target.closest("[data-market-minimap]");
      if (mmBtn) {
        if (!state.serverStopped) openMinimapModal({ kind: "market_item", id: mmBtn.dataset.marketMinimap });
        return;
      }
      const restoreBtn = e.target.closest("[data-market-restore]");
      if (restoreBtn) {
        if (state.serverStopped) return;
        const eng = restoreBtn.dataset.marketRestore;
        state.config.item_overrides = state.config.item_overrides || {};
        const prev = { ...(state.config.item_overrides[eng] || {}) };
        prev.mode = "auto";
        delete prev.stages;
        delete prev.min_tier_id;
        delete prev.tier_id;
        state.config.item_overrides[eng] = prev;
        cleanupMarketOverride(eng);
        scheduleAutoSave();
        renderMarketTable();
        applyReadOnlyLock();
        return;
      }
      const stBtn = e.target.closest("[data-market-stage]");
      if (stBtn) {
        if (state.serverStopped || stBtn.disabled) return;
        const eng = stBtn.dataset.marketStage;
        const sid = stBtn.dataset.stageId;
        state.config.item_overrides = state.config.item_overrides || {};
        const allStages = getConfiguredStages();
        const targetStage = allStages.find((s) => s.id === sid);
        if (isStrictPriceStage(targetStage)) return;
        const itemObj = ((state.prices && state.prices.items) || []).find((x) => x.engname === eng) || null;
        const stInfo = getMarketItemStageState(itemObj || eng, allStages);
        const prev = { ...(state.config.item_overrides[eng] || {}) };
        const stMap = {};
        allStages.forEach((s) => {
          if (!isStrictPriceStage(s)) stMap[s.id] = Boolean(stInfo.stages[s.id]);
        });
        stMap[sid] = !Boolean(stMap[sid]);
        delete prev.tier_id;
        state.config.item_overrides[eng] = { ...prev, mode: "stage_select", stages: stMap };
        cleanupMarketOverride(eng);
        scheduleAutoSave();

        refreshMarketRowStageCellInPlace(stBtn.closest("tr"), itemObj);
        renderMarketCutoffSidebar();
        return;
      }
    });

    ["marketSearch", "marketCategoryFilter", "marketTierFilter", "marketOverrideFilter"].forEach(
      (id) =>
        $(id).addEventListener(id === "marketSearch" ? "input" : "change", () => {
          renderMarketTable();
          applyReadOnlyLock();
        })
    );

    $("marketTableBody").addEventListener("change", (e) => {
      state.config.item_overrides = state.config.item_overrides || {};
      if (e.target.dataset.itemMode) {
        const eng = e.target.dataset.itemMode;
        const mode = e.target.value;
        const prev = { ...(state.config.item_overrides[eng] || {}) };
        if (mode === "auto") {
          prev.mode = "auto";
          delete prev.tier_id;
          delete prev.min_tier_id;
          delete prev.stages;
          state.config.item_overrides[eng] = prev;
          cleanupMarketOverride(eng);
        } else if (mode === "stage_select") {
          const curItem = ((state.prices && state.prices.items) || []).find((x) => x.engname === eng);
          const autoMap = computeLiveAutoStagesMap(curItem);
          const stMap = {};
          getConfiguredStages().forEach((s) => {
            stMap[s.id] = prev.stages && s.id in prev.stages ? Boolean(prev.stages[s.id]) : Boolean(autoMap[s.id]);
          });
          delete prev.tier_id;
          state.config.item_overrides[eng] = { ...prev, mode: "stage_select", stages: stMap };
        } else {
          delete prev.stages;
          delete prev.min_tier_id;
          delete prev.tier_id;
          state.config.item_overrides[eng] = { ...prev, mode };
        }
        scheduleAutoSave();
        renderMarketTable();
        applyReadOnlyLock();
      } else if (e.target.dataset.itemFloorTier) {
        const eng = e.target.dataset.itemFloorTier;
        const allStages = getConfiguredStages();
        const stInfo = getMarketItemStageState(eng, allStages);
        const prev = { ...(state.config.item_overrides[eng] || {}) };
        const nextOv = { ...prev, mode: "stage_select", stages: { ...stInfo.stages } };
        delete nextOv.tier_id;
        if (e.target.value) {
          nextOv.min_tier_id = e.target.value;
        } else {
          delete nextOv.min_tier_id;
        }
        state.config.item_overrides[eng] = nextOv;
        cleanupMarketOverride(eng);
        scheduleAutoSave();
        renderMarketTable();
        applyReadOnlyLock();
      } else if (e.target.dataset.itemTier) {
        const eng = e.target.dataset.itemTier;
        state.config.item_overrides[eng] = {
          ...(state.config.item_overrides[eng] || { mode: "pin_tier" }),
          tier_id: e.target.value,
        };
        scheduleAutoSave();
        renderMarketTable();
        applyReadOnlyLock();
      } else if (e.target.dataset.marketSound) {
        const eng = e.target.dataset.marketSound;
        const val = e.target.value;
        const prev = { mode: "auto", ...(state.config.item_overrides[eng] || {}) };
        if (val === "__auto__") {
          delete prev.sound_mode;
          delete prev.sound_file;
          delete prev.sound_volume;
        } else if (val === "__none__") {
          prev.sound_mode = "none";
          delete prev.sound_file;
          prev.sound_volume = 0;
        } else {
          prev.sound_mode = "custom";
          prev.sound_file = val;
          prev.sound_volume = 300;
        }
        state.config.item_overrides[eng] = prev;
        cleanupMarketOverride(eng);
        scheduleAutoSave();
        // Fast in-place sound class & play-button update
        const sel = e.target;
        const isMuted = val === "__none__";
        const isCustom = val !== "__auto__";
        sel.classList.toggle("sound-muted-override", isCustom && isMuted);
        sel.classList.toggle("sound-custom-override", isCustom && !isMuted);
        if (window.KaKaSelect) window.KaKaSelect.syncOne(sel);
        const effSound = val === "__auto__" ? sel.dataset.autoSound || "" : val === "__none__" ? "" : val;
        const cell = sel.closest(".market-media-cell");
        const playBtn = cell && cell.querySelector("[data-play-sound]");
        if (playBtn) {
          playBtn.dataset.playSound = effSound;
          playBtn.disabled = !effSound;
        }
      }
    });

    // Tablets filters & overrides
    ["tabletSearch", "tabletKindFilter", "tabletRarityFilter", "tabletOverrideFilter"].forEach((id) =>
      $(id).addEventListener(id === "tabletSearch" ? "input" : "change", () => {
        renderTabletsTable();
        applyReadOnlyLock();
      })
    );

    $("tabletsTableBody").addEventListener("change", (e) => {
      state.config.tablet_overrides = state.config.tablet_overrides || {};
      if (e.target.dataset.tabletMode) {
        const tid = e.target.dataset.tabletMode;
        const mode = e.target.value;
        if (mode === "auto") delete state.config.tablet_overrides[tid];
        else {
          const prev = state.config.tablet_overrides[tid] || {};
          state.config.tablet_overrides[tid] = { mode, tier_id: prev.tier_id || (getSortedTiers()[1] || getSortedTiers()[0] || {}).id || "" };
        }
        scheduleAutoSave();
        renderTabletsTable();
      } else if (e.target.dataset.tabletTier) {
        const tid = e.target.dataset.tabletTier;
        state.config.tablet_overrides[tid] = { ...(state.config.tablet_overrides[tid] || { mode: "pin_tier" }), tier_id: e.target.value };
        scheduleAutoSave();
      }
    });

    // Rules filters & actions
    ["ruleSearch", "ruleSectionFilter", "ruleModeFilter"].forEach((id) =>
      $(id).addEventListener(id === "ruleSearch" ? "input" : "change", () => {
        renderRulesTable();
        applyReadOnlyLock();
      })
    );
    const condStageSel = $("ruleCondStageSelect");
    if (condStageSel) {
      condStageSel.addEventListener("change", () => {
        state.ruleCondStageId = condStageSel.value || getActiveRuleCondStageId();
        try {
          localStorage.setItem("kaka_rule_cond_stage", state.ruleCondStageId);
        } catch (_) {}
        renderRulesTable();
        applyReadOnlyLock();
      });
    }

    async function triggerSyncBaseItems(btnEl, onSynced) {
      if (state.serverStopped || state.syncingBaseItems) return;
      state.syncingBaseItems = true;
      const allBtns = [ $("btnSyncBaseItems"), btnEl ].filter(Boolean);
      const savedLabels = new Map();
      allBtns.forEach((b) => {
        savedLabels.set(b, b.textContent);
        b.disabled = true;
        b.textContent = t("btnSyncingBaseItems");
      });
      try {
        const res = await apiRequest("/api/sync-base-items", {
          method: "POST",
          body: JSON.stringify({}),
        });
        if (res.catalog && Array.isArray(res.catalog.items)) {
          state.baseItemsCatalog = res.catalog;
        }
        const sum = res.summary || {};
        const msg = t("toastSyncBaseItemsOk", {
          total: sum.total || (state.baseItemsCatalog.items || []).length,
        });
        renderRulesTable();
        if (typeof onSynced === "function") onSynced(sum);
        showToast(msg, "success", 7000, true);
      } catch (err) {
        showToast(t("toastSyncBaseItemsFail", { msg: err.message }), "error", 6500, true);
      } finally {
        state.syncingBaseItems = false;
        allBtns.forEach((b) => {
          b.disabled = Boolean(state.serverStopped);
          if (savedLabels.has(b)) b.textContent = savedLabels.get(b);
        });
      }
    }
    window.__kakaSyncBaseItems = triggerSyncBaseItems;

    const btnSyncBase = $("btnSyncBaseItems");
    if (btnSyncBase) {
      btnSyncBase.addEventListener("click", () => triggerSyncBaseItems(btnSyncBase));
    }

    $("btnImportFilter").addEventListener("click", () => $("filterFileInput").click());
    $("filterFileInput").addEventListener("change", async (e) => {
      const file = e.target.files[0];
      if (!file) return;
      try {
        const res = await apiRequest("/api/import-filter", {
          method: "POST",
          body: JSON.stringify({ content: await file.text() }),
        });
        state.config.rules = res.rules;
        renderHeader();
        populateRuleFilters();
        renderRulesTable();
        showToast(t("toastImported", { n: res.imported_count }), "success");
      } catch (err) {
        showToast(err.message, "error");
      } finally {
        e.target.value = "";
      }
    });

    $("btnAddRule").addEventListener("click", () => {
      if (state.serverStopped) return;
      openNewCustomRuleModal();
    });

    $("btnManageRuleSections").addEventListener("click", () => {
      if (isEditLocked()) return;
      openRuleSectionsModal();
    });
    $("ruleSectionsModalClose").addEventListener("click", closeRuleSectionsModal);
    $("ruleSectionsModalDone").addEventListener("click", closeRuleSectionsModal);
    $("ruleSectionsModal").addEventListener("click", (e) => {
      if (e.target === $("ruleSectionsModal")) closeRuleSectionsModal();
    });
    const doAddRuleSectionFromModal = () => {
      if (state.serverStopped) return;
      const inp = $("newRuleSectionInput");
      if (!inp) return;
      const created = addCustomRuleSection(inp.value);
      if (created) {
        inp.value = "";
        renderRuleSectionsModal();
      }
    };
    $("btnAddRuleSection").addEventListener("click", doAddRuleSectionFromModal);
    $("newRuleSectionInput").addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        doAddRuleSectionFromModal();
      }
    });
    $("ruleSectionsList").addEventListener("change", (e) => {
      if (state.serverStopped) return;
      if (e.target.dataset.secRename !== undefined) {
        renameRuleSection(e.target.dataset.secRename, e.target.value);
      }
    });
    $("ruleSectionsList").addEventListener("click", (e) => {
      if (state.serverStopped) return;
      const moveBtn = e.target.closest("[data-sec-move]");
      if (moveBtn) {
        moveRuleSectionBlock(moveBtn.dataset.secMove, Number(moveBtn.dataset.secDir || 0));
        return;
      }
      const delBtn = e.target.closest("[data-sec-del]");
      if (delBtn) {
        const secName = delBtn.dataset.secDel;
        const count = Number(delBtn.dataset.secCount || 0);
        if (count === 0) {
          mergeOrDeleteRuleSection(secName, null);
        } else {
          state.mergingRuleSection = state.mergingRuleSection === secName ? null : secName;
          renderRuleSectionsModal();
        }
        return;
      }
      const mergeConfirm = e.target.closest("[data-sec-merge-confirm]");
      if (mergeConfirm) {
        const secName = mergeConfirm.dataset.secMergeConfirm;
        const row = mergeConfirm.closest(".rule-sec-row");
        const sel = row ? row.querySelector("[data-sec-merge-target]") : null;
        const dst = sel ? sel.value : "";
        if (dst) mergeOrDeleteRuleSection(secName, dst);
        return;
      }
      const delAllBtn = e.target.closest("[data-sec-del-all]");
      if (delAllBtn) {
        const secName = delAllBtn.dataset.secDelAll;
        const count = Number(delAllBtn.dataset.secCount || 0);
        openConfirmDialog(
          t("confirmBulkDeleteTitle"),
          t("confirmBulkDeleteBody", { n: count }),
          t("btnConfirmDelete"),
          () => mergeOrDeleteRuleSection(secName, null)
        );
        return;
      }
      const cancelBtn = e.target.closest("[data-sec-merge-cancel]");
      if (cancelBtn) {
        state.mergingRuleSection = null;
        renderRuleSectionsModal();
      }
    });

    // Rules table delegated edits
    $("rulesTableBody").addEventListener("input", (e) => {
      const tr = e.target.closest("tr[data-rule-id]");
      if (!tr) return;
      const rule = state.config.rules.find((r) => r.id === tr.dataset.ruleId);
      if (!rule) return;

      if (e.target.dataset.ruleField) {
        const f = e.target.dataset.ruleField;
        if (f === "font_size") {
          rule[f] = clampFontSize(e.target.value, 0);
        } else if (f === "title") {
          const cleanTitle = String(e.target.value || "").replace(/[\r\n]+/g, " ").slice(0, 150);
          rule[f] = cleanTitle;
        } else if (f === "section") {
          rule[f] = String(e.target.value || "").replace(/[\r\n]+/g, " ").slice(0, 10);
        } else {
          rule[f] = e.target.value;
        }
      } else if (e.target.dataset.ruleColor) {
        const f = e.target.dataset.ruleColor;
        rule[f] = hexToRgbStr(e.target.value, f === "background_color" ? rgbStrAlpha(rule[f], 255) : null);
      }
      scheduleAutoSave();
      const mini = tr.querySelector(".poe-drop-mini");
      if (mini) {
        mini.setAttribute("style", renderDropStyle(rule, 0.31));
        mini.textContent = (rule.title || "Item").slice(0, 12);
      }
    });

    $("rulesTableBody").addEventListener("change", (e) => {
      const tr = e.target.closest("tr[data-rule-id]");
      if (!tr) return;
      const rule = state.config.rules.find((r) => r.id === tr.dataset.ruleId);
      if (!rule) return;
      if (e.target.dataset.rulePreset) {
        const preset = THEME_PRESETS[e.target.value];
        if (preset) {
          Object.assign(rule, preset);
          scheduleAutoSave();
          renderRulesTable();
        }
        return;
      }
      if (e.target.dataset.ruleField) {
        const f = e.target.dataset.ruleField;
        if (f === "font_size") {
          const clamped = clampFontSize(e.target.value, 0);
          rule[f] = clamped;
          e.target.value = String(clamped);
        } else if (f === "title") {
          const nextTitle = String(e.target.value || "").replace(/[\r\n]+/g, " ").trim().slice(0, 150);
          rule[f] = nextTitle;
          e.target.value = nextTitle;
          if (window.KaKaUI) window.KaKaUI.autoSizeTextarea(e.target);
        } else if (f === "section") {
          const nextSec = String(e.target.value || "").replace(/[\r\n]+/g, " ").trim().slice(0, 10) || "未分组";
          rule[f] = nextSec;
          e.target.value = nextSec;
        } else {
          rule[f] = e.target.value;
        }
        scheduleAutoSave();
        if (f === "price_mode") {
          renderRulesTable();
        } else if (f === "section") {
          state.expandedGroups.rules.add(rule.section);
          populateRuleFilters();
          populateBulkBarOptions();
          renderRulesTable();
        } else if (f === "sound_file") {
          const playBtn = tr.querySelector("[data-play-sound]");
          if (playBtn) {
            playBtn.dataset.playSound = rule.sound_file || "";
          }
        }
      }
    });

    $("rulesTableBody").addEventListener("click", (e) => {
      const pill = e.target.closest("[data-rule-stage]");
      if (pill) {
        if (state.serverStopped || pill.disabled) return;
        const rule = state.config.rules.find((r) => r.id === pill.dataset.ruleStage);
        if (!rule) return;
        const sid = pill.dataset.stageId;
        rule.stage_actions = rule.stage_actions || {};
        const nextAct = rule.stage_actions[sid] === "Show" ? "Hide" : "Show";
        rule.stage_actions[sid] = nextAct;
        scheduleAutoSave();
        // Fast O(1) in-place pill update
        pill.classList.toggle("on", nextAct === "Show");
        pill.classList.toggle("off", nextAct !== "Show");
        const stObj = getConfiguredStages().find((s) => s.id === sid);
        if (stObj) {
          pill.title = buildRuleStagePillTitle(rule, stObj, nextAct);
        }
        return;
      }
      const minimapBtn = e.target.closest("[data-rule-minimap]");
      if (minimapBtn) {
        openMinimapModal({ kind: "rule", id: minimapBtn.dataset.ruleMinimap });
        return;
      }
      const editBtn = e.target.closest("[data-rule-edit-cond]");
      if (editBtn) {
        if (state.serverStopped) return;
        openRuleModal(editBtn.dataset.ruleEditCond, editBtn.dataset.ruleEditStage || getActiveRuleCondStageId());
        return;
      }
      const menuBtn = e.target.closest("[data-rule-menu]");
      if (menuBtn) {
        e.stopPropagation();
        openRuleRowMenu(menuBtn.dataset.ruleMenu, menuBtn);
        return;
      }
      const playBtn = e.target.closest("[data-play-sound]");
      if (playBtn) playSound(playBtn.dataset.playSound);
      const jumpBtn = e.target.closest("[data-jump-colors]");
      if (jumpBtn) {
        const mkSub = document.querySelector('.seg-btn[data-subview="market"]');
        if (mkSub) mkSub.click();
        state.marketCutoffSidebarCollapsed = false;
        state.sidebarTab.market = "tiers";
        renderMarketCutoffSidebar();
      }
    });

    // Three-dot floating row action menu (Move / Reset / Delete)
    $("ruleMenuMove").addEventListener("click", () => {
      const rid = state.menuRuleId;
      closeRuleRowMenu();
      if (rid && rid !== "rule_0230") openMoveRuleModal(rid);
    });
    const menuResetBtn = $("ruleMenuReset");
    if (menuResetBtn) {
      menuResetBtn.addEventListener("click", () => {
        const rid = state.menuRuleId;
        closeRuleRowMenu();
        const rule = (state.config.rules || []).find((r) => r.id === rid);
        if (!rule) return;
        const isCustom = String(rule.id || "").startsWith("rule_custom_");
        const bodyMsg = isCustom
          ? t("confirmResetCustomRuleBody", { name: rule.title || rule.id })
          : t("confirmResetRuleBody", { name: rule.title || rule.id });
        openConfirmDialog(t("confirmResetRuleTitle"), bodyMsg, t("menuResetRule"), async () => {
          try {
            await saveConfigNow();
            const res = await apiRequest("/api/reset-rule", {
              method: "POST",
              body: JSON.stringify({ rule_id: rid, config: state.config }),
            });
            if (res.rule) {
              const idx = (state.config.rules || []).findIndex((r) => r.id === rid);
              if (idx >= 0) state.config.rules[idx] = res.rule;
            }
            populateRuleFilters();
            renderHeader();
            renderRulesTable();
            applyReadOnlyLock();
            showToast(t("toastResetRuleOk", { name: (res.rule && res.rule.title) || rule.title || rid }), "success", 5500, true);
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      });
    }
    $("ruleMenuDelete").addEventListener("click", () => {
      const rid = state.menuRuleId;
      closeRuleRowMenu();
      if (rid === "rule_0230") return;
      const rule = (state.config.rules || []).find((r) => r.id === rid);
      if (!rule) return;
      openConfirmDialog(
        t("confirmDeleteRuleTitle"),
        t("confirmDeleteRuleBody", { name: rule.title || rule.id }),
        t("btnConfirmDelete"),
        async () => {
          state.config.rules = state.config.rules.filter((r) => r.id !== rule.id);
          state.selectedRules.delete(rule.id);
          renderHeader();
          renderRulesTable();
          await saveConfigNow();
        }
      );
    });
    document.addEventListener("click", (e) => {
      const menu = $("ruleRowMenu");
      if (menu && !menu.classList.contains("hidden") && !menu.contains(e.target) && !e.target.closest("[data-rule-menu]")) {
        closeRuleRowMenu();
      }
    });
    document.addEventListener("scroll", () => closeRuleRowMenu(), true);

    // Move Rule Position modal
    $("moveRuleModalClose").addEventListener("click", closeMoveRuleModal);
    $("moveRuleCancel").addEventListener("click", closeMoveRuleModal);
    $("moveRuleModal").addEventListener("click", (e) => {
      if (e.target === $("moveRuleModal")) closeMoveRuleModal();
    });
    document.querySelectorAll("[data-move-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const nextMode = btn.dataset.moveMode || "to";
        state.moveRuleMode = nextMode;
        if (nextMode === "up" || nextMode === "down") {
          $("moveRuleInput").value = "1";
        } else {
          const curIdx0 = (state.visibleRuleIds || []).indexOf(state.moveRuleId);
          $("moveRuleInput").value = String(curIdx0 >= 0 ? curIdx0 + 1 : 1);
        }
        updateMoveRulePreview();
      });
    });
    $("moveRuleInput").addEventListener("input", updateMoveRulePreview);
    $("moveRuleOk").addEventListener("click", async () => {
      const targetInfo = computeMoveRuleTarget();
      if (!targetInfo) {
        closeMoveRuleModal();
        return;
      }
      const { rule, visibleIds, curIdx0, targetIdx0 } = targetInfo;
      if (curIdx0 !== targetIdx0) {
        const allRules = state.config.rules || [];
        const srcAllIdx = allRules.findIndex((r) => r.id === rule.id);
        const anchorId = visibleIds[targetIdx0];
        if (srcAllIdx >= 0 && anchorId) {
          const [moved] = allRules.splice(srcAllIdx, 1);
          const anchorIdx = allRules.findIndex((r) => r.id === anchorId);
          if (anchorIdx >= 0) {
            const insertAt = targetIdx0 > curIdx0 ? anchorIdx + 1 : anchorIdx;
            allRules.splice(insertAt, 0, moved);
          } else {
            allRules.push(moved);
          }
          allRules.forEach((r, i) => {
            r.order = i + 1;
          });
        }
        renderRulesTable();
        await saveConfigNow();
      }
      showToast(t("toastMovedRule", { name: rule.title || rule.id, target: targetIdx0 + 1 }), "success");
      closeMoveRuleModal();
    });

    // Reusable Sidebar Tier CRUD + Tier Style Editor Modal (Currency & Uniques)
    const addCustomTierForKind = (kind) => {
      if (state.serverStopped) return;
      const avail = getAvailableUnits();
      const defUnit = avail.includes("d") ? "d" : avail[0];
      const arr = getTiersArrayByKind(kind);
      const newId = `${kind === "uniques" ? "utier" : "tier"}_custom_${Date.now()}`;
      const newTier =
        kind === "uniques"
          ? {
              id: newId,
              name_zh: "自定义传奇档位",
              name_en: "Custom Unique Tier",
              min_value: 5,
              unit: defUnit,
              max_value: null,
              max_unit: defUnit,
              action: "Show",
              text_color: "255 216 156",
              border_color: "255 156 56",
              background_color: "112 38 10 248",
              font_size: 43,
              minimap_size: "1",
              minimap_color: "Orange",
              minimap_shape: "Hexagon",
              play_effect: "Orange",
              sound_mode: "keep",
              voice_level: defUnit === "d" ? "high" : "mid",
              sound_file: "高级传奇.mp3",
              sound_volume: 300,
              disable_drop_sound: false,
            }
          : {
              id: newId,
              name_zh: "自定义档位",
              name_en: "Custom Tier",
              min_value: 5,
              unit: defUnit,
              max_value: null,
              max_unit: defUnit,
              action: "Show",
              ...THEME_PRESETS.coldblue,
              font_size: 42,
              sound_mode: "keep",
              voice_level: defUnit === "d" ? "high" : "mid",
              sound_file: "有价值物品.mp3",
              sound_volume: 300,
              disable_drop_sound: false,
            };
      arr.push(newTier);
      scheduleAutoSave();
      renderTiers();
      if (kind === "uniques") {
        populateUniqueFilters();
        populateBulkBarOptions();
        renderUniquesTable();
      } else {
        populateMarketFilters();
        populateBulkBarOptions();
        renderMarketTable();
        renderTabletsTable();
      }
      openTierEditorModal(kind, newId);
    };

    if ($("btnAddTier")) $("btnAddTier").addEventListener("click", () => addCustomTierForKind("market"));
    if ($("btnAddUniqueTier")) $("btnAddUniqueTier").addEventListener("click", () => addCustomTierForKind("uniques"));

    if ($("btnResetTiers")) {
      $("btnResetTiers").addEventListener("click", () => {
        openConfirmDialog(t("confirmResetTiersTitle"), t("confirmResetTiersBody"), t("btnConfirm"), async () => {
          try {
            const res = await apiRequest("/api/reset-tiers", { method: "POST" });
            state.config.price_tiers = res.price_tiers;
            renderTiers();
            populateMarketFilters();
            populateBulkBarOptions();
            renderMarketTable();
            renderTabletsTable();
            showToast(t("toastResetTiers"), "success");
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      });
    }

    if ($("btnResetUniqueTiers")) {
      $("btnResetUniqueTiers").addEventListener("click", () => {
        openConfirmDialog(t("confirmResetUniqueTiersTitle"), t("confirmResetUniqueTiersBody"), t("btnConfirm"), async () => {
          try {
            const res = await apiRequest("/api/reset-unique-tiers", { method: "POST" });
            state.config.unique_tiers = res.unique_tiers;
            renderTiers();
            populateUniqueFilters();
            populateBulkBarOptions();
            renderUniquesTable();
            showToast(t("toastResetUniqueTiers"), "success");
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      });
    }

    const bindTierSidebarClicks = (listId, kind) => {
      const el = $(listId);
      if (!el) return;
      el.addEventListener("click", (e) => {
        const card = e.target.closest("[data-stc-id]");
        if (card && !isEditLocked()) {
          openTierEditorModal(kind, card.dataset.stcId);
        }
      });
    };
    bindTierSidebarClicks("marketTiersList", "market");
    bindTierSidebarClicks("uniqueTiersList", "uniques");

    // Tier Editor Modal events
    if ($("tierEditorModalClose")) $("tierEditorModalClose").addEventListener("click", closeTierEditorModal);
    if ($("tierEditorDoneBtn")) $("tierEditorDoneBtn").addEventListener("click", closeTierEditorModal);
    if ($("tierEditorModal")) {
      $("tierEditorModal").addEventListener("click", (e) => {
        if (e.target === $("tierEditorModal")) closeTierEditorModal();
      });
    }
    if ($("tierEditorDeleteBtn")) {
      $("tierEditorDeleteBtn").addEventListener("click", () => {
        const tgt = state.editingTierTarget;
        if (!tgt || state.serverStopped) return;
        const arr = getTiersArrayByKind(tgt.kind);
        if (arr.length <= 1) return;
        const idx = arr.findIndex((tr) => tr.id === tgt.id);
        if (idx < 0) return;
        const tier = arr[idx];
        const nm = state.lang === "en" ? tier.name_en || tier.name_zh : tier.name_zh;
        openConfirmDialog(t("confirmDeleteTierTitle"), t("confirmDeleteTierBody", { name: nm }), t("btnConfirmDelete"), () => {
          arr.splice(idx, 1);
          closeTierEditorModal();
          scheduleAutoSave();
          renderTiers();
          if (tgt.kind === "uniques") {
            populateUniqueFilters();
            populateBulkBarOptions();
            renderUniquesTable();
          } else {
            populateMarketFilters();
            populateBulkBarOptions();
            renderMarketTable();
            renderTabletsTable();
          }
        });
      });
    }

    const syncTablesAfterTierEdit = (kind) => {
      renderTiers();
      if (kind === "uniques") {
        populateUniqueFilters();
        populateBulkBarOptions();
        renderUniquesTable();
      } else {
        populateMarketFilters();
        populateBulkBarOptions();
        renderMarketTable();
        renderTabletsTable();
      }
      applyReadOnlyLock();
    };

    if ($("tierEditorModalBody")) {
      const getEditingTier = () => {
        const tgt = state.editingTierTarget;
        if (!tgt) return null;
        return getTiersArrayByKind(tgt.kind).find((tr) => tr.id === tgt.id) || null;
      };

      $("tierEditorModalBody").addEventListener("input", (e) => {
        const tier = getEditingTier();
        if (!tier) return;
        if (e.target.dataset.tierField) {
          const f = e.target.dataset.tierField;
          const clampPrice = (v) => {
            const n = Number(v);
            return Number.isNaN(n) ? 0 : Math.max(0, Math.min(999999, n));
          };
          tier[f] =
            f === "max_value"
              ? e.target.value.trim() === ""
                ? null
                : clampPrice(e.target.value)
              : f === "font_size"
              ? clampFontSize(e.target.value, 0)
              : f === "min_value"
              ? clampPrice(e.target.value)
              : f === "name_zh" || f === "name_en"
              ? String(e.target.value || "").slice(0, 20)
              : e.target.value;
        } else if (e.target.dataset.wheelField) {
          const f = e.target.dataset.wheelField;
          tier[f] = hexToRgbStr(e.target.value, f === "background_color" ? rgbStrAlpha(tier[f], 255) : null);
        } else if (e.target.dataset.tierAlpha) {
          const f = e.target.dataset.tierAlpha;
          tier[f] = hexToRgbStr(rgbStrToHex(tier[f], "#121216"), Number(e.target.value));
        }
        scheduleAutoSave();
        const preview = $("tierEditorPreviewDrop");
        if (preview) {
          preview.setAttribute("style", renderDropStyle(tier, 0.42));
          preview.textContent = formatTierPreviewText(tier);
        }
        renderTierSidebarList(state.editingTierTarget.kind);
      });

      $("tierEditorModalBody").addEventListener("change", (e) => {
        const tier = getEditingTier();
        if (!tier || !state.editingTierTarget) return;
        const kind = state.editingTierTarget.kind;
        if (e.target.dataset.tierCheck) {
          tier[e.target.dataset.tierCheck] = e.target.checked;
          scheduleAutoSave();
        } else if (e.target.dataset.tierField || e.target.dataset.wheelField) {
          if (e.target.dataset.tierField === "font_size") {
            const clamped = clampFontSize(e.target.value, 0);
            tier.font_size = clamped;
            e.target.value = String(clamped);
          } else if (e.target.dataset.tierField === "sound_file") {
            tier.sound_mode = "keep";
            tier.sound_volume = 300;
          }
          scheduleAutoSave();
          syncTablesAfterTierEdit(kind);
        }
      });

      $("tierEditorModalBody").addEventListener("click", (e) => {
        const tier = getEditingTier();
        if (!tier || !state.editingTierTarget) return;
        const kind = state.editingTierTarget.kind;
        const swatch = e.target.closest("[data-tier-swatch]");
        if (swatch) {
          const f = swatch.dataset.tierSwatch;
          const rgb = swatch.dataset.swatchRgb;
          tier[f] = f === "background_color" ? `${rgb} ${rgbStrAlpha(tier[f], 245)}` : rgb;
          scheduleAutoSave();
          syncTablesAfterTierEdit(kind);
          return;
        }
        const presetBtn = e.target.closest("[data-tier-preset]");
        if (presetBtn) {
          const preset = THEME_PRESETS[presetBtn.dataset.tierPreset];
          if (preset) {
            Object.assign(tier, preset);
            scheduleAutoSave();
            syncTablesAfterTierEdit(kind);
          }
          return;
        }
        const tierMinimapBtn = e.target.closest("[data-tier-minimap]");
        if (tierMinimapBtn) {
          openMinimapModal({
            kind: kind === "uniques" ? "unique_tier" : "tier",
            id: tierMinimapBtn.dataset.tierMinimap,
          });
          return;
        }
        const playBtn = e.target.closest("[data-play-sound]");
        if (playBtn && playBtn.dataset.playSound) playSound(playBtn.dataset.playSound);
      });
    }

    // TAB 3: Simplified Settings
    $("outputDirInput").addEventListener("input", (e) => {
      state.config.output_dir = String(e.target.value || "").trim() || "auto";
      scheduleAutoSave();
      $("resolvedOutputHint").textContent = t("resolvedOutputFmt", { path: getEffectiveResolvedOutputPath() });
    });

    $("quickDirs").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-quick-dir]");
      if (!btn) return;
      state.config.output_dir = btn.dataset.quickDir || "auto";
      scheduleAutoSave();
      if ($("outputDirInput")) {
        $("outputDirInput").value = formatAutoPathForInput(state.config.output_dir);
      }
      renderSettings();
    });

    // Configurable Idle Auto-Stop Timeout (default 30 min, saved & applied live)
    const applyIdleTimeoutMinutes = (rawVal, showNotice = false) => {
      if (isEditLocked() || !state.config) return;
      const parsed = Number(rawVal);
      const mins = Number.isNaN(parsed) ? 30 : Math.max(0, Math.min(1440, Math.round(parsed)));
      state.config.idle_timeout_minutes = mins;
      renderIdleTimeoutSettings();
      scheduleAutoSave();
      if (showNotice) {
        showToast(mins > 0 ? t("toastIdleTimeoutSaved", { m: mins }) : t("toastIdleTimeoutNever"), "success", 3200);
      }
    };
    const idleInp = $("idleTimeoutInput");
    if (idleInp) {
      idleInp.addEventListener("change", (e) => applyIdleTimeoutMinutes(e.target.value, true));
    }
    if (window.KaKaUI && $("idleTimeoutPresets")) {
      window.KaKaUI.bindPresetButtonGroup($("idleTimeoutPresets"), "data-idle-preset", (val) => {
        applyIdleTimeoutMinutes(val, true);
      });
    }

    // Reusable per-page Reset buttons (each workbench subview resets ONLY its own scope)
    const bindSectionResetButton = (btnId, section, titleKey, bodyKey, nameKey, supportKeepCustom = false) => {
      const btn = $(btnId);
      if (!btn) return;
      btn.addEventListener("click", () => {
        if (isEditLocked()) return;
        let checkOpt = null;
        if (supportKeepCustom) {
          const customCount = ((state.config && state.config.rules) || []).filter(isCustomRule).length;
          const optLabel =
            customCount > 0 ? t("chkResetDeleteCustomFmt", { n: customCount }) : t("chkResetDeleteCustomZero");
          checkOpt = { label: optLabel, checked: false };
        }
        openConfirmDialog(
          t(titleKey),
          t(bodyKey),
          t("btnConfirmReset"),
          async (deleteCustom) => {
            try {
              flushActiveInputBeforeAction();
              const res = await apiRequest("/api/reset-section", {
                method: "POST",
                body: JSON.stringify({
                  config: state.config,
                  section,
                  delete_custom_rules: Boolean(deleteCustom),
                }),
              });
              state.config = res.config;
              if (section === "market") state.selectedMarket.clear();
              else if (section === "tablets") state.selectedTablets.clear();
              else if (section === "uniques") state.selectedUniques.clear();
              else if (section === "rules") state.selectedRules.clear();
              else if (section === "stages") state.selectedStages.clear();
              renderAll();
              if (supportKeepCustom && !deleteCustom) {
                const kept = ((state.config && state.config.rules) || []).filter(isCustomRule).length;
                if (kept > 0) {
                  showToast(t("toastResetRulesKeptCustomFmt", { n: kept }), "success", 5500, true);
                  return;
                }
              }
              showToast(t("toastResetSectionDone", { name: t(nameKey) }), "success", 5000, true);
            } catch (err) {
              showToast(err.message, "error");
            }
          },
          checkOpt
        );
      });
    };
    bindSectionResetButton("btnResetMarketPage", "market", "confirmResetMarketTitle", "confirmResetMarketBody", "subMarket", false);
    bindSectionResetButton("btnResetTabletsPage", "tablets", "confirmResetTabletsTitle", "confirmResetTabletsBody", "subTablets", false);
    bindSectionResetButton("btnResetUniquesPage", "uniques", "confirmResetUniquesTitle", "confirmResetUniquesBody", "subUniques", false);
    bindSectionResetButton("btnResetRulesPage", "rules", "confirmResetRulesTitle", "confirmResetRulesBody", "subRules", true);
    bindSectionResetButton("btnResetStagesPage", "stages", "confirmResetStagesTitle", "confirmResetStagesBody", "subStages", false);

    // Enlarged Always-Expanded Vertical Action Dock (anchored beside table bottom-right outer edge + prolonged-hover tooltip)
    if (window.KaKaUI && $("floatingActionDock")) {
      state.dockCtrl = window.KaKaUI.createVerticalExpandDock($("floatingActionDock"), {
        tooltipDelayMs: 700,
        getTooltipText: (btn) => {
          const key = btn.dataset.dockTipKey;
          return key ? t(key) : "";
        },
      });
    }

    // App Version Check & GitHub Release Update Downloader
    if ($("brandUpdateHint")) {
      $("brandUpdateHint").addEventListener("click", () => {
        switchMainTab("settings");
        const sec = $("settingsAppUpdateSection");
        if (sec) setTimeout(() => sec.scrollIntoView({ behavior: "smooth", block: "nearest" }), 40);
      });
    }
    if ($("btnCheckAppUpdate")) {
      $("btnCheckAppUpdate").addEventListener("click", () => checkAppUpdate({ silent: false }));
    }
    if ($("chkAutoCheckUpdate")) {
      $("chkAutoCheckUpdate").addEventListener("change", (e) => {
        if (state.serverStopped || !state.config) return;
        getAppUpdateConfig().auto_check_on_startup = Boolean(e.target.checked);
        scheduleAutoSave();
      });
    }
    if ($("updateDownloadDirInput")) {
      $("updateDownloadDirInput").addEventListener("input", (e) => {
        if (state.serverStopped || !state.config) return;
        getAppUpdateConfig().download_dir = String(e.target.value || "").trim() || "auto";
        scheduleAutoSave();
        if ($("resolvedUpdateDirHint")) {
          $("resolvedUpdateDirHint").textContent = t("resolvedUpdateDirFmt", {
            path: getEffectiveResolvedUpdateDir(),
          });
        }
      });
    }
    if ($("updateDirPresets")) {
      $("updateDirPresets").addEventListener("click", (e) => {
        const btn = e.target.closest("[data-update-dir-preset]");
        if (!btn || state.serverStopped) return;
        getAppUpdateConfig().download_dir = btn.dataset.updateDirPreset || "auto";
        scheduleAutoSave();
        renderAppUpdateUI();
      });
    }
    if ($("btnPickUpdateDir")) {
      $("btnPickUpdateDir").addEventListener("click", () => pickUpdateDownloadDir());
    }
    if ($("btnOpenUpdateDir")) {
      $("btnOpenUpdateDir").addEventListener("click", () => openUpdateDownloadDir(false));
    }
    if ($("btnSettingsOpenDownloaded")) {
      $("btnSettingsOpenDownloaded").addEventListener("click", () => openUpdateDownloadDir(true));
    }
    if ($("btnSettingsDownloadUpdate")) {
      $("btnSettingsDownloadUpdate").addEventListener("click", () => startAppUpdateDownload());
    }

    // Stage Management CRUD & Batch Operations
    if ($("chkAllStages")) {
      $("chkAllStages").addEventListener("change", (e) => {
        if (state.serverStopped) return;
        const stagesArr = getConfiguredStages();
        if (e.target.checked) {
          stagesArr.forEach((s) => state.selectedStages.add(s.id));
        } else {
          state.selectedStages.clear();
        }
        renderSettings();
        applyReadOnlyLock();
      });
    }
    if ($("btnBulkStageClear")) {
      $("btnBulkStageClear").addEventListener("click", () => {
        state.selectedStages.clear();
        renderSettings();
        applyReadOnlyLock();
      });
    }
    if ($("btnBulkStageEnable")) {
      $("btnBulkStageEnable").addEventListener("click", () => {
        if (state.serverStopped || !state.selectedStages.size) return;
        let n = 0;
        getConfiguredStages().forEach((s) => {
          if (state.selectedStages.has(s.id)) {
            s.enabled = true;
            n++;
          }
        });
        scheduleAutoSave();
        renderSettings();
        applyReadOnlyLock();
        showToast(t("toastBulkStagesEnabled", { n }), "success", 4500);
      });
    }
    if ($("btnBulkStageDisable")) {
      $("btnBulkStageDisable").addEventListener("click", () => {
        if (state.serverStopped || !state.selectedStages.size) return;
        let n = 0;
        getConfiguredStages().forEach((s) => {
          if (state.selectedStages.has(s.id)) {
            s.enabled = false;
            n++;
          }
        });
        scheduleAutoSave();
        renderSettings();
        applyReadOnlyLock();
        showToast(t("toastBulkStagesDisabled", { n }), "success", 4500);
      });
    }
    if ($("btnBulkStageDelete")) {
      $("btnBulkStageDelete").addEventListener("click", () => {
        if (state.serverStopped || !state.selectedStages.size) return;
        const stagesArr = getConfiguredStages();
        const customIds = stagesArr.filter((s) => state.selectedStages.has(s.id) && s.is_custom).map((s) => s.id);
        if (!customIds.length) {
          showToast(t("toastNoCustomStageSelected"), "warn", 5000);
          return;
        }
        openConfirmDialog(
          t("confirmBulkDeleteStagesTitle"),
          t("confirmBulkDeleteStagesBody", { n: customIds.length }),
          t("btnConfirmDelete"),
          async () => {
            try {
              await saveConfigNow();
              const res = await apiRequest("/api/stages/batch-delete", {
                method: "POST",
                body: JSON.stringify({ stage_ids: Array.from(state.selectedStages), config: state.config }),
              });
              if (res.config) state.config = res.config;
              state.selectedStages.clear();
              renderAll();
              const delN = (res.deleted_ids || []).length;
              const skipN = (res.skipped_builtin || []).length;
              showToast(
                skipN > 0
                  ? t("toastBulkStagesDeletedSkip", { n: delN, skip: skipN })
                  : t("toastBulkStagesDeleted", { n: delN }),
                "success",
                6000,
                true
              );
            } catch (err) {
              showToast(err.message, "error");
            }
          }
        );
      });
    }

    $("stagesList").addEventListener("change", (e) => {
      if (e.target.dataset.stageBulkChk) {
        if (state.serverStopped) return;
        const sid = e.target.dataset.stageBulkChk;
        if (e.target.checked) state.selectedStages.add(sid);
        else state.selectedStages.delete(sid);
        const rowEl = e.target.closest(".stage-row");
        if (rowEl) rowEl.classList.toggle("row-selected", e.target.checked);
        updateStagesBulkBarUI();
        return;
      }
      const row = e.target.closest("[data-stage-idx]");
      if (!row) return;
      const stage = state.config.stages[Number(row.dataset.stageIdx)];
      if (!stage) return;
      if (e.target.dataset.stageCheck) {
        stage[e.target.dataset.stageCheck] = e.target.checked;
        scheduleAutoSave();
      } else if (e.target.dataset.stageField) {
        const f = e.target.dataset.stageField;
        const val = String(e.target.value || "").trim();
        if (f === "name_zh" || f === "name_en") {
          if (!val) {
            e.target.value = stage[f] || "";
            return;
          }
          stage[f] = val;
          if (stage.is_custom && f === "name_zh") {
            const safe = val.replace(/[<>:"/\\|?*\x00-\x1f]+/g, "_").replace(/^[.\s]+|[.\s]+$/g, "").slice(0, 32) || "自定义阶段";
            stage.filename = `卡卡过滤[${stage.order}].${safe}.filter`;
            const fileEl = row.querySelector(".stage-title-file");
            if (fileEl) fileEl.textContent = stage.filename;
          }
          scheduleAutoSave();
          renderMarketCutoffSidebar();
          renderMarketTable();
          populateRuleCondStageSelect();
          renderRulesTable();
          populateBulkBarOptions();
        } else if (f === "short_label") {
          stage.short_label = val.slice(0, 2);
          scheduleAutoSave();
          renderMarketTable();
          renderRulesTable();
          populateBulkBarOptions();
        } else {
          stage[f] = val;
          scheduleAutoSave();
        }
      }
    });

    $("stagesList").addEventListener("click", async (e) => {
      const cloneBtn = e.target.closest("[data-stage-clone]");
      if (cloneBtn) {
        if (state.serverStopped) return;
        openNewStageModal(cloneBtn.dataset.stageClone);
        return;
      }
      const delBtn = e.target.closest("[data-stage-del]");
      if (delBtn) {
        if (state.serverStopped) return;
        const sid = delBtn.dataset.stageDel;
        const stage = getConfiguredStages().find((s) => s.id === sid);
        if (!stage) return;
        const dispName = getStageDisplayName(stage);
        openConfirmDialog(
          t("confirmDeleteStageTitle"),
          t("confirmDeleteStageBody", { name: dispName }),
          t("btnConfirmDelete"),
          async () => {
            try {
              await saveConfigNow();
              const res = await apiRequest("/api/stages/delete", {
                method: "POST",
                body: JSON.stringify({ stage_id: sid, config: state.config }),
              });
              if (res.config) state.config = res.config;
              renderAll();
              showToast(t("toastStageDeleted", { name: dispName }), "success", 6000, true);
            } catch (err) {
              showToast(err.message, "error");
            }
          }
        );
        return;
      }
      const btn = e.target.closest("[data-preview-stage]");
      if (!btn) return;
      try {
        await apiRequest("/api/config", { method: "POST", body: JSON.stringify(state.config) });
        const res = await apiRequest(`/api/preview?stage=${encodeURIComponent(btn.dataset.previewStage)}`);
        $("previewModalTitle").textContent = res.filename;
        const st = res.stats || {};
        $("previewStats").innerHTML = `
          <span class="tag">${escapeHtml(t("statsPinned"))}: ${st.pinned_items || 0}</span>
          <span class="tag tag-gold">${escapeHtml(t("statsDynShow"))}: ${st.dynamic_shown || 0}</span>
          <span class="tag">${escapeHtml(t("statsDynHide"))}: ${st.dynamic_hidden || 0}</span>
          <span class="tag tag-ok">${escapeHtml(t("statsTablets"))}: ${st.tablet_rules || 0}</span>
          <span class="tag">${escapeHtml(t("statsBase"))}: ${st.base_rules || 0}</span>
        `;
        $("previewCode").textContent = res.content;
        $("previewModal").classList.remove("hidden");
      } catch (err) {
        showToast(err.message, "error");
      }
    });

    // New Custom Stage Modal
    const btnAddStageEl = $("btnAddStage");
    if (btnAddStageEl) btnAddStageEl.addEventListener("click", () => openNewStageModal());
    $("newStageModalClose").addEventListener("click", closeNewStageModal);
    $("newStageCancel").addEventListener("click", closeNewStageModal);
    $("newStageModal").addEventListener("click", (e) => {
      if (e.target === $("newStageModal")) closeNewStageModal();
    });
    $("newStageNameInput").addEventListener("input", updateNewStageFilenamePreview);
    $("newStageOk").addEventListener("click", async () => {
      if (state.serverStopped) return;
      const name = ($("newStageNameInput").value || "").trim();
      if (!name) {
        showToast(state.lang === "en" ? "Please enter a stage name." : "请输入新阶段的名称。", "warn");
        $("newStageNameInput").focus();
        return;
      }
      const shortLabel = ($("newStageShortInput").value || "").trim();
      const tplId = $("newStageTemplateSelect").value || (getConfiguredStages()[0] && getConfiguredStages()[0].id) || "endgame";
      try {
        await saveConfigNow();
        const res = await apiRequest("/api/stages/create", {
          method: "POST",
          body: JSON.stringify({
            name,
            short_label: shortLabel,
            template_stage_id: tplId,
            config: state.config,
          }),
        });
        if (res.config) state.config = res.config;
        closeNewStageModal();
        renderAll();
        showToast(t("toastStageCreated", { name }), "success", 6500, true);
      } catch (err) {
        showToast(err.message, "error");
      }
    });

    // Unified Rule Condition Builder Modal (strict per-stage editing; zero shared-default confusion)
    $("ruleModalClose").addEventListener("click", closeRuleModal);
    $("ruleModalCancel").addEventListener("click", closeRuleModal);
    $("ruleModalSave").addEventListener("click", async () => {
      const body = $("ruleModalBody");
      const activeSid = state.condBuilderActiveScope || getActiveRuleCondStageId();
      // Auto-commit any typed manual BaseType text before saving
      body.querySelectorAll("[data-cb-bt-manual]").forEach((inp) => {
        const idx = Number(inp.dataset.cbBtManual);
        const mv = (inp.value || "").trim();
        if (mv && state.condBuilderRows[idx] && state.condBuilderRows[idx].type === "BaseType") {
          if (!state.condBuilderRows[idx].values.includes(mv)) {
            state.condBuilderRows[idx].values.push(mv);
            if (activeSid) state.condBuilderDirtyStages.add(activeSid);
          }
          inp.value = "";
        }
      });

      const titleInput = body.querySelector("[data-unified-title]");
      const sectionSel = body.querySelector("[data-unified-section]");
      const sectionNewInput = body.querySelector("[data-unified-section-new]");
      const noteInput = body.querySelector("[data-unified-note]");
      const modeSel = body.querySelector("[data-unified-mode]");
      const chosenMode = (modeSel && modeSel.value) || "fixed_show";
      const ruleNote = noteInput ? noteInput.value.trim().slice(0, 300) : "";
      const existingRule = state.creatingNewRule
        ? null
        : (state.config.rules || []).find((r) => r.id === state.editingRuleId);

      let chosenSection = state.creatingNewRule
        ? "自定义规则"
        : (existingRule && existingRule.section) || "未分组";
      if (sectionSel) {
        if (sectionSel.value === "__new__") {
          const typed = sectionNewInput ? sectionNewInput.value.replace(/[\r\n]+/g, " ").trim().slice(0, 10) : "";
          if (typed) chosenSection = typed;
        } else if (sectionSel.value.trim()) {
          chosenSection = sectionSel.value.trim().slice(0, 10);
        }
      }

      const stageActs = existingRule && existingRule.stage_actions
        ? { ...buildAllStageActionsObj("Show"), ...existingRule.stage_actions }
        : buildAllStageActionsObj("Show");
      if (chosenMode === "stage_default") {
        getStageIds().forEach((sid) => {
          const cb = body.querySelector(`[data-unified-stage-chk="${sid}"]`);
          if (cb) stageActs[sid] = cb.checked ? "Show" : "Hide";
        });
      } else if (chosenMode === "fixed_hide") {
        Object.keys(stageActs).forEach((k) => { stageActs[k] = "Hide"; });
      } else if (chosenMode === "fixed_show") {
        Object.keys(stageActs).forEach((k) => { stageActs[k] = "Show"; });
      }

      const catalog = buildKnownBaseTypeCatalog();
      const catByEn = new Map(catalog.map((c) => [c.en, c]));
      const marketMap = buildMarketLookup();

      if (state.creatingNewRule) {
        const primaryRows = cleanConditionRowsList(state.condBuilderStageRows[activeSid] || state.condBuilderRows);
        const primaryBranches = splitRowsIntoOrBranches(primaryRows);
        const cleanedStageRows = {};
        const compiledStageConds = {};
        const primarySig = JSON.stringify(primaryRows);
        getStageIds().forEach((sid) => {
          if (!state.condBuilderDirtyStages.has(sid)) return;
          const sClean = cleanConditionRowsList(state.condBuilderStageRows[sid] || []);
          if (!sClean.length || JSON.stringify(sClean) === primarySig) return;
          cleanedStageRows[sid] = sClean;
          if (splitRowsIntoOrBranches(sClean).length === 1) {
            const sSum = summarizeConditionRowsToLegacy(sClean);
            if (sSum.summaryExtra.length) compiledStageConds[sid] = sSum.summaryExtra;
          }
        });
        const hasAnyBranch =
          primaryBranches.length > 0 ||
          Object.values(cleanedStageRows).some((sr) => splitRowsIntoOrBranches(sr).length > 0);
        if (!hasAnyBranch) {
          showToast(t("toastEmptyRuleGuard"), "warn", 5000, true);
          return;
        }
        const { allBts, allCls, summaryExtra, summaryExact, summaryRarities } = summarizeConditionRowsToLegacy(primaryRows);
        let ruleTitle = titleInput ? titleInput.value.replace(/[\r\n]+/g, " ").trim().slice(0, 150) : "";
        if (!ruleTitle) {
          const refBranches = primaryBranches.length
            ? primaryBranches
            : splitRowsIntoOrBranches(Object.values(cleanedStageRows)[0] || []);
          const firstBriefs = (refBranches[0] || []).slice(0, 3).map((r) => formatSingleCondRowBrief(r, marketMap, catByEn));
          ruleTitle = firstBriefs.join(" · ") + (refBranches.length > 1 ? (state.lang === "en" ? " (OR)" : " 等(或)") : "");
          if (!ruleTitle) ruleTitle = state.lang === "en" ? "Custom Rule" : "自定义规则";
        }
        const hasOr =
          primaryBranches.length > 1 ||
          Object.values(cleanedStageRows).some((sr) => splitRowsIntoOrBranches(sr).length > 1);
        const isMarketLinked = !hasOr && allBts.length > 0 && allBts.every((bt) => marketMap.has(bt));

        const newRuleObj = {
          id: `rule_custom_${Date.now()}`,
          is_custom: true,
          order: 0,
          section: chosenSection,
          title: ruleTitle,
          note: ruleNote,
          action: chosenMode === "fixed_hide" ? "Hide" : "Show",
          price_mode: chosenMode,
          is_market_linked: isMarketLinked,
          has_special_conditions: summaryExtra.length > 0 || hasOr || Object.keys(cleanedStageRows).length > 0,
          classes: allCls,
          base_types: allBts,
          base_type_exact: summaryExact,
          rarities: summaryRarities || [],
          extra_conditions: summaryExtra,
          condition_rows: primaryRows,
          stage_condition_rows: cleanedStageRows,
          stage_actions: stageActs,
          stage_conditions: compiledStageConds,
          ...THEME_PRESETS.gold,
          font_size: 42,
          sound_file: "",
          sound_volume: 0,
          disable_drop_sound: false,
        };
        relocateRuleToSection(newRuleObj, chosenSection, true);
        state.expandedGroups.rules.add(chosenSection);
        const secSel = $("ruleSectionFilter");
        if (secSel && secSel.value && secSel.value !== chosenSection) secSel.value = "";
        if ($("ruleSearch") && $("ruleSearch").value) $("ruleSearch").value = "";
        populateRuleFilters();
        populateBulkBarOptions();
        renderHeader();
      } else if (existingRule) {
        const dirtyIds = Array.from(state.condBuilderDirtyStages || []);
        for (let i = 0; i < dirtyIds.length; i++) {
          const sid = dirtyIds[i];
          const initRows = cleanConditionRowsList((state.condBuilderInitialStages && state.condBuilderInitialStages[sid]) || []);
          const nextRows = cleanConditionRowsList((state.condBuilderStageRows && state.condBuilderStageRows[sid]) || []);
          if (initRows.length > 0 && splitRowsIntoOrBranches(nextRows).length === 0) {
            showToast(t("toastEmptyRuleGuard"), "warn", 5000, true);
            return;
          }
        }
        let ruleTitle = titleInput ? titleInput.value.replace(/[\r\n]+/g, " ").trim().slice(0, 150) : "";
        if (!ruleTitle) ruleTitle = existingRule.title || existingRule.id;
        existingRule.title = ruleTitle;
        existingRule.note = ruleNote;
        existingRule.price_mode = chosenMode;
        existingRule.stage_actions = stageActs;
        const prevSec = String(existingRule.section || "未分组").trim() || "未分组";
        if (chosenSection && chosenSection !== prevSec) {
          relocateRuleToSection(existingRule, chosenSection, false);
          state.expandedGroups.rules.add(chosenSection);
          populateRuleFilters();
          populateBulkBarOptions();
        }

        if (dirtyIds.length > 0) {
          existingRule.stage_condition_rows = existingRule.stage_condition_rows || {};
          existingRule.stage_conditions = existingRule.stage_conditions || {};
          dirtyIds.forEach((sid) => {
            const sClean = cleanConditionRowsList((state.condBuilderStageRows && state.condBuilderStageRows[sid]) || []);
            const sBranches = splitRowsIntoOrBranches(sClean);
            if (!sBranches.length) return;
            existingRule.stage_condition_rows[sid] = sClean;
            if (sBranches.length === 1) {
              const sSum = summarizeConditionRowsToLegacy(sClean);
              if (sSum.summaryExtra.length) {
                existingRule.stage_conditions[sid] = sSum.summaryExtra;
              } else {
                delete existingRule.stage_conditions[sid];
              }
              if (sSum.summaryExtra.length > 0) existingRule.has_special_conditions = true;
            } else {
              delete existingRule.stage_conditions[sid];
              existingRule.has_special_conditions = true;
            }
          });
        }
      }
      renderRulesTable();
      applyReadOnlyLock();
      closeRuleModal();
      await saveConfigNow();
    });

    // Minimap Icon Visual Picker modal
    $("minimapModalClose").addEventListener("click", closeMinimapModal);
    $("minimapModalCancel").addEventListener("click", closeMinimapModal);
    $("minimapModal").addEventListener("click", (e) => {
      if (e.target === $("minimapModal")) closeMinimapModal();
    });
    $("minimapSizeGrid").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-mm-size]");
      if (!btn) return;
      const nextSize = btn.dataset.mmSize;
      state.minimapDraft.size = nextSize;
      if (nextSize !== "") {
        if (!state.minimapDraft.color) state.minimapDraft.color = "Yellow";
        if (!state.minimapDraft.shape) state.minimapDraft.shape = "Star";
      }
      renderMinimapModal();
    });
    $("minimapColorGrid").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-mm-color]");
      if (!btn) return;
      state.minimapDraft.color = btn.dataset.mmColor;
      if (state.minimapDraft.size === "") state.minimapDraft.size = "1";
      if (!state.minimapDraft.shape) state.minimapDraft.shape = "Star";
      renderMinimapModal();
    });
    $("minimapShapeGrid").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-mm-shape]");
      if (!btn) return;
      state.minimapDraft.shape = btn.dataset.mmShape;
      if (state.minimapDraft.size === "") state.minimapDraft.size = "1";
      if (!state.minimapDraft.color) state.minimapDraft.color = "Yellow";
      renderMinimapModal();
    });
    $("minimapModalSave").addEventListener("click", () => {
      const target = state.minimapTarget;
      if (!target) {
        closeMinimapModal();
        return;
      }
      const nextSize = state.minimapDraft.size === null || state.minimapDraft.size === undefined ? "" : String(state.minimapDraft.size);
      const nextColor = nextSize ? state.minimapDraft.color || "Yellow" : "";
      const nextShape = nextSize ? state.minimapDraft.shape || "Star" : "";
      if (target.kind === "rule") {
        const rule = (state.config.rules || []).find((r) => r.id === target.id);
        if (rule) {
          rule.minimap_size = nextSize;
          rule.minimap_color = nextColor;
          rule.minimap_shape = nextShape;
          scheduleAutoSave();
          renderRulesTable();
          applyReadOnlyLock();
        }
        closeMinimapModal();
      } else if (target.kind === "tier" || target.kind === "unique_tier") {
        const arr = target.kind === "unique_tier" ? getTiersArrayByKind("uniques") : getTiersArrayByKind("market");
        const tier = arr.find((tr) => tr.id === target.id);
        if (tier) {
          tier.minimap_size = nextSize;
          tier.minimap_color = nextColor;
          tier.minimap_shape = nextShape;
          scheduleAutoSave();
          renderTiers();
          renderMarketTable();
          renderTabletsTable();
          renderUniquesTable();
          applyReadOnlyLock();
        }
        closeMinimapModal();
      } else if (target.kind === "market_item") {
        state.config.item_overrides = state.config.item_overrides || {};
        const prev = { mode: "auto", ...(state.config.item_overrides[target.id] || {}) };
        prev.minimap_override = true;
        prev.minimap_size = nextSize;
        prev.minimap_color = nextColor;
        prev.minimap_shape = nextShape;
        state.config.item_overrides[target.id] = prev;
        scheduleAutoSave();
        renderMarketTable();
        applyReadOnlyLock();
        closeMinimapModal();
      } else if (target.kind === "bulk_market") {
        const selected = Array.from(state.selectedMarket);
        closeMinimapModal();
        if (!selected.length) return;
        const detail = `${t("lblIcon")} → ${formatMinimapSummaryText(nextSize, nextColor, nextShape)}`;
        openConfirmDialog(
          t("confirmBulkEditTitle"),
          t("confirmBulkEditBody", { n: selected.length, detail }),
          t("btnConfirm"),
          () => {
            state.config.item_overrides = state.config.item_overrides || {};
            selected.forEach((eng) => {
              const prev = { mode: "auto", ...(state.config.item_overrides[eng] || {}) };
              prev.minimap_override = true;
              prev.minimap_size = nextSize;
              prev.minimap_color = nextColor;
              prev.minimap_shape = nextShape;
              state.config.item_overrides[eng] = prev;
            });
            scheduleAutoSave();
            renderMarketTable();
            applyReadOnlyLock();
            showToast(t("toastBulkApplied", { n: selected.length }), "success");
          }
        );
      } else if (target.kind === "unique_item") {
        state.config.unique_overrides = state.config.unique_overrides || {};
        const prev = { mode: "auto", ...(state.config.unique_overrides[target.id] || {}) };
        prev.minimap_override = true;
        prev.minimap_size = nextSize;
        prev.minimap_color = nextColor;
        prev.minimap_shape = nextShape;
        state.config.unique_overrides[target.id] = prev;
        scheduleAutoSave();
        renderUniquesTable();
        applyReadOnlyLock();
        closeMinimapModal();
      } else if (target.kind === "bulk_uniques") {
        const selected = Array.from(state.selectedUniques);
        closeMinimapModal();
        if (!selected.length) return;
        const detail = `${t("lblIcon")} → ${formatMinimapSummaryText(nextSize, nextColor, nextShape)}`;
        openConfirmDialog(
          t("confirmBulkEditTitle"),
          t("confirmBulkEditBody", { n: selected.length, detail }),
          t("btnConfirm"),
          () => {
            state.config.unique_overrides = state.config.unique_overrides || {};
            selected.forEach((baseEn) => {
              const prev = { mode: "auto", ...(state.config.unique_overrides[baseEn] || {}) };
              prev.minimap_override = true;
              prev.minimap_size = nextSize;
              prev.minimap_color = nextColor;
              prev.minimap_shape = nextShape;
              state.config.unique_overrides[baseEn] = prev;
            });
            scheduleAutoSave();
            renderUniquesTable();
            applyReadOnlyLock();
            showToast(t("toastBulkApplied", { n: selected.length }), "success");
          }
        );
      } else if (target.kind === "bulk_rules") {
        const targets = getSelectedRules();
        closeMinimapModal();
        if (!targets.length) return;
        const detail = `${t("lblIcon")} → ${formatMinimapSummaryText(nextSize, nextColor, nextShape)}`;
        openConfirmDialog(
          t("confirmBulkEditTitle"),
          t("confirmBulkEditBody", { n: targets.length, detail }),
          t("btnConfirm"),
          () => {
            targets.forEach((r) => {
              r.minimap_size = nextSize;
              r.minimap_color = nextColor;
              r.minimap_shape = nextShape;
            });
            scheduleAutoSave();
            renderRulesTable();
            applyReadOnlyLock();
            showToast(t("toastBulkApplied", { n: targets.length }), "success");
          }
        );
      }
    });

    const btnResetInherit = $("minimapModalResetInherit");
    if (btnResetInherit) {
      btnResetInherit.addEventListener("click", () => {
        const target = state.minimapTarget;
        if (!target) {
          closeMinimapModal();
          return;
        }
        if (target.kind === "market_item") {
          state.config.item_overrides = state.config.item_overrides || {};
          const prev = state.config.item_overrides[target.id];
          if (prev) {
            delete prev.minimap_override;
            delete prev.minimap_size;
            delete prev.minimap_color;
            delete prev.minimap_shape;
            cleanupMarketOverride(target.id);
          }
          scheduleAutoSave();
          renderMarketTable();
          applyReadOnlyLock();
          closeMinimapModal();
        } else if (target.kind === "bulk_market") {
          const selected = Array.from(state.selectedMarket);
          closeMinimapModal();
          if (!selected.length) return;
          const detail = `${t("lblIcon")} → ${t("marketMinimapInheritedStatus")}`;
          openConfirmDialog(
            t("confirmBulkEditTitle"),
            t("confirmBulkEditBody", { n: selected.length, detail }),
            t("btnConfirm"),
            () => {
              state.config.item_overrides = state.config.item_overrides || {};
              selected.forEach((eng) => {
                const prev = state.config.item_overrides[eng];
                if (!prev) return;
                delete prev.minimap_override;
                delete prev.minimap_size;
                delete prev.minimap_color;
                delete prev.minimap_shape;
                cleanupMarketOverride(eng);
              });
              scheduleAutoSave();
              renderMarketTable();
              applyReadOnlyLock();
              showToast(t("toastBulkApplied", { n: selected.length }), "success");
            }
          );
        } else if (target.kind === "unique_item") {
          state.config.unique_overrides = state.config.unique_overrides || {};
          const prev = state.config.unique_overrides[target.id];
          if (prev) {
            delete prev.minimap_override;
            delete prev.minimap_size;
            delete prev.minimap_color;
            delete prev.minimap_shape;
            cleanupUniqueOverride(target.id);
          }
          scheduleAutoSave();
          renderUniquesTable();
          applyReadOnlyLock();
          closeMinimapModal();
        } else if (target.kind === "bulk_uniques") {
          const selected = Array.from(state.selectedUniques);
          closeMinimapModal();
          if (!selected.length) return;
          const detail = `${t("lblIcon")} → ${t("marketMinimapInheritedStatus")}`;
          openConfirmDialog(
            t("confirmBulkEditTitle"),
            t("confirmBulkEditBody", { n: selected.length, detail }),
            t("btnConfirm"),
            () => {
              state.config.unique_overrides = state.config.unique_overrides || {};
              selected.forEach((baseEn) => {
                const prev = state.config.unique_overrides[baseEn];
                if (!prev) return;
                delete prev.minimap_override;
                delete prev.minimap_size;
                delete prev.minimap_color;
                delete prev.minimap_shape;
                cleanupUniqueOverride(baseEn);
              });
              scheduleAutoSave();
              renderUniquesTable();
              applyReadOnlyLock();
              showToast(t("toastBulkApplied", { n: selected.length }), "success");
            }
          );
        }
      });
    }

    // Preview modal
    const closePreview = () => $("previewModal").classList.add("hidden");
    $("previewModalClose").addEventListener("click", closePreview);
    $("previewCloseBtn").addEventListener("click", closePreview);
    $("previewCopyBtn").addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText($("previewCode").textContent || "");
        showToast(t("toastCopied"), "success");
      } catch {
        showToast("Copy failed", "warn");
      }
    });

    // Version Changelog modal (clicking top-left version pill; accessible in read-only mode)
    const closeChangelog = () => {
      const m = $("changelogModal");
      if (m) m.classList.add("hidden");
    };
    const openChangelog = () => {
      renderChangelogModal();
      const m = $("changelogModal");
      if (m) m.classList.remove("hidden");
    };
    if ($("appVersionBadge")) $("appVersionBadge").addEventListener("click", openChangelog);
    if ($("changelogModalClose")) $("changelogModalClose").addEventListener("click", closeChangelog);
    if ($("changelogModalOk")) $("changelogModalOk").addEventListener("click", closeChangelog);
    if ($("changelogModal")) {
      $("changelogModal").addEventListener("click", (e) => {
        if (e.target === $("changelogModal")) closeChangelog();
      });
    }

    // Reusable Filter Priority modal (accessible across Market / Uniques / Rules / Tablets & in read-only mode)
    const closePriority = () => {
      const m = $("priorityModal");
      if (m) m.classList.add("hidden");
    };
    const openPriority = (ctx) => {
      state.priorityTab = ctx || "market";
      renderPriorityModal();
      const m = $("priorityModal");
      if (m) m.classList.remove("hidden");
    };
    document.querySelectorAll(".js-open-priority").forEach((btn) => {
      btn.addEventListener("click", () => openPriority(btn.dataset.priorityCtx || "market"));
    });
    if ($("priorityModalClose")) $("priorityModalClose").addEventListener("click", closePriority);
    if ($("priorityModalOk")) $("priorityModalOk").addEventListener("click", closePriority);
    if ($("priorityModal")) {
      $("priorityModal").addEventListener("click", (e) => {
        if (e.target === $("priorityModal")) closePriority();
      });
    }
    document.querySelectorAll("[data-priority-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.priorityTab = btn.dataset.priorityTab || "market";
        renderPriorityModal();
      });
    });

    // Plain-language User Guide modal (remains accessible even in read-only mode)
    const closeGuide = () => $("guideModal").classList.add("hidden");
    const openGuide = () => {
      renderGuideModal();
      $("guideModal").classList.remove("hidden");
    };
    const btnGuide = $("btnGuide");
    if (btnGuide) btnGuide.addEventListener("click", openGuide);
    $("guideModalClose").addEventListener("click", closeGuide);
    $("guideModalOk").addEventListener("click", closeGuide);
    $("guideModal").addEventListener("click", (e) => {
      if (e.target === $("guideModal")) closeGuide();
    });
    document.querySelectorAll("[data-guide-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.guideTab = btn.dataset.guideTab || "start";
        renderGuideModal();
      });
    });

    // Open-Source Declaration & LICENSE modal (remains accessible even in read-only mode)
    const closeLicense = () => $("licenseModal").classList.add("hidden");
    const openLicense = async () => {
      if (!state.licenseText && !state.serverStopped) {
        try {
          const res = await apiRequest("/api/license");
          state.licenseText = res.text || "";
        } catch (_) {}
      }
      $("licenseFullText").textContent = state.licenseText || "LICENSE file unavailable.";
      $("licenseModal").classList.remove("hidden");
    };
    const btnLicense = $("btnLicense");
    if (btnLicense) btnLicense.addEventListener("click", openLicense);
    $("licenseModalClose").addEventListener("click", closeLicense);
    $("licenseModalOk").addEventListener("click", closeLicense);
    $("licenseModal").addEventListener("click", (e) => {
      if (e.target === $("licenseModal")) closeLicense();
    });
    $("licenseCopyBtn").addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText($("licenseFullText").textContent || "");
        showToast(t("toastCopied"), "success");
      } catch {
        showToast("Copy failed", "warn");
      }
    });
  }

  function renderChangelogModal() {
    const entries = t("changelogEntries");
    const body = $("changelogModalBody");
    if (!body || !Array.isArray(entries)) return;
    const latestTag = escapeHtml(t("changelogCurrentBadge"));
    const cardsHtml = entries
      .map((entry, idx) => {
        const isLatest = idx === 0;
        const itemsHtml = (entry.items || []).map((li) => `<li>${li}</li>`).join("");
        return `
          <div class="changelog-card${isLatest ? " is-latest" : ""}">
            <div class="changelog-card-head">
              <div class="changelog-ver-group">
                <span class="changelog-ver-badge">v${escapeHtml(entry.version || "")}</span>
                ${isLatest ? `<span class="changelog-latest-tag">${latestTag}</span>` : ""}
                <span class="changelog-title">${escapeHtml(entry.title || "")}</span>
              </div>
              <span class="changelog-date">${escapeHtml(entry.date || "")}</span>
            </div>
            <ul class="changelog-items">${itemsHtml}</ul>
          </div>`;
      })
      .join("");
    body.innerHTML = `<div class="changelog-list">${cardsHtml}</div>`;
  }

  function renderPriorityModal() {
    const content = t("priorityContent");
    if (!content || typeof content !== "object") return;
    const ctx = state.priorityTab || "market";
    document.querySelectorAll("[data-priority-tab]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.priorityTab === ctx);
    });
    const curTag = escapeHtml(t("priorityCurrentPageTag"));
    const stepsHtml = (content.steps || [])
      .map((st, idx) => {
        const isActive = Array.isArray(st.ctx) && st.ctx.includes(ctx);
        return `
          <div class="priority-step${isActive ? " is-active-ctx" : ""}">
            <div class="priority-step-num">${idx + 1}</div>
            <div class="priority-step-main">
              <div class="priority-step-head">
                <span class="priority-step-title">${escapeHtml(st.title || "")}</span>
                ${isActive ? `<span class="priority-step-tag">${curTag}</span>` : ""}
              </div>
              <div class="priority-step-desc">${escapeHtml(st.desc || "")}</div>
            </div>
          </div>`;
      })
      .join("");
    const cf = (content.conflicts && content.conflicts[ctx]) || null;
    const conflictHtml = cf
      ? `
        <div class="priority-conflict-card">
          <div class="priority-conflict-title">${escapeHtml(cf.title || "")}</div>
          <ul class="priority-conflict-list">${(cf.items || []).map((li) => `<li>${li}</li>`).join("")}</ul>
        </div>`
      : "";
    const body = $("priorityModalBody");
    if (body) {
      body.innerHTML = `
        <div class="priority-rule-banner">${content.ruleBanner || ""}</div>
        <div class="priority-ladder">${stepsHtml}</div>
        ${conflictHtml}
      `;
    }
  }

  function renderGuideModal() {
    const content = t("guideContent");
    if (!content || typeof content !== "object") return;
    const sec = content[state.guideTab] || content.start;
    if (!sec) return;
    document.querySelectorAll("[data-guide-tab]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.guideTab === state.guideTab);
    });
    const cardsHtml = (sec.cards || [])
      .map((card) => {
        const bodyHtml = card.items
          ? `<ul class="guide-list">${card.items.map((li) => `<li>${li}</li>`).join("")}</ul>`
          : `<p>${card.text || ""}</p>`;
        return `
          <div class="guide-card">
            <div class="guide-card-title">
              <span class="guide-badge">${escapeHtml(card.badge || "")}</span>
              <span>${escapeHtml(card.title || "")}</span>
            </div>
            ${bodyHtml}
          </div>`;
      })
      .join("");
    $("guideModalBody").innerHTML = `
      <div class="guide-lead">${sec.lead || ""}</div>
      ${cardsHtml}
    `;
  }

  function renderUnifiedRuleEditor(rule, isNew, initialScope = "") {
    const body = $("ruleModalBody");
    const catalog = buildKnownBaseTypeCatalog();
    const marketMap = buildMarketLookup();
    const fullClasses = getFullClassCatalog();
    const configuredStages = getConfiguredStages();

    state.condExpandedChips = new Set();
    state.condCopyPopoverOpen = false;
    state.condBuilderStageRows = {};
    state.condBuilderInitialStages = {};
    state.condBuilderDirtyStages = new Set();

    const activeStageId =
      initialScope && configuredStages.some((s) => s.id === initialScope)
        ? initialScope
        : getActiveRuleCondStageId();

    configuredStages.forEach((st) => {
      const eff = isNew
        ? [createDefaultCondRow("BaseType", "AND")]
        : getEffectiveStageConditionRows(rule, st.id);
      state.condBuilderStageRows[st.id] = cloneConditionRows(eff);
      state.condBuilderInitialStages[st.id] = cloneConditionRows(eff);
    });

    state.condBuilderActiveScope = activeStageId;
    state.condBuilderRows = state.condBuilderStageRows[activeStageId] || [];

    const curMode = isNew ? "stage_default" : rule.price_mode || "stage_default";
    const curStageActs = rule.stage_actions || buildAllStageActionsObj("Show");
    const stageActDraft = {};
    configuredStages.forEach((st) => {
      stageActDraft[st.id] = (curStageActs[st.id] || "Show") === "Show" ? "Show" : "Hide";
    });

    const autoOptHtml =
      curMode === "auto"
        ? `<option value="auto" selected>${escapeHtml(t("modeAuto"))}</option>`
        : "";

    const typeLabels = t("condTypeLabels") || {};
    const quickAddItems = [
      { type: "ItemLevel", lbl: (t("condLabels") || {}).ItemLevel || "物等" },
      { type: "BaseType", lbl: state.lang === "en" ? "BaseType" : "底材" },
      { type: "Rarity", lbl: state.lang === "en" ? "Rarity" : "稀有度" },
      { type: "Quality", lbl: (t("condLabels") || {}).Quality || "品质" },
      { type: "StackSize", lbl: (t("condLabels") || {}).StackSize || "堆叠" },
      { type: "Corrupted", lbl: (t("condLabels") || {}).Corrupted || "腐化" },
    ];

    const orderedSections = getOrderedRuleSections();
    const curSecFilter = ($("ruleSectionFilter") && $("ruleSectionFilter").value) || "";
    const defaultSection = isNew
      ? curSecFilter || "自定义规则"
      : String(rule.section || "未分组").trim() || "未分组";
    const sectionChoices = orderedSections.includes(defaultSection)
      ? orderedSections
      : [defaultSection, ...orderedSections];

    body.innerHTML = `
      <div class="cond-meta-bar">
        <div class="custom-grid-3">
          <div class="ctrl">
            <label>${escapeHtml(t("lblCustomRuleName"))}</label>
            <textarea class="input rule-modal-textarea auto-grow-textarea" rows="2" maxlength="150" data-single-line-submit="1" data-unified-title="1" placeholder="${escapeHtml(t("phCustomRuleName"))}">${escapeHtml(
              isNew ? "" : rule.title || ""
            )}</textarea>
          </div>
          <div class="ctrl">
            <label>${escapeHtml(t("lblRuleSection"))}</label>
            <select class="select" data-unified-section="1">
              ${sectionChoices
                .map(
                  (sec) =>
                    `<option value="${escapeHtml(sec)}" ${sec === defaultSection ? "selected" : ""}>${escapeHtml(sec)}</option>`
                )
                .join("")}
              <option value="__new__">${escapeHtml(t("optNewRuleSection"))}</option>
            </select>
            <input class="input hidden" type="text" maxlength="10" style="margin-top:6px;" data-unified-section-new="1" placeholder="${escapeHtml(
              t("phInlineNewSection")
            )}" />
          </div>
          <div class="ctrl">
            <label>${escapeHtml(t("lblCustomMode"))}</label>
            <select class="select" data-unified-mode="1">
              <option value="stage_default" ${curMode === "stage_default" ? "selected" : ""}>${escapeHtml(t("modeStageDefault"))}</option>
              <option value="fixed_show" ${curMode === "fixed_show" ? "selected" : ""}>${escapeHtml(t("modeFixedShow"))}</option>
              <option value="fixed_hide" ${curMode === "fixed_hide" ? "selected" : ""}>${escapeHtml(t("modeFixedHide"))}</option>
              ${autoOptHtml}
            </select>
          </div>
        </div>
        <div class="ctrl">
          <label>${escapeHtml(t("lblRuleNote"))}</label>
          <textarea class="input rule-modal-textarea auto-grow-textarea" rows="2" maxlength="300" data-unified-note="1" placeholder="${escapeHtml(t("phRuleNote"))}">${escapeHtml(
            isNew ? "" : rule.note || ""
          )}</textarea>
        </div>
      </div>

      <div class="cond-stage-matrix">
        <div class="cond-stage-matrix-head">
          <div class="cond-stage-matrix-title">
            <strong>${escapeHtml(t("condStageCardTitle"))}</strong>
            <span class="cond-stage-matrix-hint">${escapeHtml(t("condStageCardHint"))}</span>
          </div>
          <div id="unifiedStagesQuickBtns" class="stage-checks-quick ${curMode === "stage_default" ? "" : "hidden"}">
            <button type="button" class="btn btn-sm" id="btnUnifiedStagesAllShow">${escapeHtml(t("btnStagesAllShow"))}</button>
            <button type="button" class="btn btn-sm" id="btnUnifiedStagesAllHide">${escapeHtml(t("btnStagesAllHide"))}</button>
          </div>
        </div>
        <div class="cond-stage-cards" id="condStageTabs" role="tablist"></div>
        <div class="cond-stage-status" id="condStageStatusBar"></div>
        <div class="cond-copy-panel hidden" id="condCopyPanel"></div>
      </div>

      <div class="cond-builder-head">
        <label style="margin:0;font-weight:600;color:var(--text-primary);font-size:12.5px;">${escapeHtml(t("condBuilderHeader"))}</label>
        <div style="display:flex;align-items:center;gap:8px;">
          <button class="btn btn-sm" type="button" data-sync-base-items="1" title="${escapeHtml(t("tipSyncBaseItems"))}">${escapeHtml(t("btnSyncInline"))}</button>
        </div>
      </div>

      <div class="cond-rows-list" id="condBuilderList"></div>

      <div class="cond-add-row-wrap">
        <button class="btn btn-sm btn-primary" type="button" id="btnAddCondRow" title="${escapeHtml(t("tipAddCondRow"))}">${escapeHtml(t("btnAddCondRow"))}</button>
        <div class="cond-quick-add-strip">
          <span class="cond-quick-add-lbl">${escapeHtml(t("condQuickAddLabel"))}</span>
          ${quickAddItems
            .map(
              (qa) =>
                `<button type="button" class="cond-quick-chip" data-cb-quick-add="${qa.type}" title="${escapeHtml(
                  typeLabels[qa.type] || qa.type
                )}">+ ${escapeHtml(qa.lbl)}</button>`
            )
            .join("")}
          <button type="button" class="cond-quick-chip is-or" data-cb-quick-add="__OR__">${escapeHtml(t("condQuickAddOr"))}</button>
        </div>
      </div>

      <div class="cond-preview-box" id="condBuilderPreview"></div>
    `;

    const modeSel = body.querySelector("[data-unified-mode]");
    const secSelModal = body.querySelector("[data-unified-section]");
    const secNewInpModal = body.querySelector("[data-unified-section-new]");
    if (secSelModal && secNewInpModal) {
      secSelModal.addEventListener("change", () => {
        const isCreate = secSelModal.value === "__new__";
        secNewInpModal.classList.toggle("hidden", !isCreate);
        if (isCreate) {
          setTimeout(() => secNewInpModal.focus(), 20);
        }
      });
    }

    const getModalCatMap = () => new Map(buildKnownBaseTypeCatalog().map((c) => [c.en, c]));

    const refreshScopeCardSummaries = () => {
      const tabsEl = $("condStageTabs");
      if (!tabsEl) return;
      const latestCatMap = getModalCatMap();
      configuredStages.forEach((st) => {
        const sumEl = tabsEl.querySelector(`[data-scope-summary="${st.id}"]`);
        if (!sumEl) return;
        const sRows = state.condBuilderStageRows[st.id] || [];
        sumEl.textContent = formatStageCardBrief(sRows, marketMap, latestCatMap);
        sumEl.classList.toggle("is-custom", state.condBuilderDirtyStages.has(st.id));
      });
    };

    const ensureScopeMutable = () => {
      const sc = state.condBuilderActiveScope;
      if (sc && !state.condBuilderDirtyStages.has(sc)) {
        state.condBuilderDirtyStages.add(sc);
        renderScopeTabs();
      }
    };

    const switchCondScope = (nextScope) => {
      if (!nextScope || !state.condBuilderStageRows[nextScope]) return;
      state.condCopyPopoverOpen = false;
      state.condBuilderActiveScope = nextScope;
      state.condBuilderRows = state.condBuilderStageRows[nextScope];
      if (!isNew) {
        const stObj = configuredStages.find((s) => s.id === nextScope);
        const stSuffix = stObj ? ` · ${getStageDisplayName(stObj)}` : "";
        const titleEl = $("ruleModalTitle");
        if (titleEl) titleEl.textContent = `${t("modalEditCondTitle")} · ${rule.title || rule.id}${stSuffix}`;
      }
      renderScopeTabs();
      renderRows();
    };

    const renderCopyPopover = () => {
      const panel = $("condCopyPanel");
      if (!panel) return;
      const sc = state.condBuilderActiveScope;
      if (!state.condCopyPopoverOpen || !sc || !state.condBuilderStageRows[sc]) {
        panel.classList.add("hidden");
        panel.innerHTML = "";
        return;
      }
      const srcObj = configuredStages.find((s) => s.id === sc);
      const srcName = srcObj ? getStageDisplayName(srcObj) : sc;
      const others = configuredStages.filter((s) => s.id !== sc);
      panel.classList.remove("hidden");
      panel.innerHTML = `
        <div class="cond-copy-head">
          <span>${escapeHtml(t("condCopyTitle", { stage: srcName }))}</span>
          <button type="button" class="btn btn-sm btn-ghost" id="btnCopySelectAll">${escapeHtml(t("btnCopySelectAllStages"))}</button>
        </div>
        <div class="cond-copy-checks">
          ${others
            .map(
              (st) =>
                `<label class="rarity-chk-item"><input type="checkbox" data-copy-target-stage="${escapeHtml(
                  st.id
                )}" /><span>${escapeHtml(getStageDisplayName(st))}</span></label>`
            )
            .join("")}
        </div>
        <div class="cond-copy-actions">
          <button type="button" class="btn btn-sm btn-primary" id="btnCopyStageConfirm">${escapeHtml(t("btnCopyStageConfirm"))}</button>
          <button type="button" class="btn btn-sm btn-ghost" id="btnCopyStageCancel">${escapeHtml(t("btnCancel"))}</button>
        </div>
      `;
    };

    const renderScopeTabs = () => {
      const tabsEl = $("condStageTabs");
      const statusEl = $("condStageStatusBar");
      if (!tabsEl || !statusEl) return;
      const curScope = state.condBuilderActiveScope;
      const mVal = (modeSel && modeSel.value) || curMode;
      const latestCatMap = getModalCatMap();

      const quickWrap = $("unifiedStagesQuickBtns");
      if (quickWrap) quickWrap.classList.toggle("hidden", mVal !== "stage_default");

      const stageCardsHtml = configuredStages
        .map((st) => {
          const isDirty = state.condBuilderDirtyStages.has(st.id);
          const isShown =
            mVal === "fixed_show" ? true : mVal === "fixed_hide" ? false : stageActDraft[st.id] === "Show";
          const isStageEditable = mVal === "stage_default";
          const switchText =
            mVal === "fixed_show"
              ? t("condStageLockedShow")
              : mVal === "fixed_hide"
              ? t("condStageLockedHide")
              : isShown
              ? t("condStageToggleShow")
              : t("condStageToggleHide");
          const sumText = formatStageCardBrief(state.condBuilderStageRows[st.id] || [], marketMap, latestCatMap);
          return `
            <div class="cond-scope-card ${curScope === st.id ? "active" : ""} ${isDirty ? "has-override" : ""} ${
            !isShown ? "is-hidden-stage" : ""
          }" data-cond-scope="${escapeHtml(st.id)}" role="tab" tabindex="0">
              <div class="cond-scope-card-top">
                <span class="cond-scope-name">${escapeHtml(getStageDisplayName(st))}${
            isDirty ? '<span class="cond-stage-dot" title="' + escapeHtml(t("condStageCardEdited")) + '"></span>' : ""
          }</span>
                <label class="stage-card-switch ${isShown ? "is-on" : "is-off"} ${isStageEditable ? "" : "is-locked"}" data-stop-scope="1" title="${escapeHtml(
            t("lblStageChecksExplain")
          )}">
                  <input type="checkbox" data-unified-stage-chk="${escapeHtml(st.id)}" ${isShown ? "checked" : ""} ${
            isStageEditable ? "" : "disabled"
          } />
                  <span>${escapeHtml(switchText)}</span>
                </label>
              </div>
              <div class="stage-card-summary ${isDirty ? "is-custom" : ""}" data-scope-summary="${escapeHtml(st.id)}">${escapeHtml(
            sumText
          )}</div>
            </div>`;
        })
        .join("");

      tabsEl.innerHTML = stageCardsHtml;

      const stObj = configuredStages.find((s) => s.id === curScope);
      const stName = stObj ? getStageDisplayName(stObj) : curScope;
      const isCurDirty = state.condBuilderDirtyStages.has(curScope);
      statusEl.classList.toggle("is-custom", isCurDirty);
      const statusText = isNew
        ? t("condStageNewHintFmt", { stage: stName })
        : isCurDirty
        ? t("condStageEditedHintFmt", { stage: stName })
        : t("condStageEditHintFmt", { stage: stName });
      const revertBtnHtml =
        !isNew && isCurDirty
          ? `<button type="button" class="btn btn-sm" id="btnRevertStageCond">${escapeHtml(t("btnRevertStageCond"))}</button>`
          : "";
      statusEl.innerHTML = `<span>${escapeHtml(statusText)}</span><div class="cond-status-actions">
        <button type="button" class="btn btn-sm" id="btnCopyStageCond">${escapeHtml(t("btnCopyStageCond"))}</button>
        ${revertBtnHtml}
      </div>`;
      renderCopyPopover();
    };

    const tabsWrap = $("condStageTabs");
    if (tabsWrap) {
      tabsWrap.addEventListener("click", (e) => {
        if (e.target.closest("[data-stop-scope]")) return;
        const card = e.target.closest("[data-cond-scope]");
        if (!card) return;
        switchCondScope(card.dataset.condScope);
      });
      tabsWrap.addEventListener("change", (e) => {
        const sid = e.target.dataset.unifiedStageChk;
        if (!sid) return;
        stageActDraft[sid] = e.target.checked ? "Show" : "Hide";
        const card = e.target.closest(".cond-scope-card");
        const sw = e.target.closest(".stage-card-switch");
        if (card) card.classList.toggle("is-hidden-stage", !e.target.checked);
        if (sw) {
          sw.classList.toggle("is-on", e.target.checked);
          sw.classList.toggle("is-off", !e.target.checked);
          const lblSpan = sw.querySelector("span");
          if (lblSpan) lblSpan.textContent = e.target.checked ? t("condStageToggleShow") : t("condStageToggleHide");
        }
        updatePreview();
      });
    }

    const statusWrap = $("condStageStatusBar");
    if (statusWrap) {
      statusWrap.addEventListener("click", (e) => {
        if (e.target.closest("#btnCopyStageCond")) {
          state.condCopyPopoverOpen = !state.condCopyPopoverOpen;
          renderCopyPopover();
          return;
        }
        if (e.target.closest("#btnRevertStageCond")) {
          const sc = state.condBuilderActiveScope;
          if (sc && state.condBuilderInitialStages[sc]) {
            state.condBuilderStageRows[sc] = cloneConditionRows(state.condBuilderInitialStages[sc]);
            state.condBuilderRows = state.condBuilderStageRows[sc];
            state.condBuilderDirtyStages.delete(sc);
            state.condCopyPopoverOpen = false;
            renderScopeTabs();
            renderRows();
          }
        }
      });
    }

    const copyPanelWrap = $("condCopyPanel");
    if (copyPanelWrap) {
      copyPanelWrap.addEventListener("click", (e) => {
        if (e.target.closest("#btnCopySelectAll")) {
          const boxes = Array.from(copyPanelWrap.querySelectorAll("[data-copy-target-stage]"));
          const allChecked = boxes.length > 0 && boxes.every((cb) => cb.checked);
          boxes.forEach((cb) => { cb.checked = !allChecked; });
          return;
        }
        if (e.target.closest("#btnCopyStageCancel")) {
          state.condCopyPopoverOpen = false;
          renderCopyPopover();
          return;
        }
        if (e.target.closest("#btnCopyStageConfirm")) {
          const sc = state.condBuilderActiveScope;
          const srcRows = state.condBuilderStageRows[sc];
          if (!srcRows) return;
          const targets = [];
          copyPanelWrap.querySelectorAll("[data-copy-target-stage]:checked").forEach((cb) => {
            targets.push(cb.dataset.copyTargetStage);
          });
          if (!targets.length) {
            state.condCopyPopoverOpen = false;
            renderCopyPopover();
            return;
          }
          targets.forEach((tid) => {
            state.condBuilderStageRows[tid] = cloneConditionRows(srcRows);
            state.condBuilderDirtyStages.add(tid);
          });
          state.condCopyPopoverOpen = false;
          renderScopeTabs();
          const srcObj = configuredStages.find((s) => s.id === sc);
          showToast(
            t("toastStageCondCopiedFmt", { src: srcObj ? getStageDisplayName(srcObj) : sc, n: targets.length }),
            "success"
          );
        }
      });
    }

    const describeCurrentModalAction = () => {
      const mVal = (modeSel && modeSel.value) || "stage_default";
      if (mVal === "fixed_show") return { text: t("condActionAllShow"), isHide: false };
      if (mVal === "fixed_hide") return { text: t("condActionAllHide"), isHide: true };
      const sc = state.condBuilderActiveScope;
      const isShown = stageActDraft[sc] === "Show";
      return {
        text: isShown ? t("actionShow") : t("actionHide"),
        isHide: !isShown,
      };
    };

    if (modeSel) {
      modeSel.addEventListener("change", () => {
        renderScopeTabs();
        updatePreview();
      });
    }
    const btnAllShow = $("btnUnifiedStagesAllShow");
    if (btnAllShow) {
      btnAllShow.addEventListener("click", () => {
        configuredStages.forEach((st) => { stageActDraft[st.id] = "Show"; });
        renderScopeTabs();
        updatePreview();
      });
    }
    const btnAllHide = $("btnUnifiedStagesAllHide");
    if (btnAllHide) {
      btnAllHide.addEventListener("click", () => {
        configuredStages.forEach((st) => { stageActDraft[st.id] = "Hide"; });
        renderScopeTabs();
        updatePreview();
      });
    }

    const updatePreview = () => {
      const box = $("condBuilderPreview");
      if (!box) return;
      const latestCatMap = getModalCatMap();
      const branches = splitRowsIntoOrBranches(state.condBuilderRows);
      const actInfo = describeCurrentModalAction();
      const actHtml = ` → <span class="cond-preview-action ${actInfo.isHide ? "is-hide" : ""}">${escapeHtml(actInfo.text)}</span>`;
      const curScope = state.condBuilderActiveScope;
      const scopeLabel = getStageDisplayName(configuredStages.find((s) => s.id === curScope)) || curScope;
      const scopePrefix = t("condScopePreviewTagFmt", { scope: scopeLabel });
      if (!branches.length) {
        box.innerHTML = `<strong>${escapeHtml(scopePrefix)}</strong><span style="color:var(--text-muted);">${escapeHtml(
          isNew ? t("condPreviewEmpty") : t("condGlobalUnconditionalHint")
        )}</span>${actHtml}`;
        refreshScopeCardSummaries();
        return;
      }
      const andWord = ` <strong>${escapeHtml(t("condLogicAnd"))}</strong> `;
      const orWord = ` <strong style="color:var(--gold);">${escapeHtml(t("condLogicOr"))}</strong> `;
      const branchStrs = branches.map((br) => {
        const inner = br.map((r) => escapeHtml(formatSingleCondRowBrief(r, marketMap, latestCatMap))).join(andWord);
        return branches.length > 1 ? `(${inner})` : inner;
      });
      const subHtml =
        branches.length > 1
          ? `<div class="cond-preview-sub">${escapeHtml(t("condPreviewBranchesFmt", { n: branches.length }))}</div>`
          : "";
      box.innerHTML = `<div><strong>${escapeHtml(t("condPreviewTitle") + scopePrefix)}</strong>${branchStrs.join(orWord)}${actHtml}</div>${subHtml}`;
      refreshScopeCardSummaries();
    };

    const buildTypeOptionsHtml = (selectedType) => {
      return COND_TYPE_ORDER.map(
        (tp) => `<option value="${tp}" ${tp === selectedType ? "selected" : ""}>${escapeHtml(typeLabels[tp] || tp)}</option>`
      ).join("");
    };

    const CHIP_COLLAPSE_LIMIT = 6;

    const buildValueEditorHtml = (row, idx, latestCatMap) => {
      const chipKey = `${state.condBuilderActiveScope}:${idx}`;
      const isChipsExpanded = state.condExpandedChips.has(chipKey);

      if (row.type === "BaseType") {
        const allVals = row.values || [];
        const needCollapse = allVals.length > CHIP_COLLAPSE_LIMIT && !isChipsExpanded;
        const shownVals = needCollapse ? allVals.slice(0, CHIP_COLLAPSE_LIMIT) : allVals;
        const chipsHtml = shownVals.length
          ? shownVals
              .map((bt) => {
                const info = latestCatMap.get(bt);
                const lbl = info && info.zh && info.zh !== bt ? `${info.zh} (${bt})` : bt;
                return `<span class="custom-bt-chip">${escapeHtml(lbl)}<button type="button" data-cb-rm-bt="${idx}" data-val="${escapeHtml(bt)}" title="${state.lang === "en" ? "Remove" : "移除"}">×</button></span>`;
              })
              .join("") +
            (allVals.length > CHIP_COLLAPSE_LIMIT
              ? `<button type="button" class="cond-chip-toggle" data-cb-toggle-chips="${idx}">${escapeHtml(
                  isChipsExpanded ? t("condChipsCollapse") : t("condChipsExpandFmt", { n: allVals.length })
                )}</button>`
              : "")
          : `<span class="custom-chip-empty">${escapeHtml(t("condNoBasePicked"))}</span>`;
        return `
          <div class="cond-val-inline" style="flex-wrap:nowrap;">
            <div class="item-combo-wrap" style="flex:1;min-width:0;">
              <input class="input" type="search" maxlength="80" autocomplete="off" data-cb-bt-search="${idx}" placeholder="${escapeHtml(t("condPickBasePh"))}" />
              <div class="item-combo-dropdown hidden" id="cbBtDropdown_${idx}"></div>
            </div>
            ${
              allVals.length > 0
                ? `<span class="cond-chips-count">${escapeHtml(t("condChipsCountFmt", { n: allVals.length }))}</span>`
                : ""
            }
          </div>
          <div class="custom-chip-list ${isChipsExpanded ? "is-expanded" : ""}">${chipsHtml}</div>
          <div class="cond-val-inline">
            <input class="input" style="flex:1;min-width:160px;height:26px;font-size:12px;" type="text" maxlength="100" data-cb-bt-manual="${idx}" placeholder="${escapeHtml(t("condManualBasePh"))}" />
            <button class="btn btn-sm" type="button" data-cb-bt-add-manual="${idx}">+</button>
            <label class="checkbox-label" style="font-size:11.5px;">
              <input type="checkbox" data-cb-bt-exact="${idx}" ${row.exact ? "checked" : ""} />
              <span>${escapeHtml(t("condExactLabel"))}</span>
            </label>
          </div>`;
      }

      if (row.type === "Class") {
        const clsOpts =
          `<option value="">${escapeHtml(t("condPickClassPh"))}</option>` +
          fullClasses
            .map((c) => {
              const filterVal = c.filter_en || c.en;
              const grpPrefix = c.grp ? `[${c.grp}] ` : "";
              const lbl = state.lang === "en" ? `${c.en} (${c.zh})` : `${grpPrefix}${c.zh} (${c.en})`;
              return `<option value="${escapeHtml(filterVal)}">${escapeHtml(lbl)}</option>`;
            })
            .join("");
        const allVals = row.values || [];
        const needCollapse = allVals.length > CHIP_COLLAPSE_LIMIT && !isChipsExpanded;
        const shownVals = needCollapse ? allVals.slice(0, CHIP_COLLAPSE_LIMIT) : allVals;
        const chipsHtml = shownVals.length
          ? shownVals
              .map((cl) => {
                const zh = POE2_CLASS_ZH_MAP.get(cl);
                const lbl = state.lang === "en" || !zh ? cl : `${zh} (${cl})`;
                return `<span class="custom-bt-chip">${escapeHtml(lbl)}<button type="button" data-cb-rm-cls="${idx}" data-val="${escapeHtml(cl)}" title="${state.lang === "en" ? "Remove" : "移除"}">×</button></span>`;
              })
              .join("") +
            (allVals.length > CHIP_COLLAPSE_LIMIT
              ? `<button type="button" class="cond-chip-toggle" data-cb-toggle-chips="${idx}">${escapeHtml(
                  isChipsExpanded ? t("condChipsCollapse") : t("condChipsExpandFmt", { n: allVals.length })
                )}</button>`
              : "")
          : `<span class="custom-chip-empty">${escapeHtml(t("condNoClassPicked"))}</span>`;
        return `
          <div class="cond-val-inline" style="flex-wrap:nowrap;">
            <select class="select" style="flex:1;min-width:0;" data-cb-cls-pick="${idx}">${clsOpts}</select>
            ${
              allVals.length > 0
                ? `<span class="cond-chips-count">${escapeHtml(t("condChipsCountFmt", { n: allVals.length }))}</span>`
                : ""
            }
          </div>
          <div class="custom-chip-list ${isChipsExpanded ? "is-expanded" : ""}">${chipsHtml}</div>`;
      }

      if (row.type === "Rarity") {
        const curVals = Array.isArray(row.values) ? row.values : [];
        return `<div class="rarity-checks">${RARITY_KEYS.map((rk) => {
          const checked = curVals.includes(rk);
          const lbl = state.lang === "en" ? RARITY_LABELS[rk].en : RARITY_LABELS[rk].zh;
          return `<label class="rarity-chk-item"><input type="checkbox" data-cb-rarity="${idx}" value="${rk}" ${checked ? "checked" : ""} /><span class="rarity-lbl-${rk}">${escapeHtml(lbl)}</span></label>`;
        }).join("")}</div>`;
      }

      if (BOOL_COND_KEYS.includes(row.type)) {
        const curBool = String(row.value).toLowerCase() === "false" ? "False" : "True";
        return `
          <div class="cond-val-inline">
            <select class="select" style="width:140px;" data-cb-bool="${idx}">
              <option value="True" ${curBool === "True" ? "selected" : ""}>${escapeHtml(t("condBoolTrue"))}</option>
              <option value="False" ${curBool === "False" ? "selected" : ""}>${escapeHtml(t("condBoolFalse"))}</option>
            </select>
          </div>`;
      }

      if (row.type === "HasExplicitMod") {
        const curOp = row.op || ">=";
        const selectedMods = parseModNamesString(row.mods);
        const modCatalog = state.explicitModsCatalog || [];
        const modOpts = [
          `<option value="">${escapeHtml(t("condPickModPh"))}</option>`,
          ...modCatalog.map((m) => {
            const lbl =
              state.lang === "en"
                ? `[${m.grp}] ${m.en} (${m.zh} · ${m.desc})`
                : `[${m.grp}] ${m.zh} · ${m.desc} (${m.en})`;
            return `<option value="${escapeHtml(m.en)}">${escapeHtml(lbl)}</option>`;
          }),
        ].join("");
        const needCollapse = selectedMods.length > CHIP_COLLAPSE_LIMIT && !isChipsExpanded;
        const shownMods = needCollapse ? selectedMods.slice(0, CHIP_COLLAPSE_LIMIT) : selectedMods;
        const chipsHtml = shownMods.length
          ? shownMods
              .map((en) => {
                const lbl = formatExplicitModChipLabel(en);
                return `<span class="custom-bt-chip" title="${escapeHtml(en)}">${escapeHtml(
                  lbl
                )}<button type="button" data-cb-rm-mod="${idx}" data-val="${escapeHtml(en)}" title="${
                  state.lang === "en" ? "Remove" : "移除"
                }">×</button></span>`;
              })
              .join("") +
            (selectedMods.length > CHIP_COLLAPSE_LIMIT
              ? `<button type="button" class="cond-chip-toggle" data-cb-toggle-chips="${idx}">${escapeHtml(
                  isChipsExpanded ? t("condChipsCollapse") : t("condChipsExpandFmt", { n: selectedMods.length })
                )}</button>`
              : "")
          : `<span class="custom-chip-empty">${escapeHtml(t("condNoModPicked"))}</span>`;
        return `
          <div class="cond-val-inline" style="flex-wrap:nowrap;">
            <select class="select" style="width:68px;flex-shrink:0;" data-cb-op="${idx}">
              ${NUMERIC_OPS.map((o) => `<option value="${o.val}" ${curOp === o.val ? "selected" : ""}>${o.label}</option>`).join("")}
            </select>
            <input class="input" style="width:66px;flex-shrink:0;text-align:center;" type="number" min="1" max="8" step="1" data-cb-mod-count="${idx}" placeholder="${escapeHtml(t("condModCountPh"))}" value="${escapeHtml(row.count ?? "")}" />
            <select class="select" style="flex:1;min-width:0;" data-cb-mod-pick="${idx}">${modOpts}</select>
            ${
              selectedMods.length > 0
                ? `<span class="cond-chips-count">${escapeHtml(t("condChipsCountFmt", { n: selectedMods.length }))}</span>`
                : ""
            }
          </div>
          <div class="custom-chip-list ${isChipsExpanded ? "is-expanded" : ""}">${chipsHtml}</div>
          <div class="cond-val-inline" style="flex-wrap:nowrap;">
            <input class="input" style="flex:1;min-width:0;" type="text" maxlength="100" data-cb-mod-manual="${idx}" placeholder="${escapeHtml(t("condManualModPh"))}" />
            <button type="button" class="btn btn-sm" data-cb-mod-add-manual="${idx}">+</button>
          </div>`;
      }

      if (row.type === "Raw") {
        return `<input class="input" type="text" maxlength="200" data-cb-raw="${idx}" placeholder="${escapeHtml(t("condRawPh"))}" value="${escapeHtml(row.value || "")}" />`;
      }

      const spec = NUMERIC_COND_SPECS[row.type] || { min: 0, max: 999999, defaultOp: ">=" };
      const curOp = row.op || spec.defaultOp || ">=";
      return `
        <div class="cond-val-inline">
          <select class="select" style="width:78px;" data-cb-op="${idx}">
            ${NUMERIC_OPS.map((o) => `<option value="${o.val}" ${curOp === o.val ? "selected" : ""}>${o.label}</option>`).join("")}
          </select>
          <input class="input" style="width:110px;text-align:center;" type="number" min="${spec.min}" max="${spec.max}" step="1" data-cb-num="${idx}" value="${escapeHtml(row.value ?? "")}" />
        </div>`;
    };

    const renderRows = () => {
      const listEl = $("condBuilderList");
      if (!listEl) return;
      const latestCatMap = getModalCatMap();
      const curScope = state.condBuilderActiveScope;
      const isStageDirty = !isNew && state.condBuilderDirtyStages.has(curScope);
      const initRows = isStageDirty ? state.condBuilderInitialStages[curScope] || [] : [];
      const initKeySet = isStageDirty ? new Set(initRows.map(canonicalCondRowKey)) : null;
      const initTypeSet = isStageDirty ? new Set(initRows.map((r) => r.type)) : null;

      listEl.innerHTML = state.condBuilderRows
        .map((row, idx) => {
          const isOr = idx > 0 && row.logic === "OR";
          const isRowDiff = isStageDirty && initKeySet && !initKeySet.has(canonicalCondRowKey(row));
          const diffBadgeHtml = isRowDiff
            ? `<span class="cond-row-diff-tag">${escapeHtml(
                initTypeSet && initTypeSet.has(row.type) ? t("condStageCardEdited") : t("condRowStageAddedBadge")
              )}</span>`
            : "";
          const dividerHtml = isOr ? `<div class="cond-or-divider">${escapeHtml(t("condOrDivider"))}</div>` : "";
          const logicHtml =
            idx === 0
              ? `<span class="cond-logic-badge">${escapeHtml(t("condLogicFirst"))} 1</span>`
              : `<div class="cond-logic-toggle">
                  <button type="button" class="cond-logic-btn ${!isOr ? "active-and" : ""}" data-cb-logic="${idx}" data-logic-val="AND">${escapeHtml(t("condLogicAnd"))}</button>
                  <button type="button" class="cond-logic-btn ${isOr ? "active-or" : ""}" data-cb-logic="${idx}" data-logic-val="OR">${escapeHtml(t("condLogicOr"))}</button>
                </div>`;
          return `
            ${dividerHtml}
            <div class="cond-row-card ${isOr ? "is-or-start" : ""} ${isRowDiff ? "is-stage-diff" : ""}" data-cb-row="${idx}">
              <div class="cond-logic-cell">${logicHtml}</div>
              <div class="cond-type-cell">
                <select class="select" data-cb-type="${idx}">${buildTypeOptionsHtml(row.type)}</select>
                ${diffBadgeHtml}
              </div>
              <div class="cond-val-cell">${buildValueEditorHtml(row, idx, latestCatMap)}</div>
              <button type="button" class="cond-row-del" data-cb-del="${idx}" title="${escapeHtml(t("btnDelete"))}">×</button>
            </div>`;
        })
        .join("");

      if (window.KaKaSelect) window.KaKaSelect.sync(listEl);
      updatePreview();
    };

    const renderBaseTypeCombo = (idx, searchInp) => {
      const dropdown = $(`cbBtDropdown_${idx}`);
      if (!dropdown || !searchInp) return;
      const row = state.condBuilderRows[idx];
      if (!row || row.type !== "BaseType") return;
      const latestCatalog = buildKnownBaseTypeCatalog();
      const latestUniques = (state.baseItemsCatalog && state.baseItemsCatalog.uniques) || [];
      const matchFn = window.KaKaSelect && window.KaKaSelect.matchScore;
      const q = (searchInp.value || "").trim();
      const scored = [];
      for (let i = 0; i < latestCatalog.length; i++) {
        const it = latestCatalog[i];
        if (!q) {
          scored.push({ it, isUnique: false, score: 100 + (it.lvl || 0) * 0.01 });
          if (scored.length >= 100) break;
          continue;
        }
        const sc = matchFn ? matchFn(it.zh, it.en, q) : `${it.zh} ${it.en}`.toLowerCase().includes(q.toLowerCase()) ? 70 : -1;
        if (sc > 0) scored.push({ it, isUnique: false, score: sc + (it.lvl || 0) * 0.001 });
      }
      if (q) {
        for (let i = 0; i < latestUniques.length; i++) {
          const u = latestUniques[i];
          const sc = matchFn
            ? Math.max(matchFn(u.u_zh, u.u_en || u.en, q), u.u_en ? matchFn(u.u_en, u.en, q) : -1)
            : `${u.u_zh} ${u.u_en || ""} ${u.zh} ${u.en}`.toLowerCase().includes(q.toLowerCase())
            ? 70
            : -1;
          if (sc > 0) scored.push({ it: u, isUnique: true, score: sc + 2.0 });
        }
      }
      scored.sort((a, b) => b.score - a.score);
      const top = scored.slice(0, 80);
      if (!top.length) {
        dropdown.innerHTML = `<div class="item-combo-empty">${escapeHtml(state.lang === "en" ? "No matching items" : "未找到匹配物品，可尝试简短关键词或手动输入")}</div>`;
      } else {
        dropdown.innerHTML = top
          .map(({ it, isUnique }) => {
            const picked = (row.values || []).includes(it.en);
            const lvlTag = it.lvl > 0 ? ` Lv${it.lvl}` : "";
            const metaTag = `${it.cls_zh || it.cls || ""}${lvlTag}`;
            if (isUnique) {
              const uTitle = it.u_en && it.u_en !== it.u_zh ? `${it.u_zh} (${it.u_en})` : it.u_zh;
              const baseHint = state.lang === "en" ? `Base: ${it.en}` : `底材：${it.zh} (${it.en})`;
              return `
                <div class="item-combo-opt ${picked ? "picked" : ""}" data-cb-pick-bt="${idx}" data-combo-en="${escapeHtml(it.en)}" data-combo-unique="1" data-combo-uname="${escapeHtml(it.u_zh)}" data-combo-bzh="${escapeHtml(it.zh || it.en)}">
                  <div class="item-combo-main">
                    <span class="item-combo-zh"><span class="unique-tag">${state.lang === "en" ? "Unique" : "传奇"}</span>${escapeHtml(uTitle)}</span>
                    <span class="item-combo-en">${escapeHtml(baseHint)}</span>
                  </div>
                  <span class="item-combo-meta">${escapeHtml(metaTag)}</span>
                </div>`;
            }
            return `
              <div class="item-combo-opt ${picked ? "picked" : ""}" data-cb-pick-bt="${idx}" data-combo-en="${escapeHtml(it.en)}">
                <div class="item-combo-main">
                  <span class="item-combo-zh">${escapeHtml(it.zh)}</span>
                  <span class="item-combo-en">${escapeHtml(it.en)}</span>
                </div>
                <span class="item-combo-meta">${escapeHtml(metaTag)}</span>
              </div>`;
          })
          .join("");
      }
      dropdown.classList.remove("hidden");
    };

    const listEl = $("condBuilderList");
    listEl.addEventListener("click", (e) => {
      const toggleChips = e.target.closest("[data-cb-toggle-chips]");
      if (toggleChips) {
        const idx = Number(toggleChips.dataset.cbToggleChips);
        const key = `${state.condBuilderActiveScope}:${idx}`;
        if (state.condExpandedChips.has(key)) state.condExpandedChips.delete(key);
        else state.condExpandedChips.add(key);
        renderRows();
        return;
      }
      const logicBtn = e.target.closest("[data-cb-logic]");
      if (logicBtn) {
        const idx = Number(logicBtn.dataset.cbLogic);
        if (state.condBuilderRows[idx]) {
          ensureScopeMutable();
          state.condBuilderRows[idx].logic = logicBtn.dataset.logicVal === "OR" ? "OR" : "AND";
          renderRows();
        }
        return;
      }
      const delBtn = e.target.closest("[data-cb-del]");
      if (delBtn) {
        const idx = Number(delBtn.dataset.cbDel);
        ensureScopeMutable();
        state.condBuilderRows.splice(idx, 1);
        if (state.condBuilderRows.length) state.condBuilderRows[0].logic = "AND";
        renderRows();
        return;
      }
      const rmBt = e.target.closest("[data-cb-rm-bt]");
      if (rmBt) {
        const idx = Number(rmBt.dataset.cbRmBt);
        const val = rmBt.dataset.val;
        if (state.condBuilderRows[idx]) {
          ensureScopeMutable();
          state.condBuilderRows[idx].values = (state.condBuilderRows[idx].values || []).filter((x) => x !== val);
          renderRows();
        }
        return;
      }
      const rmCls = e.target.closest("[data-cb-rm-cls]");
      if (rmCls) {
        const idx = Number(rmCls.dataset.cbRmCls);
        const val = rmCls.dataset.val;
        if (state.condBuilderRows[idx]) {
          ensureScopeMutable();
          state.condBuilderRows[idx].values = (state.condBuilderRows[idx].values || []).filter((x) => x !== val);
          renderRows();
        }
        return;
      }
      const rmMod = e.target.closest("[data-cb-rm-mod]");
      if (rmMod) {
        const idx = Number(rmMod.dataset.cbRmMod);
        const val = rmMod.dataset.val;
        if (state.condBuilderRows[idx]) {
          ensureScopeMutable();
          const next = parseModNamesString(state.condBuilderRows[idx].mods).filter((x) => x !== val);
          state.condBuilderRows[idx].mods = formatModNamesArrayToRaw(next);
          renderRows();
        }
        return;
      }
      const addModMan = e.target.closest("[data-cb-mod-add-manual]");
      if (addModMan) {
        const idx = Number(addModMan.dataset.cbModAddManual);
        const inp = listEl.querySelector(`[data-cb-mod-manual="${idx}"]`);
        const v = inp ? inp.value.trim().replaceAll('"', "") : "";
        if (v && state.condBuilderRows[idx]) {
          ensureScopeMutable();
          const cur = parseModNamesString(state.condBuilderRows[idx].mods);
          if (!cur.includes(v)) cur.push(v);
          state.condBuilderRows[idx].mods = formatModNamesArrayToRaw(cur);
          renderRows();
        }
        return;
      }
      const addMan = e.target.closest("[data-cb-bt-add-manual]");
      if (addMan) {
        const idx = Number(addMan.dataset.cbBtAddManual);
        const inp = listEl.querySelector(`[data-cb-bt-manual="${idx}"]`);
        const v = inp ? inp.value.trim() : "";
        if (v && state.condBuilderRows[idx]) {
          ensureScopeMutable();
          if (!state.condBuilderRows[idx].values.includes(v)) state.condBuilderRows[idx].values.push(v);
          renderRows();
        }
      }
    });

    listEl.addEventListener("mousedown", (e) => {
      const opt = e.target.closest("[data-cb-pick-bt]");
      if (!opt) return;
      e.preventDefault();
      const idx = Number(opt.dataset.cbPickBt);
      const row = state.condBuilderRows[idx];
      if (!row) return;
      ensureScopeMutable();
      const en = opt.dataset.comboEn;
      if (en && !row.values.includes(en)) row.values.push(en);
      if (opt.dataset.comboUnique === "1") {
        let brStart = idx;
        while (brStart > 0 && state.condBuilderRows[brStart].logic !== "OR") brStart--;
        let brEnd = idx + 1;
        while (brEnd < state.condBuilderRows.length && state.condBuilderRows[brEnd].logic !== "OR") brEnd++;
        const branchSlice = state.condBuilderRows.slice(brStart, brEnd);
        const rarRow = branchSlice.find((r) => r.type === "Rarity");
        if (rarRow) {
          if (!rarRow.values.includes("Unique")) rarRow.values.push("Unique");
        } else {
          state.condBuilderRows.splice(brEnd, 0, { logic: "AND", type: "Rarity", values: ["Unique"] });
        }
        const titleInp = body.querySelector("[data-unified-title]");
        if (titleInp && !titleInp.value.trim() && opt.dataset.comboUname) {
          titleInp.value = `${opt.dataset.comboUname} (${opt.dataset.comboBzh || en})`;
        }
      }
      renderRows();
    });

    listEl.addEventListener("focusin", (e) => {
      if (e.target.dataset.cbBtSearch !== undefined) {
        renderBaseTypeCombo(Number(e.target.dataset.cbBtSearch), e.target);
      }
    });

    listEl.addEventListener("focusout", (e) => {
      if (e.target.dataset.cbBtSearch !== undefined) {
        const dd = $(`cbBtDropdown_${e.target.dataset.cbBtSearch}`);
        if (dd) setTimeout(() => dd.classList.add("hidden"), 160);
      }
    });

    listEl.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && e.target.dataset.cbBtManual !== undefined) {
        e.preventDefault();
        const idx = Number(e.target.dataset.cbBtManual);
        const v = (e.target.value || "").trim();
        if (v && state.condBuilderRows[idx]) {
          ensureScopeMutable();
          if (!state.condBuilderRows[idx].values.includes(v)) state.condBuilderRows[idx].values.push(v);
          renderRows();
        }
        return;
      }
      if (e.key === "Enter" && e.target.dataset.cbModManual !== undefined) {
        e.preventDefault();
        const idx = Number(e.target.dataset.cbModManual);
        const v = (e.target.value || "").trim().replaceAll('"', "");
        if (v && state.condBuilderRows[idx]) {
          ensureScopeMutable();
          const cur = parseModNamesString(state.condBuilderRows[idx].mods);
          if (!cur.includes(v)) cur.push(v);
          state.condBuilderRows[idx].mods = formatModNamesArrayToRaw(cur);
          renderRows();
        }
      }
    });

    const syncLiveRowDiffHighlight = (idx) => {
      if (isNew) return;
      const sc = state.condBuilderActiveScope;
      const card = listEl.querySelector(`[data-cb-row="${idx}"]`);
      const row = state.condBuilderRows[idx];
      if (!card || !row) return;
      const initKeySet = new Set(((state.condBuilderInitialStages && state.condBuilderInitialStages[sc]) || []).map(canonicalCondRowKey));
      card.classList.toggle("is-stage-diff", !initKeySet.has(canonicalCondRowKey(row)));
    };

    listEl.addEventListener("input", (e) => {
      if (e.target.dataset.cbBtSearch !== undefined) {
        renderBaseTypeCombo(Number(e.target.dataset.cbBtSearch), e.target);
        return;
      }
      if (e.target.dataset.cbNum !== undefined) {
        const idx = Number(e.target.dataset.cbNum);
        if (state.condBuilderRows[idx]) {
          ensureScopeMutable();
          state.condBuilderRows[idx].value = e.target.value === "" ? "" : Number(e.target.value);
          syncLiveRowDiffHighlight(idx);
          updatePreview();
        }
        return;
      }
      if (e.target.dataset.cbModCount !== undefined) {
        const idx = Number(e.target.dataset.cbModCount);
        if (state.condBuilderRows[idx]) {
          ensureScopeMutable();
          state.condBuilderRows[idx].count = e.target.value === "" ? "" : Number(e.target.value);
          syncLiveRowDiffHighlight(idx);
          updatePreview();
        }
        return;
      }
      if (e.target.dataset.cbModNames !== undefined) {
        const idx = Number(e.target.dataset.cbModNames);
        if (state.condBuilderRows[idx]) {
          ensureScopeMutable();
          state.condBuilderRows[idx].mods = e.target.value;
          syncLiveRowDiffHighlight(idx);
          updatePreview();
        }
        return;
      }
      if (e.target.dataset.cbRaw !== undefined) {
        const idx = Number(e.target.dataset.cbRaw);
        if (state.condBuilderRows[idx]) {
          ensureScopeMutable();
          state.condBuilderRows[idx].value = e.target.value;
          syncLiveRowDiffHighlight(idx);
          updatePreview();
        }
      }
    });

    listEl.addEventListener("change", (e) => {
      if (e.target.dataset.cbType !== undefined) {
        const idx = Number(e.target.dataset.cbType);
        const prevLogic = idx === 0 ? "AND" : state.condBuilderRows[idx]?.logic || "AND";
        ensureScopeMutable();
        state.condBuilderRows[idx] = createDefaultCondRow(e.target.value, prevLogic);
        renderRows();
        return;
      }
      if (e.target.dataset.cbOp !== undefined) {
        const idx = Number(e.target.dataset.cbOp);
        if (state.condBuilderRows[idx]) {
          ensureScopeMutable();
          state.condBuilderRows[idx].op = e.target.value;
          syncLiveRowDiffHighlight(idx);
          updatePreview();
        }
        return;
      }
      if (e.target.dataset.cbBool !== undefined) {
        const idx = Number(e.target.dataset.cbBool);
        if (state.condBuilderRows[idx]) {
          ensureScopeMutable();
          state.condBuilderRows[idx].value = e.target.value;
          syncLiveRowDiffHighlight(idx);
          updatePreview();
        }
        return;
      }
      if (e.target.dataset.cbBtExact !== undefined) {
        const idx = Number(e.target.dataset.cbBtExact);
        if (state.condBuilderRows[idx]) {
          ensureScopeMutable();
          state.condBuilderRows[idx].exact = e.target.checked;
          syncLiveRowDiffHighlight(idx);
          updatePreview();
        }
        return;
      }
      if (e.target.dataset.cbClsPick !== undefined) {
        const idx = Number(e.target.dataset.cbClsPick);
        const v = e.target.value;
        if (v && state.condBuilderRows[idx]) {
          ensureScopeMutable();
          if (!state.condBuilderRows[idx].values.includes(v)) state.condBuilderRows[idx].values.push(v);
          renderRows();
        }
        return;
      }
      if (e.target.dataset.cbModPick !== undefined) {
        const idx = Number(e.target.dataset.cbModPick);
        const v = e.target.value;
        if (v && state.condBuilderRows[idx]) {
          ensureScopeMutable();
          const cur = parseModNamesString(state.condBuilderRows[idx].mods);
          if (!cur.includes(v)) cur.push(v);
          state.condBuilderRows[idx].mods = formatModNamesArrayToRaw(cur);
          renderRows();
        }
        return;
      }
      if (e.target.dataset.cbRarity !== undefined) {
        const idx = Number(e.target.dataset.cbRarity);
        if (state.condBuilderRows[idx]) {
          ensureScopeMutable();
          const checked = [];
          listEl.querySelectorAll(`[data-cb-rarity="${idx}"]`).forEach((cb) => {
            if (cb.checked) checked.push(cb.value);
          });
          state.condBuilderRows[idx].values = checked;
          syncLiveRowDiffHighlight(idx);
          updatePreview();
        }
      }
    });

    const btnAddRow = $("btnAddCondRow");
    if (btnAddRow) {
      btnAddRow.addEventListener("click", () => {
        ensureScopeMutable();
        const existingTypes = new Set(state.condBuilderRows.map((r) => r.type));
        const candidates = ["BaseType", "ItemLevel", "Rarity", "Quality", "StackSize", "Class", "Sockets", "Corrupted"];
        const nextType = candidates.find((c) => !existingTypes.has(c)) || "ItemLevel";
        state.condBuilderRows.push(createDefaultCondRow(nextType, "AND"));
        renderRows();
      });
    }

    body.querySelectorAll("[data-cb-quick-add]").forEach((btn) => {
      btn.addEventListener("click", () => {
        ensureScopeMutable();
        const kind = btn.dataset.cbQuickAdd;
        if (kind === "__OR__") {
          const logic = state.condBuilderRows.length > 0 ? "OR" : "AND";
          state.condBuilderRows.push(createDefaultCondRow("BaseType", logic));
        } else {
          state.condBuilderRows.push(createDefaultCondRow(kind, "AND"));
        }
        renderRows();
      });
    });

    const inlineSyncBtn = body.querySelector("[data-sync-base-items]");
    if (inlineSyncBtn && typeof window.__kakaSyncBaseItems === "function") {
      inlineSyncBtn.addEventListener("click", () => {
        window.__kakaSyncBaseItems(inlineSyncBtn, () => {
          renderRows();
        });
      });
    }

    renderScopeTabs();
    renderRows();
    if (window.KaKaSelect) window.KaKaSelect.sync(body);
  }

  function openNewCustomRuleModal() {
    state.creatingNewRule = true;
    state.editingRuleId = null;
    $("ruleModalTitle").textContent = t("modalNewRuleTitle");
    renderUnifiedRuleEditor({ title: "", classes: [], base_types: [], extra_conditions: [] }, true, getActiveRuleCondStageId());
    $("ruleModal").classList.remove("hidden");
  }

  function openRuleModal(ruleId, initialScope = "") {
    if (isEditLocked()) return;
    const rule = state.config.rules.find((r) => r.id === ruleId);
    if (!rule || isPinnedLastRule(rule)) return;
    state.creatingNewRule = false;
    state.editingRuleId = ruleId;
    const targetStageId = initialScope || getActiveRuleCondStageId();
    const stObj = getConfiguredStages().find((s) => s.id === targetStageId);
    const stSuffix = stObj ? ` · ${getStageDisplayName(stObj)}` : "";
    $("ruleModalTitle").textContent = `${t("modalEditCondTitle")} · ${rule.title || rule.id}${stSuffix}`;
    renderUnifiedRuleEditor(rule, false, targetStageId);
    $("ruleModal").classList.remove("hidden");
  }

  function closeRuleRowMenu() {
    state.menuRuleId = null;
    const menu = $("ruleRowMenu");
    if (menu) menu.classList.add("hidden");
  }

  function openRuleRowMenu(ruleId, anchorBtn) {
    if (state.serverStopped) return;
    const menu = $("ruleRowMenu");
    if (!menu) return;
    if (state.menuRuleId === ruleId && !menu.classList.contains("hidden")) {
      closeRuleRowMenu();
      return;
    }
    state.menuRuleId = ruleId;
    const isPinned = ruleId === "rule_0230";
    const moveItem = $("ruleMenuMove");
    const delItem = $("ruleMenuDelete");
    if (moveItem) moveItem.classList.toggle("hidden", isPinned);
    if (delItem) delItem.classList.toggle("hidden", isPinned);
    menu.classList.remove("hidden");
    const rect = anchorBtn.getBoundingClientRect();
    const mw = menu.offsetWidth || 120;
    const mh = menu.offsetHeight || 76;
    let left = Math.max(8, Math.min(rect.right - mw, window.innerWidth - mw - 8));
    let top = rect.bottom + 4;
    if (top + mh > window.innerHeight - 8) {
      top = Math.max(8, rect.top - mh - 4);
    }
    menu.style.left = `${left}px`;
    menu.style.top = `${top}px`;
  }

  function computeMoveRuleTarget() {
    const rid = state.moveRuleId;
    const rule = (state.config && state.config.rules ? state.config.rules : []).find((r) => r.id === rid);
    const visibleIds = state.visibleRuleIds || [];
    if (!rule || !visibleIds.length) return null;
    const curIdx0 = visibleIds.indexOf(rid);
    if (curIdx0 < 0) return null;
    const total = visibleIds.length;
    const raw = Number($("moveRuleInput").value);
    const val = Number.isFinite(raw) ? Math.trunc(raw) : 1;
    let target1;
    if (state.moveRuleMode === "up") {
      target1 = curIdx0 + 1 - Math.max(0, val);
    } else if (state.moveRuleMode === "down") {
      target1 = curIdx0 + 1 + Math.max(0, val);
    } else {
      target1 = val;
    }
    // Clamp strictly: < 1 defaults to 1, > max defaults to max
    if (target1 < 1) target1 = 1;
    if (target1 > total) target1 = total;
    return { rule, visibleIds, total, curIdx0, targetIdx0: target1 - 1 };
  }

  function updateMoveRulePreview() {
    document.querySelectorAll("[data-move-mode]").forEach((b) => {
      b.classList.toggle("active", b.dataset.moveMode === state.moveRuleMode);
    });
    const lblEl = $("moveRuleInputLabel");
    if (lblEl) {
      lblEl.textContent = state.moveRuleMode === "to" ? t("lblMoveTargetPos") : t("lblMoveStepCount");
    }
    const info = computeMoveRuleTarget();
    if (!info) return;
    $("moveRuleCurrentInfo").textContent = t("moveCurrentFmt", {
      name: info.rule.title || info.rule.id,
      cur: info.curIdx0 + 1,
      total: info.total,
    });
    $("moveRulePreview").textContent = t("movePreviewFmt", {
      cur: info.curIdx0 + 1,
      target: info.targetIdx0 + 1,
      total: info.total,
    });
  }

  function openMoveRuleModal(ruleId) {
    if (isEditLocked()) return;
    state.moveRuleId = ruleId;
    state.moveRuleMode = "to";
    const curIdx0 = (state.visibleRuleIds || []).indexOf(ruleId);
    $("moveRuleInput").value = String(curIdx0 >= 0 ? curIdx0 + 1 : 1);
    updateMoveRulePreview();
    $("moveRuleModal").classList.remove("hidden");
    setTimeout(() => {
      const inp = $("moveRuleInput");
      if (inp) {
        inp.focus();
        inp.select();
      }
    }, 30);
  }

  function closeMoveRuleModal() {
    state.moveRuleId = null;
    const modal = $("moveRuleModal");
    if (modal) modal.classList.add("hidden");
  }

  function openRuleSectionsModal() {
    if (isEditLocked()) return;
    state.mergingRuleSection = null;
    renderRuleSectionsModal();
    $("ruleSectionsModal").classList.remove("hidden");
  }

  function closeRuleSectionsModal() {
    state.mergingRuleSection = null;
    const modal = $("ruleSectionsModal");
    if (modal) modal.classList.add("hidden");
  }

  function renderRuleSectionsModal() {
    const listEl = $("ruleSectionsList");
    if (!listEl) return;
    const sections = getOrderedRuleSections();
    const rules = (state.config && state.config.rules) || [];
    const counts = new Map();
    rules.forEach((r) => {
      const s = String(r.section || "未分组").trim() || "未分组";
      counts.set(s, (counts.get(s) || 0) + 1);
    });

    if (!sections.length) {
      listEl.innerHTML = `<div style="padding:18px;text-align:center;color:var(--text-muted);">${escapeHtml(t("selectNoMatch"))}</div>`;
      return;
    }

    listEl.innerHTML = sections
      .map((sec, idx) => {
        const count = counts.get(sec) || 0;
        const countBadge = count === 0
          ? `<span class="rule-sec-count is-empty">${escapeHtml(t("ruleSecEmptyTag"))}</span>`
          : `<span class="rule-sec-count">${escapeHtml(t("ruleSecCountFmt", { n: count }))}</span>`;
        const otherSecs = sections.filter((s) => s !== sec);
        const showMergeBar = state.mergingRuleSection === sec && count > 0;
        const mergeBarHtml = showMergeBar
          ? `<div class="rule-sec-merge-bar">
              ${
                otherSecs.length
                  ? `<span>${escapeHtml(t("ruleSecMergeToLabel"))}</span>
                     <select class="select select-sm" data-sec-merge-target="${escapeHtml(sec)}">
                       ${otherSecs.map((o) => `<option value="${escapeHtml(o)}">${escapeHtml(o)}</option>`).join("")}
                     </select>
                     <button type="button" class="btn btn-sm btn-primary" data-sec-merge-confirm="${escapeHtml(sec)}">${escapeHtml(t("btnRuleSecMergeConfirm"))}</button>`
                  : ""
              }
              <button type="button" class="btn btn-sm btn-danger-text" data-sec-del-all="${escapeHtml(sec)}" data-sec-count="${count}">${escapeHtml(t("btnRuleSecDeleteWithRules"))}</button>
              <button type="button" class="btn btn-sm btn-ghost" data-sec-merge-cancel="1">${escapeHtml(t("btnCancel"))}</button>
            </div>`
          : "";
        return `
          <div class="rule-sec-row">
            <div class="rule-sec-row-main">
              <span class="rule-sec-rank">#${idx + 1}</span>
              <input class="input rule-sec-name-input" type="text" maxlength="10" data-sec-rename="${escapeHtml(sec)}" value="${escapeHtml(sec)}" />
              ${countBadge}
              <div class="rule-sec-ops">
                <button type="button" class="btn btn-sm" data-sec-move="${escapeHtml(sec)}" data-sec-dir="-1" title="${escapeHtml(t("ruleSecMoveUp"))}" ${idx === 0 ? "disabled" : ""}>▲</button>
                <button type="button" class="btn btn-sm" data-sec-move="${escapeHtml(sec)}" data-sec-dir="1" title="${escapeHtml(t("ruleSecMoveDown"))}" ${idx === sections.length - 1 ? "disabled" : ""}>▼</button>
                <button type="button" class="btn btn-sm btn-danger-text" data-sec-del="${escapeHtml(sec)}" data-sec-count="${count}" title="${escapeHtml(t("ruleSecMergeOrDel"))}">×</button>
              </div>
            </div>
            ${mergeBarHtml}
          </div>`;
      })
      .join("");
  }

  function closeRuleModal() {
    state.creatingNewRule = false;
    state.editingRuleId = null;
    state.condBuilderActiveScope = "";
    state.condBuilderStageRows = {};
    state.condBuilderInitialStages = {};
    state.condBuilderDirtyStages.clear();
    state.condBuilderRows = [];
    state.condExpandedChips.clear();
    state.condCopyPopoverOpen = false;
    state.customDraftBaseTypes = [];
    $("ruleModal").classList.add("hidden");
  }

  /* ---- New Custom Stage Modal ---- */
  function updateNewStageFilenamePreview() {
    const el = $("newStageFilenamePreview");
    if (!el) return;
    const rawName = ($("newStageNameInput").value || "").trim();
    const safeName = rawName.replace(/[<>:"/\\|?*\x00-\x1f]+/g, "_").replace(/^[.\s]+|[.\s]+$/g, "").slice(0, 32) || "自定义阶段";
    const nextOrder = getConfiguredStages().length + 1;
    el.textContent = t("newStageFilePreviewFmt", { filename: `卡卡过滤[${nextOrder}].${safeName}.filter` });
  }

  function openNewStageModal(presetTemplateId = "") {
    if (isEditLocked()) return;
    const stagesArr = getConfiguredStages();
    const maxStages = (state.dropdowns && state.dropdowns.max_stages) || 10;
    if (stagesArr.length >= maxStages) {
      showToast(t("tipAddStageFull"), "warn", 5000, true);
      return;
    }
    $("newStageNameInput").value = "";
    $("newStageShortInput").value = "";
    const tplSel = $("newStageTemplateSelect");
    tplSel.innerHTML = stagesArr
      .map((s) => `<option value="${escapeHtml(s.id)}">${escapeHtml(`${s.order}. ${getStageDisplayName(s)} (${s.filename})`)}</option>`)
      .join("");
    const defTpl =
      (presetTemplateId && stagesArr.find((s) => s.id === presetTemplateId)) ||
      stagesArr.find((s) => s.id === "mf") ||
      stagesArr[stagesArr.length - 1];
    if (defTpl) {
      tplSel.value = defTpl.id;
    }
    updateNewStageFilenamePreview();
    $("newStageModal").classList.remove("hidden");
    if (window.KaKaSelect) window.KaKaSelect.sync($("newStageModal"));
    setTimeout(() => $("newStageNameInput").focus(), 30);
  }

  function closeNewStageModal() {
    const modal = $("newStageModal");
    if (modal) modal.classList.add("hidden");
  }

  /* ---- Update Prices & Generate Confirmation Modal ---- */
  function openUpdateConfirmModal() {
    if (isEditLocked()) return;
    syncReplaceSoundsUI();
    $("updateConfirmModal").classList.remove("hidden");
  }

  function closeUpdateConfirmModal() {
    const modal = $("updateConfirmModal");
    if (modal) modal.classList.add("hidden");
  }

  async function executeUpdatePricesAndGenerate() {
    if (isEditLocked()) return;
    flushActiveInputBeforeAction();
    closeEditingModals();
    state.updating = true;
    if (window.KaKaInteractionLock) {
      window.KaKaInteractionLock.acquire("updating", { message: t("updatingLockBannerText") });
    }
    updateCooldownButton();
    try {
      const replaceSounds = Boolean(state.config && state.config.replace_sounds_on_update);
      const res = await apiRequest("/api/update-prices", {
        method: "POST",
        body: JSON.stringify({ config: state.config, replace_sounds: replaceSounds }),
      });
      state.prices = res.prices;
      if (res.config) state.config = res.config;
      state.rateLimit = res.rate_limit || { allowed: false, remaining_seconds: 5 };
      if (res.resolved_output_dir) state.resolvedOutputDir = res.resolved_output_dir;
      if (state.prices && state.prices.available_units) {
        state.dropdowns.available_price_units = state.prices.available_units;
      }
      const intlH = (state.prices && state.prices.source_health && state.prices.source_health.intl_fallback) || {};
      if (intlH.available_leagues && intlH.available_leagues.length) {
        state.dropdowns.available_leagues = intlH.available_leagues;
      }
      renderAll();
      let updMsg = t("toastUpdated", { items: state.prices.item_count || 0, n: res.generation.files.length });
      const sfx = (res.generation && res.generation.sound_sync) || {};
      const addedSfx = Number(sfx.added || 0);
      const replacedSfx = Number(sfx.replaced || 0);
      if (replacedSfx > 0) {
        updMsg += t("toastSoundSyncReplaced", { added: addedSfx, replaced: replacedSfx });
      } else if (addedSfx > 0) {
        updMsg += t("toastSoundSyncAdded", { added: addedSfx });
      }
      showToast(updMsg, "success", 8500, true);
    } catch (err) {
      if (err.status === 429 && err.data) {
        state.rateLimit = err.data.rate_limit || { allowed: false, remaining_seconds: err.data.remaining_seconds || 5 };
        showToast(t("toastRateLimit", { s: Math.ceil(state.rateLimit.remaining_seconds || 1) }), "warn");
      } else {
        showToast(err.message, "error");
      }
    } finally {
      state.updating = false;
      if (window.KaKaInteractionLock) {
        window.KaKaInteractionLock.release("updating");
      }
      updateCooldownButton();
      applyReadOnlyLock();
    }
  }

  /* ---- Minimap Icon Visual Picker Modal ---- */
  function openMinimapModal(target) {
    if (isEditLocked() || !target) return;
    state.minimapTarget = target;
    let titleSuffix = "";
    if (target.kind === "rule") {
      const rule = (state.config.rules || []).find((r) => r.id === target.id);
      if (!rule) return;
      titleSuffix = rule.title || rule.id;
      const sz = rule.minimap_size === null || rule.minimap_size === undefined ? "" : String(rule.minimap_size);
      state.minimapDraft = {
        size: sz,
        color: rule.minimap_color || (sz ? "Yellow" : ""),
        shape: rule.minimap_shape || (sz ? "Star" : ""),
      };
    } else if (target.kind === "tier" || target.kind === "unique_tier") {
      const arr = target.kind === "unique_tier" ? getTiersArrayByKind("uniques") : getTiersArrayByKind("market");
      const tier = arr.find((tr) => tr.id === target.id);
      if (!tier) return;
      titleSuffix = state.lang === "en" ? tier.name_en || tier.name_zh : tier.name_zh || tier.name_en;
      const sz = tier.minimap_size === null || tier.minimap_size === undefined ? "" : String(tier.minimap_size);
      state.minimapDraft = {
        size: sz,
        color: tier.minimap_color || (sz ? "Yellow" : ""),
        shape: tier.minimap_shape || (sz ? "Star" : ""),
      };
    } else if (target.kind === "market_item") {
      const item = ((state.prices && state.prices.items) || []).find((x) => x.engname === target.id);
      const ov = (state.config.item_overrides || {})[target.id] || {};
      const effTier = item ? resolveEffectiveMarketTier(item, ov, getSortedTiers()) : null;
      const mm = resolveMarketEffectiveMinimap(effTier, ov, target.id);
      titleSuffix = item ? (state.lang === "en" ? item.engname : item.item_name) : target.id;
      state.minimapDraft = {
        size: mm.size,
        color: mm.color || (mm.size ? "Yellow" : ""),
        shape: mm.shape || (mm.size ? "Star" : ""),
      };
    } else if (target.kind === "bulk_market") {
      titleSuffix = t("bulkSelectedFmt", { n: state.selectedMarket.size });
      state.minimapDraft = { size: "1", color: "Yellow", shape: "Star" };
    } else if (target.kind === "unique_item") {
      const entry = getUniqueItemsList().find((x) => x.base_en === target.id);
      const ov = (state.config.unique_overrides || {})[target.id] || {};
      const sortedTiers = getSortedUniqueTiers();
      const tierById = new Map(sortedTiers.map((tr) => [tr.id, tr]));
      const tierRank = new Map(sortedTiers.map((tr, i) => [tr.id, i]));
      const effTier = entry ? resolveUniqueEffectiveTier(entry, ov, sortedTiers, tierById, tierRank) : null;
      const mm = resolveMarketEffectiveMinimap(effTier, ov, "");
      titleSuffix = entry
        ? state.lang === "en"
          ? entry.top_unique_en || entry.base_en
          : entry.top_unique_zh || entry.base_zh || entry.base_en
        : target.id;
      state.minimapDraft = {
        size: mm.size,
        color: mm.color || (mm.size ? "Yellow" : ""),
        shape: mm.shape || (mm.size ? "Star" : ""),
      };
    } else if (target.kind === "bulk_uniques") {
      titleSuffix = t("bulkSelectedFmt", { n: state.selectedUniques.size });
      state.minimapDraft = { size: "1", color: "Yellow", shape: "Star" };
    } else if (target.kind === "bulk_rules") {
      titleSuffix = t("bulkSelectedFmt", { n: state.selectedRules.size });
      state.minimapDraft = { size: "1", color: "Yellow", shape: "Star" };
    }
    const inheritBtn = $("minimapModalResetInherit");
    if (inheritBtn) {
      inheritBtn.classList.toggle(
        "hidden",
        target.kind !== "market_item" &&
          target.kind !== "bulk_market" &&
          target.kind !== "unique_item" &&
          target.kind !== "bulk_uniques"
      );
    }
    $("minimapModalTitle").textContent = titleSuffix ? `${t("modalMinimapTitle")} · ${titleSuffix}` : t("modalMinimapTitle");
    renderMinimapModal();
    $("minimapModal").classList.remove("hidden");
  }

  function renderMinimapModal() {
    const draft = state.minimapDraft || { size: "", color: "", shape: "" };
    const dd = state.dropdowns || { minimap_colors: Object.keys(POE_COLOR_HEX), minimap_shapes: [] };
    const colors = (dd.minimap_colors || []).filter(Boolean);
    const shapes = (dd.minimap_shapes || []).filter(Boolean);
    const activeSize = draft.size === null || draft.size === undefined ? "" : String(draft.size);
    const activeColor = draft.color || "Yellow";
    const activeShape = draft.shape || "Star";
    const hasIcon = activeSize !== "";

    const previewPx = activeSize === "0" ? 42 : activeSize === "1" ? 32 : activeSize === "2" ? 23 : 30;
    $("minimapPreviewCanvas").innerHTML = renderMinimapIconSvg(activeShape, activeColor, activeSize, previewPx);
    $("minimapPreviewLabel").textContent = formatMinimapSummaryText(activeSize, activeColor, activeShape);
    $("minimapPreviewCode").textContent = hasIcon ? `MinimapIcon ${activeSize} ${activeColor} ${activeShape}` : "# MinimapIcon (Off)";

    $("minimapColorSection").classList.toggle("is-disabled", !hasIcon);
    $("minimapShapeSection").classList.toggle("is-disabled", !hasIcon);

    $("minimapSizeGrid").innerHTML = ["", "0", "1", "2"]
      .map((sz) => {
        const isAct = activeSize === sz;
        return `<button type="button" class="minimap-opt-btn ${isAct ? "active" : ""}" data-mm-size="${sz}">${escapeHtml(
          formatMinimapSizeLabel(sz)
        )}</button>`;
      })
      .join("");

    $("minimapColorGrid").innerHTML = colors
      .map((c) => {
        const isAct = hasIcon && activeColor === c;
        const hex = POE_COLOR_HEX[c] || "#ffffff";
        return `<button type="button" class="minimap-opt-btn ${isAct ? "active" : ""}" data-mm-color="${escapeHtml(c)}">
          <span class="minimap-color-dot" style="background:${hex};"></span>
          <span>${escapeHtml(formatMinimapColorLabel(c))}</span>
        </button>`;
      })
      .join("");

    $("minimapShapeGrid").innerHTML = shapes
      .map((sh) => {
        const isAct = hasIcon && activeShape === sh;
        return `<button type="button" class="minimap-shape-btn ${isAct ? "active" : ""}" data-mm-shape="${escapeHtml(sh)}">
          ${renderMinimapIconSvg(sh, activeColor, "0", 22)}
          <span>${escapeHtml(formatMinimapShapeLabel(sh))}</span>
        </button>`;
      })
      .join("");
  }

  function closeMinimapModal() {
    state.minimapTarget = null;
    const modal = $("minimapModal");
    if (modal) modal.classList.add("hidden");
  }

  /* ---- GitHub Release Auto-Updater & Archive Downloader ---- */
  function getAppUpdateConfig() {
    if (!state.config) {
      return { auto_check_on_startup: true, download_dir: "auto", ignored_version: "" };
    }
    if (!state.config.app_update || typeof state.config.app_update !== "object") {
      state.config.app_update = { auto_check_on_startup: true, download_dir: "auto", ignored_version: "" };
    }
    return state.config.app_update;
  }

  function formatByteSize(bytes) {
    const n = Number(bytes || 0);
    if (!Number.isFinite(n) || n <= 0) return "0 B";
    if (n < 1024) return `${n} B`;
    if (n < 1024 * 1024) return `${(n / 1024).toFixed(1)} KB`;
    if (n < 1024 * 1024 * 1024) return `${(n / (1024 * 1024)).toFixed(2)} MB`;
    return `${(n / (1024 * 1024 * 1024)).toFixed(2)} GB`;
  }

  function getEffectiveResolvedUpdateDir() {
    const raw = String(getAppUpdateConfig().download_dir || "auto").trim() || "auto";
    const matched = (state.updateDownloadPresets || []).find((p) => p.path === raw);
    if (matched && matched.resolved) return matched.resolved;
    if (raw.toLowerCase() === "auto") return state.resolvedUpdateDir || "-";
    return raw;
  }

  function buildUpdatePresetsHtml() {
    return (state.updateDownloadPresets || [])
      .map(
        (p) =>
          `<button class="btn btn-sm" type="button" data-update-dir-preset="${escapeHtml(p.path)}" title="${escapeHtml(
            p.resolved || p.path
          )}">${escapeHtml(state.lang === "en" ? p.label_en : p.label_zh)}</button>`
      )
      .join("");
  }

  function buildUpdateStatusRowHtml(release) {
    const curVer = state.appVersion || "0.4.1";
    const parts = [`<span>${escapeHtml(t("updateStatusCurrentFmt", { ver: curVer }))}</span>`];
    if (state.checkingAppUpdate) {
      parts.push(`<span class="update-badge">${escapeHtml(t("updateStatusChecking"))}</span>`);
    } else if (!release) {
      parts.push(`<span class="update-badge">${escapeHtml(t("updateStatusNotChecked"))}</span>`);
    } else if (!release.ok) {
      parts.push(
        `<span class="update-badge is-err">${escapeHtml(t("updateStatusErrorFmt", { err: release.error || "" }))}</span>`
      );
    } else if (release.no_release_yet) {
      parts.push(`<span class="update-badge">${escapeHtml(t("updateStatusNoRelease"))}</span>`);
    } else if (release.has_update) {
      parts.push(
        `<span class="update-badge is-new">${escapeHtml(t("updateStatusNewFmt", { ver: release.latest_version }))}</span>`
      );
    } else {
      parts.push(
        `<span class="update-badge is-latest">${escapeHtml(
          t("updateStatusLatestFmt", { ver: release.latest_version || curVer })
        )}</span>`
      );
    }
    if (release && release.checked_at_iso) {
      parts.push(
        `<span class="count-label" style="margin-left:auto;">${escapeHtml(
          t("updateStatusCheckedAtFmt", { time: release.checked_at_iso })
        )}</span>`
      );
    }
    return parts.join("");
  }

  function renderAppUpdateUI() {
    const updCfg = getAppUpdateConfig();
    const rel = state.appUpdate ? state.appUpdate.release : null;
    const dl = (state.appUpdate && state.appUpdate.download) || { status: "idle" };
    const curVer = state.appVersion || "0.4.1";
    const hasNew = Boolean(rel && rel.ok && rel.has_update && rel.latest_version);

    const verTextEl = $("appVersionText") || $("appVersionBadge");
    if (verTextEl) {
      verTextEl.textContent = `v${curVer}`;
    }
    if ($("linkGithubReleases") && state.githubReleasesUrl) {
      $("linkGithubReleases").href = (rel && rel.html_url) || state.githubReleasesUrl;
    }

    // Top-left green clickable new-version text next to version pill
    const brandHint = $("brandUpdateHint");
    if (brandHint) {
      brandHint.classList.toggle("hidden", !hasNew);
      if (hasNew) {
        brandHint.textContent = t("topUpdateBadgeFmt", { ver: rel.latest_version });
      }
    }

    // Settings card controls
    if ($("btnCheckAppUpdate")) {
      $("btnCheckAppUpdate").disabled = Boolean(state.serverStopped || state.checkingAppUpdate);
      $("btnCheckAppUpdate").textContent = state.checkingAppUpdate ? t("btnCheckingAppUpdate") : t("btnCheckAppUpdate");
    }
    if ($("btnPickUpdateDir")) {
      $("btnPickUpdateDir").disabled = Boolean(state.serverStopped || state.pickingUpdateDir);
    }
    if ($("settingsUpdateStatusBar")) {
      $("settingsUpdateStatusBar").innerHTML = buildUpdateStatusRowHtml(rel);
    }
    if ($("chkAutoCheckUpdate")) {
      $("chkAutoCheckUpdate").checked = updCfg.auto_check_on_startup !== false;
    }
    if ($("updateDownloadDirInput") && document.activeElement !== $("updateDownloadDirInput")) {
      $("updateDownloadDirInput").value = formatAutoPathForInput(updCfg.download_dir);
    }
    if ($("resolvedUpdateDirHint")) {
      $("resolvedUpdateDirHint").textContent = t("resolvedUpdateDirFmt", {
        path: getEffectiveResolvedUpdateDir(),
      });
    }
    if ($("updateDirPresets")) {
      $("updateDirPresets").innerHTML = buildUpdatePresetsHtml();
    }

    // Download latest version button & progress bar: ONLY visible when a newer release is found (or download active/done/error)
    const dlArea = $("settingsUpdateDownloadArea");
    if (dlArea) {
      const dlStatus = dl.status || "idle";
      const showArea = Boolean(hasNew || dlStatus !== "idle");
      dlArea.classList.toggle("hidden", !showArea);
      if (showArea) {
        const dlBtn = $("btnSettingsDownloadUpdate");
        const openBtn = $("btnSettingsOpenDownloaded");
        const metaEl = $("settingsUpdateLatestMeta");
        const isBusy = dlStatus === "downloading";
        const rec = rel && rel.recommended_asset;
        if (dlBtn) {
          dlBtn.disabled = Boolean(state.serverStopped || isBusy || !rec || !rec.download_url);
          dlBtn.textContent = isBusy
            ? t("btnDownloadingUpdateZip")
            : hasNew
            ? t("btnDownloadLatestVersionFmt", { ver: rel.latest_version })
            : t("btnDownloadLatestVersion");
        }
        if (openBtn) {
          openBtn.classList.toggle("hidden", dlStatus !== "done" || !dl.dest_path);
        }
        if (metaEl) {
          metaEl.textContent =
            rec && rec.name
              ? rec.size > 0
                ? t("updateLatestFileMetaFmt", { file: rec.name, size: formatByteSize(rec.size) })
                : rec.name
              : "";
        }
        const wrapEl = $("settingsUpdateProgressWrap");
        const barEl = $("settingsUpdateProgressBar");
        const textEl = $("settingsUpdateProgressText");
        if (wrapEl && barEl && textEl) {
          if (dlStatus === "idle") {
            wrapEl.classList.add("hidden");
          } else {
            wrapEl.classList.remove("hidden");
            barEl.classList.remove("is-done", "is-error");
            if (dlStatus === "downloading") {
              const pct = Number(dl.percent || 0);
              barEl.style.width = `${dl.total_bytes > 0 ? Math.max(4, Math.min(100, pct)) : 35}%`;
              textEl.textContent =
                dl.total_bytes > 0
                  ? t("updateProgressDownloadingFmt", {
                      file: dl.filename || "",
                      done: formatByteSize(dl.downloaded_bytes),
                      total: formatByteSize(dl.total_bytes),
                      pct: pct.toFixed(1),
                    })
                  : t("updateProgressDownloadingUnknownFmt", {
                      file: dl.filename || "",
                      done: formatByteSize(dl.downloaded_bytes),
                    });
            } else if (dlStatus === "done") {
              barEl.style.width = "100%";
              barEl.classList.add("is-done");
              const checks = Array.isArray(dl.verify_checks) && dl.verify_checks.length ? dl.verify_checks.join(" + ") : "";
              textEl.textContent = checks
                ? t("updateProgressDoneVerifiedFmt", { checks, path: dl.dest_path || dl.filename || "" })
                : t("updateProgressDoneFmt", { path: dl.dest_path || dl.filename || "" });
            } else if (dlStatus === "error") {
              barEl.style.width = "100%";
              barEl.classList.add("is-error");
              textEl.textContent = t("updateProgressErrorFmt", { err: dl.error || "" });
            }
          }
        }
      }
    }
  }

  function startUpdateDownloadPolling() {
    if (state.updatePollTimer) return;
    state.updatePollTimer = setInterval(async () => {
      if (state.serverStopped) {
        clearInterval(state.updatePollTimer);
        state.updatePollTimer = null;
        return;
      }
      try {
        const res = await apiRequest("/api/app-update/status");
        if (res.state) state.appUpdate = res.state;
        if (res.resolved_update_download_dir) state.resolvedUpdateDir = res.resolved_update_download_dir;
        const st = (state.appUpdate && state.appUpdate.download && state.appUpdate.download.status) || "idle";
        renderAppUpdateUI();
        if (st !== "downloading") {
          clearInterval(state.updatePollTimer);
          state.updatePollTimer = null;
          const dl = state.appUpdate.download || {};
          if (st === "done") {
            showToast(t("toastDownloadDone", { file: dl.filename || "" }), "success", 9000, true);
          } else if (st === "error") {
            showToast(t("toastDownloadFailed", { err: dl.error || "" }), "error", 8000, true);
          }
        }
      } catch (_) {
        clearInterval(state.updatePollTimer);
        state.updatePollTimer = null;
      }
    }, 400);
  }

  async function checkAppUpdate({ silent = false } = {}) {
    if (state.serverStopped || state.checkingAppUpdate) return;
    state.checkingAppUpdate = true;
    renderAppUpdateUI();
    try {
      const res = await apiRequest("/api/app-update/check", { method: "POST", body: "{}" });
      if (res.state) state.appUpdate = res.state;
      if (res.resolved_update_download_dir) state.resolvedUpdateDir = res.resolved_update_download_dir;
      const rel = res.release || (res.state && res.state.release);
      state.checkingAppUpdate = false;
      renderAppUpdateUI();
      if (!rel || !rel.ok) {
        if (!silent) {
          showToast(t("toastUpdateCheckFailed", { err: (rel && rel.error) || "Unknown error" }), "error", 6500);
        }
        return;
      }
      if (rel.no_release_yet) {
        if (!silent) showToast(t("toastNoReleaseYet"), "info", 5500);
        return;
      }
      if (rel.has_update) {
        showToast(t("toastNewVersionFound", { ver: rel.latest_version }), "success", 8000, !silent);
      } else if (!silent) {
        showToast(t("toastAlreadyLatest", { ver: state.appVersion || "0.4.1" }), "success", 5000);
      }
    } catch (err) {
      state.checkingAppUpdate = false;
      renderAppUpdateUI();
      if (!silent) showToast(t("toastUpdateCheckFailed", { err: err.message }), "error", 6500);
    }
  }

  async function startAppUpdateDownload() {
    if (state.serverStopped) return;
    const dirInp = $("updateDownloadDirInput");
    const downloadDir = dirInp ? (dirInp.value.trim() || "auto") : (getAppUpdateConfig().download_dir || "auto");
    getAppUpdateConfig().download_dir = downloadDir;
    try {
      const res = await apiRequest("/api/app-update/download", {
        method: "POST",
        body: JSON.stringify({ download_dir: downloadDir }),
      });
      if (res.state) state.appUpdate = res.state;
      if (res.resolved_update_download_dir) state.resolvedUpdateDir = res.resolved_update_download_dir;
      renderAppUpdateUI();
      showToast(t("toastDownloadStarted", { file: (res.download && res.download.filename) || "" }), "info", 4500);
      startUpdateDownloadPolling();
    } catch (err) {
      showToast(t("toastDownloadFailed", { err: err.message }), "error", 7000);
    }
  }

  async function pickUpdateDownloadDir() {
    if (state.serverStopped || state.pickingUpdateDir) return;
    state.pickingUpdateDir = true;
    const overlay = $("folderPickerOverlay");
    if (overlay) overlay.classList.remove("hidden");
    renderAppUpdateUI();
    try {
      const res = await apiRequest("/api/app-update/pick-dir", {
        method: "POST",
        body: JSON.stringify({ download_dir: getAppUpdateConfig().download_dir || "auto" }),
      });
      if (res.resolved_update_download_dir) state.resolvedUpdateDir = res.resolved_update_download_dir;
      if (!res.cancelled && res.path) {
        getAppUpdateConfig().download_dir = res.path;
        if ($("updateDownloadDirInput")) $("updateDownloadDirInput").value = res.path;
        showToast(t("toastFolderPicked", { path: res.path }), "success", 4500);
      }
    } catch (err) {
      showToast(err.message, "error", 6000);
    } finally {
      state.pickingUpdateDir = false;
      if (overlay) overlay.classList.add("hidden");
      renderAppUpdateUI();
    }
  }

  async function openUpdateDownloadDir(selectDownloaded = false) {
    if (state.serverStopped) return;
    try {
      await apiRequest("/api/app-update/open-dir", {
        method: "POST",
        body: JSON.stringify({
          download_dir: getAppUpdateConfig().download_dir || "auto",
          select_downloaded: Boolean(selectDownloaded),
        }),
      });
    } catch (err) {
      showToast(err.message, "error", 5500);
    }
  }

  /* ---- Rule Name 1-Second Delayed Hover Note Tooltip ---- */
  function buildRuleFallbackNote(rule) {
    const latestCatMap = new Map(buildKnownBaseTypeCatalog().map((c) => [c.en, c]));
    const marketMap = buildMarketLookup();
    const rows = parseRuleToConditionRows(rule);
    const branches = splitRowsIntoOrBranches(rows);
    const condText = branches.length
      ? branches
          .map((br) => br.map((r) => formatSingleCondRowBrief(r, marketMap, latestCatMap)).join(` ${t("condLogicAnd")} `))
          .join(` ${t("condLogicOr")} `)
      : t("condGlobalUnconditionalHint");
    const pm = rule.price_mode || "stage_default";
    let actText = "";
    if (pm === "fixed_show") actText = t("condActionAllShow");
    else if (pm === "fixed_hide") actText = t("condActionAllHide");
    else {
      const stages = getConfiguredStages();
      const sa = rule.stage_actions || {};
      const shown = stages.filter((s) => (sa[s.id] || rule.action || "Show") === "Show").map(getStageDisplayName);
      const hidden = stages.filter((s) => (sa[s.id] || rule.action || "Show") !== "Show").map(getStageDisplayName);
      if (!hidden.length) actText = t("condActionAllShow");
      else if (!shown.length) actText = t("condActionAllHide");
      else actText = t("condActionMixedFmt", { show: shown.join("/"), hide: hidden.join("/") });
    }
    return t("ruleNoteFallbackFmt", { cond: condText, action: actText });
  }

  function initRuleNoteTooltip() {
    const tbody = $("rulesTableBody");
    const tipEl = $("ruleNoteTooltip");
    if (!tbody || !tipEl) return;
    let hoverTimer = null;
    let activeId = null;

    const hideTip = () => {
      if (hoverTimer) {
        clearTimeout(hoverTimer);
        hoverTimer = null;
      }
      activeId = null;
      tipEl.classList.add("hidden");
    };

    const showTipFor = (targetEl, ruleId) => {
      const rule = (state.config && state.config.rules ? state.config.rules : []).find((r) => r.id === ruleId);
      if (!rule) return;
      const noteText = (rule.note && String(rule.note).trim()) || buildRuleFallbackNote(rule);
      const customBadge = isCustomRule(rule)
        ? `<span class="tag-custom-rule" style="margin-right:6px;">${escapeHtml(t("tagCustomRule"))}</span>`
        : "";
      tipEl.innerHTML = `<div class="rule-note-tooltip-title">${customBadge}${escapeHtml(rule.title || rule.id)}</div><div class="rule-note-tooltip-body">${escapeHtml(noteText)}</div>`;
      tipEl.classList.remove("hidden");
      const rect = targetEl.getBoundingClientRect();
      const tw = tipEl.offsetWidth || 320;
      const th = tipEl.offsetHeight || 70;
      let left = Math.max(10, Math.min(rect.left, window.innerWidth - tw - 12));
      let top = rect.bottom + 8;
      if (top + th > window.innerHeight - 10) {
        top = Math.max(10, rect.top - th - 8);
      }
      tipEl.style.left = `${left}px`;
      tipEl.style.top = `${top}px`;
    };

    tbody.addEventListener("mouseover", (e) => {
      const el = e.target.closest("[data-rule-note-target]");
      if (!el) {
        if (activeId !== null || hoverTimer !== null) hideTip();
        return;
      }
      const rid = el.dataset.ruleNoteTarget;
      if (!rid || rid === activeId) return;
      hideTip();
      activeId = rid;
      hoverTimer = setTimeout(() => {
        hoverTimer = null;
        if (activeId === rid) showTipFor(el, rid);
      }, 800);
    });

    tbody.addEventListener("mouseout", (e) => {
      const fromEl = e.target.closest("[data-rule-note-target]");
      if (!fromEl) return;
      const toEl = e.relatedTarget && e.relatedTarget.closest ? e.relatedTarget.closest("[data-rule-note-target]") : null;
      if (toEl && toEl.dataset.ruleNoteTarget === fromEl.dataset.ruleNoteTarget) return;
      hideTip();
    });

    tbody.addEventListener("mousedown", hideTip);
    tbody.addEventListener("keydown", hideTip);
    window.addEventListener("scroll", hideTip, true);
  }

  /* ---- Bootstrap ---- */
  async function init() {
    try {
      const [data, baseCat] = await Promise.all([
        apiRequest("/api/state"),
        apiRequest("/api/base-items").catch(() => ({ classes: [], items: [] })),
      ]);
      state.config = data.config;
      state.prices = data.prices;
      state.baseItemsCatalog = baseCat && Array.isArray(baseCat.items) ? baseCat : { classes: [], items: [] };
      if (Array.isArray(state.baseItemsCatalog.classes)) {
        state.baseItemsCatalog.classes.forEach((c) => {
          if (c && c.en && c.zh && !POE2_CLASS_ZH_MAP.has(c.en)) {
            POE2_CLASS_ZH_MAP.set(c.en, c.zh);
          }
        });
      }
      state.rateLimit = data.rate_limit || { allowed: true, remaining_seconds: 0 };
      state.dropdowns = data.dropdown_options;
      state.soundFiles = data.sound_files || [];
      state.categoryDefaultSounds = data.category_default_sounds || {};
      state.valueTieredVoiceCategories = new Set(data.value_tiered_voice_categories || []);
      state.knownItemSounds = data.known_item_sounds || {};
      state.defaultMarketStageOverrides = data.default_market_stage_overrides || {};
      if (Array.isArray(data.unique_group_order) && data.unique_group_order.length) {
        state.uniqueGroupOrder = data.unique_group_order;
      }
      state.offlineUniqueItems = Array.isArray(data.offline_unique_items) ? data.offline_unique_items : [];
      state.explicitModsCatalog = Array.isArray(data.explicit_mods_catalog) ? data.explicit_mods_catalog : [];
      state.explicitModMap = new Map();
      state.explicitModsCatalog.forEach((m) => {
        if (m && m.en) state.explicitModMap.set(String(m.en).toLowerCase(), m);
      });
      state.detectedDirs = data.detected_dirs || [];
      state.resolvedOutputDir = data.resolved_output_dir || "";
      state.licenseText = data.license_text || "";
      if (data.app_version) state.appVersion = data.app_version;
      if (data.github_releases_url) state.githubReleasesUrl = data.github_releases_url;
      state.updateDownloadPresets = data.update_download_presets || [];
      state.resolvedUpdateDir = data.resolved_update_download_dir || "";
      if (data.app_update_state) state.appUpdate = data.app_update_state;
      if (!localStorage.getItem("kaka_lang") && state.config.language) {
        state.lang = state.config.language;
      }
      if (window.KaKaSelect && window.KaKaSelect.setLazyProvider) {
        window.KaKaSelect.setLazyProvider(hydrateLazySelectOptions);
      }
      window.addEventListener("resize", () => {
        syncTableStickyHeaderHeight();
        if (window.KaKaUI) window.KaKaUI.syncAutoTextareas(document);
      });
      if (window.KaKaUI) window.KaKaUI.bindInputValidationGuards(document);
      bindEvents();
      initRuleNoteTooltip();
      renderAll();
      initColumnResizers();
      syncTableStickyHeaderHeight();
      startCooldownTicker();
      if (state.appUpdate && state.appUpdate.download && state.appUpdate.download.status === "downloading") {
        startUpdateDownloadPolling();
      } else if (getAppUpdateConfig().auto_check_on_startup !== false) {
        setTimeout(() => {
          checkAppUpdate({ silent: true });
        }, 700);
      }
      // Optional URL query deep-link (?tab=colors / ?subview=rules / ?subview=stages)
      const params = new URLSearchParams(window.location.search);
      const qTab = params.get("tab");
      if (qTab === "settings" || qTab === "workbench") {
        switchMainTab(qTab);
      }
      const qSub = params.get("subview");
      if (qSub) {
        const subBtn = document.querySelector(`.seg-btn[data-subview="${qSub}"]`);
        if (subBtn) subBtn.click();
      }
    } catch (err) {
      showToast(`Bootstrap error: ${err.message}`, "error");
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
