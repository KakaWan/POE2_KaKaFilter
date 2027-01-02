"""Authentic POE2 Simplified Chinese item name dictionary & pattern translator for fallback items."""

from __future__ import annotations

import re

# Direct POE2 CN item name mappings for items commonly missing from poecurrency.top
EXACT_ZH_NAMES: dict[str, str] = {
    # Reliquary Keys & Fragments (100% official Tencent CN client names)
    "Azmeri Reliquary Key": "阿兹莫里圣物厅钥匙",
    "Tangmazu's Reliquary Key": "唐玛祖的圣物厅钥匙",
    "Zarokh's Reliquary Key": "扎洛卡的圣物厅钥匙",
    "The Arbiter's Reliquary Key": "仲裁官的圣物厅钥匙",
    "The Trialmaster's Reliquary Key": "试炼使者的圣物厅钥匙",
    "Xesht's Reliquary Key": "薛斯的圣物厅钥匙",
    "Olroth's Reliquary Key": "欧罗什的圣物厅钥匙",
    "Ritualistic Reliquary Key": "仪式的圣物厅钥匙",
    "Twilight Reliquary Key": "暮光圣物厅钥匙",
    "Breachlord Sac": "裂隙领主圣器",
    "Raven's Reflection": "渡鸦倒影",
    "Kulemak's Invitation": "库勒马克之邀",
    "Sevira's First Signet": "塞维拉第一印记",
    "Sevira's Second Signet": "塞维拉第二印记",
    "Sevira's Third Signet": "塞维拉第三印记",
    "The Triskelion Reforged": "重铸三耀之火",
    "Idol of Estazunti": "埃斯塔祖提的雕像",
    "Runic Splinter": "符文碎片",
    "Petition Splinter": "请愿碎片",
    "Primary Calamity Fragment": "初级血祸碎片",
    "Secondary Calamity Fragment": "次级血祸碎片",
    "Tertiary Calamity Fragment": "三级血祸碎片",
    # Forgemarks & Verisium
    "Bloodstone of Sevira": "塞维拉血石",
    "Liquid Verisium": "液态维金",
    "Mutated Verisium": "突变维金",
    "Corrupted Verisium": "腐化维金",
    "Founders Verisium": "先驱维金",
    # Breach Wombgifts
    "Lavish Wombgift": "丰裕孕育赠礼",
    "Ornate Wombgift": "华丽孕育赠礼",
    "Banded Wombgift": "束带孕育赠礼",
    "Signet Wombgift": "印戒孕育赠礼",
    "Revelatory Wombgift": "启示孕育赠礼",
    # Omens
    "Omen of Chaotic Monsters": "混沌怪物预兆",
    "Omen of Chaotic Rarity": "混沌稀有预兆",
    "Omen of Chaotic Effectiveness": "混沌效能预兆",
    "Omen of Chaotic Quantity": "混沌数量预兆",
    "Omen of Corruption": "腐化预兆",
    "Omen of Homogenising Exaltation": "同质化崇高预兆",
    "Omen of Homogenising Coronation": "同质化加冕预兆",
    # Runes
    "Lesser Vision Rune": "次级幻象符文",
    "Vision Rune": "幻象符文",
    "Greater Vision Rune": "高级幻象符文",
    "Perfect Vision Rune": "完美幻象符文",
    "Lesser Charging Rune": "次级充能符文",
    # Currency & Shards & Sacrifice Orbs
    "Scroll of Wisdom": "知识卷轴",
    "Transmutation Shard": "蜕变石碎片",
    "Chance Shard": "机会石碎片",
    "Regal Shard": "富豪石碎片",
    "Artificer's Shard": "巧匠石碎片",
    "Kamasa's Orb of Sacrifice": "卡马萨之献祭宝珠",
    "Kopec's Orb of Sacrifice": "科佩克之献祭宝珠",
    "Yugul's Orb of Sacrifice": "尤格尔之献祭宝珠",
    "Yaomac's Orb of Sacrifice": "约马克之献祭宝珠",
    # Essences
    "Bloodbound Essence": "血缚精华",
    "Essence of the Sanguar": "血兽精华",
    # Idols
    "Bat Idol": "蝙蝠雕像",
    "Panther Idol": "黑豹雕像",
    "Stoat Idol": "白鼬雕像",
    # Soul Cores & Runes
    "Soul Core of Vizoma": "维佐玛灵核",
    "Rune of Liberation": "解放符文",
    "Ancient Rune of Extraction": "提取之远古符文",
    "Ancient Rune of Mechanism": "机关之远古符文",
    "Ancient Rune of Blades": "利刃之远古符文",
    "Warding Rune of Desperation": "绝望之结界符文",
}

# Official Tencent CN stem translations for Essences ("Lesser/Greater/Perfect Essence of ...")
_ESSENCE_STEM_ZH: dict[str, str] = {
    "Abrasion": "磨蚀",
    "Alacrity": "迅捷",
    "Battle": "激战",
    "Command": "命令",
    "Electricity": "电光",
    "Enhancement": "强化",
    "Flames": "烈焰",
    "Grounding": "接地",
    "Haste": "急速",
    "Ice": "冰霜",
    "Insulation": "绝缘",
    "Opulence": "丰裕",
    "Ruin": "摧灭",
    "Seeking": "寻觅",
    "Sorcery": "魔法",
    "Thawing": "熔解",
    "the Body": "身躯",
    "the Infinite": "永恒",
    "the Mind": "心灵",
    "the Sanguar": "血兽",
}

# Official Tencent CN stem translations for Runes ("Lesser/Greater/Perfect <Stem> Rune")
_RUNE_STEM_ZH: dict[str, str] = {
    "Adept": "行家",
    "Body": "身躯",
    "Charging": "充能",
    "Desert": "沙漠",
    "Glacial": "冰川",
    "Inspiration": "启迪",
    "Iron": "钢铁",
    "Mind": "心灵",
    "Rebirth": "重生",
    "Resolve": "坚毅",
    "Robust": "健壮",
    "Stone": "磐石",
    "Storm": "风暴",
    "Vision": "幻象",
    "Ward": "结界",
}

_ESSENCE_TIER_PREFIX_ZH: dict[str, str] = {
    "Lesser": "次级",
    "Greater": "强效",
    "Perfect": "完美",
}

_RUNE_TIER_PREFIX_ZH: dict[str, str] = {
    "Lesser": "次级",
    "Greater": "高级",
    "Perfect": "完美",
}

_UNCUT_GEM_RE = re.compile(r"^Uncut (Skill|Spirit|Support) Gem(?:\s+\(Level\s+(\d+)\))?$")
_FLUX_LEVEL_RE = re.compile(r"^Thaumaturgic Flux(?:\s+\(Level\s+(\d+)\))?$")
_ESSENCE_RE = re.compile(r"^(?:(Lesser|Greater|Perfect)\s+)?Essence of (.+)$")
_RUNE_RE = re.compile(r"^(?:(Lesser|Greater|Perfect)\s+)?([A-Za-z]+)\s+Rune$")
_RELIQUARY_RE = re.compile(r"^(.+?)\s+Reliquary Key$")


def translate_item_name_zh(
    engname: str,
    cn_name_lookup: dict[str, str] | None = None,
) -> str:
    """Translate a POE2 English BaseType into authentic Simplified Chinese."""
    eng = (engname or "").strip()
    if not eng:
        return ""

    # 1. Existing live CN lookup (from poecurrency.top or default template)
    if cn_name_lookup and eng in cn_name_lookup and cn_name_lookup[eng]:
        return cn_name_lookup[eng]

    # 2. Exact dictionary
    if eng in EXACT_ZH_NAMES:
        return EXACT_ZH_NAMES[eng]

    # 3. Uncut Skill / Spirit / Support Gems (Level N)
    m_gem = _UNCUT_GEM_RE.match(eng)
    if m_gem:
        kind_map = {"Skill": "技能宝石", "Spirit": "精魂宝石", "Support": "辅助宝石"}
        zh_kind = kind_map[m_gem.group(1)]
        lvl = m_gem.group(2)
        return f"未切割的{zh_kind}（等级 {lvl}）" if lvl else f"未切割的{zh_kind}"

    # 3b. Thaumaturgic Flux (Level N)
    m_flux = _FLUX_LEVEL_RE.match(eng)
    if m_flux:
        lvl = m_flux.group(1)
        return f"秘术溶剂（等级{lvl}）" if lvl else "秘术溶剂"

    # 4. Essences (Lesser/Greater/Perfect Essence of ...)
    m_ess = _ESSENCE_RE.match(eng)
    if m_ess:
        tier_en, stem_en = m_ess.group(1), m_ess.group(2).strip()
        stem_zh = _ESSENCE_STEM_ZH.get(stem_en)
        if stem_zh:
            prefix = _ESSENCE_TIER_PREFIX_ZH.get(tier_en, "") if tier_en else ""
            return f"{prefix}{stem_zh}精华"

    # 5. Runes (Lesser/Greater/Perfect <Stem> Rune)
    m_rune = _RUNE_RE.match(eng)
    if m_rune:
        tier_en, stem_en = m_rune.group(1), m_rune.group(2).strip()
        stem_zh = _RUNE_STEM_ZH.get(stem_en)
        if stem_zh:
            prefix = _RUNE_TIER_PREFIX_ZH.get(tier_en, "") if tier_en else ""
            return f"{prefix}{stem_zh}符文"

    # 6. Generic Reliquary Key fallback
    m_key = _RELIQUARY_RE.match(eng)
    if m_key:
        return f"{m_key.group(1)} 圣物厅钥匙"

    return eng
