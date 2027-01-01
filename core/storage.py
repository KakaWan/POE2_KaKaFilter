"""Configuration, cache, sound pack, and Windows POE2 path storage for KaKa Filter."""

from __future__ import annotations

import copy
import json
import os
import pathlib
import shutil
from typing import Any

from .cn_catalog_patch import apply_cn_catalog_translations
from .filter_parser import parse_multistage_reference_filters
from .models import (
    BRAND_NAME_ZH,
    DEFAULT_APP_UPDATE,
    DEFAULT_DATA_SOURCES,
    DEFAULT_HIGH_VALUE_AUTO_SHOW,
    DEFAULT_MARKET_STAGE_OVERRIDES,
    DEFAULT_PRICE_TIERS,
    DEFAULT_STAGES,
    LEGACY_STATIC_MATERIAL_STAGE_OVERRIDES,
    PRICE_API_URL,
    PRICE_COOLDOWN_SECONDS,
    REMOVED_REDUNDANT_MARKET_RULE_IDS,
    SOUND_DIR_NAME,
    STAGE_AWARE_UTILITY_CURRENCY_BASETYPES,
    STAGE_AWARE_UTILITY_RULE_IDS,
    SUPPORTED_AUDIO_EXTENSIONS,
)
from .rate_limit import PriceUpdateRateLimiter
from .rule_notes import BUILTIN_RULE_NOTES
from .runtime_paths import get_bundle_root


def _dir_has_audio_files(d: pathlib.Path) -> bool:
    try:
        if not d.is_dir():
            return False
        return any(
            p.is_file() and p.suffix.lower() in SUPPORTED_AUDIO_EXTENSIONS
            for p in d.iterdir()
        )
    except OSError:
        return False


class KaKaStorage:
    """Manages project data files, sound assets, and config persistence."""

    def __init__(
        self,
        project_root: pathlib.Path,
        bundle_root: pathlib.Path | None = None,
    ) -> None:
        self.project_root = project_root.resolve()
        self.bundle_root = (
            bundle_root.resolve()
            if bundle_root is not None
            else get_bundle_root(self.project_root)
        )
        self.data_dir = self.project_root / "data"
        ext_sound_dir = self.project_root / SOUND_DIR_NAME
        bundled_sound_dir = self.bundle_root / SOUND_DIR_NAME
        if _dir_has_audio_files(ext_sound_dir) or not _dir_has_audio_files(bundled_sound_dir):
            self.sound_dir = ext_sound_dir
        else:
            self.sound_dir = bundled_sound_dir
        self.local_output_dir = self.project_root / "output"
        self.default_output_dir = self.resolve_output_dir("auto")

        self.config_file = self.data_dir / "config.json"
        ext_tpl = self.data_dir / "default_template.json"
        bundled_tpl = self.bundle_root / "data" / "default_template.json"
        self.default_template_file = ext_tpl if ext_tpl.exists() else (
            bundled_tpl if bundled_tpl.exists() else ext_tpl
        )
        self.price_cache_file = self.data_dir / "price_cache.json"
        self.rate_limit_file = self.data_dir / "rate_limit.json"

        self.data_dir.mkdir(parents=True, exist_ok=True)
        # Clean up retired discovery_log.json if left over from older versions
        legacy_disc = self.data_dir / "discovery_log.json"
        if legacy_disc.exists():
            try:
                legacy_disc.unlink()
            except OSError:
                pass
        self.rate_limiter = PriceUpdateRateLimiter(
            self.rate_limit_file, cooldown_seconds=PRICE_COOLDOWN_SECONDS
        )

    @staticmethod
    def _resolve_windows_documents_dir() -> pathlib.Path:
        """Locate the current Windows user's Documents folder (respects custom/OneDrive paths)."""
        if os.name == "nt":
            try:
                import ctypes

                buf = ctypes.create_unicode_buffer(260)
                # CSIDL_PERSONAL = 5 (My Documents)
                if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0 and buf.value:
                    return pathlib.Path(buf.value)
            except Exception:
                pass
        user_profile = os.environ.get("USERPROFILE") or str(pathlib.Path.home())
        return pathlib.Path(user_profile) / "Documents"

    @classmethod
    def _resolve_user_poe2_wegame_dir(cls) -> pathlib.Path:
        """Dynamically locate the current Windows user's POE2 WeGameFilters directory without hardcoding usernames."""
        return cls._resolve_windows_documents_dir() / "My Games" / "Path of Exile 2" / "WeGameFilters"

    def _ensure_kaka_subfolder_for_external(self, target: pathlib.Path) -> pathlib.Path:
        """Place external outputs neatly inside a dedicated '卡卡过滤' folder (no double nesting)."""
        resolved = target.resolve()
        # Keep local project output folder as-is
        if resolved == self.local_output_dir.resolve() or self.project_root in resolved.parents:
            return resolved
        if resolved.name == BRAND_NAME_ZH:
            return resolved
        return resolved / BRAND_NAME_ZH

    def resolve_output_dir(self, raw_value: str | None = None) -> pathlib.Path:
        """Resolve output_dir ('auto', relative path, or manual absolute path) at runtime.

        When set to 'auto' (or blank):
        1. If this project folder is inside 'WeGameFilters', sync to '<parent>\\卡卡过滤'.
        2. If this project folder is inside 'Path of Exile 2', sync to '<parent>\\WeGameFilters\\卡卡过滤'.
        3. Otherwise, dynamically resolve to '{USERPROFILE}\\Documents\\My Games\\Path of Exile 2\\WeGameFilters\\卡卡过滤'.
        Both .filter files and the sibling '卡卡音效\\' folder are placed together inside '卡卡过滤\\',
        and every .filter file references sounds via clean relative paths ('卡卡音效/xxx.mp3').
        """
        val = str(raw_value or "").strip()
        if not val or val.lower() == "auto":
            self_low = self.project_root.name.lower()
            if self_low == "wegamefilters":
                return self.project_root / BRAND_NAME_ZH
            if "path of exile 2" in self_low:
                return self.project_root / "WeGameFilters" / BRAND_NAME_ZH
            parent = self.project_root.parent
            parent_low = parent.name.lower()
            if parent_low == "wegamefilters":
                return parent / BRAND_NAME_ZH
            if "path of exile 2" in parent_low:
                return parent / "WeGameFilters" / BRAND_NAME_ZH
            return self._resolve_user_poe2_wegame_dir() / BRAND_NAME_ZH

        p = pathlib.Path(val).expanduser()
        if not p.is_absolute():
            p = (self.project_root / p).resolve()
        return self._ensure_kaka_subfolder_for_external(p)

    def detect_poe2_filter_dirs(self) -> list[dict[str, Any]]:
        """Provide portable relative presets and detected Windows POE2 WeGameFilters directory."""
        wegame_kaka = self._resolve_user_poe2_wegame_dir() / BRAND_NAME_ZH
        parent_low = self.project_root.parent.name.lower()
        if parent_low == "wegamefilters":
            rel_preset = f"../{BRAND_NAME_ZH}"
        elif "path of exile 2" in parent_low:
            rel_preset = f"../WeGameFilters/{BRAND_NAME_ZH}"
        else:
            rel_preset = f"../WeGameFilters/{BRAND_NAME_ZH}"
        rel_resolved = self.resolve_output_dir(rel_preset)

        def _safe_exists(p: pathlib.Path) -> bool:
            try:
                return p.exists()
            except OSError:
                return False

        auto_resolved = self.resolve_output_dir("auto")
        return [
            {
                "label_zh": "自动（推荐）",
                "label_en": "Auto",
                "path": "auto",
                "resolved": str(auto_resolved),
                "exists": _safe_exists(auto_resolved),
            },
            {
                "label_zh": f"相对路径 ({rel_preset})",
                "label_en": f"Relative ({rel_preset})",
                "path": rel_preset,
                "resolved": str(rel_resolved),
                "exists": _safe_exists(rel_resolved),
            },
            {
                "label_zh": "WeGameFilters/卡卡过滤",
                "label_en": "WeGameFilters/KaKa",
                "path": str(wegame_kaka),
                "resolved": str(wegame_kaka),
                "exists": _safe_exists(wegame_kaka),
            },
            {
                "label_zh": "本地 output",
                "label_en": "Local output",
                "path": "./output",
                "resolved": str(self.local_output_dir),
                "exists": _safe_exists(self.local_output_dir),
            },
        ]

    def list_sound_files(self) -> list[str]:
        """Return sorted list of supported audio files available in 卡卡音效/."""
        if not self.sound_dir.exists():
            return []
        return sorted(
            p.name
            for p in self.sound_dir.iterdir()
            if p.is_file() and p.suffix.lower() in SUPPORTED_AUDIO_EXTENSIONS
        )

    def load_license_text(self) -> str:
        """Read full LICENSE text from project root or PyInstaller bundle root."""
        for candidate in (self.project_root / "LICENSE", self.bundle_root / "LICENSE"):
            try:
                if candidate.is_file():
                    return candidate.read_text(encoding="utf-8").strip()
            except OSError:
                continue
        return ""

    def load_base_items_catalog(self) -> dict[str, Any]:
        """Load the freshest bilingual POE2 equipment & item catalog across writable data_dir and bundle_root."""
        best: dict[str, Any] | None = None
        best_rank: tuple[int, str, int] = (-1, "", -1)
        for candidate in (
            self.data_dir / "poe2_base_items.json",
            self.bundle_root / "data" / "poe2_base_items.json",
        ):
            try:
                if candidate.is_file():
                    data = json.loads(candidate.read_text(encoding="utf-8"))
                    if isinstance(data, dict) and isinstance(data.get("items"), list):
                        rank = (
                            int(data.get("version") or 0),
                            str(data.get("updated_at") or ""),
                            len(data.get("items") or []) + len(data.get("uniques") or []),
                        )
                        if rank > best_rank:
                            best = data
                            best_rank = rank
            except (OSError, json.JSONDecodeError):
                continue
        if best is not None:
            return apply_cn_catalog_translations(best)
        return {"version": 1, "classes": [], "items": [], "uniques": []}

    def save_base_items_catalog(self, catalog: dict[str, Any]) -> None:
        """Persist updated POE2 equipment & item catalog atomically under writable data_dir."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        target = self.data_dir / "poe2_base_items.json"
        tmp = target.with_suffix(".tmp")
        tmp.write_text(json.dumps(catalog, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        tmp.replace(target)

    def seed_from_workspace(self, workspace_root: pathlib.Path, known_market_basetypes: set[str] | None = None) -> dict[str, Any]:
        """One-time seeding of default_template.json and 卡卡音效/ from unpacked reference files."""
        # 1. Copy sound directory into 卡卡音效/
        src_sfx = workspace_root / "音效"
        copied_sfx = 0
        if src_sfx.exists() and src_sfx.is_dir():
            self.sound_dir.mkdir(parents=True, exist_ok=True)
            for f in src_sfx.iterdir():
                if f.is_file():
                    dst = self.sound_dir / f.name
                    if not dst.exists():
                        shutil.copy2(f, dst)
                        copied_sfx += 1

        # 2. Parse unpacked stage filter files into clean KaKa default template (zero third-party branding)
        ref_files = {
            "campaign": workspace_root / "剑心过滤[1].剧情.filter",
            "endgame": workspace_root / "剑心过滤[2].异界.filter",
            "late": workspace_root / "剑心过滤[3].进阶.filter",
            "speed": workspace_root / "剑心过滤[4].速刷.filter",
            "mf": workspace_root / "剑心过滤[5].打宝.filter",
        }
        rules: list[dict[str, Any]] = []
        if ref_files["campaign"].exists():
            rules = parse_multistage_reference_filters(
                ref_files,
                known_market_basetypes=known_market_basetypes,
            )
            self.default_template_file.write_text(
                json.dumps({"version": 1, "rules": rules}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

        return {"copied_sounds": copied_sfx, "seeded_rules": len(rules)}

    def load_default_rules(self) -> list[dict[str, Any]]:
        if self.default_template_file.exists():
            try:
                data = json.loads(self.default_template_file.read_text(encoding="utf-8"))
                rules = copy.deepcopy(data.get("rules") or [])
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    sa = r.get("stage_actions")
                    if isinstance(sa, dict) and "price_only" not in sa:
                        sa["price_only"] = sa.get("mf", r.get("action", "Show"))
                    sc = r.get("stage_conditions")
                    if isinstance(sc, dict) and "mf" in sc and "price_only" not in sc:
                        sc["price_only"] = copy.deepcopy(sc["mf"])
                    rid = str(r.get("id") or "")
                    if not str(r.get("note") or "").strip() and rid in BUILTIN_RULE_NOTES:
                        r["note"] = BUILTIN_RULE_NOTES[rid]
                return rules
            except (OSError, json.JSONDecodeError):
                pass
        return []

    def build_default_config(self) -> dict[str, Any]:
        return {
            "version": 27,
            "language": "zh",
            "api_url": PRICE_API_URL,
            "display_unit": "d",
            "output_dir": "auto",
            "replace_sounds_on_update": False,
            "app_update": copy.deepcopy(DEFAULT_APP_UPDATE),
            "data_sources": copy.deepcopy(DEFAULT_DATA_SOURCES),
            "stages": copy.deepcopy(DEFAULT_STAGES),
            "price_tiers": copy.deepcopy(DEFAULT_PRICE_TIERS),
            "rules": self.load_default_rules(),
            "item_overrides": copy.deepcopy(DEFAULT_MARKET_STAGE_OVERRIDES),
            "tablet_overrides": {},
        }

    def _migrate_config_for_late_stage(self, data: dict[str, Any]) -> bool:
        """Idempotently upgrade legacy 5-stage configs to include the 'late' (后期) stage."""
        changed = False
        stages = data.get("stages")
        if isinstance(stages, list) and not any(s.get("id") == "late" for s in stages if isinstance(s, dict)):
            late_def = copy.deepcopy(next(s for s in DEFAULT_STAGES if s["id"] == "late"))
            insert_idx = len(stages)
            for idx, st in enumerate(stages):
                if isinstance(st, dict) and st.get("id") == "endgame":
                    insert_idx = idx + 1
                    break
            stages.insert(insert_idx, late_def)

            legacy_filenames = {
                "speed": ("卡卡过滤[3].速刷.filter", "卡卡过滤[4].速刷.filter"),
                "mf": ("卡卡过滤[4].打宝.filter", "卡卡过滤[5].打宝.filter"),
            }
            for order_idx, st in enumerate(stages, start=1):
                if not isinstance(st, dict):
                    continue
                st["order"] = order_idx
                sid = st.get("id")
                if sid in legacy_filenames:
                    old_fn, new_fn = legacy_filenames[sid]
                    if st.get("filename") == old_fn:
                        st["filename"] = new_fn
            changed = True

        # Remove deprecated legacy (<v4) '仅价格' stage before v21 introduces the new strict_price_currency '纯价格' stage
        if int(data.get("version") or 0) < 21 and isinstance(stages, list) and any(
            isinstance(s, dict) and s.get("id") == "price_only" and not s.get("strict_price_currency") for s in stages
        ):
            data["stages"] = [
                s
                for s in stages
                if not (isinstance(s, dict) and s.get("id") == "price_only" and not s.get("strict_price_currency"))
            ]
            stages = data["stages"]
            for order_idx, st in enumerate(stages, start=1):
                if isinstance(st, dict):
                    st["order"] = order_idx
            changed = True

        # Remove deprecated built-in tiers (tier_c5 & tier_e1) and align the 6 default tiers' voices
        tiers = data.get("price_tiers")
        if isinstance(tiers, list):
            if any(isinstance(t, dict) and t.get("id") in ("tier_c5", "tier_e1") for t in tiers):
                data["price_tiers"] = [
                    t for t in tiers if not (isinstance(t, dict) and t.get("id") in ("tier_c5", "tier_e1"))
                ]
                tiers = data["price_tiers"]
                changed = True

            legacy_tier_sounds = {
                "tier_d100": ({"卡兰德的魔镜.mp3"}, "keep", "超高价值物品.mp3", 300, True),
                "tier_d30": ({"辛格拉的发辫.mp3"}, "keep", "超高价值物品.mp3", 300, True),
                "tier_d10": ({"神圣石.mp3"}, "keep", "高价值物品.mp3", 300, True),
                "tier_d1": ({"神圣石.mp3", "高价值物品.mp3"}, "keep", "有价值物品.mp3", 300, True),
                "tier_c1": ({"混沌石.mp3", "有价值物品.mp3"}, "keep", "有你想要的东西.mp3", 300, True),
            }
            for t in tiers:
                if not isinstance(t, dict):
                    continue
                tid = t.get("id")
                if tid == "tier_low":
                    if t.get("name_zh") == "低价档 (<1E)":
                        t["name_zh"] = "低价档 (<1C)"
                        t["name_en"] = "Below 1 Chaos"
                        changed = True
                elif tid in legacy_tier_sounds:
                    old_set, new_mode, new_sf, new_vol, new_dis = legacy_tier_sounds[tid]
                    if t.get("sound_file") in old_set:
                        t["sound_mode"] = new_mode
                        t["sound_file"] = new_sf
                        t["sound_volume"] = new_vol
                        t["disable_drop_sound"] = new_dis
                        changed = True

        rules = data.get("rules")
        if isinstance(rules, list):
            if int(data.get("version") or 0) < 21:
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    sa = r.get("stage_actions")
                    if isinstance(sa, dict) and "price_only" in sa:
                        sa.pop("price_only", None)
                        changed = True
                    sc = r.get("stage_conditions")
                    if isinstance(sc, dict) and "price_only" in sc:
                        sc.pop("price_only", None)
                        changed = True

            needs_late = any(
                isinstance(r, dict)
                and (not isinstance(r.get("stage_actions"), dict) or "late" not in r["stage_actions"])
                for r in rules
            )
            if needs_late:
                default_map: dict[tuple[str, str], dict[str, Any]] = {}
                for dr in self.load_default_rules():
                    key = (str(dr.get("section") or ""), str(dr.get("title") or ""))
                    if key not in default_map:
                        default_map[key] = dr
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    sa = r.get("stage_actions")
                    if not isinstance(sa, dict):
                        sa = {}
                        r["stage_actions"] = sa
                    if "late" not in sa:
                        key = (str(r.get("section") or ""), str(r.get("title") or ""))
                        dr = default_map.get(key)
                        if dr and isinstance(dr.get("stage_actions"), dict) and "late" in dr["stage_actions"]:
                            sa["late"] = dr["stage_actions"]["late"]
                            dr_sc = dr.get("stage_conditions") or {}
                            if "late" in dr_sc:
                                sc = r.get("stage_conditions")
                                if not isinstance(sc, dict):
                                    sc = {}
                                    r["stage_conditions"] = sc
                                sc.setdefault("late", copy.deepcopy(dr_sc["late"]))
                        else:
                            sa["late"] = sa.get("endgame", r.get("action", "Show"))
                        changed = True

        # v5/v6 migration:
        # 1) Enable exact item-name sound matching on untouched tier_low (<1C)
        # 2) Promote Jianxin's core crafting/quality/socket/Chance/Vaal-Temple/splinter/flux/Verisium rules
        #    from price_mode="auto" to "stage_default" so Campaign/Endgame/Late keep prominent highlight & voice.
        if int(data.get("version") or 0) < 6:
            if isinstance(tiers, list):
                for t in tiers:
                    if (
                        isinstance(t, dict)
                        and t.get("id") == "tier_low"
                        and str(t.get("sound_mode") or "").lower() == "none"
                        and not str(t.get("sound_file") or "").strip()
                    ):
                        t["sound_mode"] = "keep"
                        t["sound_volume"] = 300
                        changed = True
            if isinstance(rules, list):
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    bts = r.get("base_types") or []
                    is_target = (
                        (len(bts) == 1 and bts[0] in STAGE_AWARE_UTILITY_CURRENCY_BASETYPES)
                        or str(r.get("id") or "") in STAGE_AWARE_UTILITY_RULE_IDS
                    )
                    if (
                        is_target
                        and str(r.get("price_mode") or "") == "auto"
                        and not (r.get("extra_conditions") or [])
                    ):
                        r["price_mode"] = "stage_default"
                        changed = True
            data["version"] = 6
            changed = True

        # v7 migration:
        # 1) Upgrade dim gray tier_low (<1C) to crisp readable Warm Ivory-Amber (font 40)
        # 2) Upgrade untouched dim 富豪石/低等工匠石 rules to match, and fix missing quote in rule_0199 (已鉴定项链)
        if int(data.get("version") or 0) < 7:
            if isinstance(tiers, list):
                for t in tiers:
                    if (
                        isinstance(t, dict)
                        and t.get("id") == "tier_low"
                        and str(t.get("background_color") or "").strip() == "24 28 34 215"
                        and int(t.get("font_size") or 36) <= 36
                    ):
                        t["text_color"] = "255 244 214"
                        t["border_color"] = "224 182 96"
                        t["background_color"] = "56 44 28 242"
                        t["font_size"] = 40
                        changed = True
            if isinstance(rules, list):
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    if (
                        str(r.get("background_color") or "").strip() == "24 28 34 215"
                        and str(r.get("text_color") or "").strip() == "186 194 206"
                    ):
                        r["text_color"] = "255 244 214"
                        r["border_color"] = "224 182 96"
                        r["background_color"] = "56 44 28 242"
                        changed = True
                    conds = r.get("extra_conditions")
                    if isinstance(conds, list):
                        for i, c in enumerate(conds):
                            if isinstance(c, str) and '"Countess\'" Marchioness\' ' in c:
                                conds[i] = c.replace('"Countess\'" Marchioness\' ', '"Countess\'" "Marchioness\'" ')
                                changed = True
            data["version"] = 7
            changed = True

        # v8 migration:
        # 1) Turn off disable_drop_sound by default on built-in price tiers
        # 2) Normalize price tiers to unified "keep" sound_mode (item default voice first, tier voice fallback)
        if int(data.get("version") or 0) < 8:
            if isinstance(tiers, list):
                builtin_tids = {"tier_d100", "tier_d30", "tier_d10", "tier_d1", "tier_c1", "tier_low"}
                for t in tiers:
                    if not isinstance(t, dict):
                        continue
                    if t.get("id") in builtin_tids and t.get("disable_drop_sound") is True:
                        t["disable_drop_sound"] = False
                        changed = True
                    if str(t.get("sound_mode") or "").lower() != "keep":
                        if str(t.get("sound_mode") or "").lower() == "none":
                            t["sound_file"] = ""
                        t["sound_mode"] = "keep"
                        t["sound_volume"] = 300
                        changed = True
            data["version"] = 8
            changed = True

        # v9 migration:
        # Attach explicit 5-tier 'voice_level' ('jackpot' | 'ultra' | 'high' | 'mid' | 'low')
        # to every price tier so category voices stay 100% synced with live price tiers.
        if int(data.get("version") or 0) < 9:
            if isinstance(tiers, list):
                default_vl = {
                    "tier_d100": "jackpot",
                    "tier_d30": "jackpot",
                    "tier_d10": "ultra",
                    "tier_d1": "high",
                    "tier_c1": "mid",
                    "tier_low": "low",
                }
                for t in tiers:
                    if not isinstance(t, dict):
                        continue
                    if t.get("voice_level") not in ("jackpot", "ultra", "high", "mid", "low"):
                        tid = str(t.get("id") or "")
                        if tid in default_vl:
                            t["voice_level"] = default_vl[tid]
                        else:
                            mv = float(t.get("min_value") or 0)
                            u = str(t.get("unit") or "e").lower()
                            if u == "d" and mv >= 30:
                                t["voice_level"] = "jackpot"
                            elif u == "d" and mv >= 10:
                                t["voice_level"] = "ultra"
                            elif u == "d" and mv >= 1:
                                t["voice_level"] = "high"
                            elif u in ("c", "d") and mv >= 1:
                                t["voice_level"] = "mid"
                            else:
                                t["voice_level"] = "low"
                        changed = True
            data["version"] = 9
            changed = True

        # v10 migration (Single Source of Truth refactor):
        # 1) Prune ~111 legacy currency/material rules from "装备与规则" that duplicated "通货与材料"
        #    (preserving any user-set fixed_show/fixed_hide locks by migrating them into item_overrides).
        # 2) Seed DEFAULT_MARKET_STAGE_OVERRIDES (stage_select) for functional utility currencies
        #    (点金石/机会石/瓦尔宝珠/崇高石/工匠石/神庙通货等) so they stay controlled cleanly in "通货与材料".
        # 3) Append explicit editable "新品与兜底保护" rules before rule_0230 so unlisted patch items never hide.
        if int(data.get("version") or 0) < 10:
            overrides = data.setdefault("item_overrides", {})
            if not isinstance(overrides, dict):
                overrides = {}
                data["item_overrides"] = overrides
            active_stages = [s for s in (data.get("stages") or []) if isinstance(s, dict) and s.get("id")]
            all_stage_ids = [str(s["id"]) for s in active_stages] or ["campaign", "endgame", "late", "speed", "mf"]

            if isinstance(rules, list):
                kept_rules: list[dict[str, Any]] = []
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    if rid in REMOVED_REDUNDANT_MARKET_RULE_IDS:
                        # Preserve explicit user locks (fixed_show / fixed_hide) into item_overrides
                        pm = str(r.get("price_mode") or "")
                        if pm in ("fixed_show", "fixed_hide"):
                            for bt in r.get("base_types") or []:
                                if isinstance(bt, str) and bt.strip() and bt not in overrides:
                                    if pm == "fixed_hide":
                                        overrides[bt] = {"mode": "fixed_hide"}
                                    else:
                                        overrides[bt] = {
                                            "mode": "stage_select",
                                            "stages": {sid: True for sid in all_stage_ids},
                                        }
                        changed = True
                        continue
                    kept_rules.append(r)

                for idx_k, r in enumerate(kept_rules, start=1):
                    r["order"] = idx_k
                data["rules"] = kept_rules

            # Seed default stage_select overrides for functional utility currencies without overwriting user edits
            for eng, def_ov in DEFAULT_MARKET_STAGE_OVERRIDES.items():
                if eng not in overrides:
                    ov_copy = copy.deepcopy(def_ov)
                    st_map = ov_copy.setdefault("stages", {})
                    for st in active_stages:
                        sid = str(st["id"])
                        if sid not in st_map:
                            src_id = str(st.get("cloned_from") or "endgame")
                            st_map[sid] = bool(st_map.get(src_id, st_map.get("endgame", True)))
                    overrides[eng] = ov_copy
                    changed = True

            data["version"] = 10
            changed = True

        # v12 migration:
        # Remove all redundant rule_fallback_* rows from config['rules'] (the original rule_0230 全局设置
        # at the bottom of the filter already guarantees unknown/new items are never hidden).
        if int(data.get("version") or 0) < 12:
            cur_rules = data.get("rules")
            if isinstance(cur_rules, list):
                pruned_fb = [
                    r
                    for r in cur_rules
                    if not (
                        isinstance(r, dict)
                        and (
                            str(r.get("id") or "").startswith("rule_fallback_")
                            or r.get("section") in ("类别兜底保护", "新品与兜底保护")
                        )
                    )
                ]
                for idx_k, r in enumerate(pruned_fb, start=1):
                    r["order"] = idx_k
                data["rules"] = pruned_fb
            data.pop("enable_new_item_category_fallback", None)
            data["version"] = 12
            changed = True

        # v13 migration:
        # Sync multi-stage currency & material switches against Jianxin's 5 stages without overwriting
        # user custom overrides (also updates untouched v10 Shard defaults 11000 -> 00000).
        if int(data.get("version") or 0) < 13:
            overrides = data.setdefault("item_overrides", {})
            if not isinstance(overrides, dict):
                overrides = {}
                data["item_overrides"] = overrides
            active_stages = [s for s in (data.get("stages") or []) if isinstance(s, dict) and s.get("id")]
            v10_shard_default = {
                "campaign": True,
                "endgame": True,
                "late": False,
                "speed": False,
                "mf": False,
            }
            for eng, def_ov in DEFAULT_MARKET_STAGE_OVERRIDES.items():
                if eng not in overrides:
                    ov_copy = copy.deepcopy(def_ov)
                    st_map = ov_copy.setdefault("stages", {})
                    for st in active_stages:
                        sid = str(st["id"])
                        if sid not in st_map:
                            src_id = str(st.get("cloned_from") or "endgame")
                            st_map[sid] = bool(st_map.get(src_id, st_map.get("endgame", True)))
                    overrides[eng] = ov_copy
                    changed = True
                elif eng in ("Transmutation Shard", "Regal Shard", "Artificer's Shard"):
                    cur_ov = overrides.get(eng)
                    if (
                        isinstance(cur_ov, dict)
                        and cur_ov.get("mode") == "stage_select"
                        and isinstance(cur_ov.get("stages"), dict)
                        and all(cur_ov["stages"].get(k) == v for k, v in v10_shard_default.items())
                    ):
                        for sid in list(cur_ov["stages"].keys()):
                            cur_ov["stages"][sid] = False
                        changed = True
            data["version"] = 13
            changed = True

        # v14 migration:
        # 1) All Shards (Transmutation/Artificer/Regal Shard) Show in Campaign (10000) if still untouched 00000/11000.
        # 2) Release high-value / >=5E items that v10/v13 previously pinned to all-true stage_select (11111)
        #    back to clean live 'auto' (跟随价格) — preserving any custom sound/minimap override on those items!
        if int(data.get("version") or 0) < 14:
            overrides = data.setdefault("item_overrides", {})
            if isinstance(overrides, dict):
                v13_all_true_released = {
                    "Architect's Orb",
                    "Orb of Extraction",
                    "Vaal Cultivation Orb",
                    "Vaal Catalysing Infuser",
                    "Crystallised Corruption",
                    "Core Destabiliser",
                    "Vaal Blacksmith's Infuser",
                    "Vaal Armourer's Infuser",
                    "Ancient Infuser",
                    "Kamasa's Orb of Sacrifice",
                    "Kopec's Orb of Sacrifice",
                    "Yugul's Orb of Sacrifice",
                    "Yaomac's Orb of Sacrifice",
                    "Perfect Regal Orb",
                    "Perfect Orb of Augmentation",
                    "Perfect Orb of Transmutation",
                    "Cryptic Key",
                    "Gemcutter's Prism",
                    "Olroth's Crest of the Sun",
                    "Thaumaturgic Flux (Level 20)",
                    "Void Flux",
                    "Blazing Flux",
                    "Chilling Flux",
                    "Crackling Flux",
                    "Twilight Reliquary Key",
                    "Simulacrum Splinter",
                    "Call of the Shadows",
                    "Protective Alloy",
                    "Transcendent Alloy",
                    "Prismatic Alloy",
                    "Expansive Alloy",
                    "The Runebinder's Alloy",
                    "Mystic Alloy",
                    "The Runefather's Alloy",
                    "Cyclonic Alloy",
                    "Runic Alloy",
                    "Adaptive Alloy",
                    "Bloodvial of Rithva",
                    "Sanguar Resin",
                    "Sanguar Thread",
                    "Sanguar Oil",
                    "Crimson Iron",
                    "Neural Catalyst",
                    "Refined Carapace Catalyst",
                    "Chayula's Catalyst",
                    "Tul's Catalyst",
                    "Refined Neural Catalyst",
                    "Refined Chayula's Catalyst",
                    "Refined Flesh Catalyst",
                    "Esh's Catalyst",
                    "Refined Skittering Catalyst",
                    "Adaptive Catalyst",
                    "Flesh Catalyst",
                    "Refined Adaptive Catalyst",
                    "Skittering Catalyst",
                    "Uul-Netol's Catalyst",
                }
                for eng in v13_all_true_released:
                    cur_ov = overrides.get(eng)
                    if (
                        isinstance(cur_ov, dict)
                        and cur_ov.get("mode") == "stage_select"
                        and isinstance(cur_ov.get("stages"), dict)
                        and all(bool(cur_ov["stages"].get(k, True)) for k in ("campaign", "endgame", "late", "speed", "mf"))
                    ):
                        has_media = (
                            str(cur_ov.get("sound_mode") or "auto").lower() in ("none", "custom")
                            or bool(cur_ov.get("minimap_override"))
                        )
                        if has_media:
                            cur_ov["mode"] = "auto"
                            cur_ov.pop("stages", None)
                            cur_ov.pop("min_tier_id", None)
                            cur_ov.pop("tier_id", None)
                        else:
                            overrides.pop(eng, None)
                        changed = True

                for shard_eng in ("Transmutation Shard", "Artificer's Shard", "Regal Shard"):
                    cur_ov = overrides.get(shard_eng)
                    if (
                        isinstance(cur_ov, dict)
                        and cur_ov.get("mode") == "stage_select"
                        and isinstance(cur_ov.get("stages"), dict)
                        and not any(bool(v) for v in cur_ov["stages"].values())
                    ):
                        cur_ov["stages"]["campaign"] = True
                        changed = True
            data["version"] = 14
            changed = True

        # v15 migration (Stage-Direct + High-Value Auto-Show Guard):
        # 1) Add high_value_auto_show (default enabled >= 1C) so price spikes never get hidden.
        # 2) NEVER alter or overwrite any user's stage switches! Only prune purely redundant
        #    no-floor / all-True / no-custom-media entries (equivalent to implicit all-stages-ON).
        if int(data.get("version") or 0) < 15:
            if not isinstance(data.get("high_value_auto_show"), dict):
                data["high_value_auto_show"] = copy.deepcopy(DEFAULT_HIGH_VALUE_AUTO_SHOW)
            overrides = data.get("item_overrides")
            if isinstance(overrides, dict):
                stage_ids = [
                    str(s.get("id"))
                    for s in (data.get("stages") or [])
                    if isinstance(s, dict) and s.get("id")
                ] or ["campaign", "endgame", "late", "speed", "mf"]
                for eng in list(overrides.keys()):
                    cur_ov = overrides.get(eng)
                    if not isinstance(cur_ov, dict):
                        continue
                    if cur_ov.get("mode") != "stage_select":
                        continue
                    st_map = cur_ov.get("stages")
                    has_floor = bool(str(cur_ov.get("min_tier_id") or cur_ov.get("tier_id") or "").strip())
                    has_media = (
                        str(cur_ov.get("sound_mode") or "auto").lower() in ("none", "custom")
                        or bool(cur_ov.get("minimap_override"))
                    )
                    if (
                        not has_floor
                        and not has_media
                        and isinstance(st_map, dict)
                        and all(bool(st_map.get(sid, True)) for sid in stage_ids)
                    ):
                        overrides.pop(eng, None)
            data["version"] = 15
            changed = True

        # v16 migration:
        # Non-destructively seed Jianxin-aligned stage switches for Scroll of Wisdom (10000)
        # and Uncut Skill/Support Gems (Level 1..19 / 1..5) ONLY when absent from item_overrides,
        # never overwriting any user's manually edited switches!
        if int(data.get("version") or 0) < 16:
            overrides = data.setdefault("item_overrides", {})
            if isinstance(overrides, dict):
                active_stages = [s for s in (data.get("stages") or []) if isinstance(s, dict) and s.get("id")]
                v16_seed_keys = [
                    "Scroll of Wisdom",
                    "Uncut Skill Gem (Level 19)",
                    *[f"Uncut Skill Gem (Level {lvl})" for lvl in range(1, 19)],
                    *[f"Uncut Support Gem (Level {lvl})" for lvl in range(1, 6)],
                ]
                for eng in v16_seed_keys:
                    if eng not in overrides and eng in DEFAULT_MARKET_STAGE_OVERRIDES:
                        ov_copy = copy.deepcopy(DEFAULT_MARKET_STAGE_OVERRIDES[eng])
                        st_map = ov_copy.setdefault("stages", {})
                        for st in active_stages:
                            sid = str(st["id"])
                            if sid not in st_map:
                                src_id = str(st.get("cloned_from") or "endgame")
                                st_map[sid] = bool(st_map.get(src_id, st_map.get("endgame", True)))
                        overrides[eng] = ov_copy
            data["version"] = 16
            changed = True

        # v17 migration:
        # Non-destructively seed Jianxin-aligned stage switches for Thaumaturgic Flux (Level 8..19) (11000)
        # and Vision/Lesser Charging Runes (11100) ONLY when absent from item_overrides.
        if int(data.get("version") or 0) < 17:
            overrides = data.setdefault("item_overrides", {})
            if isinstance(overrides, dict):
                active_stages = [s for s in (data.get("stages") or []) if isinstance(s, dict) and s.get("id")]
                v17_seed_keys = [
                    "Lesser Vision Rune",
                    "Vision Rune",
                    "Greater Vision Rune",
                    "Lesser Charging Rune",
                    *[f"Thaumaturgic Flux (Level {lvl})" for lvl in range(8, 20)],
                ]
                for eng in v17_seed_keys:
                    if eng not in overrides and eng in DEFAULT_MARKET_STAGE_OVERRIDES:
                        ov_copy = copy.deepcopy(DEFAULT_MARKET_STAGE_OVERRIDES[eng])
                        st_map = ov_copy.setdefault("stages", {})
                        for st in active_stages:
                            sid = str(st["id"])
                            if sid not in st_map:
                                src_id = str(st.get("cloned_from") or "endgame")
                                st_map[sid] = bool(st_map.get(src_id, st_map.get("endgame", True)))
                        overrides[eng] = ov_copy
            data["version"] = 17
            changed = True

        # v18 migration:
        # Non-destructively seed the remaining 19 Jianxin [1..5]-aligned stage switches
        # (Charging Rune, Fenumus' Rune of Agony, Revered/Warding Starlit Ore, Jiquani/Vizoma Soul Cores,
        # Bat Idol, Kulemak's Dominion / Arbiter's Reach / Kalisa's Crescendo, and 3 Omens)
        # ONLY when absent from item_overrides — never overwriting any existing user stage switches!
        if int(data.get("version") or 0) < 18:
            overrides = data.setdefault("item_overrides", {})
            if isinstance(overrides, dict):
                active_stages = [s for s in (data.get("stages") or []) if isinstance(s, dict) and s.get("id")]
                v18_seed_keys = [
                    "Charging Rune",
                    "Fenumus' Rune of Agony",
                    "Revered Starlit Ore",
                    "Warding Starlit Ore",
                    "Jiquani's Soul Core of Quaking",
                    "Jiquani's Soul Core of Severing",
                    "Jiquani's Soul Core of Radiance",
                    "Jiquani's Soul Core of Malediction",
                    "Jiquani's Soul Core of Thundering",
                    "Jiquani's Soul Core of Targeting",
                    "Jiquani's Soul Core of Munitions",
                    "Soul Core of Vizoma",
                    "Bat Idol",
                    "Kulemak's Dominion",
                    "Arbiter's Reach",
                    "Kalisa's Crescendo",
                    "Omen of Homogenising Coronation",
                    "Omen of Homogenising Exaltation",
                    "Omen of Corruption",
                ]
                for eng in v18_seed_keys:
                    if eng not in overrides and eng in DEFAULT_MARKET_STAGE_OVERRIDES:
                        ov_copy = copy.deepcopy(DEFAULT_MARKET_STAGE_OVERRIDES[eng])
                        st_map = ov_copy.setdefault("stages", {})
                        for st in active_stages:
                            sid = str(st["id"])
                            if sid not in st_map:
                                src_id = str(st.get("cloned_from") or "endgame")
                                st_map[sid] = bool(st_map.get(src_id, st_map.get("endgame", True)))
                        overrides[eng] = ov_copy
            data["version"] = 18
            changed = True

        # v19 migration:
        # 1) Add per-category per-stage cutoff map (`category_stage_cutoffs`, empty = follow stage default).
        # 2) Fix price-inverted Crest defaults monotonically without overwriting user customizations:
        #    Uhtred's Crest of the Chalice (0.82E) -> 11000 when absent;
        #    Vorana's Crest of the Scythe (2.79E) -> 11110 only if still untouched legacy 11000.
        if int(data.get("version") or 0) < 19:
            if not isinstance(data.get("category_stage_cutoffs"), dict):
                data["category_stage_cutoffs"] = {}
            overrides = data.setdefault("item_overrides", {})
            if isinstance(overrides, dict):
                active_stages = [s for s in (data.get("stages") or []) if isinstance(s, dict) and s.get("id")]
                uhtred = "Uhtred's Crest of the Chalice"
                if uhtred not in overrides and uhtred in DEFAULT_MARKET_STAGE_OVERRIDES:
                    ov_copy = copy.deepcopy(DEFAULT_MARKET_STAGE_OVERRIDES[uhtred])
                    st_map = ov_copy.setdefault("stages", {})
                    for st in active_stages:
                        sid = str(st["id"])
                        if sid not in st_map:
                            src_id = str(st.get("cloned_from") or "endgame")
                            st_map[sid] = bool(st_map.get(src_id, st_map.get("endgame", True)))
                    overrides[uhtred] = ov_copy
                vorana = "Vorana's Crest of the Scythe"
                cur_v = overrides.get(vorana)
                legacy_vorana_11000 = {
                    "campaign": True,
                    "endgame": True,
                    "late": False,
                    "speed": False,
                    "mf": False,
                }
                if (
                    isinstance(cur_v, dict)
                    and cur_v.get("mode") == "stage_select"
                    and isinstance(cur_v.get("stages"), dict)
                    and all(cur_v["stages"].get(k) == v for k, v in legacy_vorana_11000.items())
                ):
                    cur_v["stages"]["late"] = True
                    cur_v["stages"]["speed"] = True
            data["version"] = 19
            changed = True

        # v20 migration (Live Per-Stage & Per-Category Threshold Engine):
        # 1) Retire high_value_auto_show (live cutoffs natively auto-show price spikes without fighting >=2C cutoffs).
        # 2) Normalize stage cutoff semantics: min_price == 0 means Show All, min_price > 0 means live hide below.
        #    (Untouched endgame 0.5E + hide_below_min=False -> 0.0E so Endgame keeps showing all;
        #     untouched late 0.5E + hide_below_min=False -> hide_below_min=True.)
        # 3) Release ONLY untouched legacy pure-market material stage defaults (Essences, Runes, Soul Cores,
        #    Idols, Omens, Crests, Liquid Emotions, Lineage Supports, Starlit Ore, Abyss Bones) back to live
        #    cutoff auto mode, while preserving EVERY item the user customized (stages, floor, sound, minimap)!
        if int(data.get("version") or 0) < 20:
            data.pop("high_value_auto_show", None)
            data.pop("category_stage_cutoffs", None)
            for st in data.get("stages") or []:
                if not isinstance(st, dict):
                    continue
                sid = str(st.get("id") or "")
                mp = float(st.get("min_price") or 0.0)
                if sid == "endgame" and abs(mp - 0.5) < 1e-6 and not st.get("hide_below_min", False):
                    st["min_price"] = 0.0
                    st["hide_below_min"] = False
                else:
                    st["hide_below_min"] = mp > 0.0

            overrides = data.get("item_overrides")
            if isinstance(overrides, dict):
                builtin_keys = ("campaign", "endgame", "late", "speed", "mf")
                legacy_alt_vorana = {"campaign": True, "endgame": True, "late": False, "speed": False, "mf": False}
                for eng, leg_def in LEGACY_STATIC_MATERIAL_STAGE_OVERRIDES.items():
                    cur_ov = overrides.get(eng)
                    if not isinstance(cur_ov, dict) or cur_ov.get("mode") != "stage_select":
                        continue
                    st_map = cur_ov.get("stages")
                    if not isinstance(st_map, dict):
                        continue
                    leg_st = leg_def.get("stages") or {}
                    matches_legacy = all(bool(st_map.get(k, True)) == bool(leg_st.get(k, True)) for k in builtin_keys)
                    if not matches_legacy and eng == "Vorana's Crest of the Scythe":
                        matches_legacy = all(bool(st_map.get(k, True)) == v for k, v in legacy_alt_vorana.items())
                    if not matches_legacy:
                        continue
                    has_floor = bool(str(cur_ov.get("min_tier_id") or cur_ov.get("tier_id") or "").strip())
                    has_media = (
                        str(cur_ov.get("sound_mode") or "auto").lower() in ("none", "custom")
                        or bool(cur_ov.get("minimap_override"))
                    )
                    if has_floor or has_media:
                        cur_ov["mode"] = "auto"
                        cur_ov.pop("stages", None)
                    else:
                        overrides.pop(eng, None)
            data["version"] = 20
            changed = True

        # v21 migration (Strict Pure-Price 6th Built-in Stage + Sidebar Stage Detail View):
        # Adds built-in [6].纯价格 (id='price_only', strict_price_currency=True) where ALL currency & materials
        # strictly follow ONLY this stage's price cutoff (no per-currency stage switches), while Gear & Base
        # Rules and custom rules remain fully editable per stage (cloned from 'mf' defaults).
        if int(data.get("version") or 0) < 21:
            stages_v21 = data.get("stages")
            if isinstance(stages_v21, list):
                po_def = copy.deepcopy(next(s for s in DEFAULT_STAGES if s["id"] == "price_only"))
                existing_po = next((s for s in stages_v21 if isinstance(s, dict) and s.get("id") == "price_only"), None)
                if existing_po is not None:
                    existing_po["strict_price_currency"] = True
                elif len(stages_v21) < 10:
                    insert_at = len(stages_v21)
                    for idx, st in enumerate(stages_v21):
                        if isinstance(st, dict) and st.get("id") == "mf":
                            insert_at = idx + 1
                            break
                    stages_v21.insert(insert_at, po_def)
                    for order_idx, st in enumerate(stages_v21, start=1):
                        if isinstance(st, dict):
                            st["order"] = order_idx
                            if st.get("is_custom"):
                                nm_part = str(st.get("name_zh") or st.get("id"))
                                st["filename"] = f"卡卡过滤[{order_idx}].{nm_part}.filter"
            rules_v21 = data.get("rules")
            if isinstance(rules_v21, list):
                for r in rules_v21:
                    if not isinstance(r, dict):
                        continue
                    sa = r.get("stage_actions")
                    if not isinstance(sa, dict):
                        sa = {}
                        r["stage_actions"] = sa
                    if "price_only" not in sa:
                        sa["price_only"] = sa.get("mf", r.get("action", "Show"))
                    sc = r.get("stage_conditions")
                    if isinstance(sc, dict) and "mf" in sc and "price_only" not in sc:
                        sc["price_only"] = copy.deepcopy(sc["mf"])
            data["version"] = 21
            changed = True

        # v22 migration (All 15 Lesser Runes -> Campaign-only 10000 without overwriting user edits):
        if int(data.get("version") or 0) < 22:
            overrides_v22 = data.get("item_overrides")
            if isinstance(overrides_v22, dict):
                lesser_legacy_11100 = {"campaign": True, "endgame": True, "late": True, "speed": False, "mf": False}
                for eng, def_ov in DEFAULT_MARKET_STAGE_OVERRIDES.items():
                    if not (eng.startswith("Lesser ") and eng.endswith(" Rune")):
                        continue
                    cur = overrides_v22.get(eng)
                    if cur is None:
                        overrides_v22[eng] = copy.deepcopy(def_ov)
                    elif isinstance(cur, dict) and cur.get("mode") == "stage_select":
                        st_m = cur.get("stages") or {}
                        if all(bool(st_m.get(k, True)) == v for k, v in lesser_legacy_11100.items()):
                            cur["stages"] = copy.deepcopy(def_ov["stages"])
            data["version"] = 22
            changed = True

        # v23 migration (All 19 Lesser Essences -> 11100 aligning with Jianxin Speed/MF Hide without overwriting user edits):
        if int(data.get("version") or 0) < 23:
            overrides_v23 = data.get("item_overrides")
            if isinstance(overrides_v23, dict):
                for eng, def_ov in DEFAULT_MARKET_STAGE_OVERRIDES.items():
                    if eng.startswith("Lesser Essence of ") and eng not in overrides_v23:
                        overrides_v23[eng] = copy.deepcopy(def_ov)
            data["version"] = 23
            changed = True

        # v24 migration (Replace bronze-gold tier_low default with crisp cool slate-ice white so it never
        # looks golden/divine, while preserving any custom user-chosen tier_low colors):
        if int(data.get("version") or 0) < 24:
            for t in data.get("price_tiers") or []:
                if not isinstance(t, dict) or t.get("id") != "tier_low":
                    continue
                if t.get("background_color") in ("56 44 28 242", "24 28 34 215"):
                    t["text_color"] = "235 244 252"
                    t["border_color"] = "148 184 214"
                    t["background_color"] = "32 42 54 240"
            data["version"] = 24
            changed = True

        # v25 migration:
        # 1) All 19 Lesser Essences -> 11000 (Campaign + Endgame only, hide in Late/Speed/MF)
        #    without overwriting any user-customized stage toggles.
        # 2) Seed Jianxin-aligned defaults for unpriced static-catalog Runes/Omens (Vision Rune,
        #    Greater Vision Rune, Omen of Homogenising Coronation/Exaltation, Omen of Corruption)
        #    only if absent so they don't stay open in Speed/MF due to N/A price.
        if int(data.get("version") or 0) < 25:
            overrides_v25 = data.get("item_overrides")
            if isinstance(overrides_v25, dict):
                lesser_ess_legacy_11100 = {
                    "campaign": True,
                    "endgame": True,
                    "late": True,
                    "speed": False,
                    "mf": False,
                }
                for eng, def_ov in DEFAULT_MARKET_STAGE_OVERRIDES.items():
                    if eng.startswith("Lesser Essence of "):
                        cur = overrides_v25.get(eng)
                        if cur is None:
                            overrides_v25[eng] = copy.deepcopy(def_ov)
                        elif isinstance(cur, dict) and cur.get("mode") == "stage_select":
                            st_m = cur.get("stages") or {}
                            if all(bool(st_m.get(k, True)) == v for k, v in lesser_ess_legacy_11100.items()):
                                cur["stages"] = copy.deepcopy(def_ov["stages"])
                    elif eng in (
                        "Vision Rune",
                        "Greater Vision Rune",
                        "Omen of Homogenising Coronation",
                        "Omen of Homogenising Exaltation",
                        "Omen of Corruption",
                    ):
                        if eng not in overrides_v25:
                            overrides_v25[eng] = copy.deepcopy(def_ov)
            data["version"] = 25
            changed = True

        # v26 migration: seed Thaumaturgic Flux (Level 5..7) stage defaults (11000) without overwriting user edits
        if int(data.get("version") or 0) < 26:
            overrides_v26 = data.get("item_overrides")
            if isinstance(overrides_v26, dict):
                for lvl in (5, 6, 7):
                    f_eng = f"Thaumaturgic Flux (Level {lvl})"
                    if f_eng not in overrides_v26 and f_eng in DEFAULT_MARKET_STAGE_OVERRIDES:
                        overrides_v26[f_eng] = copy.deepcopy(DEFAULT_MARKET_STAGE_OVERRIDES[f_eng])
            data["version"] = 26
            changed = True

        # Clean up legacy confusing '兜底' suffixes, backfill explicit AreaLevel & plain-language notes
        legacy_title_renames = {
            "知识卷轴(25级以上兜底)": "知识卷轴(25级以上)",
            "先驱石板(其余兜底)": "其余先驱石板",
            "魔法装备(40级后兜底)": "魔法装备(40级以上)",
            "普通装备(20级后兜底)": "普通装备(20级以上)",
        }
        explicit_area_levels = {
            "rule_0030": "AreaLevel >= 25",
            "rule_0221": "AreaLevel >= 40",
            "rule_0224": "AreaLevel >= 20",
        }
        if isinstance(rules, list):
            for r in rules:
                if not isinstance(r, dict):
                    continue
                rid = str(r.get("id") or "")
                old_t = str(r.get("title") or "")
                if old_t in legacy_title_renames:
                    r["title"] = legacy_title_renames[old_t]
                    changed = True
                if not str(r.get("note") or "").strip() and rid in BUILTIN_RULE_NOTES:
                    r["note"] = BUILTIN_RULE_NOTES[rid]
                    changed = True
                if rid in explicit_area_levels and not r.get("condition_rows"):
                    conds = r.get("extra_conditions")
                    if not isinstance(conds, list):
                        conds = []
                        r["extra_conditions"] = conds
                    if not any(isinstance(c, str) and c.strip().startswith("AreaLevel") for c in conds):
                        conds.insert(0, explicit_area_levels[rid])
                        changed = True
                # Tighten regular white gear in speed & mf to ItemLevel >= 82 (non-destructive if user customized condition_rows)
                if rid == "rule_0188" and not r.get("condition_rows"):
                    sc = r.get("stage_conditions")
                    if isinstance(sc, dict) and sc.get("speed") == ["Rarity Normal", "Corrupted False", "ItemLevel >= 81"]:
                        sc["speed"] = ["Rarity Normal", "Corrupted False", "ItemLevel >= 82"]
                        if r.get("note") == "双子弓、湮灭弓等 83 种热门白色做装底材，按阶段自动提高物等要求（剧情 50+、异界 65+、后期 80+、速刷 81+、打宝 82+），全阶段显示。":
                            r["note"] = BUILTIN_RULE_NOTES["rule_0188"]
                        changed = True
                if rid == "rule_0206" and not r.get("condition_rows"):
                    sc = r.get("stage_conditions")
                    if not isinstance(sc, dict):
                        sc = {}
                        r["stage_conditions"] = sc
                    if r.get("extra_conditions") == ["Rarity Normal", "ItemLevel >= 75"] and not sc:
                        sc["speed"] = ["Rarity Normal", "ItemLevel >= 82"]
                        sc["mf"] = ["Rarity Normal", "ItemLevel >= 82"]
                        sc["price_only"] = ["Rarity Normal", "ItemLevel >= 82"]
                        if r.get("note") == "75 物等以上的太阳项链、黄金项链等 3 种高价值白色首饰，全阶段显示。":
                            r["note"] = BUILTIN_RULE_NOTES["rule_0206"]
                        changed = True

        # v27 migration: sync curated v0.3.3 stage filter defaults without overwriting user custom edits
        if int(data.get("version") or 0) < 27:
            overrides_v27 = data.get("item_overrides")
            if isinstance(overrides_v27, dict):
                old_11110 = {"campaign": True, "endgame": True, "late": True, "speed": True, "mf": False}
                old_11100 = {"campaign": True, "endgame": True, "late": True, "speed": False, "mf": False}
                for eng in ("Arcanist's Etcher", "Greater Jeweller's Orb", "Artificer's Orb", "Blacksmith's Whetstone"):
                    cur = overrides_v27.get(eng)
                    if isinstance(cur, dict) and cur.get("mode") == "stage_select":
                        st_m = cur.get("stages") or {}
                        if all(bool(st_m.get(k, True)) == v for k, v in old_11110.items()):
                            cur["stages"] = copy.deepcopy(DEFAULT_MARKET_STAGE_OVERRIDES[eng]["stages"])
                vs_cur = overrides_v27.get("Vaal Siphoner")
                if isinstance(vs_cur, dict) and vs_cur.get("mode") == "stage_select":
                    st_m = vs_cur.get("stages") or {}
                    has_extra = any(k not in ("mode", "stages") for k in vs_cur)
                    if not has_extra and all(bool(st_m.get(k, True)) == v for k, v in old_11100.items()):
                        overrides_v27.pop("Vaal Siphoner", None)
                for eng in (
                    "Adept Rune",
                    "Ancient Diluted Liquid Greed",
                    "Ancient Diluted Liquid Ire",
                    "Ancient Rune of Animosity",
                    "Ancient Rune of Detonation",
                    "Ancient Rune of Prowess",
                    "Armourer's Scrap",
                    "Body Rune",
                    "Diluted Liquid Ire",
                    "Gemcutter's Prism",
                    "Glassblower's Bauble",
                    "Greater Adept Rune",
                    "Greater Body Rune",
                    "Greater Charging Rune",
                    "Greater Resolve Rune",
                    "Iron Rune",
                    "Lady Hestra's Rune of Winter",
                    "Omen of Answered Prayers",
                    "Omen of Bartering",
                    "Omen of Dextral Exaltation",
                    "Omen of Greater Exaltation",
                    "Omen of Refreshment",
                    "Perfect Rebirth Rune",
                    "Perfect Vision Rune",
                    "Robust Rune",
                    "Stone Rune",
                    "Warding Rune of Courage",
                    "Warding Rune of Protection",
                    "Warding Rune of Symbiosis",
                ):
                    if eng not in overrides_v27 and eng in DEFAULT_MARKET_STAGE_OVERRIDES:
                        overrides_v27[eng] = copy.deepcopy(DEFAULT_MARKET_STAGE_OVERRIDES[eng])
            data["version"] = 27
            changed = True

        if changed and int(data.get("version") or 0) < 27:
            data["version"] = 27
        return changed

    def load_config(self) -> dict[str, Any]:
        if not self.config_file.exists():
            cfg = self.build_default_config()
            self.save_config(cfg)
            return cfg
        try:
            data = json.loads(self.config_file.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                # Fill any newly added keys gracefully
                defaults = self.build_default_config()
                for k, v in defaults.items():
                    if k in ("data_sources", "app_update") and isinstance(data.get(k), dict):
                        merged_dict = copy.deepcopy(v)
                        merged_dict.update(data[k])
                        data[k] = merged_dict
                    else:
                        data.setdefault(k, v)
                if self._migrate_config_for_late_stage(data):
                    try:
                        self.save_config(data)
                    except OSError:
                        pass
                return data
        except (OSError, json.JSONDecodeError):
            pass
        cfg = self.build_default_config()
        self.save_config(cfg)
        return cfg

    def save_config(self, config: dict[str, Any]) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        tmp = self.config_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.config_file)

    def load_price_cache(self) -> dict[str, Any] | None:
        if not self.price_cache_file.exists():
            return None
        try:
            data = json.loads(self.price_cache_file.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                from .intl_fallback import decode_trade2_static_icon
                from .models import normalize_exchange_category, sort_exchange_categories
                from .zh_names import translate_item_name_zh

                items = data.get("items")
                if isinstance(items, list):
                    base_cat = self.load_base_items_catalog()
                    cat_cn_lookup = {
                        str(x.get("en") or "").strip(): str(x.get("zh") or "").strip()
                        for x in (base_cat.get("items") or [])
                        if isinstance(x, dict)
                        and str(x.get("en") or "").strip()
                        and str(x.get("zh") or "").strip()
                        and str(x.get("zh") or "").strip() != str(x.get("en") or "").strip()
                    }
                    repaired = False
                    seen_cats: set[str] = set()
                    for it in items:
                        if not isinstance(it, dict):
                            continue
                        eng = str(it.get("engname") or "").strip()
                        if not eng:
                            continue
                        # 1. Normalize category to exact 15 in-game Currency Exchange tabs
                        norm_cat = normalize_exchange_category(eng, str(it.get("category") or ""))
                        if norm_cat and it.get("category") != norm_cat:
                            it["category"] = norm_cat
                            repaired = True
                        if norm_cat:
                            seen_cats.add(norm_cat)
                        # 2. Repair broken icon URLs (poe.game.qq.com/gen/image & /Currency/QuestItems/ 404)
                        cur_ico = str(it.get("icon") or "").strip()
                        if "/Art/2DItems/Currency/QuestItems/" in cur_ico:
                            it["icon"] = cur_ico.replace(
                                "/Art/2DItems/Currency/QuestItems/", "/Art/2DItems/QuestItems/"
                            )
                            repaired = True
                        elif "poe.game.qq.com/gen/image/" in cur_ico:
                            prim, fb = decode_trade2_static_icon(cur_ico)
                            if prim and prim != cur_ico:
                                it["icon"] = prim
                                if fb:
                                    it["icon_fallback"] = fb
                                repaired = True
                        # 3. Calibrate non-CN-main item names against official CN catalog
                        if it.get("source") != "poecurrency_cn":
                            zh_fix = translate_item_name_zh(eng, cn_name_lookup=cat_cn_lookup)
                            if zh_fix and zh_fix != eng and it.get("item_name") != zh_fix:
                                it["item_name"] = zh_fix
                                repaired = True
                    ordered_cats = sort_exchange_categories(seen_cats)
                    if ordered_cats and data.get("categories") != ordered_cats:
                        data["categories"] = ordered_cats
                        repaired = True
                    if repaired:
                        try:
                            self.save_price_cache(data)
                        except OSError:
                            pass
                return data
        except (OSError, json.JSONDecodeError):
            pass
        return None

    def save_price_cache(self, snapshot: dict[str, Any]) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        tmp = self.price_cache_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.price_cache_file)
