/**
 * KaKaUI — Reusable UI component library for KaKa Filter Studio.
 *
 * Provides low-coupling, declarative UI primitives so app.js stays focused on domain state:
 *   - createModalController: unified backdrop / close-button / Escape modal lifecycle
 *   - createVerticalExpandDock: vertical floating action rail with smooth expand-on-hover
 *     and delayed prolonged-hover rich explanation tooltips (zero native title flicker)
 *   - bindPresetButtonGroup: reusable preset pill group bound to a numeric/text input
 */
(function initKaKaUI(global) {
  "use strict";

  function createModalController(modalEl, options) {
    const opts = options || {};
    if (!modalEl) {
      return { open: function () {}, close: function () {}, isOpen: function () { return false; } };
    }

    const isOpen = function () {
      return !modalEl.classList.contains("hidden");
    };

    const close = function () {
      if (!isOpen()) return;
      modalEl.classList.add("hidden");
      if (typeof opts.onClose === "function") opts.onClose();
    };

    const open = function (ctx) {
      if (typeof opts.beforeOpen === "function") {
        if (opts.beforeOpen(ctx) === false) return;
      }
      modalEl.classList.remove("hidden");
      if (typeof opts.onOpen === "function") opts.onOpen(ctx);
    };

    (opts.closeButtons || []).forEach(function (btn) {
      if (btn) btn.addEventListener("click", close);
    });

    if (opts.closeOnBackdrop !== false) {
      modalEl.addEventListener("click", function (e) {
        if (e.target === modalEl) close();
      });
    }

    return { open: open, close: close, isOpen: isOpen };
  }

  function createVerticalExpandDock(dockEl, options) {
    const opts = options || {};
    const delayMs = Number(opts.tooltipDelayMs || 700);
    const getTooltipText =
      typeof opts.getTooltipText === "function"
        ? opts.getTooltipText
        : function (btn) {
            return btn.getAttribute("data-dock-tip") || "";
          };
    const getAnchorElement =
      typeof opts.getAnchorElement === "function"
        ? opts.getAnchorElement
        : function () {
            const settingsPanel = document.getElementById("panel-settings");
            if (settingsPanel && settingsPanel.classList.contains("active")) {
              return settingsPanel.querySelector(".settings-layout") || settingsPanel;
            }
            const activeSub = document.querySelector("#panel-workbench .subview.active");
            if (activeSub) {
              const scrollEl = activeSub.querySelector(".table-scrollbox, .settings-layout");
              if (scrollEl) return scrollEl;
            }
            return document.getElementById("workbenchInner");
          };

    if (!dockEl) {
      return { hideTooltip: function () {}, syncPosition: function () {}, destroy: function () {} };
    }

    let tipEl = document.getElementById("dockRichTooltip");
    if (!tipEl) {
      tipEl = document.createElement("div");
      tipEl.id = "dockRichTooltip";
      tipEl.className = "dock-rich-tooltip hidden";
      tipEl.setAttribute("role", "tooltip");
      document.body.appendChild(tipEl);
    }

    let hoverTimer = null;
    let activeBtn = null;

    const clearTimer = function () {
      if (hoverTimer !== null) {
        clearTimeout(hoverTimer);
        hoverTimer = null;
      }
    };

    const hideTooltip = function () {
      clearTimer();
      activeBtn = null;
      if (tipEl) tipEl.classList.add("hidden");
    };

    const syncPosition = function () {
      if (!dockEl) return;
      const anchor = getAnchorElement();
      const dockRect = dockEl.getBoundingClientRect();
      const dockW = Math.max(dockRect.width || 168, 120);
      const margin = 14;
      const vw = window.innerWidth || 1280;
      const vh = window.innerHeight || 720;

      if (!anchor) {
        dockEl.style.left = "";
        dockEl.style.right = "20px";
        dockEl.style.bottom = "48px";
        return;
      }
      const rect = anchor.getBoundingClientRect();
      if (!rect || rect.width <= 0 || rect.height <= 0) {
        return;
      }

      // Prefer placing RIGHT OUTSIDE the table/container's bottom-right edge (not hugging far monitor right)
      let leftPos;
      if (rect.right + margin + dockW <= vw - 12) {
        leftPos = rect.right + margin;
      } else {
        // When the table spans near the full viewport width, sit snugly right beside its bottom-right corner
        leftPos = Math.max(12, Math.min(vw - dockW - 12, rect.right - dockW - 14));
      }

      const bottomFromAnchor = vh - rect.bottom + 12;
      const bottomPos = Math.max(46, Math.min(vh - (dockRect.height || 100) - 16, bottomFromAnchor));

      dockEl.style.right = "auto";
      dockEl.style.left = Math.round(leftPos) + "px";
      dockEl.style.bottom = Math.round(bottomPos) + "px";
    };

    const positionAndShowTooltip = function (btn) {
      if (!btn || !tipEl) return;
      const text = String(getTooltipText(btn) || "").trim();
      if (!text) return;
      tipEl.textContent = text;
      tipEl.classList.remove("hidden");

      const rect = btn.getBoundingClientRect();
      const tipRect = tipEl.getBoundingClientRect();
      const gap = 12;
      let left = rect.left - tipRect.width - gap;
      if (left < 12) {
        left = 12;
      }
      let top = rect.top + (rect.height - tipRect.height) / 2;
      const maxTop = window.innerHeight - tipRect.height - 12;
      if (top < 12) top = 12;
      if (top > maxTop) top = Math.max(12, maxTop);

      tipEl.style.left = Math.round(left) + "px";
      tipEl.style.top = Math.round(top) + "px";
    };

    const onPointerEnter = function (e) {
      const btn = e.target.closest(".dock-btn");
      if (!btn || !dockEl.contains(btn)) return;
      if (activeBtn === btn) return;
      hideTooltip();
      activeBtn = btn;
      hoverTimer = setTimeout(function () {
        if (activeBtn === btn) {
          positionAndShowTooltip(btn);
        }
      }, delayMs);
    };

    const onPointerLeave = function (e) {
      const btn = e.target.closest(".dock-btn");
      if (!btn || btn !== activeBtn) return;
      const rel = e.relatedTarget;
      if (rel && btn.contains(rel)) return;
      hideTooltip();
    };

    const onClickOrDown = function () {
      hideTooltip();
    };

    const onKeyDown = function (e) {
      if (e.key === "Escape") hideTooltip();
    };

    const onResize = function () {
      hideTooltip();
      syncPosition();
    };

    dockEl.addEventListener("mouseover", onPointerEnter);
    dockEl.addEventListener("mouseout", onPointerLeave);
    dockEl.addEventListener("pointerdown", onClickOrDown);
    dockEl.addEventListener("click", onClickOrDown);
    window.addEventListener("scroll", hideTooltip, true);
    window.addEventListener("resize", onResize);
    document.addEventListener("keydown", onKeyDown);

    let resizeObserver = null;
    if (typeof global.ResizeObserver === "function") {
      resizeObserver = new global.ResizeObserver(function () {
        syncPosition();
      });
      const wb = document.getElementById("workbenchInner");
      if (wb) resizeObserver.observe(wb);
      resizeObserver.observe(dockEl);
    }
    requestAnimationFrame(syncPosition);

    return {
      hideTooltip: hideTooltip,
      syncPosition: syncPosition,
      destroy: function () {
        hideTooltip();
        if (resizeObserver) resizeObserver.disconnect();
        dockEl.removeEventListener("mouseover", onPointerEnter);
        dockEl.removeEventListener("mouseout", onPointerLeave);
        dockEl.removeEventListener("pointerdown", onClickOrDown);
        dockEl.removeEventListener("click", onClickOrDown);
        window.removeEventListener("scroll", hideTooltip, true);
        window.removeEventListener("resize", onResize);
        document.removeEventListener("keydown", onKeyDown);
      },
    };
  }

  function bindPresetButtonGroup(containerEl, attrName, onSelect) {
    if (!containerEl || typeof onSelect !== "function") return;
    containerEl.addEventListener("click", function (e) {
      const btn = e.target.closest("[" + attrName + "]");
      if (!btn || btn.disabled) return;
      onSelect(btn.getAttribute(attrName), btn);
    });
  }

  function autoSizeTextarea(el) {
    if (!el || el.tagName !== "TEXTAREA") return;
    if (el.offsetParent === null) return;
    el.style.height = "0px";
    const sh = el.scrollHeight;
    el.style.height = Math.max(26, sh + 2) + "px";
  }

  function syncAutoTextareas(root) {
    const scope = root || document;
    if (!scope || typeof scope.querySelectorAll !== "function") return;
    const nodes = scope.querySelectorAll("textarea.auto-grow-textarea");
    for (let i = 0; i < nodes.length; i++) {
      autoSizeTextarea(nodes[i]);
    }
  }

  function clampNumericInputEl(el) {
    if (!el || el.tagName !== "INPUT" || el.type !== "number") return;
    const raw = String(el.value || "").trim();
    if (raw === "") {
      if (el.dataset.allowEmpty === "1") return;
      if (el.min !== "") el.value = el.min;
      return;
    }
    let num = Number(raw);
    const hasMin = el.min !== "" && !Number.isNaN(Number(el.min));
    const hasMax = el.max !== "" && !Number.isNaN(Number(el.max));
    const minVal = hasMin ? Number(el.min) : -Infinity;
    const maxVal = hasMax ? Number(el.max) : Infinity;
    if (Number.isNaN(num)) {
      num = hasMin ? minVal : 0;
    }
    if (num < minVal) num = minVal;
    if (num > maxVal) num = maxVal;
    const step = String(el.step || "");
    if (step === "1") {
      num = Math.round(num);
    }
    const nextStr = String(num);
    if (el.value !== nextStr) {
      el.value = nextStr;
    }
  }

  function bindInputValidationGuards(root) {
    const scope = root || document;
    if (!scope || scope.__kakaValidationBound) return;
    scope.__kakaValidationBound = true;

    scope.addEventListener("input", function (e) {
      const el = e.target;
      if (!el) return;
      if (el.tagName === "TEXTAREA" && el.classList.contains("auto-grow-textarea")) {
        autoSizeTextarea(el);
      }
      const maxLenAttr = el.getAttribute && el.getAttribute("maxlength");
      if (maxLenAttr) {
        const limit = parseInt(maxLenAttr, 10);
        if (limit > 0 && typeof el.value === "string" && el.value.length > limit) {
          el.value = el.value.slice(0, limit);
        }
      }
    });

    scope.addEventListener(
      "blur",
      function (e) {
        if (e.target && e.target.tagName === "INPUT" && e.target.type === "number") {
          clampNumericInputEl(e.target);
        }
      },
      true
    );

    scope.addEventListener("change", function (e) {
      if (e.target && e.target.tagName === "INPUT" && e.target.type === "number") {
        clampNumericInputEl(e.target);
      }
    });

    scope.addEventListener("keydown", function (e) {
      const el = e.target;
      if (el && el.tagName === "TEXTAREA" && el.dataset.singleLineSubmit === "1" && e.key === "Enter") {
        e.preventDefault();
        el.blur();
      }
    });
  }

  global.KaKaUI = {
    createModalController: createModalController,
    createVerticalExpandDock: createVerticalExpandDock,
    bindPresetButtonGroup: bindPresetButtonGroup,
    autoSizeTextarea: autoSizeTextarea,
    syncAutoTextareas: syncAutoTextareas,
    clampNumericInputEl: clampNumericInputEl,
    bindInputValidationGuards: bindInputValidationGuards,
  };
})(window);
