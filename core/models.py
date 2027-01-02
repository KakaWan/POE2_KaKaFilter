"""Domain constants, dropdown enums, and default configuration schemas for KaKa Filter."""

from __future__ import annotations

from typing import Any

BRAND_NAME_ZH = "卡卡过滤"
BRAND_NAME_EN = "KaKa Filter"
APP_VERSION = "0.4.1"
GITHUB_REPO_OWNER = "KakaWan"
GITHUB_REPO_NAME = "POE2_KaKaFilter"
GITHUB_REPO_URL = f"https://github.com/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}"
GITHUB_RELEASES_URL = f"{GITHUB_REPO_URL}/releases"
GITHUB_LATEST_API_URL = f"https://api.github.com/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/releases/latest"
DEFAULT_APP_UPDATE = {
    "auto_check_on_startup": True,
    "download_dir": "auto",
    "ignored_version": "",
}
SOUND_DIR_NAME = "卡卡音效"
SUPPORTED_AUDIO_EXTENSIONS: tuple[str, ...] = (".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac", ".wma")
PRICE_API_URL = "https://poecurrency.top/api/summary?version=2"
TABLET_API_BASE = "http://125.122.32.215:2083"
PRICE_COOLDOWN_SECONDS = 5
DEFAULT_IDLE_TIMEOUT_MINUTES = 30
MAX_STAGES = 10
BUILTIN_STAGE_IDS = ("campaign", "endgame", "late", "speed", "mf", "price_only")

DEFAULT_DATA_SOURCES = {
    "enable_cn_whole_tablets": True,
    "enable_cn_tablet_affixes": True,
    "enable_intl_fallback": True,
    "tablet_api_base": TABLET_API_BASE,
    "intl_league": "auto",
    "tablet_affix_min_price": 20.0,
    "tablet_affix_min_unit": "e",
}

# Retired in v20: live per-stage & per-category price cutoffs natively auto-show any item whose
# live price rises >= cutoff without conflicting with high cutoffs (e.g. >= 2C / 5C).
# Retained disabled for backwards import compatibility only.
DEFAULT_HIGH_VALUE_AUTO_SHOW = {
    "enabled": False,
    "min_price": 1.0,
    "min_price_unit": "c",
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
    "item_override_modes": ["auto", "stage_select", "fixed_hide", "fixed_show", "pin_tier"],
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
        "min_price": 0.0,
        "min_price_unit": "e",
        "hide_below_min": False,
        "description_zh": "初入异界拓荒阶段：默认门槛 0E（全部通货材料均显示），隐藏低级开荒杂装并按实时物价高亮。",
        "description_en": "Early mapping: 0E cutoff (shows all currency/materials), hides leveling clutter and highlights drops by live price.",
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
        "hide_below_min": True,
        "description_zh": "中后期进阶刷图阶段：实时隐藏低于 0.5E 的杂物材料，白/蓝顶级底材 78+、稀有装备 75+、药剂品质 15%+，保留核心功能通货。",
        "description_en": "Late-game progression: live-hides materials below 0.5E, sets top white/magic bases to ilvl 78+, rare gear 75+, flask quality 15%+, keeping core orbs.",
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
        "description_zh": "高效刷图阶段：实时隐藏低于 1E 的低价材料（碎片成堆掉落自动保留），保留核心功能通货与高价值掉落。",
        "description_en": "Fast mapping: live-hides materials below 1E (stacked splinters protected), keeping core utility orbs & high-value drops.",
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
        "description_zh": "高掉落打宝阶段：实时隐藏低于 5E 的廉价材料（碎片成堆掉落自动保留），保留高价物品、机会石、瓦尔宝珠、堆叠崇高与顶级底材。",
        "description_en": "High-rarity farming: live-hides materials below 5E (stacked splinters protected), keeping valuables, Chance/Vaal, Exalted stacks & top bases.",
    },
    {
        "id": "price_only",
        "order": 6,
        "name_zh": "纯价格",
        "name_en": "Pure Price",
        "filename": "卡卡过滤[6].纯价格.filter",
        "enabled": True,
        "min_price": 1.0,
        "min_price_unit": "c",
        "hide_below_min": True,
        "strict_price_currency": True,
        "description_zh": "纯价格过滤阶段：通货与材料强制全部按本阶段价格门槛过滤（不支持通货单品开关），装备与基础规则及自定义规则正常支持阶段开关。",
        "description_en": "Strict pure-price currency stage: all currency & materials obey ONLY this stage's price cutoff (per-currency toggles locked), while Gear & Base Rules and custom rules remain fully editable.",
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
        "text_color": "235 244 252",
        "border_color": "148 184 214",
        "background_color": "32 42 54 240",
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

# Dedicated Unique Equipment price tiers (4 tiers, Burnt-Orange / Copper-Gold Unique visual family,
# completely independent from Currency tiers; EVERY tier plays a matching Unique alert voice).
DEFAULT_UNIQUE_TIERS = [
    {
        "id": "utier_d10",
        "name_zh": "超级传奇 (>=10D)",
        "name_en": "10+ Divine Super Unique",
        "min_value": 10.0,
        "unit": "d",
        "max_value": None,
        "max_unit": "d",
        "action": "Show",
        "text_color": "255 250 232",
        "border_color": "255 212 92",
        "background_color": "182 68 8 255",
        "font_size": 45,
        "minimap_size": "0",
        "minimap_color": "Orange",
        "minimap_shape": "Star",
        "play_effect": "Orange",
        "sound_mode": "keep",
        "voice_level": "ultra",
        "sound_file": "超级传奇.mp3",
        "sound_volume": 300,
        "disable_drop_sound": False,
    },
    {
        "id": "utier_d1",
        "name_zh": "高级传奇 (>=1D)",
        "name_en": "1+ Divine High Unique",
        "min_value": 1.0,
        "unit": "d",
        "max_value": None,
        "max_unit": "d",
        "action": "Show",
        "text_color": "255 232 192",
        "border_color": "255 168 56",
        "background_color": "128 42 8 250",
        "font_size": 44,
        "minimap_size": "0",
        "minimap_color": "Orange",
        "minimap_shape": "Hexagon",
        "play_effect": "Orange",
        "sound_mode": "keep",
        "voice_level": "high",
        "sound_file": "高级传奇.mp3",
        "sound_volume": 300,
        "disable_drop_sound": False,
    },
    {
        "id": "utier_c1",
        "name_zh": "进阶传奇 (>=1C)",
        "name_en": "1+ Chaos Mid Unique",
        "min_value": 1.0,
        "unit": "c",
        "max_value": None,
        "max_unit": "c",
        "action": "Show",
        "text_color": "250 184 114",
        "border_color": "226 126 42",
        "background_color": "72 28 8 246",
        "font_size": 42,
        "minimap_size": "1",
        "minimap_color": "Brown",
        "minimap_shape": "Circle",
        "play_effect": "Brown Temp",
        "sound_mode": "keep",
        "voice_level": "mid",
        "sound_file": "进阶传奇.mp3",
        "sound_volume": 300,
        "disable_drop_sound": False,
    },
    {
        "id": "utier_low",
        "name_zh": "普通传奇 (<1C)",
        "name_en": "Regular Unique (<1C)",
        "min_value": 0.0,
        "unit": "e",
        "max_value": None,
        "max_unit": "e",
        "action": "Show",
        "text_color": "224 118 42",
        "border_color": "146 76 28",
        "background_color": "22 12 8 232",
        "font_size": 39,
        "minimap_size": "2",
        "minimap_color": "Brown",
        "minimap_shape": "Circle",
        "play_effect": "",
        "sound_mode": "keep",
        "voice_level": "low",
        "sound_file": "传奇装备.mp3",
        "sound_volume": 300,
        "disable_drop_sound": False,
    },
]

# Track-B standalone & alias sound mappings so removing redundant currency rules from
# "装备与基础规则" NEVER loses a single exclusive item voice (e.g. 奥术师的刻具 -> 奥术师的铭刻.mp3).
KNOWN_ITEM_SOUNDS: dict[str, str] = {
    "Arcanist's Etcher": "奥术师的铭刻.mp3",
    "Greater Jeweller's Orb": "高等工匠石.mp3",
    "Lesser Jeweller's Orb": "低等工匠石.mp3",
    "Chance Shard": "机会石碎片.mp3",
    "Yugul's Orb of Sacrifice": "献祭宝珠.mp3",
    "Kamasa's Orb of Sacrifice": "献祭宝珠.mp3",
    "Yaomac's Orb of Sacrifice": "献祭宝珠.mp3",
    "Kopec's Orb of Sacrifice": "献祭宝珠.mp3",
    "Vaal Catalysing Infuser": "瓦尔注能装置.mp3",
    "Vaal Armourer's Infuser": "瓦尔注能装置.mp3",
    "Vaal Blacksmith's Infuser": "瓦尔注能装置.mp3",
    "Vaal Arcanist's Infuser": "瓦尔注能装置.mp3",
    "Simulacrum Splinter": "拟像裂片.mp3",
    "Blazing Flux": "溶剂.mp3",
    "Chilling Flux": "溶剂.mp3",
    "Crackling Flux": "溶剂.mp3",
    "Void Flux": "溶剂.mp3",
    **{f"Thaumaturgic Flux (Level {lvl})": "秘术溶剂.mp3" for lvl in range(5, 21)},
    "Olroth's Crest of the Sun": "传奇维金.mp3",
    "Uhtred's Crest of the Chalice": "传奇维金.mp3",
    "Medved's Crest of the Circle": "传奇维金.mp3",
    "Vorana's Crest of the Scythe": "传奇维金.mp3",
    "Cowardly Fate": "致命贪婪碎片.mp3",
    "Deadly Fate": "致命贪婪碎片.mp3",
    "Victorious Fate": "致命贪婪碎片.mp3",
    "Ancient Crisis Fragment": "巅峰危机碎片.mp3",
    "Faded Crisis Fragment": "巅峰危机碎片.mp3",
    "Weathered Crisis Fragment": "巅峰危机碎片.mp3",
    "Sevira's First Signet": "地图碎片.mp3",
    "Sevira's Second Signet": "地图碎片.mp3",
    "Sevira's Third Signet": "地图碎片.mp3",
    "Origin Cradle": "起源碎片.mp3",
    "Origin Spark": "起源碎片.mp3",
    "Origin Core": "起源碎片.mp3",
    "Twilight Reliquary Key": "圣物厅钥匙.mp3",
    "Call of the Shadows": "暗影呼唤.mp3",
    "An Audience with the King": "谒王之约.mp3",
    "Head of the King": "君王之颅.mp3",
    "The Triskelion Reforged": "重铸三耀之火.mp3",
    "Raven's Reflection": "渡鸦倒影.mp3",
    "Breachlord Sac": "裂隙领主圣器.mp3",
    "Kulemak's Invitation": "库勒马克之邀.mp3",
    "Cryptic Key": "神秘钥匙.mp3",
    "Expedition Logbook": "先祖秘藏日志.mp3",
    "Exceptional Verisium": "卓越维金.mp3",
    "Liquid Verisium": "卓越维金.mp3",
    "Mutated Verisium": "卓越维金.mp3",
    "Corrupted Verisium": "卓越维金.mp3",
    "Founders Verisium": "卓越维金.mp3",
    "Lavish Wombgift": "孕育赠礼.mp3",
    "Ornate Wombgift": "孕育赠礼.mp3",
    "Banded Wombgift": "孕育赠礼.mp3",
    "Signet Wombgift": "孕育赠礼.mp3",
    "Revelatory Wombgift": "孕育赠礼.mp3",
    "Primary Calamity Fragment": "巅峰危机碎片.mp3",
    "Secondary Calamity Fragment": "巅峰危机碎片.mp3",
    "Tertiary Calamity Fragment": "巅峰危机碎片.mp3",
    "Idol of Estazunti": "地图碎片.mp3",
    "Runic Splinter": "地图碎片.mp3",
    "Petition Splinter": "地图碎片.mp3",
    # [未切割的宝石] 全部 42 个等级由通货页独立管理，保留专属播报语音
    "Uncut Skill Gem (Level 20)": "超级技能宝石.mp3",
    **{f"Uncut Skill Gem (Level {lvl})": "技能宝石.mp3" for lvl in range(1, 20)},
    "Uncut Spirit Gem (Level 20)": "超级精魂宝石.mp3",
    **{f"Uncut Spirit Gem (Level {lvl})": "精魂宝石.mp3" for lvl in range(4, 20)},
    **{f"Uncut Support Gem (Level {lvl})": "辅助宝石.mp3" for lvl in range(1, 6)},
}


def _stage_ov(
    c: bool,
    e: bool,
    l: bool,
    s: bool,
    m: bool,
    min_tier_id: str = "",
) -> dict[str, Any]:
    ov: dict[str, Any] = {
        "mode": "stage_select",
        "stages": {
            "campaign": c,
            "endgame": e,
            "late": l,
            "speed": s,
            "mf": m,
        },
    }
    if min_tier_id:
        ov["min_tier_id"] = min_tier_id
    return ov


# Single Source of Truth for multi-stage currency & material switches in "通货与材料":
# Under v20 Live-Cutoff architecture:
# - ALL pure market-priced materials (精华/符文/灵核/雕像/预兆/液化情感/催化剂/血脉辅助宝石/先驱徽记/星辉矿石/深渊通货/合金等)
#   default to live price-cutoff evaluation (`effective_cutoff = category_override ?? stage_default`; 0 = show all).
#   Rising prices automatically show and falling prices automatically hide — zero static-list staleness,
#   zero price inversions, and zero conflict with high thresholds!
# - ONLY functional utility currencies, progression shards, stack-delegated items (Verisium/Exalted),
#   and level-tiered Uncut Gems / Thaumaturgic Flux carry curated default stage overrides here.
DEFAULT_MARKET_STAGE_OVERRIDES: dict[str, dict[str, Any]] = {
    # [通货仓库] 全5阶段显示 + 核心实用通货保底高亮 (3项)
    "Orb of Chance": _stage_ov(True, True, True, True, True, "tier_c1"),  # 机会石
    "Vaal Orb": _stage_ov(True, True, True, True, True, "tier_c1"),  # 瓦尔宝珠
    "Greater Exalted Orb": _stage_ov(True, True, True, True, True, "tier_c1"),  # 高级崇高石
    # [通货仓库] 1~4阶段显示，打宝隐藏 (剧/异/后/速) (7项)
    "Chance Shard": _stage_ov(True, True, True, True, False),  # 机会石碎片
    "Greater Regal Orb": _stage_ov(True, True, True, True, False),  # 高级富豪石
    "Orb of Alchemy": _stage_ov(True, True, True, True, False, "tier_c1"),  # 点金石
    "Exalted Orb": _stage_ov(True, True, True, True, False, "tier_c1"),  # 崇高石
    "Regal Orb": _stage_ov(True, True, True, True, False),  # 富豪石
    "Greater Orb of Transmutation": _stage_ov(True, True, True, True, False),  # 高级蜕变石
    "Greater Orb of Augmentation": _stage_ov(True, True, True, True, False),  # 高级增幅石
    # [通货仓库] 1~3阶段显示，速刷/打宝隐藏 (剧/异/后) (9项)
    "Arcanist's Etcher": _stage_ov(True, True, True, False, False),  # 奥术师的铭刻
    "Armourer's Scrap": _stage_ov(True, True, True, False, False),  # 护甲片
    "Artificer's Orb": _stage_ov(True, True, True, False, False),  # 巧匠石
    "Blacksmith's Whetstone": _stage_ov(True, True, True, False, False),  # 磨刀石
    "Gemcutter's Prism": _stage_ov(True, True, True, False, False),  # 宝石匠的棱镜
    "Glassblower's Bauble": _stage_ov(True, True, True, False, False),  # 玻璃弹珠
    "Greater Jeweller's Orb": _stage_ov(True, True, True, False, False),  # 高等工匠石
    "Orb of Augmentation": _stage_ov(True, True, True, False, False),  # 增幅石
    "Orb of Transmutation": _stage_ov(True, True, True, False, False),  # 蜕变石
    # [通货仓库] 1~2阶段显示，后期起隐藏 (剧/异) (1项)
    "Lesser Jeweller's Orb": _stage_ov(True, True, False, False, False),  # 低等工匠石
    # [通货仓库] 仅剧情显示，异界起隐藏 (剧) (4项 · 全部碎片与知识卷轴剧情全程可见)
    "Scroll of Wisdom": _stage_ov(True, False, False, False, False),  # 知识卷轴
    "Transmutation Shard": _stage_ov(True, False, False, False, False),  # 蜕变石碎片
    "Artificer's Shard": _stage_ov(True, False, False, False, False),  # 巧匠石碎片
    "Regal Shard": _stage_ov(True, False, False, False, False),  # 富豪石碎片
    # [次级符文] 全部 15 种次级符文默认仅剧情阶段打开，异界起自动隐藏 (10000)
    "Lesser Desert Rune": _stage_ov(True, False, False, False, False),  # 次级沙漠符文
    "Lesser Glacial Rune": _stage_ov(True, False, False, False, False),  # 次级冰川符文
    "Lesser Storm Rune": _stage_ov(True, False, False, False, False),  # 次级风暴符文
    "Lesser Iron Rune": _stage_ov(True, False, False, False, False),  # 次级钢铁符文
    "Lesser Body Rune": _stage_ov(True, False, False, False, False),  # 次级身躯符文
    "Lesser Mind Rune": _stage_ov(True, False, False, False, False),  # 次级心灵符文
    "Lesser Rebirth Rune": _stage_ov(True, False, False, False, False),  # 次级重生符文
    "Lesser Inspiration Rune": _stage_ov(True, False, False, False, False),  # 次级启迪符文
    "Lesser Stone Rune": _stage_ov(True, False, False, False, False),  # 次级磐石符文
    "Lesser Robust Rune": _stage_ov(True, False, False, False, False),  # 次级健壮符文
    "Lesser Adept Rune": _stage_ov(True, False, False, False, False),  # 次级行家符文
    "Lesser Resolve Rune": _stage_ov(True, False, False, False, False),  # 次级坚毅符文
    "Lesser Ward Rune": _stage_ov(True, False, False, False, False),  # 次级结界符文
    "Lesser Charging Rune": _stage_ov(True, False, False, False, False),  # 次级充能符文
    "Lesser Vision Rune": _stage_ov(True, False, False, False, False),  # 次级幻象符文
    # [符文] 常规/高级/结界/完美/远古符文默认阶段过滤
    "Adept Rune": _stage_ov(True, True, True, True, False),  # 行家符文 (11110)
    "Ancient Rune of Animosity": _stage_ov(True, True, True, False, False),  # 憎恨之远古符文
    "Ancient Rune of Detonation": _stage_ov(True, True, True, False, False),  # 引爆之远古符文
    "Ancient Rune of Prowess": _stage_ov(True, True, True, False, False),  # 英勇之远古符文
    "Body Rune": _stage_ov(True, True, True, False, False),  # 身躯符文
    "Greater Adept Rune": _stage_ov(True, True, True, False, False),  # 高级行家符文
    "Greater Body Rune": _stage_ov(True, True, True, False, False),  # 高级身躯符文
    "Greater Charging Rune": _stage_ov(True, True, True, False, False),  # 高级充能符文
    "Greater Resolve Rune": _stage_ov(True, True, True, False, False),  # 高级坚毅符文
    "Greater Vision Rune": _stage_ov(True, True, True, False, False),  # 高级幻象符文
    "Iron Rune": _stage_ov(True, True, True, False, False),  # 钢铁符文
    "Lady Hestra's Rune of Winter": _stage_ov(True, True, True, False, False),  # 赫丝特拉女士的寒冬符文
    "Robust Rune": _stage_ov(True, True, True, False, False),  # 健壮符文
    "Stone Rune": _stage_ov(True, True, True, False, False),  # 磐石符文
    "Vision Rune": _stage_ov(True, True, True, False, False),  # 幻象符文
    "Warding Rune of Courage": _stage_ov(True, True, True, False, False),  # 勇气之结界符文
    "Warding Rune of Protection": _stage_ov(True, True, True, False, False),  # 保护之结界符文
    "Warding Rune of Symbiosis": _stage_ov(True, True, True, False, False),  # 共生之结界符文
    # [次级精华] 全部 19 种次级精华：仅剧情/异界开启，后期/速刷/打宝全部隐藏 (11000，与低等工匠石/低级秘术溶剂一致，避免国际服噪点价误显示)
    "Lesser Essence of the Body": _stage_ov(True, True, False, False, False),  # 次级身躯精华
    "Lesser Essence of the Mind": _stage_ov(True, True, False, False, False),  # 次级心灵精华
    "Lesser Essence of Enhancement": _stage_ov(True, True, False, False, False),  # 次级强化精华
    "Lesser Essence of Abrasion": _stage_ov(True, True, False, False, False),  # 次级磨蚀精华
    "Lesser Essence of Flames": _stage_ov(True, True, False, False, False),  # 次级烈焰精华
    "Lesser Essence of Insulation": _stage_ov(True, True, False, False, False),  # 次级绝缘精华
    "Lesser Essence of Ice": _stage_ov(True, True, False, False, False),  # 次级冰霜精华
    "Lesser Essence of Thawing": _stage_ov(True, True, False, False, False),  # 次级熔解精华
    "Lesser Essence of Electricity": _stage_ov(True, True, False, False, False),  # 次级电光精华
    "Lesser Essence of Grounding": _stage_ov(True, True, False, False, False),  # 次级接地精华
    "Lesser Essence of Ruin": _stage_ov(True, True, False, False, False),  # 次级摧灭精华
    "Lesser Essence of Command": _stage_ov(True, True, False, False, False),  # 次级命令精华
    "Lesser Essence of Battle": _stage_ov(True, True, False, False, False),  # 次级激战精华
    "Lesser Essence of Sorcery": _stage_ov(True, True, False, False, False),  # 次级魔法精华
    "Lesser Essence of Haste": _stage_ov(True, True, False, False, False),  # 次级急速精华
    "Lesser Essence of Alacrity": _stage_ov(True, True, False, False, False),  # 次级迅捷精华
    "Lesser Essence of the Infinite": _stage_ov(True, True, False, False, False),  # 次级永恒精华
    "Lesser Essence of Seeking": _stage_ov(True, True, False, False, False),  # 次级寻觅精华
    "Lesser Essence of Opulence": _stage_ov(True, True, False, False, False),  # 次级丰裕精华
    # [惊悸迷雾] 稀释液化默认阶段过滤
    "Diluted Liquid Ire": _stage_ov(True, True, False, False, False),  # 稀释的液化愤怒 (11000)
    "Ancient Diluted Liquid Greed": _stage_ov(True, True, True, False, False),  # 远古稀释的液化贪婪 (11100)
    "Ancient Diluted Liquid Ire": _stage_ov(True, True, True, False, False),  # 远古稀释的液化愤怒 (11100)
    # [驱灵仪式] 预兆默认阶段过滤
    "Omen of Answered Prayers": _stage_ov(True, True, True, True, False),  # 有求必应预兆 (11110)
    "Omen of Dextral Exaltation": _stage_ov(True, True, True, True, False),  # 右旋崇高预兆 (11110)
    "Omen of Homogenising Coronation": _stage_ov(True, True, True, True, False),  # 同质化加冕预兆 (11110)
    "Omen of Homogenising Exaltation": _stage_ov(True, True, True, True, False),  # 同质化崇高预兆 (11110)
    "Omen of Corruption": _stage_ov(True, True, True, True, False),  # 腐化预兆 (11110)
    "Omen of Bartering": _stage_ov(True, True, True, False, False),  # 互换预兆 (11100)
    "Omen of Greater Exaltation": _stage_ov(True, True, True, False, False),  # 强效崇高预兆 (11100)
    "Omen of Refreshment": _stage_ov(True, True, True, False, False),  # 恢复预兆 (11100)
    # [未切割的宝石] 按等级区分阶段：
    # - 技能宝石：剧情/异界全开，后期/速刷/打宝只开 19 级以上 (19~20级全显，1~18级仅剧情/异界)
    # - 精魂宝石：剧情/异界全开，后期/速刷/打宝只开 18 级以上 (18~20级全显，4~17级仅剧情/异界)
    # - 辅助宝石：1~5 级剧情~速刷开启，打宝隐藏
    **{
        f"Uncut Skill Gem (Level {lvl})": _stage_ov(True, True, True, True, True)
        for lvl in range(19, 21)
    },
    **{
        f"Uncut Skill Gem (Level {lvl})": _stage_ov(True, True, False, False, False)
        for lvl in range(1, 19)
    },
    **{
        f"Uncut Spirit Gem (Level {lvl})": _stage_ov(True, True, True, True, True)
        for lvl in range(18, 21)
    },
    **{
        f"Uncut Spirit Gem (Level {lvl})": _stage_ov(True, True, False, False, False)
        for lvl in range(4, 18)
    },
    **{
        f"Uncut Support Gem (Level {lvl})": _stage_ov(True, True, True, True, False)
        for lvl in range(1, 6)
    },
    # [秘术溶剂] 对齐剑心 #122/#123：20级默认全显；5~19级仅剧情/异界显示，后期起隐藏 (11000)
    **{
        f"Thaumaturgic Flux (Level {lvl})": _stage_ov(True, True, False, False, False)
        for lvl in range(5, 20)
    },
    # [合金通货] 维金 (11100，速刷/打宝由维金堆叠规则优先接管)
    "Verisium": _stage_ov(True, True, True, False, False),  # 维金
}

# Legacy v13~v19 static pure-market material stage defaults, used ONLY by v20 migration to release
# untouched static material entries back to live price cutoffs without ever overwriting user edits.
LEGACY_STATIC_MATERIAL_STAGE_OVERRIDES: dict[str, dict[str, Any]] = {
    # [先驱徽记]
    "Vorana's Crest of the Scythe": _stage_ov(True, True, True, True, False),
    "Uhtred's Crest of the Chalice": _stage_ov(True, True, False, False, False),
    "Medved's Crest of the Circle": _stage_ov(True, True, False, False, False),
    # [星辉矿石]
    "Starlit Ore": _stage_ov(True, True, True, True, False),
    "Venerable Starlit Ore": _stage_ov(True, True, True, True, False),
    "Veridical Starlit Ore": _stage_ov(True, True, True, True, False),
    "Revered Starlit Ore": _stage_ov(True, True, True, True, False),
    "Warding Starlit Ore": _stage_ov(True, True, True, True, False),
    # [精华] 1~4阶段显示，打宝隐藏 (剧/异/后/速) (29项)
    "Perfect Essence of Electricity": _stage_ov(True, True, True, True, False),  # 完美电光精华
    "Perfect Essence of Grounding": _stage_ov(True, True, True, True, False),  # 完美接地精华
    "Perfect Essence of Ice": _stage_ov(True, True, True, True, False),  # 完美冰霜精华
    "Greater Essence of Command": _stage_ov(True, True, True, True, False),  # 强效命令精华
    "Perfect Essence of the Infinite": _stage_ov(True, True, True, True, False),  # 完美永恒精华
    "Greater Essence of Ruin": _stage_ov(True, True, True, True, False),  # 强效摧灭精华
    "Greater Essence of Haste": _stage_ov(True, True, True, True, False),  # 强效急速精华
    "Greater Essence of Seeking": _stage_ov(True, True, True, True, False),  # 强效寻觅精华
    "Greater Essence of Abrasion": _stage_ov(True, True, True, True, False),  # 强效磨蚀精华
    "Perfect Essence of Ruin": _stage_ov(True, True, True, True, False),  # 完美摧灭精华
    "Perfect Essence of Flames": _stage_ov(True, True, True, True, False),  # 完美烈焰精华
    "Greater Essence of Grounding": _stage_ov(True, True, True, True, False),  # 强效接地精华
    "Greater Essence of Insulation": _stage_ov(True, True, True, True, False),  # 强效绝缘精华
    "Greater Essence of Enhancement": _stage_ov(True, True, True, True, False),  # 高阶强化精华
    "Greater Essence of Thawing": _stage_ov(True, True, True, True, False),  # 强效熔解精华
    "Perfect Essence of Alacrity": _stage_ov(True, True, True, True, False),  # 完美迅捷精华
    "Perfect Essence of Sorcery": _stage_ov(True, True, True, True, False),  # 完美魔法精华
    "Perfect Essence of the Body": _stage_ov(True, True, True, True, False),  # 完美身躯精华
    "Perfect Essence of Thawing": _stage_ov(True, True, True, True, False),  # 完美熔解精华
    "Greater Essence of Electricity": _stage_ov(True, True, True, True, False),  # 强效电光精华
    "Greater Essence of Sorcery": _stage_ov(True, True, True, True, False),  # 强效魔法精华
    "Greater Essence of Alacrity": _stage_ov(True, True, True, True, False),  # 强效迅捷精华
    "Greater Essence of Flames": _stage_ov(True, True, True, True, False),  # 高阶烈焰精华
    "Greater Essence of the Infinite": _stage_ov(True, True, True, True, False),  # 强效永恒精华
    "Perfect Essence of Insulation": _stage_ov(True, True, True, True, False),  # 完美绝缘精华
    "Greater Essence of Ice": _stage_ov(True, True, True, True, False),  # 强效冰霜精华
    "Greater Essence of the Body": _stage_ov(True, True, True, True, False),  # 强效身躯精华
    "Greater Essence of Battle": _stage_ov(True, True, True, True, False),  # 强效激战精华
    "Greater Essence of the Mind": _stage_ov(True, True, True, True, False),  # 强效心灵精华
    # [精华] 1~3阶段显示，速刷/打宝隐藏 (剧/异/后) (19项；次级精华已归入 DEFAULT_MARKET_STAGE_OVERRIDES 11100)
    "Essence of Seeking": _stage_ov(True, True, True, False, False),  # 寻觅精华
    "Essence of Opulence": _stage_ov(True, True, True, False, False),  # 丰裕精华
    "Essence of Abrasion": _stage_ov(True, True, True, False, False),  # 磨蚀精华
    "Essence of the Body": _stage_ov(True, True, True, False, False),  # 身躯精华
    "Essence of Ice": _stage_ov(True, True, True, False, False),  # 冰霜精华
    "Essence of Thawing": _stage_ov(True, True, True, False, False),  # 熔解精华
    "Essence of Command": _stage_ov(True, True, True, False, False),  # 命令精华
    "Essence of Grounding": _stage_ov(True, True, True, False, False),  # 接地精华
    "Essence of Flames": _stage_ov(True, True, True, False, False),  # 烈焰精华
    "Essence of the Infinite": _stage_ov(True, True, True, False, False),  # 永恒精华
    "Essence of Alacrity": _stage_ov(True, True, True, False, False),  # 迅捷精华
    "Essence of Enhancement": _stage_ov(True, True, True, False, False),  # 强化精华
    "Essence of Electricity": _stage_ov(True, True, True, False, False),  # 电光精华
    "Essence of Battle": _stage_ov(True, True, True, False, False),  # 激战精华
    "Essence of Haste": _stage_ov(True, True, True, False, False),  # 急速精华
    "Essence of Ruin": _stage_ov(True, True, True, False, False),  # 摧灭精华
    "Essence of Sorcery": _stage_ov(True, True, True, False, False),  # 魔法精华
    "Essence of the Mind": _stage_ov(True, True, True, False, False),  # 心灵精华
    "Essence of Insulation": _stage_ov(True, True, True, False, False),  # 绝缘精华
    # [符文] 1~4阶段显示，打宝隐藏 (剧/异/后/速) (23项，完整对齐剑心 #108 普通符文)
    "Fenumus' Rune of Agony": _stage_ov(True, True, True, True, False),  # 费努姆斯的痛苦符文
    "Greater Rune of Nobility": _stage_ov(True, True, True, True, False),  # 高级尊贵符文
    "Rune of the Hunt": _stage_ov(True, True, True, True, False),  # 狩猎符文
    "Ancient Rune of Splinters": _stage_ov(True, True, True, True, False),  # 碎片之远古符文
    "Ancient Rune of Extraction": _stage_ov(True, True, True, True, False),  # 萃取之远古符文
    "Saqawal's Rune of Erosion": _stage_ov(True, True, True, True, False),  # 萨奇沃的碎砾符文
    "Ancient Rune of Witchcraft": _stage_ov(True, True, True, True, False),  # 巫术之远古符文
    "Ancient Rune of the Horde": _stage_ov(True, True, True, True, False),  # 部落之远古符文
    "The Greatwolf's Rune of Claws": _stage_ov(True, True, True, True, False),  # 巨狼之利爪符文
    "Farrul's Rune of Grace": _stage_ov(True, True, True, True, False),  # 法瑞尔的优雅符文
    "Ancient Rune of Shattering": _stage_ov(True, True, True, True, False),  # 碎离之远古符文
    "Ancient Rune of Retaliation": _stage_ov(True, True, True, True, False),  # 报复之远古符文
    "Ancient Rune of the Titan": _stage_ov(True, True, True, True, False),  # 泰坦之远古符文
    "Craiceann's Rune of Recovery": _stage_ov(True, True, True, True, False),  # 克林斯昂的回复符文
    "Ancient Rune of Mechanism": _stage_ov(True, True, True, True, False),  # 机械之远古符文
    "Ancient Rune of Blades": _stage_ov(True, True, True, True, False),  # 利刃之远古符文
    "Ancient Rune of Animosity": _stage_ov(True, True, True, True, False),  # 憎恨之远古符文
    "Ancient Rune of Decay": _stage_ov(True, True, True, True, False),  # 腐朽之远古符文
    "Ancient Rune of Dueling": _stage_ov(True, True, True, True, False),  # 决斗之远古符文
    "Ancient Rune of Prowess": _stage_ov(True, True, True, True, False),  # 英勇之远古符文
    "Ancient Rune of Detonation": _stage_ov(True, True, True, True, False),  # 引爆之远古符文
    "Ancient Rune of Control": _stage_ov(True, True, True, True, False),  # 操控之远古符文
    "Ancient Rune of Discovery": _stage_ov(True, True, True, True, False),  # 披露之远古符文
    # [符文] 1~3阶段显示，速刷/打宝隐藏 (剧/异/后) (27项；次级符文已独立归入 DEFAULT_MARKET_STAGE_OVERRIDES 10000)
    "Storm Rune": _stage_ov(True, True, True, False, False),  # 风暴符文
    "Resolve Rune": _stage_ov(True, True, True, False, False),  # 坚毅符文
    "Fenumus' Rune of Draining": _stage_ov(True, True, True, False, False),  # 费努姆斯的流失符文
    "Fenumus' Rune of Spinning": _stage_ov(True, True, True, False, False),  # 费努姆斯的飞旋符文
    "Lady Hestra's Rune of Winter": _stage_ov(True, True, True, False, False),  # 赫丝特拉女士的寒冬符文
    "Greater Resolve Rune": _stage_ov(True, True, True, False, False),  # 高级坚毅符文
    "Greater Adept Rune": _stage_ov(True, True, True, False, False),  # 高级行家符文
    "Robust Rune": _stage_ov(True, True, True, False, False),  # 健壮符文
    "Thane Leld's Rune of Spring": _stage_ov(True, True, True, False, False),  # 雷尔德领主的春光符文
    "Adept Rune": _stage_ov(True, True, True, False, False),  # 行家符文
    "Greater Body Rune": _stage_ov(True, True, True, False, False),  # 高级身躯符文
    "Greater Storm Rune": _stage_ov(True, True, True, False, False),  # 高级风暴符文
    "Thane Myrk's Rune of Summer": _stage_ov(True, True, True, False, False),  # 默克领主的仲夏符文
    "Body Rune": _stage_ov(True, True, True, False, False),  # 身躯符文
    "Thane Girt's Rune of Wildness": _stage_ov(True, True, True, False, False),  # 吉尔特领主的荒野符文
    "Iron Rune": _stage_ov(True, True, True, False, False),  # 钢铁符文
    "Desert Rune": _stage_ov(True, True, True, False, False),  # 沙漠符文
    "Inspiration Rune": _stage_ov(True, True, True, False, False),  # 启迪符文
    "Rebirth Rune": _stage_ov(True, True, True, False, False),  # 重生符文
    "Stone Rune": _stage_ov(True, True, True, False, False),  # 磐石符文
    "Ward Rune": _stage_ov(True, True, True, False, False),  # 结界符文
    "Greater Glacial Rune": _stage_ov(True, True, True, False, False),  # 高级冰川符文
    "Mind Rune": _stage_ov(True, True, True, False, False),  # 心灵符文
    "Greater Desert Rune": _stage_ov(True, True, True, False, False),  # 高级沙漠符文
    "Greater Mind Rune": _stage_ov(True, True, True, False, False),  # 高级心灵符文
    "Glacial Rune": _stage_ov(True, True, True, False, False),  # 冰川符文
    "Greater Inspiration Rune": _stage_ov(True, True, True, False, False),  # 高级启迪符文
    "Greater Rebirth Rune": _stage_ov(True, True, True, False, False),  # 高级重生符文
    "Greater Stone Rune": _stage_ov(True, True, True, False, False),  # 高级磐石符文
    "Vision Rune": _stage_ov(True, True, True, False, False),  # 幻象符文
    "Greater Vision Rune": _stage_ov(True, True, True, False, False),  # 高级幻象符文
    "Charging Rune": _stage_ov(True, True, True, False, False),  # 充能符文
    # [液化情感] 1~4阶段显示，打宝隐藏 (剧/异/后/速) (9项)
    "Ancient Liquid Envy": _stage_ov(True, True, True, True, False),  # 远古液化嫉妒
    "Ancient Liquid Paranoia": _stage_ov(True, True, True, True, False),  # 远古液化偏执
    "Ancient Liquid Disgust": _stage_ov(True, True, True, True, False),  # 远古液化憎恶
    "Ancient Diluted Liquid Greed": _stage_ov(True, True, True, True, False),  # 远古稀释的液化贪婪
    "Diluted Liquid Greed": _stage_ov(True, True, True, True, False),  # 稀释的液化贪婪
    "Diluted Liquid Guilt": _stage_ov(True, True, True, True, False),  # 稀释的液化内疚
    "Ancient Diluted Liquid Guilt": _stage_ov(True, True, True, True, False),  # 远古稀释的液化内疚
    "Diluted Liquid Ire": _stage_ov(True, True, True, True, False),  # 稀释的液化愤怒
    "Ancient Diluted Liquid Ire": _stage_ov(True, True, True, True, False),  # 远古稀释的液化愤怒
    # [深渊通货] 1~4阶段显示，打宝隐藏 (剧/异/后/速) (2项；其余骨骸默认全显)
    "Gnawed Rib": _stage_ov(True, True, True, True, False),  # 啃噬肋骨
    "Preserved Jawbone": _stage_ov(True, True, True, True, False),  # 遗存颚骨
    # [预兆] 1~4阶段显示，打宝隐藏 (剧/异/后/速) (7项，完整对齐剑心 #100 预兆；其余高级预兆默认全显)
    "Omen of Resurgence": _stage_ov(True, True, True, True, False),  # 复苏预兆
    "Omen of Refreshment": _stage_ov(True, True, True, True, False),  # 恢复预兆
    "Omen of Answered Prayers": _stage_ov(True, True, True, True, False),  # 有求必应预兆
    "Omen of Gambling": _stage_ov(True, True, True, True, False),  # 强运预兆
    "Omen of Homogenising Coronation": _stage_ov(True, True, True, True, False),  # 同质化加冕预兆
    "Omen of Homogenising Exaltation": _stage_ov(True, True, True, True, False),  # 同质化崇高预兆
    "Omen of Corruption": _stage_ov(True, True, True, True, False),  # 腐化预兆
    # [灵核] 1~4阶段显示，打宝隐藏 (剧/异/后/速) (13项，完整对齐剑心 #114 灵核；>=1C 自动防漏保显)
    "Jiquani's Soul Core of Snares": _stage_ov(True, True, True, True, False),  # 佳华尼的陷阱灵核
    "Jiquani's Soul Core of Rallying": _stage_ov(True, True, True, True, False),  # 佳华尼的集结灵核
    "Jiquani's Soul Core of Abundance": _stage_ov(True, True, True, True, False),  # 佳华尼的丰饶灵核
    "Jiquani's Soul Core of Automation": _stage_ov(True, True, True, True, False),  # 佳华尼的自动灵核
    "Atziri's Soul Core of Inoculation": _stage_ov(True, True, True, True, False),  # 阿兹里的免疫灵核
    "Jiquani's Soul Core of Quaking": _stage_ov(True, True, True, True, False),  # 佳华尼的震颤灵核
    "Jiquani's Soul Core of Severing": _stage_ov(True, True, True, True, False),  # 佳华尼的切断灵核
    "Jiquani's Soul Core of Radiance": _stage_ov(True, True, True, True, False),  # 佳华尼的辐照灵核
    "Jiquani's Soul Core of Malediction": _stage_ov(True, True, True, True, False),  # 佳华尼的诅咒灵核
    "Jiquani's Soul Core of Thundering": _stage_ov(True, True, True, True, False),  # 佳华尼的雷鸣灵核
    "Jiquani's Soul Core of Targeting": _stage_ov(True, True, True, True, False),  # 佳华尼的瞄准灵核
    "Jiquani's Soul Core of Munitions": _stage_ov(True, True, True, True, False),  # 佳华尼的弹药灵核
    "Soul Core of Vizoma": _stage_ov(True, True, True, True, False),  # 维佐玛灵核
    # [雕像] 1~4阶段显示，打宝隐藏 (剧/异/后/速) (7项，完整对齐剑心 #118 雕像；>=1C 自动防漏保显)
    "Bear Idol": _stage_ov(True, True, True, True, False),  # 巨熊雕像
    "Owl Idol": _stage_ov(True, True, True, True, False),  # 猫头鹰雕像
    "Stag Idol": _stage_ov(True, True, True, True, False),  # 雄鹿雕像
    "Idol of Silk": _stage_ov(True, True, True, True, False),  # 流丝之雕像
    "Cat Idol": _stage_ov(True, True, True, True, False),  # 灵猫雕像
    "Wolf Idol": _stage_ov(True, True, True, True, False),  # 恶狼雕像
    "Bat Idol": _stage_ov(True, True, True, True, False),  # 蝠影雕像
    # [血脉辅助宝石] 1~4阶段显示，打宝隐藏 (剧/异/后/速) (29项，完整对齐剑心 #138 血脉宝石；>=1C 自动防漏保显)
    "Prototype Seventeen": _stage_ov(True, True, True, True, False),  # 原型十七
    "Kulemak's Dominion": _stage_ov(True, True, True, True, False),  # 库勒马克的统治
    "Arbiter's Reach": _stage_ov(True, True, True, True, False),  # 仲裁官之握
    "Kalisa's Crescendo": _stage_ov(True, True, True, True, False),  # 卡莉莎的强音
    "Xibaqua's Rending": _stage_ov(True, True, True, True, False),  # 夏巴夸亚的撕裂
    "Eonyr's Thunder": _stage_ov(True, True, True, True, False),  # 伊奥尼尔的雷霆
    "Romira's Requital": _stage_ov(True, True, True, True, False),  # 罗米拉的报复
    "Ahn's Citadel": _stage_ov(True, True, True, True, False),  # 汉恩的城塞
    "Daresso's Passion": _stage_ov(True, True, True, True, False),  # 德瑞索的热情
    "Uruk's Smelting": _stage_ov(True, True, True, True, False),  # 厄罗克的熔炼术
    "Oisín's Oath": _stage_ov(True, True, True, True, False),  # 奥辛之誓
    "Ailith's Chimes": _stage_ov(True, True, True, True, False),  # 艾利丝钟琴
    "Morgana's Tempest": _stage_ov(True, True, True, True, False),  # 莫甘娜的暴风
    "Arakaali's Lust": _stage_ov(True, True, True, True, False),  # 阿拉卡力的欲望
    "Einhar's Beastrite": _stage_ov(True, True, True, True, False),  # 伊恩哈尔的魔物仪式
    "Styrn's Mountain": _stage_ov(True, True, True, True, False),  # 斯泰恩的山岳
    "Paquate's Pact": _stage_ov(True, True, True, True, False),  # 帕夸特的契约
    "Kurgal's Leash": _stage_ov(True, True, True, True, False),  # 古加尔的缰绳
    "Bhatair's Vengeance": _stage_ov(True, True, True, True, False),  # 巴蒂尔的复仇
    "Guatelitzi's Ablation": _stage_ov(True, True, True, True, False),  # 瓜铁雷兹的消融
    "Helbrym's Hide": _stage_ov(True, True, True, True, False),  # 赫尔布林的隐瞒
    "Ratha's Assault": _stage_ov(True, True, True, True, False),  # 拉莎的突袭
    "Tacati's Ire": _stage_ov(True, True, True, True, False),  # 塔卡提之怒
    "Tawhoa's Tending": _stage_ov(True, True, True, True, False),  # 塔赫亚的照料
    "Varashta's Blessing": _stage_ov(True, True, True, True, False),  # 瓦拉煞的祝福
    "Vilenta's Propulsion": _stage_ov(True, True, True, True, False),  # 薇伦塔之推进
    "Vruun's Inevitability": _stage_ov(True, True, True, True, False),  # 弗伦的必然
    "Arjun's Medal": _stage_ov(True, True, True, True, False),  # 阿尔琼的勋章
    "Vruun's Aftermath": _stage_ov(True, True, True, True, False),  # 弗伦的余波
}

# Built-in rule IDs from legacy Jianxin template that overlap 100% with "通货与材料"
# (and have no special conditions like AreaLevel/StackSize/GemLevel).
# Pruned from "装备与规则" to guarantee Single Source of Truth and zero duplication.
REMOVED_REDUNDANT_MARKET_RULE_IDS: frozenset[str] = frozenset(
    {
        # Legacy season / currency single-item & group rules (now solely managed in 通货与材料)
        "rule_0001", "rule_0002", "rule_0003",
        "rule_0004", "rule_0005", "rule_0006", "rule_0007", "rule_0008",
        "rule_0009", "rule_0010", "rule_0011", "rule_0012", "rule_0013",
        "rule_0014", "rule_0015", "rule_0017", "rule_0018", "rule_0019",
        "rule_0020", "rule_0021", "rule_0022", "rule_0023", "rule_0024",
        "rule_0025", "rule_0026", "rule_0027", "rule_0028",
        "rule_0031", "rule_0032", "rule_0033", "rule_0034", "rule_0035",
        "rule_0036", "rule_0037", "rule_0038", "rule_0039", "rule_0040",
        "rule_0041", "rule_0042", "rule_0043", "rule_0044", "rule_0045",
        "rule_0046", "rule_0047", "rule_0048", "rule_0049", "rule_0050",
        "rule_0051", "rule_0052",
        # Legacy fragments / splinters / old 4-tier collective material rules
        "rule_0078", "rule_0079", "rule_0080", "rule_0081", "rule_0082",
        "rule_0083", "rule_0084", "rule_0085", "rule_0086",
        "rule_0087", "rule_0088", "rule_0089", "rule_0090", "rule_0091", "rule_0092", "rule_0093",
        "rule_0094", "rule_0095", "rule_0096",
        "rule_0097", "rule_0098", "rule_0099", "rule_0100",
        "rule_0101", "rule_0102", "rule_0103", "rule_0104",
        "rule_0105", "rule_0106", "rule_0107", "rule_0108", "rule_0109", "rule_0110",
        "rule_0111", "rule_0112", "rule_0113", "rule_0114",
        "rule_0115", "rule_0116", "rule_0117", "rule_0118",
        "rule_0119", "rule_0120", "rule_0121", "rule_0124",
        "rule_0125", "rule_0126", "rule_0129",
        "rule_0130", "rule_0131", "rule_0132",
        "rule_0135", "rule_0136", "rule_0137", "rule_0138",
        "rule_0148", "rule_0149", "rule_0150", "rule_0151", "rule_0152",
        "rule_0153", "rule_0154", "rule_0155", "rule_0156", "rule_0157",
        "rule_0158", "rule_0159", "rule_0161",
    }
)


# Legacy Stage-Aware sets kept for backwards-compatible v6 migration only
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
    "先驱徽记": {"jackpot": "传奇维金.mp3", "ultra": "传奇维金.mp3", "high": "传奇维金.mp3", "mid": "传奇维金.mp3", "low": "传奇维金.mp3"},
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
    "孕育赠礼": {"jackpot": "孕育赠礼.mp3", "ultra": "孕育赠礼.mp3", "high": "孕育赠礼.mp3", "mid": "孕育赠礼.mp3", "low": "孕育赠礼.mp3"},
    "符文": _make_5tier_sounds("符文"),
    "精华": _make_5tier_sounds("精华"),
    "血脉辅助宝石": _make_5tier_sounds("血脉宝石"),
    "雕像": _make_5tier_sounds("雕像"),
    "预兆": _make_5tier_sounds("预兆"),
}

# Official POE2 CN in-game Currency Exchange tab order (15 categories, exact game UI sequence)
EXCHANGE_CATEGORY_ORDER: tuple[str, ...] = (
    "通货",
    "精华",
    "惊悸迷雾",
    "裂隙",
    "深渊",
    "阿兹里神庙",
    "碎片",
    "符文",
    "驱灵仪式",
    "灵核",
    "雕像",
    "未切割的宝石",
    "先祖秘藏",
    "宝石",
    "征服者",
)

_RUNE_UNIQUE_BASETYPES: frozenset[str] = frozenset(
    {
        "Serle's Triumph",
        "Cadigan's Epiphany",
        "Astrid's Creativity",
        "Emergent Vigour",
        "Emergent Possibility",
        "Emergent Protection",
        "Emergent Instinct",
        "Uhtred's Sidereus",
        "Kolr's Hunt",
        "Vorana's Carnage",
        "Thrud's Might",
        "Medved's Tending",
        "Katla's Gloom",
        "Aldur's Legacy",
        "Passion of Aldur",
        "Breath of Aldur",
        "Ire of Aldur",
        "Betrayal of Aldur",
    }
)

_ABYSS_OMEN_BASETYPES: frozenset[str] = frozenset(
    {
        "Omen of Abyssal Echoes",
        "Omen of the Sovereign",
        "Omen of the Liege",
        "Omen of the Blackblooded",
        "Omen of Putrefaction",
        "Omen of Light",
        "Omen of Sinistral Necromancy",
        "Omen of Dextral Necromancy",
    }
)

_CONQUEROR_SIGNET_BASETYPES: frozenset[str] = frozenset(
    {
        "Sevira's First Signet",
        "Sevira's Second Signet",
        "Sevira's Third Signet",
        "Mark of Silas",
    }
)

_FRAGMENT_EXACT_BASETYPES: frozenset[str] = frozenset(
    {
        "Idol of Estazunti",
        "Runic Splinter",
        "Cowardly Fate",
        "Deadly Fate",
        "Victorious Fate",
        "Origin Spark",
        "Origin Cradle",
        "Origin Core",
        "Call of the Shadows",
    }
)

_RITUAL_EXACT_BASETYPES: frozenset[str] = frozenset(
    {
        "Petition Splinter",
        "An Audience with the King",
        "Head of the King",
        "Sacred Bloom",
    }
)


def sort_exchange_categories(categories: list[str] | set[str]) -> list[str]:
    """Order category names strictly by POE2 in-game Currency Exchange sequence."""
    order_map = {c: idx for idx, c in enumerate(EXCHANGE_CATEGORY_ORDER)}
    return sorted(dict.fromkeys(c for c in categories if c), key=lambda c: (order_map.get(c, 999), c))


def normalize_exchange_category(
    engname: str,
    raw_category: str = "",
    static_group: str = "",
    static_sep: str = "",
) -> str:
    """Map any market item (from poecurrency.top, poe.ninja, or CN Trade2 static) to its exact
    official POE2 in-game Currency Exchange category (15 tabs, pixel-verified against client UI).
    """
    eng = (engname or "").strip()
    low = eng.lower()
    raw = (raw_category or "").strip()
    gid = (static_group or "").strip()
    sep = (static_sep or "").strip()

    # 0. Explicit client-verified exact placements
    if eng == "Cryptic Key":
        return "通货"
    if eng in _CONQUEROR_SIGNET_BASETYPES:
        return "征服者"
    if eng in _ABYSS_OMEN_BASETYPES or eng == "Kulemak's Invitation":
        return "深渊"
    if eng in ("Raven's Reflection", "Raven-Touched Shard"):
        return "惊悸迷雾"
    if eng == "Breachlord Sac":
        return "裂隙"
    if eng in ("Shattered Triskelion", "The Triskelion Reforged"):
        return "先祖秘藏"

    # 1. Lineage Support Gems -> 宝石
    if raw in ("血脉辅助宝石", "宝石") or gid == "LineageSupportGems":
        return "宝石"
    # 2. Uncut Skill / Spirit / Support Gems -> 未切割的宝石
    if (
        low.startswith(("uncut skill gem", "uncut spirit gem", "uncut support gem"))
        or gid == "UncutGems"
        or raw in ("技能宝石", "未切割的宝石")
    ):
        return "未切割的宝石"
    # 3. Essences -> 精华
    if "essence" in low or gid == "Essences" or raw == "精华":
        return "精华"
    # 4. Expedition / Verisium items (check BEFORE 'liquid '/'rune'/'预兆' so Liquid Verisium,
    #    Runefather's/Runebinder's Alloy, and Expedition Sagas land accurately in 先祖秘藏!)
    if (
        "flux" in low
        or "verisium" in low
        or "alloy" in low
        or "starlit ore" in low
        or "crest of the" in low
        or "'s saga" in low
        or eng == "Expedition Logbook"
        or raw in ("先驱徽记", "合金通货", "星辉矿石", "溶剂", "秘术溶剂", "先祖秘藏")
    ):
        return "先祖秘藏"
    # 5. Fragments & Pinnacle / Reliquary Keys -> 碎片
    if (
        "reliquary key" in low
        or "crisis fragment" in low
        or "calamity fragment" in low
        or eng in _FRAGMENT_EXACT_BASETYPES
        or gid == "Fragments"
    ):
        return "碎片"
    # 6. Runes (including 4 Emergent augments & 14 unique expedition runes shown in game's 符文 tab) -> 符文
    if "rune" in low or eng in _RUNE_UNIQUE_BASETYPES or gid == "Runes" or raw == "符文":
        return "符文"
    # 7. Ritual non-idol items (Sacred Bloom, Petition Splinter, Omens, Head/Audience of the King) -> 驱灵仪式
    if eng in _RITUAL_EXACT_BASETYPES or low.startswith("omen of "):
        return "驱灵仪式"
    # 8. Theses (圣典) + Vaal Temple Currencies (including 4 Orbs of Sacrifice) -> 阿兹里神庙
    if (
        "thesis" in low
        or "orb of sacrifice" in low
        or raw in ("神庙通货", "阿兹里神庙", "圣典")
        or (gid == "Vaal" and sep != "灵核")
    ):
        return "阿兹里神庙"
    # 9. Soul Cores -> 灵核
    if "soul core" in low or raw == "灵核" or (gid == "Vaal" and sep == "灵核"):
        return "灵核"
    # 10. Idols & Carved Expedition Idols -> 雕像
    if (
        ("idol" in low and eng != "Idol of Estazunti")
        or low.startswith("carved ")
        or raw == "雕像"
        or (gid == "Ritual" and sep == "雕像")
    ):
        return "雕像"
    # 11. Delirium (Simulacrum + Splinter + Liquid Emotions) -> 惊悸迷雾
    if (
        "liquid " in low
        or eng in ("Simulacrum", "Simulacrum Splinter")
        or raw in ("液化情感", "惊悸迷雾")
        or gid == "Delirium"
    ):
        return "惊悸迷雾"
    # 12. Breach (Breachstone + Splinter + Wombgifts + Catalysts) -> 裂隙
    if (
        "catalyst" in low
        or "wombgift" in low
        or eng in ("Breachstone", "Breach Splinter")
        or raw in ("催化剂", "孕育赠礼", "裂隙")
        or gid == "Breach"
    ):
        return "裂隙"
    # 13. Abyss (Bones + Gazes) -> 深渊
    if (
        "gaze" in low
        or raw in ("深渊通货", "凝视", "深渊")
        or gid == "Abyss"
        or any(k in low for k in ("jawbone", "rib", "collarbone", "cranium", "vertebrae"))
    ):
        return "深渊"
    # 14. Remaining Ritual / Expedition / Verisium fallbacks
    if raw in ("预兆", "驱灵仪式") or gid == "Ritual":
        return "驱灵仪式"
    if gid in ("Expedition", "Verisium"):
        return "先祖秘藏"
    # 15. Conquerors -> 征服者
    if raw in ("征服者通货", "征服者") or gid == "Forgemarks":
        return "征服者"
    # 16. Core Currency -> 通货
    if raw in ("地图碎片",):
        return "碎片"
    return "通货"


def infer_voice_category(engname: str, category: str = "") -> str:
    """Resolve the granular audio family key (used for CATEGORY_DEFAULT_SOUNDS & Track-A 5-tier voices)
    independent of the 15-tab in-game Currency Exchange display category.
    """
    eng = (engname or "").strip()
    low = eng.lower()
    cat = (category or "").strip()

    if "catalyst" in low:
        return "催化剂"
    if "wombgift" in low:
        return "孕育赠礼"
    if low == "verisium":
        return "通货仓库"
    if "verisium" in low or "alloy" in low:
        return "合金通货"
    if "starlit ore" in low:
        return "星辉矿石"
    if "crest of the" in low:
        return "先驱徽记"
    if low.startswith("thaumaturgic flux"):
        return "秘术溶剂"
    if low.endswith(" flux"):
        return "溶剂"
    if "liquid " in low:
        return "液化情感"
    if "essence" in low:
        return "精华"
    if low.startswith("omen of ") or "'s saga" in low:
        return "预兆"
    if "soul core" in low:
        return "灵核"
    if "thesis" in low:
        return "圣典"
    if ("idol" in low and eng != "Idol of Estazunti") or low.startswith("carved "):
        return "雕像"
    if "gaze" in low:
        return "凝视"
    if "raven-touched" in low:
        return "渡鸦之触"
    if "rune" in low or eng in _RUNE_UNIQUE_BASETYPES or cat == "符文":
        return "符文"
    if eng == "Sacred Bloom":
        return "灵核"
    if eng in (
        "Simulacrum",
        "Simulacrum Splinter",
        "Breachstone",
        "Breach Splinter",
        "Breachlord Sac",
        "Kulemak's Invitation",
        "Raven's Reflection",
        "Shattered Triskelion",
        "The Triskelion Reforged",
        "Sevira's First Signet",
        "Sevira's Second Signet",
        "Sevira's Third Signet",
        "Petition Splinter",
        "An Audience with the King",
        "Call of the Shadows",
        "Head of the King",
        "Expedition Logbook",
    ):
        return "地图碎片"
    if cat in ("宝石", "血脉辅助宝石"):
        return "血脉辅助宝石"
    if cat in ("深渊", "深渊通货"):
        return "深渊通货"
    if cat in ("征服者", "征服者通货"):
        return "征服者通货"
    if cat in ("阿兹里神庙", "神庙通货"):
        return "神庙通货"
    if cat in ("碎片", "地图碎片"):
        return "地图碎片"
    if cat in ("未切割的宝石", "技能宝石"):
        return "技能宝石"
    if cat in ("通货", "通货仓库"):
        return "通货仓库"
    if cat == "惊悸迷雾":
        return "液化情感"
    if cat == "裂隙":
        return "催化剂"
    if cat == "驱灵仪式":
        return "预兆"
    if cat == "先祖秘藏":
        return "合金通货"
    return cat


def infer_poe2_item_class(engname: str, category: str = "") -> str:
    """Infer the exact POE2 filter Class for a market item by its English BaseType and category."""
    eng = (engname or "").strip()
    low = eng.lower()
    cat = (category or "").strip()

    if "reliquary key" in low:
        return "Vault Keys"
    if "wombgift" in low or cat == "孕育赠礼":
        return "Wombgifts"
    if low == "vaal siphoner":
        return "Incubators"
    if (
        "crisis fragment" in low
        or "calamity fragment" in low
        or low
        in (
            "sevira's first signet",
            "sevira's second signet",
            "sevira's third signet",
            "origin cradle",
            "origin spark",
            "origin core",
            "call of the shadows",
        )
    ):
        return "Pinnacle Keys"
    if low in ("idol of estazunti", "sacred bloom"):
        return "Map Fragments"
    if "breachstone" in low:
        return "Breachstone"
    if low.endswith("splinter"):
        return "Stackable Currency"
    if "alloy" in low or "verisium" in low or "starlit ore" in low or "crest of the" in low or "flux" in low or cat == "合金通货":
        return "Stackable Currency"
    if "tablet" in low or cat == "碑牌":
        return "Tablet"
    if low.startswith("uncut skill gem"):
        return "Uncut Skill Gems"
    if low.startswith("uncut spirit gem"):
        return "Uncut Spirit Gems"
    if low.startswith("uncut support gem"):
        return "Uncut Support Gems"
    if low.startswith("omen of ") or "'s saga" in low or cat == "预兆":
        return "Omen"
    if "logbook" in low:
        return "Expedition Logbook"
    if "waystone" in low:
        return "Waystones"
    if "barya" in low or "inscribed ultimatum" in low:
        return "Trial Coins"
    if cat in ("血脉辅助宝石", "宝石"):
        return "Support Gem"
    if (
        "rune" in low
        or eng in _RUNE_UNIQUE_BASETYPES
        or "soul core" in low
        or "idol" in low
        or low.startswith("carved ")
        or "thesis" in low
        or "gaze" in low
        or "raven-touched" in low
        or cat in ("符文", "灵核", "雕像", "凝视", "渡鸦之触")
    ):
        return "Augment"
    if (
        cat in ("地图碎片", "碎片")
        or "fragment" in low
        or "simulacrum" in low
        or "invitation" in low
        or "triskelion" in low
        or eng in ("Breachlord Sac", "Raven's Reflection", "Head of the King", "An Audience with the King")
    ):
        return "Map Fragments"
    return "Stackable Currency"
