"""Configuration, cache, sound pack, and Windows POE2 path storage for KaKa Filter."""

from __future__ import annotations

import copy
import json
import os
import pathlib
import shutil
from typing import Any

from .cn_catalog_patch import apply_cn_catalog_translations
from .color_scheme import _STYLES, apply_kaka_color_scheme
from .filter_parser import parse_multistage_reference_filters
from .models import (
    BRAND_NAME_ZH,
    DEFAULT_APP_UPDATE,
    DEFAULT_DATA_SOURCES,
    DEFAULT_HIGH_VALUE_AUTO_SHOW,
    DEFAULT_IDLE_TIMEOUT_MINUTES,
    DEFAULT_MARKET_STAGE_OVERRIDES,
    DEFAULT_PRICE_TIERS,
    DEFAULT_STAGES,
    DEFAULT_UNIQUE_TIERS,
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
            "version": 48,
            "language": "zh",
            "api_url": PRICE_API_URL,
            "display_unit": "d",
            "output_dir": "auto",
            "replace_sounds_on_update": False,
            "idle_timeout_minutes": DEFAULT_IDLE_TIMEOUT_MINUTES,
            "app_update": copy.deepcopy(DEFAULT_APP_UPDATE),
            "data_sources": copy.deepcopy(DEFAULT_DATA_SOURCES),
            "stages": copy.deepcopy(DEFAULT_STAGES),
            "price_tiers": copy.deepcopy(DEFAULT_PRICE_TIERS),
            "unique_tiers": copy.deepcopy(DEFAULT_UNIQUE_TIERS),
            "rules": self.load_default_rules(),
            "item_overrides": copy.deepcopy(DEFAULT_MARKET_STAGE_OVERRIDES),
            "tablet_overrides": {},
            "unique_overrides": {},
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

        # v28 migration: remove redundant currency rules now owned by Market tab (Scroll of Wisdom,
        # Wombgifts, Exceptional Verisium, Flux Lv20) and move remaining Wombgifts rule into 裂隙 section.
        if int(data.get("version") or 0) < 28:
            if isinstance(rules, list):
                redundant_ids = {"rule_0029", "rule_0030", "rule_0122", "rule_0127", "rule_0133"}
                new_rules: list[dict[str, Any]] = []
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    if rid in redundant_ids and not r.get("condition_rows") and not r.get("stage_condition_rows"):
                        continue
                    if rid == "rule_0134":
                        if r.get("section") == "先祖秘藏":
                            r["section"] = "裂隙"
                    new_rules.append(r)
                for idx_r, r in enumerate(new_rules):
                    r["order"] = idx_r
                data["rules"] = new_rules
                rules = new_rules
            data["version"] = 28
            changed = True

        # v29 migration: move Uncut Skill/Spirit/Support Gems (rule_0139..0144) completely to Market tab
        # and apply per-stage level defaults (Skill Lv19+ & Spirit Lv18+ in late/speed/mf; all in campaign/endgame).
        if int(data.get("version") or 0) < 29:
            if isinstance(rules, list):
                uncut_gem_rule_ids = {
                    "rule_0139",
                    "rule_0140",
                    "rule_0141",
                    "rule_0142",
                    "rule_0143",
                    "rule_0144",
                }
                pruned_v29: list[dict[str, Any]] = []
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    if rid in uncut_gem_rule_ids and not r.get("condition_rows") and not r.get("stage_condition_rows"):
                        continue
                    pruned_v29.append(r)
                for idx_r, r in enumerate(pruned_v29):
                    r["order"] = idx_r
                data["rules"] = pruned_v29
                rules = pruned_v29

            overrides_v29 = data.setdefault("item_overrides", {})
            if isinstance(overrides_v29, dict):
                active_stages_v29 = [s for s in (data.get("stages") or []) if isinstance(s, dict) and s.get("id")]
                old_skill_low = {"campaign": True, "endgame": True, "late": True, "speed": False, "mf": False}
                old_skill_19 = {"campaign": True, "endgame": True, "late": True, "speed": True, "mf": False}
                v29_gem_keys = [
                    *[f"Uncut Skill Gem (Level {lvl})" for lvl in range(1, 21)],
                    *[f"Uncut Spirit Gem (Level {lvl})" for lvl in range(4, 21)],
                ]
                for eng in v29_gem_keys:
                    def_ov = DEFAULT_MARKET_STAGE_OVERRIDES.get(eng)
                    if not def_ov:
                        continue
                    cur_ov = overrides_v29.get(eng)
                    if not isinstance(cur_ov, dict):
                        ov_copy = copy.deepcopy(def_ov)
                        st_map = ov_copy.setdefault("stages", {})
                        for st in active_stages_v29:
                            if st.get("strict_price_currency"):
                                continue
                            sid = str(st["id"])
                            if sid not in st_map:
                                src_id = str(st.get("cloned_from") or "endgame")
                                st_map[sid] = bool(st_map.get(src_id, st_map.get("endgame", True)))
                        overrides_v29[eng] = ov_copy
                    elif cur_ov.get("mode") == "stage_select" and isinstance(cur_ov.get("stages"), dict):
                        has_media = (
                            str(cur_ov.get("sound_mode") or "auto").lower() in ("none", "custom")
                            or bool(cur_ov.get("minimap_override"))
                            or bool(cur_ov.get("min_tier_id") or cur_ov.get("tier_id"))
                        )
                        if has_media:
                            continue
                        cur_st = cur_ov["stages"]
                        is_old_skill_low = eng.startswith("Uncut Skill Gem (Level ") and eng != "Uncut Skill Gem (Level 19)" and eng != "Uncut Skill Gem (Level 20)" and all(
                            bool(cur_st.get(k)) == v for k, v in old_skill_low.items()
                        )
                        is_old_skill_19 = eng == "Uncut Skill Gem (Level 19)" and all(
                            bool(cur_st.get(k)) == v for k, v in old_skill_19.items()
                        )
                        if is_old_skill_low or is_old_skill_19:
                            for k, v in def_ov["stages"].items():
                                cur_st[k] = v
            data["version"] = 29
            changed = True

        # v30 migration: remove redundant Thaumaturgic Flux base rule (rule_0123, Lv5~20 all live in Market),
        # rename rule_0134 ("剩余孕育赠礼" -> "其它孕育赠礼"), and rename rule_0230 ("未知新物品提醒", Scheme B).
        if int(data.get("version") or 0) < 30:
            if isinstance(rules, list):
                pruned_v30: list[dict[str, Any]] = []
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    if rid == "rule_0123" and not r.get("condition_rows") and not r.get("stage_condition_rows"):
                        continue
                    if rid == "rule_0134" and r.get("title") == "剩余孕育赠礼":
                        r["title"] = "其它孕育赠礼"
                    if rid == "rule_0230":
                        if r.get("title") == "全局兜底 · 其余未命中物品":
                            r["title"] = "未知新物品提醒"
                        r["price_mode"] = "fixed_show"
                        sa_230 = r.get("stage_actions")
                        if isinstance(sa_230, dict):
                            for k in list(sa_230.keys()):
                                sa_230[k] = "Show"
                    pruned_v30.append(r)
                for idx_r, r in enumerate(pruned_v30):
                    r["order"] = idx_r
                data["rules"] = pruned_v30
                rules = pruned_v30
            data["version"] = 30
            changed = True

        # v31 migration: restructure legacy 全局装备 + 开荒装备 into the unidentified-first 7-section
        # gear architecture (特定基底 / 卓越装备 / 已鉴定词缀 / 白装底材 / 魔法装备 / 稀有装备 / 开荒装备含带孔拆巧匠石),
        # while preserving all non-gear rules and all user-created custom rules (rule_custom_*).
        if int(data.get("version") or 0) < 31:
            if isinstance(rules, list):
                new_gear_sections = {
                    "特定基底",
                    "卓越装备",
                    "已鉴定词缀",
                    "白装底材",
                    "魔法装备",
                    "稀有装备",
                    "开荒装备",
                }
                legacy_gear_sections = {"全局装备", "开荒装备"} | new_gear_sections
                default_rules_v31 = self.load_default_rules()
                restructured_gear = [
                    copy.deepcopy(dr)
                    for dr in default_rules_v31
                    if isinstance(dr, dict) and dr.get("section") in new_gear_sections
                ]
                active_stages_v31 = [s for s in (data.get("stages") or []) if isinstance(s, dict) and s.get("id")]
                for nr in restructured_gear:
                    sa_map = nr.setdefault("stage_actions", {})
                    sc_map = nr.setdefault("stage_conditions", {})
                    for st in active_stages_v31:
                        sid = str(st["id"])
                        if sid not in sa_map:
                            src_id = "mf" if sid == "price_only" else str(st.get("cloned_from") or "endgame")
                            sa_map[sid] = sa_map.get(src_id, sa_map.get("endgame", nr.get("action", "Show")))
                        if sid not in sc_map:
                            src_id = "mf" if sid == "price_only" else str(st.get("cloned_from") or "")
                            if src_id and src_id in sc_map:
                                sc_map[sid] = copy.deepcopy(sc_map[src_id])

                prefix_v31: list[dict[str, Any]] = []
                suffix_v31: list[dict[str, Any]] = []
                custom_gear_v31: list[dict[str, Any]] = []
                seen_gear_v31 = False
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    is_custom = rid.startswith("rule_custom_") or bool(r.get("is_custom"))
                    sec = str(r.get("section") or "")
                    if sec in legacy_gear_sections and not is_custom:
                        seen_gear_v31 = True
                        continue
                    if sec in legacy_gear_sections and is_custom:
                        custom_gear_v31.append(r)
                        continue
                    if not seen_gear_v31:
                        prefix_v31.append(r)
                    else:
                        suffix_v31.append(r)

                merged_v31 = prefix_v31 + custom_gear_v31 + restructured_gear + suffix_v31
                for idx_r, r in enumerate(merged_v31):
                    r["order"] = idx_r
                data["rules"] = merged_v31
                rules = merged_v31
            data["version"] = 31
            changed = True

        # v32 migration: move static Unique base-list / catch-all rules (rule_0060..0065, 0070, 0172, 0180)
        # into the dedicated dynamic 「传奇装备」 tab (unique_overrides), while keeping the 7 special-condition
        # Unique rules (双瓦/瓦尔/卡兰德之触/三孔/两孔传奇) at top priority in 「高价传奇」.
        if int(data.get("version") or 0) < 32:
            if not isinstance(data.get("unique_overrides"), dict):
                data["unique_overrides"] = {}
            if isinstance(rules, list):
                retired_static_unique_ids = {
                    "rule_0060",
                    "rule_0061",
                    "rule_0062",
                    "rule_0063",
                    "rule_0064",
                    "rule_0065",
                    "rule_0070",
                    "rule_0172",
                    "rule_0180",
                }
                pruned_v32: list[dict[str, Any]] = []
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    if (
                        rid in retired_static_unique_ids
                        and not r.get("condition_rows")
                        and not r.get("stage_condition_rows")
                    ):
                        continue
                    pruned_v32.append(r)
                for idx_r, r in enumerate(pruned_v32):
                    r["order"] = idx_r
                data["rules"] = pruned_v32
                rules = pruned_v32
            data["version"] = 32
            changed = True

        # v33 migration:
        # 1) Consolidate 1-rule orphan league/stack sections (全局通货 / 先祖秘藏 / 裂隙) into 全局配置
        #    so there are zero single-rule orphan categories.
        # 2) Apply the refined cohesive per-section color families (cosmic 特定基底, unified 卓越装备 incl. 双瓦装备,
        #    graded sub-tiers across all non-global/non-leveling sections) onto built-in rules while leaving
        #    user custom rules untouched.
        if int(data.get("version") or 0) < 33:
            if isinstance(rules, list):
                orphan_to_global_ids = {"rule_0016", "rule_0128", "rule_0134"}
                moved_global: list[dict[str, Any]] = []
                remaining_v33: list[dict[str, Any]] = []
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    if rid in orphan_to_global_ids and r.get("section") in ("全局通货", "先祖秘藏", "裂隙"):
                        r["section"] = "全局配置"
                        moved_global.append(r)
                    else:
                        remaining_v33.append(r)
                if moved_global:
                    insert_at = next(
                        (i for i, r in enumerate(remaining_v33) if r.get("section") == "全局配置"),
                        len(remaining_v33),
                    )
                    remaining_v33[insert_at:insert_at] = moved_global
                builtin_to_restyle = [
                    r
                    for r in remaining_v33
                    if isinstance(r, dict)
                    and not (str(r.get("id") or "").startswith("rule_custom_") or bool(r.get("is_custom")))
                    and str(r.get("section") or "") not in ("全局配置", "开荒装备")
                ]
                apply_kaka_color_scheme(builtin_to_restyle)
                for idx_r, r in enumerate(remaining_v33):
                    r["order"] = idx_r
                data["rules"] = remaining_v33
                rules = remaining_v33
            data["version"] = 33
            changed = True

        # v34 migration:
        # 1) Add dedicated `unique_tiers` (Burnt-Orange / Copper-Gold Unique visual family, always-on Unique voices).
        # 2) Simplify 高价传奇 from 7 rules down to 5 crisp special-condition rules (retiring redundant split
        #    rule_0056 & rule_0058 while broadening rule_0057 三孔传奇 to Sockets >= 3).
        # 3) Map any legacy tier_* IDs in unique_overrides to matching utier_* IDs.
        if int(data.get("version") or 0) < 34:
            if not isinstance(data.get("unique_tiers"), list) or not data.get("unique_tiers"):
                data["unique_tiers"] = copy.deepcopy(DEFAULT_UNIQUE_TIERS)
            u_ov = data.get("unique_overrides")
            if isinstance(u_ov, dict):
                t_map = {
                    "tier_d100": "utier_d30",
                    "tier_d30": "utier_d30",
                    "tier_d10": "utier_d10",
                    "tier_d1": "utier_d1",
                    "tier_c1": "utier_c1",
                    "tier_low": "utier_low",
                }
                for ov in u_ov.values():
                    if not isinstance(ov, dict):
                        continue
                    for k in ("min_tier_id", "tier_id"):
                        if ov.get(k) in t_map:
                            ov[k] = t_map[ov[k]]
            if isinstance(rules, list):
                pruned_v34: list[dict[str, Any]] = []
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    if rid in ("rule_0056", "rule_0058") and not r.get("condition_rows") and not r.get("stage_condition_rows"):
                        continue
                    if rid == "rule_0057" and not r.get("condition_rows") and not r.get("stage_condition_rows"):
                        r["title"] = "三孔及以上传奇"
                        r["classes"] = []
                        r["extra_conditions"] = ["Rarity Unique", "Sockets >= 3"]
                        r["note"] = BUILTIN_RULE_NOTES.get("rule_0057", r.get("note", ""))
                    if rid == "rule_0059" and not r.get("condition_rows") and not r.get("stage_condition_rows"):
                        r["note"] = BUILTIN_RULE_NOTES.get("rule_0059", r.get("note", ""))
                    pruned_v34.append(r)
                for idx_r, r in enumerate(pruned_v34):
                    r["order"] = idx_r
                data["rules"] = pruned_v34
                rules = pruned_v34
            data["version"] = 34
            changed = True

        # v35 migration (4-Tier Unique Grading + Clean Self-Contained Notes):
        # 1) Migrate untouched 5-tier default unique_tiers (with utier_d30) to the streamlined 4-tier
        #    DEFAULT_UNIQUE_TIERS (超级传奇/高级传奇/进阶传奇/普通传奇, with 进阶传奇.mp3).
        # 2) Remap any utier_d30 references in unique_overrides -> utier_d10.
        # 3) Refresh untouched built-in rule notes to remove base/unique counts & cross-rule references.
        if int(data.get("version") or 0) < 35:
            cur_u_tiers = data.get("unique_tiers")
            if isinstance(cur_u_tiers, list):
                cur_ids = [str(t.get("id") or "") for t in cur_u_tiers if isinstance(t, dict)]
                if cur_ids == ["utier_d30", "utier_d10", "utier_d1", "utier_c1", "utier_low"]:
                    data["unique_tiers"] = copy.deepcopy(DEFAULT_UNIQUE_TIERS)
                else:
                    for t in cur_u_tiers:
                        if isinstance(t, dict) and t.get("id") == "utier_c1" and str(t.get("sound_file") or "") == "传奇装备.mp3":
                            t["sound_file"] = "进阶传奇.mp3"
            else:
                data["unique_tiers"] = copy.deepcopy(DEFAULT_UNIQUE_TIERS)

            u_ov = data.get("unique_overrides")
            if isinstance(u_ov, dict):
                for ov in u_ov.values():
                    if not isinstance(ov, dict):
                        continue
                    for k in ("min_tier_id", "tier_id"):
                        if ov.get(k) == "utier_d30":
                            ov[k] = "utier_d10"

            data["version"] = 35
            changed = True

        # v36 migration (Fix multi-socket Unique coverage & >= socket operators):
        # Clear legacy 2H/Chest-only classes on rule_0057 so Sockets >= 3 covers ALL equipment slots
        # (including 1H/Helm/Glove/Boot/Shield 3-socket & 4/5/6-socket Uniques), rename to "三孔及以上传奇",
        # and broaden rule_0182/rule_0184 to Sockets >= 4 / Sockets >= 3.
        if int(data.get("version") or 0) < 36:
            if isinstance(rules, list):
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    has_custom_conds = bool(r.get("condition_rows") or r.get("stage_condition_rows"))
                    if rid == "rule_0057" and not has_custom_conds:
                        if r.get("title") in ("三孔传奇", ""):
                            r["title"] = "三孔及以上传奇"
                        r["classes"] = []
                        r["extra_conditions"] = ["Rarity Unique", "Sockets >= 3"]
                        if not str(r.get("note") or "").strip() or "天然 3 孔及以上的传奇暗金装备" in str(r.get("note") or ""):
                            r["note"] = BUILTIN_RULE_NOTES.get("rule_0057", r.get("note", ""))
                    elif rid == "rule_0182" and not has_custom_conds:
                        r["extra_conditions"] = [
                            "Sockets >= 4" if str(c).strip() == "Sockets 4" else c
                            for c in (r.get("extra_conditions") or [])
                        ]
                    elif rid == "rule_0184" and not has_custom_conds:
                        r["extra_conditions"] = [
                            "Sockets >= 3" if str(c).strip() == "Sockets 3" else c
                            for c in (r.get("extra_conditions") or [])
                        ]
            data["version"] = 36
            changed = True

        # v37 migration (Full Audit Hardening + Perfect Rune Live-Cutoff Release):
        # 1) Exact BaseType matching for 卡兰德之触 (Ring), 蓝玉/红玉/翡翠 (Sapphire/Ruby/Emerald), and 金币 (Gold).
        # 2) Narrow rule_0147 (技能石) from broad "Gem" to ["Skill Gem", "Support Gem"] so future Uncut Gems never hide.
        # 3) Add missing POE2 weapon classes (One Hand Axes, Two Hand Axes, Flails) to socket/quality/leveling rules.
        # 4) Add Rarity <= Rare guard to 17 non-Unique Charm/Flask/Relic/Jewel/Exceptional rules (category-reorder safe).
        # 5) Release untouched Perfect Rebirth Rune & Perfect Vision Rune overrides back to live price cutoffs.
        if int(data.get("version") or 0) < 37:
            exact_bt_rids = {"rule_0055", "rule_0177", "rule_0178", "rule_0179", "rule_0227", "rule_0228"}
            add_1h_rids = {"rule_0059", "rule_0184", "rule_0185"}
            add_2h_rids = {"rule_0182", "rule_0183"}
            add_all_wep_rids = {
                "rule_0181", "rule_0218", "rule_0219", "rule_0220", "rule_0221",
                "rule_0222", "rule_0223", "rule_0224", "rule_0321",
            }
            non_unique_guard_rids = {
                "rule_0066", "rule_0067", "rule_0068", "rule_0069", "rule_0071",
                "rule_0173", "rule_0174", "rule_0175", "rule_0176", "rule_0177", "rule_0178", "rule_0179",
                "rule_0181", "rule_0182", "rule_0183", "rule_0184", "rule_0185",
            }
            if isinstance(rules, list):
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    has_custom_conds = bool(r.get("condition_rows") or r.get("stage_condition_rows"))
                    if rid in exact_bt_rids and not has_custom_conds:
                        r["base_type_exact"] = True
                    if rid == "rule_0147" and not has_custom_conds:
                        if list(r.get("classes") or []) == ["Gem"]:
                            r["classes"] = ["Skill Gem", "Support Gem"]
                    if rid in add_1h_rids and not has_custom_conds:
                        cls_list = list(r.get("classes") or [])
                        for c_add in ("One Hand Axes", "Flails"):
                            if c_add not in cls_list:
                                cls_list.append(c_add)
                        r["classes"] = cls_list
                    elif rid in add_2h_rids and not has_custom_conds:
                        cls_list = list(r.get("classes") or [])
                        if "Two Hand Axes" not in cls_list:
                            cls_list.append("Two Hand Axes")
                        r["classes"] = cls_list
                    elif rid in add_all_wep_rids and not has_custom_conds:
                        cls_list = list(r.get("classes") or [])
                        for c_add in ("One Hand Axes", "Two Hand Axes", "Flails"):
                            if c_add not in cls_list:
                                cls_list.append(c_add)
                        r["classes"] = cls_list
                    if rid in non_unique_guard_rids and not has_custom_conds:
                        ex = list(r.get("extra_conditions") or [])
                        if not any("Rarity" in str(c) for c in ex):
                            r["extra_conditions"] = ["Rarity <= Rare", *ex]
                        sc = r.get("stage_conditions")
                        if isinstance(sc, dict):
                            for sk, sv in list(sc.items()):
                                if isinstance(sv, list) and not any("Rarity" in str(c) for c in sv):
                                    sc[sk] = ["Rarity <= Rare", *sv]

            # Release untouched legacy Perfect Rune stage locks back to live price cutoffs
            ov_v37 = data.get("item_overrides")
            if isinstance(ov_v37, dict):
                legacy_11100 = {"campaign": True, "endgame": True, "late": True, "speed": False, "mf": False}
                for rune_eng in ("Perfect Rebirth Rune", "Perfect Vision Rune"):
                    ov_item = ov_v37.get(rune_eng)
                    if not isinstance(ov_item, dict):
                        continue
                    has_extra_cfg = bool(
                        ov_item.get("min_tier_id")
                        or ov_item.get("tier_id")
                        or ov_item.get("minimap_override")
                        or str(ov_item.get("sound_mode") or "auto").lower() in ("custom", "none")
                    )
                    st_map = ov_item.get("stages") or {}
                    matches_legacy = (
                        ov_item.get("mode") == "stage_select"
                        and all(bool(st_map.get(k)) == v for k, v in legacy_11100.items())
                    )
                    if matches_legacy and not has_extra_cfg:
                        ov_v37.pop(rune_eng, None)

            data["version"] = 37
            changed = True

        # v38 migration (High-iLvl Gear & Flask Hardening + White-Base White Background + Configurable 15m Idle):
        # 1) Fix high-iLvl White crafting bases (rule_0186/0187/0206) so low-level ilvl 50-80 drops NEVER
        #    trigger 高物等装备.mp3: raise thresholds to 81+ (campaign/endgame/late) & 82+ (speed/mf/price_only),
        #    and enable exact BaseType matching on explicit gear base lists.
        # 2) Tighten Flask rules (rule_0071~0075): exact BaseType, Corrupted False on 高物等药剂, Rarity <= Magic
        #    on 品质药剂 with stage-appropriate cutoffs (Hide in speed/mf/price_only so low-tier flasks never leak).
        # 3) Restrict rule_0217 (高阶级通用蓝装) to equipment classes only and add ItemLevel floors to Magic/Rare
        #    endgame gear rules (rule_0217, 0301~0303, 0311~0320) so low-level items never masquerade as endgame drops.
        # 4) Restore crisp White background (白底, zero green) on all untouched 白装底材 rules.
        # 5) Default idle_timeout_minutes to 15.
        if int(data.get("version") or 0) < 38:
            data.setdefault("idle_timeout_minutes", DEFAULT_IDLE_TIMEOUT_MINUTES)
            all_equip_classes = [
                "Wands", "Sceptres", "Spears", "One Hand Maces", "Bows", "Staves", "Quarterstaves",
                "Crossbows", "Talismans", "Two Hand Maces", "Quivers", "Foci", "Shields", "Bucklers",
                "Body Armours", "Helmets", "Gloves", "Boots", "Amulets", "Rings", "Belts",
                "One Hand Swords", "Two Hand Swords", "Daggers", "Traps", "Targes",
                "One Hand Axes", "Two Hand Axes", "Flails",
            ]
            exact_gear_rids = {
                "rule_0071", "rule_0072", "rule_0074", "rule_0075",
                "rule_0186", "rule_0187", "rule_0206", "rule_0191",
                "rule_0209", "rule_0210", "rule_0211",
                "rule_0301", "rule_0302", "rule_0303",
                "rule_0311", "rule_0313", "rule_0315", "rule_0317", "rule_0319",
            }
            white_palette_map = {
                "rule_0191": ("white_chance", {"54 48 34 248"}),
                "rule_0192": ("white_gloves75", {"26 70 58 246"}),
                "rule_0186": ("white_weapon", {"22 62 50 246"}),
                "rule_0187": ("white_upgrade", {"22 54 58 244"}),
                "rule_0206": ("white_choice", {"30 58 42 244"}),
                "rule_0205": ("white_jewelry82", {"32 46 58 242"}),
                "rule_0209": ("white_res_ring", {"20 24 28 225"}),
            }
            if isinstance(rules, list):
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    has_custom_conds = bool(r.get("condition_rows") or r.get("stage_condition_rows"))

                    # Restore white-base crisp white background if still using untouched v33 green/dark defaults
                    if rid in white_palette_map:
                        pal_key, legacy_bgs = white_palette_map[rid]
                        if str(r.get("background_color") or "") in legacy_bgs and pal_key in _STYLES:
                            r.update(_STYLES[pal_key])

                    if has_custom_conds:
                        continue

                    if rid in exact_gear_rids:
                        r["base_type_exact"] = True

                    if rid == "rule_0071":
                        r["extra_conditions"] = ["Rarity <= Magic", "Corrupted False", "Quality >= 21"]
                        r["stage_conditions"] = {
                            "mf": ["Rarity <= Magic", "Corrupted False", "Quality >= 25"],
                            "price_only": ["Rarity <= Magic", "Corrupted False", "Quality >= 25"],
                        }
                    elif rid == "rule_0072":
                        r["extra_conditions"] = ["Rarity Normal Magic", "Corrupted False", "ItemLevel >= 82"]
                        r["stage_conditions"] = {
                            "speed": ["Rarity Normal", "Corrupted False", "ItemLevel >= 82"],
                            "mf": ["Rarity Normal", "Corrupted False", "ItemLevel >= 83"],
                            "price_only": ["Rarity Normal", "Corrupted False", "ItemLevel >= 83"],
                        }
                    elif rid == "rule_0073":
                        r["extra_conditions"] = ["Rarity <= Magic", "Quality >= 5"]
                        r["stage_conditions"] = {
                            "endgame": ["Rarity <= Magic", "Quality >= 10"],
                            "late": ["Rarity <= Magic", "Quality >= 15"],
                            "speed": ["Rarity <= Magic", "Quality >= 15"],
                            "mf": ["Rarity <= Magic", "Quality >= 15"],
                            "price_only": ["Rarity <= Magic", "Quality >= 15"],
                        }
                        sa_73 = r.get("stage_actions")
                        if isinstance(sa_73, dict) and sa_73.get("speed") == "Show" and sa_73.get("mf") == "Hide":
                            sa_73["speed"] = "Hide"
                    elif rid in ("rule_0186", "rule_0187", "rule_0206"):
                        r["extra_conditions"] = ["Rarity Normal", "Corrupted False", "ItemLevel >= 81"]
                        r["stage_conditions"] = {
                            "endgame": ["Rarity Normal", "Corrupted False", "ItemLevel >= 81"],
                            "late": ["Rarity Normal", "Corrupted False", "ItemLevel >= 81"],
                            "speed": ["Rarity Normal", "Corrupted False", "ItemLevel >= 82"],
                            "mf": ["Rarity Normal", "Corrupted False", "ItemLevel >= 82"],
                            "price_only": ["Rarity Normal", "Corrupted False", "ItemLevel >= 82"],
                        }
                    elif rid in ("rule_0301", "rule_0302", "rule_0303"):
                        r["extra_conditions"] = ["Rarity Magic", "Corrupted False", "ItemLevel >= 65", "UnidentifiedItemTier >= 1"]
                        r["stage_conditions"] = {
                            "endgame": ["Rarity Magic", "Corrupted False", "ItemLevel >= 75", "UnidentifiedItemTier >= 2"],
                            "late": ["Rarity Magic", "Corrupted False", "ItemLevel >= 80", "UnidentifiedItemTier >= 2"],
                            "speed": ["Rarity Magic", "Corrupted False", "ItemLevel >= 81", "UnidentifiedItemTier >= 3"],
                            "mf": ["Rarity Magic", "Corrupted False", "ItemLevel >= 82", "UnidentifiedItemTier >= 3"],
                            "price_only": ["Rarity Magic", "Corrupted False", "ItemLevel >= 82", "UnidentifiedItemTier >= 3"],
                        }
                    elif rid == "rule_0217":
                        if not (r.get("classes") or []):
                            r["classes"] = list(all_equip_classes)
                        r["extra_conditions"] = ["Rarity Magic", "UnidentifiedItemTier >= 2"]
                        r["stage_conditions"] = {
                            "endgame": ["Rarity Magic", "ItemLevel >= 65", "UnidentifiedItemTier >= 3"],
                            "late": ["Rarity Magic", "ItemLevel >= 78", "UnidentifiedItemTier >= 3"],
                            "speed": ["Rarity Magic", "ItemLevel >= 80", "UnidentifiedItemTier >= 4"],
                            "mf": ["Rarity Magic", "ItemLevel >= 81", "UnidentifiedItemTier >= 5"],
                            "price_only": ["Rarity Magic", "ItemLevel >= 81", "UnidentifiedItemTier >= 5"],
                        }
                    elif rid in ("rule_0311", "rule_0313", "rule_0315", "rule_0317", "rule_0319"):
                        r["extra_conditions"] = ["Rarity Rare", "Corrupted False", "UnidentifiedItemTier >= 1"]
                        r["stage_conditions"] = {
                            "endgame": ["Rarity Rare", "Corrupted False", "ItemLevel >= 65", "UnidentifiedItemTier >= 2"],
                            "late": ["Rarity Rare", "Corrupted False", "ItemLevel >= 78", "UnidentifiedItemTier >= 2"],
                            "speed": ["Rarity Rare", "Corrupted False", "ItemLevel >= 80", "UnidentifiedItemTier >= 3"],
                            "mf": ["Rarity Rare", "Corrupted False", "ItemLevel >= 81", "UnidentifiedItemTier >= 4"],
                            "price_only": ["Rarity Rare", "Corrupted False", "ItemLevel >= 81", "UnidentifiedItemTier >= 4"],
                        }
                    elif rid in ("rule_0312", "rule_0314", "rule_0316", "rule_0318", "rule_0320"):
                        r["extra_conditions"] = ["Rarity Rare", "UnidentifiedItemTier >= 2"]
                        r["stage_conditions"] = {
                            "endgame": ["Rarity Rare", "ItemLevel >= 65", "UnidentifiedItemTier >= 3"],
                            "late": ["Rarity Rare", "ItemLevel >= 78", "UnidentifiedItemTier >= 4"],
                            "speed": ["Rarity Rare", "ItemLevel >= 80", "UnidentifiedItemTier >= 5"],
                            "mf": ["Rarity Rare", "ItemLevel >= 81", "UnidentifiedItemTier >= 5"],
                            "price_only": ["Rarity Rare", "ItemLevel >= 81", "UnidentifiedItemTier >= 5"],
                        }
            data["version"] = 38
            changed = True

        # v39 migration (Default Idle Timeout 30m + Hide Leveling Quality Gear in Late Stage):
        # 1) Update untouched v38 default idle_timeout_minutes (15) to 30 minutes.
        # 2) Close leveling salvage quality gear (rule_0220 & rule_0223) in Late stage by default
        #    (Campaign & Endgame stay Show; Late/Speed/MF/Pure-Price Hide).
        if int(data.get("version") or 0) < 39:
            if data.get("idle_timeout_minutes") in (None, 15):
                data["idle_timeout_minutes"] = DEFAULT_IDLE_TIMEOUT_MINUTES
            if isinstance(rules, list):
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    if str(r.get("id") or "") in ("rule_0220", "rule_0223"):
                        sa_q = r.get("stage_actions")
                        if isinstance(sa_q, dict) and sa_q.get("late") == "Show" and sa_q.get("speed") == "Hide":
                            sa_q["late"] = "Hide"
            data["version"] = 39
            changed = True

        # v40 migration (Plain-language renaming of 升级制基底 / 选择制基底 into understandable slot names):
        if int(data.get("version") or 0) < 40:
            v40_title_renames = {
                "rule_0187": ("白装 · 升级制基底(法器/盾/头/手/鞋)", "白装 · 顶级防具与副手(法器/盾/头/手/鞋)"),
                "rule_0206": ("白装 · 选择制基底(衣服/箭袋/热门首饰)", "白装 · 热门胸甲/箭袋/首饰"),
                "rule_0302": ("魔法 · 升级制基底(法器/盾/头/手/鞋)", "魔法 · 顶级防具与副手(法器/盾/头/手/鞋)"),
                "rule_0303": ("魔法 · 选择制基底(衣服/箭袋/热门首饰)", "魔法 · 热门胸甲/箭袋/首饰"),
                "rule_0317": ("升级制基底 T1 (法器/盾/头/手/鞋·好底子)", "防具与副手 T1 (顶级底材·低阶级)"),
                "rule_0318": ("升级制基底 T2 (法器/盾/头/手/鞋·高阶级)", "防具与副手 T2 (其余底材·高阶级)"),
                "rule_0319": ("选择制基底 T1 (首饰/箭袋/腰带/衣服·好底子)", "胸甲/箭袋/首饰 T1 (热门底材·低阶级)"),
                "rule_0320": ("选择制基底 T2 (首饰/箭袋/腰带/衣服·高阶级)", "胸甲/箭袋/首饰 T2 (其余底材·高阶级)"),
            }
            if isinstance(rules, list):
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    if rid in v40_title_renames:
                        old_t, new_t = v40_title_renames[rid]
                        if str(r.get("title") or "") == old_t:
                            r["title"] = new_t
            data["version"] = 40
            changed = True

        # v41 migration (Purpose-driven gear base naming: 优秀防具底材 / 实用基底底材):
        if int(data.get("version") or 0) < 41:
            v41_title_renames = {
                "rule_0187": (
                    {"白装 · 升级制基底(法器/盾/头/手/鞋)", "白装 · 顶级防具与副手(法器/盾/头/手/鞋)"},
                    "白装 · 优秀防具底材(高基础防·做装)",
                ),
                "rule_0206": (
                    {"白装 · 选择制基底(衣服/箭袋/热门首饰)", "白装 · 热门胸甲/箭袋/首饰"},
                    "白装 · 实用基底底材(特效胸甲/箭袋/首饰)",
                ),
                "rule_0302": (
                    {"魔法 · 升级制基底(法器/盾/头/手/鞋)", "魔法 · 顶级防具与副手(法器/盾/头/手/鞋)"},
                    "魔法 · 优秀防具底材(高基础防·高阶)",
                ),
                "rule_0303": (
                    {"魔法 · 选择制基底(衣服/箭袋/热门首饰)", "魔法 · 热门胸甲/箭袋/首饰"},
                    "魔法 · 实用基底底材(特效胸甲/箭袋/首饰)",
                ),
                "rule_0317": (
                    {"升级制基底 T1 (法器/盾/头/手/鞋·好底子)", "防具与副手 T1 (顶级底材·低阶级)"},
                    "优秀防具底材 T1 (高基础防·易出极品)",
                ),
                "rule_0318": (
                    {"升级制基底 T2 (法器/盾/头/手/鞋·高阶级)", "防具与副手 T2 (其余底材·高阶级)"},
                    "普通防具底材 T2 (其余防具·靠高阶级)",
                ),
                "rule_0319": (
                    {"选择制基底 T1 (首饰/箭袋/腰带/衣服·好底子)", "胸甲/箭袋/首饰 T1 (热门底材·低阶级)"},
                    "实用基底底材 T1 (热门特效·易出极品)",
                ),
                "rule_0320": (
                    {"选择制基底 T2 (首饰/箭袋/腰带/衣服·高阶级)", "胸甲/箭袋/首饰 T2 (其余底材·高阶级)"},
                    "普通基底底材 T2 (其余首饰/胸甲·靠高阶级)",
                ),
            }
            if isinstance(rules, list):
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    if rid in v41_title_renames:
                        old_set, new_t = v41_title_renames[rid]
                        if str(r.get("title") or "") in old_set:
                            r["title"] = new_t
            data["version"] = 41
            changed = True

        # v42 migration (Clean, non-misleading gear titles: remove 易出极品 & 低阶级/高阶级 confusion):
        if int(data.get("version") or 0) < 42:
            v42_title_renames = {
                "rule_0187": (
                    {"白装 · 升级制基底(法器/盾/头/手/鞋)", "白装 · 顶级防具与副手(法器/盾/头/手/鞋)", "白装 · 优秀防具底材(高基础防·做装)"},
                    "白装 · 优秀防具底材(高基础防)",
                ),
                "rule_0206": (
                    {"白装 · 选择制基底(衣服/箭袋/热门首饰)", "白装 · 热门胸甲/箭袋/首饰", "白装 · 实用基底底材(特效胸甲/箭袋/首饰)"},
                    "白装 · 实用基底底材(胸甲/箭袋/首饰)",
                ),
                "rule_0302": (
                    {"魔法 · 升级制基底(法器/盾/头/手/鞋)", "魔法 · 顶级防具与副手(法器/盾/头/手/鞋)", "魔法 · 优秀防具底材(高基础防·高阶)"},
                    "魔法 · 优秀防具底材(高基础防)",
                ),
                "rule_0303": (
                    {"魔法 · 选择制基底(衣服/箭袋/热门首饰)", "魔法 · 热门胸甲/箭袋/首饰", "魔法 · 实用基底底材(特效胸甲/箭袋/首饰)"},
                    "魔法 · 实用基底底材(胸甲/箭袋/首饰)",
                ),
                "rule_0311": ({"军用武器 T1 (好底子·低阶级)"}, "军用武器 · 优秀底材"),
                "rule_0312": ({"军用武器 T2 (其余底子·高阶级)"}, "军用武器 · 其余底材"),
                "rule_0313": ({"法系武器 T1 (好底子·低阶级)"}, "法系武器 · 优秀底材"),
                "rule_0314": ({"法系武器 T2 (其余底子·高阶级)"}, "法系武器 · 其余底材"),
                "rule_0315": ({"权杖 T1 (好底子·低阶级)"}, "权杖 · 优秀底材"),
                "rule_0316": ({"权杖 T2 (其余底子·高阶级)"}, "权杖 · 其余底材"),
                "rule_0317": (
                    {"升级制基底 T1 (法器/盾/头/手/鞋·好底子)", "防具与副手 T1 (顶级底材·低阶级)", "优秀防具底材 T1 (高基础防·易出极品)"},
                    "防具与副手 · 优秀底材",
                ),
                "rule_0318": (
                    {"升级制基底 T2 (法器/盾/头/手/鞋·高阶级)", "防具与副手 T2 (其余底材·高阶级)", "普通防具底材 T2 (其余防具·靠高阶级)"},
                    "防具与副手 · 其余底材",
                ),
                "rule_0319": (
                    {"选择制基底 T1 (首饰/箭袋/腰带/衣服·好底子)", "胸甲/箭袋/首饰 T1 (热门底材·低阶级)", "实用基底底材 T1 (热门特效·易出极品)"},
                    "胸甲/箭袋/首饰 · 实用底材",
                ),
                "rule_0320": (
                    {"选择制基底 T2 (首饰/箭袋/腰带/衣服·高阶级)", "胸甲/箭袋/首饰 T2 (其余底材·高阶级)", "普通基底底材 T2 (其余首饰/胸甲·靠高阶级)"},
                    "胸甲/箭袋/首饰 · 其余底材",
                ),
            }
            if isinstance(rules, list):
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    if rid in v42_title_renames:
                        old_set, new_t = v42_title_renames[rid]
                        if str(r.get("title") or "") in old_set:
                            r["title"] = new_t
            data["version"] = 42
            changed = True

        # v43 migration (Belt bases in white/magic choice rules + dedicated leveling rare quality salvage rule):
        # 1) Add Heavy Belt & Utility Belt to rule_0206 (white) and rule_0303 (magic) so they match rule_0319 (rare).
        # 2) Strip non-salvagable jewelry/quivers (Quivers/Amulets/Rings/Belts) from rule_0220 & rule_0223.
        # 3) Insert rule_0322 (品质装备(稀有·换品质材料)) right before rule_0220 in 开荒装备.
        if int(data.get("version") or 0) < 43:
            if isinstance(rules, list):
                non_salvage_cls = {"Quivers", "Amulets", "Rings", "Belts"}
                has_0322 = any(isinstance(r, dict) and str(r.get("id") or "") == "rule_0322" for r in rules)
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    has_custom_conds = bool(r.get("condition_rows") or r.get("stage_condition_rows"))
                    if rid in ("rule_0206", "rule_0303") and not has_custom_conds:
                        bts = list(r.get("base_types") or [])
                        for belt_bt in ("Heavy Belt", "Utility Belt"):
                            if belt_bt not in bts:
                                bts.append(belt_bt)
                        r["base_types"] = bts
                    elif rid in ("rule_0220", "rule_0223") and not has_custom_conds:
                        cls_list = [c for c in (r.get("classes") or []) if c not in non_salvage_cls]
                        if cls_list:
                            r["classes"] = cls_list
                if not has_0322:
                    tpl_0322 = None
                    try:
                        tpl_rules = self.load_default_rules()
                        for tr in tpl_rules:
                            if isinstance(tr, dict) and str(tr.get("id") or "") == "rule_0322":
                                tpl_0322 = copy.deepcopy(tr)
                                break
                    except Exception:
                        tpl_0322 = None
                    if tpl_0322:
                        insert_idx = next(
                            (i for i, r in enumerate(rules) if isinstance(r, dict) and str(r.get("id") or "") == "rule_0220"),
                            next(
                                (i for i, r in enumerate(rules) if isinstance(r, dict) and r.get("section") == "开荒装备"),
                                len(rules),
                            ),
                        )
                        rules.insert(insert_idx, tpl_0322)
                        for idx_o, r in enumerate(rules):
                            if isinstance(r, dict):
                                r["order"] = idx_o
            data["version"] = 43
            changed = True

        # v44 migration (White-base rules switch to classic translucent transparent background with distinct text & border):
        if int(data.get("version") or 0) < 44:
            from .color_scheme import _STYLES as _CS_STYLES

            v44_white_targets = {
                "rule_0191": ("white_chance", {"248 242 224 248", "54 48 34 248", "48 44 34 244"}),
                "rule_0192": ("white_gloves75", {"242 246 252 246", "28 54 48 246", "18 76 54 246"}),
                "rule_0186": ("white_weapon", {"252 252 255 250", "22 62 50 246", "18 76 54 246"}),
                "rule_0187": ("white_upgrade", {"244 246 250 248", "24 58 46 244", "18 76 54 246"}),
                "rule_0206": ("white_choice", {"250 247 240 248", "30 58 42 244", "14 14 18 215"}),
                "rule_0205": ("white_jewelry82", {"255 255 255 252", "32 46 58 242", "18 76 54 246"}),
                "rule_0209": ("white_res_ring", {"228 232 238 236", "20 40 36 232", "14 14 18 215"}),
            }
            if isinstance(rules, list):
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    if rid in v44_white_targets:
                        sk_name, old_bgs = v44_white_targets[rid]
                        if str(r.get("background_color") or "") in old_bgs:
                            st_spec = _CS_STYLES.get(sk_name) or {}
                            for field in ("text_color", "border_color", "background_color", "minimap_size", "minimap_color", "minimap_shape", "play_effect"):
                                if field in st_spec:
                                    r[field] = st_spec[field]
            data["version"] = 44
            changed = True

        # v45 migration (White-base rules keep transparent dark bg with pure white/silver-white text & borders):
        if int(data.get("version") or 0) < 45:
            from .color_scheme import _STYLES as _CS_STYLES

            v45_white_targets = {
                "rule_0191": ("white_chance", {"0 0 0 160", "248 242 224 248", "54 48 34 248", "48 44 34 244"}),
                "rule_0192": ("white_gloves75", {"0 0 0 160", "242 246 252 246", "28 54 48 246", "18 76 54 246"}),
                "rule_0186": ("white_weapon", {"0 0 0 160", "252 252 255 250", "22 62 50 246", "18 76 54 246"}),
                "rule_0187": ("white_upgrade", {"0 0 0 155", "244 246 250 248", "24 58 46 244", "18 76 54 246"}),
                "rule_0206": ("white_choice", {"0 0 0 155", "250 247 240 248", "30 58 42 244", "14 14 18 215"}),
                "rule_0205": ("white_jewelry82", {"0 0 0 160", "255 255 255 252", "32 46 58 242", "18 76 54 246"}),
                "rule_0209": ("white_res_ring", {"0 0 0 140", "228 232 238 236", "20 40 36 232", "14 14 18 215"}),
            }
            if isinstance(rules, list):
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    if rid in v45_white_targets:
                        sk_name, old_bgs = v45_white_targets[rid]
                        if str(r.get("background_color") or "") in old_bgs:
                            st_spec = _CS_STYLES.get(sk_name) or {}
                            for field in ("text_color", "border_color", "background_color", "minimap_size", "minimap_color", "minimap_shape", "play_effect"):
                                if field in st_spec:
                                    r[field] = st_spec[field]
            data["version"] = 45
            changed = True

        # v46 migration (Relax Late-stage equipment ItemLevel thresholds so T11-T15 ilvl 78-80 top bases like Ancestral Tiara show):
        # - White top bases (rule_0186/0187/0206): campaign/endgame/late 81+ -> 78+ (speed/mf/price_only stay 82+).
        # - White high-iLvl jewelry (rule_0205): campaign/endgame/late 82+ -> 80+ (speed/mf/price_only stay 82+).
        # - Magic top bases (rule_0301/0302/0303): late 80+ -> 78+.
        # - Magic high-tier (rule_0217) & Rare bases (rule_0311..0320): late 78+ -> 75+.
        if int(data.get("version") or 0) < 46:
            if isinstance(rules, list):
                def _replace_ilvl(conds: list[str], old_lvl: int, new_lvl: int) -> list[str]:
                    old_tok = f"ItemLevel >= {old_lvl}"
                    new_tok = f"ItemLevel >= {new_lvl}"
                    return [new_tok if str(c).strip() == old_tok else c for c in conds]

                rare_and_high_magic = {
                    "rule_0217", "rule_0311", "rule_0312", "rule_0313", "rule_0314",
                    "rule_0315", "rule_0316", "rule_0317", "rule_0318", "rule_0319", "rule_0320",
                }
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    has_custom_conds = bool(r.get("condition_rows") or r.get("stage_condition_rows"))
                    if has_custom_conds:
                        continue
                    sc = r.get("stage_conditions")
                    if rid in ("rule_0186", "rule_0187", "rule_0206"):
                        r["extra_conditions"] = _replace_ilvl(list(r.get("extra_conditions") or []), 81, 78)
                        if isinstance(sc, dict):
                            for sk in ("endgame", "late"):
                                if isinstance(sc.get(sk), list):
                                    sc[sk] = _replace_ilvl(sc[sk], 81, 78)
                    elif rid == "rule_0205":
                        if str(r.get("title") or "") == "白装 · 高物等首饰(82+)":
                            r["title"] = "白装 · 高物等首饰"
                        r["extra_conditions"] = _replace_ilvl(list(r.get("extra_conditions") or []), 82, 80)
                        if not isinstance(sc, dict) or not sc:
                            r["stage_conditions"] = {
                                "endgame": ["Rarity Normal", "Corrupted False", "ItemLevel >= 80"],
                                "late": ["Rarity Normal", "Corrupted False", "ItemLevel >= 80"],
                                "speed": ["Rarity Normal", "Corrupted False", "ItemLevel >= 82"],
                                "mf": ["Rarity Normal", "Corrupted False", "ItemLevel >= 82"],
                                "price_only": ["Rarity Normal", "Corrupted False", "ItemLevel >= 82"],
                            }
                    elif rid in ("rule_0301", "rule_0302", "rule_0303"):
                        if isinstance(sc, dict) and isinstance(sc.get("late"), list):
                            sc["late"] = _replace_ilvl(sc["late"], 80, 78)
                    elif rid in rare_and_high_magic:
                        if isinstance(sc, dict) and isinstance(sc.get("late"), list):
                            sc["late"] = _replace_ilvl(sc["late"], 78, 75)
            data["version"] = 46
            changed = True

        # v47 migration (Stage-aware weapon base cleanup: move 6 superseded mid-tier martial weapons into campaign/endgame transition rule_0323 and add Fanatic Bow / Akoyan Spear):
        if int(data.get("version") or 0) < 47:
            if isinstance(rules, list):
                mid_tier_martial = {"Tribal Bow", "Greatbow", "Seaglass Spear", "Helix Spear", "Morning Star", "Giant Maul"}
                top_additions = ("Fanatic Bow", "Akoyan Spear")
                has_0323 = any(isinstance(r, dict) and str(r.get("id") or "") == "rule_0323" for r in rules)
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    rid = str(r.get("id") or "")
                    has_custom_conds = bool(r.get("condition_rows") or r.get("stage_condition_rows"))
                    if rid in ("rule_0186", "rule_0301", "rule_0311") and not has_custom_conds:
                        bts = [b for b in (r.get("base_types") or []) if b not in mid_tier_martial]
                        for add_bt in top_additions:
                            if add_bt not in bts:
                                bts.append(add_bt)
                        r["base_types"] = bts
                if not has_0323:
                    tpl_0323 = None
                    try:
                        for tr in self.load_default_rules():
                            if isinstance(tr, dict) and str(tr.get("id") or "") == "rule_0323":
                                tpl_0323 = copy.deepcopy(tr)
                                break
                    except Exception:
                        tpl_0323 = None
                    if tpl_0323:
                        idx_186 = next(
                            (i for i, r in enumerate(rules) if isinstance(r, dict) and str(r.get("id") or "") == "rule_0186"),
                            -1,
                        )
                        insert_idx = (idx_186 + 1) if idx_186 >= 0 else next(
                            (i for i, r in enumerate(rules) if isinstance(r, dict) and r.get("section") == "白装底材"),
                            len(rules),
                        )
                        rules.insert(insert_idx, tpl_0323)
                        for idx_o, r in enumerate(rules):
                            if isinstance(r, dict):
                                r["order"] = idx_o
            data["version"] = 47
            changed = True

        # v48 migration (Fix 2 gear Hide-before-Show shadowing orders + sync Late stage description):
        # 1) Move rule_0191 (机会石底材) & rule_0192 (武圣手套) after rule_0205 (白装·高物等首饰) so Hide in MF never swallows 82+ belts.
        # 2) Move rule_0217 (魔法·高阶级通用蓝装) before rule_0210 (魔法·抗性戒指) so Hide in Speed/MF never swallows T4/T5 magic resistance rings.
        # 3) Refresh untouched Late stage description_zh / description_en to match v46 relaxed ilvl thresholds.
        if int(data.get("version") or 0) < 48:
            if isinstance(rules, list):
                def _move_rule_after(rlist: list[dict[str, Any]], move_ids: list[str], anchor_id: str) -> None:
                    by_i = {str(r.get("id") or ""): i for i, r in enumerate(rlist) if isinstance(r, dict)}
                    if anchor_id not in by_i:
                        return
                    extracted: list[dict[str, Any]] = []
                    for mid in move_ids:
                        idx_m = next((i for i, r in enumerate(rlist) if isinstance(r, dict) and str(r.get("id") or "") == mid), -1)
                        idx_a = next((i for i, r in enumerate(rlist) if isinstance(r, dict) and str(r.get("id") or "") == anchor_id), -1)
                        if idx_m >= 0 and idx_a >= 0 and idx_m < idx_a:
                            extracted.append(rlist.pop(idx_m))
                    if extracted:
                        idx_a = next((i for i, r in enumerate(rlist) if isinstance(r, dict) and str(r.get("id") or "") == anchor_id), len(rlist) - 1)
                        for offset, item in enumerate(extracted, 1):
                            rlist.insert(idx_a + offset, item)

                def _move_rule_before(rlist: list[dict[str, Any]], move_id: str, anchor_id: str) -> None:
                    idx_m = next((i for i, r in enumerate(rlist) if isinstance(r, dict) and str(r.get("id") or "") == move_id), -1)
                    idx_a = next((i for i, r in enumerate(rlist) if isinstance(r, dict) and str(r.get("id") or "") == anchor_id), -1)
                    if idx_m >= 0 and idx_a >= 0 and idx_m > idx_a:
                        item = rlist.pop(idx_m)
                        rlist.insert(idx_a, item)

                _move_rule_after(rules, ["rule_0191", "rule_0192"], "rule_0205")
                _move_rule_before(rules, "rule_0217", "rule_0210")
                for idx_o, r in enumerate(rules):
                    if isinstance(r, dict):
                        r["order"] = idx_o

            for st_obj in data.get("stages") or []:
                if isinstance(st_obj, dict) and st_obj.get("id") == "late":
                    if "物等80+" in str(st_obj.get("description_zh") or ""):
                        st_obj["description_zh"] = "中后期进阶刷图阶段：实时隐藏低于 0.5E 的杂物材料，白/蓝顶级底材 78+、稀有装备 75+、药剂品质 15%+，保留核心功能通货。"
                    if "ilvl 80+" in str(st_obj.get("description_en") or ""):
                        st_obj["description_en"] = "Late-game progression: live-hides materials below 0.5E, sets top white/magic bases to ilvl 78+, rare gear 75+, flask quality 15%+, keeping core orbs."
            data["version"] = 48
            changed = True

        # Non-destructive built-in note sync: refresh untouched legacy built-in wording
        # (such as positional "上方/上一条/上面/位于最底部" or base/item count phrases) while preserving user custom notes.
        if isinstance(rules, list):
            stale_note_markers = (
                "上方",
                "上一条",
                "上面",
                "位于最底部",
                "优先于常规传奇底材定价",
                "独立保显",
                "优先保留",
                "优先处理",
                "接管隐藏",
                "交给通货价格门槛管",
                "除「通货与材料",
                "未切割的技能、精魂与辅助宝石在",
                "按市价升级样式",
                "其余类型的传奇先驱石板",
                "其他较大尺寸的常规圣物",
                "等 26 类",
                "等 13 大类",
                "等 13 类",
                "等 9 类",
                "等 10 类",
                "全 14 类",
                "等 53 种",
                "等 36 种",
                "等 27 种",
                "共 27 种",
                "等 22 种",
                "共 19 种",
                "等 17 种",
                "等 16 种",
                "等 11 种",
                "等 8 种",
                "等 7 种",
                "等 6 种",
                "等 5 种",
                "这 5 种",
                "等 4 种",
                "这 3 种",
                "这 2 种",
                "20 级以下的普通秘术溶剂",
                "速刷/打宝 15%+",
                "（打宝 83+）",
                "（速刷 T3+、打宝 82+ 且 T5+）",
                "打宝阶段隐藏小堆",
                "其余低价值裂隙孕育赠礼默认隐藏",
                "已雕刻的成品技能/辅助宝石；剧情到速刷显示，打宝阶段隐藏。",
                "全局安全防漏规则：",
                "开启阶段会自动套上粉红底色",
                "82 物等以上的终极生命/魔力药剂底材（剧情到后期含蓝白装",
                "带品质的药剂（剧情/异界 5%+、后期 10%+、速刷 15%+）",
                "剧情 50+、异界 65+、后期 80+",
                "剧情 50+、异界 65+、后期 75+",
                "按阶段提高物等至速刷/打宝 82+",
                "全品类未鉴定高阶级（T2~T5）魔法蓝装",
                "按阶段收紧物等与未鉴定阶级（速刷 81+ T3+、打宝 82+ T3+）",
                "按阶段要求较低未鉴定阶级（剧情 T1+、异界/后期 T2+",
                "需要较高未鉴定阶级才显示（剧情 T2+、异界 T3+",
                "需要高未鉴定阶级才显示（剧情 T2+、异界 T3+",
                "带品质的常规魔法蓝装（剧情 5%+、异界 10%+、后期 15%+）",
                "带品质的常规普通白装（剧情 5%+、异界 10%+、后期 15%+）",
                "升级制防具与副手",
                "选择制基底",
                "升级制顶级底材",
                "选择制顶级底材",
                "升级制防具稀有装",
                "常规法器、盾牌、头盔、手套、鞋子底材稀有装，按阶段要求较高物等与未鉴定阶级",
                "常规项链、戒指、腰带、箭袋、胸甲底材稀有装，按阶段要求较高物等与未鉴定阶级",
                "这类部位按等级一路换代升级",
                "不同底材各有专属基底效果",
                "按等级换代升级，只挑各防御体系",
                "按流派基底效果挑选热门底材",
                "按等级换代升级，本条筛选各防御体系",
                "非最高阶的其余常规底材稀有装",
                "这类按基底词缀效果挑选的热门稀有装",
                "其余常规底材稀有装，需要更高物等与未鉴定阶级",
                "【优秀防具底材 T1】",
                "【普通防具底材 T2】",
                "【实用基底底材 T1】",
                "【普通基底底材 T2】",
                "好底子军用武器稀有装，按阶段同步要求",
                "常规军用武器底材稀有装，按阶段要求较高物等",
                "好底子法系武器稀有装，按阶段同步要求",
                "常规法杖与长杖底材稀有装，按阶段要求较高物等",
                "好底子权杖稀有装，按阶段同步要求",
                "常规权杖底材稀有装，按阶段要求较高物等",
                "涵盖胸甲、箭袋、项链、戒指中自带强力固有特效的热门底材",
                "胸甲、箭袋、星辉/日曜/帝金首饰等自带热门固有特效的未腐化魔法蓝装",
                "剧情到后期 81+",
                "82 物等以上、未腐化的白色普通项链和戒指",
                "后期 80+ T2+",
                "后期 78+ T2+",
                "后期 78+ T3+",
                "双子弓、决斗法杖、圣地权杖等热门未腐化高物等白色武器底材",
                "后期 78+ T4+",
            )
            for r in rules:
                if not isinstance(r, dict):
                    continue
                rid = str(r.get("id") or "")
                if rid == "rule_0230" and r.get("price_mode") != "fixed_show":
                    r["price_mode"] = "fixed_show"
                    sa_230 = r.get("stage_actions")
                    if isinstance(sa_230, dict):
                        for k in list(sa_230.keys()):
                            sa_230[k] = "Show"
                    changed = True
                fresh_note = BUILTIN_RULE_NOTES.get(rid)
                if not fresh_note:
                    continue
                cur_note = str(r.get("note") or "").strip()
                if not cur_note or any(m in cur_note for m in stale_note_markers):
                    if cur_note != fresh_note:
                        r["note"] = fresh_note
                        changed = True

        if changed and int(data.get("version") or 0) < 48:
            data["version"] = 48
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

                    # 4. Keep cached unique_items clean (exclude Verisium Anvil Runemastered/Runeforged duplicates
                    #    and keep Belts cleanly grouped under "腰带").
                    u_items = data.get("unique_items")
                    if isinstance(u_items, list) and u_items:
                        from .uniques import ANVIL_UPGRADED_BASE_PREFIXES, classify_unique_group

                        cleaned_u = []
                        u_changed = False
                        for urow in u_items:
                            if not isinstance(urow, dict):
                                continue
                            b_en = str(urow.get("base_en") or "").strip()
                            if b_en.lower().startswith(ANVIL_UPGRADED_BASE_PREFIXES):
                                u_changed = True
                                continue
                            norm_u_grp = classify_unique_group(str(urow.get("cls") or ""), str(urow.get("group") or ""))
                            if norm_u_grp and urow.get("group") != norm_u_grp:
                                urow["group"] = norm_u_grp
                                u_changed = True
                            cleaned_u.append(urow)
                        if u_changed:
                            data["unique_items"] = cleaned_u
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
