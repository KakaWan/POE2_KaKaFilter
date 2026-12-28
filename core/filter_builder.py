"""Dynamic POE2 CN filter generator and sound pack synchronizer for KaKa Filter."""

from __future__ import annotations

import pathlib
import re
import shutil
import time
from collections import defaultdict
from typing import Any

from .filter_parser import format_rule_block, normalize_sound_filename
from .models import (
    BRAND_NAME_ZH,
    CATEGORY_DEFAULT_SOUNDS,
    SOUND_DIR_NAME,
    infer_poe2_item_class,
)
from .tablets import is_valid_poe_mod_name

_TRIVIAL_STACK1_RE = re.compile(r"^StackSize\s*>=\s*1$", re.IGNORECASE)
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
    """Map individual BaseTypes to their original alert sound from base rules."""
    sound_map: dict[str, str] = {}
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


def _pick_sound_for_item(
    item: dict[str, Any],
    tier: dict[str, Any],
    base_sound_map: dict[str, str],
    tier_index: int,
) -> tuple[str, int]:
    """Resolve the alert sound file and volume for a dynamic price-tiered item."""
    sound_mode = str(tier.get("sound_mode") or "keep").lower()
    if sound_mode == "none":
        return "", 0
    if sound_mode == "custom":
        return normalize_sound_filename(str(tier.get("sound_file") or "")), int(tier.get("sound_volume") or 300)

    # sound_mode == "keep": prefer item's own sound -> category fallback -> tier default sound
    eng = item["engname"]
    if eng in base_sound_map:
        return base_sound_map[eng], int(tier.get("sound_volume") or 300)

    cat_sounds = CATEGORY_DEFAULT_SOUNDS.get(item.get("category", ""))
    if cat_sounds:
        if tier_index <= 1:
            return cat_sounds["high"], int(tier.get("sound_volume") or 300)
        if tier_index == 2:
            return cat_sounds["mid"], int(tier.get("sound_volume") or 300)
        return cat_sounds["low"], int(tier.get("sound_volume") or 300)

    return normalize_sound_filename(str(tier.get("sound_file") or "")), int(tier.get("sound_volume") or 300)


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
                        style=_style_for_tier(tier, "传奇先驱石板.mp3"),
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

    market_items: list[dict[str, Any]] = (price_snapshot or {}).get("items") or []
    market_by_eng = {it["engname"]: it for it in market_items}

    min_cutoff_e = _to_exalted(
        float(stage.get("min_price", 0.0)),
        str(stage.get("min_price_unit", "e")),
        divine_rate,
        chaos_rate,
    )
    hide_below_min = bool(stage.get("hide_below_min", False))

    def _is_empty_custom_rule(rule: dict[str, Any], conds: list[str]) -> bool:
        if not str(rule.get("id") or "").startswith("rule_custom_"):
            return False
        if rule.get("condition_rows"):
            return len(compile_condition_rows_to_branches(rule.get("condition_rows"))) == 0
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

    out: list[str] = [
        f"# ================================================================ #",
        f"# {BRAND_NAME_ZH} - [{stage['order']}].{stage['name_zh']} ({stage['name_en']})",
        f"# 生成时间：{now_str}",
        f"# 行情时间：{fetched_str} | 当前汇率：{rate_str}",
        f"# 阶段门槛：>= {stage.get('min_price', 0)} {cutoff_unit_label} | 低于门槛隐藏：{'是' if hide_below_min else '否'}",
        f"# 音效路径：{sound_prefix}/ (相对 Path of Exile 2 根目录，与过滤文件同目录存放)",
        f"# ================================================================ #",
        "",
    ]

    # ------------------------------------------------------------------
    # LAYER 1: User-pinned market items (fixed_show / fixed_hide / pin_tier)
    # ------------------------------------------------------------------
    pinned_blocks: list[str] = []
    handled_engnames: set[str] = set()

    for eng, ov in sorted(item_overrides.items()):
        mode = str(ov.get("mode") or "auto")
        if mode == "auto":
            continue
        item = market_by_eng.get(eng, {"engname": eng, "item_name": eng, "category": ""})
        handled_engnames.add(eng)
        stats["pinned_items"] += 1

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
        sf, sv = _pick_sound_for_item(item, tier, base_sound_map, t_idx)
        style = dict(tier)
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
        out.append("# -------------------------- 用户固定单品配置 (不随物价变化) -------------------------- #")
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

    def _emit_priority_rule(r: dict[str, Any], action: str, tag: str, lock_basetypes: bool) -> None:
        stage_conds = (r.get("stage_conditions") or {}).get(stage_id, r.get("extra_conditions") or [])
        if _is_empty_custom_rule(r, stage_conds):
            priority_base_ids.add(r["id"])
            return
        cond_rows = r.get("condition_rows")
        if isinstance(cond_rows, list) and cond_rows:
            branches = compile_condition_rows_to_branches(cond_rows)
            if not branches:
                priority_base_ids.add(r["id"])
                return
            priority_base_ids.add(r["id"])
            for b_idx, br in enumerate(branches):
                br_bts = [bt for bt in br["base_types"] if bt not in handled_engnames]
                if br["base_types"] and not br_bts and not br["classes"] and not _has_meaningful_special_conditions(br["extra_conditions"]):
                    continue
                if lock_basetypes:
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

        bts = [bt for bt in (r.get("base_types") or []) if bt not in handled_engnames]
        classes = r.get("classes") or []
        if (r.get("base_types") or []) and not bts and not classes and not _has_meaningful_special_conditions(stage_conds):
            # All BaseTypes in this rule were already handled by higher-priority Layer 1 single-item locks
            priority_base_ids.add(r["id"])
            return
        if lock_basetypes:
            for bt in bts:
                locked_by_rule.add(bt)
        priority_base_ids.add(r["id"])
        stats["base_rules"] += 1
        use_exact = bool(r.get("base_type_exact")) or (
            bool(bts) and all(bt in market_by_eng for bt in bts)
        )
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
                    style=r,
                    sound_prefix=sound_prefix,
                    available_sounds=available_sounds,
                )
            )

    # 2A: Fixed Show / Fixed Hide rules (both market and custom/base rules, across all stages)
    for r in rules:
        pm = r.get("price_mode", "stage_default")
        if pm == "fixed_show":
            _emit_priority_rule(r, "Show", "[固定规则] ", lock_basetypes=True)
        elif pm == "fixed_hide":
            _emit_priority_rule(r, "Hide", "[固定规则] ", lock_basetypes=True)

    # 2B: Market-linked rules explicitly switched to stage_default (user wants stage switches, not dynamic pricing)
    for r in rules:
        if r["id"] in priority_base_ids:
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
                act = (r.get("stage_actions") or {}).get(stage_id, r.get("action", "Show"))
                _emit_priority_rule(r, act, "[按阶段规则] ", lock_basetypes=True)

    # 2C: Special-condition stack rules (e.g. StackSize >= 3 Exalted Orb)
    for r in rules:
        if r["id"] in priority_base_ids:
            continue
        pm = r.get("price_mode", "stage_default")
        stage_conds = (r.get("stage_conditions") or {}).get(stage_id, r.get("extra_conditions") or [])
        has_row_special = False
        if isinstance(r.get("condition_rows"), list) and r.get("condition_rows"):
            brs = compile_condition_rows_to_branches(r.get("condition_rows"))
            has_row_special = len(brs) > 1 or any(
                _has_meaningful_special_conditions(b.get("extra_conditions") or []) for b in brs
            )
        if pm == "auto" and bool(r.get("is_market_linked")) and (
            _has_meaningful_special_conditions(stage_conds) or has_row_special
        ):
            act = (r.get("stage_actions") or {}).get(stage_id, r.get("action", "Show"))
            _emit_priority_rule(r, act, "[堆叠优先] ", lock_basetypes=False)

    if priority_blocks:
        out.append("# -------------------------- 固定规则与优先规则 (按优先级生效，无冲突) -------------------------- #")
        out.append("")
        out.extend(b + "\n" for b in priority_blocks)

    # ------------------------------------------------------------------
    # LAYER 3: Dynamic Market Price Tiers (powered by poecurrency.top)
    # Newly discovered / template-new items get dedicated standalone rule blocks
    # with inferred POE2 Class so no newly added item is ever missed or buried!
    # ------------------------------------------------------------------
    covered_by_dynamic: set[str] = set(handled_engnames) | set(locked_by_rule)
    if market_items and sorted_tiers:
        # Group: (tier_id, action, sound_file, sound_volume) -> list of items
        grouped_show: dict[tuple[str, str, int], list[dict[str, Any]]] = defaultdict(list)
        standalone_new_items: list[tuple[dict[str, Any], dict[str, Any], str, int]] = []
        hidden_items: list[dict[str, Any]] = []

        for item in market_items:
            eng = item["engname"]
            if eng in handled_engnames or eng in locked_by_rule:
                continue
            price_e = item.get("price_e")
            price_d = item.get("price_d")
            if price_e is None and price_d is None:
                continue

            eff_e = float(price_e) if price_e is not None else _to_exalted(float(price_d), "d", divine_rate, chaos_rate)
            is_newly_added = bool(item.get("is_new") or item.get("is_template_new"))

            if eff_e < min_cutoff_e:
                if hide_below_min:
                    hidden_items.append(item)
                    covered_by_dynamic.add(eng)
                    continue
                # When hide_below_min is False (e.g. Endgame stage), do NOT skip dynamic pricing:
                # let low-value items fall through to their matching price tier (e.g. tier_low <1E)
                # so user edits to tier_low take effect cleanly!

            tier = resolve_item_tier(item, sorted_tiers, divine_rate, chaos_rate)
            if tier is None:
                continue

            t_idx = tier_rank.get(tier["id"], 0)
            sf, sv = _pick_sound_for_item(item, tier, base_sound_map, t_idx)
            if is_newly_added:
                standalone_new_items.append((item, tier, sf, sv))
            else:
                grouped_show[(tier["id"], sf, sv)].append(item)
            covered_by_dynamic.add(eng)

        if standalone_new_items:
            standalone_new_items.sort(key=lambda tup: -(tup[0].get("price_e") or 0.0))
            out.append("# -------------------------- 新增物品独立规则 (自动识别类别，防止遗漏) -------------------------- #")
            out.append("")
            for item, tier, sf, sv in standalone_new_items:
                stats["dynamic_shown"] += 1
                inferred_cls = item.get("inferred_class") or infer_poe2_item_class(item["engname"], item.get("category", ""))
                tag_lbl = "本次新增" if item.get("is_new") else "新收录"
                style = dict(tier)
                style["sound_file"] = sf
                style["sound_volume"] = sv
                out.append(
                    format_rule_block(
                        action="Show",
                        title=f"[{tag_lbl}·{inferred_cls}·{tier['name_zh']}] {item['item_name']} ({_format_price_label(item)})",
                        base_types=[item["engname"]],
                        base_type_exact=True,
                        style=style,
                        sound_prefix=sound_prefix,
                        available_sounds=available_sounds,
                    )
                )
                out.append("")

        out.append("# -------------------------- 动态市场物价分级 (自动随行情更新) -------------------------- #")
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
            matching_keys.sort(key=lambda k: k[1])

            for key in matching_keys:
                _, sf, sv = key
                bucket = grouped_show[key]
                bucket.sort(key=lambda x: -(x.get("price_e") or 0.0))
                stats["dynamic_shown"] += len(bucket)
                sample_names = "、".join(f"{x['item_name']}({_format_price_label(x)})" for x in bucket[:4])
                if len(bucket) > 4:
                    sample_names += f" 等{len(bucket)}项"
                style = dict(tier)
                style["sound_file"] = sf
                style["sound_volume"] = sv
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

        if hidden_items:
            hidden_items.sort(key=lambda x: x["engname"])
            stats["dynamic_hidden"] += len(hidden_items)
            # Chunk into batches of 40 BaseTypes for readability
            for i in range(0, len(hidden_items), 40):
                chunk = hidden_items[i : i + 40]
                out.append(
                    format_rule_block(
                        action="Hide",
                        title=f"[物价隐藏 < {stage.get('min_price', 0)}{cutoff_unit_label}] 批次 {i // 40 + 1} ({len(chunk)}项)",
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
        "普通装备(等级20)": 10,
        "普通装备": 11,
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

        cond_rows = r.get("condition_rows")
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
    for src_file in source_sound_dir.iterdir():
        if not src_file.is_file():
            continue
        total += 1
        dst_file = target_sound_dir / src_file.name
        if not dst_file.exists():
            shutil.copy2(src_file, dst_file)
            added += 1
        elif replace_existing:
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
    available_sounds: set[str] | None = None
    if source_sound_dir.exists():
        available_sounds = {p.name for p in source_sound_dir.iterdir() if p.is_file()}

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
