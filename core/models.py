"""Domain constants, dropdown enums, and default configuration schemas for KaKa Filter."""

from __future__ import annotations

BRAND_NAME_ZH = "卡卡过滤"
BRAND_NAME_EN = "KaKa Filter"
SOUND_DIR_NAME = "卡卡音效"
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

# Fixed POE2 filter dropdown options (prevents free-text typos in the UI)
DROPDOWN_OPTIONS = {
    "actions": ["Show", "Hide"],
    "rule_price_modes": ["auto", "stage_default", "fixed_show", "fixed_hide"],
    "item_override_modes": ["auto", "fixed_show", "fixed_hide", "pin_tier"],
    "price_units": ["e", "c", "d"],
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
        "sound_file": "卡兰德的魔镜.mp3",
        "sound_volume": 300,
        "disable_drop_sound": True,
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
        "sound_file": "辛格拉的发辫.mp3",
        "sound_volume": 300,
        "disable_drop_sound": True,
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
        "sound_file": "神圣石.mp3",
        "sound_volume": 300,
        "disable_drop_sound": True,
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
        "sound_file": "神圣石.mp3",
        "sound_volume": 300,
        "disable_drop_sound": True,
    },
    {
        "id": "tier_c5",
        "name_zh": "五混沌·次神圣青碧 (>=5C)",
        "name_en": "5+ Chaos Vivid Cyan",
        "min_value": 5.0,
        "unit": "c",
        "max_value": None,
        "max_unit": "d",
        "action": "Show",
        "text_color": "255 255 255",
        "border_color": "155 255 250",
        "background_color": "0 148 188 255",
        "font_size": 44,
        "minimap_size": "0",
        "minimap_color": "Cyan",
        "minimap_shape": "Star",
        "play_effect": "Cyan",
        "sound_mode": "keep",
        "sound_file": "混沌石.mp3",
        "sound_volume": 300,
        "disable_drop_sound": True,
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
        "sound_file": "混沌石.mp3",
        "sound_volume": 300,
        "disable_drop_sound": True,
    },
    {
        "id": "tier_e1",
        "name_zh": "一崇高·暖琥珀橙 (>=1E)",
        "name_en": "1+ Exalted Warm Amber",
        "min_value": 1.0,
        "unit": "e",
        "max_value": None,
        "max_unit": "c",
        "action": "Show",
        "text_color": "255 245 220",
        "border_color": "248 164 68",
        "background_color": "128 68 18 248",
        "font_size": 40,
        "minimap_size": "1",
        "minimap_color": "Orange",
        "minimap_shape": "Circle",
        "play_effect": "Orange Temp",
        "sound_mode": "keep",
        "sound_file": "崇高石.mp3",
        "sound_volume": 260,
        "disable_drop_sound": True,
    },
    {
        "id": "tier_low",
        "name_zh": "低价档 (<1E)",
        "name_en": "Below 1 Exalted",
        "min_value": 0.0,
        "unit": "e",
        "max_value": None,
        "max_unit": "e",
        "action": "Show",
        "text_color": "186 194 206",
        "border_color": "86 94 108",
        "background_color": "24 28 34 215",
        "font_size": 36,
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "sound_mode": "none",
        "sound_file": "",
        "sound_volume": 0,
        "disable_drop_sound": False,
    },
]

# Category-level fallback alert sounds (files inside 卡卡音效/) for newly listed market items
CATEGORY_DEFAULT_SOUNDS: dict[str, dict[str, str]] = {
    "通货仓库": {"high": "神圣石.mp3", "mid": "混沌石.mp3", "low": "崇高石.mp3"},
    "催化剂": {"high": "超级催化剂.mp3", "mid": "高级催化剂.mp3", "low": "催化剂.mp3"},
    "先驱徽记": {"high": "传奇先驱石板.mp3", "mid": "先驱石板.mp3", "low": "先驱石板.mp3"},
    "凝视": {"high": "超级符文.mp3", "mid": "高级符文.mp3", "low": "符文.mp3"},
    "合金通货": {"high": "超级合金.mp3", "mid": "合金.mp3", "low": "合金.mp3"},
    "圣典": {"high": "巨灵币.mp3", "mid": "巨灵币.mp3", "low": "巨灵币.mp3"},
    "地图碎片": {"high": "裂隙碎片.mp3", "mid": "裂隙碎片.mp3", "low": "裂隙碎片.mp3"},
    "征服者通货": {"high": "赛季通货.mp3", "mid": "赛季通货.mp3", "low": "赛季通货.mp3"},
    "星辉矿石": {"high": "星辉矿石.mp3", "mid": "星辉矿石.mp3", "low": "星辉矿石.mp3"},
    "液化情感": {"high": "超级液化情感.mp3", "mid": "高级液化情感.mp3", "low": "液化情感.mp3"},
    "深渊通货": {"high": "超级骨骸.mp3", "mid": "高级骨骸.mp3", "low": "骨骸.mp3"},
    "渡鸦之触": {"high": "超级符文.mp3", "mid": "高级符文.mp3", "low": "符文.mp3"},
    "溶剂": {"high": "赛季通货.mp3", "mid": "赛季通货.mp3", "low": "赛季通货.mp3"},
    "灵核": {"high": "超级灵核.mp3", "mid": "高级灵核.mp3", "low": "灵核.mp3"},
    "神庙通货": {"high": "赛季通货.mp3", "mid": "赛季通货.mp3", "low": "赛季通货.mp3"},
    "秘术溶剂": {"high": "赛季通货.mp3", "mid": "赛季通货.mp3", "low": "赛季通货.mp3"},
    "符文": {"high": "超级符文.mp3", "mid": "高级符文.mp3", "low": "符文.mp3"},
    "精华": {"high": "超级精华.mp3", "mid": "高级精华.mp3", "low": "精华.mp3"},
    "血脉辅助宝石": {"high": "超级血脉宝石.mp3", "mid": "高级血脉宝石.mp3", "low": "血脉宝石.mp3"},
    "雕像": {"high": "超级雕像.mp3", "mid": "高级雕像.mp3", "low": "雕像.mp3"},
    "预兆": {"high": "超级预兆.mp3", "mid": "高级预兆.mp3", "low": "预兆.mp3"},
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
