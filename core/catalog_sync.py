"""Compliant 4-source free POE2 CN item catalog synchronizer for KaKa Filter.

Zero CC BY-NC-SA third-party wiki scraping; 100% compliant free public sources:
  1. RePoE2 (MIT License, repoe-fork.github.io/poe2 + jsDelivr mirror):
     authoritative BaseTypes, official POE2 filter Classes, drop_level (zh-TW used ONLY internally for EN<->CN alignment, never displayed!).
  2. Official Tencent CN Trade2 API (https://poe.game.qq.com/api/trade2/data/items):
     first-party CN Simplified Chinese names for equipment, gems, currencies, maps, and uniques.
  3. Official GGG International Trade2 API (https://www.pathofexile.com/api/trade2/data/items):
     first-party English BaseTypes for cross-validation and catching brand-new patch items.
  4. Local CN Market Price Cache (poecurrency.top + POE2 Tablet Market):
     4th-layer CN Simplified Chinese calibration for tradable currencies, runes, omens, and tablets.

Strictly excludes:
  - Quest Items (always shown natively by POE2 filters)
  - Deprecated *_OLD classes, engine-internal/hidden classes, and POE1 legacy residual items
  - International Traditional Chinese translations (CN Simplified Chinese ONLY; falls back to English if not yet in CN)
"""

from __future__ import annotations

import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import time
import urllib.request
from typing import Any

from .cn_catalog_patch import apply_cn_catalog_translations

# Official POE2 droppable filter Classes:
# (RePoE2 item_class_id, Filter Class EN, CN label, group, optional filter_en override)
CLASS_SPECS: list[tuple[str, str, str, str, str | None]] = [
    # Weapons
    ("Wand", "Wands", "法杖", "武器", None),
    ("Bow", "Bows", "弓", "武器", None),
    ("Crossbow", "Crossbows", "弩", "武器", None),
    ("Warstaff", "Quarterstaves", "细杖", "武器", None),
    ("Staff", "Staves", "长杖", "武器", None),
    ("Sceptre", "Sceptres", "权杖", "武器", None),
    ("Spear", "Spears", "长矛", "武器", None),
    ("One Hand Mace", "One Hand Maces", "单手锤", "武器", None),
    ("Two Hand Mace", "Two Hand Maces", "双手锤", "武器", None),
    ("One Hand Sword", "One Hand Swords", "单手剑", "武器", None),
    ("Two Hand Sword", "Two Hand Swords", "双手剑", "武器", None),
    ("One Hand Axe", "One Hand Axes", "单手斧", "武器", None),
    ("Two Hand Axe", "Two Hand Axes", "双手斧", "武器", None),
    ("Dagger", "Daggers", "匕首", "武器", None),
    ("Claw", "Claws", "爪", "武器", None),
    ("Flail", "Flails", "链锤", "武器", None),
    ("Talisman", "Talismans", "魔符", "武器", None),
    ("TrapTool", "Traps", "陷阱", "武器", None),
    # Armours
    ("Body Armour", "Body Armours", "胸甲", "护甲", None),
    ("Helmet", "Helmets", "头盔", "护甲", None),
    ("Gloves", "Gloves", "手套", "护甲", None),
    ("Boots", "Boots", "鞋子", "护甲", None),
    # Off-hand
    ("Shield", "Shields", "盾牌", "副手", None),
    ("TowerShield", "Tower Shields", "塔盾", "副手", "Shields"),
    ("CrestShield", "Crest Shields", "纹章盾", "副手", "Shields"),
    ("Targe", "Targes", "圆盾", "副手", None),
    ("Buckler", "Bucklers", "轻盾", "副手", None),
    ("Focus", "Foci", "法器", "副手", None),
    ("Quiver", "Quivers", "箭袋", "副手", None),
    # Accessories & Jewels
    ("Ring", "Rings", "戒指", "饰品", None),
    ("Amulet", "Amulets", "项链", "饰品", None),
    ("Belt", "Belts", "腰带", "饰品", None),
    ("Jewel", "Jewels", "珠宝", "珠宝", None),
    # Flasks & Charms
    ("LifeFlask", "Life Flasks", "生命药剂", "药剂", None),
    ("ManaFlask", "Mana Flasks", "魔力药剂", "药剂", None),
    ("UtilityFlask", "Charms", "护符", "药剂", None),
    # Maps / Tablets / Endgame
    ("Map", "Waystones", "引路石", "地图与碑牌", None),
    ("TowerAugmentation", "Tablet", "先驱碑牌", "地图与碑牌", None),
    ("MapFragment", "Map Fragments", "地图碎片", "地图与碑牌", None),
    ("PinnacleKey", "Pinnacle Keys", "巅峰钥匙", "地图与碑牌", None),
    ("PinnacleKeyStackable", "Pinnacle Keys", "巅峰钥匙", "地图与碑牌", None),
    ("VaultKey", "Vault Keys", "宝库钥匙", "地图与碑牌", None),
    ("Breachstone", "Breachstone", "裂隙石", "地图与碑牌", None),
    ("AtlasCurrency", "Map Fragments", "地图碎片", "地图与碑牌", None),
    ("BrequelFruit", "Wombgifts", "孕育赠礼", "地图与碑牌", None),
    ("Expedition2Logbooks", "Expedition Logbook", "探险日志", "地图与碑牌", None),
    ("ItemisedSanctum", "Trial Coins", "试炼硬币", "地图与碑牌", None),
    ("UltimatumKey", "Inscribed Ultimatum", "铭刻通牒", "地图与碑牌", None),
    ("Relic", "Relics", "圣物", "地图与碑牌", None),
    # Currency / Materials / Gems
    ("StackableCurrency", "Stackable Currency", "可堆叠通货", "通货与材料", None),
    ("Currency", "Currency", "通货", "通货与材料", None),
    ("IncubatorStackable", "Stackable Currency", "可堆叠通货", "通货与材料", None),
    ("SoulCore", "Augment", "符文 / 增幅器", "通货与材料", None),
    ("Omen", "Omen", "预兆", "通货与材料", None),
    ("UncutSkillGemStackable", "Uncut Skill Gems", "未雕刻技能宝石", "宝石", None),
    ("UncutSupportGemStackable", "Uncut Support Gems", "未雕刻辅助宝石", "宝石", None),
    ("UncutReservationGemStackable", "Uncut Spirit Gems", "未雕刻精魂宝石", "宝石", None),
    ("Support Skill Gem", "Support Gem", "辅助宝石", "宝石", None),
    ("Active Skill Gem", "Skill Gem", "技能宝石", "宝石", None),
    ("Meta Skill Gem", "Skill Gem", "技能宝石", "宝石", None),
]

# Deprecated, Quest, engine-internal, and POE1-only non-droppable classes (always excluded)
IGNORED_ITEM_CLASSES: set[str] = {
    "QuestItem",
    "HiddenItem",
    "ConventionTreasure",
    "Microtransaction",
    "InstanceLocalItem",
    "ArchnemesisMod",
    "PantheonSoul",
    "HeistContract",
    "HeistBlueprint",
    "HeistObjective",
    "HeistEquipmentWeapon",
    "HeistEquipmentTool",
    "HeistEquipmentUtility",
    "HeistEquipmentReward",
    "DivinationCard",
    "MemoryLine",
    "AtlasUpgradeItem",
    "SentinelDrone",
    "GiftBox",
    "DelveSocketableCurrency",
    "DelveStackableSocketableCurrency",
    "UniqueFragment",
    "MiscMapItem",
    "Incubator",
    "FishingRod",
    "SanctumSpecialRelic",
    "IncursionArm",
    "IncursionLeg",
    "IncursionItem",
    "SkillGemToken",
    "AssassinCoin",
}

# Free MIT-licensed RePoE2 endpoints (official GitHub Pages CDN + jsDelivr mirror)
REPOE2_BASES = (
    "https://repoe-fork.github.io/poe2",
    "https://cdn.jsdelivr.net/gh/repoe-fork/repoe-fork.github.io@master/poe2",
)

# Official first-party Trade2 read-only item metadata endpoints
TRADE2_CN_ITEMS_URL = "https://poe.game.qq.com/api/trade2/data/items"
TRADE2_EN_ITEMS_URL = "https://www.pathofexile.com/api/trade2/data/items"

_GROUP_FALLBACK_ZH: dict[str, tuple[str, str, str]] = {
    "accessory": ("Amulets", "饰品", "饰品"),
    "armour": ("Body Armours", "护甲", "护甲"),
    "weapon": ("One Hand Swords", "武器", "武器"),
    "flask": ("Life Flasks", "药剂", "药剂"),
    "jewel": ("Jewels", "珠宝", "珠宝"),
    "gem": ("Support Gem", "宝石", "宝石"),
    "map": ("Map Fragments", "地图与碎片", "地图与碑牌"),
    "currency": ("Stackable Currency", "通货与材料", "通货与材料"),
    "sanctum": ("Relics", "圣物", "地图与碑牌"),
    "wombgift": ("Wombgifts", "孕育赠礼", "地图与碑牌"),
}

# Official CN names for basic non-traded POE2 items (Waystones / Uncut Gems / Scrolls / Shards)
_CN_CORE_STATIC_NAMES: dict[str, str] = {
    "Scroll of Wisdom": "知识卷轴",
    "Transmutation Shard": "蜕变碎片",
    "Regal Shard": "富豪碎片",
    "Artificer's Shard": "巧匠碎片",
    "Chance Shard": "机会石碎片",
    "Uncut Skill Gem": "未雕刻技能宝石",
    "Uncut Support Gem": "未雕刻辅助宝石",
    "Uncut Spirit Gem": "未雕刻精魂宝石",
    "Vaal Siphoner": "瓦尔虹吸者",
    "Breachstone": "裂隙石",
    "Simulacrum": "梦魇拟像",
    "Sacred Bloom": "神圣之花",
    "Inscribed Ultimatum": "贪婪战书",
    "Djinn Barya": "巨灵之币",
    "Expedition Logbook": "先祖秘藏日志",
    "Twilight Reliquary Key": "暮光圣物厅钥匙",
}

_WAYSTONE_TIER_RE = re.compile(r"^Waystone \(Tier (\d+)\)$")
_UNCUT_GEM_LVL_RE = re.compile(r"^Uncut (Skill|Support|Spirit) Gem \(Level (\d+)\)$")

_CJK_RE = re.compile(r"[\u4e00-\u9fff]")
_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

# Internal Traditional -> Simplified table used ONLY to align RePoE2 zh-TW with official CN Trade2 names
# (NEVER emitted directly to users as an item's Chinese display name!)
_T2S_RAW = (
    "劍剑 槍枪 錘锤 鎚锤 鉤钩 鈞钧 鐵铁 鋼钢 銀银 銅铜 錫锡 鉛铅 錄录 鋒锋 鎖锁 鎧铠 鏈链 鍛锻 鑄铸 釘钉 鋸锯 鑿凿 鑰钥 鏡镜 鐘钟 鍾钟 鑽钻 鑲镶 鍍镀 錦锦 鋁铝 銘铭 鏽锈 "
    "護护 飾饰 頭头 頂顶 額额 頸颈 環环 縛缚 帶带 襪袜 褲裤 襲袭 裝装 織织 絲丝 絨绒 緞缎 紗纱 繡绣 縫缝 綻绽 縞缟 績绩 網网 羅罗 紋纹 縷缕 繩绳 維维 編编 緣缘 纏缠 續续 纖纤 "
    "權权 雙双 單单 兩两 輕轻 長长 寬宽 細细 圓圆 彎弯 銳锐 鈍钝 堅坚 剛刚 強强 勁劲 惡恶 殘残 慘惨 滅灭 絕绝 斷断 擊击 斬斩 殺杀 獵猎 "
    "靈灵 聖圣 賢贤 術术 師师 學学 覺觉 啟启 預预 記记 誌志 謎谜 語语 論论 詞词 詩诗 詠咏 頌颂 讚赞 譽誉 證证 試试 驗验 審审 誠诚 誼谊 謀谋 講讲 說说 誘诱 誦诵 詛诅 "
    "龍龙 鳳凤 鶴鹤 鷹鹰 鴉鸦 烏乌 鳥鸟 獸兽 獅狮 蟲虫 蠍蝎 蟻蚁 蟬蝉 魚鱼 鯨鲸 龜龟 貝贝 鱗鳞 殼壳 顱颅 齒齿 "
    "熾炽 燒烧 煉炼 燼烬 煙烟 燭烛 燈灯 爐炉 燦灿 爛烂 爍烁 輝辉 閃闪 電电 雲云 霧雾 凍冻 凜凛 淒凄 涼凉 風风 颶飓 嵐岚 濤涛 淵渊 澤泽 塵尘 礦矿 巖岩 峽峡 嶺岭 嶽岳 "
    "紅红 藍蓝 綠绿 黃黄 蒼苍 緋绯 絳绛 陰阴 陽阳 晝昼 曉晓 暉晖 暈晕 曖暧 詭诡 異异 夢梦 虛虚 實实 眞真 偽伪 "
    "時时 間间 歲岁 歷历 紀纪 舊旧 遠远 遺遗 棄弃 敗败 損损 毀毁 廢废 蕪芜 蝕蚀 濁浊 穢秽 瘟瘟 災灾 禍祸 難难 傷伤 創创 淚泪 慟恸 憤愤 懼惧 驚惊 駭骇 憂忧 鬱郁 憐怜 憫悯 悅悦 樂乐 歡欢 慶庆 榮荣 華华 麗丽 豔艳 潔洁 淨净 濃浓 潤润 濕湿 乾干 "
    "寶宝 貴贵 豐丰 滿满 興兴 雜杂 亂乱 紛纷 紜纭 廣广 闊阔 遼辽 遙遥 邊边 際际 國国 鎮镇 鄉乡 莊庄 宮宫 廟庙 壇坛 橋桥 關关 門门 戶户 牆墙 階阶 級级 層层 疊叠 "
    "戰战 鬥斗 爭争 奪夺 勝胜 傑杰 將将 帥帅 軍军 騎骑 衛卫 禦御 擲掷 標标 幟帜 號号 璽玺 "
    "樹树 葉叶 幹干 條条 叢丛 荊荆 蘿萝 葦苇 蓮莲 蘭兰 柳柳 楓枫 樺桦 櫟栎 櫻樱 穀谷 麥麦 藥药 劑剂 湯汤 飲饮 釀酿 "
    "點点 劃划 構构 築筑 製制 產产 業业 藝艺 緻致 膩腻 樸朴 簡简 複复 貧贫 窮穷 賤贱 謙谦 遜逊 驕骄 聰聪 遲迟 滯滞 靜静 寧宁 謐谧 囂嚣 鬧闹 騷骚 動动 搖摇 擺摆 顫颤 "
    "魎魉 屍尸 髏髅 殭僵 結结 離离 別别 歸归 還还 來来 進进 昇升 開开 閉闭 終终 巔巅 極极 盡尽 獨独 眾众 夥伙 侶侣 敵敌 親亲 後后 繼继 傳传 統统 "
    "項项 墜坠 瑪玛 礫砾 磚砖 瓏珑 璨璨 萬万 億亿 數数 計计 總总 額额 價价 費费 幣币 錢钱 財财 貨货 資资 庫库 儲储 蓄蓄 積积 塊块 顆颗 對对 隻只 桿杆 鉞钺 鐮镰 "
    "祭祭 儀仪 險险 譫谵 視视 贈赠 禮礼 捲卷 軸轴 甕瓮 員员 導导 俠侠 盜盗 賊贼 傭佣 領领 執执 奪夺 艦舰 閥阀 "
    "際际 體体 譯译 釋释 稱称 謂谓 碼码 類类 別别 種种 屬属 質质 爾尔 鑑鉴 蛻蜕 變变 機机 剝剥 離离 無无 恆恒 迴回 運运 贖赎 懲惩 罰罚 獻献 犧牺 魘魇 瘋疯 啟启 隱隐 脛胫 連连 齊齐 準准 蹤踪 喚唤 馭驭 壓压 錮锢 縛缚 捕捕 狩狩 蒼苍 纏缠 縫缝 綻绽 纖纤"
)

_T2S_MAP: dict[str, str] = {}
for _tok in _T2S_RAW.split():
    if len(_tok) == 2 and _tok[0] != _tok[1]:
        _T2S_MAP[_tok[0]] = _tok[1]

_ITEM_SUFFIXES = (
    "双手巨剑", "双手锤", "单手锤", "单手剑", "双手剑", "单手斧", "双手斧",
    "长矛", "战矛", "短矛", "法杖", "长杖", "细杖", "权杖", "魔符",
    "短弓", "长弓", "重弓", "战弓", "巨弓", "复合弓", "弓",
    "重弩", "轻弩", "连弩", "弩", "连枷", "链锤", "战锤", "重锤", "巨锤", "锤",
    "短剑", "长剑", "巨剑", "利剑", "之刃", "之剑", "匕首", "短刀", "战斧", "巨斧", "斧",
    "护身符", "项链", "戒指", "腰带", "箭袋", "塔盾", "纹章盾", "圆盾", "轻盾", "盾", "法器",
    "生命药剂", "魔力药剂", "药剂", "咒符", "护符",
    "背心", "外套", "外衣", "束衣", "长袍", "法袍", "护甲", "胸甲", "板甲", "链甲", "鳞甲", "斗篷", "长衣", "祭服", "礼服",
    "头盔", "战盔", "巨盔", "头环", "冠冕", "皇冠", "面具", "假面", "兜帽", "帽",
    "手套", "护手", "护腕", "裹手", "臂甲", "手",
    "战靴", "长靴", "胫甲", "凉鞋", "软鞋", "靴", "鞋",
)


def _to_simp_align_only(text: str) -> str:
    """Internal Traditional -> Simplified conversion strictly for matching EN<->CN Trade2 entries."""
    if not text:
        return ""
    return "".join(_T2S_MAP.get(ch, ch) for ch in text)


def _split_stem_suffix(name: str) -> tuple[str, str]:
    for suf in _ITEM_SUFFIXES:
        if name.endswith(suf) and len(name) > len(suf):
            return name[: -len(suf)], suf
    return name, ""


def _is_internal_or_deprecated_name(name: str) -> bool:
    s = (name or "").strip()
    if not s:
        return True
    up = s.upper()
    return s.startswith("[DNT]") or "[UNUSED]" in up or "(NOT VISIBLE TO PLAYERS)" in up


def _is_ignored_item_class(cid: str) -> bool:
    c = (cid or "").strip()
    if not c:
        return True
    if c in IGNORED_ITEM_CLASSES:
        return True
    if c.endswith("_OLD") or "_OLD_" in c:
        return True
    return False


def _cn_pattern_name(en_name: str) -> str:
    """Official CN naming for numbered Waystones and Uncut Gems."""
    if en_name in _CN_CORE_STATIC_NAMES:
        return _CN_CORE_STATIC_NAMES[en_name]
    m_ws = _WAYSTONE_TIER_RE.match(en_name)
    if m_ws:
        return f"引路石（{m_ws.group(1)} 阶）"
    m_ug = _UNCUT_GEM_LVL_RE.match(en_name)
    if m_ug:
        kind_zh = {"Skill": "技能", "Support": "辅助", "Spirit": "精魂"}[m_ug.group(1)]
        return f"未雕刻{kind_zh}宝石（等级 {m_ug.group(2)}）"
    return ""


def _alignment_score(en_name: str, tw_name: str, cn_name: str) -> float:
    """Score how likely an official CN Trade2 base name matches an EN BaseType via RePoE2 zh-TW."""
    s_tw = _to_simp_align_only(tw_name)
    if not s_tw or not cn_name:
        return 0.0
    if s_tw == cn_name:
        return 14.0

    stem_tw, suf_tw = _split_stem_suffix(s_tw)
    stem_cn, suf_cn = _split_stem_suffix(cn_name)
    set_a, set_b = set(stem_tw), set(stem_cn)
    inter = len(set_a & set_b)
    stem_dice = (2.0 * inter) / (len(set_a) + len(set_b)) if (set_a and set_b) else 0.0
    stem_score = 10.0 if (stem_tw and stem_tw == stem_cn) else stem_dice * 8.0

    suf_bonus = 0.0
    if suf_tw and suf_cn:
        if suf_tw == suf_cn:
            suf_bonus = 1.5
        elif suf_tw[-1] == suf_cn[-1]:
            suf_bonus = 0.8
        else:
            suf_bonus = -1.5

    pre_bonus = 0.0
    if en_name.startswith("Runemastered ") and cn_name.startswith("符文师匠"):
        pre_bonus = 3.0
    elif en_name.startswith("Runeforged ") and cn_name.startswith("符文") and not cn_name.startswith("符文师匠"):
        pre_bonus = 2.5
    elif not en_name.startswith(("Runeforged ", "Runemastered ")) and cn_name.startswith("符文"):
        pre_bonus = -3.0
    elif en_name.startswith(("Runeforged ", "Runemastered ")) and not cn_name.startswith("符文"):
        pre_bonus = -3.0

    return stem_score + suf_bonus + pre_bonus - 1.0


def align_trade2_ordered_lists(
    en_list: list[str],
    cn_list: list[str],
    en_to_tw: dict[str, str],
) -> dict[str, str]:
    """Align ordered EN & CN Trade2 base lists using exact 1-to-1 matching or banded Needleman-Wunsch DP."""
    n, m = len(en_list), len(cn_list)
    if n == 0 or m == 0:
        return {}
    if n == m:
        return {en_list[i]: cn_list[i] for i in range(n) if _CJK_RE.search(cn_list[i])}

    band = abs(n - m) + 45
    neg_inf = -1e9
    dp: list[dict[int, float]] = [{} for _ in range(n + 1)]
    bt: list[dict[int, int]] = [{} for _ in range(n + 1)]
    dp[0][0] = 0.0
    gap_en = -0.6
    gap_cn = -1.2

    for i in range(n + 1):
        j_lo = max(0, i - band)
        j_hi = min(m, i + band)
        for j in range(j_lo, j_hi + 1):
            if i == 0 and j == 0:
                continue
            best = neg_inf
            move = 0
            if i > 0 and j > 0 and (j - 1) in dp[i - 1]:
                sc = _alignment_score(en_list[i - 1], en_to_tw.get(en_list[i - 1], ""), cn_list[j - 1])
                val = dp[i - 1][j - 1] + sc
                if val > best:
                    best, move = val, 1
            if i > 0 and j in dp[i - 1]:
                val = dp[i - 1][j] + gap_en
                if val > best:
                    best, move = val, 2
            if j > 0 and (j - 1) in dp[i]:
                val = dp[i][j - 1] + gap_cn
                if val > best:
                    best, move = val, 3
            if best > neg_inf / 2:
                dp[i][j] = best
                bt[i][j] = move

    aligned: dict[str, str] = {}
    i, j = n, m
    while i > 0 or j > 0:
        mv = bt[i].get(j, 2 if i > 0 else 3)
        if mv == 1:
            en_name = en_list[i - 1]
            cn_name = cn_list[j - 1]
            if _CJK_RE.search(cn_name):
                aligned[en_name] = cn_name
            i -= 1
            j -= 1
        elif mv == 2:
            i -= 1
        else:
            j -= 1
    return aligned


def _match_unordered_cn_names(
    en_candidates: list[str],
    cn_pool: list[str],
    en_to_tw: dict[str, str],
) -> dict[str, str]:
    """High-precision matching for unordered Trade2 groups (currency/map) using RePoE2 zh-TW as bridge."""
    cn_set = {c for c in cn_pool if _CJK_RE.search(c)}
    if not cn_set:
        return {}
    matched: dict[str, str] = {}
    used_cn: set[str] = set()
    for en_name in en_candidates:
        s_tw = _to_simp_align_only(en_to_tw.get(en_name, ""))
        if s_tw and s_tw in cn_set and s_tw not in used_cn:
            matched[en_name] = s_tw
            used_cn.add(s_tw)
    remaining_cn = [c for c in cn_pool if c in cn_set and c not in used_cn]
    for en_name in en_candidates:
        if en_name in matched:
            continue
        tw = en_to_tw.get(en_name, "")
        if not tw:
            continue
        best_c = ""
        best_sc = 7.5
        for c in remaining_cn:
            if c in used_cn:
                continue
            sc = _alignment_score(en_name, tw, c)
            if sc > best_sc:
                best_sc = sc
                best_c = c
        if best_c:
            matched[en_name] = best_c
            used_cn.add(best_c)
    return matched


def infer_class_from_trade2_entry(group_id: str, en_name: str) -> tuple[str, str, str, str | None]:
    """Infer (Filter Class EN, CN label, group, filter_en) for active Official Trade2 items."""
    low = en_name.lower()
    if group_id == "accessory":
        if "amulet" in low or "pendant" in low or "chain" in low:
            return ("Amulets", "项链", "饰品", None)
        if "ring" in low or "signet" in low:
            return ("Rings", "戒指", "饰品", None)
        if "belt" in low or "sash" in low:
            return ("Belts", "腰带", "饰品", None)
    elif group_id == "flask":
        if "charm" in low:
            return ("Charms", "护符", "药剂", None)
        if "mana" in low:
            return ("Mana Flasks", "魔力药剂", "药剂", None)
        return ("Life Flasks", "生命药剂", "药剂", None)
    elif group_id == "jewel":
        return ("Jewels", "珠宝", "珠宝", None)
    elif group_id == "sanctum":
        return ("Relics", "圣物", "地图与碑牌", None)
    elif group_id == "wombgift":
        return ("Wombgifts", "孕育赠礼", "地图与碑牌", None)
    elif group_id == "weapon":
        if "wand" in low:
            return ("Wands", "法杖", "武器", None)
        if "crossbow" in low:
            return ("Crossbows", "弩", "武器", None)
        if "bow" in low:
            return ("Bows", "弓", "武器", None)
        if "quarterstaff" in low:
            return ("Quarterstaves", "细杖", "武器", None)
        if "staff" in low:
            return ("Staves", "长杖", "武器", None)
        if "sceptre" in low:
            return ("Sceptres", "权杖", "武器", None)
        if "spear" in low:
            return ("Spears", "长矛", "武器", None)
        if "talisman" in low:
            return ("Talismans", "魔符", "武器", None)
        if "flail" in low:
            return ("Flails", "链锤", "武器", None)
        if "trap" in low:
            return ("Traps", "陷阱", "武器", None)
        if "dagger" in low or "kris" in low or "shank" in low or "dirk" in low:
            return ("Daggers", "匕首", "武器", None)
        if "greatsword" in low or "bastard sword" in low or "longsword" in low:
            return ("Two Hand Swords", "双手剑", "武器", None)
        if "sword" in low or "blade" in low:
            return ("One Hand Swords", "单手剑", "武器", None)
        if "greathammer" in low or "maul" in low or "greatclub" in low:
            return ("Two Hand Maces", "双手锤", "武器", None)
        if "mace" in low or "club" in low or "hammer" in low:
            return ("One Hand Maces", "单手锤", "武器", None)
        if "greataxe" in low or "halberd" in low:
            return ("Two Hand Axes", "双手斧", "武器", None)
        if "axe" in low or "hatchet" in low:
            return ("One Hand Axes", "单手斧", "武器", None)
    elif group_id == "armour":
        if "quiver" in low:
            return ("Quivers", "箭袋", "副手", None)
        if "focus" in low or "foci" in low:
            return ("Foci", "法器", "副手", None)
        if "buckler" in low:
            return ("Bucklers", "轻盾", "副手", None)
        if "tower shield" in low:
            return ("Tower Shields", "塔盾", "副手", "Shields")
        if "crest shield" in low:
            return ("Crest Shields", "纹章盾", "副手", "Shields")
        if "targe" in low:
            return ("Targes", "圆盾", "副手", None)
        if "shield" in low:
            return ("Shields", "盾牌", "副手", None)
        if any(k in low for k in ("boots", "greaves", "sandals", "shoes", "sabatons", "leggings", "slippers")):
            return ("Boots", "鞋子", "护甲", None)
        if any(k in low for k in ("gloves", "gauntlets", "mitts", "bracers", "wraps", "cuffs", "manchettes")):
            return ("Gloves", "手套", "护甲", None)
        if any(k in low for k in ("helm", "cap", "mask", "crown", "tiara", "circlet", "hood", "visor", "hat", "visage")):
            return ("Helmets", "头盔", "护甲", None)
        return ("Body Armours", "胸甲", "护甲", None)
    elif group_id == "map":
        if "waystone" in low:
            return ("Waystones", "引路石", "地图与碑牌", None)
        if "tablet" in low:
            return ("Tablet", "先驱碑牌", "地图与碑牌", None)
        if "logbook" in low:
            return ("Expedition Logbook", "探险日志", "地图与碑牌", None)
        if "barya" in low:
            return ("Trial Coins", "试炼硬币", "地图与碑牌", None)
        if "ultimatum" in low:
            return ("Inscribed Ultimatum", "铭刻通牒", "地图与碑牌", None)
        if "reliquary key" in low:
            return ("Vault Keys", "宝库钥匙", "地图与碑牌", None)
        if "breachstone" in low:
            return ("Breachstone", "裂隙石", "地图与碑牌", None)
        return ("Map Fragments", "地图碎片", "地图与碑牌", None)
    elif group_id == "currency":
        if low.startswith("omen of "):
            return ("Omen", "预兆", "通货与材料", None)
        if low.startswith("uncut skill gem"):
            return ("Uncut Skill Gems", "未雕刻技能宝石", "宝石", None)
        if low.startswith("uncut support gem"):
            return ("Uncut Support Gems", "未雕刻辅助宝石", "宝石", None)
        if low.startswith("uncut spirit gem"):
            return ("Uncut Spirit Gems", "未雕刻精魂宝石", "宝石", None)
        if any(k in low for k in ("rune", "soul core", "idol", "thesis", "gaze")):
            return ("Augment", "符文 / 增幅器", "通货与材料", None)
        return ("Stackable Currency", "可堆叠通货", "通货与材料", None)
    elif group_id == "gem":
        return ("Support Gem", "辅助 / 技能宝石", "宝石", None)
    fb = _GROUP_FALLBACK_ZH.get(group_id)
    if fb:
        return (fb[0], fb[1], fb[2], None)
    return (group_id.replace("_", " ").title() or "Other", group_id or "其他", "其他物品", None)


def _http_get_bytes(url: str, timeout: float = 25.0) -> bytes:
    """Fetch raw bytes via urllib with Windows curl.exe fallback (never passes text=True to avoid GBK errors)."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": _USER_AGENT,
            "Accept": "application/json,*/*",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except Exception as urllib_err:
        curl_bin = shutil.which("curl.exe") or shutil.which("curl")
        if not curl_bin:
            raise urllib_err
        cmd = [
            curl_bin,
            "-sS",
            "-L",
            "--compressed",
            "--max-time",
            str(int(timeout)),
            "-H",
            f"User-Agent: {_USER_AGENT}",
            "-H",
            "Accept: application/json",
            url,
        ]
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
        res = subprocess.run(cmd, capture_output=True, creationflags=creationflags)
        if res.returncode == 0 and res.stdout:
            return res.stdout
        raise RuntimeError(f"HTTP fetch failed for {url}: {urllib_err}") from urllib_err


def _fetch_repoe2_json(rel_path: str, timeout: float = 30.0) -> dict[str, Any] | None:
    """Try each free MIT-licensed RePoE2 mirror until one succeeds."""
    for base in REPOE2_BASES:
        url = f"{base}/{rel_path}"
        try:
            raw = _http_get_bytes(url, timeout=timeout)
            parsed = json.loads(raw.decode("utf-8"))
            if isinstance(parsed, dict) and parsed:
                return parsed
        except Exception:
            continue
    return None


def _fetch_trade2_items(url: str, timeout: float = 25.0) -> list[dict[str, Any]] | None:
    """Fetch official Trade2 /api/trade2/data/items result list."""
    try:
        raw = _http_get_bytes(url, timeout=timeout)
        parsed = json.loads(raw.decode("utf-8"))
        groups = parsed.get("result") if isinstance(parsed, dict) else None
        if isinstance(groups, list) and groups:
            return groups
    except Exception:
        pass
    return None


def _extract_non_unique_types(groups: list[dict[str, Any]] | None) -> dict[str, list[str]]:
    """Extract ordered non-unique BaseType lists per Trade2 category id (skipping microtransaction)."""
    out: dict[str, list[str]] = {}
    if not groups:
        return out
    for g in groups:
        gid = str(g.get("id") or "").strip()
        if not gid or gid == "microtransaction":
            continue
        seen: set[str] = set()
        items: list[str] = []
        for e in g.get("entries") or []:
            if not isinstance(e, dict) or (e.get("flags") or {}).get("unique"):
                continue
            tp = str(e.get("type") or "").strip()
            if _is_internal_or_deprecated_name(tp):
                continue
            if tp not in seen:
                seen.add(tp)
                items.append(tp)
        out[gid] = items
    return out


def _extract_unique_entries(
    cn_groups: list[dict[str, Any]] | None,
    en_groups: list[dict[str, Any]] | None,
    merged_by_en: dict[str, dict[str, Any]],
    en_to_tw: dict[str, str],
) -> list[dict[str, Any]]:
    """Extract all official POE2 Unique items (CN names strictly from CN Trade2) linked to legal filter BaseTypes."""
    by_zh: dict[str, list[dict[str, Any]]] = {}
    for rec in merged_by_en.values():
        zh = str(rec.get("zh") or "").strip()
        if zh:
            by_zh.setdefault(zh, []).append(rec)

    en_uniques_by_base: dict[str, list[str]] = {}
    for g in en_groups or []:
        if g.get("id") == "microtransaction":
            continue
        for e in g.get("entries") or []:
            if not isinstance(e, dict) or not (e.get("flags") or {}).get("unique"):
                continue
            u_en = str(e.get("name") or "").strip()
            bt_en = str(e.get("type") or "").strip()
            if u_en and bt_en and not _is_internal_or_deprecated_name(u_en):
                lst = en_uniques_by_base.setdefault(bt_en, [])
                if u_en not in lst:
                    lst.append(u_en)

    cn_uniques_by_base: dict[str, list[tuple[str, dict[str, Any]]]] = {}
    seen_pair: set[tuple[str, str]] = set()
    for g in cn_groups or []:
        if g.get("id") == "microtransaction":
            continue
        for e in g.get("entries") or []:
            if not isinstance(e, dict) or not (e.get("flags") or {}).get("unique"):
                continue
            u_zh = str(e.get("name") or "").strip()
            bt_zh = str(e.get("type") or "").strip()
            if not u_zh or not bt_zh or _is_internal_or_deprecated_name(u_zh) or u_zh == "未完成":
                continue
            candidates = by_zh.get(bt_zh) or []
            if not candidates:
                # Internal alignment fallback via en_to_tw (still uses CN official name!)
                best_rec: dict[str, Any] | None = None
                best_sc = 5.5
                for rec in merged_by_en.values():
                    sc = _alignment_score(rec["en"], en_to_tw.get(rec["en"], rec["zh"]), bt_zh)
                    if sc > best_sc:
                        best_sc = sc
                        best_rec = rec
                if best_rec is not None:
                    candidates = [best_rec]
                else:
                    continue
            base_rec = candidates[0]
            bt_en = base_rec["en"]
            if (u_zh, bt_en) in seen_pair:
                continue
            seen_pair.add((u_zh, bt_en))
            cn_uniques_by_base.setdefault(bt_en, []).append((u_zh, base_rec))

    uniques_out: list[dict[str, Any]] = []
    covered_en_uniques: set[tuple[str, str]] = set()
    for bt_en, cn_list in cn_uniques_by_base.items():
        en_names = en_uniques_by_base.get(bt_en) or []
        for idx, (u_zh, base_rec) in enumerate(cn_list):
            u_en = ""
            if len(en_names) == 1:
                u_en = en_names[0]
            elif len(en_names) == len(cn_list):
                u_en = en_names[idx]
            if u_en:
                covered_en_uniques.add((u_en, bt_en))
            entry: dict[str, Any] = {
                "u_zh": u_zh,
                "en": bt_en,
                "zh": base_rec["zh"],
                "cls": base_rec["cls"],
                "cls_zh": base_rec.get("cls_zh", ""),
                "grp": base_rec.get("grp", ""),
                "lvl": int(base_rec.get("lvl") or 0),
            }
            if u_en:
                entry["u_en"] = u_en
            if base_rec.get("cls_filter"):
                entry["cls_filter"] = base_rec["cls_filter"]
            uniques_out.append(entry)

    # Also include international-first uniques (English name only, never TW) not yet present in CN Trade2
    for bt_en, en_names in en_uniques_by_base.items():
        base_rec = merged_by_en.get(bt_en)
        if not base_rec:
            continue
        cn_for_base = cn_uniques_by_base.get(bt_en) or []
        if len(cn_for_base) >= len(en_names):
            continue
        for u_en in en_names:
            if (u_en, bt_en) in covered_en_uniques:
                continue
            uniques_out.append(
                {
                    "u_zh": u_en,
                    "u_en": u_en,
                    "en": bt_en,
                    "zh": base_rec["zh"],
                    "cls": base_rec["cls"],
                    "cls_zh": base_rec.get("cls_zh", ""),
                    "grp": base_rec.get("grp", ""),
                    "lvl": int(base_rec.get("lvl") or 0),
                }
            )

    uniques_out.sort(key=lambda x: (-int(x.get("lvl") or 0), str(x.get("u_zh") or ""), str(x.get("en") or "")))
    return uniques_out


def _build_classes_list(
    repoe_cls_en: dict[str, Any] | None,
    present_classes: set[str],
    extra_classes: dict[str, dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    classes_out: list[dict[str, Any]] = []
    seen_cls: set[str] = set()
    for cid, en_cls, zh_cls, grp, filter_en in CLASS_SPECS:
        if cid in ("Support Skill Gem", "Active Skill Gem", "Meta Skill Gem", "IncubatorStackable"):
            official_en = en_cls
        else:
            official_en = ((repoe_cls_en or {}).get(cid) or {}).get("name") or en_cls
        if official_en in seen_cls:
            continue
        if present_classes and official_en not in present_classes:
            continue
        seen_cls.add(official_en)
        entry: dict[str, Any] = {"en": official_en, "zh": zh_cls, "grp": grp}
        if filter_en and filter_en != official_en:
            entry["filter_en"] = filter_en
        classes_out.append(entry)
    for official_en, entry in sorted((extra_classes or {}).items()):
        if official_en not in seen_cls and (not present_classes or official_en in present_classes):
            seen_cls.add(official_en)
            classes_out.append(entry)
    return classes_out


def sync_base_items_catalog(
    existing_catalog: dict[str, Any] | None = None,
    price_snapshot: dict[str, Any] | None = None,
    fetch_repoe2: bool = True,
    fetch_trade2_cn: bool = True,
    fetch_trade2_en: bool = True,
) -> dict[str, Any]:
    """Cross-validate & merge active POE2 CN items from 4 compliant free sources.

    - Strictly CN Simplified Chinese names only (never displays international Traditional Chinese).
    - Excludes Quest Items, deprecated *_OLD classes, and POE1-only legacy items.
    - Dynamically keeps every active POE2 item & future category from Official Trade2 APIs + CN Market Cache.
    """
    spec_by_id = {s[0]: s for s in CLASS_SPECS}
    prev_items_list = (existing_catalog or {}).get("items") or []
    prev_by_en: dict[str, dict[str, Any]] = {
        str(it["en"]): dict(it)
        for it in prev_items_list
        if isinstance(it, dict) and it.get("en")
    }

    sources_used: list[str] = []
    repoe_en: dict[str, Any] | None = None
    repoe_tw: dict[str, Any] | None = None
    repoe_cls_en: dict[str, Any] | None = None
    cn_groups: list[dict[str, Any]] | None = None
    en_groups: list[dict[str, Any]] | None = None

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futs: dict[str, concurrent.futures.Future] = {}
        if fetch_repoe2:
            futs["repoe_en"] = pool.submit(_fetch_repoe2_json, "base_items.min.json")
            futs["repoe_cls"] = pool.submit(_fetch_repoe2_json, "item_classes.min.json")
            futs["repoe_tw"] = pool.submit(_fetch_repoe2_json, "Traditional%20Chinese/base_items.min.json")
        if fetch_trade2_cn:
            futs["cn_trade2"] = pool.submit(_fetch_trade2_items, TRADE2_CN_ITEMS_URL)
        if fetch_trade2_en:
            futs["en_trade2"] = pool.submit(_fetch_trade2_items, TRADE2_EN_ITEMS_URL)

        if "repoe_en" in futs:
            repoe_en = futs["repoe_en"].result()
            repoe_cls_en = futs["repoe_cls"].result()
            repoe_tw = futs["repoe_tw"].result()
            if repoe_en:
                sources_used.append("RePoE2 (MIT)")
        if "cn_trade2" in futs:
            cn_groups = futs["cn_trade2"].result()
            if cn_groups:
                sources_used.append("国服官方 Trade2 API")
        if "en_trade2" in futs:
            en_groups = futs["en_trade2"].result()
            if en_groups:
                sources_used.append("国际服官方 Trade2 API")

    if not sources_used:
        raise RuntimeError(
            "无法连接到免费合规物品数据源（RePoE2 与官方 Trade2 接口均超时），请检查网络后重试。"
        )

    # Internal-only EN->TW bridge (strictly for matching EN Trade2 <-> CN Trade2; NEVER displayed!)
    en_to_tw: dict[str, str] = {}
    if repoe_en and repoe_tw:
        for meta_id, entry in repoe_en.items():
            if not isinstance(entry, dict):
                continue
            en_name = str(entry.get("name") or "").strip()
            tw_name = str(((repoe_tw.get(meta_id) or {}).get("name") or "")).strip()
            if en_name and tw_name and en_name not in en_to_tw:
                en_to_tw[en_name] = tw_name

    # Build CN Simplified Chinese mapping strictly from Official CN Trade2 + CN Market Cache
    cn_types_by_gid = _extract_non_unique_types(cn_groups)
    en_types_by_gid = _extract_non_unique_types(en_groups)
    cn_map: dict[str, str] = dict(_CN_CORE_STATIC_NAMES)

    ordered_gids = ("accessory", "flask", "jewel", "sanctum", "wombgift", "weapon", "armour", "gem")
    for gid in ordered_gids:
        en_list = en_types_by_gid.get(gid) or []
        cn_list = cn_types_by_gid.get(gid) or []
        if en_list and cn_list:
            cn_map.update(align_trade2_ordered_lists(en_list, cn_list, en_to_tw))

    for gid in ("currency", "map"):
        en_list = en_types_by_gid.get(gid) or []
        cn_list = cn_types_by_gid.get(gid) or []
        if en_list and cn_list:
            for k, v in _match_unordered_cn_names(en_list, cn_list, en_to_tw).items():
                cn_map.setdefault(k, v)

    # 4th source: live CN market cache (poecurrency.top + official Trade2 static + POE2 Tablet Market)
    # Never let international fallback (intl_ninja) overwrite Official Tencent CN Trade2 names!
    market_cn_count = 0
    market_items_by_en: dict[str, dict[str, Any]] = {}
    for it in (price_snapshot or {}).get("items") or []:
        en = str(it.get("engname") or "").strip()
        zh = str(it.get("item_name") or "").strip()
        src = str(it.get("source") or "poecurrency_cn")
        if en and not _is_internal_or_deprecated_name(en):
            market_items_by_en[en] = it
            if zh and _CJK_RE.search(zh) and src != "intl_ninja":
                if src == "trade2_cn_static":
                    cn_map[en] = zh
                else:
                    cn_map.setdefault(en, zh)
                market_cn_count += 1
    tablets_snap = (price_snapshot or {}).get("tablets") or {}
    for wt in tablets_snap.get("whole_tablets") or []:
        en = str(wt.get("base_en") or "").strip()
        zh = str(wt.get("base_name") or wt.get("name") or "").strip()
        if en and zh and _CJK_RE.search(zh):
            cn_map.setdefault(en, zh)
            market_items_by_en.setdefault(en, {"engname": en, "item_name": zh, "inferred_class": "Tablet", "category": "先驱碑牌"})
    if market_cn_count > 0:
        sources_used.append("国服行情校准")

    # Active POE2 item universe = Official Trade2 EN/CN items + CN Market Cache + Core Waystones/Uncut Gems/Scrolls
    en_trade2_all: set[str] = set()
    for lst in en_types_by_gid.values():
        en_trade2_all.update(lst)
    has_trade2_filter = bool(en_trade2_all)

    # Index RePoE2 metadata (drop_level & official filter Class) for active released non-deprecated items
    repoe_meta_by_en: dict[str, dict[str, Any]] = {}
    repoe2_loaded = 0
    if repoe_en:
        for _meta_id, entry in repoe_en.items():
            if not isinstance(entry, dict) or entry.get("release_state") != "released":
                continue
            cid = str(entry.get("item_class") or "").strip()
            if _is_ignored_item_class(cid):
                continue
            en_name = str(entry.get("name") or "").strip()
            if _is_internal_or_deprecated_name(en_name):
                continue
            lvl = int(entry.get("drop_level") or 0)
            prev_m = repoe_meta_by_en.get(en_name)
            if prev_m is None or lvl > int(prev_m.get("drop_level") or 0):
                repoe_meta_by_en[en_name] = {"item_class": cid, "drop_level": lvl}
                repoe2_loaded += 1

    # Build clean merged catalog (zero Quest Items, zero *_OLD, zero POE1 legacy junk, zero international TW!)
    merged_by_en: dict[str, dict[str, Any]] = {}
    extra_classes: dict[str, dict[str, Any]] = {}

    def _resolve_spec_for_repoe(cid: str) -> tuple[str, str, str, str | None]:
        if cid in spec_by_id:
            spec = spec_by_id[cid]
            if cid in ("Support Skill Gem", "Active Skill Gem", "Meta Skill Gem", "IncubatorStackable"):
                filter_cls = spec[1]
            else:
                filter_cls = ((repoe_cls_en or {}).get(cid) or {}).get("name") or spec[1]
            return (filter_cls, spec[2], spec[3], spec[4])
        filter_cls = ((repoe_cls_en or {}).get(cid) or {}).get("name") or cid or "Other"
        if filter_cls not in extra_classes:
            extra_classes[filter_cls] = {"en": filter_cls, "zh": filter_cls, "grp": "其他物品"}
        return (filter_cls, filter_cls, "其他物品", None)

    def _pick_cn_only_name(en_name: str) -> str:
        # Strictly CN official sources only — NEVER fall back to international Traditional Chinese!
        cn_name = cn_map.get(en_name) or _cn_pattern_name(en_name)
        if cn_name and _CJK_RE.search(cn_name):
            return cn_name
        return en_name

    # 1. Include EVERY active item from Official EN Trade2 API (cross-validated with RePoE2 metadata & CN names)
    trade2_extra_added = 0
    for gid, en_list in en_types_by_gid.items():
        for en_name in en_list:
            if en_name in merged_by_en:
                continue
            rm = repoe_meta_by_en.get(en_name)
            if rm is not None:
                cls_en, cls_zh, grp, filter_en = _resolve_spec_for_repoe(rm["item_class"])
                lvl = int(rm.get("drop_level") or 0)
            else:
                cls_en, cls_zh, grp, filter_en = infer_class_from_trade2_entry(gid, en_name)
                lvl = 0
                trade2_extra_added += 1
                if cls_en not in extra_classes and not any(s[1] == cls_en for s in CLASS_SPECS):
                    extra_classes[cls_en] = {"en": cls_en, "zh": cls_zh, "grp": grp}

            zh_name = _pick_cn_only_name(en_name)
            rec: dict[str, Any] = {
                "en": en_name,
                "zh": zh_name,
                "cls": cls_en,
                "cls_zh": cls_zh,
                "grp": grp,
                "lvl": lvl,
            }
            if filter_en:
                rec["cls_filter"] = filter_en
            merged_by_en[en_name] = rec

    # 2. Include core non-traded POE2 items (Waystones Tier 1-16, Uncut Gems Lv1-20, Scrolls, Shards) & CN Market Cache items
    for en_name, rm in repoe_meta_by_en.items():
        if en_name in merged_by_en:
            continue
        is_core_pattern = bool(_cn_pattern_name(en_name))
        is_in_market = en_name in market_items_by_en
        # When Official Trade2 EN API succeeded, only add core POE2 items & CN market items (auto-drops POE1 legacy junk!)
        # If Official Trade2 EN API was unreachable, keep RePoE2 items that have a CN name or belong to known CLASS_SPECS
        if has_trade2_filter and not (is_core_pattern or is_in_market):
            continue
        if not has_trade2_filter and rm["item_class"] not in spec_by_id:
            continue
        cls_en, cls_zh, grp, filter_en = _resolve_spec_for_repoe(rm["item_class"])
        zh_name = _pick_cn_only_name(en_name)
        rec = {
            "en": en_name,
            "zh": zh_name,
            "cls": cls_en,
            "cls_zh": cls_zh,
            "grp": grp,
            "lvl": int(rm.get("drop_level") or 0),
        }
        if filter_en:
            rec["cls_filter"] = filter_en
        merged_by_en[en_name] = rec

    # 3. Ensure any live CN market item (poecurrency.top / tablets) not yet in RePoE2 or Trade2 is also included
    for en_name, it in market_items_by_en.items():
        if en_name in merged_by_en:
            continue
        zh_name = str(it.get("item_name") or "").strip() or en_name
        cls_en = str(it.get("inferred_class") or "Stackable Currency")
        cat_zh = str(it.get("category") or "通货与材料")
        merged_by_en[en_name] = {
            "en": en_name,
            "zh": zh_name,
            "cls": cls_en,
            "cls_zh": cat_zh,
            "grp": "通货与材料",
            "lvl": 0,
        }

    # 4. If both Trade2 APIs failed (e.g. RePoE2-only partial sync), preserve valid CN names from previous catalog
    if not cn_groups and prev_by_en:
        for en_name, rec in merged_by_en.items():
            if rec["zh"] == en_name and en_name in prev_by_en:
                old_zh = str(prev_by_en[en_name].get("zh") or "")
                if old_zh and _CJK_RE.search(old_zh):
                    rec["zh"] = old_zh

    # Extract official POE2 Unique items (CN official names only, linked to exact legal filter BaseTypes)
    uniques_list = _extract_unique_entries(cn_groups, en_groups, merged_by_en, en_to_tw)
    if not uniques_list and isinstance((existing_catalog or {}).get("uniques"), list):
        uniques_list = list(existing_catalog["uniques"])

    # Compute diff & cross-validation stats
    new_items: list[dict[str, Any]] = []
    updated_count = 0
    for en_name, rec in merged_by_en.items():
        old = prev_by_en.get(en_name)
        if old is None:
            new_items.append(rec)
        elif old.get("zh") != rec.get("zh") or old.get("lvl") != rec.get("lvl"):
            updated_count += 1

    new_items.sort(key=lambda x: (-int(x.get("lvl") or 0), x.get("zh") or x["en"]))
    items_list = sorted(
        merged_by_en.values(),
        key=lambda x: (str(x.get("grp") or ""), str(x.get("cls_zh") or ""), -int(x.get("lvl") or 0), str(x.get("zh") or "")),
    )
    present_classes = {str(x.get("cls") or "") for x in items_list}
    classes_out = _build_classes_list(repoe_cls_en, present_classes=present_classes, extra_classes=extra_classes)
    updated_at = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())

    en_trade2_total = sum(len(v) for v in en_types_by_gid.values())
    cn_trade2_total = sum(len(v) for v in cn_types_by_gid.values())
    cn_named_count = sum(1 for x in items_list if _CJK_RE.search(str(x.get("zh") or "")))

    catalog = {
        "version": 8,
        "license_notice": "Built from MIT-licensed RePoE2 metadata and official Path of Exile 2 CN/EN read-only Trade2 APIs (CN Simplified Chinese only; zero CC BY-NC-SA content).",
        "updated_at": updated_at,
        "sources": sources_used,
        "classes": classes_out,
        "items": items_list,
        "uniques": uniques_list,
    }
    apply_cn_catalog_translations(catalog)
    items_list = catalog["items"]
    uniques_list = catalog["uniques"]
    cn_named_count = sum(1 for x in items_list if _CJK_RE.search(str(x.get("zh") or "")))
    summary = {
        "total": len(items_list),
        "uniques_count": len(uniques_list),
        "classes_count": len(classes_out),
        "added_count": len(new_items),
        "updated_count": updated_count,
        "new_samples": [
            {"zh": x["zh"], "en": x["en"], "cls_zh": x.get("cls_zh", "")}
            for x in new_items[:15]
        ],
        "sources_used": sources_used,
        "validation": {
            "repoe2_count": repoe2_loaded,
            "en_trade2_count": en_trade2_total,
            "cn_trade2_count": cn_trade2_total,
            "cn_official_named": cn_named_count,
            "trade2_extra_added": trade2_extra_added,
            "uniques_linked": len(uniques_list),
        },
        "updated_at": updated_at,
    }
    return {"catalog": catalog, "summary": summary}
