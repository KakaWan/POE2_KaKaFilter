"""Idempotent, non-conflicting category color system for KaKa Filter base rules.

Visual separation axes (zero overlap with the 8 vibrancy-by-price dynamic tiers):
  - Dynamic Price Tiers (Star/Circle icons + bright saturated solid fills, font 36~45):
      >=100D (45): Ivory-White solid bg + Crimson text + Gold border
      >=30D  (45): Vivid Crimson solid bg + Gold text
      >=10D  (45): Neon Royal-Purple solid bg + Gold-White text
      >=1D   (45): Pure Burnished-Gold solid bg + Espresso-Black text + White border
      >=5C   (44): Vivid Cyan-Teal solid bg + White text + Aqua border
      >=1C   (43): Bright Cobalt-Blue solid bg + White text + Sky border
      >=1E   (40): Warm Amber-Orange bg + Ivory text + Bright Orange border
      <1E    (36): Slate-Grey translucent bg (no beam/icon)
  - Non-Market Base Rules (distinct hues + dark frames + non-Star shapes, readable font >= 36):
      Normal / Magic / Rare gear : Dark black bg + muted silver / steel-blue / dark-mustard text (no bright beam)
      High-iLvl bases            : Deep forest-emerald bg + mint text + Green Hexagon (42)
      Exceptional / multi-socket : Deep plum-magenta bg + blush-white text + Pink Diamond (42)
      Identified good-mod gear   : Deep olive-lime bg + bright lime-yellow text + Green/Yellow Hexagon (42)
      Meta crafting bases        : Charcoal bg + crisp colored border + Square (40)
      Uniques (all tiers)        : Iconic Unique Burnt-Orange / Copper family + Hexagon (40~45)
      Gems (skill/spirit/supp)   : Dark-teal framed Cyan family + Diamond (40~44)
      Jewels                     : Emerald-Green family + Kite (40~44)
      Tablets / Waystones / Keys : Deep wine-rose / seafoam-slate / ice-silver + Cross/Square (40~42)
      Charms                     : Muted ice-slate bg + Raindrop (38)
      Quest / Gold / Coins       : Fresh leaf-green Pentagon / muted olive gold (38~44)
"""

from __future__ import annotations

from typing import Any

_STYLES: dict[str, dict[str, Any]] = {
    # --- Gear: Normal / Magic / Rare / Quality (muted dark frames, never clash with bright solid currency tiers) ---
    "gear_rare_muted": {
        "text_color": "188 164 76",
        "border_color": "82 70 30",
        "background_color": "10 10 12 215",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "min_font": 38,
    },
    "gear_magic_muted": {
        "text_color": "112 152 204",
        "border_color": "48 68 96",
        "background_color": "10 12 16 205",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "min_font": 36,
    },
    "gear_normal_muted": {
        "text_color": "204 208 216",
        "border_color": "68 72 80",
        "background_color": "10 10 12 195",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "min_font": 36,
    },
    "gear_quality_muted": {
        "text_color": "214 180 132",
        "border_color": "96 78 48",
        "background_color": "12 10 8 210",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "min_font": 38,
    },
    # --- Jewelry (subtle dark frame + small triangle) ---
    "jewelry_rare": {
        "text_color": "208 182 86",
        "border_color": "134 114 48",
        "background_color": "14 13 10 225",
        "minimap_size": "2",
        "minimap_color": "Yellow",
        "minimap_shape": "Triangle",
        "play_effect": "Grey Temp",
        "min_font": 38,
    },
    "jewelry_magic": {
        "text_color": "124 168 220",
        "border_color": "68 102 146",
        "background_color": "10 14 20 220",
        "minimap_size": "2",
        "minimap_color": "Blue",
        "minimap_shape": "Triangle",
        "play_effect": "Grey Temp",
        "min_font": 38,
    },
    "jewelry_normal": {
        "text_color": "216 220 228",
        "border_color": "110 116 126",
        "background_color": "14 14 18 215",
        "minimap_size": "2",
        "minimap_color": "White",
        "minimap_shape": "Triangle",
        "play_effect": "Grey Temp",
        "min_font": 38,
    },
    # --- Crafting / Endgame Gear Bases ---
    "gear_high_ilvl": {
        "text_color": "222 255 240",
        "border_color": "62 210 155",
        "background_color": "18 76 54 246",
        "minimap_size": "1",
        "minimap_color": "Green",
        "minimap_shape": "Hexagon",
        "play_effect": "Green",
        "min_font": 42,
    },
    "gear_exceptional": {
        "text_color": "255 218 242",
        "border_color": "240 102 194",
        "background_color": "108 20 82 246",
        "minimap_size": "1",
        "minimap_color": "Pink",
        "minimap_shape": "Diamond",
        "play_effect": "Pink",
        "min_font": 42,
    },
    # Deep olive-lime so it never clashes with >=5C Vivid Cyan or >=1C Bright Blue
    "gear_identified_good": {
        "text_color": "238 255 130",
        "border_color": "154 228 66",
        "background_color": "46 66 18 246",
        "minimap_size": "1",
        "minimap_color": "Green",
        "minimap_shape": "Hexagon",
        "play_effect": "Green Temp",
        "min_font": 42,
    },
    "gear_meta_normal": {
        "text_color": "238 242 248",
        "border_color": "216 224 236",
        "background_color": "28 30 36 244",
        "minimap_size": "2",
        "minimap_color": "White",
        "minimap_shape": "Square",
        "play_effect": "White Temp",
        "min_font": 40,
    },
    "gear_meta_magic": {
        "text_color": "168 212 255",
        "border_color": "116 176 242",
        "background_color": "20 30 46 244",
        "minimap_size": "2",
        "minimap_color": "Blue",
        "minimap_shape": "Square",
        "play_effect": "Grey Temp",
        "min_font": 40,
    },
    "gear_meta_rare": {
        "text_color": "236 210 112",
        "border_color": "176 146 58",
        "background_color": "34 30 16 244",
        "minimap_size": "2",
        "minimap_color": "Yellow",
        "minimap_shape": "Square",
        "play_effect": "Grey Temp",
        "min_font": 40,
    },
    "gear_special_base": {
        "text_color": "246 232 192",
        "border_color": "206 176 112",
        "background_color": "48 44 34 244",
        "minimap_size": "2",
        "minimap_color": "Yellow",
        "minimap_shape": "Square",
        "play_effect": "Grey Temp",
        "min_font": 40,
    },
    # --- Uniques (dedicated Burnt-Orange / Copper family + Hexagon) ---
    "unique_top": {
        "text_color": "255 248 232",
        "border_color": "255 196 76",
        "background_color": "168 62 8 255",
        "minimap_size": "0",
        "minimap_color": "Orange",
        "minimap_shape": "Hexagon",
        "play_effect": "Orange",
        "min_font": 45,
    },
    "unique_high": {
        "text_color": "255 156 64",
        "border_color": "240 128 42",
        "background_color": "64 26 8 248",
        "minimap_size": "1",
        "minimap_color": "Orange",
        "minimap_shape": "Hexagon",
        "play_effect": "Brown",
        "min_font": 43,
    },
    "unique_normal": {
        "text_color": "224 118 42",
        "border_color": "142 74 28",
        "background_color": "14 10 8 235",
        "minimap_size": "2",
        "minimap_color": "Brown",
        "minimap_shape": "Circle",
        "play_effect": "Brown Temp",
        "min_font": 40,
    },
    # --- Gems (dark framed Peacock-Teal + Diamond, distinct from >=5C bright solid cyan) ---
    "gem_top": {
        "text_color": "195 255 252",
        "border_color": "46 242 232",
        "background_color": "8 64 68 250",
        "minimap_size": "0",
        "minimap_color": "Cyan",
        "minimap_shape": "Diamond",
        "play_effect": "Cyan",
        "min_font": 44,
    },
    "gem_normal": {
        "text_color": "36 224 210",
        "border_color": "36 200 188",
        "background_color": "8 20 22 238",
        "minimap_size": "1",
        "minimap_color": "Cyan",
        "minimap_shape": "Diamond",
        "play_effect": "Cyan Temp",
        "min_font": 40,
    },
    # --- Jewels (Emerald-Green + Kite) ---
    "jewel_top": {
        "text_color": "172 255 136",
        "border_color": "96 235 88",
        "background_color": "16 74 34 248",
        "minimap_size": "0",
        "minimap_color": "Green",
        "minimap_shape": "Kite",
        "play_effect": "Green",
        "min_font": 44,
    },
    "jewel_normal": {
        "text_color": "112 236 138",
        "border_color": "82 204 108",
        "background_color": "8 22 12 238",
        "minimap_size": "1",
        "minimap_color": "Green",
        "minimap_shape": "Kite",
        "play_effect": "Green Temp",
        "min_font": 40,
    },
    # --- Atlas / Tablets / Waystones / Ascendancy ---
    "waystone": {
        "text_color": "215 245 255",
        "border_color": "164 218 236",
        "background_color": "14 20 26 238",
        "minimap_size": "1",
        "minimap_color": "White",
        "minimap_shape": "Square",
        "play_effect": "White Temp",
        "min_font": 40,
    },
    "tablet_base": {
        "text_color": "255 162 202",
        "border_color": "224 92 148",
        "background_color": "56 18 40 242",
        "minimap_size": "1",
        "minimap_color": "Pink",
        "minimap_shape": "Cross",
        "play_effect": "Pink Temp",
        "min_font": 41,
    },
    "tablet_unique_base": {
        "text_color": "255 156 64",
        "border_color": "240 128 42",
        "background_color": "64 26 8 248",
        "minimap_size": "1",
        "minimap_color": "Orange",
        "minimap_shape": "Cross",
        "play_effect": "Orange",
        "min_font": 43,
    },
    "atlas_ticket_high": {
        "text_color": "190 255 242",
        "border_color": "96 230 212",
        "background_color": "16 66 72 248",
        "minimap_size": "1",
        "minimap_color": "Cyan",
        "minimap_shape": "Cross",
        "play_effect": "Cyan",
        "min_font": 43,
    },
    "atlas_ticket": {
        "text_color": "172 246 230",
        "border_color": "118 214 198",
        "background_color": "22 44 48 244",
        "minimap_size": "1",
        "minimap_color": "Cyan",
        "minimap_shape": "Cross",
        "play_effect": "Cyan Temp",
        "min_font": 40,
    },
    "relic": {
        "text_color": "152 228 214",
        "border_color": "90 174 160",
        "background_color": "14 26 28 235",
        "minimap_size": "2",
        "minimap_color": "Cyan",
        "minimap_shape": "Diamond",
        "play_effect": "",
        "min_font": 38,
    },
    # --- Charms ---
    "charm": {
        "text_color": "192 238 250",
        "border_color": "102 192 214",
        "background_color": "20 44 54 238",
        "minimap_size": "2",
        "minimap_color": "Cyan",
        "minimap_shape": "Raindrop",
        "play_effect": "Grey Temp",
        "min_font": 38,
    },
    # --- Quest / Coins / Gold / Misc ---
    "quest": {
        "text_color": "232 255 168",
        "border_color": "156 240 82",
        "background_color": "34 88 18 250",
        "minimap_size": "0",
        "minimap_color": "Green",
        "minimap_shape": "Pentagon",
        "play_effect": "Green",
        "min_font": 44,
    },
    "soul_coin": {
        "text_color": "248 238 200",
        "border_color": "196 176 118",
        "background_color": "48 36 22 242",
        "minimap_size": "1",
        "minimap_color": "White",
        "minimap_shape": "Pentagon",
        "play_effect": "White Temp",
        "min_font": 40,
    },
    "gold_drop": {
        "text_color": "168 214 148",
        "border_color": "0 0 0",
        "background_color": "12 12 10 195",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "min_font": 36,
    },
    "scroll_shard": {
        "text_color": "156 148 128",
        "border_color": "56 52 44",
        "background_color": "14 14 16 195",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "min_font": 36,
    },
    "fallback_unknown": {
        "text_color": "255 232 242",
        "border_color": "255 112 162",
        "background_color": "122 24 62 246",
        "minimap_size": "1",
        "minimap_color": "Pink",
        "minimap_shape": "Cross",
        "play_effect": "Pink",
        "min_font": 42,
    },
    # --- Unpriced / Fallback Currency rules (strictly aligned with the 8 vibrant KaKa price tiers) ---
    "cur_t100": {
        "text_color": "220 0 24",
        "border_color": "255 190 0",
        "background_color": "255 255 250 255",
        "minimap_size": "0",
        "minimap_color": "Red",
        "minimap_shape": "Star",
        "play_effect": "Red",
        "min_font": 45,
    },
    "cur_t30": {
        "text_color": "255 240 80",
        "border_color": "255 215 48",
        "background_color": "224 18 32 255",
        "minimap_size": "0",
        "minimap_color": "Red",
        "minimap_shape": "Star",
        "play_effect": "Red",
        "min_font": 45,
    },
    "cur_t10": {
        "text_color": "255 244 168",
        "border_color": "238 140 255",
        "background_color": "124 24 212 255",
        "minimap_size": "0",
        "minimap_color": "Purple",
        "minimap_shape": "Star",
        "play_effect": "Purple",
        "min_font": 45,
    },
    "cur_t1d": {
        "text_color": "20 12 0",
        "border_color": "255 255 255",
        "background_color": "255 198 18 255",
        "minimap_size": "0",
        "minimap_color": "Yellow",
        "minimap_shape": "Star",
        "play_effect": "Yellow",
        "min_font": 45,
    },
    "cur_t5c": {
        "text_color": "255 255 255",
        "border_color": "155 255 250",
        "background_color": "0 148 188 255",
        "minimap_size": "0",
        "minimap_color": "Cyan",
        "minimap_shape": "Star",
        "play_effect": "Cyan",
        "min_font": 44,
    },
    "cur_t1c": {
        "text_color": "255 255 255",
        "border_color": "110 212 255",
        "background_color": "24 98 206 255",
        "minimap_size": "1",
        "minimap_color": "Blue",
        "minimap_shape": "Star",
        "play_effect": "Blue",
        "min_font": 43,
    },
    "cur_t1e": {
        "text_color": "255 245 220",
        "border_color": "248 164 68",
        "background_color": "128 68 18 248",
        "minimap_size": "1",
        "minimap_color": "Orange",
        "minimap_shape": "Circle",
        "play_effect": "Orange Temp",
        "min_font": 40,
    },
    "cur_low": {
        "text_color": "255 244 214",
        "border_color": "224 182 96",
        "background_color": "56 44 28 242",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "min_font": 40,
    },
}


def _classify_rule_style(rule: dict[str, Any]) -> str | None:
    """Idempotently map any base rule by its semantic section & title (never depends on mutable old colors)."""
    sec = str(rule.get("section") or "").strip()
    title = str(rule.get("title") or "").strip()

    # 1. Quest / Coins / Gold / Global catch-all
    if title == "任务道具":
        return "quest"
    if title == "灵魂硬币":
        return "soul_coin"
    if title in ("金币", "金币堆叠"):
        return "gold_drop"
    if title.startswith("知识卷轴") or title == "蜕变、富豪、巧匠碎片":
        return "scroll_shard"
    if title in ("活动通货", "全局设置"):
        return "fallback_unknown"

    # 2. Uniques (all unique rules use Orange/Copper + Hexagon)
    if sec == "高价传奇" or title in ("传奇装备", "传奇药剂", "传奇咒符", "传奇遗物", "传奇珠宝"):
        if any(k in title for k in ("卡兰德之触", "限定传奇", "超级传奇", "高价值", "传奇珠宝", "传奇遗物")):
            return "unique_top"
        if any(k in title for k in ("双瓦", "瓦尔", "三孔", "两孔", "稀有传奇", "高级传奇")):
            return "unique_high"
        return "unique_normal"

    # 3. Exceptional gear / charms / flasks
    if "卓越" in title and sec in ("全局装备", "咒符", "药剂"):
        return "gear_exceptional"

    # 4. Charms & Flasks
    if sec == "咒符":
        return "charm"
    if sec == "药剂":
        if "高物等" in title:
            return "gear_high_ilvl"
        if "品质" in title:
            return "gear_quality_muted"
        if "(魔法)" in title:
            return "gear_magic_muted"
        return "gear_normal_muted"

    # 5. Jewels
    if sec == "珠宝":
        return "jewel_top" if "失落" in title else "jewel_normal"

    # 6. Skill / Spirit / Support Gems (non-market base rules)
    if sec == "技能宝石" and "血脉" not in title:
        if "等级20" in title:
            return "gem_top"
        return "gem_normal"

    # 7. Atlas / Waystones / Tablets / Ascendancy / Expedition Logbook
    if title == "引路石":
        return "waystone"
    if "传奇先驱石板" in title:
        return "tablet_unique_base"
    if "先驱石板" in title:
        return "tablet_base"
    if title in ("先祖秘藏日志", "巨灵币(83物等)", "贪婪战书(83物等)"):
        return "atlas_ticket_high"
    if title in ("巨灵币", "贪婪战书", "迷宫钥匙"):
        return "atlas_ticket"
    if sec == "升华" and "遗物" in title:
        return "relic"

    # 8. Endgame & Leveling Gear
    if sec == "全局装备":
        if title in ("高物等武器", "高物等装备", "高物等首饰", "武圣手套"):
            return "gear_high_ilvl"
        if title.startswith("已鉴定"):
            return "gear_identified_good"
        if title == "热门装备(普通)":
            return "gear_meta_normal"
        if title == "热门装备(魔法)":
            return "gear_meta_magic"
        if title == "热门装备(稀有)":
            return "gear_meta_rare"
        if title in ("机会石底材", "双瓦装备", "裂隙项链、戒指", "镜湖项链、戒指", "迷雾项链"):
            return "gear_special_base"
        if "(稀有)" in title:
            return "jewelry_rare"
        if "(魔法)" in title:
            return "jewelry_magic"
        if "(普通)" in title:
            return "jewelry_normal"
        return "gear_special_base"

    if sec == "开荒装备":
        if "品质" in title:
            return "gear_quality_muted"
        if "稀有" in title:
            return "gear_rare_muted"
        if "魔法" in title:
            return "gear_magic_muted"
        return "gear_normal_muted"

    # 9. Currency / Fragment / Material fallback rules (purely title-driven, 100% idempotent)
    if title in ("卡兰德的魔镜", "辛格拉的发辫"):
        return "cur_t100"
    if title in ("超级赛季通货", "圣物厅钥匙", "起源碎片", "裂隙领主圣器") or title.startswith("超级"):
        return "cur_t30"
    if title in (
        "神圣石",
        "破溃宝珠",
        "完美混沌石",
        "完美崇高石",
        "完美工匠石",
        "完美溶剂",
        "巅峰危机碎片",
        "致命贪婪碎片",
        "征服者碎片",
        "库勒马克之邀",
        "君王之颅",
        "谒王之约",
        "渡鸦倒影",
        "梦魇拟像",
    ):
        return "cur_t1d"
    if title in ("剥离石", "瓦尔培育宝珠", "瓦尔催化注能装置", "建筑师宝珠", "萃取石", "结晶腐化", "裂隙石") or title.startswith("稀有"):
        return "cur_t5c"
    if title in (
        "机会石",
        "混沌石",
        "高级混沌石",
        "高级崇高石",
        "赛季通货",
        "暮光圣物厅钥匙",
        "拟像裂片堆叠",
        "拟像裂片",
        "裂隙碎片",
        "暗影呼唤",
        "重铸三耀之火",
        "神圣之花",
        "秘术溶剂(等级20)",
        "神秘钥匙",
        "卓越维金",
        "合金",
        "星辉矿石",
        "破损三耀之火",
        "孕育赠礼",
        "献祭宝珠",
        "核心失稳装置",
    ) or title.startswith("高级") or title.startswith("完美"):
        return "cur_t1c"
    if title in (
        "低级符文",
        "低等工匠石",
        "富豪石",
        "高级增幅石",
        "增幅石",
        "高级蜕变石",
        "蜕变石",
        "剩余孕育赠礼",
    ):
        return "cur_low"

    return "cur_t1e"


def apply_kaka_color_scheme(rules: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Apply the idempotent, collision-free KaKa category color palette & readable font sizes."""
    for rule in rules:
        style_key = _classify_rule_style(rule)
        if not style_key:
            continue
        preset = _STYLES[style_key]
        rule["text_color"] = preset["text_color"]
        rule["border_color"] = preset["border_color"]
        rule["background_color"] = preset["background_color"]
        rule["minimap_size"] = preset["minimap_size"]
        rule["minimap_color"] = preset["minimap_color"]
        rule["minimap_shape"] = preset["minimap_shape"]
        rule["play_effect"] = preset["play_effect"]
        min_font = int(preset.get("min_font") or 36)
        cur_font = int(rule.get("font_size") or min_font)
        rule["font_size"] = max(cur_font, min_font)
    return rules
