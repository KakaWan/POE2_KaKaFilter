"""Unified application service layer shared by Web UI and CLI updater."""

from __future__ import annotations

import concurrent.futures
import copy
import pathlib
import re
import threading
import time
from typing import Any

from .catalog_sync import sync_base_items_catalog
from .filter_builder import (
    build_stage_filter_text,
    compute_sound_path_prefix,
    generate_all_filters,
)
from .filter_parser import parse_filter_text
from .intl_fallback import (
    fetch_cn_trade2_exchange_catalog,
    fetch_intl_fallback_items,
    merge_intl_fill_missing_only,
    merge_trade2_exchange_catalog_fill_missing,
    preserve_cached_items_on_partial_failure,
)
from .models import (
    APP_VERSION,
    BASE_TYPE_ALIASES,
    BRAND_NAME_ZH,
    BUILTIN_STAGE_IDS,
    CATEGORY_DEFAULT_SOUNDS,
    DEFAULT_DATA_SOURCES,
    DEFAULT_MARKET_STAGE_OVERRIDES,
    DEFAULT_PRICE_TIERS,
    DROPDOWN_OPTIONS,
    GITHUB_RELEASES_URL,
    GITHUB_REPO_URL,
    KNOWN_ITEM_SOUNDS,
    MAX_STAGES,
    PRICE_API_URL,
    SOUND_DIR_NAME,
    VALUE_TIERED_VOICE_CATEGORIES,
    infer_poe2_item_class,
)
from .pricing import fetch_market_prices
from .storage import KaKaStorage
from .tablets import DEFAULT_TABLET_API_BASE, fetch_cn_tablet_market
from .updater import (
    AppUpdateManager,
    detect_download_dir_presets,
    open_folder_in_explorer,
    pick_folder_via_windows_dialog,
    resolve_update_download_dir,
)


class RateLimitExceededError(RuntimeError):
    """Raised when a price refresh is requested within the 60-second cooldown."""

    def __init__(self, remaining_seconds: float, status: dict[str, Any]) -> None:
        super().__init__(f"价格更新频率受限，请在 {int(remaining_seconds) + 1} 秒后再试。")
        self.remaining_seconds = remaining_seconds
        self.status = status


class KaKaFilterService:
    """Coordinates storage, rate-limited price updates, parsing, and filter generation."""

    def __init__(
        self,
        project_root: pathlib.Path,
        bundle_root: pathlib.Path | None = None,
    ) -> None:
        self.storage = KaKaStorage(project_root, bundle_root=bundle_root)
        self.updater = AppUpdateManager(APP_VERSION)
        self._config_lock = threading.RLock()
        self._catalog_lock = threading.Lock()

    @staticmethod
    def _annotate_item_classes(snapshot: dict[str, Any] | None) -> dict[str, Any] | None:
        """Annotate market items & tablets with inferred POE2 Class and strip retired discovery keys."""
        if not isinstance(snapshot, dict):
            return snapshot
        snapshot.pop("discovery", None)
        for it in snapshot.get("items") or []:
            if not isinstance(it, dict):
                continue
            eng = it.get("engname") or ""
            it["inferred_class"] = infer_poe2_item_class(eng, it.get("category", ""))
            it.pop("is_new", None)
            it.pop("is_template_new", None)
            it.pop("first_seen_iso", None)
        tab = snapshot.get("tablets")
        if isinstance(tab, dict):
            for key in ("whole_tablets", "unique_bases", "affixes"):
                for row in tab.get(key) or []:
                    if isinstance(row, dict):
                        row["inferred_class"] = "Tablet"
                        row.pop("is_new", None)
                        row.pop("first_seen_iso", None)
        return snapshot

    def get_bootstrap_state(self) -> dict[str, Any]:
        config = self.storage.load_config()
        price_cache = self.storage.load_price_cache()
        if price_cache:
            price_cache = self._annotate_item_classes(price_cache)
        available_units = (price_cache or {}).get("available_units") or ["e", "c", "d"]

        # Build league dropdown choices from cached discovery + defaults
        sh = (price_cache or {}).get("source_health") or {}
        intl_info = sh.get("intl_fallback") or {}
        cached_leagues = list(intl_info.get("available_leagues") or [])
        cur_intl = intl_info.get("league")
        if cur_intl and cur_intl not in cached_leagues:
            cached_leagues.insert(0, cur_intl)
        for fallback_lg in ("Conquerors of Wraeclast", "Standard"):
            if fallback_lg not in cached_leagues:
                cached_leagues.append(fallback_lg)

        app_upd_cfg = config.get("app_update") if isinstance(config.get("app_update"), dict) else {}
        resolved_upd_dir = resolve_update_download_dir(
            app_upd_cfg.get("download_dir"),
            self.storage.project_root,
        )

        return {
            "app_version": APP_VERSION,
            "github_repo_url": GITHUB_REPO_URL,
            "github_releases_url": GITHUB_RELEASES_URL,
            "config": config,
            "resolved_output_dir": str(self.storage.resolve_output_dir(config.get("output_dir"))),
            "resolved_update_download_dir": str(resolved_upd_dir),
            "update_download_presets": detect_download_dir_presets(self.storage.project_root),
            "app_update_state": self.updater.get_state(),
            "prices": price_cache,
            "rate_limit": self.storage.rate_limiter.status(),
            "dropdown_options": {
                **DROPDOWN_OPTIONS,
                "available_price_units": available_units,
                "available_leagues": cached_leagues,
            },
            "sound_dir_name": SOUND_DIR_NAME,
            "sound_files": self.storage.list_sound_files(),
            "category_default_sounds": CATEGORY_DEFAULT_SOUNDS,
            "value_tiered_voice_categories": sorted(VALUE_TIERED_VOICE_CATEGORIES),
            "known_item_sounds": KNOWN_ITEM_SOUNDS,
            "default_market_stage_overrides": DEFAULT_MARKET_STAGE_OVERRIDES,
            "detected_dirs": self.storage.detect_poe2_filter_dirs(),
            "license_text": self.storage.load_license_text(),
        }

    def save_config(self, new_config: dict[str, Any]) -> dict[str, Any]:
        with self._config_lock:
            current = self.storage.load_config()
            merged = {**current, **new_config}
            self.storage.save_config(merged)
            return merged

    def reset_to_defaults(self) -> dict[str, Any]:
        with self._config_lock:
            current = self.storage.load_config()
            fresh = self.storage.build_default_config()
            fresh["output_dir"] = current.get("output_dir") or fresh["output_dir"]
            fresh["language"] = current.get("language") or "zh"
            if isinstance(current.get("app_update"), dict):
                fresh["app_update"] = {**fresh["app_update"], **current["app_update"]}
            self.storage.save_config(fresh)
            return fresh

    def reset_tiers_only(self) -> list[dict[str, Any]]:
        with self._config_lock:
            current = self.storage.load_config()
            current["price_tiers"] = copy.deepcopy(DEFAULT_PRICE_TIERS)
            self.storage.save_config(current)
            return current["price_tiers"]

    def reset_rule_by_id(self, rule_id: str) -> dict[str, Any]:
        """Reset ONLY a single rule back to its default template definition (leaving all other rules untouched)."""
        rid = str(rule_id or "").strip()
        if not rid:
            raise ValueError("缺少规则 ID (rule_id)。")
        with self._config_lock:
            current = self.storage.load_config()
            rules: list[dict[str, Any]] = current.get("rules") or []
            target_idx = next((i for i, r in enumerate(rules) if r.get("id") == rid), -1)
            if target_idx < 0:
                raise ValueError(f"未找到指定规则: {rid}")

            target = rules[target_idx]
            default_rules = self.storage.load_default_rules()
            matched_default = next((dr for dr in default_rules if dr.get("id") == rid), None)
            if matched_default is None:
                key = (str(target.get("section") or ""), str(target.get("title") or ""))
                matched_default = next(
                    (
                        dr
                        for dr in default_rules
                        if (str(dr.get("section") or ""), str(dr.get("title") or "")) == key
                    ),
                    None,
                )

            if matched_default is not None:
                restored = copy.deepcopy(matched_default)
                restored["id"] = rid
                restored["order"] = target_idx + 1
                # Backfill any custom stages from their template source (or endgame)
                sa = restored.setdefault("stage_actions", {})
                sc = restored.setdefault("stage_conditions", {})
                for st in current.get("stages") or []:
                    sid = str(st.get("id") or "")
                    if sid and sid not in sa:
                        src_id = str(st.get("cloned_from") or "endgame")
                        sa[sid] = sa.get(src_id, sa.get("endgame", restored.get("action", "Show")))
                        if src_id in sc and sid not in sc:
                            sc[sid] = copy.deepcopy(sc[src_id])
                rules[target_idx] = restored
                self.storage.save_config(current)
                return {"rule": restored, "restored_from": "template"}

            # Custom rule not present in default_template.json: reset style, stages & mode to clean defaults
            # while preserving its title and matched conditions so the user doesn't lose their target items.
            restored = copy.deepcopy(target)
            all_stage_acts = {
                str(st.get("id")): "Show"
                for st in (current.get("stages") or [])
                if isinstance(st, dict) and st.get("id")
            }
            for bid in BUILTIN_STAGE_IDS:
                all_stage_acts.setdefault(bid, "Show")
            restored.update(
                {
                    "action": "Show",
                    "price_mode": "fixed_show",
                    "stage_actions": all_stage_acts,
                    "text_color": "20 12 0",
                    "border_color": "255 255 255",
                    "background_color": "255 198 18 255",
                    "font_size": 42,
                    "minimap_size": "0",
                    "minimap_color": "Yellow",
                    "minimap_shape": "Star",
                    "play_effect": "Yellow",
                    "sound_file": "",
                    "sound_volume": 0,
                    "disable_drop_sound": False,
                }
            )
            rules[target_idx] = restored
            self.storage.save_config(current)
            return {"rule": restored, "restored_from": "custom_defaults"}

    @staticmethod
    def _sanitize_stage_filename_part(name: str) -> str:
        cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", str(name or "").strip()).strip(". ")
        return cleaned[:32] or "自定义阶段"

    def create_stage(
        self,
        name: str,
        template_stage_id: str,
        short_label: str = "",
        min_price: float | None = None,
        min_price_unit: str | None = None,
        hide_below_min: bool | None = None,
        name_en: str = "",
    ) -> dict[str, Any]:
        """Create a new custom filter stage (up to MAX_STAGES=10) cloned from any existing stage."""
        clean_name = str(name or "").strip()
        if not clean_name:
            raise ValueError("请输入新阶段的名称。")
        safe_part = self._sanitize_stage_filename_part(clean_name)

        with self._config_lock:
            current = self.storage.load_config()
            stages: list[dict[str, Any]] = current.get("stages") or []
            if len(stages) >= MAX_STAGES:
                raise ValueError(f"最多同时存在 {MAX_STAGES} 个过滤阶段，请先删除不需要的自定义阶段。")

            tpl_id = str(template_stage_id or "").strip()
            tpl_stage = next((s for s in stages if s.get("id") == tpl_id), None)
            if tpl_stage is None:
                tpl_stage = stages[0] if stages else None
                tpl_id = str(tpl_stage.get("id") or "endgame") if tpl_stage else "endgame"

            existing_names = {str(s.get("name_zh") or "").strip().lower() for s in stages}
            if clean_name.lower() in existing_names:
                raise ValueError(f"已存在同名阶段「{clean_name}」，请换一个名称。")

            order_num = len(stages) + 1
            new_id = f"custom_stage_{int(time.time() * 1000)}"
            while any(s.get("id") == new_id for s in stages):
                new_id += "_1"

            short_clean = str(short_label or "").strip()[:2] or clean_name[:1]
            eff_en = str(name_en or "").strip() or clean_name
            eff_min = float(min_price) if min_price is not None else float((tpl_stage or {}).get("min_price", 0.0))
            eff_unit = str(min_price_unit or (tpl_stage or {}).get("min_price_unit") or "e").lower()
            if eff_unit not in ("e", "c", "d"):
                eff_unit = "e"
            eff_hide = bool(hide_below_min) if hide_below_min is not None else bool((tpl_stage or {}).get("hide_below_min", False))

            tpl_name_zh = str((tpl_stage or {}).get("name_zh") or tpl_id)
            tpl_name_en = str((tpl_stage or {}).get("name_en") or tpl_name_zh)

            new_stage: dict[str, Any] = {
                "id": new_id,
                "order": order_num,
                "name_zh": clean_name,
                "name_en": eff_en,
                "short_label": short_clean,
                "filename": f"{BRAND_NAME_ZH}[{order_num}].{safe_part}.filter",
                "enabled": True,
                "min_price": eff_min,
                "min_price_unit": eff_unit,
                "hide_below_min": eff_hide,
                "is_custom": True,
                "cloned_from": tpl_id,
                "description_zh": f"自定义阶段（初始规则克隆自「{tpl_name_zh}」）",
                "description_en": f"Custom stage (cloned from {tpl_name_en})",
            }
            stages.append(new_stage)
            current["stages"] = stages

            # Clone stage_actions & stage_conditions from template stage across ALL rules
            for r in current.get("rules") or []:
                if not isinstance(r, dict):
                    continue
                sa = r.setdefault("stage_actions", {})
                sa[new_id] = sa.get(tpl_id, r.get("action", "Show"))
                sc = r.get("stage_conditions")
                if isinstance(sc, dict) and tpl_id in sc:
                    sc[new_id] = copy.deepcopy(sc[tpl_id])
                scr = r.get("stage_condition_rows")
                if isinstance(scr, dict) and tpl_id in scr:
                    scr[new_id] = copy.deepcopy(scr[tpl_id])

            # Clone per-stage checkboxes on stage_select market items
            for ov in (current.get("item_overrides") or {}).values():
                if isinstance(ov, dict) and ov.get("mode") == "stage_select":
                    sm = ov.setdefault("stages", {})
                    sm[new_id] = bool(sm.get(tpl_id, sm.get("endgame", True)))

            self.storage.save_config(current)
            return {"stage": new_stage, "config": current}

    def delete_stage(self, stage_id: str) -> dict[str, Any]:
        """Delete a user-created custom stage, clean rule toggles, and renumber remaining stages."""
        sid = str(stage_id or "").strip()
        if not sid:
            raise ValueError("缺少阶段 ID (stage_id)。")
        if sid in BUILTIN_STAGE_IDS:
            raise ValueError("内置默认阶段不可删除（可取消勾选“开启”停止生成该文件）。")

        with self._config_lock:
            current = self.storage.load_config()
            stages: list[dict[str, Any]] = current.get("stages") or []
            target = next((s for s in stages if s.get("id") == sid), None)
            if target is None:
                raise ValueError(f"未找到指定阶段: {sid}")

            remaining = [s for s in stages if s.get("id") != sid]
            for idx, st in enumerate(remaining, start=1):
                st["order"] = idx
                if st.get("is_custom"):
                    safe_part = self._sanitize_stage_filename_part(str(st.get("name_zh") or st.get("id")))
                    st["filename"] = f"{BRAND_NAME_ZH}[{idx}].{safe_part}.filter"
            current["stages"] = remaining

            for r in current.get("rules") or []:
                if not isinstance(r, dict):
                    continue
                sa = r.get("stage_actions")
                if isinstance(sa, dict):
                    sa.pop(sid, None)
                sc = r.get("stage_conditions")
                if isinstance(sc, dict):
                    sc.pop(sid, None)
                scr = r.get("stage_condition_rows")
                if isinstance(scr, dict):
                    scr.pop(sid, None)

            for ov in (current.get("item_overrides") or {}).values():
                if isinstance(ov, dict) and isinstance(ov.get("stages"), dict):
                    ov["stages"].pop(sid, None)

            self.storage.save_config(current)
            return {"deleted_id": sid, "config": current}

    def delete_stages_batch(self, stage_ids: list[str]) -> dict[str, Any]:
        """Batch-delete multiple user-created custom stages cleanly (built-in stages are skipped)."""
        requested = [str(x or "").strip() for x in (stage_ids or []) if str(x or "").strip()]
        if not requested:
            raise ValueError("请先勾选要删除的自定义阶段。")
        deletable = [sid for sid in dict.fromkeys(requested) if sid not in BUILTIN_STAGE_IDS]
        skipped_builtin = [sid for sid in dict.fromkeys(requested) if sid in BUILTIN_STAGE_IDS]
        if not deletable:
            raise ValueError("内置默认阶段不可删除（如需停止生成可取消勾选“启用”）。")

        with self._config_lock:
            current = self.storage.load_config()
            stages: list[dict[str, Any]] = current.get("stages") or []
            existing_ids = {str(s.get("id")) for s in stages if isinstance(s, dict)}
            to_delete = [sid for sid in deletable if sid in existing_ids]
            if not to_delete:
                raise ValueError("未找到可删除的自定义阶段。")
            del_set = set(to_delete)

            remaining = [s for s in stages if s.get("id") not in del_set]
            for idx, st in enumerate(remaining, start=1):
                st["order"] = idx
                if st.get("is_custom"):
                    safe_part = self._sanitize_stage_filename_part(str(st.get("name_zh") or st.get("id")))
                    st["filename"] = f"{BRAND_NAME_ZH}[{idx}].{safe_part}.filter"
            current["stages"] = remaining

            for r in current.get("rules") or []:
                if not isinstance(r, dict):
                    continue
                sa = r.get("stage_actions")
                if isinstance(sa, dict):
                    for sid in to_delete:
                        sa.pop(sid, None)
                sc = r.get("stage_conditions")
                if isinstance(sc, dict):
                    for sid in to_delete:
                        sc.pop(sid, None)
                scr = r.get("stage_condition_rows")
                if isinstance(scr, dict):
                    for sid in to_delete:
                        scr.pop(sid, None)

            for ov in (current.get("item_overrides") or {}).values():
                if isinstance(ov, dict) and isinstance(ov.get("stages"), dict):
                    for sid in to_delete:
                        ov["stages"].pop(sid, None)

            self.storage.save_config(current)
            return {
                "deleted_ids": to_delete,
                "skipped_builtin": skipped_builtin,
                "config": current,
            }

    def import_filter_content(self, filter_text: str) -> dict[str, Any]:
        """Parse an uploaded or pasted .filter file and update the rule table."""
        price_cache = self.storage.load_price_cache()
        known_market = {it["engname"] for it in (price_cache or {}).get("items", [])}
        parsed_rules = parse_filter_text(filter_text, known_market_basetypes=known_market)
        if not parsed_rules:
            raise ValueError("未能从该过滤文件中解析出有效规则，请检查文件格式。")

        config = self.storage.load_config()
        # Preserve fixed_show / fixed_hide locks on rules with matching (section, title)
        prev_locks = {
            (r.get("section"), r.get("title")): r.get("price_mode")
            for r in config.get("rules", [])
            if r.get("price_mode") in ("fixed_show", "fixed_hide")
        }
        active_stage_ids = [str(s.get("id")) for s in (config.get("stages") or []) if isinstance(s, dict) and s.get("id")]
        for r in parsed_rules:
            key = (r.get("section"), r.get("title"))
            if key in prev_locks:
                r["price_mode"] = prev_locks[key]
            sa = r.setdefault("stage_actions", {})
            for sid in active_stage_ids:
                sa.setdefault(sid, r.get("action", "Show"))

        config["rules"] = parsed_rules
        self.storage.save_config(config)
        return {
            "imported_count": len(parsed_rules),
            "rules": parsed_rules,
        }

    def _fetch_and_store_prices(self) -> tuple[dict[str, Any], dict[str, Any]]:
        """Rate-limited live price fetch shared by refresh-only and update-and-generate."""
        allowed, rl_status = self.storage.rate_limiter.try_acquire()
        if not allowed:
            raise RateLimitExceededError(rl_status["remaining_seconds"], rl_status)

        config = self.storage.load_config()
        prev_cache = self.storage.load_price_cache()
        fallback_rate = (prev_cache or {}).get("divine_to_exalted")
        fallback_chaos = (prev_cache or {}).get("chaos_to_exalted")
        api_url = str(config.get("api_url") or PRICE_API_URL).strip() or PRICE_API_URL
        ds = {**DEFAULT_DATA_SOURCES, **(config.get("data_sources") or {})}

        # 1. Primary CN market source (poecurrency.top)
        snapshot = fetch_market_prices(
            api_url=api_url,
            fallback_divine_rate=fallback_rate,
            fallback_chaos_rate=fallback_chaos,
        )
        cn_divine_rate = snapshot.get("divine_to_exalted")
        cn_chaos_rate = snapshot.get("chaos_to_exalted")
        cn_items_by_eng = {it["engname"]: it for it in snapshot.get("items", [])}

        source_health: dict[str, Any] = {
            "poecurrency_cn": {
                "status": "ok",
                "item_count": snapshot.get("item_count", 0),
                "divine_to_exalted": cn_divine_rate,
                "chaos_to_exalted": cn_chaos_rate,
            }
        }

        # All specialized & fallback data sources are always enabled by default
        enable_whole = True
        enable_affixes = True
        enable_intl = True
        tablet_base = str(ds.get("tablet_api_base") or DEFAULT_TABLET_API_BASE).strip() or DEFAULT_TABLET_API_BASE
        intl_league = str(ds.get("intl_league") or "auto").strip()

        # 2. Fetch specialized CN tablet sources + international fill-missing-only fallback concurrently
        tablets_data: dict[str, Any] = {
            "fetched_at_iso": snapshot.get("fetched_at_iso", ""),
            "league": "",
            "whole_tablets": [],
            "unique_tablets": [],
            "unique_bases": [],
            "affixes": [],
            "health": {},
        }
        intl_items: list[dict[str, Any]] = []
        intl_health: dict[str, Any] = {"status": "disabled"}
        cn_static_items: list[dict[str, Any]] = []
        cn_static_health: dict[str, Any] = {"status": "skipped", "catalog_count": 0}
        base_catalog = self.storage.load_base_items_catalog()
        catalog_cn_lookup = {
            str(x.get("en") or "").strip(): str(x.get("zh") or "").strip()
            for x in (base_catalog.get("items") or [])
            if isinstance(x, dict)
            and str(x.get("en") or "").strip()
            and str(x.get("zh") or "").strip()
            and str(x.get("zh") or "").strip() != str(x.get("en") or "").strip()
        }

        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            fut_tablets = None
            fut_intl = None
            fut_cn_static = pool.submit(
                fetch_cn_trade2_exchange_catalog,
                base_items_catalog=base_catalog,
            )
            if enable_whole or enable_affixes:
                fut_tablets = pool.submit(
                    fetch_cn_tablet_market,
                    api_base=tablet_base,
                    enable_whole=enable_whole,
                    enable_affixes=enable_affixes,
                    cn_divine_rate=cn_divine_rate,
                    cn_items_by_eng=cn_items_by_eng,
                )
            else:
                source_health["cn_whole_tablets"] = {"status": "disabled"}
                source_health["cn_tablet_affixes"] = {"status": "disabled"}

            if enable_intl:
                fut_intl = pool.submit(
                    fetch_intl_fallback_items,
                    configured_league=intl_league,
                    cn_divine_rate=cn_divine_rate,
                    cn_chaos_rate=cn_chaos_rate,
                    tablet_api_base=tablet_base,
                    cn_name_lookup=catalog_cn_lookup,
                )

            if fut_tablets is not None:
                try:
                    tablets_data = fut_tablets.result()
                    source_health.update(tablets_data.get("health") or {})
                except Exception as exc:
                    source_health["cn_whole_tablets"] = {"status": "error", "error": str(exc)}
                    source_health["cn_tablet_affixes"] = {"status": "error", "error": str(exc)}

            if fut_intl is not None:
                try:
                    intl_items, intl_health = fut_intl.result()
                except Exception as exc:
                    intl_health = {"status": "error", "error": str(exc)}

            try:
                cn_static_items, cn_static_health = fut_cn_static.result()
            except Exception as exc:
                cn_static_health = {"status": "error", "error": str(exc), "catalog_count": 0}

        # 3. Merge international fallback strictly without overwriting any CN prices
        if enable_intl and intl_items:
            snapshot, merge_stats = merge_intl_fill_missing_only(snapshot, intl_items)
            intl_health = {**intl_health, **merge_stats}

        # 3b. Preserve previously cached fallback/catalog items if any poe.ninja category timed out
        if (intl_health.get("failed_categories") or intl_health.get("status") != "ok") and prev_cache:
            snapshot, preserved_n = preserve_cached_items_on_partial_failure(snapshot, prev_cache)
            if preserved_n:
                intl_health = {**intl_health, "preserved_from_cache": preserved_n}

        # 3c. Fill remaining official Tencent CN Trade2 Currency Exchange items (domestic server, never overwrites prices)
        if cn_static_items:
            snapshot, static_added = merge_trade2_exchange_catalog_fill_missing(snapshot, cn_static_items)
            cn_static_health = {**cn_static_health, "added_missing": static_added}

        source_health["intl_fallback"] = intl_health
        source_health["cn_trade2_static"] = cn_static_health

        snapshot["tablets"] = {
            "fetched_at_iso": tablets_data.get("fetched_at_iso", ""),
            "league": tablets_data.get("league", ""),
            "whole_tablets": tablets_data.get("whole_tablets", []),
            "unique_tablets": tablets_data.get("unique_tablets", []),
            "unique_bases": tablets_data.get("unique_bases", []),
            "affixes": tablets_data.get("affixes", []),
        }
        snapshot["source_health"] = source_health
        snapshot = self._annotate_item_classes(snapshot)
        self.storage.save_price_cache(snapshot)

        # Reload latest config under lock AFTER network fetches complete so any user
        # rules/edits saved during the fetch are NEVER overwritten by a stale snapshot!
        with self._config_lock:
            config = self.storage.load_config()
            market_set = {it["engname"] for it in snapshot.get("items", [])}
            for rule in config.get("rules") or []:
                bts = [BASE_TYPE_ALIASES.get(bt, bt) for bt in (rule.get("base_types") or [])]
                rule["is_market_linked"] = any(bt in market_set for bt in bts)
            # Keep display_unit valid against available API units (default to Divine "d")
            avail = snapshot.get("available_units") or ["e", "d"]
            if config.get("display_unit") not in avail:
                config["display_unit"] = "d" if "d" in avail else avail[0]
            self.storage.save_config(config)
        return config, snapshot

    def refresh_prices_only(self) -> dict[str, Any]:
        """Rate-limited live price refresh without overwriting generated filter files."""
        _config, snapshot = self._fetch_and_store_prices()
        return {
            "prices": snapshot,
            "rate_limit": self.storage.rate_limiter.status(),
        }

    def update_prices_and_generate(self, replace_sounds: bool | None = None) -> dict[str, Any]:
        """Rate-limited live price fetch followed by full filter regeneration."""
        config, snapshot = self._fetch_and_store_prices()
        if replace_sounds is not None:
            with self._config_lock:
                config = self.storage.load_config()
                config["replace_sounds_on_update"] = bool(replace_sounds)
                self.storage.save_config(config)
        resolved_out = self.storage.resolve_output_dir(config.get("output_dir"))
        gen_result = generate_all_filters(
            config,
            snapshot,
            self.storage.sound_dir,
            resolved_output_dir=resolved_out,
            replace_sounds=replace_sounds,
        )
        return {
            "prices": snapshot,
            "generation": gen_result,
            "config": config,
            "resolved_output_dir": str(resolved_out),
            "rate_limit": self.storage.rate_limiter.status(),
        }

    def regenerate_filters_only(self, replace_sounds: bool | None = None) -> dict[str, Any]:
        """Regenerate all enabled stage filter files using current config & cached prices."""
        with self._config_lock:
            config = self.storage.load_config()
            if replace_sounds is not None:
                config["replace_sounds_on_update"] = bool(replace_sounds)
                self.storage.save_config(config)
        snapshot = self.storage.load_price_cache()
        if snapshot:
            snapshot = self._annotate_item_classes(snapshot)
        resolved_out = self.storage.resolve_output_dir(config.get("output_dir"))
        gen_result = generate_all_filters(
            config,
            snapshot,
            self.storage.sound_dir,
            resolved_output_dir=resolved_out,
            replace_sounds=replace_sounds,
        )
        return {
            "generation": gen_result,
            "config": config,
            "resolved_output_dir": str(resolved_out),
            "rate_limit": self.storage.rate_limiter.status(),
        }

    def sync_base_items(self) -> dict[str, Any]:
        """Fetch latest POE2 CN item catalog from free public sources and persist locally."""
        if not self._catalog_lock.acquire(blocking=False):
            raise RuntimeError("物品库正在同步中，请稍候...")
        try:
            existing = self.storage.load_base_items_catalog()
            snapshot = self.storage.load_price_cache()
            result = sync_base_items_catalog(existing_catalog=existing, price_snapshot=snapshot)
            self.storage.save_base_items_catalog(result["catalog"])
            return {
                "catalog": result["catalog"],
                "summary": result["summary"],
            }
        finally:
            self._catalog_lock.release()

    def preview_stage(self, stage_id: str) -> dict[str, Any]:
        config = self.storage.load_config()
        snapshot = self.storage.load_price_cache()
        if snapshot:
            snapshot = self._annotate_item_classes(snapshot)
        stage = next((s for s in config.get("stages", []) if s["id"] == stage_id), None)
        if stage is None:
            raise ValueError(f"未找到阶段: {stage_id}")
        resolved_out = self.storage.resolve_output_dir(config.get("output_dir"))
        sound_prefix = compute_sound_path_prefix(resolved_out)
        available_sounds = set(self.storage.list_sound_files()) or None
        content, stats = build_stage_filter_text(
            stage,
            config,
            snapshot,
            sound_prefix=sound_prefix,
            available_sounds=available_sounds,
        )
        return {
            "stage_id": stage_id,
            "filename": stage["filename"],
            "stats": stats,
            "content": content,
        }

    # ---------------- App Release Update Checker & Downloader ----------------

    def _resolve_current_update_dir(self, override_dir: str | None = None) -> pathlib.Path:
        if override_dir is not None and str(override_dir).strip() != "":
            raw = str(override_dir).strip()
        else:
            cfg = self.storage.load_config()
            upd = cfg.get("app_update") if isinstance(cfg.get("app_update"), dict) else {}
            raw = str(upd.get("download_dir") or "auto")
        return resolve_update_download_dir(raw, self.storage.project_root)

    def get_app_update_status(self) -> dict[str, Any]:
        resolved = self._resolve_current_update_dir()
        return {
            "ok": True,
            "app_version": APP_VERSION,
            "github_repo_url": GITHUB_REPO_URL,
            "github_releases_url": GITHUB_RELEASES_URL,
            "resolved_update_download_dir": str(resolved),
            "update_download_presets": detect_download_dir_presets(self.storage.project_root),
            "state": self.updater.get_state(),
        }

    def check_app_update(self) -> dict[str, Any]:
        release = self.updater.check_now()
        resolved = self._resolve_current_update_dir()
        return {
            "ok": bool(release.get("ok")),
            "app_version": APP_VERSION,
            "release": release,
            "state": self.updater.get_state(),
            "resolved_update_download_dir": str(resolved),
        }

    def start_app_update_download(
        self,
        download_url: str | None = None,
        filename: str | None = None,
        download_dir: str | None = None,
        expected_size: int | None = None,
    ) -> dict[str, Any]:
        # Persist custom download_dir if provided
        if download_dir is not None:
            clean_dir = str(download_dir).strip() or "auto"
            with self._config_lock:
                cfg = self.storage.load_config()
                upd = cfg.get("app_update") if isinstance(cfg.get("app_update"), dict) else {}
                if upd.get("download_dir") != clean_dir:
                    upd["download_dir"] = clean_dir
                    cfg["app_update"] = upd
                    self.storage.save_config(cfg)

        dest_dir = self._resolve_current_update_dir(download_dir)
        url = str(download_url or "").strip()
        fname = str(filename or "").strip()
        size_val = int(expected_size or 0)
        sha256_val = ""

        if not url:
            st = self.updater.get_state()
            rel = st.get("release")
            if not rel or not rel.get("ok"):
                rel = self.updater.check_now()
            rec = (rel or {}).get("recommended_asset")
            if not isinstance(rec, dict) or not rec.get("download_url"):
                raise ValueError("当前 Release 未找到可下载的压缩包，请前往 GitHub Releases 页面查看。")
            url = str(rec["download_url"])
            if not fname:
                fname = str(rec.get("name") or "")
            if size_val <= 0:
                size_val = int(rec.get("size") or 0)
            sha256_val = str(rec.get("sha256") or "")
        else:
            # Match asset metadata if user passed download_url from release assets
            rel = (self.updater.get_state().get("release") or {})
            for a in rel.get("assets") or []:
                if isinstance(a, dict) and a.get("download_url") == url:
                    if not fname:
                        fname = str(a.get("name") or "")
                    if size_val <= 0:
                        size_val = int(a.get("size") or 0)
                    sha256_val = str(a.get("sha256") or "")
                    break
            if not fname:
                fname = url.rstrip("/").split("/")[-1] or "POE2_KaKaFilter-update.zip"

        dl = self.updater.start_download(
            download_url=url,
            dest_dir=dest_dir,
            filename=fname,
            expected_size=size_val,
            expected_sha256=sha256_val,
        )
        return {
            "ok": True,
            "download": dl,
            "resolved_update_download_dir": str(dest_dir),
            "state": self.updater.get_state(),
        }

    def open_update_download_dir(
        self,
        download_dir: str | None = None,
        select_downloaded: bool = False,
    ) -> dict[str, Any]:
        dl = self.updater.get_state().get("download") or {}
        select_path: pathlib.Path | None = None
        if select_downloaded and dl.get("dest_path"):
            cand = pathlib.Path(str(dl["dest_path"]))
            if cand.exists():
                select_path = cand
        target_dir = (
            select_path.parent
            if select_path is not None
            else self._resolve_current_update_dir(download_dir)
        )
        open_folder_in_explorer(target_dir, select_file=select_path)
        return {"ok": True, "path": str(select_path or target_dir)}

    def pick_update_download_dir(self, current_dir: str | None = None) -> dict[str, Any]:
        init_dir = self._resolve_current_update_dir(current_dir)
        chosen = pick_folder_via_windows_dialog(init_dir)
        if not chosen:
            return {
                "ok": True,
                "cancelled": True,
                "path": "",
                "resolved_update_download_dir": str(init_dir),
            }
        with self._config_lock:
            cfg = self.storage.load_config()
            upd = cfg.get("app_update") if isinstance(cfg.get("app_update"), dict) else {}
            upd["download_dir"] = chosen
            cfg["app_update"] = upd
            self.storage.save_config(cfg)
        resolved = self._resolve_current_update_dir(chosen)
        return {
            "ok": True,
            "cancelled": False,
            "path": chosen,
            "resolved_update_download_dir": str(resolved),
        }
