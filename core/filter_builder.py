"""Dynamic POE2 CN filter generator and sound pack synchronizer for KaKa Filter."""

from __future__ import annotations

import math
import pathlib
import re
import shutil
import time
from collections import defaultdict
from typing import Any

from .filter_parser import (
    format_rule_block,
    match_sound_for_item_name,
    normalize_sound_filename,
)
from .models import (
    BRAND_NAME_EN,
    BRAND_NAME_ZH,
    CATEGORY_DEFAULT_SOUNDS,
    KNOWN_ITEM_SOUNDS,
    SOUND_DIR_NAME,
    SUPPORTED_AUDIO_EXTENSIONS,
    VALUE_TIERED_VOICE_CATEGORIES,
    VOICE_LEVEL_OPTIONS,
    infer_poe2_item_class,
    infer_voice_category,
)
from .tablets import is_valid_poe_mod_name

_TRIVIAL_STACK1_RE = re.compile(r"^StackSize\s*>=\s*1$", re.IGNORECASE)
_SYNTHETIC_LEVEL_GEM_RE = re.compile(
    r"^Uncut\s+(?:Skill|Spirit|Support)\s+Gem\s*\(Level\s+\d+\)$",
    re.IGNORECASE,
)
_SYNTHETIC_LEVEL_FLUX_RE = re.compile(
    r"^Thaumaturgic\s+Flux\s*\(Level\s+(?:[1-9]|1\d)\)$",
    re.IGNORECASE,
)
_RARITY_ORDER = ("Normal", "Magic", "Rare", "Unique")
_RARITY_OP_RE = re.compile(r"^Rarity\s*(>=|<=|==|=|>|<)\s*(Normal|Magic|Rare|Unique)$", re.IGNORECASE)
_NUMERIC_COND_KEYS = {
    "ItemLevel",
    "StackSize",
    "Quality",
    "Sockets",
    "UnidentifiedItemTier",
    "AreaLevel",
    "WaystoneTier",
    "Width",
    "Height",
}
_BOOL_COND_KEYS = {
    "Corrupted",
    "Identified",
    "Mirrored",
    "TwiceCorrupted",
    "IsVaalUnique",
}
_VALID_OPS = {">=", "<=", "==", "=", ">", "<"}


def compile_condition_rows_to_branches(
    condition_rows: list[dict[str, Any]] | None,
) -> list[dict[str, Any]]:
    """Compile structured condition_rows (with mixed AND / OR combinators) into POE2-valid branches.

    Boolean precedence follows standard Disjunctive Normal Form (DNF):
      - Rows connected by logic == 'AND' stay in the same branch (all lines inside one POE2 Show/Hide block).
      - A row with logic == 'OR' (at index > 0) begins a new parallel OR-branch (emitted as a sibling POE2 block
        sharing the rule's exact action, colors, font size, minimap icon, beam, and sound).
      - Non-contiguous multi-rarity subsets (e.g. Normal + Rare) are further expanded into official single-operator
        POE2 Rarity lines so the resulting .filter file is 100% valid in Path of Exile 2.
    """
    if not condition_rows or not isinstance(condition_rows, list):
        return []

    raw_branches: list[list[dict[str, Any]]] = []
    cur: list[dict[str, Any]] = []
    for idx, row in enumerate(condition_rows):
        if not isinstance(row, dict):
            continue
        logic = str(row.get("logic") or "AND").upper()
        if idx > 0 and logic == "OR" and cur:
            raw_branches.append(cur)
            cur = [row]
        else:
            cur.append(row)
    if cur:
        raw_branches.append(cur)

    compiled: list[dict[str, Any]] = []
    for branch_rows in raw_branches:
        classes: list[str] = []
        base_types: list[str] = []
        base_type_exact = False
        has_primary_bt = False
        has_primary_cls = False
        extra_conds: list[str] = []
        rarity_clause_lists: list[list[str | None]] = []

        for row in branch_rows:
            ctype = str(row.get("type") or "").strip()
            if not ctype:
                continue

            if ctype == "BaseType":
                vals = row.get("values")
                if not isinstance(vals, list):
                    v = row.get("value")
                    vals = v if isinstance(v, list) else ([str(v)] if v else [])
                cleaned = [str(x).strip() for x in vals if str(x).strip()]
                if not cleaned:
                    continue
                is_exact = bool(row.get("exact", row.get("op", "==") == "=="))
                if not has_primary_bt:
                    base_types = cleaned
                    base_type_exact = is_exact
                    has_primary_bt = True
                else:
                    op_str = "BaseType ==" if is_exact else "BaseType"
                    extra_conds.append(f'{op_str} ' + " ".join(f'"{x}"' for x in cleaned))

            elif ctype == "Class":
                vals = row.get("values")
                if not isinstance(vals, list):
                    v = row.get("value")
                    vals = v if isinstance(v, list) else ([str(v)] if v else [])
                cleaned = [str(x).strip() for x in vals if str(x).strip()]
                if not cleaned:
                    continue
                if not has_primary_cls:
                    classes = cleaned
                    has_primary_cls = True
                else:
                    extra_conds.append("Class " + " ".join(f'"{x}"' for x in cleaned))

            elif ctype == "Rarity":
                vals = row.get("values")
                if not isinstance(vals, list):
                    v = row.get("value")
                    vals = v if isinstance(v, list) else ([str(v)] if v else [])
                cleaned = [r for r in _RARITY_ORDER if r in vals]
                clauses = _rarities_to_official_cond_clauses(cleaned)
                if clauses != [None]:
                    rarity_clause_lists.append(clauses)

            elif ctype in _NUMERIC_COND_KEYS:
                raw_val = row.get("value")
                if raw_val is None or str(raw_val).strip() == "":
                    continue
                try:
                    num = int(round(float(raw_val)))
                except (TypeError, ValueError):
                    continue
                op = str(row.get("op") or ">=").strip()
                if op not in _VALID_OPS:
                    op = ">="
                extra_conds.append(f"{ctype} {op} {num}")

            elif ctype in _BOOL_COND_KEYS:
                val = row.get("value")
                if isinstance(val, bool):
                    b_tok = "True" if val else "False"
                else:
                    b_tok = "False" if str(val).strip().lower() in ("false", "0", "no") else "True"
                extra_conds.append(f"{ctype} {b_tok}")

            elif ctype == "HasExplicitMod":
                mods_raw = str(row.get("mods") if row.get("mods") is not None else row.get("value") or "").strip()
                if not mods_raw:
                    continue
                # Quote bare mod names if user didn't already wrap in quotes
                if '"' not in mods_raw:
                    parts = [p.strip() for p in re.split(r"[,;\n]+", mods_raw) if p.strip()]
                    mods_formatted = " ".join(f'"{p}"' for p in parts)
                else:
                    mods_formatted = mods_raw
                cnt_raw = row.get("count")
                op = str(row.get("op") or ">=").strip()
                if cnt_raw is not None and str(cnt_raw).strip() != "":
                    try:
                        cnt_int = max(1, int(round(float(cnt_raw))))
                    except (TypeError, ValueError):
                        cnt_int = None
                    if cnt_int is not None:
                        op_tok = op if op in _VALID_OPS else ">="
                        extra_conds.append(f"HasExplicitMod {op_tok} {cnt_int} {mods_formatted}")
                        continue
                extra_conds.append(f"HasExplicitMod {mods_formatted}")

            elif ctype == "Raw":
                line = str(row.get("value") or "").strip()
                if line:
                    extra_conds.append(line)

        if not classes and not base_types and not extra_conds and not rarity_clause_lists:
            continue

        # Cartesian expansion over any rarity clauses in this branch (usually length 1)
        combos: list[list[str]] = [[]]
        for clauses in rarity_clause_lists:
            next_combos: list[list[str]] = []
            for base_c in combos:
                for cl in clauses:
                    next_combos.append([*base_c, cl] if cl else list(base_c))
            combos = next_combos

        for rar_lines in combos:
            compiled.append(
                {
                    "classes": list(classes),
                    "base_types": list(base_types),
                    "base_type_exact": base_type_exact,
                    "extra_conditions": [*rar_lines, *extra_conds],
                }
            )

    return compiled


def _rarities_to_official_cond_clauses(rarities: list[str]) -> list[str | None]:
    """Convert any subset of {Normal, Magic, Rare, Unique} into 100% official POE2 single-operator Rarity lines.

    Returns a list of 1 clause (single block) for all 10 single/boundary/all subsets,
    or 2 clauses (auto-expanded to 2 sibling blocks) for middle/non-contiguous subsets.
    """
    selected = tuple(r for r in _RARITY_ORDER if r in (rarities or []))
    if not selected or len(selected) == 4:
        return [None]
    if len(selected) == 1:
        return [f"Rarity == {selected[0]}"]
    if selected == ("Normal", "Magic"):
        return ["Rarity <= Magic"]
    if selected == ("Normal", "Magic", "Rare"):
        return ["Rarity <= Rare"]
    if selected == ("Magic", "Rare", "Unique"):
        return ["Rarity >= Magic"]
    if selected == ("Rare", "Unique"):
        return ["Rarity >= Rare"]
    if selected == ("Normal", "Magic", "Unique"):
        return ["Rarity <= Magic", "Rarity == Unique"]
    if selected == ("Normal", "Rare", "Unique"):
        return ["Rarity == Normal", "Rarity >= Rare"]
    # 2-element middle/gap sets: (Magic, Rare), (Normal, Rare), (Normal, Unique), (Magic, Unique)
    return [f"Rarity == {r}" for r in selected]


def _expand_rule_rarity_condition_sets(rule: dict[str, Any], conds: list[str]) -> list[list[str]]:
    """Expand a rule's rarity selection into 1 or 2 POE2-safe extra_conditions lists."""
    explicit_rars = rule.get("rarities")
    other_conds: list[str] = []
    parsed_from_line: list[str] | None = None

    for c in conds or []:
        s = str(c or "").strip()
        if not s:
            continue
        if s.lower().startswith("rarity "):
            if _RARITY_OP_RE.match(s):
                if explicit_rars is None:
                    other_conds.append(s)
                continue
            tokens = [r for r in _RARITY_ORDER if r.lower() in s.lower().split()[1:]]
            if tokens:
                parsed_from_line = tokens
                continue
        other_conds.append(s)

    target_rars = explicit_rars if isinstance(explicit_rars, list) else parsed_from_line
    if target_rars is None:
        return [list(conds or [])]

    clauses = _rarities_to_official_cond_clauses(target_rars)
    return [([cl, *other_conds] if cl else list(other_conds)) for cl in clauses]


def _has_meaningful_special_conditions(conds: list[str]) -> bool:
    """Return True when extra conditions actually restrict drops (ignore trivial 'StackSize >= 1')."""
    cleaned = [c.strip() for c in conds if c and c.strip()]
    if not cleaned:
        return False
    return any(not _TRIVIAL_STACK1_RE.match(c) for c in cleaned)


def _to_exalted(
    value: float,
    unit: str,
    divine_rate: float | None,
    chaos_rate: float | None = None,
) -> float:
    """Convert threshold value (e / c / d) into Exalted Orbs for uniform tier comparison."""
    u = (unit or "e").lower()
    if u == "d":
        rate = divine_rate if (divine_rate and divine_rate > 0) else 500.0
        return float(value) * rate
    if u == "c":
        rate = chaos_rate if (chaos_rate and chaos_rate > 0) else 30.0
        return float(value) * rate
    return float(value)


def _sort_tiers_descending(
    tiers: list[dict[str, Any]],
    divine_rate: float | None,
    chaos_rate: float | None = None,
) -> list[dict[str, Any]]:
    """Sort price tiers from highest min threshold down to lowest."""
    return sorted(
        tiers,
        key=lambda t: _to_exalted(
            float(t.get("min_value", 0.0)),
            str(t.get("unit", "e")),
            divine_rate,
            chaos_rate,
        ),
        reverse=True,
    )


def _unit_label_short(unit: str) -> str:
    u = (unit or "e").lower()
    if u == "d":
        return "D"
    if u == "c":
        return "C"
    return "E"


def _unit_label_zh(unit: str) -> str:
    u = (unit or "e").lower()
    if u == "d":
        return "神圣石(D)"
    if u == "c":
        return "混沌石(C)"
    return "崇高石(E)"


def resolve_item_tier(
    item: dict[str, Any],
    sorted_tiers: list[dict[str, Any]],
    divine_rate: float | None,
    chaos_rate: float | None = None,
) -> dict[str, Any] | None:
    """Find the highest price tier whose [min_value, max_value) range matches a market item."""
    if not sorted_tiers:
        return None
    price_e = item.get("price_e")
    price_c = item.get("price_c")
    price_d = item.get("price_d")
    if price_e is None and price_c is None and price_d is None:
        return None

    if price_e is not None:
        eff_e = float(price_e)
    elif price_d is not None:
        eff_e = _to_exalted(float(price_d), "d", divine_rate, chaos_rate)
    else:
        eff_e = _to_exalted(float(price_c), "c", divine_rate, chaos_rate)

    for tier in sorted_tiers:
        min_e = _to_exalted(
            float(tier.get("min_value", 0.0)),
            str(tier.get("unit", "e")),
            divine_rate,
            chaos_rate,
        )
        if eff_e < min_e:
            continue
        raw_max = tier.get("max_value")
        if raw_max is not None and str(raw_max).strip() != "":
            try:
                max_num = float(raw_max)
            except (TypeError, ValueError):
                max_num = None
            if max_num is not None and max_num > 0:
                max_e = _to_exalted(
                    max_num,
                    str(tier.get("max_unit") or tier.get("unit") or "e"),
                    divine_rate,
                    chaos_rate,
                )
                if eff_e >= max_e:
                    continue
        return tier
    return sorted_tiers[-1]


def _build_base_sound_map(rules: list[dict[str, Any]]) -> dict[str, str]:
    """Map individual BaseTypes to their standalone alert sound (seeded from KNOWN_ITEM_SOUNDS + base rules)."""
    sound_map: dict[str, str] = dict(KNOWN_ITEM_SOUNDS)
    for r in rules:
        sf = normalize_sound_filename(str(r.get("sound_file") or ""))
        if not sf:
            continue
        bts = r.get("base_types") or []
        # Single-item rules get top priority; group rules fill remaining slots
        if len(bts) == 1:
            sound_map[bts[0]] = sf
        else:
            for bt in bts:
                sound_map.setdefault(bt, sf)
    return sound_map


def _build_base_sound_patterns(
    rules: list[dict[str, Any]],
) -> list[tuple[str, tuple[str, ...], str]]:
    """Extract Jianxin non-exact substring BaseType patterns (e.g. 'Perfect ', 'Warding Rune of ', 'Soul Core of ').

    Preserves rule order and optional Class filters so patterns like `Class == "Augment" + BaseType "Perfect "`
    match `Perfect Adept Rune` -> `稀有符文.mp3` without colliding with `Perfect Chaos Orb` or `Perfect Essence`.
    """
    patterns: list[tuple[str, tuple[str, ...], str]] = []
    for r in rules:
        if r.get("base_type_exact"):
            continue
        sf = normalize_sound_filename(str(r.get("sound_file") or ""))
        if not sf:
            continue
        classes = tuple(str(c).strip().lower() for c in (r.get("classes") or []) if str(c).strip())
        for bt in r.get("base_types") or []:
            if isinstance(bt, str) and (bt.endswith(" ") or bt.startswith(" ")):
                patterns.append((bt, classes, sf))
    return patterns


def _resolve_tier_voice_level(tier: dict[str, Any] | None, tier_index: int) -> str:
    """Resolve the unified 5-tier voice level ('jackpot' | 'ultra' | 'high' | 'mid' | 'low') for a price tier."""
    if tier:
        raw = str(tier.get("voice_level") or "").strip().lower()
        if raw in VOICE_LEVEL_OPTIONS:
            return raw
        tid = str(tier.get("id") or "").strip()
        if tid in ("tier_d100", "tier_d30"):
            return "jackpot"
        if tid == "tier_d10":
            return "ultra"
        if tid == "tier_d1":
            return "high"
        if tid == "tier_c1":
            return "mid"
        if tid == "tier_low":
            return "low"
    if tier_index <= 1:
        return "jackpot"
    if tier_index == 2:
        return "ultra"
    if tier_index == 3:
        return "high"
    if tier_index == 4:
        return "mid"
    return "low"


def _category_tier_sound(cat_sounds: dict[str, str] | None, voice_level: str) -> str:
    """Resolve the 5-tier category sound for a given voice_level."""
    if not cat_sounds:
        return ""
    if voice_level in cat_sounds and cat_sounds[voice_level]:
        return cat_sounds[voice_level]
    for fb in ("jackpot", "ultra", "high", "mid", "low"):
        if cat_sounds.get(fb):
            return cat_sounds[fb]
    return ""


def _pick_higher_family_sound(
    primary_sound: str,
    candidate_sound: str,
    cat_sounds: dict[str, str] | None,
) -> str:
    """When both sounds belong to the same 5-tier category family, keep the higher-tier voice."""
    if not cat_sounds or not primary_sound or not candidate_sound:
        return primary_sound or candidate_sound
    rank_by_stem: dict[str, int] = {}
    for rank, key in enumerate(("low", "mid", "high", "ultra", "jackpot")):
        fname = cat_sounds.get(key) or ""
        if fname:
            stem = fname.rsplit(".", 1)[0].lower()
            rank_by_stem[stem] = max(rank_by_stem.get(stem, -1), rank)
    p_stem = primary_sound.rsplit(".", 1)[0].lower()
    c_stem = candidate_sound.rsplit(".", 1)[0].lower()
    if p_stem in rank_by_stem and c_stem in rank_by_stem:
        return candidate_sound if rank_by_stem[c_stem] > rank_by_stem[p_stem] else primary_sound
    return primary_sound


def _match_base_sound_pattern(
    eng: str,
    item_class: str,
    patterns: list[tuple[str, tuple[str, ...], str]] | None,
) -> str:
    """Match an item engname against Jianxin's ordered substring BaseType rules."""
    if not eng or not patterns:
        return ""
    cls_l = (item_class or "").strip().lower()
    for pat, rule_classes, sf in patterns:
        if pat not in eng:
            continue
        if rule_classes and cls_l and cls_l not in rule_classes:
            continue
        return sf
    return ""


def _apply_market_item_minimap(
    style: dict[str, Any],
    item_override: dict[str, Any] | None,
) -> dict[str, Any]:
    """Apply per-item minimap icon override onto a style dict if explicitly enabled."""
    if not item_override or not item_override.get("minimap_override"):
        return style
    raw_sz = item_override.get("minimap_size")
    sz = "" if raw_sz is None else str(raw_sz).strip()
    style["minimap_size"] = sz
    style["minimap_color"] = str(item_override.get("minimap_color") or "").strip() if sz else ""
    style["minimap_shape"] = str(item_override.get("minimap_shape") or "").strip() if sz else ""
    return style


def _pick_sound_for_item(
    item: dict[str, Any],
    tier: dict[str, Any],
    base_sound_map: dict[str, str],
    tier_index: int,
    available_sounds: set[str] | None = None,
    item_override: dict[str, Any] | None = None,
    base_sound_patterns: list[tuple[str, tuple[str, ...], str]] | None = None,
) -> tuple[str, int]:
    """Resolve the alert sound file and volume for a dynamic price-tiered or pinned market item.

    Priority order:
      1. Explicit per-item sound override (item_override.sound_mode == "none" | "custom")
      2. Price tier explicit mode ("none" -> mute; "custom" -> unified tier voice)
      3. Item-first automatic matching (when tier.sound_mode == "keep"):
         3A. Direct item Chinese name stem match against available audio files
             (e.g. '神圣石' -> '神圣石.mp3/.wav', '萃取石' -> '萃取石.mp3')
         3B. Curated base rule sound map (base_sound_map[engname])
         3C. Specific item-name family match against available audio files
             (e.g. '阿兹莫里圣物厅钥匙' -> '圣物厅钥匙.mp3', '未切割精魂宝石 (8级)' -> '精魂宝石.mp3')
         3D. Category default fallback (CATEGORY_DEFAULT_SOUNDS[category])
         3E. Price tier fallback sound (超高价值物品 / 高价值物品 / 有价值物品 / 有你想要的东西)
    """
    default_vol = int(tier.get("sound_volume") or 300) or 300

    # 1. Explicit per-item sound override (highest priority)
    if item_override:
        ov_mode = str(item_override.get("sound_mode") or "auto").lower()
        if ov_mode == "none":
            return "", 0
        if ov_mode == "custom":
            ov_file = normalize_sound_filename(str(item_override.get("sound_file") or ""))
            if not ov_file:
                return "", 0
            ov_vol = int(item_override.get("sound_volume") or default_vol)
            return ov_file, ov_vol

    # 2. Tier-level explicit mode
    sound_mode = str(tier.get("sound_mode") or "keep").lower()
    if sound_mode == "none":
        return "", 0
    if sound_mode == "custom":
        return normalize_sound_filename(str(tier.get("sound_file") or "")), default_vol

    # 3A. Direct match by item's Chinese display name (exact or stripped of trailing level tag).
    # Preserves Track-B standalone item voices (神圣石 / 卡兰德的魔镜 / 萃取石 / 神圣之花 / 破损三耀之火 etc.).
    # For Track-A value-tiered categories, skip if the matched stem is just the bare low-tier category name
    # (e.g. '星辉矿石') so high-priced items properly receive '优质/高价/超级/极品星辉矿石'.
    eng = item["engname"]
    cat = item.get("category", "")
    voice_cat = infer_voice_category(eng, cat)
    cat_sounds = CATEGORY_DEFAULT_SOUNDS.get(voice_cat)
    voice_level = _resolve_tier_voice_level(tier, tier_index)
    tier_cat_sound = _category_tier_sound(cat_sounds, voice_level)
    is_value_tiered_cat = voice_cat in VALUE_TIERED_VOICE_CATEGORIES

    item_name = str(item.get("item_name") or "").strip()
    if item_name and available_sounds:
        direct_match = match_sound_for_item_name(item_name, available_sounds, allow_substring=False)
        if direct_match:
            low_stem = cat_sounds["low"].rsplit(".", 1)[0].lower() if cat_sounds and cat_sounds.get("low") else ""
            dir_stem = direct_match.rsplit(".", 1)[0].lower()
            if not (is_value_tiered_cat and low_stem and dir_stem == low_stem):
                return direct_match, default_vol

    # 3A-2. Explicit curated single-item sound override (KNOWN_ITEM_SOUNDS) takes precedence over
    # generic Track-A category voices (e.g. Liquid Verisium -> 卓越维金.mp3 instead of 合金.mp3).
    known_hit = KNOWN_ITEM_SOUNDS.get(eng)
    if known_hit:
        return normalize_sound_filename(known_hit), default_vol

    # 3B. Track-A: Unified 5-tier live-price-driven category voice (极品/超级/高价/优质/基础) for the
    # 12 collective material families (精华/符文/灵核/雕像/预兆/液化情感/催化剂/骨骸/血脉宝石/合金/星辉矿石/赛季通货).
    # Audio level and visual Price Tier stay 100% synchronized without static third-party tier drift!
    if is_value_tiered_cat and tier_cat_sound:
        return tier_cat_sound, default_vol

    # 3C. Track-B: Non-value-tiered categories (通货仓库 / 地图碎片 / 神庙通货 / 溶剂 / 先驱徽记等)
    # check curated base rule sound map + substring pattern + item-name family match.
    if eng in base_sound_map:
        return base_sound_map[eng], default_vol

    if base_sound_patterns:
        item_cls = infer_poe2_item_class(eng, cat) or ""
        pat_sound = _match_base_sound_pattern(eng, item_cls, base_sound_patterns)
        if pat_sound:
            return _pick_higher_family_sound(pat_sound, tier_cat_sound, cat_sounds), default_vol

    if item_name and available_sounds:
        family_match = match_sound_for_item_name(item_name, available_sounds, allow_substring=True)
        if family_match:
            low_stem = cat_sounds["low"].rsplit(".", 1)[0].lower() if cat_sounds and cat_sounds.get("low") else ""
            fam_stem = family_match.rsplit(".", 1)[0].lower()
            if not (cat_sounds and voice_level != "low" and low_stem and fam_stem == low_stem and cat_sounds.get("mid") != cat_sounds.get("low")):
                return family_match, default_vol

    # 3D. Category default sound fallback for Track-B unlisted items
    if tier_cat_sound:
        return tier_cat_sound, default_vol

    # 3E. Price-tier fallback sound (超高价值物品 / 高价值物品 / 有价值物品 / 有你想要的东西; "" on tier_low)
    tier_fallback = normalize_sound_filename(str(tier.get("sound_file") or ""))
    if not tier_fallback:
        return "", 0
    return tier_fallback, default_vol


def _format_price_label(item: dict[str, Any]) -> str:
    pe = item.get("price_e")
    pd = item.get("price_d")
    if pd is not None and pd >= 1.0:
        return f"{pd:.2f}D"
    if pe is not None:
        return f"{pe:.1f}E"
    if pd is not None:
        return f"{pd:.3f}D"
    return "N/A"


def _rarity_poe_token(rarity: str) -> str:
    mapping = {
        "normal": "Normal",
        "magic": "Magic",
        "rare": "Rare",
        "unique": "Unique",
    }
    return mapping.get((rarity or "").lower(), "Rare")


def compute_sound_path_prefix(output_dir: pathlib.Path | None) -> str:
    """Compute the POE2-relative CustomAlertSound directory prefix for a given filter output directory.

    Path of Exile 2 resolves relative CustomAlertSound paths from the game's root filter folder
    (`Documents/My Games/Path of Exile 2/`), NOT from the `.filter` file's own subfolder.
    Therefore:
      - `.../Path of Exile 2/WeGameFilters/卡卡过滤` -> `WeGameFilters/卡卡过滤/卡卡音效`
      - `.../Path of Exile 2/卡卡过滤`               -> `卡卡过滤/卡卡音效`
      - `.../Path of Exile 2` (or standalone folder) -> `卡卡音效`
    """
    if output_dir is None:
        return SOUND_DIR_NAME
    try:
        resolved = output_dir.resolve()
    except OSError:
        resolved = output_dir
    for ancestor in (resolved, *resolved.parents):
        if ancestor.name.lower() == "path of exile 2":
            rel = resolved.relative_to(ancestor).as_posix()
            if rel and rel != ".":
                return f"{rel}/{SOUND_DIR_NAME}"
            return SOUND_DIR_NAME
    return SOUND_DIR_NAME


def _build_tablet_section_blocks(
    stage: dict[str, Any],
    config: dict[str, Any],
    price_snapshot: dict[str, Any] | None,
    sorted_tiers: list[dict[str, Any]],
    tier_by_id: dict[str, dict[str, Any]],
    divine_rate: float | None,
    chaos_rate: float | None,
    min_cutoff_e: float,
    hide_below_min: bool,
    sound_prefix: str = SOUND_DIR_NAME,
    available_sounds: set[str] | None = None,
) -> tuple[list[str], int]:
    """Generate POE2 Tablet filter blocks from CN Whole/Unique Tablets & CN Tablet Affixes (server=cn)."""
    tablets_data = (price_snapshot or {}).get("tablets") or {}
    ds = config.get("data_sources") or {}
    tablet_overrides: dict[str, dict[str, Any]] = config.get("tablet_overrides") or {}

    enable_whole = bool(ds.get("enable_cn_whole_tablets", True))
    enable_affixes = bool(ds.get("enable_cn_tablet_affixes", True))
    if not enable_whole and not enable_affixes:
        return [], 0

    whole_tablets: list[dict[str, Any]] = tablets_data.get("whole_tablets") or []
    unique_bases: list[dict[str, Any]] = tablets_data.get("unique_bases") or []
    affixes: list[dict[str, Any]] = tablets_data.get("affixes") or []

    if not whole_tablets and not unique_bases and not affixes:
        return [], 0

    blocks: list[str] = []
    rule_count = 0

    affix_min_cfg = _to_exalted(
        float(ds.get("tablet_affix_min_price", 20.0)),
        str(ds.get("tablet_affix_min_unit", "e")),
        divine_rate,
        chaos_rate,
    )
    eff_affix_min_e = max(min_cutoff_e, affix_min_cfg)

    def _style_for_tier(tier: dict[str, Any], default_sound: str) -> dict[str, Any]:
        st = dict(tier)
        sm = str(tier.get("sound_mode") or "keep").lower()
        if sm == "none":
            st["sound_file"] = ""
            st["sound_volume"] = 0
        elif sm == "keep":
            st["sound_file"] = default_sound
            st["sound_volume"] = int(tier.get("sound_volume") or 300)
        return st

    # 1. Unique Tablets by BaseType (国服暗金碑牌)
    if enable_whole and unique_bases:
        for ub in unique_bases:
            base_en = ub["base_en"]
            ov_key = f"unique_base:{base_en}"
            ov = tablet_overrides.get(ov_key) or {}
            mode = str(ov.get("mode") or "auto")

            if mode == "fixed_hide":
                blocks.append(
                    format_rule_block(
                        action="Hide",
                        title=f"[固定隐藏·暗金碑牌] {ub['base_name']} ({ub['top_unique_name']})",
                        classes=["Tablet"],
                        base_types=[base_en],
                        base_type_exact=True,
                        extra_conditions=["Rarity == Unique"],
                        style={"font_size": 26, "disable_drop_sound": True},
                    )
                )
                rule_count += 1
                continue

            if mode in ("fixed_show", "pin_tier"):
                tier = tier_by_id.get(ov.get("tier_id", "")) or sorted_tiers[0]
                blocks.append(
                    format_rule_block(
                        action="Show",
                        title=f"[固定·暗金碑牌] {ub['base_name']} ({ub['top_unique_name']} {_format_price_label(ub)})",
                        classes=["Tablet"],
                        base_types=[base_en],
                        base_type_exact=True,
                        extra_conditions=["Rarity == Unique"],
                        style=_style_for_tier(tier, "传奇先驱石板.mp3"),
                        sound_prefix=sound_prefix,
                        available_sounds=available_sounds,
                    )
                )
                rule_count += 1
                continue

            pe = ub.get("price_e")
            if pe is None:
                continue
            if float(pe) < min_cutoff_e and hide_below_min:
                blocks.append(
                    format_rule_block(
                        action="Hide",
                        title=f"[暗金碑牌隐藏] {ub['base_name']} ({ub['top_unique_name']} {_format_price_label(ub)})",
                        classes=["Tablet"],
                        base_types=[base_en],
                        base_type_exact=True,
                        extra_conditions=["Rarity == Unique"],
                        style={"font_size": 26, "disable_drop_sound": True},
                    )
                )
                rule_count += 1
                continue

            tier = resolve_item_tier(ub, sorted_tiers, divine_rate, chaos_rate)
            if tier:
                blocks.append(
                    format_rule_block(
                        action="Show",
                        title=f"[国服暗金碑牌:{tier['name_zh']}] {ub['base_name']} → {ub['top_unique_name']} ({_format_price_label(ub)})",
                        classes=["Tablet"],
                        base_types=[base_en],
                        base_type_exact=True,
                        extra_conditions=["Rarity == Unique"],
                        style=_style_for_tier(tier, "传奇先驱石板.mp3"),
                        sound_prefix=sound_prefix,
                        available_sounds=available_sounds,
                    )
                )
                rule_count += 1

    # 2. High-value Identified Tablet Affixes (国服碑牌词缀 server=cn)
    if enable_affixes and affixes:
        # Pinned affixes first, then auto-tiered affixes grouped by (tier_id, rarity, tablet_en)
        affix_groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)

        for af in affixes:
            ov = tablet_overrides.get(af["id"]) or {}
            mode = str(ov.get("mode") or "auto")
            mod_en = af["name_en"].replace('"', "").strip()
            if not is_valid_poe_mod_name(mod_en):
                continue

            if mode == "fixed_hide":
                continue

            if mode in ("fixed_show", "pin_tier"):
                tier = tier_by_id.get(ov.get("tier_id", "")) or sorted_tiers[min(1, len(sorted_tiers) - 1)]
                affix_groups[(tier["id"], af["rarity"], af["tablet_en"])].append(af)
                continue

            pe = af.get("price_e")
            if pe is None or float(pe) < eff_affix_min_e:
                continue
            tier = resolve_item_tier(af, sorted_tiers, divine_rate, chaos_rate)
            if tier:
                affix_groups[(tier["id"], af["rarity"], af["tablet_en"])].append(af)

        for tier in sorted_tiers:
            tid = tier["id"]
            keys = sorted(k for k in affix_groups.keys() if k[0] == tid)
            for _, rarity, tablet_en in keys:
                bucket = affix_groups[(tid, rarity, tablet_en)]
                bucket.sort(key=lambda x: -(x.get("price_e") or 0.0))
                mod_names = []
                seen_mods: set[str] = set()
                for x in bucket:
                    mn = x["name_en"].replace('"', "").strip()
                    if mn and mn not in seen_mods:
                        seen_mods.add(mn)
                        mod_names.append(mn)
                if not mod_names:
                    continue
                sample_zh = "、".join(f"{x['name']}({_format_price_label(x)})" for x in bucket[:3])
                if len(bucket) > 3:
                    sample_zh += f" 等{len(bucket)}词缀"
                quoted_mods = " ".join(f'"{m}"' for m in mod_names)
                blocks.append(
                    format_rule_block(
                        action="Show",
                        title=f"[国服碑牌词缀:{tier['name_zh']}] {bucket[0]['tablet_name']}({rarity}) {sample_zh}",
                        classes=["Tablet"],
                        base_types=[tablet_en],
                        base_type_exact=True,
                        extra_conditions=[
                            f"Rarity == {_rarity_poe_token(rarity)}",
                            "Identified True",
                            f"HasExplicitMod {quoted_mods}",
                        ],
                        style=_style_for_tier(tier, "先驱石板.mp3"),
                        sound_prefix=sound_prefix,
                        available_sounds=available_sounds,
                    )
                )
                rule_count += 1

    # 3. Whole Precursor Tablets by BaseType + Rarity (国服整件碑牌)
    if enable_whole and whole_tablets:
        for wt in whole_tablets:
            ov = tablet_overrides.get(wt["id"]) or {}
            mode = str(ov.get("mode") or "auto")
            rar_tok = _rarity_poe_token(wt["rarity"])

            if mode == "fixed_hide":
                blocks.append(
                    format_rule_block(
                        action="Hide",
                        title=f"[固定隐藏·整件碑牌] {wt['name']} ({rar_tok})",
                        classes=["Tablet"],
                        base_types=[wt["base_en"]],
                        base_type_exact=True,
                        extra_conditions=[f"Rarity == {rar_tok}"],
                        style={"font_size": 26, "disable_drop_sound": True},
                    )
                )
                rule_count += 1
                continue

            if mode in ("fixed_show", "pin_tier"):
                tier = tier_by_id.get(ov.get("tier_id", "")) or sorted_tiers[min(2, len(sorted_tiers) - 1)]
                blocks.append(
                    format_rule_block(
                        action="Show",
                        title=f"[固定·整件碑牌] {wt['name']} ({rar_tok} {_format_price_label(wt)})",
                        classes=["Tablet"],
                        base_types=[wt["base_en"]],
                        base_type_exact=True,
                        extra_conditions=[f"Rarity == {rar_tok}"],
                        style=_style_for_tier(tier, "先驱石板.mp3"),
                        sound_prefix=sound_prefix,
                        available_sounds=available_sounds,
                    )
                )
                rule_count += 1
                continue

            pe = wt.get("price_e")
            if pe is None:
                continue
            if float(pe) < min_cutoff_e and hide_below_min:
                blocks.append(
                    format_rule_block(
                        action="Hide",
                        title=f"[整件碑牌隐藏] {wt['name']} ({rar_tok} {_format_price_label(wt)})",
                        classes=["Tablet"],
                        base_types=[wt["base_en"]],
                        base_type_exact=True,
                        extra_conditions=[f"Rarity == {rar_tok}"],
                        style={"font_size": 24, "disable_drop_sound": True},
                    )
                )
                rule_count += 1
                continue

            tier = resolve_item_tier(wt, sorted_tiers, divine_rate, chaos_rate)
            if tier:
                blocks.append(
                    format_rule_block(
                        action="Show",
                        title=f"[国服整件碑牌:{tier['name_zh']}] {wt['name']} ({rar_tok} {_format_price_label(wt)})",
                        classes=["Tablet"],
                        base_types=[wt["base_en"]],
                        base_type_exact=True,
                        extra_conditions=[f"Rarity == {rar_tok}"],
                        style=_style_for_tier(tier, "先驱石板.mp3"),
                        sound_prefix=sound_prefix,
                        available_sounds=available_sounds,
                    )
                )
                rule_count += 1

    return blocks, rule_count


def build_stage_filter_text(
    stage: dict[str, Any],
    config: dict[str, Any],
    price_snapshot: dict[str, Any] | None,
    sound_prefix: str = SOUND_DIR_NAME,
    available_sounds: set[str] | None = None,
) -> tuple[str, dict[str, int]]:
    """Generate complete POE2 .filter content for one stage."""
    stage_id = stage["id"]
    rules: list[dict[str, Any]] = config.get("rules") or []
    tiers: list[dict[str, Any]] = config.get("price_tiers") or []
    item_overrides: dict[str, dict[str, Any]] = config.get("item_overrides") or {}

    divine_rate = (price_snapshot or {}).get("divine_to_exalted")
    chaos_rate = (price_snapshot or {}).get("chaos_to_exalted")
    sorted_tiers = _sort_tiers_descending(tiers, divine_rate, chaos_rate)
    tier_by_id = {t["id"]: t for t in sorted_tiers}
    tier_rank = {t["id"]: idx for idx, t in enumerate(sorted_tiers)}
    base_sound_map = _build_base_sound_map(rules)
    base_sound_patterns = _build_base_sound_patterns(rules)

    market_items: list[dict[str, Any]] = (price_snapshot or {}).get("items") or []
    market_by_eng = {it["engname"]: it for it in market_items}

    raw_stage_min = max(0.0, float(stage.get("min_price", 0.0) or 0.0))
    stage_min_unit = str(stage.get("min_price_unit", "e") or "e").lower()
    raw_min_cutoff_e = _to_exalted(raw_stage_min, stage_min_unit, divine_rate, chaos_rate)
    hide_below_min = bool(stage.get("hide_below_min", raw_stage_min > 0.0)) and raw_min_cutoff_e > 0.0
    min_cutoff_e = raw_min_cutoff_e if hide_below_min else 0.0
    is_strict_price = bool(stage.get("strict_price_currency") or stage_id == "price_only")

    def _resolve_stage_cond_rows(rule: dict[str, Any], sid: str) -> list[dict[str, Any]] | None:
        scr = rule.get("stage_condition_rows")
        if isinstance(scr, dict):
            s_rows = scr.get(sid)
            if isinstance(s_rows, list) and s_rows:
                return s_rows
        base_rows = rule.get("condition_rows")
        if isinstance(base_rows, list) and base_rows:
            return base_rows
        return None

    def _is_empty_custom_rule(rule: dict[str, Any], conds: list[str]) -> bool:
        if not str(rule.get("id") or "").startswith("rule_custom_"):
            return False
        eff_rows = _resolve_stage_cond_rows(rule, stage_id)
        if eff_rows:
            return len(compile_condition_rows_to_branches(eff_rows)) == 0
        has_cls = any(str(c).strip() for c in (rule.get("classes") or []))
        has_bt = any(str(b).strip() for b in (rule.get("base_types") or []))
        has_cond = any(str(c).strip() for c in (conds or []))
        return not (has_cls or has_bt or has_cond)

    stats = {
        "pinned_items": 0,
        "dynamic_shown": 0,
        "dynamic_hidden": 0,
        "tablet_rules": 0,
        "base_rules": 0,
    }

    now_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    fetched_str = (price_snapshot or {}).get("fetched_at_iso") or "尚未获取"
    rate_parts = []
    if divine_rate:
        rate_parts.append(f"1 神圣石(D) = {divine_rate} 崇高石(E)")
    if chaos_rate:
        rate_parts.append(f"1 混沌石(C) = {chaos_rate} 崇高石(E)")
    rate_str = " | ".join(rate_parts) if rate_parts else "暂无实时汇率"
    cutoff_unit_label = _unit_label_zh(str(stage.get("min_price_unit") or "e"))

    stage_cutoff_hdr = (
        f">= {raw_stage_min:g} {cutoff_unit_label}（低于自动隐藏）"
        if hide_below_min
        else "0（全部显示，不按价格隐藏）"
    )
    out: list[str] = [
        "# ======================================================================== #",
        f"#   {BRAND_NAME_ZH} ({BRAND_NAME_EN}) - 流放之路2 (POE2) 国服动态物价过滤方案",
        f"#   阶段文件：[{stage['order']}].{stage['name_zh']} ({stage['name_en']})",
        f"#   生成时间：{now_str} | 行情时间：{fetched_str}",
        f"#   当前汇率：{rate_str}",
        f"#   阶段价格门槛：{stage_cutoff_hdr}",
        *(
            ["#   通货过滤模式：纯价格强制模式（所有通货/材料仅按本阶段价格门槛显隐，装备与自定义规则正常生效）"]
            if is_strict_price
            else []
        ),
        f"#   音效路径：{sound_prefix}/ (相对 Path of Exile 2 根目录，与过滤文件同目录存放)",
        "# ------------------------------------------------------------------------ #",
        f"#   版权声明：Copyright (c) 2026 {BRAND_NAME_ZH} ({BRAND_NAME_EN}). All Rights Reserved.",
        f"#   授权条款：本项目开源免费，允许非盈利分享与分发，须保留「{BRAND_NAME_ZH}」完整署名；",
        "#             未经作者书面授权，严禁商业使用、收费售卖、打包进付费社群/工具箱、",
        "#             或移除/篡改版权标识与冒充原创发布，违者保留追究法律责任的权利。",
        f"#   防伪标识：[KaKaFilter::Official] Brand={BRAND_NAME_ZH}({BRAND_NAME_EN}) | Stage={stage['id']} | Non-Commercial",
        "# ======================================================================== #",
        "",
    ]

    # ------------------------------------------------------------------
    # LAYER 1A: Explicit single-item hard locks (fixed_hide / fixed_show / pin_tier)
    #   Highest priority for that single item. stage_select items are collected here and
    #   emitted right AFTER Layer 1B (user custom/fixed rules & stack-priority rules) so
    #   user-created custom rules (rule_custom_*) and StackSize >= 3 stacks are NEVER
    #   silently swallowed by built-in stage_select utility defaults!
    # ------------------------------------------------------------------
    pinned_blocks: list[str] = []
    stage_select_items: list[tuple[str, dict[str, Any], dict[str, Any]]] = []
    handled_engnames: set[str] = set()

    for eng, ov in sorted(item_overrides.items()):
        if is_strict_price:
            break
        mode = str(ov.get("mode") or "auto")
        if mode == "auto":
            continue
        item = market_by_eng.get(eng, {"engname": eng, "item_name": eng, "category": ""})
        stats["pinned_items"] += 1

        if mode == "stage_select":
            stage_select_items.append((eng, ov, item))
            continue

        handled_engnames.add(eng)
        if mode == "fixed_hide":
            pinned_blocks.append(
                format_rule_block(
                    action="Hide",
                    title=f"[固定隐藏] {item.get('item_name', eng)}",
                    base_types=[eng],
                    base_type_exact=True,
                    style={"font_size": 26, "disable_drop_sound": True},
                )
            )
            continue

        # fixed_show or pin_tier
        chosen_tier_id = ov.get("tier_id") or (sorted_tiers[min(2, len(sorted_tiers) - 1)]["id"] if sorted_tiers else "")
        tier = tier_by_id.get(chosen_tier_id) or (sorted_tiers[0] if sorted_tiers else {})
        t_idx = tier_rank.get(tier.get("id", ""), 1)
        sf, sv = _pick_sound_for_item(
            item,
            tier,
            base_sound_map,
            t_idx,
            available_sounds=available_sounds,
            item_override=ov,
            base_sound_patterns=base_sound_patterns,
        )
        style = _apply_market_item_minimap(dict(tier), ov)
        style["sound_file"] = sf
        style["sound_volume"] = sv
        label_prefix = "[固定档位]" if mode == "pin_tier" else "[固定显示]"
        pinned_blocks.append(
            format_rule_block(
                action="Show",
                title=f"{label_prefix} {item.get('item_name', eng)}",
                base_types=[eng],
                base_type_exact=True,
                style=style,
                sound_prefix=sound_prefix,
                available_sounds=available_sounds,
            )
        )

    if pinned_blocks:
        out.append("# -------------------------- 用户固定单品锁定 (最高优先级) -------------------------- #")
        out.append("")
        out.extend(b + "\n" for b in pinned_blocks)

    # ------------------------------------------------------------------
    # LAYER 2: Strict Priority Rules (NO conflict with Layer 1 or Layer 3)
    #   Priority 2A: Locked rules (price_mode = fixed_show / fixed_hide) - ALL stages
    #   Priority 2B: Market rules set to stage_default (detached from price tiers) - normal stages
    #   Priority 2C: Special-condition stack rules (price_mode = auto + real extra conds) - normal stages
    # ------------------------------------------------------------------
    priority_base_ids: set[str] = set()
    locked_by_rule: set[str] = set()
    priority_blocks: list[str] = []

    def _emit_priority_rule(
        r: dict[str, Any],
        action: str,
        tag: str,
        lock_basetypes: bool,
        skip_locked: bool = False,
    ) -> None:
        stage_conds = (r.get("stage_conditions") or {}).get(stage_id, r.get("extra_conditions") or [])
        if _is_empty_custom_rule(r, stage_conds):
            priority_base_ids.add(r["id"])
            return
        excluded_bts = (handled_engnames | locked_by_rule) if skip_locked else handled_engnames
        cond_rows = _resolve_stage_cond_rows(r, stage_id)
        if isinstance(cond_rows, list) and cond_rows:
            branches = compile_condition_rows_to_branches(cond_rows)
            if not branches:
                priority_base_ids.add(r["id"])
                return
            priority_base_ids.add(r["id"])
            for b_idx, br in enumerate(branches):
                orig_br_bts = br["base_types"] or []
                br_bts = [bt for bt in orig_br_bts if bt not in excluded_bts]
                # CRITICAL: If a branch explicitly targeted BaseTypes and all of them were excluded,
                # NEVER emit a Class-only wildcard block (which would match the entire Class!).
                if orig_br_bts and not br_bts:
                    continue
                if lock_basetypes and not _has_meaningful_special_conditions(br["extra_conditions"]):
                    for bt in br_bts:
                        locked_by_rule.add(bt)
                stats["base_rules"] += 1
                suffix = f" ({b_idx + 1}/{len(branches)})" if len(branches) > 1 else ""
                priority_blocks.append(
                    format_rule_block(
                        action=action,
                        title=f"{tag}{r.get('title', '')}{suffix}",
                        classes=br["classes"],
                        base_types=br_bts,
                        base_type_exact=bool(br["base_type_exact"]),
                        extra_conditions=br["extra_conditions"],
                        style=r,
                        sound_prefix=sound_prefix,
                        available_sounds=available_sounds,
                    )
                )
            return

        orig_bts = r.get("base_types") or []
        bts = [bt for bt in orig_bts if bt not in excluded_bts]
        classes = r.get("classes") or []
        # CRITICAL: If a rule targeted specific BaseTypes and all were excluded by higher-priority locks,
        # NEVER emit it with only `Class ...` (e.g., turning Scroll of Wisdom Hide into Hide all Stackable Currency!).
        if orig_bts and not bts:
            priority_base_ids.add(r["id"])
            return
        # Only unconditional rules cover 100% of a BaseType; conditional rules (e.g. AreaLevel < 25)
        # must NOT lock the BaseType against their own fallback rule below!
        if lock_basetypes and not _has_meaningful_special_conditions(stage_conds):
            for bt in bts:
                locked_by_rule.add(bt)
        priority_base_ids.add(r["id"])
        stats["base_rules"] += 1
        use_exact = bool(r.get("base_type_exact")) or (
            bool(bts) and all(bt in market_by_eng for bt in bts)
        )
        style_for_block = dict(r)
        # If this is a single-item rule and the user set a per-item sound or minimap override
        # in the Market tab (mode in auto/stage_select), apply those overrides cleanly onto the rule style.
        if len(bts) == 1 and bts[0] in item_overrides:
            ov_single = item_overrides[bts[0]] or {}
            if str(ov_single.get("mode") or "auto") in ("auto", "stage_select"):
                style_for_block = _apply_market_item_minimap(style_for_block, ov_single)
                ov_sm = str(ov_single.get("sound_mode") or "auto").lower()
                if ov_sm == "none":
                    style_for_block["sound_file"] = ""
                    style_for_block["sound_volume"] = 0
                elif ov_sm == "custom":
                    ov_sf = normalize_sound_filename(str(ov_single.get("sound_file") or ""))
                    style_for_block["sound_file"] = ov_sf
                    style_for_block["sound_volume"] = int(ov_single.get("sound_volume") or 300) if ov_sf else 0

        cond_sets = _expand_rule_rarity_condition_sets(r, stage_conds)
        for c_idx, c_list in enumerate(cond_sets):
            suffix = f" ({c_idx + 1}/{len(cond_sets)})" if len(cond_sets) > 1 else ""
            priority_blocks.append(
                format_rule_block(
                    action=action,
                    title=f"{tag}{r.get('title', '')}{suffix}",
                    classes=classes,
                    base_types=bts,
                    base_type_exact=use_exact,
                    extra_conditions=c_list,
                    style=style_for_block,
                    sound_prefix=sound_prefix,
                    available_sounds=available_sounds,
                )
            )

    # 2A: Fixed Show / Fixed Hide rules AND user-created custom rules (rule_custom_*)
    # Emit BEFORE built-in stage_select defaults (2B-2) so user custom rules ALWAYS take effect!
    for r in rules:
        pm = r.get("price_mode", "stage_default")
        if pm == "fixed_show":
            _emit_priority_rule(r, "Show", "[固定规则] ", lock_basetypes=True)
        elif pm == "fixed_hide":
            _emit_priority_rule(r, "Hide", "[固定规则] ", lock_basetypes=True)
        elif str(r.get("id") or "").startswith("rule_custom_") and pm == "stage_default":
            act = (r.get("stage_actions") or {}).get(stage_id, r.get("action", "Show"))
            _emit_priority_rule(r, act, "[自定义规则] ", lock_basetypes=True)

    # 2B: Special-condition stack rules (e.g. StackSize >= 3 Exalted Orb in MF) MUST precede
    # unconditional stage_default Hide rules for the same BaseType!
    # (In strict Pure-Price stage, mark them handled so they don't leak into Layer 4 unless user fixed them in 2A.)
    for r in rules:
        if r["id"] in priority_base_ids:
            continue
        pm = r.get("price_mode", "stage_default")
        stage_conds = (r.get("stage_conditions") or {}).get(stage_id, r.get("extra_conditions") or [])
        has_row_special = False
        eff_rows_2b = _resolve_stage_cond_rows(r, stage_id)
        if isinstance(eff_rows_2b, list) and eff_rows_2b:
            brs = compile_condition_rows_to_branches(eff_rows_2b)
            has_row_special = len(brs) > 1 or any(
                _has_meaningful_special_conditions(b.get("extra_conditions") or []) for b in brs
            )
        if pm == "auto" and bool(r.get("is_market_linked")) and (
            _has_meaningful_special_conditions(stage_conds) or has_row_special
        ):
            if is_strict_price:
                priority_base_ids.add(r["id"])
                continue
            act = (r.get("stage_actions") or {}).get(stage_id, r.get("action", "Show"))
            _emit_priority_rule(r, act, "[堆叠优先] ", lock_basetypes=False)

    # 2B-2: Manual stage-selected market items (curated utility orbs / gems / flux & user-clicked
    # per-item stage overrides). Strictly follows saved stages[stage_id], never overridden by cutoffs.
    # Runs right AFTER fixed/custom rules (2A) & stack-priority rules (2B) so user custom rules
    # and StackSize >= 3 stacks ALWAYS win.

    # Detect single-item conditional stage_default Show rules (e.g. Scroll of Wisdom AreaLevel < 25 in Campaign)
    # so stage_select Show in that stage gracefully delegates to the conditional rule + its fallback,
    # while turning the stage OFF in Market still cleanly hides the item!
    conditional_stage_show_bts: set[str] = set()
    for r in rules:
        if r["id"] in priority_base_ids:
            continue
        if r.get("price_mode", "stage_default") != "stage_default":
            continue
        r_act = (r.get("stage_actions") or {}).get(stage_id, r.get("action", "Show"))
        if r_act != "Show":
            continue
        r_sc = (r.get("stage_conditions") or {}).get(stage_id, r.get("extra_conditions") or [])
        r_eff_rows = _resolve_stage_cond_rows(r, stage_id)
        if isinstance(r_eff_rows, list) and r_eff_rows:
            for br in compile_condition_rows_to_branches(r_eff_rows):
                if _has_meaningful_special_conditions(br.get("extra_conditions") or []):
                    for bt in br.get("base_types") or []:
                        conditional_stage_show_bts.add(bt)
        elif _has_meaningful_special_conditions(r_sc):
            for bt in r.get("base_types") or []:
                conditional_stage_show_bts.add(bt)

    def _base_gem_rule_shows(gem_eng: str) -> bool | None:
        """Return whether existing stage_default gem rules (rule_0139..0144) Show/Hide this Uncut Gem."""
        for r in rules:
            if r["id"] in priority_base_ids or r.get("price_mode", "stage_default") != "stage_default":
                continue
            r_bts = r.get("base_types") or []
            if not r_bts:
                continue
            matched = False
            if r.get("base_type_exact"):
                matched = gem_eng in r_bts
            else:
                matched = any(bt in gem_eng for bt in r_bts)
            if matched:
                return (r.get("stage_actions") or {}).get(stage_id, r.get("action", "Show")) == "Show"
        return None

    deferred_stage_hide_items: list[tuple[str, dict[str, Any]]] = []
    stage_show_groups: dict[tuple[Any, ...], list[tuple[str, dict[str, Any], dict[str, Any]]]] = defaultdict(list)
    for eng, ov, item in stage_select_items:
        if eng in handled_engnames or eng in locked_by_rule:
            continue
        stages_map = ov.get("stages") or {}
        is_shown = bool(stages_map.get(stage_id, True))
        floor_tid = str(ov.get("min_tier_id") or ov.get("tier_id") or "").strip()
        has_custom_media = (
            str(ov.get("sound_mode") or "auto").lower() in ("none", "custom")
            or bool(ov.get("minimap_override"))
        )

        # Smart delegation for Uncut Skill/Spirit/Support Gems (Level N) and Thaumaturgic Flux (Level 1..19):
        # When Show/Hide matches base rules (rule_0139..0144 / rule_0123) and there is no custom
        # floor/sound/minimap override, defer cleanly to base rules (keeps dedicated styling).
        if _SYNTHETIC_LEVEL_GEM_RE.match(eng) or _SYNTHETIC_LEVEL_FLUX_RE.match(eng):
            base_shows = _base_gem_rule_shows(eng)
            if base_shows is not None and is_shown == base_shows and not floor_tid and not has_custom_media:
                continue

        if not is_shown:
            deferred_stage_hide_items.append((eng, item))
            continue
        handled_engnames.add(eng)
        auto_tier = resolve_item_tier(item, sorted_tiers, divine_rate, chaos_rate) or (
            sorted_tiers[-1] if sorted_tiers else {}
        )
        floor_tier = tier_by_id.get(floor_tid) if floor_tid else None
        if floor_tier is not None and auto_tier:
            auto_idx = tier_rank.get(auto_tier.get("id", ""), len(sorted_tiers))
            floor_idx = tier_rank.get(floor_tier.get("id", ""), len(sorted_tiers))
            tier = floor_tier if floor_idx < auto_idx else auto_tier
        else:
            tier = floor_tier or auto_tier
        t_idx = tier_rank.get(tier.get("id", ""), len(sorted_tiers) - 1 if sorted_tiers else 0)
        sf, sv = _pick_sound_for_item(
            item,
            tier,
            base_sound_map,
            t_idx,
            available_sounds=available_sounds,
            item_override=ov,
            base_sound_patterns=base_sound_patterns,
        )
        style = _apply_market_item_minimap(dict(tier), ov)
        style["sound_file"] = sf
        style["sound_volume"] = sv
        tag_prefix = "[按阶段显示]"
        gkey = (
            tag_prefix,
            str(tier.get("id") or ""),
            sf,
            sv,
            style.get("minimap_size"),
            style.get("minimap_color"),
            style.get("minimap_shape"),
            style.get("play_effect"),
        )
        stage_show_groups[gkey].append((eng, item, style))

    for gkey, group_entries in stage_show_groups.items():
        tag_prefix = gkey[0]
        for i in range(0, len(group_entries), 25):
            chunk = group_entries[i : i + 25]
            names_preview = "、".join(it.get("item_name", e) for e, it, _ in chunk[:4])
            if len(chunk) > 4:
                names_preview += f" 等{len(chunk)}项"
            priority_blocks.append(
                format_rule_block(
                    action="Show",
                    title=f"{tag_prefix} {names_preview}",
                    base_types=[e for e, _, _ in chunk],
                    base_type_exact=True,
                    style=chunk[0][2],
                    sound_prefix=sound_prefix,
                    available_sounds=available_sounds,
                )
            )

    if deferred_stage_hide_items:
        for eng, item in deferred_stage_hide_items:
            handled_engnames.add(eng)
        for i in range(0, len(deferred_stage_hide_items), 30):
            chunk = deferred_stage_hide_items[i : i + 30]
            names_preview = "、".join(it.get("item_name", e) for e, it in chunk[:4])
            if len(chunk) > 4:
                names_preview += f" 等{len(chunk)}项"
            priority_blocks.append(
                format_rule_block(
                    action="Hide",
                    title=f"[按阶段隐藏] {names_preview}",
                    base_types=[e for e, _ in chunk],
                    base_type_exact=True,
                    style={"font_size": 24, "disable_drop_sound": True},
                )
            )

    # 2C: Remaining market-linked rules explicitly set to stage_default (e.g. Scroll of Wisdom AreaLevel<25,
    # 卓越维金, or user-detached rules). NEVER promote bottom category fallbacks (rule_fallback_*) here!
    for r in rules:
        if r["id"] in priority_base_ids:
            continue
        if str(r.get("id") or "").startswith("rule_fallback_") or r.get("section") in ("类别兜底保护", "新品与兜底保护"):
            continue
        pm = r.get("price_mode", "stage_default")
        if pm == "stage_default":
            rule_bts = list(r.get("base_types") or [])
            if isinstance(r.get("condition_rows"), list) and r.get("condition_rows"):
                for br in compile_condition_rows_to_branches(r.get("condition_rows")):
                    rule_bts.extend(br.get("base_types") or [])
            touches_market = bool(r.get("is_market_linked")) or (
                bool(rule_bts) and all(bt in market_by_eng for bt in rule_bts)
            )
            if touches_market:
                # In strict Pure-Price stage, pure priced currency rules (like Scroll of Wisdom) defer to Layer 3;
                # non-priced gear/verisium/gem rules still respect their stage_actions["price_only"] toggle!
                if is_strict_price and rule_bts and all(
                    bt in market_by_eng
                    and (market_by_eng[bt].get("price_e") is not None or market_by_eng[bt].get("price_d") is not None)
                    for bt in rule_bts
                ):
                    priority_base_ids.add(r["id"])
                    continue
                act = (r.get("stage_actions") or {}).get(stage_id, r.get("action", "Show"))
                _emit_priority_rule(r, act, "[按阶段规则] ", lock_basetypes=True, skip_locked=True)

    if priority_blocks:
        out.append("# -------------------------- 固定规则与优先规则 (按优先级生效，无冲突) -------------------------- #")
        out.append("")
        out.extend(b + "\n" for b in priority_blocks)

    # ------------------------------------------------------------------
    # LAYER 3: Dynamic Market Price Tiers (powered by poecurrency.top)
    # ------------------------------------------------------------------
    covered_by_dynamic: set[str] = set(handled_engnames) | set(locked_by_rule)
    if market_items and sorted_tiers:
        # Group: (tier_id, sound_file, sound_volume, mm_size, mm_color, mm_shape) -> list of items
        grouped_show: dict[tuple[str, str, int, str, str, str], list[dict[str, Any]]] = defaultdict(list)
        hidden_items: list[dict[str, Any]] = []
        splinter_stack_protections: list[tuple[dict[str, Any], int, dict[str, Any] | None]] = []

        # Track BaseTypes already styled by dedicated stage_default rules (e.g. Liquid Verisium in 卓越维金,
        # Lavish/Ornate/Banded/Signet/Revelatory Wombgift in 孕育赠礼) so unpriced catalog entries defer cleanly
        # to their dedicated rules unless customized or priced!
        dedicated_stage_rule_bts: set[str] = set()
        for r in rules:
            if r["id"] in priority_base_ids or r.get("price_mode", "stage_default") != "stage_default":
                continue
            for bt in r.get("base_types") or []:
                dedicated_stage_rule_bts.add(bt)

        for item in market_items:
            eng = item["engname"]
            if eng in handled_engnames or eng in locked_by_rule:
                continue
            # Skip level-specific Uncut Gem & Flux (Level 1..19) entries in Layer 3 — handled by base gem/flux rules
            # (or explicit Layer 2B-2 overrides when user toggles them or HV guard triggers).
            if _SYNTHETIC_LEVEL_GEM_RE.match(eng) or _SYNTHETIC_LEVEL_FLUX_RE.match(eng):
                continue
            price_e = item.get("price_e")
            price_d = item.get("price_d")
            ov = item_overrides.get(eng)
            has_custom_media = bool(
                ov
                and (
                    str(ov.get("sound_mode") or "auto").lower() in ("none", "custom")
                    or bool(ov.get("minimap_override"))
                )
            )
            if price_e is None and price_d is None:
                # Official CN Trade2 catalog item with no live quote yet:
                # defer to dedicated rule if one exists and untouched.
                if item.get("source") != "trade2_cn_static":
                    continue
                if eng in dedicated_stage_rule_bts and (is_strict_price or not has_custom_media):
                    continue
                if is_strict_price and min_cutoff_e > 0.0:
                    hidden_items.append(item)
                    covered_by_dynamic.add(eng)
                    continue
                auto_tier = sorted_tiers[-1]
            else:
                eff_e = (
                    float(price_e)
                    if price_e is not None
                    else _to_exalted(float(price_d), "d", divine_rate, chaos_rate)
                )
                if min_cutoff_e > 0.0 and eff_e < min_cutoff_e:
                    if (
                        not is_strict_price
                        and eng.lower().endswith("splinter")
                        and infer_poe2_item_class(eng, str(item.get("category") or "")) == "Stackable Currency"
                    ):
                        min_stack = max(5, min(10, math.ceil(min_cutoff_e / eff_e))) if eff_e > 0.0 else 10
                        splinter_stack_protections.append((item, min_stack, ov))
                    hidden_items.append(item)
                    covered_by_dynamic.add(eng)
                    continue
                auto_tier = resolve_item_tier(item, sorted_tiers, divine_rate, chaos_rate)
            if auto_tier is None:
                continue

            floor_tid = str((ov or {}).get("min_tier_id") or "").strip()
            floor_tier = tier_by_id.get(floor_tid) if floor_tid else None
            if floor_tier is not None:
                auto_idx = tier_rank.get(auto_tier.get("id", ""), len(sorted_tiers))
                floor_idx = tier_rank.get(floor_tier.get("id", ""), len(sorted_tiers))
                tier = floor_tier if floor_idx < auto_idx else auto_tier
            else:
                tier = auto_tier

            t_idx = tier_rank.get(tier["id"], 0)
            sf, sv = _pick_sound_for_item(
                item,
                tier,
                base_sound_map,
                t_idx,
                available_sounds=available_sounds,
                item_override=ov,
                base_sound_patterns=base_sound_patterns,
            )
            eff_style = _apply_market_item_minimap(dict(tier), ov)
            mm_size = "" if eff_style.get("minimap_size") is None else str(eff_style.get("minimap_size"))
            mm_color = str(eff_style.get("minimap_color") or "") if mm_size else ""
            mm_shape = str(eff_style.get("minimap_shape") or "") if mm_size else ""

            grouped_show[(tier["id"], sf, sv, mm_size, mm_color, mm_shape)].append(item)
            covered_by_dynamic.add(eng)

        out.append(f"# -------------------------- {BRAND_NAME_ZH} · 动态市场物价分级 (自动随行情更新) -------------------------- #")
        out.append("")

        for tier in sorted_tiers:
            tid = tier["id"]
            unit_lbl = _unit_label_short(str(tier.get("unit") or "e"))
            raw_max = tier.get("max_value")
            if raw_max is not None and str(raw_max).strip() != "":
                max_u = _unit_label_short(str(tier.get("max_unit") or tier.get("unit") or "e"))
                range_lbl = f"{tier['min_value']}{unit_lbl}~{raw_max}{max_u}"
            else:
                range_lbl = f">= {tier['min_value']}{unit_lbl}"
            matching_keys = [k for k in grouped_show.keys() if k[0] == tid]
            matching_keys.sort(key=lambda k: (k[1], k[3], k[4], k[5]))

            for key in matching_keys:
                _, sf, sv, mm_size, mm_color, mm_shape = key
                bucket = grouped_show[key]
                bucket.sort(key=lambda x: -(x.get("price_e") or 0.0))
                stats["dynamic_shown"] += len(bucket)
                sample_names = "、".join(f"{x['item_name']}({_format_price_label(x)})" for x in bucket[:4])
                if len(bucket) > 4:
                    sample_names += f" 等{len(bucket)}项"
                style = dict(tier)
                style["sound_file"] = sf
                style["sound_volume"] = sv
                style["minimap_size"] = mm_size
                style["minimap_color"] = mm_color
                style["minimap_shape"] = mm_shape
                out.append(
                    format_rule_block(
                        action="Show",
                        title=f"[物价:{tier['name_zh']} {range_lbl}] {sample_names}",
                        base_types=[x["engname"] for x in bucket],
                        base_type_exact=True,
                        style=style,
                        sound_prefix=sound_prefix,
                        available_sounds=available_sounds,
                    )
                )
                out.append("")

        if splinter_stack_protections:
            splinter_stack_protections.sort(key=lambda tup: tup[0]["engname"])
            for sp_item, sp_min_stack, sp_ov in splinter_stack_protections:
                sp_eff_e = float(sp_item.get("price_e") or 0.0) * sp_min_stack
                sp_tier = resolve_item_tier(
                    {"price_e": sp_eff_e}, sorted_tiers, divine_rate, chaos_rate
                ) or sorted_tiers[-1]
                sp_t_idx = tier_rank.get(sp_tier["id"], len(sorted_tiers) - 1)
                sp_sf, sp_sv = _pick_sound_for_item(
                    sp_item,
                    sp_tier,
                    base_sound_map,
                    sp_t_idx,
                    available_sounds=available_sounds,
                    item_override=sp_ov,
                    base_sound_patterns=base_sound_patterns,
                )
                sp_style = _apply_market_item_minimap(dict(sp_tier), sp_ov)
                sp_style["sound_file"] = sp_sf
                sp_style["sound_volume"] = sp_sv
                out.append(
                    format_rule_block(
                        action="Show",
                        title=f"[碎片堆叠保护] {sp_item['item_name']} (堆叠 >= {sp_min_stack})",
                        classes=["Stackable Currency"],
                        base_types=[sp_item["engname"]],
                        base_type_exact=True,
                        extra_conditions=[f"StackSize >= {sp_min_stack}"],
                        style=sp_style,
                        sound_prefix=sound_prefix,
                        available_sounds=available_sounds,
                    )
                )
                out.append("")

        if hidden_items:
            hidden_items.sort(key=lambda x: x["engname"])
            stats["dynamic_hidden"] += len(hidden_items)
            hide_tag = "[纯价格门槛隐藏]" if is_strict_price else "[门槛隐藏]"
            # Chunk into batches of 40 BaseTypes for readability
            for i in range(0, len(hidden_items), 40):
                chunk = hidden_items[i : i + 40]
                out.append(
                    format_rule_block(
                        action="Hide",
                        title=f"{hide_tag} 批次 {i // 40 + 1} ({len(chunk)}项)",
                        base_types=[x["engname"] for x in chunk],
                        base_type_exact=True,
                        style={
                            "text_color": "160 160 160",
                            "background_color": "0 0 0 180",
                            "font_size": 24,
                            "disable_drop_sound": True,
                        },
                    )
                )
                out.append("")

    # ------------------------------------------------------------------
    # LAYER 3.5: CN Specialized Tablet Rules (Whole / Unique / Affixes server=cn)
    # ------------------------------------------------------------------
    tablet_blocks, tablet_rule_count = _build_tablet_section_blocks(
        stage=stage,
        config=config,
        price_snapshot=price_snapshot,
        sorted_tiers=sorted_tiers,
        tier_by_id=tier_by_id,
        divine_rate=divine_rate,
        chaos_rate=chaos_rate,
        min_cutoff_e=min_cutoff_e,
        hide_below_min=hide_below_min,
        sound_prefix=sound_prefix,
        available_sounds=available_sounds,
    )
    if tablet_blocks:
        stats["tablet_rules"] = tablet_rule_count
        out.append("# -------------------------- 国服碑牌专用分级 (整件 / 暗金 / 词缀 server=cn) -------------------------- #")
        out.append("")
        out.extend(b + "\n" for b in tablet_blocks)

    # ------------------------------------------------------------------
    # LAYER 4: Base Filter Rules grouped by section
    # Market-linked rules whose BaseTypes are already styled by Layer 1/3
    # are skipped so Price Tiers remain the single source of truth for them.
    # Ensure specific leveling rules (阶级装备 / 品质装备) always precede catch-all rules.
    # ------------------------------------------------------------------
    leveling_priority = {
        "高品质武器": 0,
        "高品质防具": 1,
        "多插槽装备": 2,
        "阶级装备(稀有)": 3,
        "阶级装备(魔法)": 4,
        "品质装备(魔法)": 5,
        "品质装备(普通)": 6,
        "稀有装备": 7,
        "魔法装备(等级40)": 8,
        "魔法装备": 9,
        "魔法装备(40级以上)": 9,
        "魔法装备(40级后兜底)": 9,
        "普通装备(等级20)": 10,
        "普通装备": 11,
        "普通装备(20级以上)": 11,
        "普通装备(20级后兜底)": 11,
    }
    ordered_rules: list[dict[str, Any]] = []
    idx_r = 0
    while idx_r < len(rules):
        if rules[idx_r].get("section") != "开荒装备":
            ordered_rules.append(rules[idx_r])
            idx_r += 1
            continue
        lvl_grp: list[dict[str, Any]] = []
        while idx_r < len(rules) and rules[idx_r].get("section") == "开荒装备":
            lvl_grp.append(rules[idx_r])
            idx_r += 1
        lvl_grp.sort(key=lambda r: leveling_priority.get(r.get("title", ""), 999))
        ordered_rules.extend(lvl_grp)

    current_sec = None
    for r in ordered_rules:
        if r["id"] in priority_base_ids:
            continue

        pm = r.get("price_mode", "stage_default")
        stage_conds = (r.get("stage_conditions") or {}).get(stage_id, r.get("extra_conditions") or [])
        if _is_empty_custom_rule(r, stage_conds):
            continue
        has_special = _has_meaningful_special_conditions(stage_conds)
        bts = list(r.get("base_types") or [])

        # Strip BaseTypes already styled by Layer 1/2/3 when this rule follows market pricing (pm == "auto")
        if (
            r.get("is_market_linked")
            and pm == "auto"
            and not has_special
            and bts
            and covered_by_dynamic
        ):
            remaining_bts = [bt for bt in bts if bt not in covered_by_dynamic]
            if not remaining_bts:
                continue
            bts = remaining_bts

        if pm == "fixed_show":
            action = "Show"
        elif pm == "fixed_hide":
            action = "Hide"
        else:
            action = (r.get("stage_actions") or {}).get(stage_id, r.get("action", "Show"))

        sec = r.get("section") or "未分组"
        if sec != current_sec:
            out.append(f"# -------------------------- {sec} -------------------------- #")
            out.append("")
            current_sec = sec

        cond_rows = _resolve_stage_cond_rows(r, stage_id)
        if isinstance(cond_rows, list) and cond_rows:
            branches = compile_condition_rows_to_branches(cond_rows)
            for b_idx, br in enumerate(branches):
                br_bts = list(br["base_types"])
                br_special = _has_meaningful_special_conditions(br["extra_conditions"])
                if (
                    r.get("is_market_linked")
                    and pm == "auto"
                    and not br_special
                    and br_bts
                    and covered_by_dynamic
                ):
                    br_bts = [bt for bt in br_bts if bt not in covered_by_dynamic]
                    if not br_bts:
                        continue
                stats["base_rules"] += 1
                suffix = f" ({b_idx + 1}/{len(branches)})" if len(branches) > 1 else ""
                out.append(
                    format_rule_block(
                        action=action,
                        title=f"{r.get('title', '')}{suffix}",
                        classes=br["classes"],
                        base_types=br_bts,
                        base_type_exact=bool(br["base_type_exact"]),
                        extra_conditions=br["extra_conditions"],
                        style=r,
                        sound_prefix=sound_prefix,
                        available_sounds=available_sounds,
                    )
                )
                out.append("")
            continue

        cond_sets = _expand_rule_rarity_condition_sets(r, stage_conds)
        for c_idx, c_list in enumerate(cond_sets):
            stats["base_rules"] += 1
            suffix = f" ({c_idx + 1}/{len(cond_sets)})" if len(cond_sets) > 1 else ""
            out.append(
                format_rule_block(
                    action=action,
                    title=f"{r.get('title', '')}{suffix}",
                    classes=r.get("classes"),
                    base_types=bts,
                    base_type_exact=bool(r.get("base_type_exact")),
                    extra_conditions=c_list,
                    style=r,
                    sound_prefix=sound_prefix,
                    available_sounds=available_sounds,
                )
            )
            out.append("")

    out.extend(
        [
            "# ======================================================================== #",
            f"#   [KaKaFilter::End] {BRAND_NAME_ZH} ({BRAND_NAME_EN}) · 原创动态物价过滤方案",
            f"#   Copyright (c) 2026 {BRAND_NAME_ZH} ({BRAND_NAME_EN}) · 免费开源 · 仅限非盈利分享",
            "#   严禁商业售卖、付费打包及去除署名二次发布",
            "# ======================================================================== #",
        ]
    )

    return "\n".join(out).rstrip() + "\n", stats


def sync_sound_directory(
    source_sound_dir: pathlib.Path,
    output_dir: pathlib.Path,
    replace_existing: bool = False,
) -> dict[str, Any]:
    """Ensure 卡卡音效/ exists inside output_dir; always auto-fill missing sounds, and overwrite existing only when replace_existing=True."""
    target_sound_dir = output_dir / SOUND_DIR_NAME
    added = 0
    replaced = 0
    kept = 0
    total = 0

    if not source_sound_dir.exists():
        return {
            "source_exists": False,
            "target_dir": str(target_sound_dir),
            "copied": 0,
            "added": 0,
            "replaced": 0,
            "kept": 0,
            "total": 0,
            "replace_existing": bool(replace_existing),
        }

    # Avoid copying onto itself if output_dir happens to be the project root
    if source_sound_dir.resolve() == target_sound_dir.resolve():
        total = sum(1 for p in source_sound_dir.glob("*") if p.is_file())
        return {
            "source_exists": True,
            "target_dir": str(target_sound_dir),
            "copied": 0,
            "added": 0,
            "replaced": 0,
            "kept": total,
            "total": total,
            "replace_existing": bool(replace_existing),
        }

    target_sound_dir.mkdir(parents=True, exist_ok=True)
    # Track existing target audio stems so user-customized alternate formats (e.g. 神圣石.wav)
    # are preserved without creating conflicting duplicates when replace_existing=False.
    existing_by_stem: dict[str, list[pathlib.Path]] = {}
    for p in target_sound_dir.iterdir():
        if p.is_file() and p.suffix.lower() in SUPPORTED_AUDIO_EXTENSIONS:
            existing_by_stem.setdefault(p.stem.lower(), []).append(p)

    for src_file in source_sound_dir.iterdir():
        if not src_file.is_file() or src_file.suffix.lower() not in SUPPORTED_AUDIO_EXTENSIONS:
            continue
        total += 1
        dst_file = target_sound_dir / src_file.name
        same_stem_existing = existing_by_stem.get(src_file.stem.lower(), [])
        if not dst_file.exists():
            if not replace_existing and same_stem_existing:
                # User already provided a custom audio file for this stem in another format (e.g. .wav/.ogg)
                kept += 1
            else:
                if replace_existing:
                    for old_alt in same_stem_existing:
                        if old_alt.name != src_file.name:
                            old_alt.unlink(missing_ok=True)
                shutil.copy2(src_file, dst_file)
                added += 1
        elif replace_existing:
            for old_alt in same_stem_existing:
                if old_alt.name != src_file.name:
                    old_alt.unlink(missing_ok=True)
            if dst_file.stat().st_size != src_file.stat().st_size or dst_file.read_bytes() != src_file.read_bytes():
                shutil.copy2(src_file, dst_file)
                replaced += 1
            else:
                kept += 1
        else:
            kept += 1

    return {
        "source_exists": True,
        "target_dir": str(target_sound_dir),
        "copied": added + replaced,
        "added": added,
        "replaced": replaced,
        "kept": kept,
        "total": total,
        "replace_existing": bool(replace_existing),
    }


def _is_dedicated_kaka_output_dir(
    output_dir: pathlib.Path,
    source_sound_dir: pathlib.Path,
) -> bool:
    """Return True when output_dir is a dedicated KaKa Filter output folder safe to wipe & recreate."""
    try:
        resolved_out = output_dir.resolve()
        resolved_src = source_sound_dir.resolve()
    except OSError:
        resolved_out = output_dir
        resolved_src = source_sound_dir

    # Never wipe the project/source root containing source_sound_dir
    if resolved_out == resolved_src or resolved_out == resolved_src.parent:
        return False
    if resolved_out.name == BRAND_NAME_ZH or resolved_out.name.lower() == "output":
        return True
    if not output_dir.exists():
        return True
    # Also treat a folder containing only .filter/.tmp files and 卡卡音效/ as dedicated (e.g. custom output dir)
    for entry in output_dir.iterdir():
        if entry.name == SOUND_DIR_NAME:
            continue
        if entry.is_file() and (entry.suffix.lower() == ".filter" or entry.name.endswith(".filter.tmp")):
            continue
        return False
    return True


def _clean_output_dir_before_generate(
    output_dir: pathlib.Path,
    source_sound_dir: pathlib.Path,
    replace_sounds: bool,
) -> int:
    """Remove stale files (or recreate the entire dedicated folder) before writing fresh filters.

    - When replace_sounds=True and output_dir is dedicated: deletes the whole folder & recreates it fresh.
    - When replace_sounds=False: deletes all old .filter / stale entries while preserving 卡卡音效/
      so user-customized voice files stay intact (missing sounds are still auto-filled afterward).
    - Safety guard: if output_dir points to a shared directory (not a dedicated 卡卡过滤/output folder),
      only removes 卡卡过滤*.filter / *.filter.tmp (and 卡卡音效/ when replace_sounds=True).
    """
    removed = 0
    if not output_dir.exists():
        output_dir.mkdir(parents=True, exist_ok=True)
        return 0

    dedicated = _is_dedicated_kaka_output_dir(output_dir, source_sound_dir)
    target_sfx = output_dir / SOUND_DIR_NAME
    same_sfx_dir = False
    try:
        same_sfx_dir = source_sound_dir.exists() and target_sfx.resolve() == source_sound_dir.resolve()
    except OSError:
        same_sfx_dir = False

    if dedicated and replace_sounds and not same_sfx_dir:
        for _ in output_dir.rglob("*"):
            removed += 1
        shutil.rmtree(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        return removed

    if dedicated:
        for entry in list(output_dir.iterdir()):
            if entry.name == SOUND_DIR_NAME:
                if replace_sounds and not same_sfx_dir:
                    if entry.is_dir():
                        shutil.rmtree(entry)
                    else:
                        entry.unlink(missing_ok=True)
                    removed += 1
                continue
            if entry.is_dir():
                shutil.rmtree(entry)
            else:
                entry.unlink(missing_ok=True)
            removed += 1
        return removed

    # Non-dedicated shared directory safety mode: clean only KaKa filter files (and 卡卡音效 if replacing)
    for entry in list(output_dir.iterdir()):
        if entry.is_file() and entry.name.startswith(BRAND_NAME_ZH) and (
            entry.suffix.lower() == ".filter" or entry.name.endswith(".filter.tmp")
        ):
            entry.unlink(missing_ok=True)
            removed += 1
    if replace_sounds and target_sfx.exists() and not same_sfx_dir:
        if target_sfx.is_dir():
            shutil.rmtree(target_sfx)
        else:
            target_sfx.unlink(missing_ok=True)
        removed += 1
    return removed


def generate_all_filters(
    config: dict[str, Any],
    price_snapshot: dict[str, Any] | None,
    source_sound_dir: pathlib.Path,
    resolved_output_dir: pathlib.Path | None = None,
    replace_sounds: bool | None = None,
) -> dict[str, Any]:
    """Generate all enabled stage filter files and sync sibling 卡卡音效/ after cleaning stale files."""
    if resolved_output_dir is not None:
        output_dir = resolved_output_dir
    else:
        out_dir_str = str(config.get("output_dir") or "").strip()
        if not out_dir_str:
            raise ValueError("未配置过滤文件输出目录 (output_dir)。")
        output_dir = pathlib.Path(out_dir_str).expanduser()

    eff_replace = (
        bool(replace_sounds)
        if replace_sounds is not None
        else bool(config.get("replace_sounds_on_update", False))
    )
    sound_prefix = compute_sound_path_prefix(output_dir)
    # Build the projected final sound filename set so rules emit the exact extension present in target 卡卡音效/
    # (preserving user custom .wav/.ogg files when eff_replace=False!).
    available_sounds: set[str] | None = None
    target_sfx = output_dir / SOUND_DIR_NAME
    if source_sound_dir.exists() or target_sfx.exists():
        projected: set[str] = set()
        preserved_stems: set[str] = set()
        if not eff_replace and target_sfx.is_dir():
            for p in target_sfx.iterdir():
                if p.is_file() and p.suffix.lower() in SUPPORTED_AUDIO_EXTENSIONS:
                    projected.add(p.name)
                    preserved_stems.add(p.stem.lower())
        if source_sound_dir.is_dir():
            for p in source_sound_dir.iterdir():
                if p.is_file() and p.suffix.lower() in SUPPORTED_AUDIO_EXTENSIONS:
                    if not eff_replace and p.stem.lower() in preserved_stems:
                        continue
                    projected.add(p.name)
        available_sounds = projected

    # Pre-render all enabled stages in memory FIRST so any rendering error never deletes existing files
    rendered_stages: list[tuple[dict[str, Any], str, dict[str, int]]] = []
    for stage in config.get("stages") or []:
        if not stage.get("enabled", True):
            continue
        content, stats = build_stage_filter_text(
            stage,
            config,
            price_snapshot,
            sound_prefix=sound_prefix,
            available_sounds=available_sounds,
        )
        rendered_stages.append((stage, content, stats))

    # Delete stale files / recreate dedicated folder cleanly before writing new files
    cleaned_count = _clean_output_dir_before_generate(output_dir, source_sound_dir, eff_replace)
    output_dir.mkdir(parents=True, exist_ok=True)

    sound_sync = sync_sound_directory(source_sound_dir, output_dir, replace_existing=eff_replace)
    generated_files: list[dict[str, Any]] = []

    for stage, content, stats in rendered_stages:
        target_path = output_dir / stage["filename"]
        tmp_path = target_path.with_suffix(".filter.tmp")
        tmp_path.write_text(content, encoding="utf-8")
        tmp_path.replace(target_path)

        generated_files.append(
            {
                "stage_id": stage["id"],
                "name_zh": stage["name_zh"],
                "name_en": stage["name_en"],
                "filename": stage["filename"],
                "path": str(target_path),
                "size_bytes": target_path.stat().st_size,
                "stats": stats,
            }
        )

    return {
        "output_dir": str(output_dir),
        "sound_prefix": sound_prefix,
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
        "files": generated_files,
        "sound_sync": sound_sync,
        "cleaned_stale_count": cleaned_count,
    }
