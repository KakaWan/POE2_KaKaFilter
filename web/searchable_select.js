/* Unified Searchable Select Component (supports Chinese char, Pinyin initials, & English matching) */
(() => {
  "use strict";

  const PY_BOUNDARIES = [
    ["a", "啊"], ["b", "芭"], ["c", "擦"], ["d", "搭"], ["e", "蛾"], ["f", "发"],
    ["g", "噶"], ["h", "哈"], ["j", "击"], ["k", "喀"], ["l", "垃"], ["m", "妈"],
    ["n", "拿"], ["o", "哦"], ["p", "啪"], ["q", "期"], ["r", "然"], ["s", "撒"],
    ["t", "塌"], ["w", "挖"], ["x", "昔"], ["y", "压"], ["z", "匝"],
  ];

  const zhCollator = typeof Intl !== "undefined" && Intl.Collator ? new Intl.Collator("zh-CN") : null;
  const charCache = new Map();
  const strInitialsCache = new Map();

  function getCharInitial(ch) {
    if (/[a-zA-Z0-9]/.test(ch)) return ch.toLowerCase();
    if (!/[\u4e00-\u9fff]/.test(ch)) return "";
    if (charCache.has(ch)) return charCache.get(ch);
    let res = "";
    if (zhCollator && zhCollator.compare(ch, "啊") >= 0) {
      for (let i = PY_BOUNDARIES.length - 1; i >= 0; i--) {
        if (zhCollator.compare(ch, PY_BOUNDARIES[i][1]) >= 0) {
          res = PY_BOUNDARIES[i][0];
          break;
        }
      }
    }
    charCache.set(ch, res);
    return res;
  }

  function getPinyinInitials(str) {
    const key = String(str || "");
    if (strInitialsCache.has(key)) return strInitialsCache.get(key);
    let out = "";
    for (const ch of key) {
      out += getCharInitial(ch);
    }
    if (strInitialsCache.size > 4000) strInitialsCache.clear();
    strInitialsCache.set(key, out);
    return out;
  }

  function getWordInitials(str) {
    return String(str || "")
      .split(/[\s\-_./()[\]]+/)
      .filter(Boolean)
      .map((w) => getCharInitial(w[0]))
      .join("");
  }

  function scoreOptionMatch(label, value, rawQuery) {
    const q = String(rawQuery || "").trim().toLowerCase();
    if (!q) return 100;
    const lblLow = String(label || "").toLowerCase();
    const valLow = String(value || "").toLowerCase();
    const py = getPinyinInitials(label);
    const wi = getWordInitials(label);

    if (lblLow.startsWith(q)) return 95;
    if (py.startsWith(q) || wi.startsWith(q)) return 85;
    if (valLow.startsWith(q)) return 80;
    if (lblLow.includes(q)) return 65;
    if (py.includes(q) || wi.includes(q)) return 55;
    if (valLow.includes(q)) return 45;
    return -1;
  }

  let portal = null;
  let searchInput = null;
  let listEl = null;
  let activeSelect = null;
  let activeTrigger = null;
  let currentItems = [];
  let highlightIdx = -1;
  let syncScheduled = false;
  let isSyncing = false;
  let lazyProvider = null;
  const dirtySelects = new Set();
  const dirtyRoots = new Set();

  function setLazyProvider(fn) {
    lazyProvider = typeof fn === "function" ? fn : null;
  }

  function getPlaceholderText() {
    const lang = document.documentElement.lang === "en" ? "en" : "zh";
    const dict = window.KAKA_I18N && window.KAKA_I18N[lang];
    return (dict && dict.selectSearchPlaceholder) || (lang === "en" ? "Type initials or search..." : "搜索 / 输入首字母...");
  }

  function getEmptyText() {
    const lang = document.documentElement.lang === "en" ? "en" : "zh";
    const dict = window.KAKA_I18N && window.KAKA_I18N[lang];
    return (dict && dict.selectNoMatch) || (lang === "en" ? "No matches" : "无匹配项");
  }

  function ensurePortal() {
    if (portal) return portal;
    portal = document.createElement("div");
    portal.id = "kkSelectPortal";
    portal.className = "kk-select-popover hidden";
    portal.innerHTML = `
      <div class="kk-select-search-wrap">
        <input type="search" class="kk-select-search" autocomplete="off" spellcheck="false" />
      </div>
      <div class="kk-select-list" role="listbox"></div>
    `;
    document.body.appendChild(portal);
    searchInput = portal.querySelector(".kk-select-search");
    listEl = portal.querySelector(".kk-select-list");

    searchInput.addEventListener("input", () => renderOptions(searchInput.value));
    searchInput.addEventListener("keydown", (e) => {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        moveHighlight(1);
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        moveHighlight(-1);
      } else if (e.key === "Enter") {
        e.preventDefault();
        if (highlightIdx >= 0 && currentItems[highlightIdx]) {
          selectValue(currentItems[highlightIdx].value);
        }
      } else if (e.key === "Escape") {
        e.preventDefault();
        const trig = activeTrigger;
        close();
        if (trig) trig.focus();
      }
    });

    listEl.addEventListener("mousedown", (e) => {
      const optEl = e.target.closest(".kk-select-option");
      if (!optEl || optEl.classList.contains("disabled")) return;
      e.preventDefault();
      selectValue(optEl.dataset.value);
    });

    document.addEventListener("mousedown", (e) => {
      if (!portal || portal.classList.contains("hidden")) return;
      if (portal.contains(e.target)) return;
      if (activeTrigger && activeTrigger.contains(e.target)) return;
      close();
    });

    window.addEventListener("resize", () => {
      if (activeTrigger) positionPortal(activeTrigger);
    });

    window.addEventListener(
      "scroll",
      (e) => {
        if (!portal || portal.classList.contains("hidden")) return;
        if (portal.contains(e.target)) return;
        close();
      },
      true
    );

    return portal;
  }

  function escapeHtml(str) {
    return String(str ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  function moveHighlight(delta) {
    if (!currentItems.length) return;
    highlightIdx = (highlightIdx + delta + currentItems.length) % currentItems.length;
    const nodes = listEl.querySelectorAll(".kk-select-option");
    nodes.forEach((n, i) => n.classList.toggle("highlighted", i === highlightIdx));
    if (nodes[highlightIdx]) {
      nodes[highlightIdx].scrollIntoView({ block: "nearest" });
    }
  }

  function renderOptions(query) {
    if (!activeSelect) return;
    const curVal = activeSelect.value;
    const scored = [];
    Array.from(activeSelect.options).forEach((opt, idx) => {
      const score = scoreOptionMatch(opt.textContent || "", opt.value, query);
      if (score >= 0) {
        scored.push({
          value: opt.value,
          label: opt.textContent || "",
          disabled: opt.disabled,
          selected: opt.value === curVal,
          score,
          idx,
        });
      }
    });

    if (query && query.trim()) {
      scored.sort((a, b) => b.score - a.score || a.idx - b.idx);
    }

    currentItems = scored;
    if (!scored.length) {
      highlightIdx = -1;
      listEl.innerHTML = `<div class="kk-select-empty">${escapeHtml(getEmptyText())}</div>`;
      return;
    }

    const selIdx = scored.findIndex((x) => x.selected);
    highlightIdx = query && query.trim() ? 0 : selIdx >= 0 ? selIdx : 0;

    listEl.innerHTML = scored
      .map(
        (item, i) =>
          `<div class="kk-select-option${item.selected ? " selected" : ""}${i === highlightIdx ? " highlighted" : ""}${
            item.disabled ? " disabled" : ""
          }" role="option" data-value="${escapeHtml(item.value)}" title="${escapeHtml(item.label)}">${escapeHtml(
            item.label
          )}</div>`
      )
      .join("");

    const activeNode = listEl.querySelector(".kk-select-option.highlighted");
    if (activeNode) activeNode.scrollIntoView({ block: "nearest" });
  }

  function positionPortal(trigger) {
    const rect = trigger.getBoundingClientRect();
    const minW = Math.max(rect.width, 196);
    const maxW = Math.min(Math.max(minW, 300), window.innerWidth - 16);
    portal.style.minWidth = `${minW}px`;
    portal.style.maxWidth = `${maxW}px`;

    const estH = Math.min(portal.offsetHeight || 280, 310);
    const spaceBelow = window.innerHeight - rect.bottom - 10;
    const spaceAbove = rect.top - 10;
    const openUp = spaceBelow < Math.min(estH, 210) && spaceAbove > spaceBelow;

    let left = rect.left;
    if (left + minW > window.innerWidth - 8) {
      left = Math.max(8, window.innerWidth - minW - 8);
    }
    portal.style.left = `${Math.round(left)}px`;

    if (openUp) {
      portal.style.top = "auto";
      portal.style.bottom = `${Math.round(window.innerHeight - rect.top + 4)}px`;
    } else {
      portal.style.bottom = "auto";
      portal.style.top = `${Math.round(rect.bottom + 4)}px`;
    }
  }

  function open(selectEl, trigger) {
    if (selectEl.disabled) return;
    ensurePortal();
    if (activeSelect === selectEl && !portal.classList.contains("hidden")) {
      close();
      return;
    }
    if (activeTrigger) activeTrigger.classList.remove("open");
    activeSelect = selectEl;
    activeTrigger = trigger;
    trigger.classList.add("open");

    if (lazyProvider && selectEl.dataset.lazyOptions && !selectEl.dataset.lazyHydrated) {
      isSyncing = true;
      try {
        lazyProvider(selectEl);
        selectEl.dataset.lazyHydrated = "1";
      } finally {
        isSyncing = false;
      }
    }

    searchInput.placeholder = getPlaceholderText();
    searchInput.value = "";
    portal.classList.remove("hidden");
    renderOptions("");
    positionPortal(trigger);
    requestAnimationFrame(() => {
      if (searchInput && !portal.classList.contains("hidden")) {
        searchInput.focus();
      }
    });
  }

  function close() {
    if (portal) portal.classList.add("hidden");
    if (activeTrigger) activeTrigger.classList.remove("open");
    activeSelect = null;
    activeTrigger = null;
    currentItems = [];
    highlightIdx = -1;
  }

  function selectValue(val) {
    const sel = activeSelect;
    const trig = activeTrigger;
    if (!sel) return;
    const changed = sel.value !== val;
    sel.value = val;
    syncOne(sel);
    close();
    if (changed) {
      sel.dispatchEvent(new Event("input", { bubbles: true }));
      sel.dispatchEvent(new Event("change", { bubbles: true }));
    }
    if (trig && document.contains(trig)) trig.focus();
  }

  function syncOne(selectEl) {
    if (!selectEl || selectEl.tagName !== "SELECT") return;
    if (selectEl.dataset && selectEl.dataset.nativeSelect) return;
    const prevSyncing = isSyncing;
    isSyncing = true;
    try {
      if (!selectEl.classList.contains("kk-select-native")) {
        selectEl.classList.add("kk-select-native");
      }

      let trigger = selectEl._kkTrigger;
      if (!trigger || trigger.previousSibling !== selectEl) {
        if (selectEl.nextElementSibling && selectEl.nextElementSibling.classList.contains("kk-select-trigger")) {
          trigger = selectEl.nextElementSibling;
        } else {
          trigger = document.createElement("button");
          trigger.type = "button";
          trigger.className = "kk-select-trigger";
          trigger.innerHTML = `<span class="kk-select-label"></span><span class="kk-select-caret" aria-hidden="true"></span>`;
          selectEl.insertAdjacentElement("afterend", trigger);
          trigger.addEventListener("click", (e) => {
            e.preventDefault();
            e.stopPropagation();
            open(selectEl, trigger);
          });
          trigger.addEventListener("keydown", (e) => {
            if (e.key === "Enter" || e.key === " " || e.key === "ArrowDown") {
              e.preventDefault();
              open(selectEl, trigger);
            }
          });
        }
        selectEl._kkTrigger = trigger;
      }

      // Mirror semantic & sizing classes/inline styles from backing <select>
      const isCell = selectEl.classList.contains("select-cell");
      trigger.classList.toggle("kk-select-cell", isCell);
      trigger.classList.toggle("mode-auto", selectEl.classList.contains("mode-auto"));
      trigger.classList.toggle("mode-stage-select", selectEl.classList.contains("mode-stage-select"));
      trigger.classList.toggle("mode-fixed-show", selectEl.classList.contains("mode-fixed-show"));
      trigger.classList.toggle("mode-fixed-hide", selectEl.classList.contains("mode-fixed-hide"));
      trigger.classList.toggle("sound-custom-override", selectEl.classList.contains("sound-custom-override"));
      trigger.classList.toggle("sound-muted-override", selectEl.classList.contains("sound-muted-override"));
      const dis = Boolean(selectEl.disabled);
      if (trigger.disabled !== dis) trigger.disabled = dis;

      const st = selectEl.style;
      if (trigger.style.width !== (st.width || "")) trigger.style.width = st.width || "";
      if (trigger.style.minWidth !== (st.minWidth || "")) trigger.style.minWidth = st.minWidth || "";
      if (trigger.style.maxWidth !== (st.maxWidth || "")) trigger.style.maxWidth = st.maxWidth || "";
      if (trigger.style.flex !== (st.flex || "")) trigger.style.flex = st.flex || "";
      if (trigger.style.height !== (st.height || "")) trigger.style.height = st.height || "";

      const selectedOpt = selectEl.selectedOptions && selectEl.selectedOptions[0];
      const labelText =
        (selectedOpt ? selectedOpt.textContent : selectEl.options[0] ? selectEl.options[0].textContent : "") || "";
      const lblSpan = trigger.firstElementChild;
      if (lblSpan && lblSpan.textContent !== labelText) lblSpan.textContent = labelText;
      const nextTitle = selectEl.title || labelText || "";
      if (trigger.title !== nextTitle) trigger.title = nextTitle;
    } finally {
      isSyncing = prevSyncing;
    }
  }

  function sync(root = document) {
    if (!root || !root.querySelectorAll) return;
    const prevSyncing = isSyncing;
    isSyncing = true;
    try {
      const selects = root.querySelectorAll("select");
      for (let i = 0; i < selects.length; i++) {
        syncOne(selects[i]);
      }
      if (activeSelect && !document.contains(activeSelect)) {
        close();
      }
    } finally {
      isSyncing = prevSyncing;
    }
  }

  function syncNodes(nodes) {
    if (!nodes || !nodes.length) return;
    const prevSyncing = isSyncing;
    isSyncing = true;
    try {
      for (let i = 0; i < nodes.length; i++) {
        const node = nodes[i];
        if (!node || node.nodeType !== 1) continue;
        if (node.tagName === "SELECT") {
          syncOne(node);
        } else if (node.querySelectorAll) {
          const selects = node.querySelectorAll("select");
          for (let j = 0; j < selects.length; j++) {
            syncOne(selects[j]);
          }
        }
      }
    } finally {
      isSyncing = prevSyncing;
    }
  }

  function flushDirtySync() {
    syncScheduled = false;
    const prevSyncing = isSyncing;
    isSyncing = true;
    try {
      dirtySelects.forEach((sel) => {
        if (document.contains(sel)) syncOne(sel);
      });
      dirtyRoots.forEach((root) => {
        if (!document.contains(root)) return;
        const selects = root.querySelectorAll("select");
        for (let i = 0; i < selects.length; i++) {
          syncOne(selects[i]);
        }
      });
      dirtySelects.clear();
      dirtyRoots.clear();
      if (activeSelect && !document.contains(activeSelect)) {
        close();
      }
    } finally {
      isSyncing = prevSyncing;
    }
  }

  function scheduleDirtySync() {
    if (syncScheduled) return;
    syncScheduled = true;
    requestAnimationFrame(flushDirtySync);
  }

  // Targeted observer: ONLY sync added subtrees containing <select> or attribute changes on <select> itself
  function startObserver() {
    if (typeof MutationObserver === "undefined" || !document.body) return;
    const obs = new MutationObserver((mutations) => {
      if (isSyncing) return;
      let hasWork = false;
      for (let i = 0; i < mutations.length; i++) {
        const m = mutations[i];
        if (portal && portal.contains(m.target)) continue;
        if (m.type === "attributes") {
          if (m.target && m.target.tagName === "SELECT") {
            dirtySelects.add(m.target);
            hasWork = true;
          }
        } else if (m.type === "childList" && m.addedNodes && m.addedNodes.length) {
          for (let j = 0; j < m.addedNodes.length; j++) {
            const n = m.addedNodes[j];
            if (n.nodeType !== 1) continue;
            if (n.classList && n.classList.contains("kk-select-trigger")) continue;
            if (n.tagName === "SELECT") {
              dirtySelects.add(n);
              hasWork = true;
            } else if (n.querySelector && n.querySelector("select")) {
              dirtyRoots.add(n);
              hasWork = true;
            }
          }
        }
      }
      if (hasWork) scheduleDirtySync();
    });
    obs.observe(document.body, {
      childList: true,
      subtree: true,
      attributes: true,
      attributeFilter: ["disabled", "class", "title"],
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    sync(document);
    startObserver();
  });

  window.KaKaSelect = { sync, syncOne, syncNodes, setLazyProvider, close, matchScore: scoreOptionMatch, getPinyinInitials };
})();
