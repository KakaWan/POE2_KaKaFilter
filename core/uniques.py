"""POE2 Unique equipment live price fetcher (poe.ninja / poe2scout) and BaseType aggregator.

POE2 loot filters match unidentified Uniques strictly by `Rarity == Unique` + `BaseType`.
Multiple Uniques often share the same BaseType (e.g. Heavy Belt -> Headhunter + cheap belts),
so this module aggregates all cataloged & live-quoted Uniques by BaseType and prices each
BaseType by the HIGHEST-valued Unique sharing that base.
"""

from __future__ import annotations

import concurrent.futures
import urllib.parse
from typing import Any

from .intl_fallback import (
    DEFAULT_TABLET_API_BASE,
    _fetch_json_gzip,
    discover_intl_league,
)
from .filter_parser import normalize_sound_filename

NINJA_STASH_UNIQUE_URL = "https://poe.ninja/poe2/api/economy/stash/current/item/overview"
NINJA_EXCHANGE_UNIQUE_URL = "https://poe.ninja/poe2/api/economy/exchange/current/overview"
POE2SCOUT_API_BASE = "https://api.poe2scout.com/poe2"

NINJA_UNIQUE_CATEGORIES: list[tuple[str, str]] = [
    ("UniqueWeapon", "武器"),
    ("UniqueArmour", "护甲"),
    ("UniqueAccessory", "饰品"),
    ("UniqueFlask", "药剂与咒符"),
    ("UniqueCharm", "药剂与咒符"),
    ("UniqueJewel", "珠宝"),
    ("UniqueRelic", "圣物"),
]

POE2SCOUT_UNIQUE_CATEGORIES: list[tuple[str, str]] = [
    ("accessory", "饰品"),
    ("jewel", "珠宝"),
    ("flask", "药剂与咒符"),
    ("sanctum", "圣物"),
    ("weapon", "武器"),
    ("armour", "护甲"),
]

UNIQUE_GROUP_ORDER: tuple[str, ...] = (
    "饰品",
    "腰带",
    "珠宝",
    "药剂与咒符",
    "圣物",
    "武器",
    "副手",
    "护甲",
)

# Verisium Anvil upgraded Unique base prefixes (identical Unique names/prices to original bases;
# excluding them removes ~294 duplicate rows while [暗金防漏] still protects any rare direct drop).
ANVIL_UPGRADED_BASE_PREFIXES: tuple[str, ...] = ("runemastered ", "runeforged ")

# All non-tablet POE2 Unique equipment/jewel/flask/charm/relic Classes for safe catch-all protection
# (explicitly excludes "Tablet" so Unique Precursor Tablets remain handled by the CN Tablets layer).
NON_TABLET_UNIQUE_CLASSES: list[str] = [
    "Wands", "Sceptres", "Spears", "One Hand Maces", "Two Hand Maces",
    "Bows", "Staves", "Quarterstaves", "Crossbows", "Talismans",
    "One Hand Swords", "Two Hand Swords", "One Hand Axes", "Two Hand Axes",
    "Daggers", "Claws", "Flails", "Traps",
    "Quivers", "Foci", "Shields", "Crest Shields", "Tower Shields", "Bucklers", "Targes",
    "Body Armours", "Helmets", "Gloves", "Boots",
    "Amulets", "Rings", "Belts",
    "Jewels", "Life Flasks", "Mana Flasks", "Charms", "Relics",
]

LEGACY_TIER_TO_UNIQUE_TIER: dict[str, str] = {
    "utier_d30": "utier_d10",
    "tier_d100": "utier_d10",
    "tier_d30": "utier_d10",
    "tier_d10": "utier_d10",
    "tier_d1": "utier_d1",
    "tier_c1": "utier_c1",
    "tier_low": "utier_low",
}

# Special-condition Uniques excluded from the Uniques tab (empty: Kalandra's Touch stays listed in
# 「传奇装备 → 饰品」 with live market price, while rule_0055 in 「高价传奇」 still matches Mirrored Rings first).
EXCLUDED_SPECIAL_UNIQUES: frozenset[str] = frozenset()

# Curated unpriced fallback chase-base tiers (preserved from Jianxin's original Unique tier lists)
# so limited/boss Uniques without active poe.ninja quotes NEVER get accidentally hidden.
LIMITED_UNIQUE_BASES: frozenset[str] = frozenset(
    {
        "Silk Robe",
        "Sacrificial Regalia",
        "Wide Belt",
    }
)

SUPER_UNIQUE_BASES: frozenset[str] = frozenset(
    {
        "Incense Relic", "Vase Relic", "Heavy Belt", "Utility Belt", "Ring",
        "Runic Fork", "Winged Dagger", "Covetous Blade", "Heartwood Shortbow",
        "Giant Maul", "Commander Sword", "Cursed Blade", "Vampiric Longsword",
        "Golden Charm", "Silver Charm", "Anemic Flask", "Gargantuan Mana Flask",
        "Ultimate Mana Flask", "Ultimate Life Flask", "Transcendent Mana Flask",
        "Tribal Mask", "Explorer Armour", "Stellar Amulet", "Shrine Sceptre",
        "Ornate Gauntlets", "Prismatic Ring", "Grand Manchettes", "Moulded Mitts",
        "Maji Platemail", "Primed Quiver", "Engraved Bracers", "Lavish Crown",
        "Grand Regalia", "Array Buckler", "Crucible Tower Shield", "Aberrant Sledge",
        "Tethering Bands", "Unset Ring", "Morning Star", "Chain Tiara",
        "Sacred Focus", "Goldcast Cuffs", "Spiral Wraps", "Knight Armour",
        "Vermeil Circlet", "Fine Bracers",
    }
)

JEWEL_UNIQUE_BASES: frozenset[str] = frozenset(
    {
        "Timeless Jewel", "Time-Lost Ruby", "Time-Lost Emerald", "Time-Lost Sapphire",
        "Ruby", "Emerald", "Sapphire", "Diamond",
    }
)

RARE_UNIQUE_BASES: frozenset[str] = frozenset(
    {
        "Stone Charm", "Thawing Charm", "Blacksteel Tower Shield", "Pronged Spear",
        "Tribal Bow", "Viper Cap", "Stoic Sceptre", "Grand Spear", "Cinched Boots",
        "Glass Shank", "Shaman Mantle", "Ornate Ringmail", "Lamellar Mail",
        "Totemic Greatclub", "Studded Boots", "Bloodstone Amulet", "Abyssal Signet",
        "Intricate Crest Shield", "Amber Amulet", "Twilight Longsword", "Trimmed Greaves",
    }
)

HIGH_UNIQUE_BASES: frozenset[str] = frozenset(
    {
        "Dousing Charm", "Grounding Charm", "Amethyst Charm", "Fierce Greathelm",
        "Two-Stone Ring", "Winged Spear", "Garment", "Fine Belt", "Vaal Cuirass",
        "Ironhead Spear", "Leaden Greathammer", "Shortbow", "Jingling Crest Shield",
        "Forked Spear", "Utility Wraps", "Embroidered Gloves", "Glacial Fortress",
        "Perching Staff", "Conqueror Plate", "Mail Belt", "Riveted Mitts",
        "Plumed Cap", "Aeonic Quarterstaff", "Fanatic Bow", "Heavy Crown",
        "Champion Cuirass", "Composite Bow", "Lattice Sandals", "Smuggler Coat",
        "Featherweight Boots", "Heraldric Tower Shield", "Heroic Armour",
        "Sanctuary Sword", "Deified Crest Shield", "Pointed Maul", "Brimmed Helm",
        "Death Mask", "Arcane Raiment", "Decorated Helm", "Feathered Sandals",
        "Siphoning Wand", "Ashbark Talisman", "Heavy Bow", "Corvus Mantle",
        "Twisted Wand", "Hardwood Spear", "Veridical Chain", "Grand Cuisses",
        "Iron Crown", "Braced Sabatons", "Ancient Visor", "Ancient Leggings",
        "Felt Cap", "Velvet Cap", "Adorned Coat", "Hooded Mask", "Toxic Quiver",
        "Gauze Wraps", "Jade Tiara", "Spined Bracers", "Grand Visage",
        "Exquisite Vest", "Altar Robe", "Cleric Vestments", "Vaal Tower Shield",
        "Tenebrous Crown", "Reckoner Jacket", "Changeling Talisman",
        "Piercing Crossbow", "Trarthan Cannon", "Flanged Mace", "Helix Spear",
        "Desolate Crossbow", "Rotwood Oar", "Permafrost Staff", "Spiked Club",
        "Barbed Spear", "Greatbow", "Double Belt", "Goliath Greathelm",
        "Broadhead Quiver", "Havoc Raiment", "Seaglass Spear", "Bloodletting Dagger",
        "Enlightened Robe", "Scalper's Jacket", "Vagabond Armour", "Loaded Belt",
        "Scarlet Pendant", "Conscripted Instrument", "Chronal Sceptre",
        "Amethyst Ring", "Sapphire Ring", "Jade Amulet", "Leather Vest",
        "Torment Club", "Lapis Amulet", "Gold Ring", "Furtive Wraps",
    }
)


def classify_unique_group(cls_en: str, raw_grp: str = "") -> str:
    low_cls = str(cls_en or "").strip().lower()
    if low_cls in ("belts", "belt"):
        return "腰带"
    if low_cls in ("rings", "amulets"):
        return "饰品"
    if low_cls in ("jewels",):
        return "珠宝"
    if low_cls in ("life flasks", "mana flasks", "flasks", "flask", "charms"):
        return "药剂与咒符"
    if low_cls in ("relics",):
        return "圣物"
    if low_cls in ("quivers", "foci", "shields", "tower shields", "crest shields", "bucklers", "targes"):
        return "副手"
    if low_cls in ("body armours", "helmets", "helmet", "gloves", "boots"):
        return "护甲"
    if low_cls in (
        "bows", "crossbows", "wands", "staves", "sceptres", "quarterstaves",
        "spears", "flails", "talismans", "traps", "daggers", "claws",
        "one hand maces", "two hand maces", "one hand swords", "two hand swords",
        "one hand axes", "two hand axes",
    ):
        return "武器"
    if raw_grp in ("饰品", "珠宝", "武器", "副手", "护甲"):
        return raw_grp
    if raw_grp == "药剂":
        return "药剂与咒符"
    if raw_grp == "地图与碑牌":
        return "圣物"
    return "护甲"


def get_unique_fallback_tier_and_stages(base_en: str, group: str) -> tuple[str, dict[str, bool]]:
    """Return (fallback_tier_id, default_unpriced_stages) for a Unique BaseType."""
    if base_en in LIMITED_UNIQUE_BASES or base_en in SUPER_UNIQUE_BASES or base_en in JEWEL_UNIQUE_BASES or group == "珠宝":
        return "utier_d10", {"campaign": True, "endgame": True, "late": True, "speed": True, "mf": True}
    if base_en in RARE_UNIQUE_BASES:
        return "utier_d1", {"campaign": True, "endgame": True, "late": True, "speed": True, "mf": True}
    if base_en in HIGH_UNIQUE_BASES:
        return "utier_c1", {"campaign": True, "endgame": True, "late": True, "speed": True, "mf": False}
    return "utier_low", {"campaign": True, "endgame": True, "late": True, "speed": False, "mf": False}


def pick_unique_default_sound(
    entry: dict[str, Any],
    tier: dict[str, Any] | None,
    tier_index: int,
    available_sounds: set[str] | None = None,
) -> tuple[str, int]:
    """Resolve the automatic voice file for a Unique BaseType based on its slot and 4-tier value grade.

    Slot Uniques (Jewels / Flasks / Charms / Relics) each use their single dedicated slot voice.
    Equipment Uniques map cleanly across the 4 value tiers (超级传奇 / 高级传奇 / 进阶传奇 / 传奇装备).
    """
    tid = str((tier or {}).get("id") or "")
    vl = str((tier or {}).get("voice_level") or "").lower()
    vol = int((tier or {}).get("sound_volume") or 300) or 300
    group = str(entry.get("group") or "")
    cls_en = str(entry.get("cls") or "").lower()

    if group == "珠宝" or cls_en == "jewels":
        cand = "传奇珠宝.mp3"
    elif cls_en == "charms":
        cand = "传奇咒符.mp3"
    elif cls_en in ("life flasks", "mana flasks", "flasks", "flask"):
        cand = "传奇药剂.mp3"
    elif cls_en == "relics" or group == "圣物":
        cand = "传奇遗物.mp3"
    elif tid in ("utier_d30", "utier_d10", "tier_d100", "tier_d30", "tier_d10") or vl in ("jackpot", "ultra"):
        cand = "超级传奇.mp3"
    elif tid in ("utier_d1", "tier_d1") or vl == "high":
        cand = "高级传奇.mp3"
    elif tid in ("utier_c1", "tier_c1") or vl == "mid":
        cand = "进阶传奇.mp3"
    else:
        tier_sf = normalize_sound_filename(str((tier or {}).get("sound_file") or ""))
        cand = tier_sf or "传奇装备.mp3"

    cand = normalize_sound_filename(cand)
    if available_sounds is not None and cand not in available_sounds:
        for alt in ("传奇装备.mp3", "进阶传奇.mp3", "高级传奇.mp3", "超级传奇.mp3"):
            if alt in available_sounds:
                return alt, vol
        return "", 0
    return cand, vol


def parse_ninja_unique_overview(
    payload: dict[str, Any],
    category_label: str,
    cn_divine_rate: float | None = None,
    cn_chaos_rate: float | None = None,
) -> list[dict[str, Any]]:
    """Parse poe.ninja POE2 unique item overview payload into normalized quote rows."""
    if not isinstance(payload, dict):
        return []
    lines = payload.get("lines")
    if not isinstance(lines, list):
        return []

    div_rate = float(cn_divine_rate) if (cn_divine_rate and cn_divine_rate > 0) else 600.0
    chaos_rate = float(cn_chaos_rate) if (cn_chaos_rate and cn_chaos_rate > 0) else 35.0
    items_meta = {
        str(x.get("id") or ""): x
        for x in (payload.get("items") or [])
        if isinstance(x, dict) and x.get("id")
    }

    out: list[dict[str, Any]] = []
    for row in lines:
        if not isinstance(row, dict):
            continue
        # Stash overview shape: {name, baseType, divineValue, exaltedValue, chaosValue, icon, ...}
        # Exchange overview shape: {id, primaryValue, ...} + items[{id, name, image, ...}]
        u_en = str(row.get("name") or "").strip()
        base_en = str(row.get("baseType") or "").strip()
        icon = str(row.get("icon") or "").strip()
        if not u_en and row.get("id") and str(row["id"]) in items_meta:
            meta = items_meta[str(row["id"])]
            u_en = str(meta.get("name") or "").strip()
            icon = icon or str(meta.get("image") or "").strip()
        if not u_en:
            continue

        # Skip corrupted/relic variants with bogus inflated prices if clearly flagged
        if row.get("corrupted") is True:
            continue

        p_d: float | None = None
        p_e: float | None = None
        p_c: float | None = None

        raw_d = row.get("divineValue")
        raw_e = row.get("exaltedValue")
        raw_c = row.get("chaosValue")
        raw_primary = row.get("primaryValue")

        try:
            if raw_d is not None and float(raw_d) > 0:
                p_d = float(raw_d)
        except (TypeError, ValueError):
            pass
        try:
            if raw_e is not None and float(raw_e) > 0:
                p_e = float(raw_e)
        except (TypeError, ValueError):
            pass
        try:
            if raw_c is not None and float(raw_c) > 0:
                p_c = float(raw_c)
        except (TypeError, ValueError):
            pass
        if p_d is None and p_e is None and raw_primary is not None:
            try:
                val = float(raw_primary)
                if val > 0:
                    p_d = val
            except (TypeError, ValueError):
                pass

        if p_d is not None and p_e is None:
            p_e = p_d * div_rate
        elif p_e is not None and p_d is None:
            p_d = p_e / div_rate
        elif p_c is not None and p_e is None:
            p_e = p_c * chaos_rate
            p_d = p_e / div_rate

        if p_e is None or p_e <= 0:
            continue
        p_c = p_e / chaos_rate if chaos_rate > 0 else (p_c or 0.0)

        out.append(
            {
                "u_en": u_en,
                "base_en": base_en,
                "group_hint": category_label,
                "price_e": round(p_e, 4),
                "price_c": round(p_c, 4),
                "price_d": round(p_d or 0.0, 4),
                "icon": icon,
                "source": "poe_ninja",
            }
        )
    return out


def parse_poe2scout_unique_items(
    payload: Any,
    category_label: str,
    cn_divine_rate: float | None = None,
    cn_chaos_rate: float | None = None,
    scout_divine_rate: float | None = None,
) -> list[dict[str, Any]]:
    """Parse api.poe2scout.com unique items JSON payload (supports PascalCase v2 & legacy camelCase).

    poe2scout reports `CurrentPrice` in the league's international BaseCurrency (Exalted Orbs).
    When `scout_divine_rate` (intl Exalted per Divine) is known, we convert via Divine ratio:
        price_d = CurrentPrice / scout_divine_rate
        price_e = price_d * cn_divine_rate
    so international prices align accurately with CN Divine/Chaos/Exalted thresholds.
    """
    if isinstance(payload, dict):
        rows = payload.get("Items") if isinstance(payload.get("Items"), list) else payload.get("items") or []
    elif isinstance(payload, list):
        rows = payload
    else:
        rows = []
    if not isinstance(rows, list):
        return []

    cn_div = float(cn_divine_rate) if (cn_divine_rate and cn_divine_rate > 0) else 600.0
    cn_chaos = float(cn_chaos_rate) if (cn_chaos_rate and cn_chaos_rate > 0) else 35.0
    intl_div = float(scout_divine_rate) if (scout_divine_rate and scout_divine_rate > 0) else cn_div

    out: list[dict[str, Any]] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        meta = row.get("ItemMetadata") if isinstance(row.get("ItemMetadata"), dict) else {}
        u_en = str(row.get("Name") or row.get("name") or meta.get("name") or "").strip()
        base_en = str(
            row.get("Type") or row.get("type") or row.get("baseType") or meta.get("base_type") or ""
        ).strip()
        if not u_en or u_en.upper() == "INCOMPLETE":
            continue

        raw_p = row.get("CurrentPrice") if "CurrentPrice" in row else row.get("currentPrice")
        p_e: float | None = None
        p_d: float | None = None
        if isinstance(raw_p, dict):
            try:
                val = float(raw_p.get("value") or 0)
                cur = str(raw_p.get("currency") or "exalted").lower()
                if val > 0:
                    if "divine" in cur:
                        p_d = val
                        p_e = val * cn_div
                    elif "chaos" in cur:
                        p_e = val * cn_chaos
                        p_d = p_e / cn_div
                    else:
                        p_d = val / intl_div
                        p_e = p_d * cn_div
            except (TypeError, ValueError):
                pass
        elif raw_p is not None:
            try:
                val = float(raw_p)
                if val > 0:
                    p_d = val / intl_div
                    p_e = p_d * cn_div
            except (TypeError, ValueError):
                pass
        if p_e is None or p_e <= 0:
            continue
        out.append(
            {
                "u_en": u_en,
                "base_en": base_en,
                "group_hint": category_label,
                "price_e": round(p_e, 4),
                "price_c": round(p_e / cn_chaos, 4) if cn_chaos > 0 else 0.0,
                "price_d": round(p_d or 0.0, 4),
                "icon": str(row.get("IconUrl") or row.get("iconUrl") or row.get("icon") or meta.get("icon") or "").strip(),
                "source": "poe2scout",
            }
        )
    return out


def fetch_unique_live_quotes(
    configured_league: str = "auto",
    cn_divine_rate: float | None = None,
    cn_chaos_rate: float | None = None,
    tablet_api_base: str = DEFAULT_TABLET_API_BASE,
    timeout: int = 12,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Concurrently fetch POE2 live Unique item prices from api.poe2scout.com (with poe.ninja fallback)."""
    league, _ = discover_intl_league(
        configured_league=str(configured_league or "auto").strip(),
        tablet_api_base=tablet_api_base,
        timeout=6,
    )

    # 1. Discover exact poe2scout league name & international Divine->Exalted rate
    scout_league = league
    scout_divine_rate: float | None = None
    try:
        scout_leagues = _fetch_json_gzip(f"{POE2SCOUT_API_BASE}/Leagues", timeout=min(timeout, 8), retries=1)
        if isinstance(scout_leagues, list):
            matched = next(
                (x for x in scout_leagues if isinstance(x, dict) and str(x.get("Value") or "").lower() == league.lower()),
                None,
            )
            if matched is None:
                matched = next(
                    (
                        x
                        for x in scout_leagues
                        if isinstance(x, dict)
                        and x.get("IsCurrent")
                        and not str(x.get("Value") or "").lower().startswith("hc ")
                    ),
                    None,
                )
            if matched:
                scout_league = str(matched.get("Value") or scout_league).strip()
                dp = matched.get("DivinePrice")
                if dp is not None and float(dp) > 0:
                    scout_divine_rate = float(dp)
    except Exception:
        pass

    encoded_lg = urllib.parse.quote(scout_league)
    quotes: list[dict[str, Any]] = []
    ok_cats: list[str] = []
    failed_cats: list[str] = []

    def _fetch_scout_cat(cat_slug: str, grp_lbl: str) -> tuple[str, list[dict[str, Any]], str]:
        cat_rows: list[dict[str, Any]] = []
        last_err = ""
        page = 1
        max_pages = 1
        while page <= max_pages and page <= 8:
            url = (
                f"{POE2SCOUT_API_BASE}/Leagues/{encoded_lg}/Uniques/ByCategory"
                f"?category={urllib.parse.quote(cat_slug)}&page={page}&perPage=250"
            )
            try:
                data = _fetch_json_gzip(url, timeout=timeout, retries=1)
                parsed = parse_poe2scout_unique_items(
                    data,
                    grp_lbl,
                    cn_divine_rate=cn_divine_rate,
                    cn_chaos_rate=cn_chaos_rate,
                    scout_divine_rate=scout_divine_rate,
                )
                cat_rows.extend(parsed)
                if isinstance(data, dict):
                    try:
                        max_pages = max(1, int(data.get("Pages") or 1))
                    except (TypeError, ValueError):
                        max_pages = 1
                else:
                    break
                page += 1
            except Exception as exc:
                last_err = str(exc)
                break
        return cat_slug, cat_rows, last_err

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futs = [pool.submit(_fetch_scout_cat, cs, gl) for cs, gl in POE2SCOUT_UNIQUE_CATEGORIES]
        for fut in concurrent.futures.as_completed(futs):
            cs, rows, err = fut.result()
            if rows:
                quotes.extend(rows)
                ok_cats.append(cs)
            else:
                failed_cats.append(f"{cs}:{err or 'empty'}")

    used_source = "poe2scout"

    # Secondary fallback to poe.ninja stash overview if poe2scout returned nothing
    if not quotes:
        encoded_ninja_lg = urllib.parse.quote(league)

        def _fetch_ninja_cat(cat_type: str, grp_lbl: str) -> list[dict[str, Any]]:
            for base_url in (NINJA_STASH_UNIQUE_URL, NINJA_EXCHANGE_UNIQUE_URL):
                url = f"{base_url}?league={encoded_ninja_lg}&type={urllib.parse.quote(cat_type)}"
                try:
                    data = _fetch_json_gzip(url, timeout=timeout, retries=0)
                    parsed = parse_ninja_unique_overview(data, grp_lbl, cn_divine_rate, cn_chaos_rate)
                    if parsed:
                        return parsed
                except Exception:
                    continue
            return []

        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            futs2 = [pool.submit(_fetch_ninja_cat, ct, gl) for ct, gl in NINJA_UNIQUE_CATEGORIES]
            for fut in concurrent.futures.as_completed(futs2):
                rows = fut.result()
                if rows:
                    quotes.extend(rows)
        if quotes:
            used_source = "poe_ninja"

    health = {
        "status": "ok" if quotes else "fallback_catalog",
        "source": used_source if quotes else "catalog_default",
        "league": scout_league,
        "scout_divine_rate": round(scout_divine_rate, 2) if scout_divine_rate else None,
        "quoted_uniques": len(quotes),
        "ok_categories": len(ok_cats),
        "failed_categories": failed_cats[:4],
    }
    return quotes, health


def aggregate_unique_base_items(
    base_items_catalog: dict[str, Any] | None,
    live_quotes: list[dict[str, Any]] | None = None,
    prev_unique_items: list[dict[str, Any]] | None = None,
    cn_divine_rate: float | None = None,
    cn_chaos_rate: float | None = None,
) -> list[dict[str, Any]]:
    """Aggregate all POE2 Uniques by BaseType, pricing each BaseType by its highest-valued Unique.

    Excludes `Tablet` Uniques (already handled by the CN Tablets tab & Unique Tablet rules).
    """
    div_rate = float(cn_divine_rate) if (cn_divine_rate and cn_divine_rate > 0) else 600.0
    chaos_rate = float(cn_chaos_rate) if (cn_chaos_rate and cn_chaos_rate > 0) else 35.0

    # Index live quotes by unique English name (case-insensitive) and by base_en
    quote_by_u_en: dict[str, dict[str, Any]] = {}
    quote_by_base_en: dict[str, dict[str, Any]] = {}
    for q in live_quotes or []:
        if not isinstance(q, dict):
            continue
        uk = str(q.get("u_en") or "").strip().lower()
        if not uk:
            continue
        prev_q = quote_by_u_en.get(uk)
        if prev_q is None or float(q.get("price_e") or 0) > float(prev_q.get("price_e") or 0):
            quote_by_u_en[uk] = q
        bk = str(q.get("base_en") or "").strip().lower()
        if bk:
            prev_bq = quote_by_base_en.get(bk)
            if prev_bq is None or float(q.get("price_e") or 0) > float(prev_bq.get("price_e") or 0):
                quote_by_base_en[bk] = q

    # Preserve previously cached quotes per unique/base if current fetch was empty/partial
    prev_u_price: dict[str, dict[str, Any]] = {}
    for row in prev_unique_items or []:
        if not isinstance(row, dict):
            continue
        for u in row.get("uniques") or []:
            if isinstance(u, dict) and u.get("u_en") and u.get("price_e") is not None:
                prev_u_price[str(u["u_en"]).strip().lower()] = u

    # Base item metadata from poe2_base_items.json
    base_meta: dict[str, dict[str, Any]] = {}
    for it in (base_items_catalog or {}).get("items") or []:
        if isinstance(it, dict) and it.get("en"):
            base_meta[str(it["en"]).strip()] = it

    by_base: dict[str, dict[str, Any]] = {}
    seen_u_keys: set[tuple[str, str]] = set()

    def _add_unique(
        base_en: str,
        base_zh: str,
        cls_en: str,
        cls_zh: str,
        raw_grp: str,
        u_en: str,
        u_zh: str,
        q_row: dict[str, Any] | None,
    ) -> None:
        if not base_en or str(cls_en or "").strip().lower() in ("tablet", "tablets", "waystones"):
            return
        if base_en.lower().startswith(ANVIL_UPGRADED_BASE_PREFIXES):
            return
        if str(u_en or "").strip().lower() in EXCLUDED_SPECIAL_UNIQUES:
            return
        dedup_k = (base_en.lower(), (u_en or u_zh).lower())
        if dedup_k in seen_u_keys:
            return
        seen_u_keys.add(dedup_k)

        grp = classify_unique_group(cls_en, raw_grp)
        bucket = by_base.get(base_en)
        if bucket is None:
            fb_tier, fb_stages = get_unique_fallback_tier_and_stages(base_en, grp)
            bucket = {
                "base_en": base_en,
                "base_zh": base_zh or base_en,
                "cls": cls_en,
                "cls_zh": cls_zh or cls_en,
                "group": grp,
                "uniques": [],
                "fallback_tier_id": fb_tier,
                "default_stages": fb_stages,
                "icon": "",
            }
            by_base[base_en] = bucket

        u_pe: float | None = None
        u_pc: float | None = None
        u_pd: float | None = None
        u_icon = ""
        u_src = "catalog_default"

        if q_row and q_row.get("price_e") is not None:
            u_pe = float(q_row["price_e"])
            u_pc = float(q_row.get("price_c") or (u_pe / chaos_rate))
            u_pd = float(q_row.get("price_d") or (u_pe / div_rate))
            u_icon = str(q_row.get("icon") or "")
            u_src = str(q_row.get("source") or "poe_ninja")
        elif u_en and u_en.lower() in prev_u_price:
            pq = prev_u_price[u_en.lower()]
            u_pe = float(pq["price_e"])
            u_pc = round(u_pe / chaos_rate, 4) if chaos_rate > 0 else float(pq.get("price_c") or 0.0)
            u_pd = round(u_pe / div_rate, 4) if div_rate > 0 else float(pq.get("price_d") or 0.0)
            u_icon = str(pq.get("icon") or "")
            u_src = str(pq.get("source") or "cached")

        bucket["uniques"].append(
            {
                "u_en": u_en,
                "u_zh": u_zh or u_en,
                "price_e": round(u_pe, 4) if u_pe is not None else None,
                "price_c": round(u_pc, 4) if u_pc is not None else None,
                "price_d": round(u_pd, 4) if u_pd is not None else None,
                "icon": u_icon,
                "source": u_src,
            }
        )

    # 1. Seed all cataloged Uniques from poe2_base_items.json
    for row in (base_items_catalog or {}).get("uniques") or []:
        if not isinstance(row, dict):
            continue
        base_en = str(row.get("en") or "").strip()
        if not base_en:
            continue
        u_en = str(row.get("u_en") or "").strip()
        u_zh = str(row.get("u_zh") or "").strip()
        q_row = quote_by_u_en.get(u_en.lower()) if u_en else quote_by_base_en.get(base_en.lower())
        if not u_en and q_row and q_row.get("u_en"):
            u_en = str(q_row["u_en"]).strip()
        _add_unique(
            base_en=base_en,
            base_zh=str(row.get("zh") or base_en).strip(),
            cls_en=str(row.get("cls") or "").strip(),
            cls_zh=str(row.get("cls_zh") or "").strip(),
            raw_grp=str(row.get("grp") or "").strip(),
            u_en=u_en,
            u_zh=u_zh,
            q_row=q_row,
        )

    # 2. Add any brand-new Uniques from live quotes not yet in local poe2_base_items.json
    catalog_u_ens = {
        str(row.get("u_en") or "").strip().lower()
        for row in ((base_items_catalog or {}).get("uniques") or [])
        if isinstance(row, dict) and row.get("u_en")
    }
    for uk, q_row in quote_by_u_en.items():
        if uk in catalog_u_ens:
            continue
        base_en = str(q_row.get("base_en") or "").strip()
        if not base_en:
            continue
        bm = base_meta.get(base_en) or {}
        _add_unique(
            base_en=base_en,
            base_zh=str(bm.get("zh") or base_en).strip(),
            cls_en=str(bm.get("cls") or "").strip(),
            cls_zh=str(bm.get("cls_zh") or "").strip(),
            raw_grp=str(bm.get("grp") or q_row.get("group_hint") or "").strip(),
            u_en=str(q_row.get("u_en") or "").strip(),
            u_zh=str(q_row.get("u_en") or "").strip(),
            q_row=q_row,
        )

    # 3. Ensure every curated chase base exists even if catalog omitted a generic base (e.g. "Ring")
    for chase_base in (LIMITED_UNIQUE_BASES | SUPER_UNIQUE_BASES | JEWEL_UNIQUE_BASES | RARE_UNIQUE_BASES):
        if chase_base in by_base:
            continue
        bm = base_meta.get(chase_base) or {}
        cls_en = str(bm.get("cls") or ("Jewels" if chase_base in JEWEL_UNIQUE_BASES else "Rings" if "Ring" in chase_base else "")).strip()
        if cls_en.lower() in ("tablet", "tablets"):
            continue
        _add_unique(
            base_en=chase_base,
            base_zh=str(bm.get("zh") or chase_base).strip(),
            cls_en=cls_en,
            cls_zh=str(bm.get("cls_zh") or cls_en).strip(),
            raw_grp=str(bm.get("grp") or ("珠宝" if chase_base in JEWEL_UNIQUE_BASES else "")).strip(),
            u_en="",
            u_zh=f"{str(bm.get('zh') or chase_base).strip()}传奇",
            q_row=None,
        )

    # 4. Finalize each BaseType bucket with max price, top chase unique, and deterministic sorting
    tier_sort_weight = {
        "utier_d30": 18000.0,
        "utier_d10": 6000.0,
        "utier_d1": 600.0,
        "utier_c1": 35.0,
        "utier_low": 0.0,
        "tier_d100": 60000.0,
        "tier_d30": 18000.0,
        "tier_d10": 6000.0,
        "tier_d1": 600.0,
        "tier_c1": 35.0,
        "tier_low": 0.0,
    }
    group_idx = {g: i for i, g in enumerate(UNIQUE_GROUP_ORDER)}

    result: list[dict[str, Any]] = []
    for bucket in by_base.values():
        u_list = bucket["uniques"]
        u_list.sort(key=lambda u: (-(u["price_e"] if u["price_e"] is not None else -1.0), u["u_zh"]))
        top = u_list[0]
        priced = [u for u in u_list if u["price_e"] is not None]
        if priced:
            best = priced[0]
            bucket["price_e"] = best["price_e"]
            bucket["price_c"] = best["price_c"]
            bucket["price_d"] = best["price_d"]
            bucket["source"] = best["source"]
        else:
            bucket["price_e"] = None
            bucket["price_c"] = None
            bucket["price_d"] = None
            bucket["source"] = "catalog_default"

        bucket["top_unique_zh"] = top["u_zh"]
        bucket["top_unique_en"] = top["u_en"]
        bucket["unique_count"] = len(u_list)
        bucket["icon"] = next((u["icon"] for u in u_list if u.get("icon")), "")
        result.append(bucket)

    result.sort(
        key=lambda b: (
            group_idx.get(b["group"], 99),
            -(b["price_e"] if b["price_e"] is not None else tier_sort_weight.get(b["fallback_tier_id"], 0.0)),
            b["base_zh"],
        )
    )
    return result
