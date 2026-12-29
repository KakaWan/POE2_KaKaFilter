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
    detectedDirs: [],
    resolvedOutputDir: "",
    baseItemsCatalog: { classes: [], items: [] },
    editingRuleId: null,
    creatingNewRule: false,
    condBuilderRows: [],
    condBuilderInitialSig: "",
    customDraftBaseTypes: [],
    menuRuleId: null,
    moveRuleId: null,
    moveRuleMode: "to",
    minimapTarget: null,
    minimapDraft: { size: "", color: "", shape: "" },
    selectedMarket: new Set(),
    selectedTablets: new Set(),
    selectedRules: new Set(),
    visibleMarketIds: [],
    visibleTabletIds: [],
    visibleRuleIds: [],
    lastCheckedIdx: { market: null, tablets: null, rules: null },
    confirmCallback: null,
    cooldownTimer: null,
    autoSaveTimer: null,
    heartbeatTimer: null,
    tabClientId: `tab_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 8)}`,
    guideTab: "start",
    licenseText: "",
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

  function openConfirmDialog(title, body, okLabel, onConfirm) {
    $("confirmModalTitle").textContent = title;
    $("confirmModalBody").textContent = body;
    $("confirmModalOk").textContent = okLabel || t("btnConfirm");
    state.confirmCallback = onConfirm;
    $("confirmModal").classList.remove("hidden");
  }

  function closeConfirmDialog() {
    state.confirmCallback = null;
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

  /* ---- Read-Only Lock When Server Stops ---- */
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
    closeConfirmDialog();
    closeRuleModal();
    closeRuleRowMenu();
    closeMoveRuleModal();
    closeMinimapModal();
    closeUpdateConfirmModal();
    closeNewStageModal();
    if (window.KaKaSelect) window.KaKaSelect.close();
    $("previewModal").classList.add("hidden");
    document.querySelector(".app-shell").classList.add("server-stopped");
    $("stoppedBanner").classList.remove("hidden");
    applyReadOnlyLock();
  }

  function applyReadOnlyLock() {
    if (!state.serverStopped) {
      if (window.KaKaSelect) window.KaKaSelect.sync(document);
      return;
    }
    // Disable all editing, mutation, and server-dependent controls while keeping
    // tabs, subviews, search, filters, scrollboxes, and language switching browsable.
    const selectors = [
      "#globalLeagueSelect",
      "#btnResetAll",
      "#btnUpdatePrices",
      "#btnStopServer",
      ".js-refresh-prices",
      "#btnSyncBaseItems",
      "#btnImportFilter",
      "#btnAddRule",
      "#btnAddStage",
      "#btnAddTier",
      "#btnResetTiers",
      "#outputDirInput",
      "#chkSettingsReplaceSounds",
      "[data-item-mode]",
      "[data-item-tier]",
      "[data-market-sound]",
      "[data-market-minimap]",
      "[data-promote-item]",
      "[data-ack-new]",
      "[data-tablet-mode]",
      "[data-tablet-tier]",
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
      "[data-stage-check]",
      "[data-stage-field]",
      "[data-stage-del]",
      "[data-preview-stage]",
      ".bulk-chk",
      ".bulk-bar select",
      ".bulk-bar input",
      ".bulk-bar button",
    ];
    document.querySelectorAll(selectors.join(",")).forEach((el) => {
      el.disabled = true;
    });
    if (window.KaKaSelect) window.KaKaSelect.sync(document);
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
      ? `<input type="range" min="120" max="255" style="width:54px;" data-tier-alpha="${fieldName}" value="${alpha}" title="Alpha ${alpha}" />`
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

  function resolveItemTier(item) {
    const sorted = getSortedTiers();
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

  function matchExactSoundByStem(targetName) {
    const cleaned = normalizeSoundName(targetName);
    const files = state.soundFiles || [];
    if (!cleaned || !files.length) return "";
    if (files.includes(cleaned)) return cleaned;
    const dot = cleaned.lastIndexOf(".");
    const stem = (dot > 0 ? cleaned.slice(0, dot) : cleaned).toLowerCase();
    if (!stem) return "";
    const candidates = {};
    for (const avail of files) {
      const aDot = avail.lastIndexOf(".");
      if (aDot <= 0) continue;
      const aStem = avail.slice(0, aDot).toLowerCase();
      const aExt = avail.slice(aDot).toLowerCase();
      if (aStem === stem) candidates[aExt] = avail;
    }
    for (const ext of AUDIO_EXT_ORDER) {
      if (candidates[ext]) return candidates[ext];
    }
    const vals = Object.values(candidates).sort();
    return vals[0] || "";
  }

  function matchSoundForItemName(itemName, allowSubstring = false) {
    const name = String(itemName || "").trim();
    const files = state.soundFiles || [];
    if (!name || !files.length) return "";
    const exact = matchExactSoundByStem(name);
    if (exact) return exact;
    const stripped = name.replace(ITEM_LEVEL_SUFFIX_RE, "").trim();
    if (stripped && stripped !== name) {
      const exactStripped = matchExactSoundByStem(stripped);
      if (exactStripped) return exactStripped;
    }
    if (!allowSubstring) return "";

    const nameLower = name.toLowerCase();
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
    let bestStem = "";
    let bestFile = "";
    for (const [stemLower, fname] of stemBest.entries()) {
      const origStem = fname.slice(0, fname.lastIndexOf("."));
      if (origStem.length < 3 || GENERIC_TIER_SOUND_STEMS.has(origStem)) continue;
      if (nameLower.includes(stemLower) && origStem.length > bestStem.length) {
        bestStem = origStem;
        bestFile = fname;
      }
    }
    return bestFile;
  }

  function buildBaseSoundMap() {
    const soundMap = {};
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
    const autoTier = resolveItemTier(item);
    if (ov && (ov.mode === "fixed_show" || ov.mode === "pin_tier") && ov.tier_id) {
      const pinned = sortedTiers.find((tr) => tr.id === ov.tier_id);
      if (pinned) return pinned;
    }
    return autoTier || sortedTiers[sortedTiers.length - 1] || null;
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

  function inferItemClassForSound(item) {
    const cat = String((item && item.category) || "");
    const eng = String((item && item.engname) || "");
    if (cat === "符文" || cat === "灵核" || cat === "雕像" || cat === "圣典" || cat === "凝视" || cat === "渡鸦之触") {
      return "augment";
    }
    if (cat === "预兆") return "omen";
    if (cat === "血脉辅助宝石") return "support gems";
    if (eng.includes("Rune") || eng.includes("Soul Core") || eng.includes("Idol")) return "augment";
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
    const cat = item.category || "";
    const catSounds = (state.categoryDefaultSounds || {})[cat];
    const voiceLevel = resolveTierVoiceLevel(tier, tIdx);
    const tierCatSound = catSounds
      ? catSounds[voiceLevel] || catSounds.jackpot || catSounds.ultra || catSounds.high || catSounds.mid || catSounds.low || ""
      : "";
    const isValueTieredCat = state.valueTieredVoiceCategories && state.valueTieredVoiceCategories.has(cat);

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
    if (mode !== "auto") return true;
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
          };
          const onUp = () => {
            handle.classList.remove("resizing");
            document.body.style.cursor = "";
            document.removeEventListener("mousemove", onMove);
            document.removeEventListener("mouseup", onUp);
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
    $("countRules").textContent = String((state.config.rules || []).length);
    $("tiersCountMeta").textContent = t("tiersCountFmt", { n: (state.config.price_tiers || []).length });

    // Discovery quick-filter badge for genuinely new / template-uncovered items
    const disc = (state.prices && state.prices.discovery) || {};
    const itemsArr = (state.prices && state.prices.items) || [];
    const newDeltaTotal = Number(disc.new_market_count || 0) + Number(disc.new_tablet_count || 0);
    const anyNewCount = itemsArr.filter((it) => it.is_new || it.is_template_new).length + Number(disc.new_tablet_count || 0);
    const badgeParts = [];
    if (anyNewCount > 0) {
      badgeParts.push(
        `<button type="button" class="disc-pill disc-pill-new" data-disc-filter="new" title="${escapeHtml(
          t("tipDiscoveryNew")
        )}">${escapeHtml(t("discoveryNewFmt", { n: anyNewCount }))}</button>`
      );
    }
    if (newDeltaTotal > 0) {
      badgeParts.push(
        `<button type="button" class="disc-pill" style="border-color:var(--border);color:var(--text-muted);" data-ack-new="1" title="${escapeHtml(
          t("tipAckNew")
        )}">${escapeHtml(t("btnAckNew"))}</button>`
      );
    }
    const discEl = $("discoveryBadges");
    if (discEl) discEl.innerHTML = badgeParts.join("");

    updateCooldownButton();
  }

  function updateCooldownButton() {
    const btn = $("btnUpdatePrices");
    const lbl = $("btnUpdatePricesText");
    const refreshBtns = document.querySelectorAll(".js-refresh-prices");

    if (state.serverStopped) {
      btn.disabled = true;
      refreshBtns.forEach((b) => { b.disabled = true; });
      return;
    }
    if (state.updating) {
      btn.disabled = true;
      lbl.textContent = t("btnUpdating");
      refreshBtns.forEach((b) => {
        b.disabled = true;
        b.textContent = t("btnRefreshing");
      });
      return;
    }
    const rem = Math.ceil(state.rateLimit.remaining_seconds || 0);
    if (rem > 0) {
      btn.disabled = true;
      lbl.textContent = t("btnUpdateCooldown", { s: rem });
      refreshBtns.forEach((b) => {
        b.disabled = true;
        b.textContent = t("btnUpdateCooldown", { s: rem });
      });
    } else {
      btn.disabled = false;
      lbl.textContent = t("btnUpdatePrices");
      refreshBtns.forEach((b) => {
        b.disabled = false;
        b.textContent = t("btnRefreshPrices");
      });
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
    const srcSel = $("marketSourceFilter");
    const curSrc = srcSel.value;
    srcSel.innerHTML = `
      <option value="">${escapeHtml(t("allSources"))}</option>
      <option value="poecurrency_cn">${escapeHtml(t("srcCnMain"))}</option>
      <option value="intl_ninja">${escapeHtml(t("srcIntlFallback"))}</option>
    `;
    if (curSrc) srcSel.value = curSrc;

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
      <option value="new">${escapeHtml(t("onlyNew"))}</option>
      <option value="pinned">${escapeHtml(t("onlyPinned"))}</option>
    `;
    if (curOv) ovSel.value = curOv;
  }

  function hasDedicatedRuleForBaseType(engname) {
    return (state.config.rules || []).some(
      (r) =>
        (r.base_types || []).length === 1 &&
        r.base_types[0] === engname &&
        (r.price_mode === "fixed_show" || r.price_mode === "fixed_hide" || String(r.id || "").startsWith("rule_custom_"))
    );
  }

  function renderMarketTable() {
    const items = (state.prices && state.prices.items) || [];
    const overrides = state.config.item_overrides || {};
    const unit = state.config.display_unit || "d";
    const sortedTiers = getSortedTiers();

    if (!items.length) {
      state.visibleMarketIds = [];
      $("marketTableBody").innerHTML = `<tr><td colspan="8" style="text-align:center;padding:42px;color:var(--text-muted);">${escapeHtml(
        t("noPriceYet")
      )}</td></tr>`;
      $("marketFilterMeta").textContent = "";
      updateBulkBarUI("market");
      return;
    }

    const q = ($("marketSearch").value || "").trim().toLowerCase();
    const srcF = $("marketSourceFilter").value;
    const catF = $("marketCategoryFilter").value;
    const tierF = $("marketTierFilter").value;
    const ovF = $("marketOverrideFilter").value;

    const filtered = items.filter((it) => {
      if (srcF && (it.source || "poecurrency_cn") !== srcF) return false;
      if (catF && it.category !== catF) return false;
      const ov = overrides[it.engname] || { mode: "auto" };
      if (ovF === "pinned" && !hasAnyMarketOverride(ov)) return false;
      if (ovF === "new" && !(it.is_new || it.is_template_new)) return false;
      const matched = resolveItemTier(it);
      if (tierF && (!matched || matched.id !== tierF)) return false;
      if (q && !`${it.item_name} ${it.engname} ${it.category} ${it.inferred_class || ""}`.toLowerCase().includes(q)) return false;
      return true;
    });

    $("marketFilterMeta").textContent = t("countRowsFmt", { n: filtered.length });
    state.visibleMarketIds = filtered.map((it) => it.engname);

    const baseSoundMap = buildBaseSoundMap();
    const baseSoundPatterns = buildBaseSoundPatterns();
    const tierRank = new Map(sortedTiers.map((tr, i) => [tr.id, i]));
    const sizeShortMap = t("minimapSizeShort") || { "": "-", "0": "L", "1": "M", "2": "S" };

    $("marketTableBody").innerHTML = filtered
      .map((it, idx) => {
        const isSel = state.selectedMarket.has(it.engname);
        const tier = resolveItemTier(it);
        const ov = overrides[it.engname] || { mode: "auto", tier_id: tier ? tier.id : "" };
        const effTier = resolveEffectiveMarketTier(it, ov, sortedTiers);
        const { primary, secondary } = formatItemPricePair(it, unit);

        const tierTag = tier
          ? `<span class="poe-drop-mini" style="${renderDropStyle(tier, 0.3)}">${escapeHtml(
              state.lang === "en" ? tier.name_en || tier.name_zh : tier.name_zh
            )}</span>`
          : `<span style="color:var(--text-muted);">-</span>`;

        const soundInfo = resolveMarketEffectiveSound(it, effTier, ov, baseSoundMap, tierRank, baseSoundPatterns);
        const soundCls = soundInfo.isCustom
          ? soundInfo.isMuted
            ? "sound-muted-override"
            : "sound-custom-override"
          : "";
        const mmInfo = resolveMarketEffectiveMinimap(effTier, ov, it.engname);
        const hasMm = mmInfo.size !== "";
        const mmSvg = renderMinimapIconSvg(mmInfo.shape || "Star", mmInfo.color || "Yellow", mmInfo.size, 15);
        const mmShort = mmInfo.isCustom
          ? sizeShortMap[mmInfo.size] || "-"
          : t("marketMinimapInheritTag");
        const mmTip = `${t("tipMarketMinimapBtn")} (${
          mmInfo.isCustom
            ? formatMinimapSummaryText(mmInfo.size, mmInfo.color, mmInfo.shape)
            : `${t("marketMinimapInheritedStatus")} · ${formatMinimapSummaryText(mmInfo.size, mmInfo.color, mmInfo.shape)}`
        })`;

        const modeCls =
          ov.mode === "fixed_show" || ov.mode === "pin_tier"
            ? "mode-fixed-show"
            : ov.mode === "fixed_hide"
            ? "mode-fixed-hide"
            : "mode-auto";

        const tierPicker =
          ov.mode === "fixed_show" || ov.mode === "pin_tier"
            ? `<select class="select-cell" data-item-tier="${escapeHtml(it.engname)}">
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

        const displayName = state.lang === "en" ? it.engname : it.item_name;
        const clsHint = it.inferred_class ? ` · ${it.inferred_class}` : "";
        const hoverName = `${state.lang === "en" ? it.item_name : it.engname}${clsHint}`;
        const newStatusTag =
          it.is_new || it.is_template_new
            ? ` <span class="tag tag-new" title="${escapeHtml(
                it.is_new && it.first_seen_iso ? it.first_seen_iso : it.inferred_class || ""
              )}">${escapeHtml(t("badgeNew"))}</span>`
            : "";
        const alreadyRule = hasDedicatedRuleForBaseType(it.engname);
        const promoteBtnHtml = `<button type="button" class="btn-promote${alreadyRule ? " added" : ""}" data-promote-item="${escapeHtml(
          it.engname
        )}" title="${escapeHtml(t("tipPromoteRule"))}" ${alreadyRule ? "disabled" : ""}>${escapeHtml(
          alreadyRule ? t("btnRuleAdded") : t("btnPromoteRule")
        )}</button>`;

        return `
        <tr class="${isSel ? "row-selected" : ""}">
          <td class="col-chk"><input type="checkbox" class="bulk-chk" data-bulk-kind="market" data-bulk-id="${escapeHtml(it.engname)}" data-bulk-idx="${idx}" ${isSel ? "checked" : ""} /></td>
          <td class="row-idx">${idx + 1}</td>
          <td>
            <div class="item-cell" title="${escapeHtml(hoverName)}">
              ${it.icon ? `<img class="item-icon" src="${escapeHtml(it.icon)}" loading="lazy" alt="" />` : `<div class="item-icon"></div>`}
              <div class="item-title">${escapeHtml(displayName)}${newStatusTag}</div>
            </div>
          </td>
          <td><span class="tag" title="${escapeHtml(it.inferred_class || "")}">${escapeHtml(it.category)}</span></td>
          <td>
            <div class="price-main">${escapeHtml(primary)}</div>
            <div class="price-sub">${escapeHtml(secondary)}</div>
          </td>
          <td>${tierTag}</td>
          <td>
            <div class="market-media-cell">
              <button type="button" class="minimap-trigger-btn ${hasMm ? "has-icon" : ""} ${
                mmInfo.isCustom ? "is-custom-override" : "is-inherited"
              }" data-market-minimap="${escapeHtml(it.engname)}" title="${escapeHtml(mmTip)}">${mmSvg}<span>${escapeHtml(
          mmShort
        )}</span></button>
              <select class="select-cell market-sound-select ${soundCls}" data-market-sound="${escapeHtml(
          it.engname
        )}" title="${escapeHtml(t("tipMarketSoundSelect"))}">${buildMarketSoundOptionsHtml(
          soundInfo.selectValue,
          soundInfo.autoFile
        )}</select>
              <button class="btn-play" type="button" data-play-sound="${escapeHtml(
                soundInfo.effectiveFile || ""
              )}" title="${escapeHtml(t("tipPlaySoundBtn"))}" ${soundInfo.effectiveFile ? "" : "disabled"}>${escapeHtml(
          t("btnPlay")
        )}</button>
            </div>
          </td>
          <td>
            <div class="inline-pair" style="flex-wrap:wrap;">
              <select class="select-cell ${modeCls}" data-item-mode="${escapeHtml(it.engname)}" title="${escapeHtml(t("tipItemOverride"))}">
                <option value="auto" ${ov.mode === "auto" ? "selected" : ""}>${escapeHtml(t("itemModeAuto"))}</option>
                <option value="fixed_show" ${ov.mode === "fixed_show" ? "selected" : ""}>${escapeHtml(t("itemModeFixedShow"))}</option>
                <option value="fixed_hide" ${ov.mode === "fixed_hide" ? "selected" : ""}>${escapeHtml(t("itemModeFixedHide"))}</option>
                <option value="pin_tier" ${ov.mode === "pin_tier" ? "selected" : ""}>${escapeHtml(t("itemModePinTier"))}</option>
              </select>
              ${tierPicker}
              ${promoteBtnHtml}
            </div>
          </td>
        </tr>`;
      })
      .join("");
    updateBulkBarUI("market");
    if (window.KaKaSelect) window.KaKaSelect.sync($("marketTableBody"));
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
        is_new: Boolean(ub.is_new),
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
        is_new: Boolean(wt.is_new),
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
        is_new: Boolean(af.is_new),
      });
    });
    rows.sort((a, b) => (b.price_e || 0) - (a.price_e || 0));
    return rows;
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
      <option value="new">${escapeHtml(t("onlyNew"))}</option>
      <option value="pinned">${escapeHtml(t("onlyPinned"))}</option>
    `;
    if (curO) oSel.value = curO;
  }

  function renderTabletsTable() {
    const rows = buildUnifiedTabletRows();
    const overrides = state.config.tablet_overrides || {};
    const unit = state.config.display_unit || "d";
    const sortedTiers = getSortedTiers();
    const rMap = t("rarityMap");

    if (!rows.length) {
      state.visibleTabletIds = [];
      $("tabletsTableBody").innerHTML = `<tr><td colspan="8" style="text-align:center;padding:42px;color:var(--text-muted);">${escapeHtml(
        t("noTabletYet")
      )}</td></tr>`;
      $("tabletFilterMeta").textContent = "";
      updateBulkBarUI("tablets");
      return;
    }

    const q = ($("tabletSearch").value || "").trim().toLowerCase();
    const kindF = $("tabletKindFilter").value;
    const rarF = $("tabletRarityFilter").value;
    const ovF = $("tabletOverrideFilter").value;

    const filtered = rows.filter((r) => {
      if (kindF && r.kind !== kindF) return false;
      if (rarF && r.rarity !== rarF) return false;
      const ov = overrides[r.id] || { mode: "auto" };
      if (ovF === "pinned" && (!ov.mode || ov.mode === "auto")) return false;
      if (ovF === "new" && !r.is_new) return false;
      if (q && !`${r.title_zh} ${r.title_en} ${r.subtitle_zh} ${r.subtitle_en} ${r.base_zh} ${r.base_en}`.toLowerCase().includes(q)) {
        return false;
      }
      return true;
    });

    $("tabletFilterMeta").textContent = t("countRowsFmt", { n: filtered.length });
    state.visibleTabletIds = filtered.map((r) => r.id);

    $("tabletsTableBody").innerHTML = filtered
      .map((r, idx) => {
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
          (r.kind === "unique_tablet"
            ? `<span class="tag tag-gold">${escapeHtml(t("kindUniqueTablet"))}</span>`
            : r.kind === "whole_tablet"
            ? `<span class="tag tag-ok">${escapeHtml(t("kindWholeTablet"))}</span>`
            : `<span class="tag">${escapeHtml(t("kindTabletAffix"))}</span>`) +
          (r.is_new ? ` <span class="tag tag-new">${escapeHtml(t("badgeNew"))}</span>` : "");

        const tierTag = tier
          ? `<span class="poe-drop-mini" style="${renderDropStyle(tier, 0.3)}">${escapeHtml(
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

        return `
        <tr class="${isSel ? "row-selected" : ""}">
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
        </tr>`;
      })
      .join("");
    updateBulkBarUI("tablets");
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

  function summarizeRuleConditionsHtml(rule, marketMap, baseCatalogMap) {
    if (Array.isArray(rule.condition_rows) && rule.condition_rows.length) {
      const branches = splitRowsIntoOrBranches(rule.condition_rows);
      if (branches.length) {
        const parts = [];
        branches.forEach((br, bIdx) => {
          if (bIdx > 0) {
            parts.push(`<span class="cond-badge cond-badge-or">${escapeHtml(t("condLogicOr"))}</span>`);
          }
          br.forEach((row) => {
            parts.push(`<span class="cond-badge">${escapeHtml(formatSingleCondRowBrief(row, marketMap, baseCatalogMap))}</span>`);
          });
        });
        return `<div class="cond-badge-list">${parts.join("")}</div>`;
      }
    }
    const numBadgesHtml = formatRuleNumericBadgesHtml(rule);
    const formatBtDisplay = (bt) => {
      const hit = marketMap.get(bt);
      if (hit && hit.item_name) return hit.item_name;
      const bhit = baseCatalogMap.get(bt);
      if (bhit && bhit.zh) return bhit.zh;
      return bt;
    };
    const formatClsDisplay = (c) => (state.lang === "en" ? c : POE2_CLASS_ZH_MAP.get(c) || c);
    const btParts = [];
    if ((rule.base_types || []).length > 0) {
      const names = rule.base_types.slice(0, 2).map(formatBtDisplay).join("、");
      btParts.push(`${names}${rule.base_types.length > 2 ? ` (+${rule.base_types.length - 2})` : ""}`);
    } else if ((rule.classes || []).length > 0) {
      btParts.push(rule.classes.map(formatClsDisplay).join("、"));
    }
    const rarLine = (rule.extra_conditions || []).find((c) => /^Rarity\s+/i.test(String(c || "").trim()));
    const rlist = Array.isArray(rule.rarities) && rule.rarities.length ? rule.rarities : rarLine ? parseRarityLineToList(rarLine) : null;
    if (rlist && rlist.length && rlist.length < 4) {
      btParts.push(
        rlist.map((k) => (state.lang === "en" ? RARITY_LABELS[k].en : RARITY_LABELS[k].zh.split("(")[0])).join("/")
      );
    }
    const btSummary = btParts.join(" · ") || "-";
    return `${numBadgesHtml}${btSummary !== "-" ? `<div class="item-sub" style="max-width:210px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" title="${escapeHtml(btSummary)}">${escapeHtml(btSummary)}</div>` : ""}`;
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
    return `<div class="cond-badge-list">${fields
      .map((f) => {
        const lbl = labels[f.key] || f.key;
        const opSym = f.op === ">=" ? "≥" : f.op === "<=" ? "≤" : f.op || "";
        const valStr = f.distinctVals.join("/");
        return `<span class="cond-badge">${escapeHtml(lbl)}${opSym ? " " + opSym : ""} ${escapeHtml(valStr)}</span>`;
      })
      .join("")}</div>`;
  }

  const POE2_CLASS_CATALOG = [
    { en: "Currency", zh: "通货" },
    { en: "Stackable Currency", zh: "可堆叠通货" },
    { en: "Tablet", zh: "先驱碑牌" },
    { en: "Waystones", zh: "引路石" },
    { en: "Map Fragments", zh: "地图碎片" },
    { en: "Pinnacle Keys", zh: "巅峰钥匙" },
    { en: "Socketable", zh: "符文 / 镶嵌物" },
    { en: "Augment", zh: "增幅器 / 核心" },
    { en: "Omen", zh: "预兆" },
    { en: "Jewels", zh: "珠宝" },
    { en: "Skill Gems", zh: "技能宝石" },
    { en: "Support Gems", zh: "辅助宝石" },
    { en: "Spirit Gems", zh: "精魂宝石" },
    { en: "Uncut Skill Gems", zh: "未雕刻技能宝石" },
    { en: "Uncut Support Gems", zh: "未雕刻辅助宝石" },
    { en: "Uncut Spirit Gems", zh: "未雕刻精魂宝石" },
    { en: "Body Armours", zh: "胸甲" },
    { en: "Helmets", zh: "头盔" },
    { en: "Gloves", zh: "手套" },
    { en: "Boots", zh: "鞋子" },
    { en: "Shields", zh: "盾牌" },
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
    { en: "One Hand Maces", zh: "单手锤" },
    { en: "Two Hand Maces", zh: "双手锤" },
    { en: "One Hand Swords", zh: "单手剑" },
    { en: "Two Hand Swords", zh: "双手剑" },
    { en: "One Hand Axes", zh: "单手斧" },
    { en: "Two Hand Axes", zh: "双手斧" },
    { en: "Daggers", zh: "匕首" },
    { en: "Claws", zh: "爪" },
    { en: "Life Flasks", zh: "生命药剂" },
    { en: "Mana Flasks", zh: "魔力药剂" },
    { en: "Charms", zh: "护符" },
    { en: "Relics", zh: "遗物" },
    { en: "Trial Coins", zh: "试炼硬币" },
    { en: "Inscribed Ultimatum", zh: "铭刻通牒" },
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

  function populateRuleFilters() {
    const rules = state.config.rules || [];
    const sections = [...new Set(rules.map((r) => r.section || "未分组"))];
    const secSel = $("ruleSectionFilter");
    const curSec = secSel.value;
    secSel.innerHTML =
      `<option value="">${escapeHtml(t("allSections"))}</option>` +
      sections.map((s) => `<option value="${escapeHtml(s)}">${escapeHtml(s)}</option>`).join("");
    if (sections.includes(curSec)) secSel.value = curSec;

    const modeSel = $("ruleModeFilter");
    const prevMode = modeSel.dataset.initialized ? modeSel.value : "non_market";
    modeSel.dataset.initialized = "1";
    modeSel.innerHTML = `
      <option value="non_market">${escapeHtml(t("modeNonMarketOnly"))}</option>
      <option value="">${escapeHtml(t("allModes"))}</option>
      <option value="tier_controlled">${escapeHtml(t("modeTierControlled"))}</option>
      <option value="fixed_show">${escapeHtml(t("modeFixedShow"))}</option>
      <option value="fixed_hide">${escapeHtml(t("modeFixedHide"))}</option>
    `;
    modeSel.value = prevMode;
  }

  function renderRulesTable() {
    const rules = state.config.rules || [];
    const q = ($("ruleSearch").value || "").trim().toLowerCase();
    const secF = $("ruleSectionFilter").value;
    const modeF = $("ruleModeFilter").value;
    const marketMap = buildMarketLookup();
    const unit = state.config.display_unit || "d";
    const dd = state.dropdowns;
    const configuredStages = getConfiguredStages();
    const presetsDict = t("presets");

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

    $("countRules").textContent = String(rules.filter((r) => !isRuleControlledByPriceTiers(r)).length);
    $("ruleFilterMeta").textContent = t("countRowsFmt", { n: filtered.length });
    state.visibleRuleIds = filtered.map((r) => r.id);

    const presetOptionsHtml =
      `<option value="">${escapeHtml(t("lblCustomStyle"))}</option>` +
      Object.keys(THEME_PRESETS)
        .map((k) => `<option value="${k}">${escapeHtml(presetsDict[k] || k)}</option>`)
        .join("");

    $("rulesTableBody").innerHTML = filtered
      .map((r, idx) => {
        const isSel = state.selectedRules.has(r.id);
        const pm = r.price_mode || "stage_default";
        const modeCls =
          pm === "fixed_show" ? "mode-fixed-show" : pm === "fixed_hide" ? "mode-fixed-hide" : pm === "auto" ? "mode-auto" : "";
        const locked = pm === "fixed_show" || pm === "fixed_hide";

        const pills = configuredStages
          .map((st) => {
            const sid = st.id;
            const act =
              pm === "fixed_show"
                ? "Show"
                : pm === "fixed_hide"
                ? "Hide"
                : (r.stage_actions && r.stage_actions[sid]) || r.action || "Show";
            const stName = getStageDisplayName(st);
            const actText = act === "Show" ? t("actionShow") : t("actionHide");
            return `<button type="button" class="stage-pill ${act === "Show" ? "on" : "off"} ${
              locked ? "locked" : ""
            }" data-rule-stage="${r.id}" data-stage-id="${escapeHtml(sid)}" ${locked ? "disabled" : ""} title="${escapeHtml(`${stName}: ${actText}`)}">${escapeHtml(getStageShortLabel(st))}</button>`;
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

        const baseCatalogMap = new Map(
          ((state.baseItemsCatalog && state.baseItemsCatalog.items) || []).map((x) => [x.en, x])
        );
        const condSummaryHtml = summarizeRuleConditionsHtml(r, marketMap, baseCatalogMap);
        const tierDriven = isRuleControlledByPriceTiers(r);
        const hasMinimap = r.minimap_size !== "" && r.minimap_size !== null && r.minimap_size !== undefined;
        const sizeShortMap = t("minimapSizeShort") || { "": "无", "0": "大", "1": "中", "2": "小" };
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
        const styleCellHtml = tierDriven
          ? `<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
              <button type="button" class="btn btn-sm" data-jump-colors="1" title="${escapeHtml(t("tipTierControlled"))}">${escapeHtml(t("lblTierControlled"))}</button>
            </div>`
          : `<div style="display:flex;flex-direction:column;gap:5px;">
              <div class="inline-pair" style="flex-wrap:wrap;">
                <span class="poe-drop-mini" style="${renderDropStyle(r, 0.31)}">${escapeHtml((r.title || "Item").slice(0, 12))}</span>
                <select class="select-cell" data-rule-preset="${r.id}" title="${escapeHtml(t("lblQuickPreset"))}">${presetOptionsHtml}</select>
                <input type="color" class="color-wheel" title="${escapeHtml(t("lblTextColor"))}" data-rule-color="text_color" value="${rgbStrToHex(r.text_color, "#ffffff")}" />
                <input type="color" class="color-wheel" title="${escapeHtml(t("lblBorderColor"))}" data-rule-color="border_color" value="${rgbStrToHex(r.border_color, "#ffffff")}" />
                <input type="color" class="color-wheel" title="${escapeHtml(t("lblBgColor"))}" data-rule-color="background_color" value="${rgbStrToHex(r.background_color, "#121216")}" />
                <input class="input-cell" style="width:54px;text-align:center;" type="number" min="0" max="100" step="1" data-rule-field="font_size" value="${clampFontSize(r.font_size, 36)}" title="0 ~ 100" />
              </div>
              <div class="inline-pair" style="flex-wrap:wrap;">
                <button type="button" class="minimap-trigger-btn ${hasMinimap ? "has-icon" : ""}" data-rule-minimap="${r.id}" title="${escapeHtml(ruleMinimapTip)}">${ruleMinimapSvg}<span>${escapeHtml(ruleMinimapShort)}</span></button>
                <select class="select-cell" style="max-width:112px;" data-rule-field="play_effect" title="${escapeHtml(t("lblBeam"))}">
                  ${dd.play_effects.map((p) => `<option value="${escapeHtml(p)}" ${r.play_effect === p ? "selected" : ""}>${escapeHtml(formatPlayEffectLabel(p))}</option>`).join("")}
                </select>
                <select class="select-cell" style="max-width:155px;" data-rule-field="sound_file" title="${escapeHtml(t("lblSound"))}">${buildSoundOptionsHtml(r.sound_file)}</select>
                <button class="btn-play" type="button" data-play-sound="${escapeHtml(r.sound_file || "")}" title="${escapeHtml(t("tipPlaySoundBtn"))}">${escapeHtml(t("btnPlay"))}</button>
              </div>
            </div>`;

        return `
        <tr data-rule-id="${r.id}" class="${isSel ? "row-selected" : ""}">
          <td class="col-chk"><input type="checkbox" class="bulk-chk" data-bulk-kind="rules" data-bulk-id="${escapeHtml(r.id)}" data-bulk-idx="${idx}" ${isSel ? "checked" : ""} /></td>
          <td class="row-idx">${idx + 1}</td>
          <td><input class="input-cell" data-rule-field="section" value="${escapeHtml(r.section || "")}" /></td>
          <td><input class="input-cell" style="font-weight:600;" data-rule-field="title" value="${escapeHtml(r.title || "")}" /></td>
          <td>
            <select class="select-cell ${modeCls}" data-rule-field="price_mode" title="${escapeHtml(t("tipRuleMode"))}">
              <option value="auto" ${pm === "auto" ? "selected" : ""}>${escapeHtml(t("modeAuto"))}</option>
              <option value="stage_default" ${pm === "stage_default" ? "selected" : ""}>${escapeHtml(t("modeStageDefault"))}</option>
              <option value="fixed_show" ${pm === "fixed_show" ? "selected" : ""}>${escapeHtml(t("modeFixedShow"))}</option>
              <option value="fixed_hide" ${pm === "fixed_hide" ? "selected" : ""}>${escapeHtml(t("modeFixedHide"))}</option>
            </select>
          </td>
          <td><div class="stage-pills">${pills}</div></td>
          <td>
            <div style="display:flex;flex-direction:column;gap:4px;">
              ${condSummaryHtml}
              <div class="inline-pair">
                ${marketHint}
                <button class="btn btn-sm" type="button" data-rule-edit-cond="${r.id}" title="${escapeHtml(t("tipEditCondBtn"))}">${escapeHtml(t("btnEditCond"))}</button>
              </div>
            </div>
          </td>
          <td>${styleCellHtml}</td>
          <td style="text-align:center;">
            <button class="btn-more" type="button" data-rule-menu="${r.id}" title="${escapeHtml(t("colOps"))}">⋯</button>
          </td>
        </tr>`;
      })
      .join("");
    updateBulkBarUI("rules");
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

    const bmMode = $("bulkMarketMode");
    const bmTier = $("bulkMarketTier");
    const bmTierWrap = $("bulkMarketTierWrap");
    if (bmMode && bmTier) {
      const prevM = bmMode.value || "fixed_hide";
      const prevT = bmTier.value;
      bmMode.innerHTML = overrideModeHtml;
      bmMode.value = prevM;
      bmTier.innerHTML = tierOptsHtml;
      if (prevT) bmTier.value = prevT;
      if (bmTierWrap) bmTierWrap.classList.toggle("hidden", bmMode.value !== "fixed_show" && bmMode.value !== "pin_tier");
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

  /* ---- TAB 2: Colors & Price Tiers ---- */
  function renderTiers() {
    const tiers = state.config.price_tiers || [];
    const dd = state.dropdowns;
    const presetsDict = t("presets");
    $("tiersCountMeta").textContent = t("tiersCountFmt", { n: tiers.length });

    $("tiersList").innerHTML = tiers
      .map((tier, idx) => {
        const nameVal = state.lang === "en" ? tier.name_en || tier.name_zh : tier.name_zh || tier.name_en;
        const presetChips = Object.keys(THEME_PRESETS)
          .map(
            (pk) =>
              `<button type="button" class="preset-chip" data-tier-preset="${pk}">${escapeHtml(
                presetsDict[pk] || pk
              )}</button>`
          )
          .join("");
        const tierSoundOpts = [
          `<option value="" ${!tier.sound_file ? "selected" : ""}>${escapeHtml(t("tierNoSoundOpt"))}</option>`,
          ...state.soundFiles.map(
            (f) => `<option value="${escapeHtml(f)}" ${f === tier.sound_file ? "selected" : ""}>${escapeHtml(f)}</option>`
          ),
        ].join("");

        return `
        <div class="tier-row-card" data-tier-idx="${idx}">
          <div class="tier-preview-col">
            <input class="input" style="font-weight:600;" data-tier-field="${state.lang === "en" ? "name_en" : "name_zh"}" value="${escapeHtml(nameVal)}" />
            <div class="tier-stage-bg">
              <div class="poe-drop" style="${renderDropStyle(tier, 0.36)}" title="${escapeHtml(formatTierPreviewText(tier))}">${escapeHtml(formatTierPreviewText(tier))}</div>
            </div>
            <div class="tier-preset-strip" title="${escapeHtml(t("lblQuickPreset"))}">${presetChips}</div>
            <div style="display:flex;justify-content:space-between;align-items:center;margin-top:2px;">
              <label class="checkbox-label" title="${escapeHtml(t("tipDisableDropSound"))}">
                <input type="checkbox" data-tier-check="disable_drop_sound" ${tier.disable_drop_sound ? "checked" : ""} />
                <span>${escapeHtml(t("lblDisableDrop"))}</span>
              </label>
              <button class="btn btn-sm btn-danger-text" type="button" data-tier-del="${idx}" title="${escapeHtml(t("btnDelete"))}">${escapeHtml(t("btnDelete"))}</button>
            </div>
          </div>

          <div class="tier-controls-rows">
            <div class="tier-row-top">
              <div class="ctrl" title="${escapeHtml(t("tipMinThreshold"))}">
                <label>${escapeHtml(t("lblThreshold"))}</label>
                <div class="inline-pair">
                  <input class="input" style="width:74px;" type="number" step="0.1" min="0" data-tier-field="min_value" value="${tier.min_value}" />
                  <select class="select" style="flex:1;" data-tier-field="unit" ${getAvailableUnits().length <= 1 ? "disabled" : ""}>${buildUnitOptionsHtml(tier.unit)}</select>
                </div>
              </div>

              <div class="ctrl" title="${escapeHtml(t("tipFontSize"))}">
                <label>${escapeHtml(t("lblFontSize"))}</label>
                <input class="input" style="width:96px;text-align:center;" type="number" min="0" max="100" step="1" data-tier-field="font_size" value="${clampFontSize(tier.font_size, 40)}" title="${escapeHtml(t("tipFontSize"))}" />
              </div>

              <div class="ctrl" title="${escapeHtml(t("tipBeamSelect"))}">
                <label>${escapeHtml(t("lblBeam"))}</label>
                <select class="select" data-tier-field="play_effect">
                  ${dd.play_effects.map((p) => `<option value="${escapeHtml(p)}" ${tier.play_effect === p ? "selected" : ""}>${escapeHtml(formatPlayEffectLabel(p))}</option>`).join("")}
                </select>
              </div>

              <div class="ctrl" title="${escapeHtml(t("tipTierVoiceLevel"))}">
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
              </div>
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
                  <button type="button" class="minimap-trigger-btn ${tier.minimap_size !== "" && tier.minimap_size != null ? "has-icon" : ""}" data-tier-minimap="${escapeHtml(tier.id)}" title="${escapeHtml(t("tipRuleMinimapBtn"))}" style="min-width:34px;padding:0 6px;">${renderMinimapIconSvg(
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
                    ${dd.minimap_colors.map((c) => `<option value="${escapeHtml(c)}" ${tier.minimap_color === c ? "selected" : ""}>${escapeHtml(formatMinimapColorLabel(c))}</option>`).join("")}
                  </select>
                  <select class="select" style="flex:1;" data-tier-field="minimap_shape">
                    ${dd.minimap_shapes.map((s) => `<option value="${escapeHtml(s)}" ${tier.minimap_shape === s ? "selected" : ""}>${escapeHtml(formatMinimapShapeLabel(s))}</option>`).join("")}
                  </select>
                </div>
              </div>

              <div class="ctrl" title="${escapeHtml(t("tipTierSoundMode"))}">
                <label>${escapeHtml(t("lblSound"))}</label>
                <div class="inline-pair">
                  <select class="select" style="flex:1;min-width:160px;" data-tier-field="sound_file" title="${escapeHtml(t("tipTierSoundMode"))}">${tierSoundOpts}</select>
                  <button class="btn-play" type="button" data-play-sound="${escapeHtml(tier.sound_file || "")}" title="${escapeHtml(t("tipPlaySoundBtn"))}" ${tier.sound_file ? "" : "disabled"}>${escapeHtml(t("btnPlay"))}</button>
                </div>
              </div>
            </div>
          </div>
        </div>`;
      })
      .join("");
  }

  function getEffectiveResolvedOutputPath() {
    const raw = (state.config && state.config.output_dir) || "auto";
    const matchedPreset = state.detectedDirs.find((d) => d.path === raw);
    return (matchedPreset && matchedPreset.resolved) || (raw && raw !== "auto" ? raw : state.resolvedOutputDir) || "-";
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

  /* ---- TAB 3: Simplified Stages & Settings ---- */
  function renderSettings() {
    $("outputDirInput").value = state.config.output_dir || "auto";
    $("soundStatusHint").textContent = t("soundHintFmt", { n: state.soundFiles.length });
    const displayResolved = getEffectiveResolvedOutputPath();
    $("resolvedOutputHint").textContent = t("resolvedOutputFmt", { path: displayResolved || "-" });
    syncReplaceSoundsUI();

    $("quickDirs").innerHTML = state.detectedDirs
      .map(
        (d) =>
          `<button class="btn btn-sm" type="button" data-quick-dir="${escapeHtml(d.path)}" title="${escapeHtml(
            d.resolved || d.path
          )}">${escapeHtml(state.lang === "en" ? d.label_en : d.label_zh)}</button>`
      )
      .join("");

    // Dynamic stages list (up to max_stages = 10)
    const stagesArr = getConfiguredStages();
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
    $("stagesList").innerHTML = stagesArr
      .map((s, idx) => {
        const title = `${s.order}. ${getStageDisplayName(s)}`;
        const desc = state.lang === "en" ? s.description_en || s.description_zh || "" : s.description_zh || s.description_en || "";
        const hideChecked = Boolean(s.hide_below_min);
        const cutoffDisabled = !hideChecked;
        const delBtnHtml = s.is_custom
          ? `<button class="btn btn-sm btn-danger-text" type="button" data-stage-del="${escapeHtml(s.id)}" title="${escapeHtml(t("tipStageDeleteBtn"))}">${escapeHtml(t("btnDelete"))}</button>`
          : "";
        return `
        <div class="stage-row" data-stage-idx="${idx}" title="${escapeHtml(desc)}">
          <label class="checkbox-label" title="${escapeHtml(t("tipStageEnabled"))}">
            <input type="checkbox" data-stage-check="enabled" ${s.enabled ? "checked" : ""} />
            <span>${escapeHtml(t("lblEnabled"))}</span>
          </label>
          <div>
            <span class="stage-title-main">${escapeHtml(title)}</span>
            <span class="stage-title-file">${escapeHtml(s.filename)}</span>
          </div>
          <div class="inline-pair" style="${cutoffDisabled ? "opacity:0.45;" : ""}" title="${escapeHtml(t("tipStageMinPrice"))}">
            <input class="input" style="width:72px;height:28px;" type="number" step="0.1" min="0" data-stage-field="min_price" value="${s.min_price}" ${cutoffDisabled ? "disabled" : ""} />
            <select class="select" style="flex:1;height:28px;" data-stage-field="min_price_unit" ${cutoffDisabled || getAvailableUnits().length <= 1 ? "disabled" : ""}>${buildUnitOptionsHtml(s.min_price_unit)}</select>
          </div>
          <label class="checkbox-label" title="${escapeHtml(t("tipStageHideBelow"))}">
            <input type="checkbox" data-stage-check="hide_below_min" ${hideChecked ? "checked" : ""} />
            <span>${escapeHtml(t("lblHideBelow"))}</span>
          </label>
          <div class="stage-row-actions">
            <button class="btn btn-sm" type="button" data-preview-stage="${escapeHtml(s.id)}" title="${escapeHtml(t("tipPreviewStageBtn"))}">${escapeHtml(t("btnPreview"))}</button>
            ${delBtnHtml}
          </div>
        </div>`;
      })
      .join("");
  }

  function renderAll() {
    applyStaticI18n();
    renderHeader();
    populateMarketFilters();
    renderMarketTable();
    populateTabletFilters();
    renderTabletsTable();
    populateRuleFilters();
    renderRulesTable();
    renderTiers();
    renderSettings();
    populateBulkBarOptions();
    updateBulkBarUI("market");
    updateBulkBarUI("tablets");
    updateBulkBarUI("rules");
    if ($("guideModal") && !$("guideModal").classList.contains("hidden")) {
      renderGuideModal();
    }
    if ($("minimapModal") && !$("minimapModal").classList.contains("hidden")) {
      renderMinimapModal();
    }
    if ($("updateConfirmModal") && !$("updateConfirmModal").classList.contains("hidden")) {
      syncReplaceSoundsUI();
    }
    applyReadOnlyLock();
    if (window.KaKaSelect) window.KaKaSelect.sync(document);
  }

  /* ---- Event Bindings ---- */
  function bindEvents() {
    // Top 3 tabs
    document.querySelectorAll(".nav-tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.activeTab = btn.dataset.tab;
        document.querySelectorAll(".nav-tab").forEach((b) => b.classList.toggle("active", b === btn));
        document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === `panel-${state.activeTab}`));
      });
    });

    // Workbench segmented subviews
    document.querySelectorAll(".seg-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.activeSubview = btn.dataset.subview;
        document.querySelectorAll(".seg-btn").forEach((b) => b.classList.toggle("active", b === btn));
        document.querySelectorAll(".subview").forEach((v) => v.classList.toggle("active", v.id === `subview-${state.activeSubview}`));
        $("workbenchInner").classList.toggle("wide-mode", state.activeSubview === "rules");
        if (window.KaKaSelect) window.KaKaSelect.sync(document);
      });
    });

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
          else renderRulesTable();
        });
      }
      if (tbody) {
        tbody.addEventListener("click", (e) => {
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
    bindTableSelection("rules", "rulesTableBody", "chkAllRules");

    // ---- Bulk Actions: Market ----
    const syncOverrideTierVisibility = (modeId, wrapId) => {
      const mEl = $(modeId);
      const wEl = $(wrapId);
      if (!mEl || !wEl) return;
      const showTier = mEl.value === "fixed_show" || mEl.value === "pin_tier";
      wEl.classList.toggle("hidden", !showTier);
      if (window.KaKaSelect) window.KaKaSelect.sync(mEl.parentElement);
    };
    $("bulkMarketMode").addEventListener("change", () => syncOverrideTierVisibility("bulkMarketMode", "bulkMarketTierWrap"));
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

    $("btnBulkMarketApply").addEventListener("click", () => {
      if (state.serverStopped || !state.selectedMarket.size) return;
      const mode = $("bulkMarketMode").value || "auto";
      const tierId = $("bulkMarketTier").value || (getSortedTiers()[0] && getSortedTiers()[0].id) || "";
      const count = state.selectedMarket.size;
      const modeLbl = getSelectedOptionLabel("bulkMarketMode");
      const tierLbl = mode === "fixed_show" || mode === "pin_tier" ? ` (${getSelectedOptionLabel("bulkMarketTier")})` : "";
      openConfirmDialog(
        t("confirmBulkEditTitle"),
        t("confirmBulkEditBody", { n: count, detail: `${modeLbl}${tierLbl}` }),
        t("btnConfirm"),
        () => {
          state.config.item_overrides = state.config.item_overrides || {};
          state.selectedMarket.forEach((eng) => {
            const prev = { ...(state.config.item_overrides[eng] || {}) };
            if (mode === "auto") {
              prev.mode = "auto";
              delete prev.tier_id;
              state.config.item_overrides[eng] = prev;
              cleanupMarketOverride(eng);
            } else {
              state.config.item_overrides[eng] = { ...prev, mode, tier_id: tierId };
            }
          });
          scheduleAutoSave();
          renderMarketTable();
          applyReadOnlyLock();
          showToast(t("toastBulkApplied", { n: count }), "success");
        }
      );
    });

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

    // ---- Bulk Actions: Rules ----
    $("btnBulkRuleClear").addEventListener("click", () => {
      state.selectedRules.clear();
      renderRulesTable();
    });
    const getSelectedRules = () => (state.config.rules || []).filter((r) => state.selectedRules.has(r.id));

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

    // Top-bar Reset All button (with 2-step confirmation)
    $("btnResetAll").addEventListener("click", () => {
      openConfirmDialog(t("confirmResetAllTitle"), t("confirmResetAllBody"), t("btnConfirmReset"), async () => {
        try {
          const res = await apiRequest("/api/reset", { method: "POST" });
          state.config = res.config;
          const gen = await apiRequest("/api/generate", {
            method: "POST",
            body: JSON.stringify({ config: state.config }),
          });
          if (gen.resolved_output_dir) state.resolvedOutputDir = gen.resolved_output_dir;
          renderAll();
          showToast(t("toastResetAll"), "success", 8000, true);
        } catch (err) {
          showToast(err.message, "error");
        }
      });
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

    // Refresh prices only (table top-right button, shares 5s rate limit, does not overwrite filter files)
    document.querySelectorAll(".js-refresh-prices").forEach((btn) => {
      btn.addEventListener("click", async () => {
        if (state.updating || state.serverStopped) return;
        if (state.autoSaveTimer) {
          clearTimeout(state.autoSaveTimer);
          state.autoSaveTimer = null;
        }
        state.updating = true;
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
          updateCooldownButton();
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

    // Tab lifecycle heartbeat & close auto-shutdown (F5 refreshes survive via server grace window)
    let tabLeaveSent = false;
    const sendTabHeartbeat = () => {
      if (state.serverStopped) return;
      fetch("/api/client-heartbeat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ client_id: state.tabClientId }),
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

    // Throttled user activity heartbeat (max 1 per 3 min on real interaction only)
    let lastPingAt = Date.now();
    const onUserActivity = () => {
      if (state.serverStopped) return;
      const now = Date.now();
      if (now - lastPingAt < 180000) return;
      lastPingAt = now;
      fetch("/api/ping", { method: "POST", body: "{}" }).catch(() => enterReadOnlyMode());
    };
    ["click", "keydown", "change"].forEach((evt) => document.addEventListener(evt, onUserActivity, { passive: true }));

    // Confirm modal actions
    $("confirmModalCancel").addEventListener("click", closeConfirmDialog);
    $("confirmModalOk").addEventListener("click", () => {
      const cb = state.confirmCallback;
      closeConfirmDialog();
      if (cb) cb();
    });

    // Market filters & overrides
    const discEl = $("discoveryBadges");
    if (discEl) {
      discEl.addEventListener("click", async (e) => {
        const ackBtn = e.target.closest("[data-ack-new]");
        if (ackBtn) {
          if (state.serverStopped) return;
          try {
            const res = await apiRequest("/api/ack-new-items", { method: "POST", body: "{}" });
            if (res.prices) state.prices = res.prices;
            const ovSel = $("marketOverrideFilter");
            if (ovSel && ovSel.value === "new") ovSel.value = "";
            renderAll();
            showToast(t("toastAckNew", { n: res.cleared || 0 }), "success");
          } catch (err) {
            showToast(err.message, "error");
          }
          return;
        }
        const pill = e.target.closest("[data-disc-filter]");
        if (!pill) return;
        const fval = pill.dataset.discFilter;
        // Jump to Market subview and apply filter
        const mktBtn = document.querySelector('.seg-btn[data-subview="market"]');
        if (mktBtn) mktBtn.click();
        const ovSel = $("marketOverrideFilter");
        if (ovSel) {
          ovSel.value = ovSel.value === fval ? "" : fval;
          if (window.KaKaSelect) window.KaKaSelect.syncOne(ovSel);
        }
        renderMarketTable();
        applyReadOnlyLock();
      });
    }

    $("marketTableBody").addEventListener("click", (e) => {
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
      const btn = e.target.closest("[data-promote-item]");
      if (!btn || btn.disabled || state.serverStopped) return;
      const eng = btn.dataset.promoteItem;
      const item = ((state.prices && state.prices.items) || []).find((x) => x.engname === eng);
      if (!item) return;
      const sortedTiers = getSortedTiers();
      const ov = (state.config.item_overrides || {})[eng] || { mode: "auto" };
      const tier = resolveEffectiveMarketTier(item, ov, sortedTiers) || {};
      const baseSoundMap = buildBaseSoundMap();
      const baseSoundPatterns = buildBaseSoundPatterns();
      const tierRank = new Map(sortedTiers.map((tr, i) => [tr.id, i]));
      const soundInfo = resolveMarketEffectiveSound(item, tier, ov, baseSoundMap, tierRank, baseSoundPatterns);
      const mmInfo = resolveMarketEffectiveMinimap(tier, ov, eng);
      const cls = item.inferred_class || "Stackable Currency";
      state.config.rules.unshift({
        id: `rule_custom_${Date.now()}`,
        order: 0,
        section: "新增独立规则",
        title: item.item_name || eng,
        action: "Show",
        price_mode: "fixed_show",
        is_market_linked: true,
        has_special_conditions: false,
        classes: [cls],
        base_types: [eng],
        base_type_exact: true,
        extra_conditions: [],
        stage_actions: buildAllStageActionsObj("Show"),
        stage_conditions: {},
        text_color: tier.text_color || "255 255 255",
        border_color: tier.border_color || "255 190 0",
        background_color: tier.background_color || "24 98 206 255",
        font_size: Number(tier.font_size) || 44,
        minimap_size: mmInfo.size,
        minimap_color: mmInfo.color,
        minimap_shape: mmInfo.shape,
        play_effect: tier.play_effect || "Yellow",
        sound_file: soundInfo.effectiveFile || "",
        sound_volume: soundInfo.effectiveFile ? Number(tier.sound_volume) || 300 : 0,
        disable_drop_sound: Boolean(soundInfo.effectiveFile),
      });
      scheduleAutoSave();
      renderHeader();
      populateRuleFilters();
      renderRulesTable();
      renderMarketTable();
      applyReadOnlyLock();
      showToast(t("toastAddedRule", { name: item.item_name || eng, cls }), "success", 5500, true);
    });

    ["marketSearch", "marketSourceFilter", "marketCategoryFilter", "marketTierFilter", "marketOverrideFilter"].forEach(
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
          state.config.item_overrides[eng] = prev;
          cleanupMarketOverride(eng);
        } else {
          state.config.item_overrides[eng] = {
            ...prev,
            mode,
            tier_id: prev.tier_id || (getSortedTiers()[1] || getSortedTiers()[0] || {}).id || "",
          };
        }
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
        renderMarketTable();
        applyReadOnlyLock();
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
        let msg = t("toastSyncBaseItemsOk", {
          total: sum.total || (state.baseItemsCatalog.items || []).length,
          added: sum.added_count || 0,
          updated: sum.updated_count || 0,
        });
        if (Array.isArray(sum.new_samples) && sum.new_samples.length > 0) {
          const sampleTxt = sum.new_samples.slice(0, 4).map((x) => x.zh || x.en).join("、");
          msg += state.lang === "en" ? ` (${sampleTxt}...)` : `：含 ${sampleTxt}${sum.added_count > 4 ? " 等" : ""}`;
        }
        if (Array.isArray(sum.sources_used) && sum.sources_used.length > 0) {
          msg += state.lang === "en" ? ` [${sum.sources_used.length} sources]` : `（已校验 ${sum.sources_used.length} 个数据源）`;
        }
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

    // Rules table delegated edits
    $("rulesTableBody").addEventListener("input", (e) => {
      const tr = e.target.closest("tr[data-rule-id]");
      if (!tr) return;
      const rule = state.config.rules.find((r) => r.id === tr.dataset.ruleId);
      if (!rule) return;

      if (e.target.dataset.ruleField) {
        const f = e.target.dataset.ruleField;
        rule[f] = f === "font_size" ? clampFontSize(e.target.value, 0) : e.target.value;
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
        } else {
          rule[f] = e.target.value;
        }
        scheduleAutoSave();
        if (f === "price_mode" || f === "sound_file") renderRulesTable();
      }
    });

    $("rulesTableBody").addEventListener("click", (e) => {
      const pill = e.target.closest("[data-rule-stage]");
      if (pill) {
        const rule = state.config.rules.find((r) => r.id === pill.dataset.ruleStage);
        if (!rule) return;
        rule.stage_actions = rule.stage_actions || {};
        rule.stage_actions[pill.dataset.stageId] = rule.stage_actions[pill.dataset.stageId] === "Show" ? "Hide" : "Show";
        scheduleAutoSave();
        renderRulesTable();
        return;
      }
      const minimapBtn = e.target.closest("[data-rule-minimap]");
      if (minimapBtn) {
        openMinimapModal({ kind: "rule", id: minimapBtn.dataset.ruleMinimap });
        return;
      }
      const editBtn = e.target.closest("[data-rule-edit-cond]");
      if (editBtn) {
        openRuleModal(editBtn.dataset.ruleEditCond);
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
        const colorsTab = document.querySelector('.nav-tab[data-tab="colors"]');
        if (colorsTab) colorsTab.click();
      }
    });

    // Three-dot floating row action menu (Move / Reset / Delete)
    $("ruleMenuMove").addEventListener("click", () => {
      const rid = state.menuRuleId;
      closeRuleRowMenu();
      if (rid) openMoveRuleModal(rid);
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

    // TAB 2: Tiers actions
    $("btnAddTier").addEventListener("click", () => {
      const avail = getAvailableUnits();
      const defUnit = avail.includes("d") ? "d" : avail[0];
      state.config.price_tiers.push({
        id: `tier_custom_${Date.now()}`,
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
      });
      scheduleAutoSave();
      renderTiers();
      populateMarketFilters();
    });

    $("btnResetTiers").addEventListener("click", () => {
      openConfirmDialog(t("confirmResetTiersTitle"), t("confirmResetTiersBody"), t("btnConfirm"), async () => {
        try {
          const res = await apiRequest("/api/reset-tiers", { method: "POST" });
          state.config.price_tiers = res.price_tiers;
          renderTiers();
          populateMarketFilters();
          renderMarketTable();
          renderTabletsTable();
          showToast(t("toastResetTiers"), "success");
        } catch (err) {
          showToast(err.message, "error");
        }
      });
    });

    $("tiersList").addEventListener("input", (e) => {
      const card = e.target.closest("[data-tier-idx]");
      if (!card) return;
      const tier = state.config.price_tiers[Number(card.dataset.tierIdx)];
      if (!tier) return;

      if (e.target.dataset.tierField) {
        const f = e.target.dataset.tierField;
        tier[f] =
          f === "max_value"
            ? e.target.value.trim() === ""
              ? null
              : Number(e.target.value)
            : f === "font_size"
            ? clampFontSize(e.target.value, 0)
            : f === "min_value"
            ? Number(e.target.value)
            : e.target.value;
      } else if (e.target.dataset.wheelField) {
        const f = e.target.dataset.wheelField;
        tier[f] = hexToRgbStr(e.target.value, f === "background_color" ? rgbStrAlpha(tier[f], 255) : null);
      } else if (e.target.dataset.tierAlpha) {
        const f = e.target.dataset.tierAlpha;
        tier[f] = hexToRgbStr(rgbStrToHex(tier[f], "#121216"), Number(e.target.value));
      }
      scheduleAutoSave();
      const preview = card.querySelector(".poe-drop");
      if (preview) {
        preview.setAttribute("style", renderDropStyle(tier, 0.36));
        const txt = formatTierPreviewText(tier);
        preview.textContent = txt;
        preview.title = txt;
      }
    });

    $("tiersList").addEventListener("change", (e) => {
      const card = e.target.closest("[data-tier-idx]");
      if (!card) return;
      const tier = state.config.price_tiers[Number(card.dataset.tierIdx)];
      if (!tier) return;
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
        renderTiers();
        renderMarketTable();
        renderTabletsTable();
      }
    });

    $("tiersList").addEventListener("click", (e) => {
      const card = e.target.closest("[data-tier-idx]");
      if (!card) return;
      const idx = Number(card.dataset.tierIdx);
      const tier = state.config.price_tiers[idx];
      if (!tier) return;

      const swatch = e.target.closest("[data-tier-swatch]");
      if (swatch) {
        const f = swatch.dataset.tierSwatch;
        const rgb = swatch.dataset.swatchRgb;
        tier[f] = f === "background_color" ? `${rgb} ${rgbStrAlpha(tier[f], 245)}` : rgb;
        scheduleAutoSave();
        renderTiers();
        renderMarketTable();
        renderTabletsTable();
        return;
      }

      const presetBtn = e.target.closest("[data-tier-preset]");
      if (presetBtn) {
        const preset = THEME_PRESETS[presetBtn.dataset.tierPreset];
        if (preset) {
          Object.assign(tier, preset);
          scheduleAutoSave();
          renderTiers();
          renderMarketTable();
          renderTabletsTable();
        }
        return;
      }

      const delBtn = e.target.closest("[data-tier-del]");
      if (delBtn) {
        if (state.config.price_tiers.length <= 1) return;
        const nm = state.lang === "en" ? tier.name_en || tier.name_zh : tier.name_zh;
        openConfirmDialog(t("confirmDeleteTierTitle"), t("confirmDeleteTierBody", { name: nm }), t("btnConfirmDelete"), () => {
          state.config.price_tiers.splice(idx, 1);
          scheduleAutoSave();
          renderTiers();
          populateMarketFilters();
          renderMarketTable();
          renderTabletsTable();
        });
        return;
      }

      const tierMinimapBtn = e.target.closest("[data-tier-minimap]");
      if (tierMinimapBtn) {
        openMinimapModal({ kind: "tier", id: tierMinimapBtn.dataset.tierMinimap });
        return;
      }

      const playBtn = e.target.closest("[data-play-sound]");
      if (playBtn) playSound(playBtn.dataset.playSound);
      const jumpBtn = e.target.closest("[data-jump-colors]");
      if (jumpBtn) {
        const colorsTab = document.querySelector('.nav-tab[data-tab="colors"]');
        if (colorsTab) colorsTab.click();
      }
    });

    // TAB 3: Simplified Settings
    $("outputDirInput").addEventListener("input", (e) => {
      state.config.output_dir = e.target.value.trim();
      scheduleAutoSave();
      const matched = state.detectedDirs.find((d) => d.path === state.config.output_dir);
      const disp = (matched && matched.resolved) || state.config.output_dir || state.resolvedOutputDir;
      $("resolvedOutputHint").textContent = t("resolvedOutputFmt", { path: disp || "-" });
    });

    $("quickDirs").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-quick-dir]");
      if (!btn) return;
      state.config.output_dir = btn.dataset.quickDir;
      scheduleAutoSave();
      renderSettings();
    });

    $("stagesList").addEventListener("change", (e) => {
      const row = e.target.closest("[data-stage-idx]");
      if (!row) return;
      const stage = state.config.stages[Number(row.dataset.stageIdx)];
      if (!stage) return;
      if (e.target.dataset.stageCheck) {
        stage[e.target.dataset.stageCheck] = e.target.checked;
        if (e.target.dataset.stageCheck === "hide_below_min") {
          renderSettings();
          applyReadOnlyLock();
        }
      } else if (e.target.dataset.stageField) {
        const f = e.target.dataset.stageField;
        stage[f] = f === "min_price" ? Number(e.target.value) : e.target.value;
      }
      scheduleAutoSave();
    });

    $("stagesList").addEventListener("click", async (e) => {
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
    if (btnAddStageEl) btnAddStageEl.addEventListener("click", openNewStageModal);
    $("newStageModalClose").addEventListener("click", closeNewStageModal);
    $("newStageCancel").addEventListener("click", closeNewStageModal);
    $("newStageModal").addEventListener("click", (e) => {
      if (e.target === $("newStageModal")) closeNewStageModal();
    });
    $("newStageNameInput").addEventListener("input", updateNewStageFilenamePreview);
    $("newStageTemplateSelect").addEventListener("change", () => {
      const tpl = getConfiguredStages().find((s) => s.id === $("newStageTemplateSelect").value);
      if (tpl) {
        $("newStageMinPrice").value = String(tpl.min_price ?? 0);
        $("newStageMinUnit").value = tpl.min_price_unit || "e";
        $("newStageHideBelow").checked = Boolean(tpl.hide_below_min);
        if (window.KaKaSelect) window.KaKaSelect.sync($("newStageModal"));
      }
    });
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
      const minPrice = Number($("newStageMinPrice").value || 0);
      const minUnit = $("newStageMinUnit").value || "e";
      const hideBelow = Boolean($("newStageHideBelow").checked);
      try {
        await saveConfigNow();
        const res = await apiRequest("/api/stages/create", {
          method: "POST",
          body: JSON.stringify({
            name,
            short_label: shortLabel,
            template_stage_id: tplId,
            min_price: Number.isNaN(minPrice) ? 0 : minPrice,
            min_price_unit: minUnit,
            hide_below_min: hideBelow,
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

    // Unified Rule Condition Builder Modal (supports both new rules & editing any existing rule with mixed AND/OR)
    $("ruleModalClose").addEventListener("click", closeRuleModal);
    $("ruleModalCancel").addEventListener("click", closeRuleModal);
    $("ruleModalSave").addEventListener("click", async () => {
      const body = $("ruleModalBody");
      // Auto-commit any typed manual BaseType text before saving
      body.querySelectorAll("[data-cb-bt-manual]").forEach((inp) => {
        const idx = Number(inp.dataset.cbBtManual);
        const mv = (inp.value || "").trim();
        if (mv && state.condBuilderRows[idx] && state.condBuilderRows[idx].type === "BaseType") {
          if (!state.condBuilderRows[idx].values.includes(mv)) {
            state.condBuilderRows[idx].values.push(mv);
          }
          inp.value = "";
        }
      });

      const cleanedRows = (state.condBuilderRows || []).filter(isCondRowNonEmpty).map((row, idx) => ({
        ...row,
        logic: idx === 0 ? "AND" : String(row.logic || "AND").toUpperCase() === "OR" ? "OR" : "AND",
        values: Array.isArray(row.values) ? [...row.values] : undefined,
      }));
      const branches = splitRowsIntoOrBranches(cleanedRows);
      if (!branches.length) {
        showToast(t("toastEmptyRuleGuard"), "warn", 5000, true);
        return;
      }

      const titleInput = body.querySelector("[data-unified-title]");
      const modeSel = body.querySelector("[data-unified-mode]");
      const chosenMode = (modeSel && modeSel.value) || "fixed_show";
      const existingRule = state.creatingNewRule
        ? null
        : (state.config.rules || []).find((r) => r.id === state.editingRuleId);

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

      // Compute legacy summary fields (classes, base_types, rarities, extra_conditions) for table search & market lookup
      const allBts = [];
      const allCls = [];
      const summaryExtra = [];
      let summaryExact = false;
      let summaryRarities = null;
      cleanedRows.forEach((row) => {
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

      const catalog = buildKnownBaseTypeCatalog();
      const catByEn = new Map(catalog.map((c) => [c.en, c]));
      const marketMap = buildMarketLookup();
      let ruleTitle = titleInput ? titleInput.value.trim() : "";
      if (!ruleTitle) {
        const firstBriefs = branches[0].slice(0, 3).map((r) => formatSingleCondRowBrief(r, marketMap, catByEn));
        ruleTitle = firstBriefs.join(" · ") + (branches.length > 1 ? (state.lang === "en" ? " (OR)" : " 等(或)") : "");
        if (!ruleTitle) ruleTitle = state.lang === "en" ? "Custom Rule" : "自定义规则";
      }

      const hasOr = branches.length > 1;
      const isMarketLinked = !hasOr && allBts.length > 0 && allBts.every((bt) => marketMap.has(bt));
      const nextSig = JSON.stringify(cleanedRows);
      const condsChanged = state.creatingNewRule || nextSig !== state.condBuilderInitialSig;

      if (state.creatingNewRule) {
        state.config.rules.unshift({
          id: `rule_custom_${Date.now()}`,
          order: 0,
          section: "自定义规则",
          title: ruleTitle,
          action: chosenMode === "fixed_hide" ? "Hide" : "Show",
          price_mode: chosenMode,
          is_market_linked: isMarketLinked,
          has_special_conditions: summaryExtra.length > 0 || hasOr,
          classes: allCls,
          base_types: allBts,
          base_type_exact: summaryExact,
          rarities: summaryRarities || [],
          extra_conditions: summaryExtra,
          condition_rows: cleanedRows,
          stage_actions: stageActs,
          stage_conditions: {},
          ...THEME_PRESETS.gold,
          font_size: 42,
          sound_file: "",
          sound_volume: 0,
          disable_drop_sound: false,
        });
        const secSel = $("ruleSectionFilter");
        if (secSel && secSel.value && secSel.value !== "自定义规则") secSel.value = "";
        if ($("ruleSearch") && $("ruleSearch").value) $("ruleSearch").value = "";
        populateRuleFilters();
        renderHeader();
      } else if (existingRule) {
        existingRule.title = ruleTitle;
        existingRule.price_mode = chosenMode;
        existingRule.stage_actions = stageActs;
        if (condsChanged) {
          existingRule.classes = allCls;
          existingRule.base_types = allBts;
          existingRule.base_type_exact = summaryExact;
          existingRule.rarities = summaryRarities || [];
          existingRule.extra_conditions = summaryExtra;
          existingRule.condition_rows = cleanedRows;
          existingRule.has_special_conditions = summaryExtra.length > 0 || hasOr;
          existingRule.is_market_linked = isMarketLinked;
          existingRule.stage_conditions = {};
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
      } else if (target.kind === "tier") {
        const tier = (state.config.price_tiers || []).find((tr) => tr.id === target.id);
        if (tier) {
          tier.minimap_size = nextSize;
          tier.minimap_color = nextColor;
          tier.minimap_shape = nextShape;
          scheduleAutoSave();
          renderTiers();
          renderMarketTable();
          renderTabletsTable();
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

  function renderUnifiedRuleEditor(rule, isNew) {
    const body = $("ruleModalBody");
    const stageNames = t("stageNames") || { campaign: "剧情", endgame: "异界", late: "后期", speed: "速刷", mf: "打宝" };
    const catalog = buildKnownBaseTypeCatalog();
    const catMap = new Map(catalog.map((c) => [c.en, c]));
    const marketMap = buildMarketLookup();
    const fullClasses = getFullClassCatalog();

    state.condBuilderRows = parseRuleToConditionRows(rule);
    if (!state.condBuilderRows.length) {
      state.condBuilderRows = [createDefaultCondRow("BaseType", "AND")];
    }
    state.condBuilderInitialSig = JSON.stringify(state.condBuilderRows.filter(isCondRowNonEmpty));

    const curMode = isNew ? "fixed_show" : rule.price_mode || "stage_default";
    const configuredStages = getConfiguredStages();
    const curStageActs = rule.stage_actions || buildAllStageActionsObj("Show");
    const hasStageCondOverrides =
      !isNew && rule.stage_conditions && Object.keys(rule.stage_conditions).some((k) => Array.isArray(rule.stage_conditions[k]) && rule.stage_conditions[k].length);

    const stageChecksHtml = configuredStages
      .map((st) => {
        const checked = (curStageActs[st.id] || "Show") === "Show";
        return `<label class="rarity-chk-item"><input type="checkbox" data-unified-stage-chk="${escapeHtml(st.id)}" ${checked ? "checked" : ""} /><span>${escapeHtml(getStageDisplayName(st))}</span></label>`;
      })
      .join("");

    body.innerHTML = `
      <div class="custom-grid-2">
        <div class="ctrl">
          <label>${escapeHtml(t("lblCustomRuleName"))}</label>
          <input class="input" type="text" data-unified-title="1" placeholder="${escapeHtml(t("phCustomRuleName"))}" value="${escapeHtml(
            isNew ? "" : rule.title || ""
          )}" />
        </div>
        <div class="ctrl">
          <label>${escapeHtml(t("lblCustomMode"))}</label>
          <select class="select" data-unified-mode="1">
            <option value="fixed_show" ${curMode === "fixed_show" ? "selected" : ""}>${escapeHtml(t("modeFixedShow"))}</option>
            <option value="stage_default" ${curMode === "stage_default" ? "selected" : ""}>${escapeHtml(t("modeStageDefault"))}</option>
            <option value="fixed_hide" ${curMode === "fixed_hide" ? "selected" : ""}>${escapeHtml(t("modeFixedHide"))}</option>
            <option value="auto" ${curMode === "auto" ? "selected" : ""}>${escapeHtml(t("modeAuto"))}</option>
          </select>
        </div>
      </div>

      <div id="unifiedStagesRow" class="ctrl ${curMode === "stage_default" ? "" : "hidden"}">
        <label>${escapeHtml(t("lblCustomStages"))}</label>
        <div class="rarity-checks">${stageChecksHtml}</div>
      </div>

      ${hasStageCondOverrides ? `<div class="cond-builder-note">${escapeHtml(t("condStageOverrideNote"))}</div>` : ""}

      <div class="cond-builder-head">
        <label style="margin:0;font-weight:600;color:var(--text-primary);font-size:12.5px;">${escapeHtml(t("condBuilderHeader"))}</label>
        <div style="display:flex;align-items:center;gap:8px;">
          <span class="count-label" id="customCatalogCountBadge">${escapeHtml(
            t("lblCatalogCountFmt", {
              n: catalog.length,
              u: ((state.baseItemsCatalog && state.baseItemsCatalog.uniques) || []).length,
            })
          )}</span>
          <button class="btn btn-sm" type="button" data-sync-base-items="1" title="${escapeHtml(t("tipSyncBaseItems"))}">${escapeHtml(t("btnSyncInline"))}</button>
        </div>
      </div>

      <div class="cond-rows-list" id="condBuilderList"></div>

      <div class="cond-add-row-wrap">
        <button class="btn btn-sm btn-primary" type="button" id="btnAddCondRow" title="${escapeHtml(t("tipAddCondRow"))}">${escapeHtml(t("btnAddCondRow"))}</button>
      </div>

      <div class="cond-preview-box" id="condBuilderPreview"></div>
    `;

    const modeSel = body.querySelector("[data-unified-mode]");
    const stagesRow = $("unifiedStagesRow");
    if (modeSel && stagesRow) {
      modeSel.addEventListener("change", () => {
        stagesRow.classList.toggle("hidden", modeSel.value !== "stage_default");
      });
    }

    const updatePreview = () => {
      const box = $("condBuilderPreview");
      if (!box) return;
      const latestCatMap = new Map(buildKnownBaseTypeCatalog().map((c) => [c.en, c]));
      const branches = splitRowsIntoOrBranches(state.condBuilderRows);
      if (!branches.length) {
        box.innerHTML = `<span style="color:var(--text-muted);">${escapeHtml(t("condPreviewEmpty"))}</span>`;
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
      box.innerHTML = `<div><strong>${escapeHtml(t("condPreviewTitle"))}</strong>${branchStrs.join(orWord)}</div>${subHtml}`;
    };

    const buildTypeOptionsHtml = (selectedType) => {
      const typeLabels = t("condTypeLabels") || {};
      return COND_TYPE_ORDER.map(
        (tp) => `<option value="${tp}" ${tp === selectedType ? "selected" : ""}>${escapeHtml(typeLabels[tp] || tp)}</option>`
      ).join("");
    };

    const buildValueEditorHtml = (row, idx, latestCatMap) => {
      if (row.type === "BaseType") {
        const chipsHtml = (row.values || []).length
          ? row.values
              .map((bt) => {
                const info = latestCatMap.get(bt);
                const lbl = info && info.zh && info.zh !== bt ? `${info.zh} (${bt})` : bt;
                return `<span class="custom-bt-chip">${escapeHtml(lbl)}<button type="button" data-cb-rm-bt="${idx}" data-val="${escapeHtml(bt)}" title="${state.lang === "en" ? "Remove" : "移除"}">×</button></span>`;
              })
              .join("")
          : `<span class="custom-chip-empty">${escapeHtml(t("condNoBasePicked"))}</span>`;
        return `
          <div class="item-combo-wrap">
            <input class="input" type="search" autocomplete="off" data-cb-bt-search="${idx}" placeholder="${escapeHtml(t("condPickBasePh"))}" />
            <div class="item-combo-dropdown hidden" id="cbBtDropdown_${idx}"></div>
          </div>
          <div class="custom-chip-list">${chipsHtml}</div>
          <div class="cond-val-inline">
            <input class="input" style="flex:1;min-width:160px;height:26px;font-size:12px;" type="text" data-cb-bt-manual="${idx}" placeholder="${escapeHtml(t("condManualBasePh"))}" />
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
        const chipsHtml = (row.values || []).length
          ? row.values
              .map((cl) => {
                const zh = POE2_CLASS_ZH_MAP.get(cl);
                const lbl = state.lang === "en" || !zh ? cl : `${zh} (${cl})`;
                return `<span class="custom-bt-chip">${escapeHtml(lbl)}<button type="button" data-cb-rm-cls="${idx}" data-val="${escapeHtml(cl)}" title="${state.lang === "en" ? "Remove" : "移除"}">×</button></span>`;
              })
              .join("")
          : `<span class="custom-chip-empty">${escapeHtml(t("condNoClassPicked"))}</span>`;
        return `
          <select class="select" data-cb-cls-pick="${idx}">${clsOpts}</select>
          <div class="custom-chip-list">${chipsHtml}</div>`;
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
        return `
          <div class="cond-val-inline">
            <select class="select" style="width:72px;" data-cb-op="${idx}">
              ${NUMERIC_OPS.map((o) => `<option value="${o.val}" ${curOp === o.val ? "selected" : ""}>${o.label}</option>`).join("")}
            </select>
            <input class="input" style="width:76px;text-align:center;" type="number" min="1" max="8" step="1" data-cb-mod-count="${idx}" placeholder="${escapeHtml(t("condModCountPh"))}" value="${escapeHtml(row.count ?? "")}" />
            <input class="input" style="flex:1;min-width:170px;" type="text" data-cb-mod-names="${idx}" placeholder="${escapeHtml(t("condModNamesPh"))}" value="${escapeHtml(row.mods || "")}" />
          </div>`;
      }

      if (row.type === "Raw") {
        return `<input class="input" type="text" data-cb-raw="${idx}" placeholder="${escapeHtml(t("condRawPh"))}" value="${escapeHtml(row.value || "")}" />`;
      }

      // Numeric condition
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
      const latestCatMap = new Map(buildKnownBaseTypeCatalog().map((c) => [c.en, c]));
      listEl.innerHTML = state.condBuilderRows
        .map((row, idx) => {
          const isOr = idx > 0 && row.logic === "OR";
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
            <div class="cond-row-card ${isOr ? "is-or-start" : ""}" data-cb-row="${idx}">
              <div class="cond-logic-cell">${logicHtml}</div>
              <div>
                <select class="select" data-cb-type="${idx}">${buildTypeOptionsHtml(row.type)}</select>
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
      const logicBtn = e.target.closest("[data-cb-logic]");
      if (logicBtn) {
        const idx = Number(logicBtn.dataset.cbLogic);
        if (state.condBuilderRows[idx]) {
          state.condBuilderRows[idx].logic = logicBtn.dataset.logicVal === "OR" ? "OR" : "AND";
          renderRows();
        }
        return;
      }
      const delBtn = e.target.closest("[data-cb-del]");
      if (delBtn) {
        const idx = Number(delBtn.dataset.cbDel);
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
          state.condBuilderRows[idx].values = (state.condBuilderRows[idx].values || []).filter((x) => x !== val);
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
      const en = opt.dataset.comboEn;
      if (en && !row.values.includes(en)) row.values.push(en);
      // If picking a Unique by name, auto-ensure Rarity == Unique in the current AND branch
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
          if (!state.condBuilderRows[idx].values.includes(v)) state.condBuilderRows[idx].values.push(v);
          renderRows();
        }
      }
    });

    listEl.addEventListener("input", (e) => {
      if (e.target.dataset.cbBtSearch !== undefined) {
        renderBaseTypeCombo(Number(e.target.dataset.cbBtSearch), e.target);
        return;
      }
      if (e.target.dataset.cbNum !== undefined) {
        const idx = Number(e.target.dataset.cbNum);
        if (state.condBuilderRows[idx]) {
          state.condBuilderRows[idx].value = e.target.value === "" ? "" : Number(e.target.value);
          updatePreview();
        }
        return;
      }
      if (e.target.dataset.cbModCount !== undefined) {
        const idx = Number(e.target.dataset.cbModCount);
        if (state.condBuilderRows[idx]) {
          state.condBuilderRows[idx].count = e.target.value === "" ? "" : Number(e.target.value);
          updatePreview();
        }
        return;
      }
      if (e.target.dataset.cbModNames !== undefined) {
        const idx = Number(e.target.dataset.cbModNames);
        if (state.condBuilderRows[idx]) {
          state.condBuilderRows[idx].mods = e.target.value;
          updatePreview();
        }
        return;
      }
      if (e.target.dataset.cbRaw !== undefined) {
        const idx = Number(e.target.dataset.cbRaw);
        if (state.condBuilderRows[idx]) {
          state.condBuilderRows[idx].value = e.target.value;
          updatePreview();
        }
      }
    });

    listEl.addEventListener("change", (e) => {
      if (e.target.dataset.cbType !== undefined) {
        const idx = Number(e.target.dataset.cbType);
        const prevLogic = idx === 0 ? "AND" : state.condBuilderRows[idx]?.logic || "AND";
        state.condBuilderRows[idx] = createDefaultCondRow(e.target.value, prevLogic);
        renderRows();
        return;
      }
      if (e.target.dataset.cbOp !== undefined) {
        const idx = Number(e.target.dataset.cbOp);
        if (state.condBuilderRows[idx]) {
          state.condBuilderRows[idx].op = e.target.value;
          updatePreview();
        }
        return;
      }
      if (e.target.dataset.cbBool !== undefined) {
        const idx = Number(e.target.dataset.cbBool);
        if (state.condBuilderRows[idx]) {
          state.condBuilderRows[idx].value = e.target.value;
          updatePreview();
        }
        return;
      }
      if (e.target.dataset.cbBtExact !== undefined) {
        const idx = Number(e.target.dataset.cbBtExact);
        if (state.condBuilderRows[idx]) {
          state.condBuilderRows[idx].exact = e.target.checked;
          updatePreview();
        }
        return;
      }
      if (e.target.dataset.cbClsPick !== undefined) {
        const idx = Number(e.target.dataset.cbClsPick);
        const v = e.target.value;
        if (v && state.condBuilderRows[idx]) {
          if (!state.condBuilderRows[idx].values.includes(v)) state.condBuilderRows[idx].values.push(v);
          renderRows();
        }
        return;
      }
      if (e.target.dataset.cbRarity !== undefined) {
        const idx = Number(e.target.dataset.cbRarity);
        if (state.condBuilderRows[idx]) {
          const checked = [];
          listEl.querySelectorAll(`[data-cb-rarity="${idx}"]`).forEach((cb) => {
            if (cb.checked) checked.push(cb.value);
          });
          state.condBuilderRows[idx].values = checked;
          updatePreview();
        }
      }
    });

    const btnAddRow = $("btnAddCondRow");
    if (btnAddRow) {
      btnAddRow.addEventListener("click", () => {
        // Pick a smart default type not already present in the current trailing branch
        const existingTypes = new Set(state.condBuilderRows.map((r) => r.type));
        const candidates = ["BaseType", "ItemLevel", "Rarity", "Quality", "StackSize", "Class", "Sockets", "Corrupted"];
        const nextType = candidates.find((c) => !existingTypes.has(c)) || "ItemLevel";
        state.condBuilderRows.push(createDefaultCondRow(nextType, "AND"));
        renderRows();
      });
    }

    const inlineSyncBtn = body.querySelector("[data-sync-base-items]");
    if (inlineSyncBtn && typeof window.__kakaSyncBaseItems === "function") {
      inlineSyncBtn.addEventListener("click", () => {
        window.__kakaSyncBaseItems(inlineSyncBtn, () => {
          const updatedCat = buildKnownBaseTypeCatalog();
          const badge = $("customCatalogCountBadge");
          if (badge) {
            badge.textContent = t("lblCatalogCountFmt", {
              n: updatedCat.length,
              u: ((state.baseItemsCatalog && state.baseItemsCatalog.uniques) || []).length,
            });
          }
          renderRows();
        });
      });
    }

    renderRows();
    if (window.KaKaSelect) window.KaKaSelect.sync(body);
  }

  function openNewCustomRuleModal() {
    state.creatingNewRule = true;
    state.editingRuleId = null;
    $("ruleModalTitle").textContent = t("modalNewRuleTitle");
    renderUnifiedRuleEditor({ title: "", classes: [], base_types: [], extra_conditions: [] }, true);
    $("ruleModal").classList.remove("hidden");
  }

  function openRuleModal(ruleId) {
    const rule = state.config.rules.find((r) => r.id === ruleId);
    if (!rule) return;
    state.creatingNewRule = false;
    state.editingRuleId = ruleId;
    $("ruleModalTitle").textContent = `${t("modalEditCondTitle")} · ${rule.title || rule.id}`;
    renderUnifiedRuleEditor(rule, false);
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
    if (state.serverStopped) return;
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

  function closeRuleModal() {
    state.creatingNewRule = false;
    state.editingRuleId = null;
    state.condBuilderRows = [];
    state.condBuilderInitialSig = "";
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

  function openNewStageModal() {
    if (state.serverStopped) return;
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
    // Default template to 'mf' or last stage
    const defTpl = stagesArr.find((s) => s.id === "mf") || stagesArr[stagesArr.length - 1];
    if (defTpl) {
      tplSel.value = defTpl.id;
      $("newStageMinPrice").value = String(defTpl.min_price ?? 0);
      $("newStageMinUnit").innerHTML = buildUnitOptionsHtml(defTpl.min_price_unit || "e");
      $("newStageHideBelow").checked = Boolean(defTpl.hide_below_min);
    } else {
      $("newStageMinPrice").value = "0";
      $("newStageMinUnit").innerHTML = buildUnitOptionsHtml("e");
      $("newStageHideBelow").checked = false;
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
    if (state.serverStopped || state.updating) return;
    syncReplaceSoundsUI();
    $("updateConfirmModal").classList.remove("hidden");
  }

  function closeUpdateConfirmModal() {
    const modal = $("updateConfirmModal");
    if (modal) modal.classList.add("hidden");
  }

  async function executeUpdatePricesAndGenerate() {
    if (state.updating || state.serverStopped) return;
    if (state.autoSaveTimer) {
      clearTimeout(state.autoSaveTimer);
      state.autoSaveTimer = null;
    }
    state.updating = true;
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
      const discNew =
        Number(((state.prices && state.prices.discovery) || {}).new_market_count || 0) +
        Number(((state.prices && state.prices.discovery) || {}).new_tablet_count || 0);
      let updMsg =
        discNew > 0
          ? t("toastUpdatedWithNew", { items: state.prices.item_count || 0, newN: discNew, n: res.generation.files.length })
          : t("toastUpdated", { items: state.prices.item_count || 0, n: res.generation.files.length });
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
      updateCooldownButton();
    }
  }

  /* ---- Minimap Icon Visual Picker Modal ---- */
  function openMinimapModal(target) {
    if (state.serverStopped || !target) return;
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
    } else if (target.kind === "tier") {
      const tier = (state.config.price_tiers || []).find((tr) => tr.id === target.id);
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
    } else if (target.kind === "bulk_rules") {
      titleSuffix = t("bulkSelectedFmt", { n: state.selectedRules.size });
      state.minimapDraft = { size: "1", color: "Yellow", shape: "Star" };
    }
    const inheritBtn = $("minimapModalResetInherit");
    if (inheritBtn) {
      inheritBtn.classList.toggle("hidden", target.kind !== "market_item" && target.kind !== "bulk_market");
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
      state.rateLimit = data.rate_limit || { allowed: true, remaining_seconds: 0 };
      state.dropdowns = data.dropdown_options;
      state.soundFiles = data.sound_files || [];
      state.categoryDefaultSounds = data.category_default_sounds || {};
      state.valueTieredVoiceCategories = new Set(data.value_tiered_voice_categories || []);
      state.detectedDirs = data.detected_dirs || [];
      state.resolvedOutputDir = data.resolved_output_dir || "";
      state.licenseText = data.license_text || "";
      if (!localStorage.getItem("kaka_lang") && state.config.language) {
        state.lang = state.config.language;
      }
      bindEvents();
      renderAll();
      initColumnResizers();
      startCooldownTicker();
      // Optional URL query deep-link (?tab=colors / ?subview=rules / ?subview=stages)
      const params = new URLSearchParams(window.location.search);
      const qTab = params.get("tab");
      if (qTab) {
        const tabBtn = document.querySelector(`.nav-tab[data-tab="${qTab}"]`);
        if (tabBtn) tabBtn.click();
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
