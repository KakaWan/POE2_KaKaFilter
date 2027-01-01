"""Complete Simplified Chinese translations for POE2 base items, uniques, and template base types.

Fills gaps where RePoE2 / official Trade2 CN endpoints omit or delay localized strings,
and strips unreleased 'INCOMPLETE' placeholder uniques.
"""

from __future__ import annotations

import re
from typing import Any

_CJK_RE = re.compile(r"[\u4e00-\u9fff]")

# Complete CN translations for all remaining POE2 base items & template BaseTypes
CN_ITEM_TRANSLATIONS: dict[str, str] = {
    # Template BaseTypes / Currency / Keys / Kalguur / Special
    "Thaumaturgic Flux": "秘术溶剂",
    "Mutated Verisium": "突变维金",
    "Corrupted Verisium": "腐化维金",
    "Founders Verisium": "先驱维金",
    "Fragments of the Past": "往昔残片",
    "Fist of Kalguur": "卡古兰之拳",
    "Bronze Key": "青铜钥匙",
    "Silver Key": "白银钥匙",
    "Gold Key": "黄金钥匙",
    "Gold": "金币",
    "Coin": "硬币",
    "Shard": "碎片",
    # Vault Keys & Trial Coins
    "Zarokh's Reliquary Key: Against the Darkness": "扎洛卡的圣物厅钥匙：抗衡黑暗",
    "Zarokh's Reliquary Key: Temporalis": "扎洛卡的圣物厅钥匙：时空之肌",
    "Test of Cunning Barya": "诡计试炼巨灵之币",
    "Test of Strength Barya": "力量试炼巨灵之币",
    "Test of Time Barya": "时间试炼巨灵之币",
    "Test of Will Barya": "意志试炼巨灵之币",
    # Stackable Currency & Omens
    "Rogue's Marker": "赏金猎人印记",
    "Albino Rhoa Feather": "白化恐喙鸟羽毛",
    "Black Scythe Artifact": "黑镰圣物",
    "Broken Circle Artifact": "碎环圣物",
    "Exotic Coinage": "异域硬币",
    "Order Artifact": "圣杯圣物",
    "Sun Artifact": "艳阳圣物",
    "Omen of Greater Annulment": "强效剥离预兆",
    "Omen of Recombination": "重组预兆",
    "Omen of Dextral Alchemy": "右旋点金预兆",
    "Omen of Dextral Coronation": "右旋加冕预兆",
    "Omen of Sinistral Alchemy": "左旋点金预兆",
    "Omen of Sinistral Coronation": "左旋加冕预兆",
    # Skill Gems
    "Cast on Freeze": "冰冻时施放",
    "Cast on Ignite": "点燃时施放",
    "Cast on Shock": "感电时施放",
    "Conductivity": "导电",
    "Flammability": "易燃",
    "Hypothermia": "急冻",
    "Solar Orb": "烈日宝珠",
    # Support Gems
    "Brutus' Brain": "布鲁图斯之脑",
    "Ancestral Aid": "先祖援助",
    "Arms Length": "一臂之距",
    "Auto Reload": "自动装填",
    "Blindside": "盲区偷袭",
    "Blood Reave": "鲜血掠夺",
    "Catharsis": "宣泄",
    "Charm Bounty": "护符丰饶",
    "Commandment": "诫命",
    "Dauntless": "无畏",
    "Daze": "眩晕",
    "Dazing Cry": "震慑战吼",
    "Deatheater": "噬死",
    "Desperation": "绝境",
    "Devastate": "摧毁",
    "Elemental Confluence": "元素汇流",
    "Excoriate": "剥蚀",
    "Ferocity": "狂暴",
    "First Blood": "第一滴血",
    "Flow": "行云流水",
    "Fluke": "侥幸",
    "Grounding Rod": "避雷针",
    "Heft": "沉重",
    "Hulking Minions": "巨化召唤物",
    "Lasting Ground": "持久地面",
    "Leverage": "借力",
    "Life Bounty": "生命丰饶",
    "Lockdown": "封锁",
    "Magnetic Remnants": "磁化残片",
    "Maim": "瘫痪",
    "Malady": "顽疾",
    "Murderous Intent": "杀意",
    "Outmaneuver": "巧胜",
    "Pin": "钉刺",
    "Potential": "潜能",
    "Premeditation": "蓄谋",
    "Profanity": "亵渎之语",
    "Rally": "鼓舞",
    "Reverberate": "回响",
    "Rime": "白霜",
    "Rusted Spikes": "锈蚀尖刺",
    "Ruthless": "无情",
    "See Red": "暴怒见红",
    "Shock Siphon": "感电虹吸",
    "Slow Potency": "缓速效能",
    "Spar": "切磋",
    "Stormchain": "风暴锁链",
    "Tremors": "余震",
    "Tumult": "骚乱",
    "Unabating": "不息",
    "Unbending": "不屈",
    "Unbreakable": "坚不可摧",
    "Unerring Power": "精准之力",
    "Unsteady Tempo": "失衡节奏",
    "Untouchable": "不可触及",
    "Unyielding": "顽强",
    "Volatile Power": "易爆之力",
    "Wind Wave": "疾风浪潮",
    # Shields / Bucklers / Targes / Foci
    "Mercenary Targe": "佣兵圆盾",
    "Fur-lined Targe": "毛衬圆盾",
    "Ironwood Targe": "铁木圆盾",
    "Cultist Tower Shield": "邪教徒塔盾",
    "Metalworked Tower Shield": "锻金塔盾",
    "Aged Tower Shield": "陈旧塔盾",
    "Descry Crest Shield": "洞察纹章盾",
    "Engraved Crest Shield": "雕纹纹章盾",
    "Painted Crest Shield": "彩绘纹章盾",
    "Coiled Buckler": "盘纹轻盾",
    "Painted Buckler": "彩绘轻盾",
    "Wooden Buckler": "木制轻盾",
    "Jingling Focus": "铃铛法器",
    "Wreath Focus": "花环法器",
    "Antler Focus": "鹿角法器",
    # Helmets
    "Wrapped Cap": "裹布帽",
    "Desert Circlet": "荒漠头环",
    "Skulking Mask": "潜行面具",
    "Soldier Helm": "士兵头盔",
    "Zealot Crown": "狂热者王冠",
    "Avian Tiara": "飞禽头冠",
    "Forest Crown": "森林王冠",
    "Corroded Greathelm": "锈蚀巨盔",
    "Druidic Circlet": "德鲁伊头环",
    "Mailed Crown": "锁甲王冠",
    "Oak Mask": "橡木面具",
    "Rotted Hood": "腐朽兜帽",
    "Lace Hood": "系带兜帽",
    "Wrapped Greathelm": "裹布巨盔",
    "Soldier Greathelm": "士兵巨盔",
    "Guarded Helm": "护面头盔",
    "Face Mask": "护面面具",
    "Felt Cap": "毛毡帽",
    "Brimmed Helm": "宽檐盔",
    "Golden Visage": "黄金面容",
    # Gloves
    "Cambric Wraps": "细布裹手",
    "Captain Gauntlets": "队长护手",
    "Elegant Mitts": "优雅露指手套",
    "Embellished Gloves": "华饰手套",
    "Swift Bracers": "迅捷护腕",
    "Bandage Wraps": "绷带裹手",
    "Braided Cuffs": "编织护腕",
    "Hunting Bracers": "狩猎护腕",
    "Ironmail Gauntlets": "铁链护手",
    "Plate Gauntlets": "板甲护手",
    "Plated Mitts": "镀板露指手套",
    "Aged Cuffs": "陈旧护腕",
    "Sombre Gloves": "暗沉手套",
    # Body Armours
    "Ascetic Garb": "苦行僧法袍",
    "Luxurious Robe": "奢华长袍",
    "Riding Coat": "骑行外套",
    "Sandsworn Cuirass": "沙誓胸甲",
    "Hunting Coat": "狩猎外套",
    "Rugged Cuirass": "粗犷胸甲",
    "Scoundrel Armour": "无赖护甲",
    "Barbarian Plate": "野蛮人板甲",
    "Ring Mail": "环锁甲",
    "Templar Vestments": "圣堂法衣",
    "Anchorite Garb": "隐士法袍",
    "Wayfarer Jacket": "旅人夹克",
    "Mail Vestments": "锁甲法衣",
    "Marabout Garb": "隐修士长袍",
    "Vagabond Armour": "流浪护甲",
    "Hexer's Robe": "咒术师长袍",
    "Waxed Jacket": "涂蜡夹克",
    "Pelt Mantle": "毛皮披肩",
    "Feathered Robe": "羽饰长袍",
    "Quilted Vest": "棉衬背心",
    # Boots
    "Bound Leggings": "束带护腿",
    "Goldwork Sabatons": "金工铁靴",
    "Lionheart Greaves": "狮心胫甲",
    "Silverbuckled Shoes": "银扣短靴",
    "Sleek Boots": "光滑长靴",
    "Laced Sandals": "系带凉鞋",
    "Plated Greaves": "板甲胫甲",
    "Soldiering Sabatons": "征战铁靴",
    "Wayfarer Shoes": "旅人短靴",
    "Lattice Sandals": "格纹便鞋",
    "Laced Boots": "系带长靴",
    "Padded Leggings": "软垫护腿",
    # Weapons
    "Plate Piercer": "破甲匕首",
    "Dread Hatchet": "恐惧手斧",
    "Profane Cleaver": "亵渎砍斧",
    "Battle Axe": "战斧",
    "Fury Cleaver": "狂怒砍斧",
    "Boarding Hatchet": "登船手斧",
    "Sacrificial Axe": "献祭之斧",
    "Carving Hatchet": "雕琢手斧",
    "Crescent Axe": "新月斧",
    "Extended Cleaver": "长柄砍斧",
    "Bandit Mace": "强盗钉头锤",
    "Battle Pick": "战镐",
    "Flared Mace": "扩口钉头锤",
    "Calescent Hammer": "炽热战锤",
    "Greatsword": "巨剑",
    "Covetous Blade": "贪婪之刃",
    "Vile Greataxe": "邪恶巨斧",
    "Monument Greataxe": "纪念巨斧",
    "Ceremonial Halberd": "仪式战戟",
    "Ember Greataxe": "余烬巨斧",
    "Reaver Glaive": "掠夺者长刀",
    "Rending Halberd": "撕裂战戟",
    "Savage Greataxe": "蛮荒巨斧",
    "Elegant Glaive": "优雅长刀",
    "Arched Greataxe": "弧刃巨斧",
    "Light Halberd": "轻型战戟",
    "Fanatic Greathammer": "狂热巨锤",
    "Blacksmith Maul": "铁匠重锤",
    "Snakewood Greathammer": "蛇木巨锤",
    "Guardian Bow": "守护之弓",
    "Greatbow": "巨弓",
    "Rider Bow": "骑手弓",
    "Protector Bow": "护卫之弓",
    "Snakewood Shortbow": "蛇木短弓",
    "Intricate Crossbow": "精巧弩",
    "Engraved Crossbow": "雕纹弩",
    "Stout Crossbow": "坚固弩",
    "Bleak Crossbow": "荒凉弩",
    "Esoteric Crossbow": "秘奥弩",
    "Cannonade Crossbow": "轰鸣重弩",
    "Twin Crossbow": "双发弩",
    "Painted Crossbow": "彩绘弩",
    "Robust Crossbow": "厚重弩",
    "Blackfire Crossbow": "黑焰弩",
    "Taut Crossbow": "紧绷弩",
    "Construct Crossbow": "构装弩",
    "Bombard Crossbow": "炮击弩",
    "Tense Crossbow": "拉紧弩",
    "Makeshift Crossbow": "简易弩",
    "Arcing Quarterstaff": "电弧细杖",
    "Reaching Quarterstaff": "长距细杖",
    "Crackling Quarterstaff": "爆裂细杖",
    "Gothic Quarterstaff": "哥特细杖",
    "Abyssal Flail": "深渊链锤",
    "Great Flail": "巨型链锤",
    "Tearing Flail": "撕裂链锤",
    "Icicle Flail": "冰柱链锤",
    "Guarded Flail": "护手链锤",
    "Ring Flail": "圆环链锤",
    "Stone Flail": "石制链锤",
    "Slender Flail": "纤细链锤",
    "Chain Flail": "铁链锤",
    "Stalking Spear": "追猎长矛",
    "Swift Spear": "迅捷长矛",
    "Coursing Spear": "疾奔长矛",
    "Steelhead Spear": "钢尖长矛",
    "Broad Spear": "阔刃长矛",
    "War Spear": "战争长矛",
    "Fury Talisman": "狂怒魔符",
    "Howling Talisman": "嚎叫魔符",
}

# Complete CN translations for all remaining POE2 Unique items
CN_UNIQUE_TRANSLATIONS: dict[str, str] = {
    "The Remembered Tales": "铭记传说",
    "Abyssus": "深渊之唤",
    "Caged Mammoth": "囚笼猛犸",
    "Duskblight": "暮光枯萎",
    "Empire's Grasp": "帝国之握",
    "Fidelio": "菲德里奥",
    "Sable Edge": "黑貂之刃",
    "Sorrowshroud": "悲伤裹尸布",
    "Stalwart Ode": "坚毅颂歌",
    "The Celestial Brace": "星界护腕",
    "Torchoak Step": "火炬橡步",
    "Windripper": "裂风",
    "Redflare Conduit": "赤焰导管",
    "The Honoured Dead": "荣光逝者",
    "Essentia Sanguis": "血色精髓",
    "Hand of Wisdom and Action": "智行之手",
    "Nightwalker": "夜行者",
    "Keeper of the Arc": "弧光守卫",
    "The Deepest Tower": "最深之塔",
    "Valako's Vice": "瓦拉科之钳",
    "Vow of Naoma": "娜奥玛之誓",
    "Forbidden Gaze": "禁忌凝视",
    "Guiding Palm": "指引之掌",
    "Guiding Palm of the Eye": "指引之掌：慧眼",
    "Guiding Palm of the Heart": "指引之掌：炽心",
    "Guiding Palm of the Mind": "指引之掌：灵识",
    "Palm of the Dreamer": "梦境之掌",
    "Sacred Flame": "神圣之焰",
    "Sandstorm Visage": "沙暴面容",
    "Daevata's Wind": "戴瓦塔之风",
    "The Wailing Wall": "哀嚎之墙",
    "Double Vision": "双重视觉",
    "Black Sun Crest": "黑日之冠",
    "Blessed Bonds": "祝福羁绊",
    "Bones of Ullr": "乌勒尔之骨",
    "Icetomb": "冰墓",
    "Irongrasp": "铁握",
    "Killjoy": "扫兴者",
    "Radiant Grief": "耀辉之悲",
    "Shackles of the Wretched": "悲惨之镣",
    "Sierran Inheritance": "谢拉遗产",
    "Skysliver": "裂空银锋",
    "The Dancing Dervish": "舞动之刃",
    "Candlemaker": "制烛者",
    "Ezomyte Peak": "艾兹麦之巅",
    "Briarpatch": "荆棘丛",
    "Erian's Cobble": "艾瑞安之石",
    "Gloomform": "幽暗形态",
    "Ironbound": "铁缚",
    "The Black Doubt": "漆黑疑云",
    "The Sentry": "哨兵",
    "Chainsting": "锁链毒刺",
    "Effigy of Cruelty": "残酷雕像",
    "Goldrim": "金缕帽",
    "Greentusk": "绿牙",
    "Mask of the Sanguimancer": "血术师面具",
    "Agnar": "阿格纳",
    "Merit of Service": "服役勋章",
    "Greymake": "灰造",
    "Nocturne": "夜曲",
    "Rampart Raptor": "壁垒猛禽",
    "Seske's Spoon": "塞斯克之匙",
    "Shiversting": "寒颤之刺",
    "Tyranny's Grip": "暴政之握",
    "Foxshade": "狐影",
    "Wylund's Stake": "怀伦德之桩",
    "Demigod's Virtue": "半神之德",
    "Mist Whisper": "迷雾低语",
    "Kingsguard": "皇家卫甲",
}

# Essential template BaseTypes that should always exist in poe2_base_items.json so rule chips display Chinese
EXTRA_TEMPLATE_BASE_ITEMS: list[dict[str, Any]] = [
    {"en": "Thaumaturgic Flux", "zh": "秘术溶剂", "cls": "Stackable Currency", "cls_zh": "可堆叠通货", "grp": "通货与材料", "lvl": 0},
    {"en": "Mutated Verisium", "zh": "突变维金", "cls": "Stackable Currency", "cls_zh": "可堆叠通货", "grp": "通货与材料", "lvl": 0},
    {"en": "Corrupted Verisium", "zh": "腐化维金", "cls": "Stackable Currency", "cls_zh": "可堆叠通货", "grp": "通货与材料", "lvl": 0},
    {"en": "Founders Verisium", "zh": "先驱维金", "cls": "Stackable Currency", "cls_zh": "可堆叠通货", "grp": "通货与材料", "lvl": 0},
    {"en": "Fragments of the Past", "zh": "往昔残片", "cls": "Skill Gem", "cls_zh": "技能宝石", "grp": "宝石", "lvl": 0},
    {"en": "Fist of Kalguur", "zh": "卡古兰之拳", "cls": "Support Gem", "cls_zh": "辅助宝石", "grp": "宝石", "lvl": 0},
    {"en": "Bronze Key", "zh": "青铜钥匙", "cls": "Instance Local Items", "cls_zh": "副本专属物品", "grp": "地图与碑牌", "lvl": 0},
    {"en": "Silver Key", "zh": "白银钥匙", "cls": "Instance Local Items", "cls_zh": "副本专属物品", "grp": "地图与碑牌", "lvl": 0},
    {"en": "Gold Key", "zh": "黄金钥匙", "cls": "Instance Local Items", "cls_zh": "副本专属物品", "grp": "地图与碑牌", "lvl": 0},
    {"en": "Gold", "zh": "金币", "cls": "Currency", "cls_zh": "通货", "grp": "通货与材料", "lvl": 0},
    {"en": "Coin", "zh": "硬币", "cls": "Currency", "cls_zh": "通货", "grp": "通货与材料", "lvl": 0},
    {"en": "Shard", "zh": "碎片", "cls": "Currency", "cls_zh": "通货", "grp": "通货与材料", "lvl": 0},
]


def _has_cjk(text: str) -> bool:
    return bool(_CJK_RE.search(str(text or "")))


def apply_cn_catalog_translations(catalog: dict[str, Any]) -> dict[str, Any]:
    """Ensure 100% Simplified Chinese coverage across items, uniques, and classes in poe2_base_items.json."""
    items: list[dict[str, Any]] = list(catalog.get("items") or [])
    uniques: list[dict[str, Any]] = list(catalog.get("uniques") or [])

    # 1. Build existing EN -> ZH lookup from already-translated items & uniques
    item_zh: dict[str, str] = dict(CN_ITEM_TRANSLATIONS)
    for it in items:
        if isinstance(it, dict) and it.get("en") and _has_cjk(it.get("zh", "")):
            item_zh.setdefault(str(it["en"]), str(it["zh"]))

    unique_zh: dict[str, str] = dict(CN_UNIQUE_TRANSLATIONS)
    for u in uniques:
        if isinstance(u, dict) and u.get("u_en") and _has_cjk(u.get("u_zh", "")):
            unique_zh.setdefault(str(u["u_en"]), str(u["u_zh"]))

    def _translate_item_en(en: str) -> str:
        if en in item_zh:
            return item_zh[en]
        if en.startswith("Runemastered "):
            sub = en[len("Runemastered ") :]
            sub_zh = item_zh.get(sub)
            if sub_zh and _has_cjk(sub_zh):
                return f"符文大师·{sub_zh}"
        if en.startswith("Runeforged "):
            sub = en[len("Runeforged ") :]
            sub_zh = item_zh.get(sub)
            if sub_zh and _has_cjk(sub_zh):
                return f"符文锻造·{sub_zh}"
        if en.startswith("Legacy of "):
            sub = en[len("Legacy of ") :]
            sub_zh = unique_zh.get(sub) or item_zh.get(sub)
            if sub_zh and _has_cjk(sub_zh):
                return f"遗赠：{sub_zh}"
        return en

    # 2. Translate all items & ensure essential template base items exist
    existing_en = set()
    for it in items:
        if not isinstance(it, dict):
            continue
        en = str(it.get("en") or "").strip()
        if not en:
            continue
        existing_en.add(en)
        if not _has_cjk(it.get("zh", "")):
            zh = _translate_item_en(en)
            if _has_cjk(zh):
                it["zh"] = zh
                item_zh[en] = zh

    for extra in EXTRA_TEMPLATE_BASE_ITEMS:
        if extra["en"] not in existing_en:
            items.append(dict(extra))
            item_zh[extra["en"]] = extra["zh"]
            existing_en.add(extra["en"])

    # 3. Clean out unreleased 'INCOMPLETE' placeholder uniques & translate remaining uniques + base names
    cleaned_uniques: list[dict[str, Any]] = []
    for u in uniques:
        if not isinstance(u, dict):
            continue
        u_en = str(u.get("u_en") or "").strip()
        u_zh = str(u.get("u_zh") or "").strip()
        if u_en.upper() == "INCOMPLETE" or u_zh.upper() == "INCOMPLETE":
            continue
        if not _has_cjk(u_zh):
            cand = unique_zh.get(u_en)
            if cand and _has_cjk(cand):
                u["u_zh"] = cand
        base_en = str(u.get("en") or "").strip()
        if base_en and not _has_cjk(u.get("zh", "")):
            base_zh = _translate_item_en(base_en)
            if _has_cjk(base_zh):
                u["zh"] = base_zh
        cleaned_uniques.append(u)

    catalog["items"] = items
    catalog["uniques"] = cleaned_uniques
    return catalog
