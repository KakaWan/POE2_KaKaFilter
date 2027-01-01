"""Universal POE2 .filter parser and normalizer for KaKa Filter."""

from __future__ import annotations

import pathlib
import re
from typing import Any

from .color_scheme import apply_kaka_color_scheme
from .models import BASE_TYPE_ALIASES, SOUND_DIR_NAME, SUPPORTED_AUDIO_EXTENSIONS

_SECTION_RE = re.compile(r"^#\s*-+\s*(.*?)\s*-+\s*#$")
_HEADER_RE = re.compile(r"^(Show|Hide)\s*(?:#\s*(.*))?$", re.IGNORECASE)
_QUOTED_RE = re.compile(r'"([^"]+)"')
_SOUND_RE = re.compile(r'^CustomAlertSound(?:Optional)?\s+"([^"]+)"(?:\s+(\d+))?', re.IGNORECASE)

SPECIAL_CONDITION_PREFIXES = (
    "StackSize",
    "AreaLevel",
    "ItemLevel",
    "Quality",
    "Rarity",
    "Sockets",
    "Corrupted",
    "TwiceCorrupted",
    "Mirrored",
    "Identified",
    "IsVaalUnique",
    "UnidentifiedItemTier",
    "HasExplicitMod",
    "Width",
    "Height",
)


def normalize_sound_filename(raw_path: str) -> str:
    """Extract just the audio basename (any supported format) so all sounds resolve under 卡卡音效/."""
    cleaned = raw_path.replace("\\", "/").strip()
    if "/" in cleaned:
        cleaned = cleaned.rsplit("/", 1)[-1]
    return cleaned.strip()


_ITEM_LEVEL_SUFFIX_RE = re.compile(r"\s*[\(（][^\)）]+[\)）]\s*$")
_GENERIC_TIER_SOUND_STEMS = frozenset(
    {
        "有价值物品",
        "高价值物品",
        "超高价值物品",
        "有掉落哦",
        "有你想要的东西",
        "请更新过滤器",
    }
)


def match_exact_sound_by_stem(
    target_name: str,
    available_sounds: set[str] | None,
) -> str:
    """Find an exact case-insensitive stem match in available_sounds across all supported audio formats.

    Returns the matched filename (preserving its actual extension, e.g. .mp3/.wav/.ogg) or "" if not found.
    Never falls back to a generic sound.
    """
    cleaned = normalize_sound_filename(target_name)
    if not cleaned or not available_sounds:
        return ""
    if cleaned in available_sounds:
        return cleaned

    stem = cleaned.rsplit(".", 1)[0].lower() if "." in cleaned else cleaned.lower()
    if not stem:
        return ""
    candidates: dict[str, str] = {}
    for avail in available_sounds:
        if "." not in avail:
            continue
        a_stem, a_ext = avail.rsplit(".", 1)
        if a_stem.lower() == stem:
            candidates[f".{a_ext.lower()}"] = avail
    for ext in SUPPORTED_AUDIO_EXTENSIONS:
        if ext in candidates:
            return candidates[ext]
    if candidates:
        return next(iter(sorted(candidates.values())))
    return ""


def match_sound_for_item_name(
    item_name: str,
    available_sounds: set[str] | None,
    *,
    allow_substring: bool = False,
) -> str:
    """Match an item's display name (e.g. '神圣石', '阿兹莫里圣物厅钥匙') to an audio file in available_sounds.

    1. Exact stem match against item_name.
    2. Exact stem match after stripping trailing level/parenthetical tags (e.g. '秘术溶剂（等级20）' -> '秘术溶剂').
    3. Optional longest contained stem match (len >= 3, excluding generic tier voices) for specific item families
       such as '*圣物厅钥匙' -> '圣物厅钥匙.mp3' or '未切割精魂宝石 (8级)' -> '精魂宝石.mp3'.
    """
    name = str(item_name or "").strip()
    if not name or not available_sounds:
        return ""

    exact = match_exact_sound_by_stem(name, available_sounds)
    if exact:
        return exact

    stripped = _ITEM_LEVEL_SUFFIX_RE.sub("", name).strip()
    if stripped and stripped != name:
        exact_stripped = match_exact_sound_by_stem(stripped, available_sounds)
        if exact_stripped:
            return exact_stripped

    if not allow_substring:
        return ""

    target_lower = (stripped or name).lower()
    best_stem = ""
    best_file = ""
    # Group available sounds by lowercase stem using preferred extension order
    stem_best_file: dict[str, str] = {}
    for ext in SUPPORTED_AUDIO_EXTENSIONS:
        for avail in sorted(available_sounds):
            if "." not in avail:
                continue
            a_stem, a_ext = avail.rsplit(".", 1)
            if f".{a_ext.lower()}" == ext:
                stem_best_file.setdefault(a_stem.lower(), avail)
    for avail in sorted(available_sounds):
        if "." in avail:
            a_stem = avail.rsplit(".", 1)[0].lower()
            stem_best_file.setdefault(a_stem, avail)

    for stem_lower, fname in stem_best_file.items():
        orig_stem = fname.rsplit(".", 1)[0]
        if len(orig_stem) < 3 or orig_stem in _GENERIC_TIER_SOUND_STEMS:
            continue
        # Strict suffix match prevents shard items (e.g. '富豪石碎片') from falsely matching full orbs ('富豪石')
        if target_lower.endswith(stem_lower) and len(orig_stem) > len(best_stem):
            best_stem = orig_stem
            best_file = fname
    return best_file


def resolve_available_sound(
    sound_file: str,
    available_sounds: set[str] | None,
) -> str:
    """Resolve a requested sound filename against available audio files, supporting cross-format stem matching
    (.mp3 <-> .wav <-> .ogg <-> .flac <-> .m4a etc.).
    """
    cleaned = normalize_sound_filename(sound_file)
    if not cleaned:
        return ""
    if available_sounds is None:
        return cleaned
    matched = match_exact_sound_by_stem(cleaned, available_sounds)
    if matched:
        return matched
    return match_exact_sound_by_stem("赛季通货.mp3", available_sounds)


def sanitize_comment_text(text: str) -> str:
    """Ensure imported labels contain no third-party branding."""
    cleaned = text.strip()
    for bad in ("剑心过滤", "剑影流心", "剑心"):
        cleaned = cleaned.replace(bad, "卡卡")
    return cleaned


def parse_filter_text(
    text: str,
    known_market_basetypes: set[str] | None = None,
) -> list[dict[str, Any]]:
    """Parse raw POE2 .filter text into structured editable rule records."""
    rules: list[dict[str, Any]] = []
    current_section = "未分组"
    cur: dict[str, Any] | None = None
    seq = 0

    def finalize(block: dict[str, Any]) -> None:
        nonlocal seq
        seq += 1
        base_types = block["base_types"]
        has_special = bool(block["extra_conditions"])
        is_market = False
        if known_market_basetypes and base_types:
            is_market = any(
                BASE_TYPE_ALIASES.get(bt, bt) in known_market_basetypes for bt in base_types
            )
        # Default price_mode:
        # Pure market-matching rules without special conditions follow market prices ("auto").
        # Non-market rules or special-condition rules default to "stage_default" (untouched by price updates).
        price_mode = "auto" if (is_market and not has_special) else "stage_default"
        action = block["action"]

        block["id"] = f"rule_{seq:04d}"
        block["order"] = seq
        block["is_market_linked"] = is_market
        block["has_special_conditions"] = has_special
        block["price_mode"] = price_mode
        block["stage_actions"] = {
            "campaign": action,
            "endgame": action,
            "late": action,
            "speed": action,
            "mf": action,
        }
        block["stage_conditions"] = {}
        rules.append(block)

    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            if cur is not None:
                finalize(cur)
                cur = None
            continue

        sec_match = _SECTION_RE.match(stripped)
        if sec_match:
            if cur is not None:
                finalize(cur)
                cur = None
            current_section = sanitize_comment_text(sec_match.group(1))
            continue

        if stripped.startswith("#"):
            # Skip standalone comments/headers
            continue

        head_match = _HEADER_RE.match(stripped)
        if head_match:
            if cur is not None:
                finalize(cur)
            action_norm = "Show" if head_match.group(1).lower() == "show" else "Hide"
            title_norm = sanitize_comment_text(head_match.group(2) or "")
            cur = {
                "section": current_section,
                "title": title_norm,
                "action": action_norm,
                "classes": [],
                "base_types": [],
                "base_type_exact": False,
                "extra_conditions": [],
                "text_color": "",
                "border_color": "",
                "background_color": "",
                "font_size": 36,
                "minimap_size": "",
                "minimap_color": "",
                "minimap_shape": "",
                "play_effect": "",
                "sound_file": "",
                "sound_volume": 300,
                "disable_drop_sound": False,
            }
            continue

        if cur is None:
            continue

        # Parse directives inside the active rule block
        if stripped.startswith("Class"):
            cur["classes"].extend(_QUOTED_RE.findall(stripped))
        elif stripped.startswith("BaseType"):
            if stripped.startswith("BaseType =="):
                cur["base_type_exact"] = True
            bts = [BASE_TYPE_ALIASES.get(bt, bt) for bt in _QUOTED_RE.findall(stripped)]
            cur["base_types"].extend(bts)
        elif stripped.startswith("SetTextColor"):
            cur["text_color"] = stripped[len("SetTextColor") :].strip()
        elif stripped.startswith("SetBorderColor"):
            cur["border_color"] = stripped[len("SetBorderColor") :].strip()
        elif stripped.startswith("SetBackgroundColor"):
            cur["background_color"] = stripped[len("SetBackgroundColor") :].strip()
        elif stripped.startswith("SetFontSize"):
            try:
                cur["font_size"] = int(stripped.split()[1])
            except (IndexError, ValueError):
                pass
        elif stripped.startswith("MinimapIcon"):
            parts = stripped.split()
            if len(parts) >= 4:
                cur["minimap_size"] = parts[1]
                cur["minimap_color"] = parts[2]
                cur["minimap_shape"] = parts[3]
        elif stripped.startswith("PlayEffect"):
            cur["play_effect"] = stripped[len("PlayEffect") :].strip()
        elif stripped.startswith("CustomAlertSound"):
            sm = _SOUND_RE.match(stripped)
            if sm:
                cur["sound_file"] = normalize_sound_filename(sm.group(1))
                cur["sound_volume"] = int(sm.group(2)) if sm.group(2) else 300
        elif stripped.startswith("DisableDropSound"):
            cur["disable_drop_sound"] = True
        else:
            cur["extra_conditions"].append(stripped)

    if cur is not None:
        finalize(cur)

    return rules


def parse_multistage_reference_filters(
    stage_files: dict[str, pathlib.Path],
    known_market_basetypes: set[str] | None = None,
) -> list[dict[str, Any]]:
    """Build unified default rule list by merging campaign/endgame/late/speed/mf reference filters."""
    campaign_path = stage_files["campaign"]
    base_rules = parse_filter_text(
        campaign_path.read_text(encoding="utf-8"),
        known_market_basetypes=known_market_basetypes,
    )

    # Index other stage files by (section, title, occurrence_idx) so duplicate-titled rules never clobber each other
    stage_lookup: dict[str, dict[tuple[str, str, int], dict[str, Any]]] = {}
    for stage_id, path in stage_files.items():
        if stage_id == "campaign" or not path.exists():
            continue
        parsed = parse_filter_text(
            path.read_text(encoding="utf-8"),
            known_market_basetypes=known_market_basetypes,
        )
        mapping: dict[tuple[str, str, int], dict[str, Any]] = {}
        occ_counts: dict[tuple[str, str], int] = {}
        for r in parsed:
            base_key = (r["section"], r["title"])
            occ = occ_counts.get(base_key, 0)
            occ_counts[base_key] = occ + 1
            mapping[(base_key[0], base_key[1], occ)] = r
        stage_lookup[stage_id] = mapping

    # Merge stage-specific actions & condition overrides (e.g. StackSize >= 3 in mf)
    base_occ: dict[tuple[str, str], int] = {}
    for rule in base_rules:
        base_key = (rule["section"], rule["title"])
        occ = base_occ.get(base_key, 0)
        base_occ[base_key] = occ + 1
        key = (base_key[0], base_key[1], occ)
        for stage_id, mapping in stage_lookup.items():
            other = mapping.get(key)
            if other is None:
                continue
            rule["stage_actions"][stage_id] = other["action"]
            if other["extra_conditions"] != rule["extra_conditions"]:
                rule["stage_conditions"][stage_id] = list(other["extra_conditions"])

    # Ensure leveling-gear show rules precede catch-all hide rules in 开荒装备
    def _sort_leveling_section(rules_list: list[dict[str, Any]]) -> list[dict[str, Any]]:
        result: list[dict[str, Any]] = []
        idx = 0
        while idx < len(rules_list):
            if rules_list[idx]["section"] != "开荒装备":
                result.append(rules_list[idx])
                idx += 1
                continue
            block_group = []
            while idx < len(rules_list) and rules_list[idx]["section"] == "开荒装备":
                block_group.append(rules_list[idx])
                idx += 1
            # Put specific tier/quality/level rules BEFORE generic Rare/Magic/Normal catch-all rules
            priority_titles = [
                "高品质武器",
                "高品质防具",
                "多插槽装备",
                "阶级装备(稀有)",
                "阶级装备(魔法)",
                "品质装备(魔法)",
                "品质装备(普通)",
                "稀有装备",
                "魔法装备(等级40)",
                "魔法装备",
                "魔法装备(40级以上)",
                "魔法装备(40级后兜底)",
                "普通装备(等级20)",
                "普通装备",
                "普通装备(20级以上)",
                "普通装备(20级后兜底)",
            ]
            rank = {t: i for i, t in enumerate(priority_titles)}
            block_group.sort(key=lambda r: rank.get(r["title"], 999))
            result.extend(block_group)
        for i, r in enumerate(result, start=1):
            r["order"] = i
        return result

    return apply_kaka_color_scheme(_sort_leveling_section(base_rules))


def format_rule_block(
    action: str,
    title: str,
    classes: list[str] | None = None,
    base_types: list[str] | None = None,
    base_type_exact: bool = False,
    extra_conditions: list[str] | None = None,
    style: dict[str, Any] | None = None,
    sound_prefix: str = SOUND_DIR_NAME,
    available_sounds: set[str] | None = None,
) -> str:
    """Render a single clean POE2 filter rule block."""
    lines = [f"{action} # {title}" if title else action]

    if extra_conditions:
        for cond in extra_conditions:
            c = cond.strip()
            if c:
                lines.append(f"    {c}")

    if classes:
        quoted_cls = " ".join(f'"{c}"' for c in classes)
        lines.append(f"    Class {quoted_cls}")

    if base_types:
        op = "BaseType ==" if base_type_exact else "BaseType"
        quoted_bt = " ".join(f'"{bt}"' for bt in base_types)
        lines.append(f"    {op} {quoted_bt}")

    st = style or {}
    if st.get("text_color"):
        lines.append(f"    SetTextColor {st['text_color']}")
    if st.get("border_color"):
        lines.append(f"    SetBorderColor {st['border_color']}")
    if st.get("background_color"):
        lines.append(f"    SetBackgroundColor {st['background_color']}")
    raw_fs = st.get("font_size")
    if raw_fs is not None and str(raw_fs).strip() != "":
        try:
            fs_val = max(0, min(100, int(raw_fs)))
        except (TypeError, ValueError):
            fs_val = 0
        if fs_val > 0:
            lines.append(f"    SetFontSize {fs_val}")

    mm_size = str(st.get("minimap_size") or "").strip()
    mm_color = str(st.get("minimap_color") or "").strip()
    mm_shape = str(st.get("minimap_shape") or "").strip()
    if mm_size != "" and mm_color and mm_shape:
        lines.append(f"    MinimapIcon {mm_size} {mm_color} {mm_shape}")

    play_effect = str(st.get("play_effect") or "").strip()
    if play_effect:
        lines.append(f"    PlayEffect {play_effect}")

    # Only emit CustomAlertSound on Show rules; validate & cross-format resolve against available sounds
    sound_file = normalize_sound_filename(str(st.get("sound_file") or ""))
    if sound_file and action != "Hide":
        sound_file = resolve_available_sound(sound_file, available_sounds)
        if sound_file:
            vol = int(st.get("sound_volume") or 300)
            prefix = (sound_prefix or SOUND_DIR_NAME).replace("\\", "/").strip("/")
            sound_rel = f"{prefix}/{sound_file}" if prefix else sound_file
            lines.append(f'    CustomAlertSound "{sound_rel}" {vol}')

    if st.get("disable_drop_sound"):
        lines.append("    DisableDropSound")

    return "\n".join(lines)
