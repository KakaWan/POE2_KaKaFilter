"""Domain constants, dropdown enums, and default configuration schemas for KaKa Filter."""

from __future__ import annotations

BRAND_NAME_ZH = "卡卡过滤"
BRAND_NAME_EN = "KaKa Filter"
SOUND_DIR_NAME = "卡卡音效"
SUPPORTED_AUDIO_EXTENSIONS: tuple[str, ...] = (".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac", ".wma")
PRICE_API_URL = "https://poecurrency.top/api/summary?version=2"
TABLET_API_BASE = "http://125.122.32.215:2083"
PRICE_COOLDOWN_SECONDS = 5
MAX_STAGES = 10
BUILTIN_STAGE_IDS = ("campaign", "endgame", "late", "speed", "mf")

DEFAULT_DATA_SOURCES = {
    "enable_cn_whole_tablets": True,
    "enable_cn_tablet_affixes": True,
    "enable_intl_fallback": True,
    "tablet_api_base": TABLET_API_BASE,
    "intl_league": "auto",
    "tablet_affix_min_price": 20.0,
    "tablet_affix_min_unit": "e",
}

# Known client BaseType renames where market API still reports legacy English names
BASE_TYPE_ALIASES: dict[str, str] = {
    "Crimson Leather": "Sanguar Thread",
    "Crimson Copper": "Sanguar Resin",
    "Crimson Silver": "Sanguar Oil",
}

VOICE_LEVEL_OPTIONS: tuple[str, ...] = ("jackpot", "ultra", "high", "mid", "low")

# Fixed POE2 filter dropdown options (prevents free-text typos in the UI)
DROPDOWN_OPTIONS = {
    "actions": ["Show", "Hide"],
    "rule_price_modes": ["auto", "stage_default", "fixed_show", "fixed_hide"],
    "item_override_modes": ["auto", "fixed_show", "fixed_hide", "pin_tier"],
    "price_units": ["e", "c", "d"],
    "voice_levels": list(VOICE_LEVEL_OPTIONS),
    "minimap_sizes": ["", "0", "1", "2"],
    "minimap_colors": [
        "",
        "Red",
        "Pink",
        "Purple",
        "Orange",
        "Yellow",
        "Green",
        "Cyan",
        "Blue",
        "White",
        "Grey",
        "Brown",
    ],
    "minimap_shapes": [
        "",
        "Star",
        "Diamond",
        "Circle",
        "Square",
        "Triangle",
        "Hexagon",
        "Cross",
        "Moon",
        "Raindrop",
        "Kite",
        "Pentagon",
        "UpsideDownHouse",
    ],
    "play_effects": [
        "",
        "Red",
        "Pink",
        "Purple",
        "Orange",
        "Yellow",
        "Green",
        "Cyan",
        "Blue",
        "White",
        "Grey",
        "Brown",
        "Red Temp",
        "Pink Temp",
        "Purple Temp",
        "Orange Temp",
        "Yellow Temp",
        "Green Temp",
        "Cyan Temp",
        "Blue Temp",
        "White Temp",
        "Grey Temp",
        "Brown Temp",
    ],
    "font_sizes": list(range(0, 101)),
    "max_stages": MAX_STAGES,
}

# Five filter stages for KaKa Filter
DEFAULT_STAGES = [
    {
        "id": "campaign",
        "order": 1,
        "name_zh": "剧情",
        "name_en": "Campaign",
        "filename": "卡卡过滤[1].剧情.filter",
        "enabled": True,
        "min_price": 0.0,
        "min_price_unit": "e",
        "hide_below_min": False,
        "description_zh": "开荒与主线推进阶段：保留开荒装备、低级通货、药剂与全部高价物品提示。",
        "description_en": "Leveling & acts: keeps leveling gear, basic currency, flasks, plus dynamic high-value alerts.",
    },
    {
        "id": "endgame",
        "order": 2,
        "name_zh": "异界",
        "name_en": "Endgame",
        "filename": "卡卡过滤[2].异界.filter",
        "enabled": True,
        "min_price": 0.5,
        "min_price_unit": "e",
        "hide_below_min": False,
        "description_zh": "初入异界拓荒阶段：隐藏低级开荒杂物，按实时物价分级高亮所有有价值材料。",
        "description_en": "Early mapping: hides leveling clutter and dynamically highlights valuable drops by live price.",
    },
    {
        "id": "late",
        "order": 3,
        "name_zh": "后期",
        "name_en": "Late Game",
        "filename": "卡卡过滤[3].后期.filter",
        "enabled": True,
        "min_price": 0.5,
        "min_price_unit": "e",
        "hide_below_min": False,
        "description_zh": "中后期进阶刷图阶段：隐藏普通开荒稀有装、多余首饰/药剂/咒符与低等工匠石，热门装备收紧至物等80+、阶级4+、品质15%+，同时保留基础通货与实时高价提示。",
        "description_en": "Late-game progression: hides common rares/extra jewelry/flasks/charms and raises gear filters (ilvl 80+, Tier 4+, Quality 15%+) while keeping core currencies.",
    },
    {
        "id": "speed",
        "order": 4,
        "name_zh": "速刷",
        "name_en": "Speed Farm",
        "filename": "卡卡过滤[4].速刷.filter",
        "enabled": True,
        "min_price": 1.0,
        "min_price_unit": "e",
        "hide_below_min": True,
        "description_zh": "高效刷图阶段：隐藏低于门槛的低价材料与低端装备，专注效率与高价值掉落。",
        "description_en": "Fast mapping: hides items below the price cutoff to maximize speed while keeping valuables.",
    },
    {
        "id": "mf",
        "order": 5,
        "name_zh": "打宝",
        "name_en": "Magic Find",
        "filename": "卡卡过滤[5].打宝.filter",
        "enabled": True,
        "min_price": 5.0,
        "min_price_unit": "e",
        "hide_below_min": True,
        "description_zh": "高掉落打宝阶段：严格隐藏低价值通货与底材，仅保留高价物品、高价传奇、堆叠崇高与顶级底材。",
        "description_en": "High-rarity farming: strict filtering hiding cheap materials while keeping high-value drops, top uniques & stacks.",
    },
]

# Default dynamic price tiers (evaluated from highest value to lowest)
# Strict vibrancy & font-size progression by market value (all Divine tiers >=1D use max font 45):
#   >=100D: 至尊圣白红金 (45) | >=30D: 顶价炽红金 (45) | >=10D: 高阶霓虹紫金 (45) | >=1D: 经典耀眼鎏金 (45)
#   >=5C  : 次神圣亮青碧 (44) | >=1C : 鲜明宝蓝 (43)   | >=1E : 暖琥珀橙 (40)     | <1E : 低价石板灰 (36)
DEFAULT_PRICE_TIERS = [
    {
        "id": "tier_d100",
        "name_zh": "百神圣·至尊白红金 (>=100D)",
        "name_en": "100+ Divine T0",
        "min_value": 100.0,
        "unit": "d",
        "max_value": None,
        "max_unit": "d",
        "action": "Show",
        "text_color": "220 0 24",
        "border_color": "255 190 0",
        "background_color": "255 255 250 255",
        "font_size": 45,
        "minimap_size": "0",
        "minimap_color": "Red",
        "minimap_shape": "Star",
        "play_effect": "Red",
        "sound_mode": "keep",
        "voice_level": "jackpot",
        "sound_file": "超高价值物品.mp3",
        "sound_volume": 300,
        "disable_drop_sound": False,
    },
    {
        "id": "tier_d30",
        "name_zh": "三十神圣·顶价炽红 (>=30D)",
        "name_en": "30+ Divine Crimson Gold",
        "min_value": 30.0,
        "unit": "d",
        "max_value": None,
        "max_unit": "d",
        "action": "Show",
        "text_color": "255 240 80",
        "border_color": "255 215 48",
        "background_color": "224 18 32 255",
        "font_size": 45,
        "minimap_size": "0",
        "minimap_color": "Red",
        "minimap_shape": "Star",
        "play_effect": "Red",
        "sound_mode": "keep",
        "voice_level": "jackpot",
        "sound_file": "超高价值物品.mp3",
        "sound_volume": 300,
        "disable_drop_sound": False,
    },
    {
        "id": "tier_d10",
        "name_zh": "十神圣·高阶霓虹紫 (>=10D)",
        "name_en": "10+ Divine Neon Purple",
        "min_value": 10.0,
        "unit": "d",
        "max_value": None,
        "max_unit": "d",
        "action": "Show",
        "text_color": "255 244 168",
        "border_color": "238 140 255",
        "background_color": "124 24 212 255",
        "font_size": 45,
        "minimap_size": "0",
        "minimap_color": "Purple",
        "minimap_shape": "Star",
        "play_effect": "Purple",
        "sound_mode": "keep",
        "voice_level": "ultra",
        "sound_file": "高价值物品.mp3",
        "sound_volume": 300,
        "disable_drop_sound": False,
    },
    {
        "id": "tier_d1",
        "name_zh": "一神圣·耀眼纯金 (>=1D)",
        "name_en": "1+ Divine Pure Gold",
        "min_value": 1.0,
        "unit": "d",
        "max_value": None,
        "max_unit": "d",
        "action": "Show",
        "text_color": "20 12 0",
        "border_color": "255 255 255",
        "background_color": "255 198 18 255",
        "font_size": 45,
        "minimap_size": "0",
        "minimap_color": "Yellow",
        "minimap_shape": "Star",
        "play_effect": "Yellow",
        "sound_mode": "keep",
        "voice_level": "high",
        "sound_file": "有价值物品.mp3",
        "sound_volume": 300,
        "disable_drop_sound": False,
    },
    {
        "id": "tier_c1",
        "name_zh": "一混沌·鲜明宝蓝 (>=1C)",
        "name_en": "1+ Chaos Bright Blue",
        "min_value": 1.0,
        "unit": "c",
        "max_value": None,
        "max_unit": "c",
        "action": "Show",
        "text_color": "255 255 255",
        "border_color": "110 212 255",
        "background_color": "24 98 206 255",
        "font_size": 43,
        "minimap_size": "1",
        "minimap_color": "Blue",
        "minimap_shape": "Star",
        "play_effect": "Blue",
        "sound_mode": "keep",
        "voice_level": "mid",
        "sound_file": "有你想要的东西.mp3",
        "sound_volume": 300,
        "disable_drop_sound": False,
    },
    {
        "id": "tier_low",
        "name_zh": "低价档 (<1C)",
        "name_en": "Below 1 Chaos",
        "min_value": 0.0,
        "unit": "e",
        "max_value": None,
        "max_unit": "e",
        "action": "Show",
        "text_color": "255 244 214",
        "border_color": "224 182 96",
        "background_color": "56 44 28 242",
        "font_size": 40,
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "sound_mode": "keep",
        "voice_level": "low",
        "sound_file": "",
        "sound_volume": 300,
        "disable_drop_sound": False,
    },
]

# Core crafting / quality / socket / temple / splinter currencies that follow Jianxin's
# stage-aware rules (prominent highlight + minimap + beam + voice in Campaign/Endgame/Late,
# progressively hidden in Speed/MF) instead of being weakened into <1C tier_low.
STAGE_AWARE_UTILITY_CURRENCY_BASETYPES: frozenset[str] = frozenset(
    {
        # Core crafting & utility orbs
        "Orb of Chance",
        "Orb of Alchemy",
        "Vaal Orb",
        "Exalted Orb",
        "Greater Exalted Orb",
        "Perfect Orb of Transmutation",
        "Greater Regal Orb",
        "Greater Orb of Augmentation",
        "Greater Orb of Transmutation",
        "Regal Orb",
        "Greater Jeweller's Orb",
        "Lesser Jeweller's Orb",
        "Artificer's Orb",
        "Arcanist's Etcher",
        "Gemcutter's Prism",
        "Glassblower's Bauble",
        "Armourer's Scrap",
        "Blacksmith's Whetstone",
        # Vaal / Temple currencies (神庙)
        "Vaal Cultivation Orb",
        "Core Destabiliser",
        "Vaal Catalysing Infuser",
        "Vaal Armourer's Infuser",
        "Vaal Blacksmith's Infuser",
        "Vaal Arcanist's Infuser",
        "Ancient Infuser",
        "Architect's Orb",
        "Orb of Extraction",
        "Crystallised Corruption",
        "Vaal Siphoner",
        # Functional splinters, fragments & Verisium
        "Simulacrum Splinter",
        "Breach Splinter",
        "Call of the Shadows",
        "Verisium",
    }
)

# Multi-BaseType built-in rules whose items also follow Jianxin's stage-aware highlight rules
STAGE_AWARE_UTILITY_RULE_IDS: frozenset[str] = frozenset(
    {
        "rule_0003",  # 赛季通货
        "rule_0121",  # 溶剂
        "rule_0125",  # 传奇维金(高阶)
        "rule_0126",  # 传奇维金(常规)
        "rule_0127",  # 卓越维金
    }
)

# Track-A: 12 collective material families whose voice is 100% synchronized with live Price Tiers
# (5-tier unified scheme: jackpot=极品* / ultra=超级* / high=高价* / mid=优质* / low=基础*).
# Items in these categories no longer depend on static third-party 4-tier lists, so visual tier
# and spoken voice level stay 100% aligned across market swings and future leagues.
VALUE_TIERED_VOICE_CATEGORIES: frozenset[str] = frozenset(
    {
        "精华",
        "符文",
        "凝视",
        "渡鸦之触",
        "灵核",
        "圣典",
        "雕像",
        "预兆",
        "液化情感",
        "催化剂",
        "深渊通货",
        "血脉辅助宝石",
        "合金通货",
        "星辉矿石",
        "征服者通货",
    }
)


def _make_5tier_sounds(stem: str) -> dict[str, str]:
    return {
        "jackpot": f"极品{stem}.mp3",
        "ultra": f"超级{stem}.mp3",
        "high": f"高价{stem}.mp3",
        "mid": f"优质{stem}.mp3",
        "low": f"{stem}.mp3",
    }


# Unified 5-tier category sound matrix (files inside 卡卡音效/).
# Note: "通货仓库" is intentionally omitted so unknown/new currencies without an exact item-name
# sound fall back to the price tier's value voice (超高价值物品/高价值物品/有价值物品/有你想要的东西)
# rather than falsely announcing "神圣石".
CATEGORY_DEFAULT_SOUNDS: dict[str, dict[str, str]] = {
    "催化剂": _make_5tier_sounds("催化剂"),
    "先驱徽记": {"jackpot": "传奇先驱石板.mp3", "ultra": "传奇先驱石板.mp3", "high": "传奇先驱石板.mp3", "mid": "先驱石板.mp3", "low": "先驱石板.mp3"},
    "凝视": _make_5tier_sounds("符文"),
    "合金通货": _make_5tier_sounds("合金"),
    "圣典": _make_5tier_sounds("灵核"),
    "地图碎片": {"jackpot": "裂隙碎片.mp3", "ultra": "裂隙碎片.mp3", "high": "裂隙碎片.mp3", "mid": "裂隙碎片.mp3", "low": "裂隙碎片.mp3"},
    "征服者通货": _make_5tier_sounds("赛季通货"),
    "星辉矿石": _make_5tier_sounds("星辉矿石"),
    "液化情感": _make_5tier_sounds("液化情感"),
    "深渊通货": _make_5tier_sounds("骨骸"),
    "渡鸦之触": _make_5tier_sounds("符文"),
    "溶剂": {"jackpot": "完美溶剂.mp3", "ultra": "完美溶剂.mp3", "high": "完美溶剂.mp3", "mid": "溶剂.mp3", "low": "溶剂.mp3"},
    "灵核": _make_5tier_sounds("灵核"),
    "神庙通货": _make_5tier_sounds("赛季通货"),
    "秘术溶剂": {"jackpot": "秘术溶剂.mp3", "ultra": "秘术溶剂.mp3", "high": "秘术溶剂.mp3", "mid": "秘术溶剂.mp3", "low": "秘术溶剂.mp3"},
    "符文": _make_5tier_sounds("符文"),
    "精华": _make_5tier_sounds("精华"),
    "血脉辅助宝石": _make_5tier_sounds("血脉宝石"),
    "雕像": _make_5tier_sounds("雕像"),
    "预兆": _make_5tier_sounds("预兆"),
}

def infer_poe2_item_class(engname: str, category: str = "") -> str:
    """Infer the exact POE2 filter Class for a market item by its English BaseType and category."""
    eng = (engname or "").strip()
    low = eng.lower()
    cat = (category or "").strip()

    if "reliquary key" in low:
        return "Vault Keys"
    if "tablet" in low or cat in ("先驱徽记", "碑牌"):
        return "Tablet"
    if low.startswith("uncut skill gem"):
        return "Uncut Skill Gems"
    if low.startswith("uncut spirit gem"):
        return "Uncut Spirit Gems"
    if low.startswith("uncut support gem"):
        return "Uncut Support Gems"
    if low.startswith("omen of ") or cat == "预兆":
        return "Omen"
    if "logbook" in low:
        return "Expedition Logbook"
    if "waystone" in low:
        return "Waystones"
    if "barya" in low or "inscribed ultimatum" in low:
        return "Trial Coins"
    if "breachstone" in low:
        return "Map Fragments"
    if cat == "血脉辅助宝石":
        return "Support Gem"
    if (
        "rune" in low
        or "soul core" in low
        or "idol" in low
        or "thesis" in low
        or "gaze" in low
        or "raven-touched" in low
        or cat in ("符文", "灵核", "雕像", "凝视", "渡鸦之触")
    ):
        return "Augment"
    if cat == "地图碎片" or "fragment" in low or "splinter" in low or "simulacrum" in low or "invitation" in low:
        return "Map Fragments"
    return "Stackable Currency"
