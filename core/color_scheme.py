"""Idempotent, non-conflicting category color system for KaKa Filter base rules.

Every equipment & drop category (except Global & Leveling) has a cohesive family hue
with graded sub-variants (border, fill brightness, font size, minimap icon & beam) so
rules within a category look clearly related yet remain easily distinguishable:
  - 高价传奇    : Burnt-Orange / Copper-Gold family (top / special vaal / multi-socket)
  - 咒符        : Crisp Lagoon-Cyan family (exceptional / high / quality / normal)
  - 药剂        : Emerald-Mint Potion family (exceptional / high-iLvl / quality / magic / normal)
  - 技能宝石    : Neon Peacock-Teal family (Kalguur skill / Kalguur support / carved gems)
  - 地图碎片    : Crimson-Key / Burnt-Tablet / Rose-Tablet / Ice-Waystone family
  - 升华        : Sanctum Seafoam-Teal family (83+ tickets / regular tickets / 1x2 & 2x1 relics / normal relics)
  - 珠宝        : Jewel-Emerald family with Sapphire-Cyan / Ruby-Coral / Emerald accents
  - 特定基底    : Cosmic Amethyst / Kalandra-Indigo / Delirium-Mist Violet family (unmistakable special bases)
  - 卓越装备    : Neon Plum-Magenta family (including 双瓦装备 unified at top tier + 4S/3S/21%+/2S gradient)
  - 已鉴定词缀  : Luminous Olive-Lime family (Rare weapons / Magic weapons / Jewelry accents)
  - 白装底材    : Crisp White / Ivory / Silver-White background family with dark ink text (zero green)
  - 魔法装备    : Clear Sapphire-Blue family (Weapons / Upgrade / Choice / Res Rings / High-Tier)
  - 稀有装备    : Classic Warm-Gold family (5 distinct T1 archetypes vs muted T2 vs Res Rings)
"""

from __future__ import annotations

from typing import Any

_STYLES: dict[str, dict[str, Any]] = {
    # --- Gear: Leveling / Catch-all (muted dark frames, never clash with bright currency tiers) ---
    "gear_rare_muted": {
        "text_color": "188 164 76",
        "border_color": "82 70 30",
        "background_color": "10 10 12 215",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 40,
    },
    "gear_magic_muted": {
        "text_color": "112 152 204",
        "border_color": "48 68 96",
        "background_color": "10 12 16 205",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 40,
    },
    "gear_normal_muted": {
        "text_color": "204 208 216",
        "border_color": "68 72 80",
        "background_color": "10 10 12 195",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 40,
    },
    "gear_quality_muted": {
        "text_color": "214 180 132",
        "border_color": "96 78 48",
        "background_color": "12 10 8 210",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 40,
    },
    "gear_socket_salvage": {
        "text_color": "196 232 255",
        "border_color": "96 184 236",
        "background_color": "18 34 48 232",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 38,
    },
    "jewelry_rare": {
        "text_color": "208 182 86",
        "border_color": "134 114 48",
        "background_color": "14 13 10 225",
        "minimap_size": "2",
        "minimap_color": "Yellow",
        "minimap_shape": "Triangle",
        "play_effect": "Grey Temp",
        "font_size": 40,
    },
    "jewelry_magic": {
        "text_color": "124 168 220",
        "border_color": "68 102 146",
        "background_color": "10 14 20 220",
        "minimap_size": "2",
        "minimap_color": "Blue",
        "minimap_shape": "Triangle",
        "play_effect": "Grey Temp",
        "font_size": 40,
    },
    "jewelry_normal": {
        "text_color": "216 220 228",
        "border_color": "110 116 126",
        "background_color": "14 14 18 215",
        "minimap_size": "2",
        "minimap_color": "White",
        "minimap_shape": "Triangle",
        "play_effect": "Grey Temp",
        "font_size": 40,
    },

    # --- 1. 高价传奇 (Burnt-Orange / Copper-Gold family) ---
    "unique_mirror_ring": {
        "text_color": "255 250 232",
        "border_color": "255 212 92",
        "background_color": "182 68 8 255",
        "minimap_size": "0",
        "minimap_color": "Orange",
        "minimap_shape": "Star",
        "play_effect": "Orange",
        "font_size": 45,
    },
    "unique_top": {
        "text_color": "255 248 232",
        "border_color": "255 196 76",
        "background_color": "162 58 8 255",
        "minimap_size": "0",
        "minimap_color": "Orange",
        "minimap_shape": "Hexagon",
        "play_effect": "Orange",
        "font_size": 45,
    },
    "unique_vaal": {
        "text_color": "255 224 176",
        "border_color": "255 134 52",
        "background_color": "108 32 10 250",
        "minimap_size": "0",
        "minimap_color": "Orange",
        "minimap_shape": "Diamond",
        "play_effect": "Orange",
        "font_size": 44,
    },
    "unique_high": {
        "text_color": "255 174 96",
        "border_color": "240 128 42",
        "background_color": "64 26 8 248",
        "minimap_size": "1",
        "minimap_color": "Orange",
        "minimap_shape": "Hexagon",
        "play_effect": "Brown",
        "font_size": 43,
    },
    "unique_normal": {
        "text_color": "224 118 42",
        "border_color": "142 74 28",
        "background_color": "14 10 8 235",
        "minimap_size": "2",
        "minimap_color": "Brown",
        "minimap_shape": "Circle",
        "play_effect": "Brown Temp",
        "font_size": 40,
    },

    # --- 2. 特定基底 (Cosmic Amethyst / Kalandra-Indigo / Delirium-Mist Violet) ---
    "special_breach": {
        "text_color": "246 218 255",
        "border_color": "212 112 255",
        "background_color": "68 18 96 250",
        "minimap_size": "1",
        "minimap_color": "Purple",
        "minimap_shape": "Diamond",
        "play_effect": "Purple",
        "font_size": 43,
    },
    "special_kalandra": {
        "text_color": "230 248 255",
        "border_color": "132 210 255",
        "background_color": "28 42 108 250",
        "minimap_size": "1",
        "minimap_color": "Cyan",
        "minimap_shape": "Star",
        "play_effect": "Cyan",
        "font_size": 43,
    },
    "special_delirium": {
        "text_color": "232 226 255",
        "border_color": "176 156 248",
        "background_color": "46 34 86 248",
        "minimap_size": "1",
        "minimap_color": "Purple",
        "minimap_shape": "Moon",
        "play_effect": "Purple Temp",
        "font_size": 42,
    },

    # --- 3. 卓越装备 (Neon Plum-Magenta family — 双瓦装备 unified at top tier!) ---
    "exc_twice_corrupted": {
        "text_color": "255 244 252",
        "border_color": "255 186 226",
        "background_color": "136 18 92 252",
        "minimap_size": "0",
        "minimap_color": "Pink",
        "minimap_shape": "Star",
        "play_effect": "Pink",
        "font_size": 44,
    },
    "exc_4s": {
        "text_color": "255 232 248",
        "border_color": "255 118 208",
        "background_color": "124 20 88 250",
        "minimap_size": "0",
        "minimap_color": "Pink",
        "minimap_shape": "Diamond",
        "play_effect": "Pink",
        "font_size": 44,
    },
    "exc_3s_high": {
        "text_color": "255 218 242",
        "border_color": "240 102 194",
        "background_color": "108 20 82 248",
        "minimap_size": "1",
        "minimap_color": "Pink",
        "minimap_shape": "Diamond",
        "play_effect": "Pink",
        "font_size": 43,
    },
    "exc_quality": {
        "text_color": "252 210 238",
        "border_color": "228 112 188",
        "background_color": "92 22 76 246",
        "minimap_size": "1",
        "minimap_color": "Pink",
        "minimap_shape": "Circle",
        "play_effect": "Pink",
        "font_size": 42,
    },
    "exc_3s_body": {
        "text_color": "244 198 228",
        "border_color": "206 96 168",
        "background_color": "76 20 66 244",
        "minimap_size": "1",
        "minimap_color": "Pink",
        "minimap_shape": "Diamond",
        "play_effect": "Pink Temp",
        "font_size": 41,
    },
    "exc_2s": {
        "text_color": "234 186 218",
        "border_color": "182 86 148",
        "background_color": "60 18 54 240",
        "minimap_size": "2",
        "minimap_color": "Pink",
        "minimap_shape": "Circle",
        "play_effect": "Pink Temp",
        "font_size": 40,
    },

    # --- 4. 咒符 (Crisp Lagoon-Cyan family) ---
    "charm_exc": {
        "text_color": "232 254 255",
        "border_color": "120 242 255",
        "background_color": "18 82 96 248",
        "minimap_size": "1",
        "minimap_color": "Cyan",
        "minimap_shape": "Diamond",
        "play_effect": "Cyan",
        "font_size": 42,
    },
    "charm_high": {
        "text_color": "204 244 252",
        "border_color": "102 206 228",
        "background_color": "20 56 68 242",
        "minimap_size": "1",
        "minimap_color": "Cyan",
        "minimap_shape": "Raindrop",
        "play_effect": "Cyan Temp",
        "font_size": 40,
    },
    "charm_quality": {
        "text_color": "182 228 242",
        "border_color": "82 168 192",
        "background_color": "16 42 52 236",
        "minimap_size": "2",
        "minimap_color": "Cyan",
        "minimap_shape": "Raindrop",
        "play_effect": "Grey Temp",
        "font_size": 39,
    },
    "charm_base": {
        "text_color": "158 202 218",
        "border_color": "60 120 140",
        "background_color": "12 28 36 224",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 38,
    },

    # --- 5. 药剂 (Emerald-Mint Potion family) ---
    "flask_exc": {
        "text_color": "230 255 244",
        "border_color": "96 244 182",
        "background_color": "16 86 64 250",
        "minimap_size": "1",
        "minimap_color": "Green",
        "minimap_shape": "Diamond",
        "play_effect": "Green",
        "font_size": 43,
    },
    "flask_high": {
        "text_color": "214 252 236",
        "border_color": "66 212 152",
        "background_color": "18 68 50 246",
        "minimap_size": "1",
        "minimap_color": "Green",
        "minimap_shape": "Raindrop",
        "play_effect": "Green Temp",
        "font_size": 41,
    },
    "flask_quality": {
        "text_color": "182 226 206",
        "border_color": "78 156 122",
        "background_color": "16 46 36 232",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 39,
    },
    "flask_ult_magic": {
        "text_color": "162 212 232",
        "border_color": "68 144 176",
        "background_color": "14 36 44 224",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 39,
    },
    "flask_ult_normal": {
        "text_color": "190 218 208",
        "border_color": "82 122 108",
        "background_color": "14 28 24 218",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 39,
    },
    "flask_low_magic": {
        "text_color": "138 184 206",
        "border_color": "52 104 128",
        "background_color": "12 24 30 212",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 38,
    },
    "flask_low_normal": {
        "text_color": "172 196 188",
        "border_color": "64 90 82",
        "background_color": "12 20 18 205",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 38,
    },

    # --- 6. 技能宝石 (Peacock-Teal family) ---
    "gem_kalguur_skill": {
        "text_color": "186 255 248",
        "border_color": "52 236 220",
        "background_color": "10 46 50 246",
        "minimap_size": "1",
        "minimap_color": "Cyan",
        "minimap_shape": "Diamond",
        "play_effect": "Cyan",
        "font_size": 42,
    },
    "gem_kalguur_support": {
        "text_color": "166 240 255",
        "border_color": "48 206 236",
        "background_color": "10 38 46 244",
        "minimap_size": "1",
        "minimap_color": "Cyan",
        "minimap_shape": "Circle",
        "play_effect": "Cyan Temp",
        "font_size": 41,
    },
    "gem_normal": {
        "text_color": "112 228 218",
        "border_color": "36 184 176",
        "background_color": "8 24 28 238",
        "minimap_size": "2",
        "minimap_color": "Cyan",
        "minimap_shape": "Diamond",
        "play_effect": "Cyan Temp",
        "font_size": 40,
    },

    # --- 7. 地图碎片 (Vault Key / Tablets / Waystones) ---
    "vault_key": {
        "text_color": "255 240 80",
        "border_color": "255 215 48",
        "background_color": "224 18 32 255",
        "minimap_size": "0",
        "minimap_color": "Red",
        "minimap_shape": "Star",
        "play_effect": "Red",
        "font_size": 45,
    },
    "tablet_unique_high": {
        "text_color": "255 220 156",
        "border_color": "255 152 56",
        "background_color": "84 32 10 250",
        "minimap_size": "0",
        "minimap_color": "Orange",
        "minimap_shape": "Cross",
        "play_effect": "Orange",
        "font_size": 44,
    },
    "tablet_unique_base": {
        "text_color": "255 170 84",
        "border_color": "224 118 38",
        "background_color": "58 24 10 244",
        "minimap_size": "1",
        "minimap_color": "Orange",
        "minimap_shape": "Cross",
        "play_effect": "Brown",
        "font_size": 42,
    },
    "tablet_base": {
        "text_color": "255 172 212",
        "border_color": "232 98 156",
        "background_color": "64 20 46 244",
        "minimap_size": "1",
        "minimap_color": "Pink",
        "minimap_shape": "Cross",
        "play_effect": "Pink Temp",
        "font_size": 41,
    },
    "tablet_other": {
        "text_color": "196 132 162",
        "border_color": "124 58 92",
        "background_color": "36 14 28 220",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 38,
    },
    "waystone": {
        "text_color": "222 246 255",
        "border_color": "164 218 236",
        "background_color": "18 30 42 242",
        "minimap_size": "1",
        "minimap_color": "White",
        "minimap_shape": "Square",
        "play_effect": "White Temp",
        "font_size": 40,
    },

    # --- 8. 升华 (Sanctum Seafoam-Teal family) ---
    "atlas_ticket_high": {
        "text_color": "204 255 246",
        "border_color": "108 242 228",
        "background_color": "16 74 84 250",
        "minimap_size": "0",
        "minimap_color": "Cyan",
        "minimap_shape": "Cross",
        "play_effect": "Cyan",
        "font_size": 44,
    },
    "atlas_ticket": {
        "text_color": "172 246 230",
        "border_color": "118 214 198",
        "background_color": "20 48 54 244",
        "minimap_size": "1",
        "minimap_color": "Cyan",
        "minimap_shape": "Cross",
        "play_effect": "Cyan Temp",
        "font_size": 41,
    },
    "atlas_key": {
        "text_color": "214 250 232",
        "border_color": "218 206 132",
        "background_color": "22 52 54 244",
        "minimap_size": "1",
        "minimap_color": "Cyan",
        "minimap_shape": "Pentagon",
        "play_effect": "Cyan Temp",
        "font_size": 41,
    },
    "relic_compact": {
        "text_color": "166 238 224",
        "border_color": "110 202 188",
        "background_color": "16 36 40 240",
        "minimap_size": "2",
        "minimap_color": "Cyan",
        "minimap_shape": "Diamond",
        "play_effect": "",
        "font_size": 40,
    },
    "relic_normal": {
        "text_color": "132 198 188",
        "border_color": "76 134 128",
        "background_color": "12 22 26 226",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 38,
    },

    # --- 9. 珠宝 (Jewel-Emerald family with Sapphire/Ruby/Emerald tint accents) ---
    "jewel_top": {
        "text_color": "214 255 188",
        "border_color": "112 248 102",
        "background_color": "18 82 38 250",
        "minimap_size": "0",
        "minimap_color": "Green",
        "minimap_shape": "Kite",
        "play_effect": "Green",
        "font_size": 44,
    },
    "jewel_sapphire": {
        "text_color": "148 232 252",
        "border_color": "78 196 224",
        "background_color": "10 28 36 240",
        "minimap_size": "1",
        "minimap_color": "Cyan",
        "minimap_shape": "Kite",
        "play_effect": "Green Temp",
        "font_size": 40,
    },
    "jewel_ruby": {
        "text_color": "252 178 168",
        "border_color": "224 114 108",
        "background_color": "32 16 18 240",
        "minimap_size": "1",
        "minimap_color": "Red",
        "minimap_shape": "Kite",
        "play_effect": "Green Temp",
        "font_size": 40,
    },
    "jewel_emerald": {
        "text_color": "142 244 162",
        "border_color": "88 214 116",
        "background_color": "10 30 16 240",
        "minimap_size": "1",
        "minimap_color": "Green",
        "minimap_shape": "Kite",
        "play_effect": "Green Temp",
        "font_size": 40,
    },

    # --- 10. 已鉴定词缀 (Luminous Olive-Lime family: Rare / Magic / Jewelry) ---
    "id_mod_rare": {
        "text_color": "246 255 162",
        "border_color": "176 246 74",
        "background_color": "52 78 18 250",
        "minimap_size": "1",
        "minimap_color": "Green",
        "minimap_shape": "Hexagon",
        "play_effect": "Green",
        "font_size": 43,
    },
    "id_mod_magic": {
        "text_color": "206 248 178",
        "border_color": "112 214 108",
        "background_color": "28 58 26 244",
        "minimap_size": "2",
        "minimap_color": "Green",
        "minimap_shape": "Hexagon",
        "play_effect": "Green Temp",
        "font_size": 41,
    },
    "id_mod_jewelry": {
        "text_color": "252 255 186",
        "border_color": "212 238 88",
        "background_color": "62 72 16 250",
        "minimap_size": "1",
        "minimap_color": "Yellow",
        "minimap_shape": "Hexagon",
        "play_effect": "Green",
        "font_size": 43,
    },

    # --- 11. 白装底材 (Translucent transparent dark glass bg, white-dominant text & white/silver-white borders) ---
    "white_chance": {
        "text_color": "255 253 244",
        "border_color": "252 246 224",
        "background_color": "0 0 0 165",
        "minimap_size": "1",
        "minimap_color": "White",
        "minimap_shape": "Square",
        "play_effect": "White Temp",
        "font_size": 42,
    },
    "white_gloves75": {
        "text_color": "246 251 255",
        "border_color": "226 236 246",
        "background_color": "0 0 0 160",
        "minimap_size": "1",
        "minimap_color": "White",
        "minimap_shape": "Square",
        "play_effect": "White Temp",
        "font_size": 42,
    },
    "white_weapon": {
        "text_color": "255 255 255",
        "border_color": "255 255 255",
        "background_color": "0 0 0 165",
        "minimap_size": "1",
        "minimap_color": "White",
        "minimap_shape": "Hexagon",
        "play_effect": "White",
        "font_size": 42,
    },
    "white_transition_weapon": {
        "text_color": "226 230 236",
        "border_color": "176 184 196",
        "background_color": "0 0 0 145",
        "minimap_size": "2",
        "minimap_color": "White",
        "minimap_shape": "Triangle",
        "play_effect": "Grey Temp",
        "font_size": 40,
    },
    "white_upgrade": {
        "text_color": "238 242 248",
        "border_color": "214 222 232",
        "background_color": "0 0 0 155",
        "minimap_size": "2",
        "minimap_color": "White",
        "minimap_shape": "Hexagon",
        "play_effect": "White Temp",
        "font_size": 41,
    },
    "white_choice": {
        "text_color": "248 246 240",
        "border_color": "234 228 218",
        "background_color": "0 0 0 155",
        "minimap_size": "2",
        "minimap_color": "White",
        "minimap_shape": "Hexagon",
        "play_effect": "White Temp",
        "font_size": 41,
    },
    "white_jewelry82": {
        "text_color": "254 254 250",
        "border_color": "242 242 238",
        "background_color": "0 0 0 165",
        "minimap_size": "1",
        "minimap_color": "White",
        "minimap_shape": "Circle",
        "play_effect": "White Temp",
        "font_size": 42,
    },
    "white_res_ring": {
        "text_color": "218 222 228",
        "border_color": "158 164 174",
        "background_color": "0 0 0 140",
        "minimap_size": "2",
        "minimap_color": "White",
        "minimap_shape": "Triangle",
        "play_effect": "Grey Temp",
        "font_size": 39,
    },

    # --- 12. 魔法装备 (Clear Sapphire-Blue family) ---
    "magic_weapon": {
        "text_color": "198 228 255",
        "border_color": "118 186 255",
        "background_color": "22 42 74 246",
        "minimap_size": "2",
        "minimap_color": "Blue",
        "minimap_shape": "Square",
        "play_effect": "Blue Temp",
        "font_size": 41,
    },
    "magic_upgrade": {
        "text_color": "178 216 252",
        "border_color": "96 168 236",
        "background_color": "18 36 62 244",
        "minimap_size": "2",
        "minimap_color": "Blue",
        "minimap_shape": "Square",
        "play_effect": "Grey Temp",
        "font_size": 40,
    },
    "magic_choice": {
        "text_color": "192 214 255",
        "border_color": "126 164 244",
        "background_color": "24 34 68 244",
        "minimap_size": "2",
        "minimap_color": "Blue",
        "minimap_shape": "Circle",
        "play_effect": "Grey Temp",
        "font_size": 40,
    },
    "magic_res_ring": {
        "text_color": "150 190 234",
        "border_color": "82 126 178",
        "background_color": "14 24 40 230",
        "minimap_size": "2",
        "minimap_color": "Blue",
        "minimap_shape": "Triangle",
        "play_effect": "Grey Temp",
        "font_size": 39,
    },
    "magic_high_tier": {
        "text_color": "134 172 218",
        "border_color": "62 96 138",
        "background_color": "12 18 28 218",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 38,
    },

    # --- 13. 稀有装备 (Classic Warm-Gold family: 5 distinct T1 + muted T2 + Res Ring) ---
    "rare_t1_martial": {
        "text_color": "252 228 136",
        "border_color": "220 176 68",
        "background_color": "48 36 14 246",
        "minimap_size": "2",
        "minimap_color": "Yellow",
        "minimap_shape": "Square",
        "play_effect": "Yellow Temp",
        "font_size": 41,
    },
    "rare_t1_caster": {
        "text_color": "248 234 156",
        "border_color": "212 184 92",
        "background_color": "44 34 22 246",
        "minimap_size": "2",
        "minimap_color": "Yellow",
        "minimap_shape": "Diamond",
        "play_effect": "Yellow Temp",
        "font_size": 41,
    },
    "rare_t1_sceptre": {
        "text_color": "255 244 166",
        "border_color": "226 206 86",
        "background_color": "48 42 16 246",
        "minimap_size": "2",
        "minimap_color": "Yellow",
        "minimap_shape": "Circle",
        "play_effect": "Yellow Temp",
        "font_size": 41,
    },
    "rare_t1_upgrade": {
        "text_color": "242 216 122",
        "border_color": "192 160 66",
        "background_color": "40 34 16 244",
        "minimap_size": "2",
        "minimap_color": "Yellow",
        "minimap_shape": "Square",
        "play_effect": "Grey Temp",
        "font_size": 40,
    },
    "rare_t1_choice": {
        "text_color": "248 224 128",
        "border_color": "214 178 72",
        "background_color": "46 38 14 246",
        "minimap_size": "2",
        "minimap_color": "Yellow",
        "minimap_shape": "Triangle",
        "play_effect": "Grey Temp",
        "font_size": 41,
    },
    "rare_t2_weapon": {
        "text_color": "198 176 92",
        "border_color": "116 98 44",
        "background_color": "20 18 12 222",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 38,
    },
    "rare_t2_armour": {
        "text_color": "190 168 82",
        "border_color": "98 84 36",
        "background_color": "16 14 10 220",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 38,
    },
    "rare_res_ring": {
        "text_color": "222 198 102",
        "border_color": "156 132 56",
        "background_color": "24 20 10 232",
        "minimap_size": "2",
        "minimap_color": "Yellow",
        "minimap_shape": "Triangle",
        "play_effect": "Grey Temp",
        "font_size": 39,
    },

    # --- Global / Misc ---
    "quest": {
        "text_color": "232 255 168",
        "border_color": "156 240 82",
        "background_color": "34 88 18 250",
        "minimap_size": "0",
        "minimap_color": "Green",
        "minimap_shape": "Pentagon",
        "play_effect": "Green",
        "font_size": 45,
    },
    "soul_coin": {
        "text_color": "248 238 200",
        "border_color": "196 176 118",
        "background_color": "48 36 22 242",
        "minimap_size": "1",
        "minimap_color": "White",
        "minimap_shape": "Pentagon",
        "play_effect": "White Temp",
        "font_size": 40,
    },
    "gold_drop": {
        "text_color": "168 214 148",
        "border_color": "0 0 0",
        "background_color": "12 12 10 195",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 40,
    },
    "fallback_unknown": {
        "text_color": "255 232 242",
        "border_color": "255 112 162",
        "background_color": "122 24 62 246",
        "minimap_size": "1",
        "minimap_color": "Pink",
        "minimap_shape": "Cross",
        "play_effect": "Pink",
        "font_size": 42,
    },
    "cur_stack": {
        "text_color": "255 245 220",
        "border_color": "248 164 68",
        "background_color": "128 68 18 248",
        "minimap_size": "1",
        "minimap_color": "Orange",
        "minimap_shape": "Circle",
        "play_effect": "Orange Temp",
        "font_size": 44,
    },
    "cur_low": {
        "text_color": "255 244 214",
        "border_color": "224 182 96",
        "background_color": "56 44 28 242",
        "minimap_size": "",
        "minimap_color": "",
        "minimap_shape": "",
        "play_effect": "",
        "font_size": 44,
    },
}


def _classify_rule_style(rule: dict[str, Any]) -> str | None:
    """Idempotently map any built-in rule to its cohesive category color style."""
    sec = str(rule.get("section") or "").strip()
    title = str(rule.get("title") or "").strip()

    # Global / Stack / Misc
    if title == "任务道具":
        return "quest"
    if title == "灵魂硬币":
        return "soul_coin"
    if title in ("金币", "金币堆叠"):
        return "gold_drop"
    if title in ("活动通货", "全局设置", "未知新物品提醒"):
        return "fallback_unknown"
    if title in ("崇高石堆叠", "维金堆叠"):
        return "cur_stack"
    if title in ("其它孕育赠礼", "剩余孕育赠礼"):
        return "cur_low"

    # 1. 高价传奇
    if sec == "高价传奇":
        if "卡兰德之触" in title:
            return "unique_mirror_ring"
        if "高价值" in title:
            return "unique_top"
        if "双瓦" in title or "瓦尔" in title:
            return "unique_vaal"
        return "unique_high"

    # 2. 特定基底
    if sec == "特定基底":
        if "裂隙" in title:
            return "special_breach"
        if "卡兰德" in title or "镜湖" in title:
            return "special_kalandra"
        return "special_delirium"

    # 3. 卓越装备 (unified Neon Plum-Magenta family including 双瓦装备)
    if sec == "卓越装备":
        if "双瓦" in title:
            return "exc_twice_corrupted"
        if "四孔" in title:
            return "exc_4s"
        if "单手/防具" in title:
            return "exc_3s_high"
        if "品质" in title:
            return "exc_quality"
        if "三孔" in title:
            return "exc_3s_body"
        return "exc_2s"

    # 4. 咒符
    if sec == "咒符":
        if "卓越" in title:
            return "charm_exc"
        if "高价" in title:
            return "charm_high"
        if "品质" in title:
            return "charm_quality"
        return "charm_base"

    # 5. 药剂
    if sec == "药剂":
        if "卓越" in title:
            return "flask_exc"
        if "高物等" in title:
            return "flask_high"
        if "品质" in title:
            return "flask_quality"
        if "终极" in title and "(魔法)" in title:
            return "flask_ult_magic"
        if "终极" in title:
            return "flask_ult_normal"
        if "(魔法)" in title:
            return "flask_low_magic"
        return "flask_low_normal"

    # 6. 技能宝石
    if sec == "技能宝石":
        if "卡古兰技能" in title:
            return "gem_kalguur_skill"
        if "卡古兰辅助" in title:
            return "gem_kalguur_support"
        return "gem_normal"

    # 7. 地图碎片
    if sec == "地图碎片":
        if "圣物厅钥匙" in title:
            return "vault_key"
        if "传奇先驱石板(高价值)" in title:
            return "tablet_unique_high"
        if "传奇先驱石板" in title:
            return "tablet_unique_base"
        if "其余先驱石板" in title:
            return "tablet_other"
        if "先驱石板" in title:
            return "tablet_base"
        if "引路石" in title:
            return "waystone"

    # 8. 升华
    if sec == "升华":
        if "83物等" in title:
            return "atlas_ticket_high"
        if "迷宫钥匙" in title:
            return "atlas_key"
        if "1x2" in title or "2x1" in title:
            return "relic_compact"
        if "遗物" in title:
            return "relic_normal"
        return "atlas_ticket"

    # 9. 珠宝
    if sec == "珠宝":
        if "失落" in title:
            return "jewel_top"
        if "蓝玉" in title:
            return "jewel_sapphire"
        if "红玉" in title:
            return "jewel_ruby"
        return "jewel_emerald"

    # 10. 已鉴定词缀
    if sec == "已鉴定词缀":
        if "(稀有)" in title:
            return "id_mod_rare"
        if "(魔法)" in title:
            return "id_mod_magic"
        return "id_mod_jewelry"

    # 11. 白装底材
    if sec == "白装底材":
        if "机会石" in title:
            return "white_chance"
        if "武圣手套" in title:
            return "white_gloves75"
        if "过渡武器" in title:
            return "white_transition_weapon"
        if "武器" in title:
            return "white_weapon"
        if "升级制" in title or "防具与副手" in title or "防具底材" in title:
            return "white_upgrade"
        if "选择制" in title or "胸甲" in title or "实用基底" in title:
            return "white_choice"
        if "高物等首饰" in title:
            return "white_jewelry82"
        return "white_res_ring"

    # 12. 魔法装备
    if sec == "魔法装备":
        if "武器" in title:
            return "magic_weapon"
        if "升级制" in title or "防具与副手" in title or "防具底材" in title:
            return "magic_upgrade"
        if "选择制" in title or "胸甲" in title or "实用基底" in title:
            return "magic_choice"
        if "抗性戒指" in title:
            return "magic_res_ring"
        return "magic_high_tier"

    # 13. 稀有装备
    if sec == "稀有装备":
        if "抗性戒指" in title:
            return "rare_res_ring"
        if "T1" in title or "优秀底材" in title or "实用底材" in title or "实用基底" in title:
            if "军用武器" in title:
                return "rare_t1_martial"
            if "法系武器" in title:
                return "rare_t1_caster"
            if "权杖" in title:
                return "rare_t1_sceptre"
            if "升级制" in title or "防具与副手" in title or "防具底材" in title:
                return "rare_t1_upgrade"
            return "rare_t1_choice"
        if "武器" in title or "权杖" in title:
            return "rare_t2_weapon"
        return "rare_t2_armour"

    # 14. 开荒装备
    if sec == "开荒装备":
        if "带孔" in title:
            return "gear_socket_salvage"
        if "品质" in title:
            return "gear_quality_muted"
        if "首饰(稀有)" in title:
            return "jewelry_rare"
        if "首饰(魔法)" in title:
            return "jewelry_magic"
        if "首饰(普通)" in title:
            return "jewelry_normal"
        if "稀有" in title:
            return "gear_rare_muted"
        if "魔法" in title:
            return "gear_magic_muted"
        return "gear_normal_muted"

    return None


def apply_kaka_color_scheme(rules: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Apply the idempotent, collision-free KaKa category color palette & font sizes."""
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
        if "font_size" in preset:
            rule["font_size"] = int(preset["font_size"])
    return rules
