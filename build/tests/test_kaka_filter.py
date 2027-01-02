"""Automated tests for KaKa Filter Studio core engine, rate limiting, and web API."""

from __future__ import annotations

import json
import pathlib
import re
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.filter_builder import (
    build_stage_filter_text,
    compile_condition_rows_to_branches,
    compute_sound_path_prefix,
    generate_all_filters,
    resolve_item_tier,
    sync_sound_directory,
)
from core.filter_parser import parse_filter_text
from core.intl_fallback import merge_intl_fill_missing_only, parse_ninja_exchange_overview
from core.models import CATEGORY_DEFAULT_SOUNDS, DEFAULT_PRICE_TIERS
from core.pricing import sanitize_summary_payload
from core.rate_limit import PriceUpdateRateLimiter
from core.storage import KaKaStorage
from core.tablets import (
    is_valid_poe_mod_name,
    normalize_tablet_affixes_payload,
    normalize_whole_tablets_payload,
)
from server.web_server import create_server


SAMPLE_API_PAYLOAD = [
    {
        "category_label": "通货仓库",
        "items": [
            {
                "item_name": "神圣石",
                "engname": "Divine Orb",
                "currency_unit": "e",
                "latest_buy1": 600,
                "latest_sell1": 600,
                "buy_avg_12h": 590,
                "buy_avg_24h": 580,
                "error": False,
            },
            {
                "item_name": "崇高石",
                "engname": "Exalted Orb",
                "currency_unit": "e",
                "latest_buy1": 0,
                "latest_sell1": 0,
                "error": False,
            },
            {
                "item_name": "混沌石",
                "engname": "Chaos Orb",
                "currency_unit": "e",
                "latest_buy1": 35,
                "latest_sell1": 35,
                "buy_avg_12h": 34,
                "error": False,
            },
            {
                "item_name": "卡兰德的魔镜",
                "engname": "Mirror of Kalandra",
                "currency_unit": "d",
                "latest_buy1": 2200,
                "latest_sell1": 2100,
                "buy_avg_12h": 2150,
                "error": False,
            },
            {
                "item_name": "增幅石",
                "engname": "Orb of Augmentation",
                "currency_unit": "e",
                # OCR spike anomaly (latest=50 vs history=0.05) should fall back to history!
                "latest_buy1": 50.0,
                "latest_sell1": 0.04,
                "buy_avg_12h": 0.05,
                "buy_avg_24h": 0.05,
                "error": True,
                "error_info": "OCR spike",
            },
        ],
    },
    {
        "category_label": "征服者通货",
        "items": [
            {
                "item_name": "血兽丝线",
                "engname": "Crimson Leather",
                "currency_unit": "e",
                "latest_buy1": 45,
                "latest_sell1": 40,
                "buy_avg_12h": 42,
                "error": False,
            }
        ],
    },
]


class KaKaFilterTests(unittest.TestCase):
    def test_pricing_sanitization_and_aliases(self) -> None:
        snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)
        self.assertEqual(snap["divine_to_exalted"], 600.0)
        self.assertEqual(snap["chaos_to_exalted"], 35.0)
        self.assertEqual(snap["available_units"], ["e", "c", "d"])

        by_eng = {it["engname"]: it for it in snap["items"]}
        self.assertEqual(by_eng["Exalted Orb"]["price_e"], 1.0)
        self.assertEqual(by_eng["Chaos Orb"]["price_c"], 1.0)
        self.assertEqual(by_eng["Chaos Orb"]["price_e"], 35.0)
        self.assertEqual(by_eng["Divine Orb"]["price_d"], 1.0)
        self.assertAlmostEqual(by_eng["Divine Orb"]["price_c"], 600.0 / 35.0, places=2)
        self.assertAlmostEqual(by_eng["Mirror of Kalandra"]["price_d"], 2149.4185, places=2)
        # OCR spike on Orb of Augmentation must be rejected in favor of historical 0.05
        self.assertLess(by_eng["Orb of Augmentation"]["price_e"], 0.1)
        # Alias Crimson Leather -> Sanguar Thread
        self.assertIn("Sanguar Thread", by_eng)
        self.assertNotIn("Crimson Leather", by_eng)

    def test_default_six_price_tiers_and_custom_range(self) -> None:
        # Verify default 6 vibrancy-by-price tiers: >=100D, >=30D, >=10D, >=1D, >=1C, <1C
        self.assertEqual(len(DEFAULT_PRICE_TIERS), 6)
        d_rate = 600.0
        c_rate = 35.0
        cases = [
            ({"price_e": 65000.0, "price_d": 108.3}, "tier_d100"),
            ({"price_e": 21000.0, "price_d": 35.0}, "tier_d30"),
            ({"price_e": 7200.0, "price_d": 12.0}, "tier_d10"),
            ({"price_e": 1200.0, "price_d": 2.0}, "tier_d1"),
            ({"price_e": 70.0, "price_c": 2.0}, "tier_c1"),
            ({"price_e": 5.0, "price_c": 0.14}, "tier_low"),
            ({"price_e": 0.2, "price_c": 0.005}, "tier_low"),
        ]
        for item, expected_id in cases:
            matched = resolve_item_tier(item, DEFAULT_PRICE_TIERS, d_rate, c_rate)
            self.assertIsNotNone(matched)
            self.assertEqual(matched["id"], expected_id)

        # Verify ascending default tier voice files, exact-match-only lowest tier, and disable_drop_sound=False by default
        by_id = {t["id"]: t for t in DEFAULT_PRICE_TIERS}
        self.assertEqual(by_id["tier_low"]["sound_mode"], "keep")
        self.assertEqual(by_id["tier_low"]["sound_file"], "")
        self.assertEqual(by_id["tier_low"]["font_size"], 40)
        self.assertEqual(by_id["tier_low"]["text_color"], "235 244 252")
        self.assertEqual(by_id["tier_low"]["border_color"], "148 184 214")
        self.assertEqual(by_id["tier_low"]["background_color"], "32 42 54 240")
        for t in DEFAULT_PRICE_TIERS:
            self.assertFalse(t["disable_drop_sound"], f"{t['id']} should default disable_drop_sound=False")
        self.assertEqual(by_id["tier_c1"]["sound_file"], "有你想要的东西.mp3")
        self.assertEqual(by_id["tier_d1"]["sound_file"], "有价值物品.mp3")
        self.assertEqual(by_id["tier_d10"]["sound_file"], "高价值物品.mp3")
        self.assertEqual(by_id["tier_d30"]["sound_file"], "超高价值物品.mp3")
        self.assertEqual(by_id["tier_d100"]["sound_file"], "超高价值物品.mp3")

        # All Divine-tier drops (>=1D) must use maximum POE2 font size 45 and 4 distinct background colors
        divine_tiers = [t for t in DEFAULT_PRICE_TIERS if t["id"] in ("tier_d100", "tier_d30", "tier_d10", "tier_d1")]
        self.assertEqual(len(divine_tiers), 4)
        for dt in divine_tiers:
            self.assertEqual(dt["font_size"], 45)
        self.assertEqual(len({dt["background_color"] for dt in divine_tiers}), 4)
        # All price tiers must use readable font sizes >= 36
        for t in DEFAULT_PRICE_TIERS:
            self.assertGreaterEqual(t["font_size"], 36)

        # Verify custom bounded price range (e.g. 2C ~ 5C)
        custom_tiers = [
            {"id": "mid_band", "min_value": 2.0, "unit": "c", "max_value": 5.0, "max_unit": "c"},
            {"id": "fallback", "min_value": 0.0, "unit": "e", "max_value": None, "max_unit": "e"},
        ]
        # 3C (105E) falls inside [2C, 5C)
        self.assertEqual(resolve_item_tier({"price_e": 105.0}, custom_tiers, d_rate, c_rate)["id"], "mid_band")
        # 6C (210E) exceeds 5C cap -> does NOT match mid_band
        self.assertEqual(resolve_item_tier({"price_e": 210.0}, custom_tiers, d_rate, c_rate)["id"], "fallback")

    def test_divine_only_api_restricts_available_units(self) -> None:
        divine_only_payload = [
            {
                "category_label": "通货仓库",
                "items": [
                    {
                        "item_name": "卡兰德的魔镜",
                        "engname": "Mirror of Kalandra",
                        "currency_unit": "d",
                        "latest_buy1": 2000,
                        "latest_sell1": 1950,
                        "error": False,
                    }
                ],
            }
        ]
        snap = sanitize_summary_payload(divine_only_payload)
        self.assertIsNone(snap["divine_to_exalted"])
        self.assertEqual(snap["available_units"], ["d"])

    def test_rate_limiter_enforces_5s_cooldown(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            rl = PriceUpdateRateLimiter(pathlib.Path(tmp) / "rl.json", cooldown_seconds=5)
            ok1, _ = rl.try_acquire(now=1000.0)
            self.assertTrue(ok1)

            ok2, st2 = rl.try_acquire(now=1002.0)
            self.assertFalse(ok2)
            self.assertAlmostEqual(st2["remaining_seconds"], 3.0, places=1)

            ok3, _ = rl.try_acquire(now=1006.0)
            self.assertTrue(ok3)

    def test_parser_and_builder_respect_fixed_locks_and_branding(self) -> None:
        sample_filter = """
# -------------------------- 全局通货 -------------------------- #
Show # 神圣石
    Class "Stackable Currency"
    BaseType "Divine Orb"
    SetTextColor 255 255 255
    SetBorderColor 218 8 98
    SetBackgroundColor 218 8 98 255
    SetFontSize 45
    MinimapIcon 0 Pink Star
    PlayEffect Pink
    CustomAlertSound "旧音效/神圣石.mp3" 300
    DisableDropSound

Show # 增幅石
    Class "Stackable Currency"
    BaseType "Orb of Augmentation"
    SetFontSize 36
    CustomAlertSound "旧音效/增幅石.mp3" 300
"""
        snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)
        known = {it["engname"] for it in snap["items"]}
        rules = parse_filter_text(sample_filter, known_market_basetypes=known)
        self.assertEqual(len(rules), 2)
        self.assertEqual(rules[0]["sound_file"], "神圣石.mp3")

        # Lock Orb of Augmentation to fixed_show so dynamic low-price hide does not override it
        rules[1]["price_mode"] = "fixed_show"

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        cfg["rules"] = rules
        cfg["item_overrides"] = {"Mirror of Kalandra": {"mode": "fixed_hide"}}

        speed_stage = next(s for s in cfg["stages"] if s["id"] == "speed")
        text, stats = build_stage_filter_text(speed_stage, cfg, snap)

        self.assertNotIn("剑心", text)
        self.assertIn('CustomAlertSound "卡卡音效/神圣石.mp3"', text)
        self.assertIn('[固定隐藏] 卡兰德的魔镜', text)
        self.assertIn('Show # [固定规则] 增幅石', text)
        # Sanguar Thread (~42E) must be promoted dynamically into High Value tier
        self.assertIn('"Sanguar Thread"', text)
        self.assertGreaterEqual(stats["dynamic_shown"], 1)

    def test_generate_all_filters_and_sync_sibling_sounds(self) -> None:
        snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()

        with tempfile.TemporaryDirectory() as tmp:
            cfg["output_dir"] = tmp
            res = generate_all_filters(cfg, snap, storage.sound_dir)
            self.assertEqual(len(res["files"]), 6)
            out_dir = pathlib.Path(tmp)
            expected_names = {
                "卡卡过滤[1].剧情.filter",
                "卡卡过滤[2].异界.filter",
                "卡卡过滤[3].后期.filter",
                "卡卡过滤[4].速刷.filter",
                "卡卡过滤[5].打宝.filter",
                "卡卡过滤[6].纯价格.filter",
            }
            actual_names = {p.name for p in out_dir.glob("*.filter")}
            self.assertEqual(actual_names, expected_names)

            # Verify sibling 卡卡音效/ directory was synced
            sfx_dir = out_dir / "卡卡音效"
            self.assertTrue(sfx_dir.is_dir())
            self.assertGreater(len(list(sfx_dir.glob("*.mp3"))), 100)

            # Ensure zero mentions of 剑心 across all 5 generated files
            for f in out_dir.glob("*.filter"):
                content = f.read_text(encoding="utf-8")
                self.assertNotIn("剑心", content, f"Unexpected third-party text in {f.name}")

    def test_web_server_endpoints(self) -> None:
        server = create_server(PROJECT_ROOT, host="127.0.0.1", port=0)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            with opener.open(f"http://127.0.0.1:{port}/api/state", timeout=5) as r:
                self.assertEqual(r.status, 200)
                data = json.loads(r.read().decode("utf-8"))
                self.assertEqual(data["sound_dir_name"], "卡卡音效")
                self.assertGreater(len(data["sound_files"]), 100)
                self.assertEqual(len(data["config"]["stages"]), 6)
                self.assertIn("Source-Available Non-Commercial License", data["license_text"])
                self.assertIn("严禁", data["license_text"].replace("严格禁止", "严禁"))

            with opener.open(f"http://127.0.0.1:{port}/api/license", timeout=5) as r:
                self.assertEqual(r.status, 200)
                lic = json.loads(r.read().decode("utf-8"))
                self.assertIn("KaKa Filter", lic["text"])

            with opener.open(f"http://127.0.0.1:{port}/api/preview?stage=mf", timeout=5) as r:
                self.assertEqual(r.status, 200)
                prev = json.loads(r.read().decode("utf-8"))
                self.assertEqual(prev["filename"], "卡卡过滤[5].打宝.filter")
                self.assertIn("卡卡过滤", prev["content"])
                self.assertNotIn("剑心", prev["content"])

            with opener.open(f"http://127.0.0.1:{port}/api/preview?stage=late", timeout=5) as r:
                self.assertEqual(r.status, 200)
                prev_late = json.loads(r.read().decode("utf-8"))
                self.assertEqual(prev_late["filename"], "卡卡过滤[3].后期.filter")
                self.assertIn("ItemLevel >= 80", prev_late["content"])
                self.assertNotIn("剑心", prev_late["content"])

            with opener.open(f"http://127.0.0.1:{port}/", timeout=5) as r:
                self.assertEqual(r.status, 200)
                html = r.read().decode("utf-8")
                self.assertIn("卡卡过滤", html)
        finally:
            server.shutdown()
            server.server_close()

    def test_portable_auto_output_dir_resolution(self) -> None:
        # 1. Placed inside "Path of Exile 2\kaka_filter" -> "Path of Exile 2\WeGameFilters\卡卡过滤"
        with tempfile.TemporaryDirectory() as tmp:
            poe2_dir = pathlib.Path(tmp) / "Path of Exile 2"
            proj_in_poe2 = poe2_dir / "kaka_filter"
            proj_in_poe2.mkdir(parents=True, exist_ok=True)
            expected_wg = (poe2_dir / "WeGameFilters" / "卡卡过滤").resolve()
            st_poe2 = KaKaStorage(proj_in_poe2)
            self.assertEqual(st_poe2.resolve_output_dir("auto"), expected_wg)
            self.assertEqual(st_poe2.resolve_output_dir("../WeGameFilters/卡卡过滤"), expected_wg)

            # 2. Placed inside "Path of Exile 2\WeGameFilters\kaka_filter" -> "Path of Exile 2\WeGameFilters\卡卡过滤"
            proj_in_wg = poe2_dir / "WeGameFilters" / "kaka_filter"
            proj_in_wg.mkdir(parents=True, exist_ok=True)
            st_wg = KaKaStorage(proj_in_wg)
            self.assertEqual(st_wg.resolve_output_dir("auto"), expected_wg)
            self.assertEqual(st_wg.resolve_output_dir("../卡卡过滤"), expected_wg)

            # Manual external path creates/uses 卡卡过滤 subfolder without double nesting
            ext = pathlib.Path(tmp) / "ExternalTarget"
            self.assertEqual(st_wg.resolve_output_dir(str(ext)), (ext / "卡卡过滤").resolve())
            self.assertEqual(st_wg.resolve_output_dir(str(ext / "卡卡过滤")), (ext / "卡卡过滤").resolve())

        # 3. When placed elsewhere, "auto" resolves dynamically to current user's POE2\WeGameFilters\卡卡过滤
        storage = KaKaStorage(PROJECT_ROOT)
        resolved = str(storage.resolve_output_dir("auto"))
        self.assertTrue(
            resolved.endswith(
                str(pathlib.Path("Documents") / "My Games" / "Path of Exile 2" / "WeGameFilters" / "卡卡过滤")
            ),
            f"Unexpected resolved auto output_dir: {resolved}",
        )
        # 4. Default config uses portable "auto" rather than hardcoding a username
        self.assertEqual(storage.build_default_config()["output_dir"], "auto")

    def test_web_server_idle_auto_shutdown_and_manual_stop(self) -> None:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

        # A. Verify automatic shutdown after idle timeout (short 0.35s timeout for fast test)
        server_idle = create_server(PROJECT_ROOT, host="127.0.0.1", port=0, idle_timeout_seconds=0.35)
        t_idle = threading.Thread(target=server_idle.serve_forever, daemon=True)
        t_idle.start()
        t_idle.join(timeout=2.5)
        self.assertFalse(t_idle.is_alive(), "Server did not auto-shutdown after idle timeout")
        self.assertTrue(server_idle.idle_monitor.timed_out)  # type: ignore[attr-defined]
        server_idle.server_close()

        # B. Verify /api/health, /api/ping, and graceful /api/shutdown
        server_stop = create_server(PROJECT_ROOT, host="127.0.0.1", port=0, idle_timeout_seconds=1800.0)
        port = server_stop.server_address[1]
        t_stop = threading.Thread(target=server_stop.serve_forever, daemon=True)
        t_stop.start()
        try:
            with opener.open(f"http://127.0.0.1:{port}/api/health", timeout=3) as r:
                health = json.loads(r.read().decode("utf-8"))
                self.assertTrue(health["ok"])
                self.assertEqual(health["app"], "kaka_filter")
                self.assertEqual(health["idle_timeout_seconds"], 1800.0)

            req_ping = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/ping",
                data=b"{}",
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with opener.open(req_ping, timeout=3) as r:
                self.assertEqual(r.status, 200)

            req_stop = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/shutdown",
                data=b"{}",
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with opener.open(req_stop, timeout=3) as r:
                self.assertEqual(r.status, 200)

            t_stop.join(timeout=3.0)
            self.assertFalse(t_stop.is_alive(), "Server did not stop after /api/shutdown")
        finally:
            server_stop.stop_watchdog_event.set()  # type: ignore[attr-defined]
            server_stop.server_close()

    def test_windows_batch_files_use_strict_crlf(self) -> None:
        for bat in PROJECT_ROOT.glob("*.bat"):
            raw = bat.read_bytes()
            crlf = raw.count(b"\r\n")
            bare_lf = raw.count(b"\n") - crlf
            self.assertGreater(crlf, 0, f"{bat.name} missing CRLF line endings")
            self.assertEqual(bare_lf, 0, f"{bat.name} contains bare LF which breaks cmd.exe UTF-8 parsing")

    def test_cn_tablets_and_affixes_generation_and_locks(self) -> None:
        rates = {"exalted": 1.0, "divine": 600.0, "chaos": 34.0, "alch": 1.0}
        whole_payload = {
            "server": "cn",
            "league": "瓦尔克拉斯征服者",
            "data": [
                {
                    "id": "Abyss_Tablet:rare",
                    "base_id": "Abyss_Tablet",
                    "name": "深渊石板",
                    "name_en": "Abyss Tablet",
                    "base_name": "深渊石板",
                    "rarity": "rare",
                    "prices": {"exalted": {"count": 10, "min": 55, "low_sample_median": 60.0, "max": 65}},
                    "sample_count": 10,
                },
                {
                    "id": "The_Grand_Project",
                    "name": "宏伟计划",
                    "name_en": "The Grand Project",
                    "base_name": "能量辐照石板",
                    "rarity": "unique",
                    "prices": {"exalted": {"count": 6, "min": 2700, "low_sample_median": 2760.0, "max": 2800}},
                    "sample_count": 6,
                },
                {
                    "id": "Mastered_Domain",
                    "name": "疆域主宰",
                    "name_en": "Mastered Domain",
                    "base_name": "能量辐照石板",
                    "rarity": "unique",
                    "prices": {"exalted": {"count": 10, "min": 10, "low_sample_median": 12.0, "max": 15}},
                    "sample_count": 10,
                },
            ],
        }
        affix_rows = [
            {
                "id": "a1",
                "server": "cn",
                "rarity": "rare",
                "tablet": "Abyss_Tablet",
                "tablet_name": "深渊石板",
                "tablet_en": "Abyss Tablet",
                "generation": "prefix",
                "name": "阿兹莫里的",
                "name_en": "Azmeri's",
                "text": "地图包含 1 个额外的阿兹莫里之灵",
                "prices": {"exalted": {"count": 8, "min": 50, "low_sample_median": 57.0, "max": 60}},
                "sample_count": 8,
            },
            {
                "id": "a2",
                "server": "cn",
                "rarity": "rare",
                "tablet": "Abyss_Tablet",
                "tablet_name": "深渊石板",
                "tablet_en": "Abyss Tablet",
                "generation": "prefix",
                "name": "低价词缀",
                "name_en": "of Cheapness",
                "text": "low value",
                "prices": {"exalted": {"count": 5, "min": 1, "low_sample_median": 2.0, "max": 3}},
                "sample_count": 5,
            },
            {
                "id": "a3",
                "server": "cn",
                "rarity": "rare",
                "tablet": "Temple_Tablet",
                "tablet_name": "神庙石板",
                "tablet_en": "Temple Tablet",
                "generation": "suffix",
                "name": "TowerIncursionTokenChance",
                "name_en": "TowerIncursionTokenChance",
                "text": "internal mod id must be filtered out",
                "prices": {"exalted": {"count": 10, "min": 200, "low_sample_median": 250.0, "max": 300}},
                "sample_count": 10,
            },
        ]
        wt = normalize_whole_tablets_payload(whole_payload, rates, 600.0)
        af = normalize_tablet_affixes_payload(affix_rows, rates, 600.0)
        # Internal CamelCase mod IDs (like TowerIncursionTokenChance) must be stripped
        self.assertTrue(all(x["name_en"] != "TowerIncursionTokenChance" for x in af))

        # Unique base Irradiated Tablet must pick max unique (The Grand Project = 2760E)
        self.assertEqual(len(wt["unique_bases"]), 1)
        self.assertEqual(wt["unique_bases"][0]["base_en"], "Irradiated Tablet")
        self.assertEqual(wt["unique_bases"][0]["price_e"], 2760.0)

        snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)
        snap["tablets"] = {
            "whole_tablets": wt["whole_tablets"],
            "unique_tablets": wt["unique_tablets"],
            "unique_bases": wt["unique_bases"],
            "affixes": af,
        }
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        # Lock Abyss_Tablet:rare to fixed_hide to verify tablet_overrides lock works
        cfg["tablet_overrides"] = {"Abyss_Tablet:rare": {"mode": "fixed_hide"}}

        mf_stage = next(s for s in cfg["stages"] if s["id"] == "mf")
        text, stats = build_stage_filter_text(mf_stage, cfg, snap)
        self.assertGreaterEqual(stats["tablet_rules"], 3)
        self.assertIn('BaseType == "Irradiated Tablet"', text)
        self.assertIn('HasExplicitMod "Azmeri\'s"', text)
        self.assertNotIn("of Cheapness", text)
        self.assertNotIn("TowerIncursionTokenChance", text)
        self.assertIn("Hide # [固定隐藏·整件碑牌] 深渊石板", text)

    def test_intl_fallback_fills_missing_without_overwriting_cn(self) -> None:
        cn_snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)
        ninja_payload = {
            "core": {"primary": "divine", "rates": {"exalted": 300.0}},
            "items": [
                {"id": "div", "name": "Divine Orb", "image": ""},
                {"id": "mirror", "name": "Mirror of Kalandra", "image": ""},
                {"id": "gem20", "name": "Uncut Skill Gem (Level 20)", "image": ""},
            ],
            "lines": [
                # International Divine Orb / Mirror must NEVER overwrite CN values
                {"id": "div", "primaryValue": 1.0},
                {"id": "mirror", "primaryValue": 999.0},
                # Missing item in CN must be added as intl_fallback using CN D/E rate (600)
                {"id": "gem20", "primaryValue": 0.5},
            ],
        }
        intl_rows = parse_ninja_exchange_overview(ninja_payload, "国际参考·技能宝石", cn_snap["divine_to_exalted"])
        merged, mstats = merge_intl_fill_missing_only(cn_snap, intl_rows)

        self.assertEqual(merged["divine_to_exalted"], 600.0)
        self.assertEqual(mstats["added_new"], 1)
        self.assertEqual(mstats["skipped_existing_cn"], 2)

        by_eng = {it["engname"]: it for it in merged["items"]}
        # CN Mirror (~2149D) untouched, NOT overwritten by intl 999D!
        self.assertGreater(by_eng["Mirror of Kalandra"]["price_d"], 2000.0)
        self.assertEqual(by_eng["Mirror of Kalandra"]["source"], "poecurrency_cn")
        # Missing Uncut Skill Gem (Level 20) added via intl fallback (0.5D * 600E = 300E) with Chinese name!
        self.assertIn("Uncut Skill Gem (Level 20)", by_eng)
        self.assertEqual(by_eng["Uncut Skill Gem (Level 20)"]["source"], "intl_ninja")
        self.assertEqual(by_eng["Uncut Skill Gem (Level 20)"]["item_name"], "未切割的技能宝石（等级 20）")
        self.assertEqual(by_eng["Uncut Skill Gem (Level 20)"]["price_e"], 300.0)

    def test_sound_path_prefix_and_all_sounds_exist(self) -> None:
        # 1. Verify compute_sound_path_prefix computes relative paths from Path of Exile 2 root
        with tempfile.TemporaryDirectory() as tmp:
            poe2 = pathlib.Path(tmp) / "Path of Exile 2"
            wg_kaka = poe2 / "WeGameFilters" / "卡卡过滤"
            wg_kaka.mkdir(parents=True, exist_ok=True)
            self.assertEqual(compute_sound_path_prefix(wg_kaka), "WeGameFilters/卡卡过滤/卡卡音效")
            self.assertEqual(compute_sound_path_prefix(poe2 / "卡卡过滤"), "卡卡过滤/卡卡音效")
            self.assertEqual(compute_sound_path_prefix(poe2), "卡卡音效")
            self.assertEqual(compute_sound_path_prefix(pathlib.Path(tmp) / "Standalone"), "卡卡音效")

            # 2. Generate into simulated Path of Exile 2\WeGameFilters\卡卡过滤 and validate every CustomAlertSound
            storage = KaKaStorage(PROJECT_ROOT)
            cfg = storage.load_config()
            snap = storage.load_price_cache() or sanitize_summary_payload(SAMPLE_API_PAYLOAD)
            res = generate_all_filters(cfg, snap, storage.sound_dir, resolved_output_dir=wg_kaka)
            self.assertEqual(res["sound_prefix"], "WeGameFilters/卡卡过滤/卡卡音效")

            actual_sounds = {p.name for p in (wg_kaka / "卡卡音效").iterdir() if p.is_file()}
            sound_re = re.compile(r'CustomAlertSound\s+"([^"]+)"\s+(\d+)')
            for fmeta in res["files"]:
                content = pathlib.Path(fmeta["path"]).read_text(encoding="utf-8")
                self.assertNotIn("剑心", content)
                matches = sound_re.findall(content)
                self.assertGreater(len(matches), 100)
                for rel_path, _vol in matches:
                    self.assertTrue(
                        rel_path.startswith("WeGameFilters/卡卡过滤/卡卡音效/"),
                        f"Wrong sound prefix in {fmeta['filename']}: {rel_path}",
                    )
                    # Every relative path must resolve to an existing file from the POE2 root!
                    resolved_mp3 = poe2 / pathlib.Path(rel_path)
                    self.assertTrue(
                        resolved_mp3.is_file(),
                        f"Missing sound referenced in {fmeta['filename']}: {rel_path}",
                    )
                # Ensure no Hide block emits CustomAlertSound
                for blk in content.split("\n\n"):
                    if blk.strip().startswith("Hide"):
                        self.assertNotIn("CustomAlertSound", blk)
                # Ensure every HasExplicitMod token is a valid POE2 mod name (no internal CamelCase IDs)
                for line in content.splitlines():
                    s = line.strip()
                    if s.startswith("HasExplicitMod"):
                        for mod_tok in re.findall(r'"([^"]+)"', s):
                            self.assertTrue(
                                is_valid_poe_mod_name(mod_tok),
                                f"Invalid HasExplicitMod token in {fmeta['filename']}: {mod_tok}",
                            )

        # 3. Verify every default tier and category sound exists in 卡卡音效/
        disk_sounds = {p.name for p in (PROJECT_ROOT / "卡卡音效").iterdir() if p.is_file()}
        for t in DEFAULT_PRICE_TIERS:
            sf = t.get("sound_file")
            if sf:
                self.assertIn(sf, disk_sounds, f"Missing default tier sound: {sf}")
        for cat, levels in CATEGORY_DEFAULT_SOUNDS.items():
            for lvl, sf in levels.items():
                self.assertIn(sf, disk_sounds, f"Missing category sound ({cat}/{lvl}): {sf}")

    def test_non_conflicting_category_color_scheme(self) -> None:
        storage = KaKaStorage(PROJECT_ROOT)
        rules = storage.load_default_rules()
        by_title = {r["title"]: r for r in rules}
        tiers_by_id = {t["id"]: t for t in DEFAULT_PRICE_TIERS}

        # 1D Divine Gold (solid burnished gold bg) must be visually distinct from Rare gear (muted dark-gold on black)
        self.assertNotEqual(tiers_by_id["tier_d1"]["background_color"], by_title["开荒稀有装备"]["background_color"])
        self.assertNotEqual(tiers_by_id["tier_d1"]["text_color"], by_title["开荒稀有装备"]["text_color"])
        self.assertEqual(by_title["开荒稀有装备"]["play_effect"], "")

        # 100D White-Red-Gold must be the ONLY pure white background (no clash with tablets, meta normal gear, or uniques)
        t0_bg = tiers_by_id["tier_d100"]["background_color"]
        for title in ("先驱石板筛选", "白装 · 武器", "卡兰德之触", "巨灵币(83物等)"):
            self.assertNotEqual(by_title[title]["background_color"], t0_bg)

        # 30D Red-Gold must NOT clash with high-iLvl white gear (crisp white background + dark ink text, zero green)
        self.assertNotEqual(tiers_by_id["tier_d30"]["background_color"], by_title["白装 · 武器"]["background_color"])
        self.assertEqual(by_title["白装 · 武器"]["play_effect"], "White")

        # 10D Purple-Gold must NOT clash with exceptional gear (deep plum-magenta / Pink)
        self.assertNotEqual(tiers_by_id["tier_d10"]["background_color"], by_title["卓越品质装备"]["background_color"])
        self.assertEqual(by_title["卓越品质装备"]["play_effect"], "Pink")

        # 1C Bright-Blue must NOT clash with Magic gear or Identified gear
        self.assertNotEqual(tiers_by_id["tier_c1"]["background_color"], by_title["魔法装备(40级以上)"]["background_color"])
        self.assertNotEqual(tiers_by_id["tier_c1"]["background_color"], by_title["已鉴定武器(稀有)"]["background_color"])

        # Dynamic market currencies (Divine Orb, Chaos Orb, Orb of Chance, Exalted Orb) must appear ONCE (no duplicate Layer 4 override!)
        cfg = storage.load_config()
        snap = storage.load_price_cache()
        if snap:
            speed_stage = next(s for s in cfg["stages"] if s["id"] == "speed")
            txt, _ = build_stage_filter_text(speed_stage, cfg, snap)
            blocks = [b for b in txt.split("\n\n") if b.strip().startswith(("Show", "Hide"))]
            for eng in ("Divine Orb", "Chaos Orb", "Orb of Chance", "Exalted Orb"):
                hits = [b for b in blocks if f'"{eng}"' in b]
                self.assertEqual(len(hits), 1, f"{eng} should only be styled once (by Price Tiers), got {len(hits)}")

        # apply_kaka_color_scheme must be 100% idempotent
        import copy
        from core.color_scheme import apply_kaka_color_scheme
        once = apply_kaka_color_scheme(copy.deepcopy(rules))
        twice = apply_kaka_color_scheme(copy.deepcopy(once))
        self.assertEqual(once, twice)

    def test_item_class_inference_no_discovery_and_filter_watermark(self) -> None:
        from core.models import infer_poe2_item_class
        from core.service import KaKaFilterService

        # 1. Verify accurate POE2 Class inference
        self.assertEqual(infer_poe2_item_class("Azmeri Reliquary Key", "地图碎片"), "Vault Keys")
        self.assertEqual(infer_poe2_item_class("Bat Idol", "雕像"), "Augment")
        self.assertEqual(infer_poe2_item_class("Jiquani's Soul Core of Severing", "灵核"), "Augment")
        self.assertEqual(infer_poe2_item_class("Perfect Charging Rune", "符文"), "Augment")
        self.assertEqual(infer_poe2_item_class("Omen of Light", "预兆"), "Omen")
        self.assertEqual(infer_poe2_item_class("Uncut Spirit Gem (Level 8)", "技能宝石"), "Uncut Spirit Gems")
        self.assertEqual(infer_poe2_item_class("Bloodbound Essence", "精华"), "Stackable Currency")
        self.assertEqual(infer_poe2_item_class("Abyss Tablet", "先驱徽记"), "Tablet")

        # 2. Verify discovery flags/logs are completely removed & all items route cleanly into unified Price Tiers with KaKa watermark
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = pathlib.Path(tmp)
            legacy_disc = tmp_root / "data" / "discovery_log.json"
            legacy_disc.parent.mkdir(parents=True, exist_ok=True)
            legacy_disc.write_text('{"known_items": {}}', encoding="utf-8")
            svc = KaKaFilterService(tmp_root, bundle_root=PROJECT_ROOT)
            self.assertFalse(legacy_disc.exists(), "Legacy discovery_log.json should be auto-cleaned")

            new_payload = [
                *SAMPLE_API_PAYLOAD,
                {
                    "category_label": "雕像",
                    "items": [
                        {
                            "item_name": "新赛季雕像",
                            "engname": "Brand New Season Idol",
                            "currency_unit": "d",
                            "latest_buy1": 20,
                            "latest_sell1": 20,
                            "error": False,
                        }
                    ],
                },
            ]
            cur_snap = sanitize_summary_payload(new_payload)
            cur_snap["discovery"] = {"new_market_count": 1}
            cur_snap["items"][-1]["is_new"] = True
            cur_snap["items"][-1]["is_template_new"] = True
            cur_snap = svc._annotate_item_classes(cur_snap)
            self.assertNotIn("discovery", cur_snap)
            bat = next(it for it in cur_snap["items"] if it["engname"] == "Brand New Season Idol")
            self.assertNotIn("is_new", bat)
            self.assertNotIn("is_template_new", bat)
            self.assertEqual(bat["inferred_class"], "Augment")

            cfg = KaKaStorage(PROJECT_ROOT).build_default_config()
            speed_stage = next(s for s in cfg["stages"] if s["id"] == "speed")
            txt, _ = build_stage_filter_text(speed_stage, cfg, cur_snap)
            # Zero retired "新增物品独立规则" blocks; unified under 动态市场物价分级!
            self.assertNotIn("新增物品独立规则", txt)
            self.assertNotIn("[本次新增", txt)
            self.assertNotIn("[新收录", txt)
            self.assertIn('BaseType == "Brand New Season Idol"', txt)
            # Anti-infringement KaKa Filter watermark present in header and footer
            self.assertIn("[KaKaFilter::Official]", txt)
            self.assertIn("[KaKaFilter::End]", txt)
            self.assertIn("Copyright (c) 2026 卡卡过滤 (KaKa Filter)", txt)
            self.assertIn("严禁商业使用", txt)

    def test_endgame_tier_low_edits_and_tiered_gear_ordering(self) -> None:
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)

        # Edit tier_low (<1E) background to a custom bright red to verify <0.5E items in Endgame use it
        for t in cfg["price_tiers"]:
            if t["id"] == "tier_low":
                t["background_color"] = "224 18 32 215"
                t["text_color"] = "112 236 138"

        endgame_stage = next(s for s in cfg["stages"] if s["id"] == "endgame")
        txt, _ = build_stage_filter_text(endgame_stage, cfg, snap)

        # Orb of Augmentation (~0.05E < 0.5E endgame cutoff, hide_below_min=False) MUST receive edited tier_low color!
        aug_blocks = [b for b in txt.split("\n\n") if '"Orb of Augmentation"' in b]
        self.assertEqual(len(aug_blocks), 1)
        self.assertIn("SetBackgroundColor 224 18 32 215", aug_blocks[0])
        self.assertIn("SetTextColor 112 236 138", aug_blocks[0])

        # Tiered rare/magic rules MUST precede catch-all 开荒稀有装备 / Hide # 魔法装备(40级以上)!
        pos_tier_rare = txt.find("Show # 军用武器 · 其余底材")
        pos_rare = txt.find("Show # 开荒稀有装备")
        pos_tier_magic = txt.find("Show # 魔法 · 高阶级通用蓝装")
        pos_magic = txt.find("Hide # 魔法装备(40级以上)")
        self.assertGreater(pos_tier_rare, 0)
        self.assertGreater(pos_rare, pos_tier_rare, "军用武器 T2 was shadowed by 开荒稀有装备!")
        self.assertGreater(pos_tier_magic, 0)
        self.assertGreater(pos_magic, pos_tier_magic, "魔法 · 高阶级通用蓝装 was shadowed by Hide # 魔法装备(40级以上)!")

    def test_frozen_bundle_root_fallback_and_direct_poe2_dir(self) -> None:
        # Simulate a standalone single-file EXE dropped into an empty folder inside "Path of Exile 2"
        with tempfile.TemporaryDirectory() as tmp:
            poe2_dir = pathlib.Path(tmp) / "Path of Exile 2"
            poe2_dir.mkdir(parents=True, exist_ok=True)
            storage = KaKaStorage(poe2_dir, bundle_root=PROJECT_ROOT)
            self.assertEqual(
                storage.resolve_output_dir("auto"),
                (poe2_dir / "WeGameFilters" / "卡卡过滤").resolve(),
            )
            self.assertGreater(len(storage.list_sound_files()), 100)
            self.assertGreater(len(storage.load_default_rules()), 50)

            server = create_server(poe2_dir, host="127.0.0.1", port=0, bundle_root=PROJECT_ROOT)
            port = server.server_address[1]
            t = threading.Thread(target=server.serve_forever, daemon=True)
            t.start()
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            try:
                with opener.open(f"http://127.0.0.1:{port}/", timeout=5) as r:
                    self.assertEqual(r.status, 200)
                    self.assertIn("卡卡过滤", r.read().decode("utf-8"))
                with opener.open(f"http://127.0.0.1:{port}/api/state", timeout=5) as r:
                    self.assertEqual(r.status, 200)
                    st = json.loads(r.read().decode("utf-8"))
                    self.assertGreater(len(st["sound_files"]), 100)
            finally:
                server.shutdown()
                server.server_close()

    def test_tab_close_auto_shutdown_and_refresh_survival(self) -> None:
        server = create_server(PROJECT_ROOT, host="127.0.0.1", port=0, idle_timeout_seconds=60.0)
        server.client_tracker.leave_grace_seconds = 0.4
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

        def post(path: str, payload: dict) -> dict:
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}{path}",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with opener.open(req, timeout=3) as r:
                return json.loads(r.read().decode("utf-8"))

        try:
            # 1. Tab A connects, then refreshes (leaves & Tab B connects within grace window) -> MUST stay alive
            self.assertEqual(post("/api/client-heartbeat", {"client_id": "tab_a"})["active_clients"], 1)
            self.assertEqual(post("/api/client-leave", {"client_id": "tab_a"})["active_clients"], 0)
            time.sleep(0.1)
            self.assertEqual(post("/api/client-heartbeat", {"client_id": "tab_b"})["active_clients"], 1)
            time.sleep(0.6)
            self.assertTrue(t.is_alive(), "Server should survive a page refresh (F5)!")

            # 2. Tab B closes with no replacement -> MUST auto-shutdown cleanly after grace period
            self.assertEqual(post("/api/client-leave", {"client_id": "tab_b"})["active_clients"], 0)
            t.join(timeout=3.0)
            self.assertFalse(t.is_alive(), "Server did not auto-shutdown after all tabs closed!")
            self.assertTrue(server.client_tracker.closed_all)
        finally:
            if t.is_alive():
                server.shutdown()
            server.server_close()

    def test_strict_rule_priority_no_conflicts_and_pure_price_only_mode(self) -> None:
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)

        # 1. Switch a market rule (Orb of Chance) to stage_default with custom color -> MUST override dynamic pricing without conflict
        cfg["rules"].insert(
            0,
            {
                "id": "rule_custom_stage_chance",
                "order": 0,
                "section": "测试",
                "title": "按阶段控制的机会石",
                "action": "Show",
                "price_mode": "stage_default",
                "is_market_linked": True,
                "classes": ["Currency"],
                "base_types": ["Orb of Chance"],
                "base_type_exact": True,
                "extra_conditions": [],
                "stage_actions": {"campaign": "Show", "endgame": "Show", "speed": "Hide", "mf": "Hide", "price_only": "Show"},
                "stage_conditions": {},
                "text_color": "11 22 33",
                "border_color": "44 55 66",
                "background_color": "77 88 99 240",
                "font_size": 40,
            },
        )
        # 2. Empty custom rule MUST be safely ignored (never emit blank Show catching all items)
        cfg["rules"].insert(
            0,
            {
                "id": "rule_custom_empty_bug",
                "order": 0,
                "section": "自定义规则",
                "title": "未填写条件的空规则",
                "action": "Show",
                "price_mode": "fixed_show",
                "classes": [],
                "base_types": [],
                "extra_conditions": [],
                "text_color": "255 255 255",
            },
        )
        # 3. Single-item lock (Priority 1A) on Divine Orb MUST beat fixed_hide rule (Priority 1B) on Divine Orb;
        #    while user-created custom fixed_show rule on Orb of Chance (Priority 1B) MUST beat built-in stage_select (Priority 1C)!
        cfg["item_overrides"]["Divine Orb"] = {"mode": "fixed_show", "tier_id": "tier_100d"}
        cfg["rules"].insert(
            0,
            {
                "id": "rule_custom_divine_conflict",
                "order": 0,
                "section": "自定义规则",
                "title": "与单品锁定冲突的神圣规则",
                "action": "Hide",
                "price_mode": "fixed_hide",
                "classes": [],
                "base_types": ["Divine Orb"],
                "extra_conditions": [],
            },
        )

        endgame = next(s for s in cfg["stages"] if s["id"] == "endgame")
        txt_end, _ = build_stage_filter_text(endgame, cfg, snap)
        self.assertNotIn("未填写条件的空规则", txt_end)
        self.assertNotIn("与单品锁定冲突的神圣规则", txt_end)
        self.assertEqual(txt_end.count('"Orb of Chance"'), 1, "Orb of Chance should appear only once with zero conflict!")
        self.assertIn("SetTextColor 11 22 33", txt_end)

        # 4. MF stage ([5].打宝) hides cheap currencies below its 1C cutoff while KEEPING high-value uniques (e.g. Heavy Belt) & Quest Items!
        mf_stage = next(s for s in cfg["stages"] if s["id"] == "mf")
        mf_stage["min_price"] = 1.0
        mf_stage["min_price_unit"] = "c"
        mf_stage["hide_below_min"] = True
        txt_mf, _ = build_stage_filter_text(mf_stage, cfg, snap)
        self.assertIn("Quest Items", txt_mf)
        self.assertIn("Heavy Belt", txt_mf)
        # Chaos Orb (~34.3E = 1C >= 1C) MUST Show; Orb of Augmentation (~0.05E < 1C) MUST Hide
        chaos_blk = next(b for b in txt_mf.split("\n\n") if '"Chaos Orb"' in b)
        aug_blk = next(b for b in txt_mf.split("\n\n") if '"Orb of Augmentation"' in b)
        self.assertTrue(chaos_blk.startswith("Show"))
        self.assertTrue(aug_blk.startswith("Hide"))

    def test_full_equipment_catalog_and_custom_dueling_wand_multi_rarity_rule(self) -> None:
        storage = KaKaStorage(PROJECT_ROOT)
        cat = storage.load_base_items_catalog()
        self.assertGreater(len(cat.get("items", [])), 2000)
        self.assertGreater(len(cat.get("classes", [])), 30)
        dueling = next((x for x in cat["items"] if x["en"] == "Dueling Wand"), None)
        self.assertIsNotNone(dueling)
        self.assertEqual(dueling["zh"], "决斗法杖")
        self.assertEqual(dueling["cls"], "Wands")

        # Single custom rule for Dueling Wand >= ilvl 82 with Normal/Magic/Rare in ALL stages (including price_only)
        cfg = storage.build_default_config()
        cfg["rules"].insert(
            0,
            {
                "id": "rule_custom_dueling_wand_82",
                "order": 0,
                "section": "自定义规则",
                "title": "决斗法杖 · 普通/魔法/稀有 · Lv82+",
                "action": "Show",
                "price_mode": "fixed_show",
                "is_market_linked": False,
                "classes": [],
                "base_types": ["Dueling Wand"],
                "base_type_exact": True,
                "rarities": ["Normal", "Magic", "Rare"],
                "extra_conditions": ["Rarity <= Rare", "ItemLevel >= 82"],
                "stage_actions": {"campaign": "Show", "endgame": "Show", "speed": "Show", "mf": "Show", "price_only": "Show"},
                "stage_conditions": {},
                "text_color": "20 12 0",
                "border_color": "255 255 255",
                "background_color": "242 184 24 250",
                "font_size": 42,
            },
        )
        # Also test a middle-subset (Magic + Rare) which stays 1 UI rule and cleanly expands to 2 official POE2 blocks
        cfg["rules"].insert(
            1,
            {
                "id": "rule_custom_magic_rare_bow",
                "order": 1,
                "section": "自定义规则",
                "title": "狂热之弓 · 魔法/稀有",
                "action": "Show",
                "price_mode": "fixed_show",
                "is_market_linked": False,
                "classes": [],
                "base_types": ["Fanatic Bow"],
                "base_type_exact": True,
                "rarities": ["Magic", "Rare"],
                "extra_conditions": ["ItemLevel >= 81"],
                "stage_actions": {"campaign": "Show", "endgame": "Show", "speed": "Show", "mf": "Show", "price_only": "Show"},
                "stage_conditions": {},
                "text_color": "255 255 255",
                "font_size": 40,
            },
        )
        snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)
        for st in cfg["stages"]:
            txt, _ = build_stage_filter_text(st, cfg, snap)
            self.assertIn('BaseType == "Dueling Wand"', txt, f"Missing Dueling Wand in {st['id']}")
            # Normal+Magic+Rare emits 1 single official POE2 block using Rarity <= Rare!
            self.assertEqual(txt.count("决斗法杖 · 普通/魔法/稀有 · Lv82+"), 1)
            self.assertIn("Rarity <= Rare", txt, f"Expected official Rarity <= Rare in {st['id']}")
            self.assertIn("ItemLevel >= 82", txt, f"Missing ItemLevel >= 82 in {st['id']}")
            # Magic+Rare emits 2 clean official blocks (Rarity == Magic and Rarity == Rare)
            self.assertEqual(txt.count("狂热之弓 · 魔法/稀有"), 2)
            self.assertIn("Rarity == Magic", txt)
            self.assertIn("Rarity == Rare", txt)
            # Must precede generic Hide # 魔法装备 in endgame/late/speed/mf
            if "Hide # 魔法装备" in txt:
                self.assertLess(txt.find('BaseType == "Dueling Wand"'), txt.find("Hide # 魔法装备"))

    def test_late_stage_defaults_and_legacy_config_migration(self) -> None:
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)

        late_stage = next(s for s in cfg["stages"] if s["id"] == "late")
        self.assertEqual(late_stage["order"], 3)
        self.assertEqual(late_stage["filename"], "卡卡过滤[3].后期.filter")

        txt, _ = build_stage_filter_text(late_stage, cfg, snap)
        self.assertNotIn("剑心", txt)
        blocks = txt.split("\n\n")

        def find_block(header: str) -> str:
            hit = next((b for b in blocks if b.startswith(header)), "")
            self.assertTrue(hit, f"Missing block starting with {header!r}")
            return hit

        # Verify key progression differences from Endgame -> Late
        self.assertIn("ItemLevel >= 78", find_block("Show # 白装 · 武器"))
        self.assertIn("UnidentifiedItemTier >= 4", find_block("Show # 军用武器 · 其余底材"))
        self.assertTrue(find_block("Hide # 品质装备(普通·换品质材料)").startswith("Hide"))
        self.assertIn("Quality >= 15", find_block("Show # 品质药剂"))
        self.assertIn("Quality >= 10", find_block("Show # 品质咒符"))
        self.assertTrue(find_block("Hide # 带孔装备(拆巧匠石碎片)").startswith("Hide"))
        self.assertTrue(find_block("Hide # 开荒稀有装备").startswith("Hide"))
        self.assertTrue(find_block("Hide # 开荒首饰(稀有)").startswith("Hide"))
        self.assertTrue(find_block("Hide # 终极生命/魔力药剂(普通)").startswith("Hide"))
        # Orb of Augmentation remains Show in Late (only hidden starting in Speed)
        aug_blk = next(b for b in blocks if '"Orb of Augmentation"' in b)
        self.assertTrue(aug_blk.startswith("Show"))
        # Shards (Transmutation/Regal/Artificer) Show in Campaign (10000) and Hide from Endgame+;
        # Lesser Jeweller's Orb Shows in Campaign & Endgame and Hides in Late+ (11000)
        for shard_bt in ("Transmutation Shard", "Regal Shard", "Artificer's Shard"):
            sh_ov = cfg["item_overrides"].get(shard_bt) or {}
            self.assertEqual(sh_ov.get("mode"), "stage_select")
            self.assertTrue(sh_ov["stages"]["campaign"])
            self.assertFalse(sh_ov["stages"]["endgame"])
            self.assertFalse(sh_ov["stages"]["late"])
        lh_ov = cfg["item_overrides"].get("Lesser Jeweller's Orb") or {}
        self.assertEqual(lh_ov.get("mode"), "stage_select")
        self.assertTrue(lh_ov["stages"]["campaign"])
        self.assertTrue(lh_ov["stages"]["endgame"])
        self.assertFalse(lh_ov["stages"]["late"])
        # Pure market Crests follow live stage cutoffs (auto) so Medved (0.25E < 0.5E) hides live in Late
        self.assertNotIn("Medved's Crest of the Circle", cfg["item_overrides"])
        # Duplicate-titled 卓越三孔装备(单手/防具) keeps Sockets 3 without Corrupted False across all stages
        sock3_onehand = next(r for r in cfg["rules"] if r["title"] == "卓越三孔装备(单手/防具)")
        self.assertEqual(sock3_onehand["extra_conditions"], ["Rarity <= Rare", "Sockets >= 3"])
        self.assertNotIn("Corrupted False", str(sock3_onehand.get("stage_conditions") or {}))

        # Verify legacy 5-stage config.json migrates cleanly to 6 stages without losing user edits
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = pathlib.Path(tmp)
            legacy_storage = KaKaStorage(tmp_root, bundle_root=PROJECT_ROOT)
            legacy_cfg = {
                "version": 2,
                "language": "zh",
                "output_dir": "auto",
                "stages": [
                    {"id": "campaign", "order": 1, "name_zh": "剧情", "name_en": "Campaign", "filename": "卡卡过滤[1].剧情.filter", "enabled": True, "min_price": 0.0, "min_price_unit": "e", "hide_below_min": False},
                    {"id": "endgame", "order": 2, "name_zh": "异界", "name_en": "Endgame", "filename": "卡卡过滤[2].异界.filter", "enabled": True, "min_price": 0.5, "min_price_unit": "e", "hide_below_min": False},
                    {"id": "speed", "order": 3, "name_zh": "速刷", "name_en": "Speed Farm", "filename": "卡卡过滤[3].速刷.filter", "enabled": True, "min_price": 2.0, "min_price_unit": "e", "hide_below_min": True},
                    {"id": "mf", "order": 4, "name_zh": "打宝", "name_en": "Magic Find", "filename": "卡卡过滤[4].打宝.filter", "enabled": True, "min_price": 5.0, "min_price_unit": "e", "hide_below_min": True},
                    {"id": "price_only", "order": 5, "name_zh": "仅价格", "name_en": "Price Only", "filename": "卡卡过滤[5].仅价格.filter", "enabled": True, "min_price": 1.0, "min_price_unit": "c", "hide_below_min": True},
                ],
                "rules": [
                    {
                        "id": "rule_custom_keep",
                        "order": 1,
                        "section": "自定义规则",
                        "title": "用户自定义法杖",
                        "action": "Show",
                        "price_mode": "stage_default",
                        "classes": ["Wands"],
                        "base_types": ["Dueling Wand"],
                        "extra_conditions": ["ItemLevel >= 82"],
                        "stage_actions": {"campaign": "Show", "endgame": "Show", "speed": "Hide", "mf": "Hide", "price_only": "Hide"},
                        "stage_conditions": {},
                    },
                    {
                        "id": "rule_tpl_rare",
                        "order": 2,
                        "section": "开荒装备",
                        "title": "稀有装备",
                        "action": "Show",
                        "price_mode": "stage_default",
                        "classes": ["Helmets"],
                        "base_types": [],
                        "extra_conditions": ["Rarity Rare"],
                        "stage_actions": {"campaign": "Show", "endgame": "Show", "speed": "Hide", "mf": "Hide", "price_only": "Hide"},
                        "stage_conditions": {},
                    },
                ],
            }
            legacy_storage.save_config(legacy_cfg)
            migrated = legacy_storage.load_config()
            self.assertEqual([s["id"] for s in migrated["stages"]], ["campaign", "endgame", "late", "speed", "mf", "price_only"])
            self.assertEqual([s["filename"] for s in migrated["stages"]], [
                "卡卡过滤[1].剧情.filter",
                "卡卡过滤[2].异界.filter",
                "卡卡过滤[3].后期.filter",
                "卡卡过滤[4].速刷.filter",
                "卡卡过滤[5].打宝.filter",
                "卡卡过滤[6].纯价格.filter",
            ])
            # User's custom min_price on speed (2.0 E) preserved, and v21 strict_price_currency stage added cleanly!
            sp = next(s for s in migrated["stages"] if s["id"] == "speed")
            self.assertEqual(sp["min_price"], 2.0)
            po = next(s for s in migrated["stages"] if s["id"] == "price_only")
            self.assertTrue(po["strict_price_currency"])
            # Custom rule inherits endgame action ("Show"); upgraded template rule "开荒稀有装备" gets late default ("Hide")!
            r_custom = next(r for r in migrated["rules"] if r["id"] == "rule_custom_keep")
            r_rare = next(r for r in migrated["rules"] if r["id"] == "rule_0218")
            self.assertEqual(r_custom["stage_actions"]["late"], "Show")
            self.assertEqual(r_rare["stage_actions"]["late"], "Hide")
            self.assertEqual(r_custom["stage_actions"]["price_only"], "Hide")
            self.assertEqual(r_rare["stage_actions"]["price_only"], "Hide")

    def test_catalog_sync_four_source_cross_validation_and_alignment(self) -> None:
        from unittest import mock
        from core.catalog_sync import align_trade2_ordered_lists, sync_base_items_catalog

        # 1. Verify monotonic alignment skips extra EN-only entries cleanly without shifting CN names
        en_wpns = ["Withered Wand", "Unreleased Test Wand", "Dueling Wand"]
        cn_wpns = ["凋零法杖", "决斗法杖"]
        en_to_tw = {
            "Withered Wand": "凋零法杖",
            "Unreleased Test Wand": "未發布測試法杖",
            "Dueling Wand": "單挑法杖",
        }
        aligned = align_trade2_ordered_lists(en_wpns, cn_wpns, en_to_tw)
        self.assertEqual(aligned["Withered Wand"], "凋零法杖")
        self.assertEqual(aligned["Dueling Wand"], "决斗法杖")
        self.assertNotIn("Unreleased Test Wand", aligned)

        # 2. Verify 4-source cross-validation: RePoE2 (MIT) + Official CN/EN Trade2 + Market Cache
        fake_repoe_en = {
            "Metadata/Items/Amulets/Amulet1": {
                "name": "Enriched Bloodstone Amulet",
                "item_class": "Amulet",
                "drop_level": 65,
                "release_state": "released",
            },
            "Metadata/Items/Currency/Div": {
                "name": "Divine Orb",
                "item_class": "StackableCurrency",
                "drop_level": 1,
                "release_state": "released",
            },
        }
        fake_repoe_tw = {
            "Metadata/Items/Amulets/Amulet1": {"name": "濃郁血石護身符"},
            "Metadata/Items/Currency/Div": {"name": "神聖石"},
        }
        fake_repoe_cls = {
            "Amulet": {"name": "Amulets"},
            "StackableCurrency": {"name": "Stackable Currency"},
        }
        fake_en_trade2 = [
            {
                "id": "accessory",
                "entries": [
                    {"type": "Enriched Bloodstone Amulet"},
                    {"type": "Brand New Season Amulet"},
                ],
            }
        ]
        fake_cn_trade2 = [
            {
                "id": "accessory",
                "entries": [
                    {"type": "凝血血岩项链"},
                    {"type": "全新赛季项链"},
                ],
            }
        ]
        fake_price_snap = {"items": [{"engname": "Divine Orb", "item_name": "神圣石"}]}

        def fake_repoe_fetch(rel_path: str):
            if rel_path == "base_items.min.json":
                return fake_repoe_en
            if rel_path == "item_classes.min.json":
                return fake_repoe_cls
            return fake_repoe_tw

        with mock.patch("core.catalog_sync._fetch_repoe2_json", side_effect=fake_repoe_fetch), mock.patch(
            "core.catalog_sync._fetch_trade2_items",
            side_effect=lambda url: fake_cn_trade2 if "qq.com" in url else fake_en_trade2,
        ):
            res = sync_base_items_catalog(existing_catalog={"items": []}, price_snapshot=fake_price_snap)
            items_by_en = {x["en"]: x for x in res["catalog"]["items"]}
            self.assertEqual(items_by_en["Enriched Bloodstone Amulet"]["zh"], "凝血血岩项链")
            self.assertEqual(items_by_en["Enriched Bloodstone Amulet"]["lvl"], 65)
            # Brand-new item only in Official Trade2 API (not yet in RePoE2) is automatically added!
            self.assertIn("Brand New Season Amulet", items_by_en)
            self.assertEqual(items_by_en["Brand New Season Amulet"]["zh"], "全新赛季项链")
            self.assertEqual(items_by_en["Brand New Season Amulet"]["cls"], "Amulets")
            # 4th source (market cache) calibrates Divine Orb
            self.assertEqual(items_by_en["Divine Orb"]["zh"], "神圣石")
            self.assertEqual(res["summary"]["validation"]["trade2_extra_added"], 1)
            self.assertEqual(len(res["summary"]["sources_used"]), 4)
            # Confirm zero CC BY-NC-SA poe2db strings in generated catalog
            self.assertNotIn("poe2db", json.dumps(res["catalog"], ensure_ascii=False).lower())


        # Verify bundled 4-source CN catalog includes latest gems & uniques, and excludes Quest/deprecated/TW!
        storage = KaKaStorage(PROJECT_ROOT)
        live_cat = storage.load_base_items_catalog()
        live_items = live_cat.get("items") or []
        live_classes = live_cat.get("classes") or []
        live_by_zh = {x["zh"]: x for x in live_items}
        live_uniques = {u["u_zh"]: u for u in live_cat.get("uniques") or []}
        self.assertEqual(live_by_zh["余毒"]["en"], "Toxic Residue")
        self.assertEqual(live_by_zh["碎片横飞"]["en"], "Scattered Fragments")
        self.assertEqual(live_by_zh["凝血血岩项链"]["en"], "Enriched Bloodstone Amulet")
        self.assertEqual(live_uniques["塑金者"]["en"], "Construct Hammer")
        self.assertEqual(live_uniques["塑金者"]["u_en"], "Goldshaper")
        self.assertEqual(live_uniques["扎拉迪之怒"]["en"], "Condemned Talisman")
        self.assertIn("破门者", live_uniques)
        self.assertNotIn("poe2db", json.dumps(live_cat, ensure_ascii=False).lower())
        # Zero Quest Items, zero *_OLD deprecated classes, zero international TW fields!
        self.assertFalse(any(c["en"] == "Quest Items" or "_OLD" in c["en"] for c in live_classes))
        self.assertFalse(any("tw" in x for x in live_items))
        self.assertNotIn("Elder's Orb", {x["en"] for x in live_items})

        # Stale external v3 poe2_base_items.json must NOT shadow newer bundled catalog!
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = pathlib.Path(tmp)
            st = KaKaStorage(tmp_root, bundle_root=PROJECT_ROOT)
            st.save_base_items_catalog({"version": 3, "updated_at": "2026-12-25 18:09:47", "classes": [], "items": []})
            loaded = st.load_base_items_catalog()
            self.assertGreaterEqual(int(loaded.get("version") or 0), 6)
            self.assertGreater(len(loaded.get("uniques") or []), 500)

    def test_sound_sync_replace_toggle_and_missing_autofill(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            src_sfx = root / "src_sfx"
            out_dir = root / "out"
            src_sfx.mkdir(parents=True, exist_ok=True)
            out_dir.mkdir(parents=True, exist_ok=True)

            (src_sfx / "神圣石.mp3").write_bytes(b"BUNDLED_DIVINE_AUDIO_V1")
            (src_sfx / "混沌石.mp3").write_bytes(b"BUNDLED_CHAOS_AUDIO_V1")

            # Pre-populate one customized sound file in target dir; leave 混沌石.mp3 missing
            target_sfx = out_dir / "卡卡音效"
            target_sfx.mkdir(parents=True, exist_ok=True)
            (target_sfx / "神圣石.mp3").write_bytes(b"USER_CUSTOM_DIVINE_VOICE_OVERRIDE")

            # 1. replace_existing=False: preserves user's custom 神圣石.mp3 AND auto-fills missing 混沌石.mp3
            res_keep = sync_sound_directory(src_sfx, out_dir, replace_existing=False)
            self.assertFalse(res_keep["replace_existing"])
            self.assertEqual(res_keep["added"], 1)
            self.assertEqual(res_keep["replaced"], 0)
            self.assertEqual(res_keep["kept"], 1)
            self.assertEqual((target_sfx / "神圣石.mp3").read_bytes(), b"USER_CUSTOM_DIVINE_VOICE_OVERRIDE")
            self.assertEqual((target_sfx / "混沌石.mp3").read_bytes(), b"BUNDLED_CHAOS_AUDIO_V1")

            # 2. replace_existing=True: overwrites customized 神圣石.mp3 with bundled version, keeps identical 混沌石.mp3
            res_rep = sync_sound_directory(src_sfx, out_dir, replace_existing=True)
            self.assertTrue(res_rep["replace_existing"])
            self.assertEqual(res_rep["added"], 0)
            self.assertEqual(res_rep["replaced"], 1)
            self.assertEqual(res_rep["kept"], 1)
            self.assertEqual((target_sfx / "神圣石.mp3").read_bytes(), b"BUNDLED_DIVINE_AUDIO_V1")

            # 3. Verify default config includes replace_sounds_on_update=False
            storage = KaKaStorage(PROJECT_ROOT)
            cfg = storage.build_default_config()
            self.assertIn("replace_sounds_on_update", cfg)
            self.assertFalse(cfg["replace_sounds_on_update"])

    def test_custom_rule_minimap_icon_emission(self) -> None:
        snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        cfg["rules"] = [
            {
                "id": "rule_custom_icon_on",
                "order": 1,
                "section": "自定义规则",
                "title": "自定义星标测试",
                "action": "Show",
                "price_mode": "fixed_show",
                "is_market_linked": False,
                "classes": ["Wands"],
                "base_types": ["Dueling Wand"],
                "base_type_exact": True,
                "extra_conditions": ["ItemLevel >= 82"],
                "stage_actions": {
                    "campaign": "Show",
                    "endgame": "Show",
                    "late": "Show",
                    "speed": "Show",
                    "mf": "Show",
                    "price_only": "Show",
                },
                "text_color": "255 255 255",
                "border_color": "155 255 250",
                "background_color": "0 148 188 255",
                "font_size": 44,
                "minimap_size": "0",
                "minimap_color": "Cyan",
                "minimap_shape": "Hexagon",
                "play_effect": "Cyan",
                "sound_file": "",
                "sound_volume": 0,
                "disable_drop_sound": False,
            },
            {
                "id": "rule_custom_icon_off",
                "order": 2,
                "section": "自定义规则",
                "title": "无小地图图标测试",
                "action": "Show",
                "price_mode": "fixed_show",
                "is_market_linked": False,
                "classes": ["Amulets"],
                "base_types": ["Enriched Bloodstone Amulet"],
                "base_type_exact": True,
                "extra_conditions": [],
                "stage_actions": {
                    "campaign": "Show",
                    "endgame": "Show",
                    "late": "Show",
                    "speed": "Show",
                    "mf": "Show",
                    "price_only": "Show",
                },
                "text_color": "255 255 255",
                "border_color": "255 255 255",
                "background_color": "24 28 34 220",
                "font_size": 38,
                "minimap_size": "",
                "minimap_color": "",
                "minimap_shape": "",
                "play_effect": "",
                "sound_file": "",
                "sound_volume": 0,
                "disable_drop_sound": False,
            },
        ]
        endgame = next(s for s in cfg["stages"] if s["id"] == "endgame")
        text, _stats = build_stage_filter_text(endgame, cfg, snap)
        self.assertIn("MinimapIcon 0 Cyan Hexagon", text)
        # Ensure second block does not emit any MinimapIcon line
        blocks = [b for b in text.split("\n\n") if "无小地图图标测试" in b]
        self.assertEqual(len(blocks), 1)
        self.assertNotIn("MinimapIcon", blocks[0])

    def test_single_rule_reset_preserves_other_rules(self) -> None:
        from core.service import KaKaFilterService

        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = pathlib.Path(tmp)
            service = KaKaFilterService(tmp_root, bundle_root=PROJECT_ROOT)
            cfg = service.storage.load_config()
            rules = cfg["rules"]
            self.assertGreaterEqual(len(rules), 3)

            r0_id = rules[0]["id"]
            r0_orig_title = rules[0]["title"]
            r0_orig_color = rules[0].get("text_color")
            r1_id = rules[1]["id"]

            # Modify BOTH rule 0 and rule 1, and append a custom rule
            rules[0]["title"] = "已被我改乱的规则A"
            rules[0]["text_color"] = "1 2 3"
            rules[0]["condition_rows"] = [{"logic": "AND", "type": "ItemLevel", "op": ">=", "value": 99}]
            rules[1]["title"] = "我不希望被重置的规则B"
            rules[1]["text_color"] = "9 8 7"
            rules.append(
                {
                    "id": "rule_custom_keep_me",
                    "order": len(rules) + 1,
                    "section": "自定义规则",
                    "title": "我的自定义规则",
                    "action": "Show",
                    "price_mode": "fixed_hide",
                    "classes": [],
                    "base_types": ["Dueling Wand"],
                    "base_type_exact": True,
                    "extra_conditions": ["ItemLevel >= 82"],
                    "condition_rows": [
                        {"logic": "AND", "type": "BaseType", "values": ["Dueling Wand"], "exact": True},
                        {"logic": "AND", "type": "ItemLevel", "op": ">=", "value": 82},
                    ],
                    "text_color": "11 22 33",
                    "font_size": 30,
                }
            )
            service.save_config(cfg)

            # Reset ONLY rule 0
            res = service.reset_rule_by_id(r0_id)
            self.assertEqual(res["restored_from"], "template")
            reloaded = service.storage.load_config()
            by_id = {r["id"]: r for r in reloaded["rules"]}

            # Rule 0 restored cleanly to default template
            self.assertEqual(by_id[r0_id]["title"], r0_orig_title)
            self.assertEqual(by_id[r0_id].get("text_color"), r0_orig_color)
            self.assertNotIn("condition_rows", by_id[r0_id])
            # Rule 1 and custom rule remain 100% untouched!
            self.assertEqual(by_id[r1_id]["title"], "我不希望被重置的规则B")
            self.assertEqual(by_id[r1_id]["text_color"], "9 8 7")
            self.assertEqual(by_id["rule_custom_keep_me"]["text_color"], "11 22 33")

            # Resetting a custom rule resets style/mode while keeping title & condition_rows intact
            res_c = service.reset_rule_by_id("rule_custom_keep_me")
            self.assertEqual(res_c["restored_from"], "custom_defaults")
            reloaded2 = service.storage.load_config()
            by_id2 = {r["id"]: r for r in reloaded2["rules"]}
            self.assertEqual(by_id2["rule_custom_keep_me"]["title"], "我的自定义规则")
            self.assertEqual(by_id2["rule_custom_keep_me"]["price_mode"], "fixed_show")
            self.assertEqual(len(by_id2["rule_custom_keep_me"]["condition_rows"]), 2)
            # Rule 1 is STILL untouched
            self.assertEqual(by_id2[r1_id]["title"], "我不希望被重置的规则B")

    def test_mixed_and_or_condition_rows_compilation(self) -> None:
        rows = [
            {"logic": "AND", "type": "BaseType", "values": ["Dueling Wand"], "exact": True},
            {"logic": "AND", "type": "Rarity", "values": ["Normal", "Rare"]},
            {"logic": "AND", "type": "ItemLevel", "op": ">=", "value": 82},
            {"logic": "AND", "type": "Corrupted", "value": "False"},
            {"logic": "OR", "type": "Class", "values": ["Amulets"]},
            {"logic": "AND", "type": "Quality", "op": ">=", "value": 20},
            {"logic": "AND", "type": "HasExplicitMod", "op": ">=", "count": 2, "mods": '"Flaring" "Tempered"'},
        ]
        branches = compile_condition_rows_to_branches(rows)
        # Branch 1 has non-contiguous Rarity (Normal, Rare) -> 2 POE2 clauses; Branch 2 -> 1 clause => 3 total blocks
        self.assertEqual(len(branches), 3)
        self.assertEqual(branches[0]["base_types"], ["Dueling Wand"])
        self.assertTrue(branches[0]["base_type_exact"])
        self.assertIn("Rarity == Normal", branches[0]["extra_conditions"])
        self.assertIn("ItemLevel >= 82", branches[0]["extra_conditions"])
        self.assertIn("Corrupted False", branches[0]["extra_conditions"])
        self.assertIn("Rarity == Rare", branches[1]["extra_conditions"])
        self.assertEqual(branches[2]["classes"], ["Amulets"])
        self.assertIn("Quality >= 20", branches[2]["extra_conditions"])
        self.assertIn('HasExplicitMod >= 2 "Flaring" "Tempered"', branches[2]["extra_conditions"])

        # Verify end-to-end emission in build_stage_filter_text
        snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        cfg["rules"] = [
            {
                "id": "rule_custom_and_or",
                "order": 1,
                "section": "自定义规则",
                "title": "混合与或测试",
                "action": "Show",
                "price_mode": "fixed_show",
                "is_market_linked": False,
                "classes": [],
                "base_types": ["Dueling Wand"],
                "base_type_exact": True,
                "extra_conditions": [],
                "condition_rows": rows,
                "stage_actions": {
                    "campaign": "Show",
                    "endgame": "Show",
                    "late": "Show",
                    "speed": "Show",
                    "mf": "Show",
                    "price_only": "Show",
                },
                "text_color": "20 12 0",
                "border_color": "255 255 255",
                "background_color": "255 198 18 255",
                "font_size": 44,
                "minimap_size": "0",
                "minimap_color": "Yellow",
                "minimap_shape": "Star",
                "play_effect": "Yellow",
                "sound_file": "",
                "sound_volume": 0,
                "disable_drop_sound": False,
            }
        ]
        endgame = next(s for s in cfg["stages"] if s["id"] == "endgame")
        text, _stats = build_stage_filter_text(endgame, cfg, snap)
        self.assertIn("Show # [固定规则] 混合与或测试 (1/3)", text)
        self.assertIn("Show # [固定规则] 混合与或测试 (2/3)", text)
        self.assertIn("Show # [固定规则] 混合与或测试 (3/3)", text)
        self.assertIn('BaseType == "Dueling Wand"', text)
        self.assertIn('Class "Amulets"', text)
        self.assertIn('HasExplicitMod >= 2 "Flaring" "Tempered"', text)
        self.assertIn("MinimapIcon 0 Yellow Star", text)

    def test_stage_cutoff_is_sole_show_hide_authority(self) -> None:
        """Price tiers control styling/sound ONLY; Stage Cutoffs solely decide Show vs Hide across all 6 stages."""
        snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()

        # Simulate a legacy config where tier_low had action="Hide"
        for tier in cfg["price_tiers"]:
            if tier["id"] == "tier_low":
                tier["action"] = "Hide"
                tier["text_color"] = "123 123 123"

        # 1. Campaign stage (min_price=0E, hide_below_min=False) MUST still Show Orb of Augmentation (~0.05E)
        #    using tier_low's styling — legacy tier.action="Hide" must NOT break campaign!
        campaign = next(s for s in cfg["stages"] if s["id"] == "campaign")
        txt_camp, _ = build_stage_filter_text(campaign, cfg, snap)
        aug_camp = next(b for b in txt_camp.split("\n\n") if '"Orb of Augmentation"' in b)
        self.assertTrue(aug_camp.startswith("Show"), f"Expected Show in campaign, got:\n{aug_camp}")
        self.assertIn("SetTextColor 123 123 123", aug_camp)

        # 2. Speed stage (min_price=1C, hide_below_min=True) hides Orb of Augmentation (<1C) and shows Chaos Orb (>=1C)
        speed = next(s for s in cfg["stages"] if s["id"] == "speed")
        speed["min_price"] = 1.0
        speed["min_price_unit"] = "c"
        speed["hide_below_min"] = True
        txt_spd, _ = build_stage_filter_text(speed, cfg, snap)
        aug_spd = next(b for b in txt_spd.split("\n\n") if '"Orb of Augmentation"' in b)
        chaos_spd = next(b for b in txt_spd.split("\n\n") if '"Chaos Orb"' in b)
        self.assertTrue(aug_spd.startswith("Hide"))
        self.assertTrue(chaos_spd.startswith("Show"))

        # 3. Single-item override (Layer 1) still beats stage cutoff cleanly
        cfg["item_overrides"]["Orb of Augmentation"] = {"mode": "fixed_show", "tier_id": "tier_e1"}
        txt_spd2, _ = build_stage_filter_text(speed, cfg, snap)
        aug_spd2 = next(b for b in txt_spd2.split("\n\n") if '"Orb of Augmentation"' in b)
        self.assertTrue(aug_spd2.startswith("Show # [固定显示]"))

    def test_generate_all_filters_cleans_stale_files_and_recreates_dir(self) -> None:
        snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = pathlib.Path(tmp) / "WeGameFilters" / "卡卡过滤"
            sfx_dir = out_dir / "卡卡音效"
            sfx_dir.mkdir(parents=True, exist_ok=True)

            # Seed stale legacy 6th stage filter, stray file, and custom user voice
            stale_po = out_dir / "卡卡过滤[6].仅价格.filter"
            stale_po.write_text("# old price_only filter", encoding="utf-8")
            stray_note = out_dir / "old_leftover.txt"
            stray_note.write_text("stale", encoding="utf-8")
            custom_divine = sfx_dir / "神圣石.mp3"
            custom_divine.write_bytes(b"CUSTOM_USER_VOICE_KEEP")

            # 1. replace_sounds=False: removes stale [6].仅价格.filter & stray files, KEEPS custom voice, auto-fills missing
            res_keep = generate_all_filters(
                cfg, snap, storage.sound_dir, resolved_output_dir=out_dir, replace_sounds=False
            )
            self.assertFalse(stale_po.exists(), "Stale 卡卡过滤[6].仅价格.filter must be removed!")
            self.assertFalse(stray_note.exists(), "Stale file inside 卡卡过滤 must be removed!")
            self.assertEqual(len(list(out_dir.glob("*.filter"))), 6)
            self.assertEqual(custom_divine.read_bytes(), b"CUSTOM_USER_VOICE_KEEP")
            self.assertGreater(res_keep["sound_sync"]["added"], 100)

            # 2. replace_sounds=True: deletes entire 卡卡过滤 folder and recreates everything fresh
            (out_dir / "卡卡过滤[6].仅价格.filter").write_text("# stale again", encoding="utf-8")
            res_rep = generate_all_filters(
                cfg, snap, storage.sound_dir, resolved_output_dir=out_dir, replace_sounds=True
            )
            self.assertFalse((out_dir / "卡卡过滤[6].仅价格.filter").exists())
            self.assertEqual(len(list(out_dir.glob("*.filter"))), 6)
            self.assertNotEqual(custom_divine.read_bytes(), b"CUSTOM_USER_VOICE_KEEP")
            self.assertEqual(custom_divine.read_bytes(), (storage.sound_dir / "神圣石.mp3").read_bytes())
            self.assertGreater(res_rep["cleaned_stale_count"], 0)

    def test_create_and_delete_custom_stages_with_max_10_limit(self) -> None:
        from core.service import KaKaFilterService

        snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = pathlib.Path(tmp)
            service = KaKaFilterService(tmp_root, bundle_root=PROJECT_ROOT)
            cfg0 = service.storage.load_config()
            self.assertEqual(len(cfg0["stages"]), 6)

            # 1. Create custom stage #7 cloned from 'mf'
            res7_a = service.create_stage(
                name="攻坚",
                template_stage_id="mf",
                short_label="攻",
                min_price=1.0,
                min_price_unit="c",
                hide_below_min=True,
            )
            st7_a = res7_a["stage"]
            self.assertEqual(st7_a["order"], 7)
            self.assertEqual(st7_a["filename"], "卡卡过滤[7].攻坚.filter")
            self.assertEqual(st7_a["short_label"], "攻")
            self.assertTrue(st7_a["is_custom"])
            # Every rule must have stage_actions[st7_a.id] cloned identically from 'mf'
            for r in res7_a["config"]["rules"]:
                self.assertEqual(r["stage_actions"][st7_a["id"]], r["stage_actions"]["mf"])
                if "mf" in (r.get("stage_conditions") or {}):
                    self.assertEqual(r["stage_conditions"][st7_a["id"]], r["stage_conditions"]["mf"])

            # 2. Generate filters -> produces 7 files including 卡卡过滤[7].攻坚.filter
            out_dir = tmp_root / "WeGameFilters" / "卡卡过滤"
            gen7 = generate_all_filters(res7_a["config"], snap, service.storage.sound_dir, resolved_output_dir=out_dir)
            self.assertEqual(len(gen7["files"]), 7)
            self.assertTrue((out_dir / "卡卡过滤[7].攻坚.filter").is_file())

            # 3. Create stages #8..#10 (cloning #8 from custom stage #7), then #11 MUST fail!
            res8 = service.create_stage(name="刷碑牌", template_stage_id=st7_a["id"], short_label="碑")
            st8_id = res8["stage"]["id"]
            self.assertEqual(res8["stage"]["filename"], "卡卡过滤[8].刷碑牌.filter")
            service.create_stage(name="阶段9", template_stage_id="late")
            res10 = service.create_stage(name="阶段10", template_stage_id="endgame")
            self.assertEqual(len(res10["config"]["stages"]), 10)
            with self.assertRaises(ValueError):
                service.create_stage(name="阶段11", template_stage_id="campaign")

            # 4. Built-in stages (including 'mf' and 'price_only') cannot be deleted
            with self.assertRaises(ValueError):
                service.delete_stage("mf")
            with self.assertRaises(ValueError):
                service.delete_stage("price_only")

            # 5. Delete custom stage #7 -> remaining renumber cleanly (#8 becomes [7]) & rule toggles cleaned
            del_res = service.delete_stage(st7_a["id"])
            rem_stages = del_res["config"]["stages"]
            self.assertEqual(len(rem_stages), 9)
            st8_after = next(s for s in rem_stages if s["id"] == st8_id)
            self.assertEqual(st8_after["order"], 7)
            self.assertEqual(st8_after["filename"], "卡卡过滤[7].刷碑牌.filter")
            for r in del_res["config"]["rules"]:
                self.assertNotIn(st7_a["id"], r.get("stage_actions") or {})
                self.assertIn(st8_id, r.get("stage_actions") or {})

    def test_cross_format_audio_compatibility_wav_ogg_and_mp3(self) -> None:
        from core.filter_parser import resolve_available_sound

        self.assertEqual(
            resolve_available_sound("神圣石.mp3", {"神圣石.wav", "混沌石.ogg"}),
            "神圣石.wav",
        )
        self.assertEqual(
            resolve_available_sound("混沌石.mp3", {"混沌石.ogg", "赛季通货.wav"}),
            "混沌石.ogg",
        )
        self.assertEqual(
            resolve_available_sound("不存在的音效.mp3", {"赛季通货.wav"}),
            "赛季通货.wav",
        )

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            out_dir = tmp_path / "WeGameFilters" / "卡卡过滤"
            sfx_dir = out_dir / "卡卡音效"
            sfx_dir.mkdir(parents=True, exist_ok=True)
            # User drops a custom .wav Divine Orb voice into output 卡卡音效/
            custom_wav = sfx_dir / "神圣石.wav"
            custom_wav.write_bytes(b"RIFF_CUSTOM_USER_WAV")

            storage = KaKaStorage(PROJECT_ROOT)
            cfg = storage.build_default_config()
            cfg["output_dir"] = str(out_dir)
            snapshot = {
                "divine_to_exalted": 600.0,
                "chaos_to_exalted": 35.0,
                "items": [
                    {
                        "engname": "Divine Orb",
                        "item_name": "神圣石",
                        "category": "通货仓库",
                        "price_e": 600.0,
                        "price_d": 1.0,
                        "price_c": 17.1,
                    }
                ],
            }

            # replace_sounds=False -> preserves custom 神圣石.wav, does NOT duplicate 神圣石.mp3,
            # AND writes CustomAlertSound ".../卡卡音效/神圣石.wav" in generated .filter!
            generate_all_filters(
                cfg,
                snapshot,
                storage.sound_dir,
                resolved_output_dir=out_dir,
                replace_sounds=False,
            )
            self.assertTrue(custom_wav.is_file())
            self.assertEqual(custom_wav.read_bytes(), b"RIFF_CUSTOM_USER_WAV")
            self.assertFalse((sfx_dir / "神圣石.mp3").exists())
            campaign_text = (out_dir / "卡卡过滤[1].剧情.filter").read_text(encoding="utf-8")
            self.assertIn("卡卡音效/神圣石.wav", campaign_text)

            # replace_sounds=True -> replaces with bundled 神圣石.mp3 and cleans stale 神圣石.wav
            generate_all_filters(
                cfg,
                snapshot,
                storage.sound_dir,
                resolved_output_dir=out_dir,
                replace_sounds=True,
            )
            self.assertTrue((sfx_dir / "神圣石.mp3").is_file())
            self.assertFalse(custom_wav.exists())
            campaign_text_2 = (out_dir / "卡卡过滤[1].剧情.filter").read_text(encoding="utf-8")
            self.assertIn("卡卡音效/神圣石.mp3", campaign_text_2)

    def test_market_item_sound_priority_and_minimap_overrides(self) -> None:
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        available_sounds = {
            "神圣石.mp3",
            "狐狸雕像.wav",
            "圣物厅钥匙.mp3",
            "裂隙碎片.mp3",
            "超高价值物品.mp3",
            "高价值物品.mp3",
            "有价值物品.mp3",
            "有你想要的东西.mp3",
            "赛季通货.mp3",
            "曼波.mp3",
        }
        snapshot = {
            "divine_to_exalted": 600.0,
            "chaos_to_exalted": 35.0,
            "items": [
                {
                    "engname": "Fox Idol",
                    "item_name": "狐狸雕像",
                    "category": "雕像",
                    "price_e": 1200.0,
                    "price_d": 2.0,
                },
                {
                    "engname": "Azmeri Reliquary Key",
                    "item_name": "阿兹莫里圣物厅钥匙",
                    "category": "地图碎片",
                    "price_e": 1800.0,
                    "price_d": 3.0,
                },
                {
                    "engname": "Mystery New Currency",
                    "item_name": "神秘新通货",
                    "category": "通货仓库",
                    "price_e": 900.0,
                    "price_d": 1.5,
                },
                {
                    "engname": "Sibling Currency A",
                    "item_name": "同档通货甲",
                    "category": "通货仓库",
                    "price_e": 1000.0,
                    "price_d": 1.66,
                },
                {
                    "engname": "Sibling Currency B",
                    "item_name": "同档通货乙",
                    "category": "通货仓库",
                    "price_e": 1100.0,
                    "price_d": 1.83,
                },
                {
                    "engname": "Pinned Special Orb",
                    "item_name": "固定测试石",
                    "category": "通货仓库",
                    "price_e": 1.0,
                    "price_d": 0.002,
                },
            ],
        }
        cfg["item_overrides"] = {
            # Auto pricing + custom sound + custom minimap icon
            "Sibling Currency A": {
                "mode": "auto",
                "sound_mode": "custom",
                "sound_file": "曼波.mp3",
                "sound_volume": 300,
                "minimap_override": True,
                "minimap_size": "0",
                "minimap_color": "Pink",
                "minimap_shape": "Heart" if False else "Diamond",
            },
            # Auto pricing + explicit mute only (inherits tier minimap)
            "Sibling Currency B": {
                "mode": "auto",
                "sound_mode": "none",
            },
            # Pinned tier + custom sound + minimap turned off
            "Pinned Special Orb": {
                "mode": "pin_tier",
                "tier_id": "tier_d1",
                "sound_mode": "custom",
                "sound_file": "神圣石.mp3",
                "minimap_override": True,
                "minimap_size": "",
                "minimap_color": "",
                "minimap_shape": "",
            },
        }
        stage = next(s for s in cfg["stages"] if s["id"] == "endgame")
        txt, _ = build_stage_filter_text(
            stage,
            cfg,
            snapshot,
            sound_prefix="卡卡音效",
            available_sounds=available_sounds,
        )
        blocks = txt.split("\n\n")

        def find_item_block(eng: str) -> str:
            hit = next((b for b in blocks if f'"{eng}"' in b), "")
            self.assertTrue(hit, f"Missing block for {eng}")
            return hit

        # 1. Direct Chinese item_name match (even custom .wav!) takes top priority over category/tier
        blk_fox = find_item_block("Fox Idol")
        self.assertIn('CustomAlertSound "卡卡音效/狐狸雕像.wav"', blk_fox)

        # 2. Item-name family match ('*圣物厅钥匙' -> '圣物厅钥匙.mp3') beats generic '地图碎片' ('裂隙碎片.mp3')
        blk_key = find_item_block("Azmeri Reliquary Key")
        self.assertIn('CustomAlertSound "卡卡音效/圣物厅钥匙.mp3"', blk_key)

        # 3. Unknown new item in 通货仓库 falls back to tier voice ('有价值物品.mp3'), NOT '神圣石.mp3'
        blk_new = find_item_block("Mystery New Currency")
        self.assertIn('CustomAlertSound "卡卡音效/有价值物品.mp3"', blk_new)

        # 4. Auto item with custom sound + custom minimap stays separate from siblings and emits exact overrides
        blk_a = find_item_block("Sibling Currency A")
        self.assertIn('CustomAlertSound "卡卡音效/曼波.mp3"', blk_a)
        self.assertIn("MinimapIcon 0 Pink Diamond", blk_a)
        self.assertNotIn('"Mystery New Currency"', blk_a)

        # 5. Auto item with sound_mode="none" is muted while keeping tier minimap (0 Yellow Star)
        blk_b = find_item_block("Sibling Currency B")
        self.assertNotIn("CustomAlertSound", blk_b)
        self.assertIn("MinimapIcon 0 Yellow Star", blk_b)

        # 6. Pinned item honors custom sound AND explicit minimap off
        blk_pin = find_item_block("Pinned Special Orb")
        self.assertIn('CustomAlertSound "卡卡音效/神圣石.mp3"', blk_pin)
        self.assertNotIn("MinimapIcon", blk_pin)

    def test_low_tier_exact_sound_matching_and_jianxin_stage_currency_weights(self) -> None:
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        available_sounds = {
            "点金石.mp3",
            "瓦尔宝珠.mp3",
            "崇高石.mp3",
            "低等工匠石.mp3",
            "增幅石.mp3",
            "星辉矿石.mp3",
            "符文.mp3",
            "精魂宝石.mp3",
            "曼波.mp3",
        }
        snapshot = {
            "divine_to_exalted": 600.0,
            "chaos_to_exalted": 35.0,
            "items": [
                {"engname": "Orb of Alchemy", "item_name": "点金石", "category": "通货仓库", "price_e": 1.16, "price_c": 0.034},
                {"engname": "Vaal Orb", "item_name": "瓦尔宝珠", "category": "通货仓库", "price_e": 17.2, "price_c": 0.502},
                {"engname": "Exalted Orb", "item_name": "崇高石", "category": "通货仓库", "price_e": 1.0, "price_c": 0.029},
                {"engname": "Lesser Jeweller's Orb", "item_name": "低等工匠石", "category": "通货仓库", "price_e": 0.01, "price_c": 0.0},
                {"engname": "Orb of Augmentation", "item_name": "增幅石", "category": "通货仓库", "price_e": 0.04, "price_c": 0.001},
                {"engname": "Starlit Ore", "item_name": "星辉矿石", "category": "星辉矿石", "price_e": 13.0, "price_c": 0.379},
                {"engname": "Cheap Random Rune", "item_name": "低价普通测试符文", "category": "符文", "price_e": 0.5, "price_c": 0.014},
            ],
        }

        def find_blocks(txt: str, eng: str) -> list[str]:
            return [b for b in txt.split("\n\n") if f'"{eng}"' in b]

        # 1. Campaign & Endgame: 点金石 / 瓦尔宝珠 / 崇高石 (stage_select + tier_c1 floor) get prominent >=1C highlight + minimap + beam + voice
        for sid in ("campaign", "endgame"):
            st = next(s for s in cfg["stages"] if s["id"] == sid)
            txt, _ = build_stage_filter_text(st, cfg, snapshot, sound_prefix="卡卡音效", available_sounds=available_sounds)
            for eng, sfx in (
                ("Orb of Alchemy", "点金石.mp3"),
                ("Vaal Orb", "瓦尔宝珠.mp3"),
                ("Exalted Orb", "崇高石.mp3"),
            ):
                blks = find_blocks(txt, eng)
                self.assertEqual(len(blks), 1, f"{eng} should appear once in {sid}")
                self.assertTrue(blks[0].startswith("Show"))
                self.assertIn("SetFontSize 43", blks[0])
                self.assertIn("MinimapIcon 1 Blue Star", blks[0])
                self.assertIn("PlayEffect Blue", blks[0])
                self.assertIn(f'CustomAlertSound "卡卡音效/{sfx}"', blks[0])

            # 低等工匠石 shows in Campaign & Endgame
            lj = find_blocks(txt, "Lesser Jeweller's Orb")
            self.assertEqual(len(lj), 1)
            self.assertTrue(lj[0].startswith("Show"))
            self.assertIn('CustomAlertSound "卡卡音效/低等工匠石.mp3"', lj[0])

            # Low-tier (<1C) exact-match items (增幅石, 星辉矿石) AND category-matched items (低价普通测试符文 -> 符文.mp3)
            # ALL get their proper voice when shown in Campaign/Endgame!
            aug = find_blocks(txt, "Orb of Augmentation")
            self.assertEqual(len(aug), 1)
            self.assertIn('CustomAlertSound "卡卡音效/增幅石.mp3"', aug[0])
            ore = find_blocks(txt, "Starlit Ore")
            self.assertGreaterEqual(len(ore), 1)
            self.assertIn('CustomAlertSound "卡卡音效/星辉矿石.mp3"', ore[0])
            rune = find_blocks(txt, "Cheap Random Rune")
            self.assertEqual(len(rune), 1)
            self.assertIn('CustomAlertSound "卡卡音效/符文.mp3"', rune[0])

        # 2. Late stage: 低等工匠石 hides while 点金石 & 瓦尔宝珠 remain prominent
        late_st = next(s for s in cfg["stages"] if s["id"] == "late")
        late_txt, _ = build_stage_filter_text(late_st, cfg, snapshot, sound_prefix="卡卡音效", available_sounds=available_sounds)
        self.assertTrue(find_blocks(late_txt, "Lesser Jeweller's Orb")[0].startswith("Hide"))
        self.assertTrue(find_blocks(late_txt, "Orb of Alchemy")[0].startswith("Show"))
        self.assertTrue(find_blocks(late_txt, "Vaal Orb")[0].startswith("Show"))

        # 3. MF stage: StackSize >= 3 Exalted Orb Show MUST precede Hide Exalted Orb; 点金石 hides; 瓦尔宝珠 shows
        mf_st = next(s for s in cfg["stages"] if s["id"] == "mf")
        mf_txt, _ = build_stage_filter_text(mf_st, cfg, snapshot, sound_prefix="卡卡音效", available_sounds=available_sounds)
        ex_blks = find_blocks(mf_txt, "Exalted Orb")
        self.assertEqual(len(ex_blks), 2)
        self.assertTrue(ex_blks[0].startswith("Show"))
        self.assertIn("StackSize >= 3", ex_blks[0])
        self.assertTrue(ex_blks[1].startswith("Hide"))
        self.assertTrue(find_blocks(mf_txt, "Orb of Alchemy")[0].startswith("Hide"))
        self.assertTrue(find_blocks(mf_txt, "Vaal Orb")[0].startswith("Show"))

        # 4. Market-tab sound/minimap override (mode="auto") still applies onto stage_default utility currency
        cfg["item_overrides"] = {
            "Orb of Alchemy": {
                "mode": "auto",
                "sound_mode": "custom",
                "sound_file": "曼波.mp3",
                "minimap_override": True,
                "minimap_size": "0",
                "minimap_color": "Green",
                "minimap_shape": "Star",
            }
        }
        eg_st = next(s for s in cfg["stages"] if s["id"] == "endgame")
        eg_txt, _ = build_stage_filter_text(eg_st, cfg, snapshot, sound_prefix="卡卡音效", available_sounds=available_sounds)
        alch_blk = find_blocks(eg_txt, "Orb of Alchemy")[0]
        self.assertIn('CustomAlertSound "卡卡音效/曼波.mp3"', alch_blk)
        self.assertIn("MinimapIcon 0 Green Star", alch_blk)

            # 5. v4 -> v7 config migration upgrades untouched tier_low (sound + crisp 40px style),
            #    Jianxin utility/Chance/Vaal-Temple currencies, and fixes rule_0199 quote syntax once
        with tempfile.TemporaryDirectory() as tmp:
            tmp_storage = KaKaStorage(pathlib.Path(tmp), bundle_root=PROJECT_ROOT)
            v4_cfg = tmp_storage.build_default_config()
            v4_cfg["version"] = 4
            for t in v4_cfg["price_tiers"]:
                if t["id"] == "tier_low":
                    t["sound_mode"] = "none"
                    t["sound_file"] = ""
                    t["font_size"] = 36
                    t["background_color"] = "24 28 34 215"
            for r in v4_cfg["rules"]:
                if r.get("base_types") in (["Orb of Alchemy"], ["Vaal Orb"], ["Orb of Chance"], ["Vaal Arcanist's Infuser"], ["Vaal Siphoner"]):
                    r["price_mode"] = "auto"
            tmp_storage.save_config(v4_cfg)
            migrated = tmp_storage.load_config()
            self.assertEqual(migrated["version"], 48)
            tl = next(t for t in migrated["price_tiers"] if t["id"] == "tier_low")
            self.assertEqual(tl["sound_mode"], "keep")
            self.assertEqual(tl["voice_level"], "low")
            self.assertEqual(tl["font_size"], 40)
            self.assertEqual(tl["background_color"], "32 42 54 240")
            for tr in migrated["price_tiers"]:
                self.assertFalse(tr["disable_drop_sound"])
                self.assertIn(tr.get("voice_level"), ("jackpot", "ultra", "high", "mid", "low"))
            # v20 keeps "装备与基础规则" 100% clean, keeps functional utility currencies in stage_select
            # item_overrides, and retires legacy high_value_auto_show in favor of unified live cutoffs!
            for bt in ("Orb of Alchemy", "Vaal Orb", "Orb of Chance", "Exalted Orb", "Verisium"):
                ov = migrated["item_overrides"].get(bt)
                self.assertIsNotNone(ov, f"{bt} should exist in stage_select item_overrides")
                self.assertEqual(ov.get("mode"), "stage_select")
            self.assertNotIn("high_value_auto_show", migrated)
            rule_by_id = {r.get("id"): r for r in migrated["rules"]}
            self.assertFalse(any(str(rid).startswith("rule_fallback_") for rid in rule_by_id))
            self.assertIn("rule_0230", rule_by_id)
            self.assertNotIn("rule_0083", rule_by_id)  # legacy 超级精华 pruned from rules
            self.assertNotIn("rule_0010", rule_by_id)  # legacy 点金石 pruned from rules
            # Level-specific Uncut Gems are now owned directly by Market (Spirit Lv11 = 11000 -> Show in Endgame)
            snap_with_gem = {
                **snapshot,
                "items": [
                    *snapshot["items"],
                    {"engname": "Uncut Spirit Gem (Level 11)", "item_name": "未切割的精魂宝石（等级 11）", "category": "未切割的宝石", "price_e": 30.0, "price_c": 0.88},
                ],
            }
            eg_txt2, _ = build_stage_filter_text(eg_st, migrated, snap_with_gem, sound_prefix="卡卡音效", available_sounds=available_sounds)
            gem11_blk = next((b for b in eg_txt2.split("\n\n") if '"Uncut Spirit Gem (Level 11)"' in b), "")
            self.assertTrue(gem11_blk.startswith("Show # [按阶段显示]"))
            self.assertIn("精魂宝石.mp3", gem11_blk)
            # rule_0199 (已鉴定项链) must have properly quoted "Marchioness'"
            self.assertIn('"Marchioness\'"', eg_txt2)

    def test_no_wildcard_class_hide_and_campaign_shows_all_currencies(self) -> None:
        """Regression test: conditional stage_default rules (e.g. Scroll of Wisdom AreaLevel < 25)
        must NEVER strip BaseType from their own fallback Hide rule into a Class-only wildcard Hide!
        """
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        snap = storage.load_price_cache() or sanitize_summary_payload(SAMPLE_API_PAYLOAD)
        sfx = set(storage.list_sound_files())
        quoted_re = re.compile(r'"([^"]+)"')

        def sim_first_match(txt: str, item_cls: str, base_type: str, area_level: int = 80, stack_size: int = 1) -> str:
            for blk in txt.split("\n\n"):
                lines = [l.strip() for l in blk.splitlines() if l.strip() and not l.strip().startswith("#")]
                if not lines:
                    continue
                head = blk.splitlines()[0].strip()
                if not head.startswith(("Show", "Hide")):
                    continue
                act = "Show" if head.startswith("Show") else "Hide"
                ok = True
                for line in lines[1:]:
                    if line.startswith("Class"):
                        vals = quoted_re.findall(line)
                        if "==" in line.split('"')[0]:
                            if item_cls not in vals:
                                ok = False
                                break
                        elif not any(v in item_cls for v in vals):
                            ok = False
                            break
                    elif line.startswith("BaseType"):
                        vals = quoted_re.findall(line)
                        if "==" in line.split('"')[0]:
                            if base_type not in vals:
                                ok = False
                                break
                        elif not any(v in base_type for v in vals):
                            ok = False
                            break
                    elif line.startswith("AreaLevel"):
                        m = re.match(r"AreaLevel\s*(<=|>=|<|>|==|=)\s*(\d+)", line)
                        if m:
                            op, num = m.group(1), int(m.group(2))
                            if op == "<" and not (area_level < num):
                                ok = False
                                break
                    elif line.startswith("StackSize"):
                        m = re.match(r"StackSize\s*>=\s*(\d+)", line)
                        if m and not (stack_size >= int(m.group(1))):
                            ok = False
                            break
                    elif line.startswith(("Rarity", "ItemLevel", "Quality", "Sockets", "Corrupted", "TwiceCorrupted", "Mirrored", "Identified", "IsVaalUnique", "UnidentifiedItemTier", "HasExplicitMod", "Width", "Height")):
                        ok = False
                        break
                if ok:
                    return act
            return "DEFAULT_SHOW"

        for st in cfg["stages"]:
            txt, _ = build_stage_filter_text(st, cfg, snap, sound_prefix="卡卡音效", available_sounds=sfx)
            # Global invariants across ALL generated blocks in EVERY stage:
            for blk in txt.split("\n\n"):
                stripped = blk.lstrip()
                if not stripped.startswith(("Show", "Hide")):
                    continue
                if stripped.startswith("Hide"):
                    self.assertNotIn("CustomAlertSound", blk, f"Hide block should not play alert sound in {st['id']}:\n{blk}")
                    if 'Class "Stackable Currency"' in blk:
                        self.assertIn("BaseType", blk, f"Wildcard Hide Stackable Currency bug in {st['id']}:\n{blk}")
                # Non-unique rules (Normal/Magic/Rare) must NEVER play a "传奇*" (Unique) voice!
                if any(r in blk for r in ("Rarity == Normal", "Rarity == Magic", "Rarity == Rare")):
                    self.assertNotIn("传奇", "\n".join(l for l in blk.splitlines() if "CustomAlertSound" in l), f"Non-unique block using Unique voice in {st['id']}:\n{blk}")
                # Every emitted CustomAlertSound must exist in 卡卡音效/
                for line in blk.splitlines():
                    if "CustomAlertSound" in line:
                        ms = re.search(r'"([^"]+)"', line)
                        self.assertIsNotNone(ms)
                        fname = ms.group(1).rsplit("/", 1)[-1]
                        self.assertIn(fname, sfx, f"Missing sound file {fname} in {st['id']}")

            if st["id"] in ("campaign", "endgame"):
                for bt in (
                    "Orb of Transmutation",
                    "Orb of Augmentation",
                    "Vaal Cultivation Orb",
                    "Divine Orb",
                    "Chaos Orb",
                    "Orb of Alchemy",
                    "Vaal Orb",
                    "Orb of Chance",
                    "Exalted Orb",
                ):
                    self.assertEqual(
                        sim_first_match(txt, "Stackable Currency", bt, area_level=80),
                        "Show",
                        f"{bt} was unexpectedly hidden in {st['id']}!",
                    )
                if snap.get("items") and any(it.get("engname") == "Concentrated Liquid Isolation" for it in snap["items"]):
                    self.assertEqual(
                        sim_first_match(txt, "Stackable Currency", "Concentrated Liquid Isolation", area_level=80),
                        "Show",
                    )

            if st["id"] == "campaign":
                self.assertEqual(sim_first_match(txt, "Stackable Currency", "Scroll of Wisdom", area_level=10), "Show")
                self.assertEqual(sim_first_match(txt, "Stackable Currency", "Scroll of Wisdom", area_level=35), "Show")

    def test_unified_five_tier_value_voices_and_tier_merging(self) -> None:
        """All 12 Track-A collective categories use the unified 5-tier live-price voice matrix
        (极品/超级/高价/优质/基础) synced to each Price Tier's voice_level (with >=100D & >=30D merged
        into jackpot), while Track-B standalone voices (神圣石/萃取石/神圣之花/破损三耀之火) stay intact.
        """
        from core.filter_builder import (
            _build_base_sound_map,
            _build_base_sound_patterns,
            _pick_sound_for_item,
        )

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        sfx = {p.name for p in storage.sound_dir.iterdir() if p.is_file()}
        bsm = _build_base_sound_map(cfg["rules"])
        pats = _build_base_sound_patterns(cfg["rules"])
        tiers = cfg["price_tiers"]
        tier_d100 = next(t for t in tiers if t["id"] == "tier_d100")
        tier_d30 = next(t for t in tiers if t["id"] == "tier_d30")
        tier_d10 = next(t for t in tiers if t["id"] == "tier_d10")
        tier_d1 = next(t for t in tiers if t["id"] == "tier_d1")
        tier_c1 = next(t for t in tiers if t["id"] == "tier_c1")
        tier_low = next(t for t in tiers if t["id"] == "tier_low")

        # Default voice_level mapping merges >=100D and >=30D into 'jackpot'
        self.assertEqual(tier_d100.get("voice_level"), "jackpot")
        self.assertEqual(tier_d30.get("voice_level"), "jackpot")
        self.assertEqual(tier_d10.get("voice_level"), "ultra")
        self.assertEqual(tier_d1.get("voice_level"), "high")
        self.assertEqual(tier_c1.get("voice_level"), "mid")
        self.assertEqual(tier_low.get("voice_level"), "low")

        cases = [
            # 5-tier progression on 精华 (100D & 30D merged -> 极品精华)
            ({"engname": "Essence of Hysteria", "item_name": "浮夸精华", "category": "精华"}, tier_d100, 0, "极品精华"),
            ({"engname": "Essence of Hysteria", "item_name": "浮夸精华", "category": "精华"}, tier_d30, 1, "极品精华"),
            ({"engname": "Essence of Hysteria", "item_name": "浮夸精华", "category": "精华"}, tier_d10, 2, "超级精华"),
            ({"engname": "Bloodbound Essence", "item_name": "血缚精华", "category": "精华"}, tier_d1, 3, "高价精华"),
            ({"engname": "Essence of Horror", "item_name": "极恐精华", "category": "精华"}, tier_c1, 4, "优质精华"),
            ({"engname": "Essence of the Body", "item_name": "身躯精华", "category": "精华"}, tier_low, 5, "精华"),
            # Other Track-A families follow their live Price Tier's voice_level
            ({"engname": "Raven-Touched Shard", "item_name": "渡鸦之触碎片", "category": "渡鸦之触"}, tier_d100, 0, "极品符文"),
            ({"engname": "Tecrod's Gaze", "item_name": "特克罗的凝视", "category": "凝视"}, tier_d30, 1, "极品符文"),
            ({"engname": "Perfect Adept Rune", "item_name": "完美行家符文", "category": "符文"}, tier_c1, 4, "优质符文"),
            ({"engname": "Warding Rune of Heart", "item_name": "心脏之结界符文", "category": "符文"}, tier_low, 5, "符文"),
            ({"engname": "Guatelitzi's Thesis", "item_name": "瓜铁雷兹的圣典", "category": "圣典"}, tier_d30, 1, "极品灵核"),
            ({"engname": "Jiquani's Soul Core of Severing", "item_name": "佳华尼的切断灵核", "category": "灵核"}, tier_d10, 2, "超级灵核"),
            ({"engname": "Bat Idol", "item_name": "蝙蝠雕像", "category": "雕像"}, tier_d10, 2, "超级雕像"),
            ({"engname": "Bear Idol", "item_name": "巨熊雕像", "category": "雕像"}, tier_low, 5, "雕像"),
            ({"engname": "Concentrated Liquid Isolation", "item_name": "浓缩的液化孤独", "category": "液化情感"}, tier_d1, 3, "高价液化情感"),
            ({"engname": "Refined Necrotic Catalyst", "item_name": "精炼腐化催化剂", "category": "催化剂"}, tier_c1, 4, "优质催化剂"),
            ({"engname": "Ancient Jawbone", "item_name": "远古颚骨", "category": "深渊通货"}, tier_d1, 3, "高价骨骸"),
            ({"engname": "Omen of Whittling", "item_name": "削减之预兆", "category": "预兆"}, tier_d10, 2, "超级预兆"),
            ({"engname": "Dialla's Desire", "item_name": "达拉的渴望", "category": "血脉辅助宝石"}, tier_d30, 1, "极品血脉宝石"),
            ({"engname": "Celestial Alloy", "item_name": "天界合金", "category": "合金通货"}, tier_c1, 4, "优质合金"),
            # Bare category name '星辉矿石' inside Track-A still upgrades when priced high!
            ({"engname": "Starlit Ore", "item_name": "星辉矿石", "category": "星辉矿石"}, tier_d30, 1, "极品星辉矿石"),
            ({"engname": "Starlit Ore", "item_name": "星辉矿石", "category": "星辉矿石"}, tier_low, 5, "星辉矿石"),
            ({"engname": "Sovereign Iron", "item_name": "君王之铁", "category": "征服者通货"}, tier_d1, 3, "高价赛季通货"),
            # Track-B standalone exclusive voices remain intact even inside Track-A categories
            ({"engname": "The Sacred Flower", "item_name": "神圣之花", "category": "灵核"}, tier_d1, 3, "神圣之花"),
            ({"engname": "Broken Tri-Flame", "item_name": "破损三耀之火", "category": "合金通货"}, tier_c1, 4, "破损三耀之火"),
            ({"engname": "Divine Orb", "item_name": "神圣石", "category": "通货仓库"}, tier_d1, 3, "神圣石"),
            ({"engname": "Orb of Extraction", "item_name": "萃取石", "category": "神庙通货"}, tier_d1, 3, "萃取石"),
        ]
        for item, tier, t_idx, expected_stem in cases:
            sf, vol = _pick_sound_for_item(
                item, tier, bsm, t_idx, available_sounds=sfx, item_override=None, base_sound_patterns=pats
            )
            actual_stem = sf.rsplit(".", 1)[0] if sf else ""
            self.assertEqual(
                actual_stem,
                expected_stem,
                f"Sound mismatch for {item['item_name']} ({item['engname']}): got {sf!r}, expected {expected_stem!r}",
            )
            self.assertGreater(vol, 0)

        # User custom merging: changing tier_d10 voice_level to 'jackpot' immediately switches 10D items to 极品*
        merged_d10 = {**tier_d10, "voice_level": "jackpot"}
        sf_merged, _ = _pick_sound_for_item(
            {"engname": "Bat Idol", "item_name": "蝙蝠雕像", "category": "雕像"},
            merged_d10,
            bsm,
            2,
            available_sounds=sfx,
            item_override=None,
            base_sound_patterns=pats,
        )
        self.assertEqual(sf_merged, "极品雕像.mp3")

        # Market table should no longer render the redundant '状态' (colStatus) column
        index_html = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")
        market_tbl_start = index_html.index('id="marketTableBody"')
        market_section = index_html[max(0, market_tbl_start - 1500) : market_tbl_start]
        self.assertNotIn('data-i18n="colStatus"', market_section)

    def test_v10_single_source_stage_select_and_fallback_safety_net(self) -> None:
        """v10 Single Source of Truth:
        1) Utility currencies (点金石/机会石/瓦尔宝珠/崇高石) live in item_overrides (stage_select) with floor tier auto-upgrade.
        2) StackSize >= 3 Exalted Orb still Shows in MF even when single Exalted Orb is unchecked in MF.
        3) Unlisted brand-new patch items hit explicit '新品与兜底保护' rules (Show all stages) while known cheap items Hide cleanly.
        4) Creating/deleting a custom stage clones/cleans stage_select booleans in item_overrides.
        """
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        sfx = {p.name for p in storage.sound_dir.iterdir() if p.is_file()}
        snap = {
            "divine_to_exalted": 600.0,
            "chaos_to_exalted": 35.0,
            "items": [
                {"engname": "Orb of Alchemy", "item_name": "点金石", "category": "通货仓库", "price_e": 1.0, "price_c": 0.03, "price_d": 0.002},
                {"engname": "Vaal Orb", "item_name": "瓦尔宝珠", "category": "通货仓库", "price_e": 1200.0, "price_c": 34.3, "price_d": 2.0},
                {"engname": "Exalted Orb", "item_name": "崇高石", "category": "通货仓库", "price_e": 1.0, "price_c": 0.03, "price_d": 0.002},
                {"engname": "Lesser Essence of the Mind", "item_name": "低阶心智精华", "category": "精华", "price_e": 0.2, "price_c": 0.006, "price_d": 0.0003},
            ],
        }

        mf_stage = next(s for s in cfg["stages"] if s["id"] == "mf")
        speed_stage = next(s for s in cfg["stages"] if s["id"] == "speed")
        txt_speed, _ = build_stage_filter_text(speed_stage, cfg, snap, sound_prefix="卡卡音效", available_sounds=sfx)
        txt_mf, _ = build_stage_filter_text(mf_stage, cfg, snap, sound_prefix="卡卡音效", available_sounds=sfx)

        # 1. 点金石 (0.03C < 1E speed cutoff) still Shows in Speed with >=1C floor style, and Hides in MF
        alch_speed = next(b for b in txt_speed.split("\n\n") if '"Orb of Alchemy"' in b)
        alch_mf = next(b for b in txt_mf.split("\n\n") if '"Orb of Alchemy"' in b)
        self.assertTrue(alch_speed.startswith("Show"))
        self.assertIn("SetFontSize 43", alch_speed)
        self.assertTrue(alch_mf.startswith("Hide"))

        # 2. 瓦尔宝珠 has floor tier_c1, but when live price is 2D it auto-upgrades to 1D Pure Gold (font 45)!
        vaal_mf = next(b for b in txt_mf.split("\n\n") if '"Vaal Orb"' in b)
        self.assertTrue(vaal_mf.startswith("Show"))
        self.assertIn("SetFontSize 45", vaal_mf)
        self.assertIn("SetBackgroundColor 255 198 18 255", vaal_mf)

        # 3. 崇高石 in MF: StackSize >= 3 Show precedes single-drop Hide
        ex_mf_blks = [b for b in txt_mf.split("\n\n") if '"Exalted Orb"' in b]
        self.assertEqual(len(ex_mf_blks), 2)
        self.assertTrue(ex_mf_blks[0].startswith("Show") and "StackSize >= 3" in ex_mf_blks[0])
        self.assertTrue(ex_mf_blks[1].startswith("Hide"))

        # 4. Zero redundant per-category fallback blocks; clean global catch-all (rule_0230) remains at bottom!
        self.assertFalse(any(str(r.get("id") or "").startswith("rule_fallback_") for r in cfg["rules"]))
        self.assertNotIn("类别兜底", txt_mf)
        hide_idx = txt_mf.index('"Lesser Essence of the Mind"')
        global_idx = txt_mf.index("Show # 未知新物品提醒")
        self.assertLess(hide_idx, global_idx, "Known hidden items must match Hide BEFORE the global Show!")

        # 5. Custom stage creation/deletion clones & cleans stage_select booleans in item_overrides
        from core.service import KaKaFilterService
        with tempfile.TemporaryDirectory() as tmp:
            tmp_svc = KaKaFilterService(pathlib.Path(tmp))
            tmp_svc.storage.default_template_file = PROJECT_ROOT / "data" / "default_template.json"
            c0 = tmp_svc.storage.build_default_config()
            tmp_svc.storage.save_config(c0)
            res_add = tmp_svc.create_stage("测试刷图", template_stage_id="speed")
            new_sid = res_add["stage"]["id"]
            self.assertTrue(res_add["config"]["item_overrides"]["Orb of Alchemy"]["stages"][new_sid])
            self.assertFalse(res_add["config"]["item_overrides"]["Lesser Jeweller's Orb"]["stages"][new_sid])
            res_del = tmp_svc.delete_stage(new_sid)
            self.assertNotIn(new_sid, res_del["config"]["item_overrides"]["Orb of Alchemy"]["stages"])

    def test_v15_stage_direct_hv_guard_and_collapsible_grouped_tables(self) -> None:
        """v15->v20 Functional Overrides + Live Price Cutoffs + Collapsible Grouped Tables:
        1) Functional/progression items (shards, orbs, gems, flux, Vaal Siphoner) keep explicit stage_select
           overrides while pure market materials (essences, runes, soul cores, idols, omens, crests) follow
           live per-stage & per-category cutoffs automatically (rising prices show, falling prices hide).
        2) Unpriced brand-new patch items default to Show across stages so nothing is accidentally missed.
        3) v14 -> v20 migration preserves user custom stage edits and removes retired high_value_auto_show.
        4) All 3 tables (Market / Tablets / Rules) render collapsible category groups + group checkboxes,
           and Market table pairs the left live cutoff sidebar with direct stage pills + Floor Style.
        """
        from core.models import DEFAULT_MARKET_STAGE_OVERRIDES, infer_poe2_item_class

        self.assertGreaterEqual(len(DEFAULT_MARKET_STAGE_OVERRIDES), 55)
        self.assertLess(len(DEFAULT_MARKET_STAGE_OVERRIDES), 150)
        self.assertEqual(infer_poe2_item_class("Olroth's Crest of the Sun", "先驱徽记"), "Stackable Currency")
        self.assertEqual(infer_poe2_item_class("Abyss Tablet", "碑牌"), "Tablet")

        def pat(eng: str) -> str:
            st = DEFAULT_MARKET_STAGE_OVERRIDES[eng]["stages"]
            return "".join("1" if st[k] else "0" for k in ("campaign", "endgame", "late", "speed", "mf"))

        # Exact 5-stage checks across functional progression currencies & shards
        self.assertEqual(pat("Transmutation Shard"), "10000")
        self.assertEqual(pat("Artificer's Shard"), "10000")
        self.assertEqual(pat("Regal Shard"), "10000")
        self.assertEqual(pat("Lesser Jeweller's Orb"), "11000")
        self.assertEqual(pat("Orb of Transmutation"), "11100")
        self.assertEqual(pat("Verisium"), "11100")
        self.assertEqual(pat("Orb of Alchemy"), "11110")
        # Core floor-styled orbs keep all 5 stages ON + tier_c1 floor
        for floor_orb in ("Orb of Chance", "Vaal Orb", "Greater Exalted Orb"):
            self.assertEqual(pat(floor_orb), "11111")
            self.assertEqual(DEFAULT_MARKET_STAGE_OVERRIDES[floor_orb].get("min_tier_id"), "tier_c1")

        # Pure market materials & high-value currencies default to live cutoff 'auto' (cleanly absent from overrides!)
        for live_auto_item in (
            "Divine Orb",
            "Mirror of Kalandra",
            "Architect's Orb",
            "Orb of Extraction",
            "Vaal Cultivation Orb",
            "Vaal Siphoner",
            "Bear Idol",
            "Panther Idol",
            "Essence of the Body",
            "Tzamoto's Soul Core of Ferocity",
            "Carapace Catalyst",
            "Breach Splinter",
        ):
            self.assertNotIn(live_auto_item, DEFAULT_MARKET_STAGE_OVERRIDES)

        # User-curated v27 default stage overrides
        self.assertEqual(pat("Arcanist's Etcher"), "11100")
        self.assertEqual(pat("Artificer's Orb"), "11100")
        self.assertEqual(pat("Blacksmith's Whetstone"), "11100")
        self.assertEqual(pat("Greater Jeweller's Orb"), "11100")
        self.assertEqual(pat("Armourer's Scrap"), "11100")
        self.assertEqual(pat("Gemcutter's Prism"), "11100")
        self.assertEqual(pat("Glassblower's Bauble"), "11100")
        self.assertEqual(pat("Adept Rune"), "11110")
        self.assertEqual(pat("Body Rune"), "11100")
        self.assertEqual(pat("Diluted Liquid Ire"), "11000")
        self.assertEqual(pat("Omen of Answered Prayers"), "11110")
        self.assertEqual(pat("Omen of Dextral Exaltation"), "11110")

        # Live stage cutoff in MF (>=5E): spiked Bear Idol (2D) auto-Shows, cheap Wolf Idol (1E) auto-Hides,
        # and unpriced brand-new patch item defaults to Show!
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        sfx = set(storage.list_sound_files())
        mf_stage = next(s for s in cfg["stages"] if s["id"] == "mf")
        snap_live = {
            "divine_to_exalted": 600.0,
            "chaos_to_exalted": 35.0,
            "items": [
                {"engname": "Bear Idol", "item_name": "巨熊雕像", "category": "雕像", "price_e": 1200.0, "price_c": 34.3, "price_d": 2.0},
                {"engname": "Wolf Idol", "item_name": "恶狼雕像", "category": "雕像", "price_e": 1.0, "price_c": 0.03, "price_d": 0.002},
                {"engname": "Brand New Patch Orb", "item_name": "新赛季神秘宝珠", "category": "通货仓库", "source": "trade2_cn_static", "price_e": None, "price_c": None, "price_d": None},
            ],
        }
        txt_mf_live, _ = build_stage_filter_text(mf_stage, cfg, snap_live, sound_prefix="卡卡音效", available_sounds=sfx)
        bear_blk = next(b for b in txt_mf_live.split("\n\n") if '"Bear Idol"' in b)
        wolf_blk = next(b for b in txt_mf_live.split("\n\n") if '"Wolf Idol"' in b)
        new_blk = next(b for b in txt_mf_live.split("\n\n") if '"Brand New Patch Orb"' in b)
        self.assertTrue(bear_blk.startswith("Show"), f"Expensive Bear Idol must auto-Show in MF:\n{bear_blk}")
        self.assertIn("SetFontSize 45", bear_blk)
        self.assertTrue(wolf_blk.startswith("Hide # [门槛隐藏]"), f"Cheap Wolf Idol must auto-Hide in MF:\n{wolf_blk}")
        self.assertTrue(new_blk.startswith("Show"))

        # Manual stage lock (e.g. user manually sets MF=False on Bear Idol) strictly overrides live cutoff!
        cfg["item_overrides"]["Bear Idol"] = {
            "mode": "stage_select",
            "stages": {"campaign": True, "endgame": True, "late": True, "speed": True, "mf": False},
        }
        txt_mf_manual, _ = build_stage_filter_text(mf_stage, cfg, snap_live, sound_prefix="卡卡音效", available_sounds=sfx)
        bear_blk_off = next(b for b in txt_mf_manual.split("\n\n") if '"Bear Idol"' in b)
        self.assertTrue(bear_blk_off.startswith("Hide"))

        # v14 -> v20 migration preserves user custom stage edits and removes retired high_value_auto_show
        with tempfile.TemporaryDirectory() as tmp:
            st = KaKaStorage(pathlib.Path(tmp), bundle_root=PROJECT_ROOT)
            v14_cfg = st.build_default_config()
            v14_cfg["version"] = 14
            v14_cfg.pop("high_value_auto_show", None)
            v14_cfg["item_overrides"] = {
                "Regal Shard": {
                    "mode": "stage_select",
                    "stages": {"campaign": True, "endgame": True, "late": False, "speed": False, "mf": False},
                },
                "Carapace Catalyst": {
                    "mode": "stage_select",
                    "stages": {"campaign": True, "endgame": True, "late": True, "speed": True, "mf": True},
                },
                "Bear Idol": {"mode": "fixed_hide"},
            }
            st.save_config(v14_cfg)
            mig = st.load_config()
            self.assertEqual(mig["version"], 48)
            self.assertNotIn("high_value_auto_show", mig)
            # User custom Regal Shard (11000) & Bear Idol (fixed_hide) preserved untouched!
            self.assertTrue(mig["item_overrides"]["Regal Shard"]["stages"]["endgame"])
            self.assertFalse(mig["item_overrides"]["Regal Shard"]["stages"]["late"])
            self.assertEqual(mig["item_overrides"]["Bear Idol"]["mode"], "fixed_hide")
            # Purely redundant no-floor all-True entry cleaned up cleanly
            self.assertNotIn("Carapace Catalyst", mig["item_overrides"])

        # Frontend wiring checks: collapsible group controls on all 3 tables + left live cutoff sidebar
        idx_html = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")
        app_js = (PROJECT_ROOT / "web" / "app.js").read_text(encoding="utf-8")
        for el_id in (
            'id="btnToggleMarketGroups"',
            'id="btnToggleTabletGroups"',
            'id="btnToggleRuleGroups"',
            'id="bulkMarketStagePills"',
            'id="btnBulkMarketStageShow"',
            'id="btnBulkMarketStageHide"',
            'id="bulkMarketFloor"',
            'id="btnBulkMarketResetAuto"',
            'id="marketCutoffSidebar"',
            'id="marketCutoffStageList"',
            'id="btnToggleCutoffSidebar"',
        ):
            self.assertIn(el_id, idx_html)
        self.assertNotIn('id="bulkMarketMode"', idx_html)
        self.assertNotIn('id="bulkMarketStageOp"', idx_html)
        self.assertNotIn('id="chkHvGuardEnabled"', idx_html)
        self.assertNotIn('id="marketCutoffBar"', idx_html)
        self.assertIn('data-group-toggle="market"', app_js)
        self.assertIn('data-group-toggle="tablets"', app_js)
        self.assertIn('data-group-toggle="rules"', app_js)
        self.assertIn('data-mcb-stage-val="', app_js)
        self.assertIn('data-market-reset-auto="', app_js)
        self.assertNotIn('data-cat-cutoff-val="', app_js)
        self.assertNotIn('data-cat-cutoff-apply="', app_js)
        self.assertNotIn('id="discoveryBadges"', idx_html)

    def test_v16_scroll_of_wisdom_uncut_gems_sticky_and_perf(self) -> None:
        """v16 Verification:
        1) Scroll of Wisdom defaults to Campaign-only (10000), preserves AreaLevel < 25 in Campaign,
           hides in Endgame~MF, and respects user toggling Campaign OFF or Endgame ON.
        2) Uncut Skill/Spirit/Support Gems align 100% with Jianxin 5 stages (Skill 1..18=11100,
           Skill 19=11110, Skill 20=11111, Support 1..5=11110, Spirit 1..20=11111); untouched gems
           defer cleanly to base gem rules (rule_0139..0144) while HV-protected or user-toggled gems
           emit exact overrides.
        3) v15 -> v16 migration non-destructively seeds only absent entries without touching user edits.
        4) Dual-layer sticky table headers + lazy select hydration + incremental group toggle wired cleanly.
        """
        from core.models import DEFAULT_MARKET_STAGE_OVERRIDES

        def pat(eng: str) -> str:
            st = DEFAULT_MARKET_STAGE_OVERRIDES[eng]["stages"]
            return "".join("1" if st[k] else "0" for k in ("campaign", "endgame", "late", "speed", "mf"))

        # 1. Default patterns match curated 5-stage gem & scroll defaults
        self.assertEqual(pat("Scroll of Wisdom"), "10000")
        for lvl in range(19, 21):
            self.assertEqual(pat(f"Uncut Skill Gem (Level {lvl})"), "11111")
        for lvl in range(1, 19):
            self.assertEqual(pat(f"Uncut Skill Gem (Level {lvl})"), "11000")
        for lvl in range(18, 21):
            self.assertEqual(pat(f"Uncut Spirit Gem (Level {lvl})"), "11111")
        for lvl in range(4, 18):
            self.assertEqual(pat(f"Uncut Spirit Gem (Level {lvl})"), "11000")
        for lvl in range(1, 6):
            self.assertEqual(pat(f"Uncut Support Gem (Level {lvl})"), "11110")

        # 2. Scroll of Wisdom & Uncut Gem behavior across stages
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        sfx = set(storage.list_sound_files())
        snap = {
            "divine_to_exalted": 600.0,
            "chaos_to_exalted": 35.0,
            "items": [
                {"engname": "Scroll of Wisdom", "item_name": "知识卷轴", "category": "通货", "price_e": 0.01, "price_c": 0.0, "price_d": 0.0},
                {"engname": "Uncut Skill Gem (Level 19)", "item_name": "未切割的技能宝石（等级 19）", "category": "未切割的宝石", "price_e": 40.0, "price_c": 1.14, "price_d": 0.067},
                {"engname": "Uncut Skill Gem (Level 18)", "item_name": "未切割的技能宝石（等级 18）", "category": "未切割的宝石", "price_e": 0.5, "price_c": 0.014, "price_d": 0.001},
                {"engname": "Uncut Spirit Gem (Level 18)", "item_name": "未切割的精魂宝石（等级 18）", "category": "未切割的宝石", "price_e": 20.0, "price_c": 0.57, "price_d": 0.033},
                {"engname": "Uncut Spirit Gem (Level 17)", "item_name": "未切割的精魂宝石（等级 17）", "category": "未切割的宝石", "price_e": 20.0, "price_c": 0.57, "price_d": 0.033},
                {"engname": "Uncut Support Gem (Level 3)", "item_name": "未切割的辅助宝石（等级 3）", "category": "未切割的宝石", "price_e": 5.0, "price_c": 0.14, "price_d": 0.008},
            ],
        }
        camp = next(s for s in cfg["stages"] if s["id"] == "campaign")
        endgame = next(s for s in cfg["stages"] if s["id"] == "endgame")
        late = next(s for s in cfg["stages"] if s["id"] == "late")
        speed = next(s for s in cfg["stages"] if s["id"] == "speed")
        mf = next(s for s in cfg["stages"] if s["id"] == "mf")

        # Campaign default: Scroll of Wisdom & all Uncut Gems Show directly via Market Layer 2B-2
        txt_camp, _ = build_stage_filter_text(camp, cfg, snap, sound_prefix="卡卡音效", available_sounds=sfx)
        scroll_camp_blks = [b for b in txt_camp.split("\n\n") if '"Scroll of Wisdom"' in b]
        self.assertEqual(len(scroll_camp_blks), 1)
        self.assertTrue(scroll_camp_blks[0].startswith("Show # [按阶段显示]"))
        self.assertNotIn("AreaLevel < 25", scroll_camp_blks[0])
        self.assertTrue(next(b for b in txt_camp.split("\n\n") if '"Uncut Skill Gem (Level 18)"' in b).startswith("Show # [按阶段显示]"))
        self.assertTrue(next(b for b in txt_camp.split("\n\n") if '"Uncut Support Gem (Level 3)"' in b).startswith("Show # [按阶段显示]"))

        # Endgame default: Scroll of Wisdom is Hidden; all Uncut Gems still Show
        txt_eg, _ = build_stage_filter_text(endgame, cfg, snap, sound_prefix="卡卡音效", available_sounds=sfx)
        scroll_eg_blks = [b for b in txt_eg.split("\n\n") if '"Scroll of Wisdom"' in b]
        self.assertTrue(scroll_eg_blks and scroll_eg_blks[0].startswith("Hide"))
        self.assertTrue(next(b for b in txt_eg.split("\n\n") if '"Uncut Skill Gem (Level 18)"' in b).startswith("Show # [按阶段显示]"))
        self.assertTrue(next(b for b in txt_eg.split("\n\n") if '"Uncut Spirit Gem (Level 17)"' in b).startswith("Show # [按阶段显示]"))

        # Late/MF default: Skill Lv19+ & Spirit Lv18+ Show; Skill <=18 & Spirit <=17 Hide
        txt_late, _ = build_stage_filter_text(late, cfg, snap, sound_prefix="卡卡音效", available_sounds=sfx)
        self.assertTrue(next(b for b in txt_late.split("\n\n") if '"Uncut Skill Gem (Level 19)"' in b).startswith("Show"))
        self.assertTrue(next(b for b in txt_late.split("\n\n") if '"Uncut Skill Gem (Level 18)"' in b).startswith("Hide"))
        self.assertTrue(next(b for b in txt_late.split("\n\n") if '"Uncut Spirit Gem (Level 18)"' in b).startswith("Show"))
        self.assertTrue(next(b for b in txt_late.split("\n\n") if '"Uncut Spirit Gem (Level 17)"' in b).startswith("Hide"))

        txt_mf, _ = build_stage_filter_text(mf, cfg, snap, sound_prefix="卡卡音效", available_sounds=sfx)
        self.assertNotIn("[高价防漏]", txt_mf)
        gem19_mf_blks = [b for b in txt_mf.split("\n\n") if '"Uncut Skill Gem (Level 19)"' in b]
        self.assertTrue(gem19_mf_blks and gem19_mf_blks[0].startswith("Show # [按阶段显示]"))
        sup3_mf_blks = [b for b in txt_mf.split("\n\n") if '"Uncut Support Gem (Level 3)"' in b]
        self.assertTrue(sup3_mf_blks and sup3_mf_blks[0].startswith("Hide"))

        # User manual toggles take true effect:
        # (a) Turn Scroll of Wisdom OFF in Campaign & ON in Endgame
        cfg["item_overrides"]["Scroll of Wisdom"]["stages"]["campaign"] = False
        cfg["item_overrides"]["Scroll of Wisdom"]["stages"]["endgame"] = True
        # (b) Turn Uncut Skill Gem (Level 18) ON in Speed & Level 19 OFF in MF
        cfg["item_overrides"]["Uncut Skill Gem (Level 18)"]["stages"]["speed"] = True
        cfg["item_overrides"]["Uncut Skill Gem (Level 19)"]["stages"]["mf"] = False

        txt_camp2, _ = build_stage_filter_text(camp, cfg, snap, sound_prefix="卡卡音效", available_sounds=sfx)
        self.assertTrue(next(b for b in txt_camp2.split("\n\n") if '"Scroll of Wisdom"' in b).startswith("Hide"))
        txt_eg2, _ = build_stage_filter_text(endgame, cfg, snap, sound_prefix="卡卡音效", available_sounds=sfx)
        self.assertTrue(next(b for b in txt_eg2.split("\n\n") if '"Scroll of Wisdom"' in b).startswith("Show"))
        txt_spd2, _ = build_stage_filter_text(speed, cfg, snap, sound_prefix="卡卡音效", available_sounds=sfx)
        gem18_spd = next((b for b in txt_spd2.split("\n\n") if '"Uncut Skill Gem (Level 18)"' in b), "")
        self.assertTrue(gem18_spd.startswith("Show # [按阶段显示]"))
        txt_mf2, _ = build_stage_filter_text(mf, cfg, snap, sound_prefix="卡卡音效", available_sounds=sfx)
        gem19_mf2 = next((b for b in txt_mf2.split("\n\n") if '"Uncut Skill Gem (Level 19)"' in b), "")
        self.assertTrue(gem19_mf2.startswith("Hide"))

        # 3. Non-destructive v15 -> v20 migration keeps user edits intact while seeding absent defaults
        with tempfile.TemporaryDirectory() as tmp:
            st = KaKaStorage(pathlib.Path(tmp), bundle_root=PROJECT_ROOT)
            v15_cfg = st.build_default_config()
            v15_cfg["version"] = 15
            v15_cfg["item_overrides"].pop("Scroll of Wisdom", None)
            v15_cfg["item_overrides"].pop("Uncut Skill Gem (Level 18)", None)
            # User explicitly customized Level 19 Skill Gem to all-True -> MUST NOT be overwritten!
            v15_cfg["item_overrides"]["Uncut Skill Gem (Level 19)"] = {
                "mode": "stage_select",
                "stages": {"campaign": True, "endgame": True, "late": True, "speed": True, "mf": True},
            }
            st.save_config(v15_cfg)
            mig = st.load_config()
            self.assertEqual(mig["version"], 48)
            self.assertFalse(mig["item_overrides"]["Scroll of Wisdom"]["stages"]["endgame"])
            self.assertTrue(mig["item_overrides"]["Scroll of Wisdom"]["stages"]["campaign"])
            self.assertFalse(mig["item_overrides"]["Uncut Skill Gem (Level 18)"]["stages"]["speed"])
            self.assertTrue(mig["item_overrides"]["Uncut Skill Gem (Level 19)"]["stages"]["mf"])

        # 4. Frontend sticky headers + lazy dropdown hydration + incremental toggle wiring
        styles_css = (PROJECT_ROOT / "web" / "styles.css").read_text(encoding="utf-8")
        sel_js = (PROJECT_ROOT / "web" / "searchable_select.js").read_text(encoding="utf-8")
        app_js = (PROJECT_ROOT / "web" / "app.js").read_text(encoding="utf-8")
        self.assertIn("top: var(--thead-h, 36px);", styles_css)
        self.assertIn(".group-header-row.collapsed > td", styles_css)
        self.assertIn("setLazyProvider", sel_js)
        self.assertIn("syncNodes", sel_js)
        self.assertIn('data-lazy-options="market-sound"', app_js)
        self.assertIn('data-lazy-options="rule-sound"', app_js)
        self.assertIn("toggleTableGroupInPlace", app_js)
        self.assertIn("getSoundIndex", app_js)

    def test_v17_trade2_exchange_catalog_and_partial_failure_resilience(self) -> None:
        """v17 Full Currency Exchange Coverage + Partial Failure Resilience:
        1) poe.ninja Expedition keeps Thaumaturgic Flux (Level 13..19) under '秘术溶剂' and Breach replaces dead Catalysts.
        2) Official CN Trade2 /api/trade2/data/static fills all missing Currency Exchange items (never overwrites priced items,
           skips 'sep' & Waystones, deduplicates Zarokh Reliquary Key variants onto canonical BaseType).
        3) preserve_cached_items_on_partial_failure keeps previously cached intl_ninja Runes/Omens when a ninja category times out.
        4) Unpriced official catalog items (e.g. Bloodstone of Sevira) emit cleanly in Layer 3 while Liquid Verisium /
           Wombgifts / Thaumaturgic Flux (Level 8..19) defer cleanly to dedicated base rules unless toggled/customized.
        """
        from core.intl_fallback import (
            NINJA_EXCHANGE_CATEGORIES,
            merge_trade2_exchange_catalog_fill_missing,
            parse_cn_trade2_static_exchange,
            preserve_cached_items_on_partial_failure,
        )
        from core.models import DEFAULT_MARKET_STAGE_OVERRIDES

        cat_types = [c[0] for c in NINJA_EXCHANGE_CATEGORIES]
        self.assertIn("Breach", cat_types)
        self.assertNotIn("Catalysts", cat_types)

        # 1. poe.ninja Expedition preserves Thaumaturgic Flux (Level 15) under 秘术溶剂
        exp_payload = {
            "core": {"primary": "divine", "rates": {"exalted": 600.0}},
            "items": [{"id": "f15", "name": "Thaumaturgic Flux (Level 15)", "image": ""}],
            "lines": [{"id": "f15", "primaryValue": 0.05}],
        }
        exp_rows = parse_ninja_exchange_overview(exp_payload, "先祖秘藏", 600.0, 35.0)
        self.assertEqual(len(exp_rows), 1)
        self.assertEqual(exp_rows[0]["engname"], "Thaumaturgic Flux (Level 15)")
        self.assertEqual(exp_rows[0]["item_name"], "秘术溶剂（等级15）")
        self.assertEqual(exp_rows[0]["category"], "先祖秘藏")

        # 2. Official CN Trade2 static parser handles explicit items, Zarokh dedup, Flux/Gem levels, and skips sep/Waystones
        fake_static = {
            "result": [
                {
                    "id": "Forgemarks",
                    "entries": [
                        {"id": "bloodstone-of-sevira", "text": "塞维拉血石", "image": "/gen/image/x.png"},
                    ],
                },
                {
                    "id": "Verisium",
                    "entries": [
                        {"id": "liquid-verisium", "text": "液态维金", "image": "/gen/image/lv.png"},
                    ],
                },
                {
                    "id": "Breach",
                    "entries": [
                        {"id": "sep", "text": ""},
                        {"id": "lavish-wombgift", "text": "丰裕孕育赠礼", "image": "/gen/image/w.png"},
                    ],
                },
                {
                    "id": "Fragments",
                    "entries": [
                        {"id": "against-the-darkness", "text": "扎洛卡的圣物厅钥匙：抗衡黑暗", "image": "/gen/image/z1.png"},
                        {"id": "temporalis", "text": "扎洛卡的圣物厅钥匙：时空之肌", "image": "/gen/image/z2.png"},
                        {"id": "runic-splinter", "text": "符文碎片", "image": "/gen/image/rs.png"},
                    ],
                },
                {
                    "id": "Expedition",
                    "entries": [
                        {"id": "thaumaturgic-flux-8", "text": "秘术溶剂（等级8）", "image": "/gen/image/f8.png"},
                    ],
                },
                {
                    "id": "Waystones",
                    "entries": [{"id": "waystone-15", "text": "引路石（ 15 阶）", "image": "/gen/image/ws.png"}],
                },
            ]
        }
        storage = KaKaStorage(PROJECT_ROOT)
        cat_items = parse_cn_trade2_static_exchange(fake_static, base_items_catalog=storage.load_base_items_catalog())
        cat_by_en = {x["engname"]: x for x in cat_items}
        self.assertIn("Bloodstone of Sevira", cat_by_en)
        self.assertEqual(cat_by_en["Bloodstone of Sevira"]["item_name"], "塞维拉血石")
        self.assertEqual(cat_by_en["Bloodstone of Sevira"]["icon"], "https://poe.game.qq.com/gen/image/x.png")
        self.assertEqual(cat_by_en["Bloodstone of Sevira"]["category"], "征服者")
        self.assertIn("Lavish Wombgift", cat_by_en)
        self.assertEqual(cat_by_en["Lavish Wombgift"]["category"], "裂隙")
        self.assertIn("Thaumaturgic Flux (Level 8)", cat_by_en)
        self.assertEqual(cat_by_en["Thaumaturgic Flux (Level 8)"]["category"], "先祖秘藏")
        self.assertIn("Zarokh's Reliquary Key", cat_by_en)
        self.assertEqual(cat_by_en["Zarokh's Reliquary Key"]["item_name"], "扎洛卡的圣物厅钥匙")
        self.assertNotIn("Waystone (Tier 15)", cat_by_en)

        # 3. Partial timeout resilience preserves cached intl_ninja Runes when fresh snapshot dropped them
        fresh_snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)
        prev_cache = {
            "items": [
                {
                    "engname": "Lesser Body Rune",
                    "item_name": "低阶体魄符文",
                    "category": "符文",
                    "price_e": 0.5,
                    "price_c": 0.014,
                    "price_d": 0.0008,
                    "source": "intl_ninja",
                    "confidence": "intl_fallback",
                }
            ]
        }
        preserved_snap, p_cnt = preserve_cached_items_on_partial_failure(fresh_snap, prev_cache)
        self.assertEqual(p_cnt, 1)
        p_by_en = {x["engname"]: x for x in preserved_snap["items"]}
        self.assertEqual(p_by_en["Lesser Body Rune"]["confidence"], "cached_fallback")

        # Merge official CN Trade2 static fills missing items without overwriting priced items
        full_snap, s_added = merge_trade2_exchange_catalog_fill_missing(preserved_snap, cat_items)
        self.assertGreaterEqual(s_added, 5)

        # 4. Lesser Runes default to Campaign-only (10000); unpriced Vision/Greater Vision Runes align to Jianxin (11100); Flux 8..19 keep 11000
        for r_en in ("Lesser Vision Rune", "Lesser Charging Rune"):
            st_map = DEFAULT_MARKET_STAGE_OVERRIDES[r_en]["stages"]
            self.assertEqual("".join("1" if st_map[k] else "0" for k in ("campaign", "endgame", "late", "speed", "mf")), "10000")
        for r_en in ("Vision Rune", "Greater Vision Rune"):
            st_map = DEFAULT_MARKET_STAGE_OVERRIDES[r_en]["stages"]
            self.assertEqual("".join("1" if st_map[k] else "0" for k in ("campaign", "endgame", "late", "speed", "mf")), "11100")
        for lvl in range(8, 20):
            st_map = DEFAULT_MARKET_STAGE_OVERRIDES[f"Thaumaturgic Flux (Level {lvl})"]["stages"]
            self.assertEqual("".join("1" if st_map[k] else "0" for k in ("campaign", "endgame", "late", "speed", "mf")), "11000")

        # 5. Filter builder emits Bloodstone of Sevira & Thaumaturgic Flux (Level 8) cleanly via Market layers
        cfg = storage.build_default_config()
        sfx = set(storage.list_sound_files())
        mf_stage = next(s for s in cfg["stages"] if s["id"] == "mf")
        txt_mf, _ = build_stage_filter_text(mf_stage, cfg, full_snap, sound_prefix="卡卡音效", available_sounds=sfx)
        self.assertIn('"Bloodstone of Sevira"', txt_mf)
        flux8_mf_blk = next((b for b in txt_mf.split("\n\n") if '"Thaumaturgic Flux (Level 8)"' in b), "")
        self.assertTrue(flux8_mf_blk.startswith("Hide # [按阶段隐藏]"))
        # User toggling Thaumaturgic Flux (Level 8) ON in MF emits explicit Show override with 秘术溶剂.mp3!
        cfg["item_overrides"]["Thaumaturgic Flux (Level 8)"]["stages"]["mf"] = True
        txt_mf2, _ = build_stage_filter_text(mf_stage, cfg, full_snap, sound_prefix="卡卡音效", available_sounds=sfx)
        flux8_mf_show = next((b for b in txt_mf2.split("\n\n") if '"Thaumaturgic Flux (Level 8)"' in b), "")
        self.assertTrue(flux8_mf_show.startswith("Show # [按阶段显示]"))
        self.assertIn("秘术溶剂.mp3", flux8_mf_show)

    def test_v18_jianxin_5stage_exact_alignment_and_classes(self) -> None:
        from core.models import (
            DEFAULT_MARKET_STAGE_OVERRIDES,
            LEGACY_STATIC_MATERIAL_STAGE_OVERRIDES,
            infer_poe2_item_class,
        )

        stage_order = ("campaign", "endgame", "late", "speed", "mf")
        legacy_bits = lambda eng: "".join(
            "1" if LEGACY_STATIC_MATERIAL_STAGE_OVERRIDES[eng]["stages"][k] else "0" for k in stage_order
        )

        # 1. All 19 pure-material entries archived cleanly in LEGACY_STATIC_MATERIAL_STAGE_OVERRIDES
        #    (and cleanly absent from DEFAULT_MARKET_STAGE_OVERRIDES so they follow live cutoffs!)
        self.assertEqual(legacy_bits("Charging Rune"), "11100")
        self.assertNotIn("Charging Rune", DEFAULT_MARKET_STAGE_OVERRIDES)
        for eng in (
            "Fenumus' Rune of Agony",
            "Revered Starlit Ore",
            "Warding Starlit Ore",
            "Jiquani's Soul Core of Quaking",
            "Jiquani's Soul Core of Severing",
            "Jiquani's Soul Core of Radiance",
            "Jiquani's Soul Core of Malediction",
            "Jiquani's Soul Core of Thundering",
            "Jiquani's Soul Core of Targeting",
            "Jiquani's Soul Core of Munitions",
            "Soul Core of Vizoma",
            "Bat Idol",
            "Kulemak's Dominion",
            "Arbiter's Reach",
            "Kalisa's Crescendo",
        ):
            self.assertEqual(legacy_bits(eng), "11110", f"{eng} should exist in LEGACY_STATIC_MATERIAL_STAGE_OVERRIDES")
            self.assertNotIn(eng, DEFAULT_MARKET_STAGE_OVERRIDES)
        # Unpriced static-catalog Omens keep explicit Jianxin 11110 defaults so N/A price never leaves them ON in MF
        for eng in (
            "Omen of Homogenising Coronation",
            "Omen of Homogenising Exaltation",
            "Omen of Corruption",
        ):
            self.assertEqual(legacy_bits(eng), "11110")
            st_map = DEFAULT_MARKET_STAGE_OVERRIDES[eng]["stages"]
            self.assertEqual("".join("1" if st_map[k] else "0" for k in stage_order), "11110")

        # 2. Exact POE2 item Class inference (no alloy/splinter/incubator/pinnacle-key regressions)
        self.assertEqual(infer_poe2_item_class("Vaal Siphoner", "神庙通货"), "Incubators")
        self.assertEqual(infer_poe2_item_class("The Runebinder's Alloy", "合金通货"), "Stackable Currency")
        self.assertEqual(infer_poe2_item_class("The Runefather's Alloy", "合金通货"), "Stackable Currency")
        self.assertEqual(infer_poe2_item_class("Sacred Bloom", "灵核"), "Map Fragments")
        self.assertEqual(infer_poe2_item_class("Idol of Estazunti", "地图碎片"), "Map Fragments")
        self.assertEqual(infer_poe2_item_class("Ancient Rune of Splinters", "符文"), "Augment")
        self.assertEqual(infer_poe2_item_class("Breach Splinter", "地图碎片"), "Stackable Currency")
        self.assertEqual(infer_poe2_item_class("Simulacrum Splinter", "地图碎片"), "Stackable Currency")
        self.assertEqual(infer_poe2_item_class("Breachstone", "地图碎片"), "Breachstone")
        for pk in (
            "Ancient Crisis Fragment",
            "Faded Crisis Fragment",
            "Weathered Crisis Fragment",
            "Sevira's First Signet",
            "Sevira's Second Signet",
            "Sevira's Third Signet",
            "Origin Cradle",
            "Origin Spark",
            "Origin Core",
            "Call of the Shadows",
        ):
            self.assertEqual(infer_poe2_item_class(pk, "地图碎片"), "Pinnacle Keys")

        # 3. Non-destructive v17 -> v20 migration: releases untouched legacy material defaults to live auto,
        #    NEVER overwrites user-customized entries!
        with tempfile.TemporaryDirectory() as td:
            tmp_root = pathlib.Path(td)
            st = KaKaStorage(tmp_root, bundle_root=PROJECT_ROOT)
            v17_cfg = st.build_default_config()
            v17_cfg["version"] = 17
            v17_cfg["item_overrides"]["Fenumus' Rune of Agony"] = {
                "mode": "stage_select",
                "stages": {"campaign": True, "endgame": True, "late": True, "speed": True, "mf": False},
            }
            v17_cfg["item_overrides"]["Charging Rune"] = {
                "mode": "stage_select",
                "stages": {"campaign": True, "endgame": True, "late": False, "speed": False, "mf": True},
            }
            st.save_config(v17_cfg)
            loaded = st.load_config()
            self.assertEqual(loaded["version"], 48)
            # Untouched legacy default Fenumus' Rune of Agony released cleanly to live auto
            self.assertNotIn("Fenumus' Rune of Agony", loaded["item_overrides"])
            # User-customized Charging Rune stays untouched!
            self.assertIn("Charging Rune", loaded["item_overrides"])
            self.assertTrue(loaded["item_overrides"]["Charging Rune"]["stages"]["mf"])
            self.assertFalse(loaded["item_overrides"]["Charging Rune"]["stages"]["late"])

        # 4. Live cutoff evaluation in MF: cheap items (<5E) auto-Hide, pricey items (>=5E) auto-Show!
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        snap = {
            "divine_to_exalted": 700.0,
            "chaos_to_exalted": 50.0,
            "items": [
                {"engname": "Fenumus' Rune of Agony", "item_name": "费努姆斯的痛苦符文", "category": "符文", "price_e": 3.0, "price_c": 0.06},
                {"engname": "Revered Starlit Ore", "item_name": "尊崇星辉矿石", "category": "星辉矿石", "price_e": 2.0, "price_c": 0.04},
                {"engname": "Bat Idol", "item_name": "蝠影雕像", "category": "雕像", "price_e": 12000.0, "price_c": 240.0, "price_d": 17.1},
                {"engname": "Charging Rune", "item_name": "充能符文", "category": "符文", "price_e": 60.0, "price_c": 1.2},
            ],
        }
        mf_stage = next(s for s in cfg["stages"] if s["id"] == "mf")
        txt_mf, _ = build_stage_filter_text(mf_stage, cfg, snap, sound_prefix="卡卡音效")
        blocks = txt_mf.split("\n\n")
        for cheap in ("Fenumus' Rune of Agony", "Revered Starlit Ore"):
            blk = next(b for b in blocks if f'"{cheap}"' in b)
            self.assertTrue(blk.startswith("Hide # [门槛隐藏]"), f"{cheap} (<5E) should Hide in MF")
        for pricey in ("Bat Idol", "Charging Rune"):
            blk = next(b for b in blocks if f'"{pricey}"' in b)
            self.assertTrue(blk.startswith("Show"), f"{pricey} (>=5E) should stay Show via live MF cutoff")

    def test_v19_crest_ordering_category_cutoffs_stage_batch_and_watermark(self) -> None:
        from core.service import KaKaFilterService

        stage_order = ("campaign", "endgame", "late", "speed", "mf")

        # 1. Monotonic live-price ordering on 先驱徽记 across all 5 stages (0E / 0E / 0.5E / 1E / 5E)
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        crest_snap = {
            "divine_to_exalted": 700.0,
            "chaos_to_exalted": 50.0,
            "items": [
                {"engname": "Olroth's Crest of the Sun", "item_name": "奥罗斯的烈日徽记", "category": "先驱徽记", "price_e": 116.0, "price_c": 2.32},
                {"engname": "Vorana's Crest of the Scythe", "item_name": "沃拉娜的镰刀徽记", "category": "先驱徽记", "price_e": 2.79, "price_c": 0.056},
                {"engname": "Uhtred's Crest of the Chalice", "item_name": "乌崔德的圣杯徽记", "category": "先驱徽记", "price_e": 0.82, "price_c": 0.016},
                {"engname": "Medved's Crest of the Circle", "item_name": "梅德韦德的圆环徽记", "category": "先驱徽记", "price_e": 0.25, "price_c": 0.005},
            ],
        }
        crest_bits = {it["engname"]: "" for it in crest_snap["items"]}
        for sid in stage_order:
            st = next(s for s in cfg["stages"] if s["id"] == sid)
            txt, _ = build_stage_filter_text(st, cfg, crest_snap, sound_prefix="卡卡音效")
            blks = txt.split("\n\n")
            for eng in crest_bits:
                blk = next(b for b in blks if f'"{eng}"' in b)
                crest_bits[eng] += "1" if blk.startswith("Show") else "0"
        self.assertEqual(crest_bits["Olroth's Crest of the Sun"], "11111")
        self.assertEqual(crest_bits["Vorana's Crest of the Scythe"], "11110")
        self.assertEqual(crest_bits["Uhtred's Crest of the Chalice"], "11100")
        self.assertEqual(crest_bits["Medved's Crest of the Circle"], "11000")

        # 2. v18 -> v20 migration: releases untouched legacy Vorana/Uhtred Crests cleanly to live auto
        #    and removes retired category_stage_cutoffs / high_value_auto_show
        with tempfile.TemporaryDirectory() as td:
            tmp_root = pathlib.Path(td)
            st = KaKaStorage(tmp_root, bundle_root=PROJECT_ROOT)
            v18_cfg = st.build_default_config()
            v18_cfg["version"] = 18
            v18_cfg["category_stage_cutoffs"] = {"符文": {"mf": {"min_price": 2.0, "min_price_unit": "c"}}}
            v18_cfg["item_overrides"]["Vorana's Crest of the Scythe"] = {
                "mode": "stage_select",
                "stages": {"campaign": True, "endgame": True, "late": False, "speed": False, "mf": False},
            }
            v18_cfg["item_overrides"]["Medved's Crest of the Circle"] = {
                "mode": "stage_select",
                "stages": {"campaign": True, "endgame": True, "late": False, "speed": False, "mf": True},
            }
            st.save_config(v18_cfg)
            mig = st.load_config()
            self.assertEqual(mig["version"], 48)
            self.assertNotIn("category_stage_cutoffs", mig)
            self.assertNotIn("high_value_auto_show", mig)
            # Untouched legacy Vorana released cleanly to live auto
            self.assertNotIn("Vorana's Crest of the Scythe", mig["item_overrides"])
            # User-customized Medved (MF=True!) preserved untouched!
            self.assertTrue(mig["item_overrides"]["Medved's Crest of the Circle"]["stages"]["mf"])

        # 3. Stage CRUD + batch delete (built-in skipped, custom removed & rule/item stage keys cleaned)
        with tempfile.TemporaryDirectory() as td:
            svc = KaKaFilterService(pathlib.Path(td), bundle_root=PROJECT_ROOT)
            c1 = svc.create_stage(name="攻坚A", template_stage_id="speed")
            s1_id = c1["stage"]["id"]
            c2 = svc.create_stage(name="攻坚B", template_stage_id="mf")
            s2_id = c2["stage"]["id"]

            res = svc.delete_stages_batch(["speed", s1_id, s2_id])
            self.assertEqual(set(res["deleted_ids"]), {s1_id, s2_id})
            self.assertEqual(res["skipped_builtin"], ["speed"])
            self.assertEqual(len(res["config"]["stages"]), 6)

        # 4. Frontend wiring: Plan A left unified cutoff sidebar + direct bulk Show/Hide + Stage batch controls
        idx_html = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")
        app_js = (PROJECT_ROOT / "web" / "app.js").read_text(encoding="utf-8")
        for el_id in (
            'id="marketCutoffSidebar"',
            'id="marketCutoffStageList"',
            'id="btnToggleCutoffSidebar"',
            'id="btnBulkMarketStageShow"',
            'id="btnBulkMarketStageHide"',
            'id="btnBulkMarketResetAuto"',
            'id="chkAllStages"',
            'id="stagesBulkBar"',
            'id="btnBulkStageEnable"',
            'id="btnBulkStageDisable"',
            'id="btnBulkStageDelete"',
        ):
            self.assertIn(el_id, idx_html)
        self.assertNotIn('id="discoveryBadges"', idx_html)
        self.assertNotIn('id="hvGuardSection"', idx_html)
        self.assertNotIn('id="marketCutoffBar"', idx_html)
        self.assertNotIn('id="bulkMarketStageOp"', idx_html)
        self.assertIn('data-mcb-stage-val="', app_js)
        self.assertNotIn("getEffectiveCategoryCutoff", app_js)
        self.assertNotIn('data-cat-cutoff-val="', app_js)
        self.assertNotIn('data-cat-cutoff-apply="', app_js)
        self.assertIn("/api/stages/batch-delete", app_js)
        self.assertNotIn("/api/ack-new-items", app_js)

    def test_v20_plan_a_unified_stage_cutoffs_splinter_stack_and_migration(self) -> None:
        """v20 Plan A Unified Live Stage Cutoff Engine + Splinter Stack Protection:
        1) Each stage has 1 clean unified live cutoff (0E / 0E / 0.5E / 1E / 5E) — zero per-category cutoff
           conflicts and zero HV-guard conflicts!
        2) Cheap stackable splinters (e.g. Breach Splinter 0.15E < 5E MF cutoff) emit a
           Show # [碎片堆叠保护] StackSize >= N block BEFORE Hide # [门槛隐藏] so big stacks never vanish,
           while non-splinter cheap items (e.g. Ancient Rune of Splinters) do NOT falsely trigger splinter protection.
        3) Single-item manual stage_select locks (including keeping a 0.2E item Show or hiding a 10D item)
           always outrank the stage cutoff.
        4) v19 -> v20 migration safely removes high_value_auto_show & category_stage_cutoffs, aligns untouched
           endgame/late cutoffs, releases untouched legacy static material overrides to live auto, and preserves
           all user edits (stages, sound, minimap, floor)!
        """
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        self.assertEqual(cfg["version"], 48)
        self.assertNotIn("high_value_auto_show", cfg)
        self.assertNotIn("category_stage_cutoffs", cfg)

        # Verify default unified stage cutoffs: 0E / 0E / 0.5E / 1E / 5E
        by_sid = {s["id"]: s for s in cfg["stages"]}
        self.assertEqual(by_sid["campaign"]["min_price"], 0.0)
        self.assertFalse(by_sid["campaign"]["hide_below_min"])
        self.assertEqual(by_sid["endgame"]["min_price"], 0.0)
        self.assertFalse(by_sid["endgame"]["hide_below_min"])
        self.assertEqual(by_sid["late"]["min_price"], 0.5)
        self.assertTrue(by_sid["late"]["hide_below_min"])
        self.assertEqual(by_sid["speed"]["min_price"], 1.0)
        self.assertTrue(by_sid["speed"]["hide_below_min"])
        self.assertEqual(by_sid["mf"]["min_price"], 5.0)
        self.assertTrue(by_sid["mf"]["hide_below_min"])

        # Manual single-item overrides beat stage cutoffs in BOTH directions:
        cfg["item_overrides"]["Bear Idol"] = {
            "mode": "stage_select",
            "stages": {"campaign": True, "endgame": True, "late": True, "speed": True, "mf": True},
        }
        cfg["item_overrides"]["Expensive Locked Rune"] = {
            "mode": "stage_select",
            "stages": {"campaign": True, "endgame": True, "late": True, "speed": True, "mf": False},
        }

        snap = {
            "divine_to_exalted": 700.0,
            "chaos_to_exalted": 50.0,
            "items": [
                {"engname": "Breach Splinter", "item_name": "裂隙碎片", "category": "地图碎片", "price_e": 0.15, "price_c": 0.003},
                {"engname": "Simulacrum Splinter", "item_name": "拟像碎片", "category": "地图碎片", "price_e": 0.8, "price_c": 0.016},
                {"engname": "Ancient Rune of Splinters", "item_name": "远古碎片符文", "category": "符文", "price_e": 1.0, "price_c": 0.02},
                {"engname": "High Rune 2C", "item_name": "高价符文", "category": "符文", "price_e": 100.0, "price_c": 2.0},
                {"engname": "Expensive Locked Rune", "item_name": "手动隐藏高价符文", "category": "符文", "price_e": 7000.0, "price_c": 140.0, "price_d": 10.0},
                {"engname": "Cheap Idol", "item_name": "便宜雕像", "category": "雕像", "price_e": 2.0, "price_c": 0.04},
                {"engname": "Good Idol", "item_name": "好雕像", "category": "雕像", "price_e": 10.0, "price_c": 0.2},
                {"engname": "Bear Idol", "item_name": "巨熊雕像", "category": "雕像", "price_e": 0.2, "price_c": 0.004},
            ],
        }
        mf_stage = by_sid["mf"]
        txt_mf, _ = build_stage_filter_text(mf_stage, cfg, snap, sound_prefix="卡卡音效")
        self.assertIn("阶段价格门槛：>= 5 崇高石(E)", txt_mf)
        self.assertNotIn("分类独立门槛", txt_mf)

        blocks = txt_mf.split("\n\n")
        blks_of = lambda eng: [b for b in blocks if f'"{eng}"' in b]

        # 1. Splinter stack protection: Show (StackSize >= N) precedes Hide # [门槛隐藏]
        br_blks = blks_of("Breach Splinter")
        self.assertEqual(len(br_blks), 2)
        self.assertTrue(br_blks[0].startswith("Show # [碎片堆叠保护]"))
        self.assertIn("StackSize >= 10", br_blks[0])
        self.assertTrue(br_blks[1].startswith("Hide # [门槛隐藏]"))

        sim_blks = blks_of("Simulacrum Splinter")
        self.assertEqual(len(sim_blks), 2)
        self.assertTrue(sim_blks[0].startswith("Show # [碎片堆叠保护]"))
        self.assertIn("StackSize >= 7", sim_blks[0])
        self.assertTrue(sim_blks[1].startswith("Hide # [门槛隐藏]"))

        # Ancient Rune of Splinters is an Augment rune (NOT a splinter) -> simple Hide only
        ar_blks = blks_of("Ancient Rune of Splinters")
        self.assertEqual(len(ar_blks), 1)
        self.assertTrue(ar_blks[0].startswith("Hide # [门槛隐藏]"))

        # 2. Normal items & manual overrides
        self.assertTrue(blks_of("High Rune 2C")[0].startswith("Show"))
        self.assertTrue(blks_of("Expensive Locked Rune")[0].startswith("Hide # [按阶段隐藏]"))
        self.assertTrue(blks_of("Cheap Idol")[0].startswith("Hide # [门槛隐藏]"))
        self.assertTrue(blks_of("Good Idol")[0].startswith("Show"))
        self.assertTrue(blks_of("Bear Idol")[0].startswith("Show # [按阶段显示]"))

        # 3. v19 -> v20 safe migration test
        with tempfile.TemporaryDirectory() as td:
            st = KaKaStorage(pathlib.Path(td), bundle_root=PROJECT_ROOT)
            v19_cfg = st.build_default_config()
            v19_cfg["version"] = 19
            v19_cfg["high_value_auto_show"] = {"enabled": True, "min_price": 1.0, "min_price_unit": "c"}
            v19_cfg["category_stage_cutoffs"] = {"符文": {"mf": {"min_price": 2.0, "min_price_unit": "c"}}}
            for s in v19_cfg["stages"]:
                if s["id"] == "endgame":
                    s["min_price"] = 0.5
                    s["hide_below_min"] = False
                elif s["id"] == "late":
                    s["min_price"] = 0.5
                    s["hide_below_min"] = False
            v19_cfg["item_overrides"]["Essence of the Body"] = {
                "mode": "stage_select",
                "stages": {"campaign": True, "endgame": True, "late": True, "speed": False, "mf": False},
            }
            v19_cfg["item_overrides"]["Bear Idol"] = {
                "mode": "stage_select",
                "stages": {"campaign": True, "endgame": True, "late": True, "speed": True, "mf": False},
                "sound_mode": "custom",
                "sound_file": "曼波.mp3",
                "sound_volume": 300,
            }
            v19_cfg["item_overrides"]["Wolf Idol"] = {
                "mode": "stage_select",
                "stages": {"campaign": True, "endgame": False, "late": False, "speed": False, "mf": False},
            }
            st.save_config(v19_cfg)
            mig = st.load_config()
            self.assertEqual(mig["version"], 48)
            self.assertNotIn("high_value_auto_show", mig)
            self.assertNotIn("category_stage_cutoffs", mig)
            mig_st = {s["id"]: s for s in mig["stages"]}
            self.assertEqual(mig_st["endgame"]["min_price"], 0.0)
            self.assertFalse(mig_st["endgame"]["hide_below_min"])
            self.assertEqual(mig_st["late"]["min_price"], 0.5)
            self.assertTrue(mig_st["late"]["hide_below_min"])
            self.assertNotIn("Essence of the Body", mig["item_overrides"])
            self.assertEqual(mig["item_overrides"]["Bear Idol"]["mode"], "auto")
            self.assertEqual(mig["item_overrides"]["Bear Idol"]["sound_file"], "曼波.mp3")
            self.assertNotIn("stages", mig["item_overrides"]["Bear Idol"])
            self.assertEqual(mig["item_overrides"]["Wolf Idol"]["mode"], "stage_select")
            self.assertFalse(mig["item_overrides"]["Wolf Idol"]["stages"]["endgame"])

    def test_v21_strict_pure_price_stage_and_detail_view(self) -> None:
        """v21 Built-in 6th Stage [6].纯价格 (strict_price_currency=True) + Sidebar Stage Detail View:
        1) All currency & materials strictly obey ONLY this stage's single price cutoff (ignoring
           stage_select / fixed_show / fixed_hide / splinter stack protection / Exalted StackSize>=3).
        2) Gear & Base Rules (stage_actions['price_only']) and custom rules (rule_custom_*) stay 100% editable.
        3) Setting cutoff to 0E shows all currency cleanly.
        4) v20 -> v21 migration non-destructively inserts [6].纯价格 without overwriting user edits.
        5) Frontend wires Detail buttons, Stage Detail Banner, and locked strict-price currency pills.
        """
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        po_stage = next((s for s in cfg["stages"] if s["id"] == "price_only"), None)
        self.assertIsNotNone(po_stage)
        self.assertEqual(po_stage["order"], 6)
        self.assertEqual(po_stage["filename"], "卡卡过滤[6].纯价格.filter")
        self.assertTrue(po_stage["strict_price_currency"])
        self.assertEqual(po_stage["min_price"], 1.0)
        self.assertEqual(po_stage["min_price_unit"], "c")

        # Try forcing cheap currency Show via fixed_show & stage_select, AND expensive currency Hide via fixed_hide!
        cfg["item_overrides"]["Orb of Chance"] = {
            "mode": "stage_select",
            "stages": {"campaign": True, "endgame": True, "late": True, "speed": True, "mf": True, "price_only": True},
        }
        cfg["item_overrides"]["Cheap Pinned Orb"] = {"mode": "fixed_show", "tier_id": "tier_d1"}
        cfg["item_overrides"]["Divine Orb"] = {"mode": "fixed_hide"}

        # Add a custom equipment rule targeting price_only=Show
        cfg["rules"].append(
            {
                "id": "rule_custom_po_wand",
                "order": 999,
                "section": "自定义规则",
                "title": "纯价格自选决斗法杖",
                "action": "Show",
                "price_mode": "stage_default",
                "classes": ["Wands"],
                "base_types": ["Dueling Wand"],
                "base_type_exact": True,
                "extra_conditions": ["ItemLevel >= 82"],
                "stage_actions": {
                    "campaign": "Hide",
                    "endgame": "Hide",
                    "late": "Hide",
                    "speed": "Hide",
                    "mf": "Hide",
                    "price_only": "Show",
                },
                "text_color": "255 255 255",
                "border_color": "255 255 255",
                "background_color": "200 40 40 255",
                "font_size": 45,
            }
        )

        snap = {
            "divine_to_exalted": 700.0,
            "chaos_to_exalted": 50.0,
            "items": [
                {"engname": "Divine Orb", "item_name": "神圣石", "category": "通货仓库", "price_e": 700.0, "price_c": 14.0, "price_d": 1.0},
                {"engname": "Chaos Orb", "item_name": "混沌石", "category": "通货仓库", "price_e": 50.0, "price_c": 1.0, "price_d": 0.07},
                {"engname": "Orb of Chance", "item_name": "机会石", "category": "通货仓库", "price_e": 5.0, "price_c": 0.1},
                {"engname": "Vaal Orb", "item_name": "瓦尔宝珠", "category": "通货仓库", "price_e": 15.0, "price_c": 0.3},
                {"engname": "Exalted Orb", "item_name": "崇高石", "category": "通货仓库", "price_e": 1.0, "price_c": 0.02},
                {"engname": "Breach Splinter", "item_name": "裂隙碎片", "category": "地图碎片", "price_e": 0.2, "price_c": 0.004},
                {"engname": "Cheap Pinned Orb", "item_name": "测试便宜锁定石", "category": "通货仓库", "price_e": 2.0, "price_c": 0.04},
                {"engname": "Unpriced Mystery Orb", "item_name": "暂无报价测试石", "category": "通货仓库", "source": "trade2_cn_static", "price_e": None, "price_d": None},
            ],
        }
        txt_po, _ = build_stage_filter_text(po_stage, cfg, snap, sound_prefix="卡卡音效")
        self.assertIn("纯价格强制模式", txt_po)
        self.assertNotIn("[固定显示]", txt_po)
        self.assertNotIn("[固定隐藏]", txt_po)
        self.assertNotIn("[按阶段显示]", txt_po)
        self.assertNotIn("[碎片堆叠保护]", txt_po)
        self.assertNotIn("[堆叠优先]", txt_po)

        blocks = txt_po.split("\n\n")
        blks_of = lambda eng: [b for b in blocks if f'"{eng}"' in b]
        # >= 1C (50E) strictly Shown (even Divine Orb that had fixed_hide in item_overrides!)
        self.assertTrue(blks_of("Divine Orb")[0].startswith("Show"))
        self.assertTrue(blks_of("Chaos Orb")[0].startswith("Show"))
        # < 1C (50E) or unpriced strictly Hidden (even Orb of Chance, Vaal Orb, Cheap Pinned Orb, Breach Splinter, Exalted Orb!)
        for cheap in ("Orb of Chance", "Vaal Orb", "Exalted Orb", "Breach Splinter", "Cheap Pinned Orb", "Unpriced Mystery Orb"):
            b_list = blks_of(cheap)
            self.assertEqual(len(b_list), 1, f"{cheap} should appear once in pure-price filter")
            self.assertTrue(b_list[0].startswith("Hide # [纯价格门槛隐藏]"), f"{cheap} must strictly hide in pure-price:\n{b_list[0]}")

        # Custom equipment rule & built-in gear rules work normally in price_only!
        self.assertIn("Show # [自定义规则] 纯价格自选决斗法杖", txt_po)
        self.assertIn("Show # 双瓦传奇", txt_po)
        # Toggling the custom rule OFF for price_only switches it to Hide cleanly
        cfg["rules"][-1]["stage_actions"]["price_only"] = "Hide"
        txt_po_off, _ = build_stage_filter_text(po_stage, cfg, snap, sound_prefix="卡卡音效")
        self.assertIn("Hide # [自定义规则] 纯价格自选决斗法杖", txt_po_off)

        # Setting price_only cutoff to 0E shows all currency cleanly!
        po_zero = {**po_stage, "min_price": 0.0, "hide_below_min": False}
        txt_po0, _ = build_stage_filter_text(po_zero, cfg, snap, sound_prefix="卡卡音效")
        for eng in ("Orb of Chance", "Exalted Orb", "Breach Splinter"):
            self.assertTrue(next(b for b in txt_po0.split("\n\n") if f'"{eng}"' in b).startswith("Show"))

        # v20 -> v21 non-destructive migration
        with tempfile.TemporaryDirectory() as td:
            st = KaKaStorage(pathlib.Path(td), bundle_root=PROJECT_ROOT)
            v20_cfg = st.build_default_config()
            v20_cfg["version"] = 20
            v20_cfg["stages"] = [s for s in v20_cfg["stages"] if s["id"] != "price_only"]
            v20_cfg["stages"][3]["min_price"] = 3.5  # custom speed cutoff
            for r in v20_cfg["rules"]:
                if isinstance(r.get("stage_actions"), dict):
                    r["stage_actions"].pop("price_only", None)
            st.save_config(v20_cfg)
            mig = st.load_config()
            self.assertEqual(mig["version"], 48)
            self.assertEqual(len(mig["stages"]), 6)
            self.assertEqual(mig["stages"][3]["min_price"], 3.5)
            self.assertEqual(mig["stages"][5]["id"], "price_only")
            self.assertTrue(mig["stages"][5]["strict_price_currency"])
            self.assertTrue(all("price_only" in (r.get("stage_actions") or {}) for r in mig["rules"]))

        # Frontend wiring checks
        idx_html = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")
        app_js = (PROJECT_ROOT / "web" / "app.js").read_text(encoding="utf-8")
        for el_id in (
            'id="marketStageDetailBar"',
            'id="sdbTabHidden"',
            'id="sdbTabShown"',
            'id="sdbTabAll"',
            'id="btnCloseStageDetail"',
        ):
            self.assertIn(el_id, idx_html)
        self.assertIn('data-mcb-stage-detail="', app_js)
        self.assertIn("isStrictPriceStage", app_js)
        self.assertIn("strict-locked", app_js)

    def test_v22_shard_sound_suffix_scroll_campaign_and_lesser_runes(self) -> None:
        """v22 Accuracy & Completeness Fixes:
        1) Shards ('富豪石碎片'/'蜕变石碎片'/'巧匠石碎片') MUST NOT falsely play full-orb voices ('富豪石.mp3' etc.),
           while exact-match '机会石碎片' -> '机会石碎片.mp3' and suffix families ('*圣物厅钥匙', '*献祭宝珠', '*精魂宝石') still match.
        2) Scroll of Wisdom stays Shown throughout Campaign (no AreaLevel < 25 cutoff) and Hides in Endgame+.
        3) All 15 Lesser Runes use authentic official Tencent CN names ('次级XX符文', zero '低阶*') and default
           to Campaign-only (10000); official CN Trade2 static calibrates intl_ninja names (Reliquary Keys, Essences, Runes).
        """
        from core.filter_builder import _build_base_sound_map, _build_base_sound_patterns, _pick_sound_for_item
        from core.intl_fallback import merge_trade2_exchange_catalog_fill_missing
        from core.models import DEFAULT_MARKET_STAGE_OVERRIDES
        from core.zh_names import translate_item_name_zh

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        sfx = set(storage.list_sound_files())
        bsm = _build_base_sound_map(cfg["rules"])
        pats = _build_base_sound_patterns(cfg["rules"])
        tier_low = next(t for t in cfg["price_tiers"] if t["id"] == "tier_low")

        # 1. Shard sound matching: NO full-orb false matches!
        for eng, zh in (
            ("Regal Shard", "富豪石碎片"),
            ("Transmutation Shard", "蜕变石碎片"),
            ("Artificer's Shard", "巧匠石碎片"),
        ):
            sf, _ = _pick_sound_for_item(
                {"engname": eng, "item_name": zh, "category": "通货仓库", "price_e": 0.05},
                tier_low, bsm, 5, available_sounds=sfx, item_override=None, base_sound_patterns=pats,
            )
            self.assertEqual(sf, "", f"{zh} must NOT falsely match full-orb sound, got {sf!r}")

        # Exact match 机会石碎片 + suffix matches 圣物厅钥匙 / 献祭宝珠 still work!
        for eng, zh, cat, exp in (
            ("Chance Shard", "机会石碎片", "通货仓库", "机会石碎片.mp3"),
            ("Xesht's Reliquary Key", "薛斯的圣物厅钥匙", "地图碎片", "圣物厅钥匙.mp3"),
            ("Yaomac's Orb of Sacrifice", "约马克之献祭宝珠", "通货仓库", "献祭宝珠.mp3"),
        ):
            sf, _ = _pick_sound_for_item(
                {"engname": eng, "item_name": zh, "category": cat, "price_e": 1.0},
                tier_low, bsm, 5, available_sounds=sfx, item_override=None, base_sound_patterns=pats,
            )
            self.assertEqual(sf, exp)

        # 2. All 15 Lesser Runes use official CN '次级*符文' names and default to Campaign-only (10000)
        lesser_runes_expected = {
            "Lesser Desert Rune": "次级沙漠符文",
            "Lesser Glacial Rune": "次级冰川符文",
            "Lesser Storm Rune": "次级风暴符文",
            "Lesser Iron Rune": "次级钢铁符文",
            "Lesser Body Rune": "次级身躯符文",
            "Lesser Mind Rune": "次级心灵符文",
            "Lesser Rebirth Rune": "次级重生符文",
            "Lesser Inspiration Rune": "次级启迪符文",
            "Lesser Stone Rune": "次级磐石符文",
            "Lesser Robust Rune": "次级健壮符文",
            "Lesser Adept Rune": "次级行家符文",
            "Lesser Resolve Rune": "次级坚毅符文",
            "Lesser Ward Rune": "次级结界符文",
            "Lesser Charging Rune": "次级充能符文",
            "Lesser Vision Rune": "次级幻象符文",
        }
        stage_order = ("campaign", "endgame", "late", "speed", "mf")
        for eng, expected_zh in lesser_runes_expected.items():
            self.assertEqual(translate_item_name_zh(eng), expected_zh)
            self.assertIn(eng, DEFAULT_MARKET_STAGE_OVERRIDES)
            bits = "".join("1" if DEFAULT_MARKET_STAGE_OVERRIDES[eng]["stages"][k] else "0" for k in stage_order)
            self.assertEqual(bits, "10000", f"{eng} should be Campaign-only (10000)")

        # 3. Official CN Reliquary Keys & Essences translations
        self.assertEqual(translate_item_name_zh("Xesht's Reliquary Key"), "薛斯的圣物厅钥匙")
        self.assertEqual(translate_item_name_zh("The Trialmaster's Reliquary Key"), "试炼使者的圣物厅钥匙")
        self.assertEqual(translate_item_name_zh("Ritualistic Reliquary Key"), "仪式的圣物厅钥匙")
        self.assertEqual(translate_item_name_zh("Tangmazu's Reliquary Key"), "唐玛祖的圣物厅钥匙")
        self.assertEqual(translate_item_name_zh("Olroth's Reliquary Key"), "欧罗什的圣物厅钥匙")
        self.assertEqual(translate_item_name_zh("The Arbiter's Reliquary Key"), "仲裁官的圣物厅钥匙")
        self.assertEqual(translate_item_name_zh("Zarokh's Reliquary Key"), "扎洛卡的圣物厅钥匙")
        self.assertEqual(translate_item_name_zh("Lesser Essence of the Body"), "次级身躯精华")
        self.assertEqual(translate_item_name_zh("Greater Essence of Flames"), "强效烈焰精华")

        # 4. merge_trade2_exchange_catalog_fill_missing calibrates intl_ninja item names to official CN
        snap_before = {
            "items": [
                {"engname": "Lesser Iron Rune", "item_name": "低阶钢铁符文", "category": "符文", "source": "intl_ninja", "price_e": 20.0},
            ],
            "categories": ["符文"],
        }
        cat_cn = [
            {"engname": "Lesser Iron Rune", "item_name": "次级钢铁符文", "category": "符文", "source": "trade2_cn_static", "icon": "https://poe.game.qq.com/x.png"},
        ]
        merged, _ = merge_trade2_exchange_catalog_fill_missing(snap_before, cat_cn)
        self.assertEqual(merged["items"][0]["item_name"], "次级钢铁符文")
        # 5. All 19 Lesser Essences default to 11000 (Show in Campaign/Endgame only, Hide in Late/Speed/MF!)
        lesser_ess_keys = [k for k in DEFAULT_MARKET_STAGE_OVERRIDES if k.startswith("Lesser Essence of ")]
        self.assertEqual(len(lesser_ess_keys), 19)
        for le in lesser_ess_keys:
            bits = "".join("1" if DEFAULT_MARKET_STAGE_OVERRIDES[le]["stages"][k] else "0" for k in stage_order)
            self.assertEqual(bits, "11000", f"{le} should hide in Late, Speed & MF (11000)")

    def test_v25_audio_priority_and_stage_alignment(self) -> None:
        """v25 fixes:
        1) KNOWN_ITEM_SOUNDS (e.g. Liquid Verisium -> 卓越维金.mp3) takes priority over Track-A category sound (合金.mp3).
        2) CATEGORY_DEFAULT_SOUNDS['先驱徽记'] uses 传奇维金.mp3 instead of 先驱石板.mp3.
        3) v24 -> v25 non-destructive migration updates untouched Lesser Essences (11100 -> 11000) while preserving
           user-customized stage patterns, and seeds Jianxin-aligned defaults for unpriced static Runes/Omens.
        """
        from core.filter_builder import _build_base_sound_map, _build_base_sound_patterns, _pick_sound_for_item
        from core.models import CATEGORY_DEFAULT_SOUNDS

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        sfx = set(storage.list_sound_files())
        bsm = _build_base_sound_map(cfg["rules"])
        pats = _build_base_sound_patterns(cfg["rules"])
        tier_low = next(t for t in cfg["price_tiers"] if t["id"] == "tier_low")

        # 1. Liquid Verisium resolves to 卓越维金.mp3 (not 合金.mp3)
        sf_lv, _ = _pick_sound_for_item(
            {"engname": "Liquid Verisium", "item_name": "液态维金", "category": "合金通货", "price_e": None},
            tier_low, bsm, 5, available_sounds=sfx, item_override=None, base_sound_patterns=pats,
        )
        self.assertEqual(sf_lv, "卓越维金.mp3")

        # 2. 先驱徽记 category default sound is 传奇维金.mp3 across all 5 levels
        for lvl, fname in CATEGORY_DEFAULT_SOUNDS["先驱徽记"].items():
            self.assertEqual(fname, "传奇维金.mp3", f"先驱徽记[{lvl}] should be 传奇维金.mp3")

        # 3. Non-destructive v24 -> v25 migration
        with tempfile.TemporaryDirectory() as td:
            st = KaKaStorage(pathlib.Path(td), bundle_root=PROJECT_ROOT)
            v24_cfg = st.build_default_config()
            v24_cfg["version"] = 24
            # Simulate old v24 default (11100) on Lesser Essence of Abrasion, and user custom (10000) on Haste
            v24_cfg["item_overrides"]["Lesser Essence of Abrasion"] = {
                "mode": "stage_select",
                "stages": {"campaign": True, "endgame": True, "late": True, "speed": False, "mf": False},
            }
            v24_cfg["item_overrides"]["Lesser Essence of Haste"] = {
                "mode": "stage_select",
                "stages": {"campaign": True, "endgame": False, "late": False, "speed": False, "mf": False},
            }
            for k in (
                "Vision Rune",
                "Greater Vision Rune",
                "Omen of Homogenising Coronation",
                "Omen of Homogenising Exaltation",
                "Omen of Corruption",
            ):
                v24_cfg["item_overrides"].pop(k, None)
            st.save_config(v24_cfg)

            mig = st.load_config()
            self.assertEqual(mig["version"], 48)
            # Untouched 11100 -> 11000
            self.assertFalse(mig["item_overrides"]["Lesser Essence of Abrasion"]["stages"]["late"])
            self.assertTrue(mig["item_overrides"]["Lesser Essence of Abrasion"]["stages"]["endgame"])
            # User-customized 10000 preserved!
            self.assertFalse(mig["item_overrides"]["Lesser Essence of Haste"]["stages"]["endgame"])
            # Unpriced static defaults seeded cleanly
            self.assertFalse(mig["item_overrides"]["Vision Rune"]["stages"]["speed"])
            self.assertFalse(mig["item_overrides"]["Greater Vision Rune"]["stages"]["speed"])
            self.assertFalse(mig["item_overrides"]["Omen of Corruption"]["stages"]["mf"])

    def test_v26_ingame_15_categories_and_icon_repairs(self) -> None:
        """v26 In-game 15 Currency Exchange Categories + Icon Auto-Repair:
        1) All market items map cleanly to the exact 15 POE2 CN in-game Currency Exchange tabs in exact game order.
        2) Voice category & POE2 Class inference remain 100% preserved across the 15 new tabs.
        3) decode_trade2_static_icon decodes Trade2 /gen/image/<b64>/... into cdn.poe2db.tw primary + qq fallback,
           and repairs broken /Art/2DItems/Currency/QuestItems/ (e.g. Shattered Triskelion) paths automatically.
        """
        from core.filter_builder import _build_base_sound_map, _build_base_sound_patterns, _pick_sound_for_item
        from core.intl_fallback import decode_trade2_static_icon
        from core.models import EXCHANGE_CATEGORY_ORDER, infer_poe2_item_class, normalize_exchange_category

        # 1. Exact 15 in-game category placements (verified against all 9 client screenshots)
        expected_cats = {
            ("Divine Orb", "通货仓库"): "通货",
            ("Cryptic Key", "通货仓库"): "通货",
            ("Lesser Essence of Abrasion", "精华"): "精华",
            ("Simulacrum", "地图碎片"): "惊悸迷雾",
            ("Diluted Liquid Greed", "液化情感"): "惊悸迷雾",
            ("Raven's Reflection", "地图碎片"): "惊悸迷雾",
            ("Raven-Touched Shard", "渡鸦之触"): "惊悸迷雾",
            ("Breachstone", "地图碎片"): "裂隙",
            ("Breachlord Sac", "地图碎片"): "裂隙",
            ("Lavish Wombgift", "孕育赠礼"): "裂隙",
            ("Flesh Catalyst", "催化剂"): "裂隙",
            ("Ancient Jawbone", "深渊通货"): "深渊",
            ("Tecrod's Gaze", "凝视"): "深渊",
            ("Omen of Abyssal Echoes", "预兆"): "深渊",
            ("Omen of Light", "预兆"): "深渊",
            ("Omen of Dextral Necromancy", "预兆"): "深渊",
            ("Kulemak's Invitation", "地图碎片"): "深渊",
            ("Vaal Cultivation Orb", "神庙通货"): "阿兹里神庙",
            ("Yaomac's Orb of Sacrifice", "通货仓库"): "阿兹里神庙",
            ("Jiquani's Thesis", "圣典"): "阿兹里神庙",
            ("Guatelitzi's Thesis", "圣典"): "阿兹里神庙",
            ("Xesht's Reliquary Key", "地图碎片"): "碎片",
            ("Call of the Shadows", "地图碎片"): "碎片",
            ("Origin Cradle", "地图碎片"): "碎片",
            ("Emergent Vigour", "符文"): "符文",
            ("Serle's Triumph", "符文"): "符文",
            ("Omen of Gambling", "预兆"): "驱灵仪式",
            ("Sacred Bloom", "灵核"): "驱灵仪式",
            ("Head of the King", "地图碎片"): "驱灵仪式",
            ("An Audience with the King", "地图碎片"): "驱灵仪式",
            ("Soul Core of Tacati", "灵核"): "灵核",
            ("Bat Idol", "雕像"): "雕像",
            ("Carved Majesty", "雕像"): "雕像",
            ("Uncut Skill Gem (Level 20)", "技能宝石"): "未切割的宝石",
            ("Thaumaturgic Flux (Level 5)", "秘术溶剂"): "先祖秘藏",
            ("Thaumaturgic Flux (Level 8)", "秘术溶剂"): "先祖秘藏",
            ("Shattered Triskelion", "合金通货"): "先祖秘藏",
            ("The Triskelion Reforged", "地图碎片"): "先祖秘藏",
            ("Liquid Verisium", "合金通货"): "先祖秘藏",
            ("The Runefather's Alloy", "合金通货"): "先祖秘藏",
            ("Starlit Ore", "星辉矿石"): "先祖秘藏",
            ("Aldur's Saga", "预兆"): "先祖秘藏",
            ("Vorana's Crest of the Scythe", "先驱徽记"): "先祖秘藏",
            ("Dialla's Desire", "血脉辅助宝石"): "宝石",
            ("Sovereign Iron", "征服者通货"): "征服者",
            ("Sevira's First Signet", "地图碎片"): "征服者",
            ("Mark of Silas", "征服者通货"): "征服者",
        }
        self.assertEqual(len(EXCHANGE_CATEGORY_ORDER), 15)
        for (eng, raw_cat), exp_cat in expected_cats.items():
            self.assertEqual(normalize_exchange_category(eng, raw_cat), exp_cat, f"{eng} -> {exp_cat}")

        # 2. Voice & Class preservation under the new 15 in-game categories
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        sfx = set(storage.list_sound_files())
        bsm = _build_base_sound_map(cfg["rules"])
        pats = _build_base_sound_patterns(cfg["rules"])
        tier_d1 = next(t for t in cfg["price_tiers"] if t["id"] == "tier_d1")
        tier_low = next(t for t in cfg["price_tiers"] if t["id"] == "tier_low")

        voice_checks = [
            ({"engname": "Flesh Catalyst", "item_name": "血肉催化剂", "category": "裂隙"}, tier_d1, 3, "高价催化剂.mp3"),
            ({"engname": "Breachstone", "item_name": "裂隙石", "category": "裂隙"}, tier_d1, 3, "裂隙石.mp3"),
            ({"engname": "Lavish Wombgift", "item_name": "丰裕孕育赠礼", "category": "裂隙"}, tier_low, 5, "孕育赠礼.mp3"),
            ({"engname": "Thaumaturgic Flux (Level 10)", "item_name": "秘术溶剂（等级10）", "category": "先祖秘藏"}, tier_low, 5, "秘术溶剂.mp3"),
            ({"engname": "Liquid Verisium", "item_name": "液态维金", "category": "先祖秘藏"}, tier_low, 5, "卓越维金.mp3"),
            ({"engname": "Verisium", "item_name": "维金", "category": "先祖秘藏"}, tier_low, 5, ""),
            ({"engname": "Starlit Ore", "item_name": "星辉矿石", "category": "先祖秘藏"}, tier_d1, 3, "高价星辉矿石.mp3"),
            ({"engname": "Dialla's Desire", "item_name": "达拉的渴望", "category": "宝石"}, tier_d1, 3, "高价血脉宝石.mp3"),
            ({"engname": "Tecrod's Gaze", "item_name": "特克罗的凝视", "category": "深渊"}, tier_d1, 3, "高价符文.mp3"),
            ({"engname": "Ancient Jawbone", "item_name": "远古颚骨", "category": "深渊"}, tier_d1, 3, "高价骨骸.mp3"),
        ]
        for it, tr, tidx, exp_sf in voice_checks:
            sf, _ = _pick_sound_for_item(it, tr, bsm, tidx, available_sounds=sfx, item_override=None, base_sound_patterns=pats)
            self.assertEqual(sf, exp_sf, f"{it['item_name']} under {it['category']} should play {exp_sf}")

        self.assertEqual(infer_poe2_item_class("Dialla's Desire", "宝石"), "Support Gem")
        self.assertEqual(infer_poe2_item_class("Shattered Triskelion", "碎片"), "Map Fragments")
        self.assertEqual(infer_poe2_item_class("Emergent Vigour", "符文"), "Augment")

        # 3. Trade2 static icon decoding (cdn.poe2db.tw primary + poe.game.qq.com fallback)
        raw_flux_img = "/gen/image/WzI1LDE0LHsiZiI6IjJESXRlbXMvQ3VycmVuY3kvRXhwZWRpdGlvbjIvRXhwZWRpdGlvbkdlbUN1cnJlbmN5Iiwic2NhbGUiOjEsInJlYWxtIjoicG9lMiJ9XQ/51fec6d0d5/ExpeditionGemCurrency.png"
        prim, fb = decode_trade2_static_icon(raw_flux_img)
        self.assertEqual(prim, "https://cdn.poe2db.tw/image/Art/2DItems/Currency/Expedition2/ExpeditionGemCurrency.webp")
        self.assertEqual(fb, f"https://poe.game.qq.com{raw_flux_img}")

        raw_tris_img = "/gen/image/WzI1LDE0LHsiZiI6IjJESXRlbXMvUXVlc3RJdGVtcy9EYW1hZ2VkS2FsZ3V1cmFuVHJpc2tlbGxpb24iLCJzY2FsZSI6MSwicmVhbG0iOiJwb2UyIn1d/1acf3960cf/DamagedKalguuranTriskellion.png"
        prim_t, _ = decode_trade2_static_icon(raw_tris_img)
        self.assertEqual(prim_t, "https://cdn.poe2db.tw/image/Art/2DItems/QuestItems/DamagedKalguuranTriskellion.webp")

    def test_v27_github_release_updater_and_endpoints(self) -> None:
        """v27 Verification:
        1) APP_VERSION == '0.3.2' and GitHub repo points to KakaWan/POE2_KaKaFilter.
        2) Semver version comparison, asset selection, and allowed GitHub download host security check.
        3) Mocked GitHub Releases API check (200 newer / 200 same / 404 no release yet) and atomic
           archive streaming download into a user-specified custom folder.
        4) Web server exposes app_version in /api/state plus /api/app-update/{status,check,download}.
        """
        import io
        from unittest import mock

        from core.models import APP_VERSION, GITHUB_REPO_NAME, GITHUB_REPO_OWNER
        from core.updater import (
            _is_allowed_download_url,
            check_latest_github_release,
            download_release_archive,
            is_newer_version,
            parse_version_tuple,
            pick_release_download_assets,
        )

        # 1. Version & repository constants
        self.assertEqual(APP_VERSION, "0.4.1")
        self.assertEqual(GITHUB_REPO_OWNER, "KakaWan")
        self.assertEqual(GITHUB_REPO_NAME, "POE2_KaKaFilter")

        # 2. Version comparison & security validation
        self.assertEqual(parse_version_tuple("v0.3.2"), (0, 3, 2))
        self.assertTrue(is_newer_version("v0.3.3", "0.3.2"))
        self.assertTrue(is_newer_version("0.10.0", "0.3.2"))
        self.assertTrue(is_newer_version("1.0.0", "0.3.2"))
        self.assertFalse(is_newer_version("v0.3.2", "0.3.2"))
        self.assertFalse(is_newer_version("0.3.1", "0.3.2"))
        self.assertFalse(is_newer_version("0.2.9", "0.3.2"))

        self.assertTrue(_is_allowed_download_url("https://github.com/KakaWan/POE2_KaKaFilter/releases/download/v0.4.0/KaKaFilter-v0.4.0.zip"))
        self.assertTrue(_is_allowed_download_url("https://objects.githubusercontent.com/github-production-release-asset/foo.zip"))
        self.assertFalse(_is_allowed_download_url("https://evil.example.com/payload.zip"))
        self.assertFalse(_is_allowed_download_url("file:///C:/Windows/System32/cmd.exe"))

        # Asset ranking prefers Windows zip archive
        fake_release_payload = {
            "tag_name": "v0.4.0",
            "name": "KaKa Filter v0.4.0",
            "html_url": "https://github.com/KakaWan/POE2_KaKaFilter/releases/tag/v0.4.0",
            "published_at": "2026-12-30T12:00:00Z",
            "body": "New features and bug fixes",
            "assets": [
                {
                    "name": "checksums.txt",
                    "size": 128,
                    "browser_download_url": "https://github.com/KakaWan/POE2_KaKaFilter/releases/download/v0.4.0/checksums.txt",
                    "content_type": "text/plain",
                },
                {
                    "name": "POE2_KaKaFilter-v0.4.0-win64.zip",
                    "size": 45_000_000,
                    "browser_download_url": "https://github.com/KakaWan/POE2_KaKaFilter/releases/download/v0.4.0/POE2_KaKaFilter-v0.4.0-win64.zip",
                    "content_type": "application/zip",
                },
            ],
        }
        rec, assets = pick_release_download_assets(fake_release_payload)
        self.assertIsNotNone(rec)
        self.assertEqual(rec["name"], "POE2_KaKaFilter-v0.4.0-win64.zip")
        self.assertEqual(len(assets), 2)

        # Fallback to zipball_url when no uploaded assets exist
        rec_src, assets_src = pick_release_download_assets(
            {"tag_name": "v0.4.0", "assets": [], "zipball_url": "https://api.github.com/repos/KakaWan/POE2_KaKaFilter/zipball/v0.4.0"}
        )
        self.assertEqual(rec_src["name"], "POE2_KaKaFilter-v0.4.0.zip")
        self.assertEqual(len(assets_src), 1)

        # 3. Mocked check_latest_github_release & streaming archive download to custom folder
        class _FakeResp:
            def __init__(self, data: bytes, headers: dict[str, str] | None = None) -> None:
                self._buf = io.BytesIO(data)
                self.headers = headers or {"Content-Length": str(len(data))}

            def read(self, n: int = -1) -> bytes:
                return self._buf.read(n)

            def __enter__(self) -> "_FakeResp":
                return self

            def __exit__(self, *args: object) -> None:
                return None

        with mock.patch(
            "urllib.request.urlopen",
            return_value=_FakeResp(json.dumps(fake_release_payload).encode("utf-8")),
        ):
            chk = check_latest_github_release(current_version="0.3.2")
            self.assertTrue(chk["ok"])
            self.assertTrue(chk["has_update"])
            self.assertEqual(chk["latest_version"], "0.4.0")
            self.assertEqual(chk["recommended_asset"]["name"], "POE2_KaKaFilter-v0.4.0-win64.zip")

        with mock.patch(
            "urllib.request.urlopen",
            side_effect=urllib.error.HTTPError(
                "https://api.github.com/repos/KakaWan/POE2_KaKaFilter/releases/latest",
                404,
                "Not Found",
                hdrs=None,
                fp=None,
            ),
        ):
            chk404 = check_latest_github_release(current_version="0.3.2")
            self.assertTrue(chk404["ok"])
            self.assertTrue(chk404["no_release_yet"])
            self.assertFalse(chk404["has_update"])

        import hashlib
        import zipfile

        buf_zip = io.BytesIO()
        with zipfile.ZipFile(buf_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("卡卡过滤_v0.4.0/使用教程.txt", "KaKa Filter v0.4.0 release payload\n" * 50)
        fake_zip_bytes = buf_zip.getvalue()
        fake_zip_sha256 = hashlib.sha256(fake_zip_bytes).hexdigest()
        fake_release_payload["assets"][1]["digest"] = f"sha256:{fake_zip_sha256}"
        fake_release_payload["assets"][1]["size"] = len(fake_zip_bytes)

        with tempfile.TemporaryDirectory() as tmp:
            custom_dir = pathlib.Path(tmp) / "my_custom_updates"
            progress_events: list[tuple[int, int]] = []
            with mock.patch("urllib.request.urlopen", return_value=_FakeResp(fake_zip_bytes)):
                saved, verify_info = download_release_archive(
                    "https://github.com/KakaWan/POE2_KaKaFilter/releases/download/v0.4.0/POE2_KaKaFilter-v0.4.0-win64.zip",
                    custom_dir,
                    "POE2_KaKaFilter-v0.4.0-win64.zip",
                    expected_sha256=fake_zip_sha256,
                    progress_cb=lambda d, t: progress_events.append((d, t)),
                )
            self.assertEqual(saved, custom_dir / "POE2_KaKaFilter-v0.4.0-win64.zip")
            self.assertTrue(saved.is_file())
            self.assertEqual(saved.read_bytes(), fake_zip_bytes)
            self.assertFalse((custom_dir / "POE2_KaKaFilter-v0.4.0-win64.zip.part").exists())
            self.assertEqual(progress_events[-1], (len(fake_zip_bytes), len(fake_zip_bytes)))
            self.assertTrue(verify_info["verified"])
            self.assertEqual(verify_info["sha256"], fake_zip_sha256)
            self.assertIn("SHA-256", verify_info["checks"])
            self.assertIn("ZIP CRC", verify_info["checks"])

            # Bad SHA-256 must fail and leave NO corrupt file on disk
            bad_dir = pathlib.Path(tmp) / "bad_hash_dir"
            with mock.patch("urllib.request.urlopen", side_effect=lambda *a, **kw: _FakeResp(fake_zip_bytes)):
                with self.assertRaises(ValueError):
                    download_release_archive(
                        "https://github.com/KakaWan/POE2_KaKaFilter/releases/download/v0.4.0/POE2_KaKaFilter-v0.4.0-win64.zip",
                        bad_dir,
                        "POE2_KaKaFilter-v0.4.0-win64.zip",
                        expected_sha256="0" * 64,
                        max_retries=1,
                    )
            self.assertFalse((bad_dir / "POE2_KaKaFilter-v0.4.0-win64.zip").exists())

            # Truncated download (Content-Length mismatch) must fail and leave NO broken zip on disk
            trunc_dir = pathlib.Path(tmp) / "trunc_dir"
            with mock.patch(
                "urllib.request.urlopen",
                side_effect=lambda *a, **kw: _FakeResp(
                    fake_zip_bytes[:100],
                    headers={"Content-Length": str(len(fake_zip_bytes))},
                ),
            ):
                with self.assertRaises(OSError):
                    download_release_archive(
                        "https://github.com/KakaWan/POE2_KaKaFilter/releases/download/v0.4.0/POE2_KaKaFilter-v0.4.0-win64.zip",
                        trunc_dir,
                        "POE2_KaKaFilter-v0.4.0-win64.zip",
                        max_retries=1,
                    )
            self.assertFalse((trunc_dir / "POE2_KaKaFilter-v0.4.0-win64.zip").exists())

            # Corrupted ZIP structure (even without expected_sha256) must be caught by ZipFile.testzip()
            corrupt_dir = pathlib.Path(tmp) / "corrupt_zip_dir"
            with mock.patch("urllib.request.urlopen", side_effect=lambda *a, **kw: _FakeResp(b"NOT_A_VALID_ZIP_FILE")):
                with self.assertRaises(ValueError):
                    download_release_archive(
                        "https://github.com/KakaWan/POE2_KaKaFilter/releases/download/v0.4.0/broken.zip",
                        corrupt_dir,
                        "broken.zip",
                        max_retries=1,
                    )
            self.assertFalse((corrupt_dir / "broken.zip").exists())

        # 4. End-to-end Web Server endpoints (/api/state, /api/app-update/status, /api/app-update/check, /api/app-update/download)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = pathlib.Path(tmp) / "proj"
            tmp_root.mkdir()
            srv = create_server(tmp_root, host="127.0.0.1", port=0, idle_timeout_seconds=0, bundle_root=PROJECT_ROOT, auto_shutdown_on_close=False)
            port = srv.server_address[1]
            t_srv = threading.Thread(target=srv.serve_forever, daemon=True)
            t_srv.start()
            try:
                base = f"http://127.0.0.1:{port}"
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                with opener.open(f"{base}/api/state", timeout=5) as r:
                    st = json.loads(r.read().decode("utf-8"))
                self.assertEqual(st["app_version"], "0.4.1")
                self.assertIn("KakaWan/POE2_KaKaFilter", st["github_releases_url"])
                self.assertTrue(st["config"]["app_update"]["auto_check_on_startup"])

                fake_web_release = dict(fake_release_payload, tag_name="v0.5.0", name="KaKa Filter v0.5.0")
                with mock.patch(
                    "core.updater.urllib.request.urlopen",
                    return_value=_FakeResp(json.dumps(fake_web_release).encode("utf-8")),
                ):
                    req = urllib.request.Request(f"{base}/api/app-update/check", data=b"{}", method="POST")
                    with opener.open(req, timeout=5) as r:
                        chk_res = json.loads(r.read().decode("utf-8"))
                    self.assertTrue(chk_res["ok"])
                    self.assertTrue(chk_res["release"]["has_update"])
                    self.assertEqual(chk_res["release"]["latest_version"], "0.5.0")

                dl_target_dir = pathlib.Path(tmp) / "web_dl_dir"
                with mock.patch("core.updater.urllib.request.urlopen", return_value=_FakeResp(fake_zip_bytes)):
                    req_dl = urllib.request.Request(
                        f"{base}/api/app-update/download",
                        data=json.dumps({"download_dir": str(dl_target_dir)}).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    with opener.open(req_dl, timeout=5) as r:
                        dl_res = json.loads(r.read().decode("utf-8"))
                    self.assertTrue(dl_res["ok"])

                    # Poll until background download finishes
                    final_dl = None
                    for _ in range(40):
                        with opener.open(f"{base}/api/app-update/status", timeout=5) as r:
                            st_upd = json.loads(r.read().decode("utf-8"))
                        final_dl = st_upd["state"]["download"]
                        if final_dl["status"] in ("done", "error"):
                            break
                        time.sleep(0.05)
                    self.assertIsNotNone(final_dl)
                    self.assertEqual(final_dl["status"], "done", f"Unexpected download state: {final_dl}")
                    saved_file = dl_target_dir / "POE2_KaKaFilter-v0.4.0-win64.zip"
                    self.assertTrue(saved_file.is_file())
                    self.assertEqual(saved_file.read_bytes(), fake_zip_bytes)
            finally:
                srv.shutdown()
                srv.server_close()

    def test_v28_full_cn_translations_explicit_arealevel_and_rule_notes(self) -> None:
        """v28 Verification:
        1) 0 untranslated items, 0 untranslated uniques, 0 untranslated template BaseTypes, and 0 missing
           POE2 Classes (including Talismans / Traps / Targes) in web/app.js.
        2) All 113 built-in rules in default_template.json carry non-empty plain-language Chinese notes.
        3) rule_0030 (AreaLevel >= 25), rule_0221 (AreaLevel >= 40), and rule_0224 (AreaLevel >= 20)
           carry explicit editable AreaLevel conditions while maintaining 100% trash-gear hiding across stages.
        4) 1-second hover tooltip (#ruleNoteTooltip) & unified stage quick controls wired cleanly.
        """
        import re

        cjk = re.compile(r"[\u4e00-\u9fff]")
        storage = KaKaStorage(PROJECT_ROOT)
        bc = storage.load_base_items_catalog()
        tpl_rules = storage.load_default_rules()
        app_js = (PROJECT_ROOT / "web" / "app.js").read_text(encoding="utf-8")
        idx_html = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")

        # 1. Zero untranslated items & uniques in poe2_base_items.json
        self.assertGreater(len(bc["items"]), 3500)
        self.assertTrue(all(cjk.search(str(it.get("zh") or "")) for it in bc["items"]))
        self.assertTrue(all(cjk.search(str(u.get("u_zh") or "")) for u in bc["uniques"]))
        self.assertTrue(all(cjk.search(str(u.get("zh") or "")) for u in bc["uniques"]))
        self.assertFalse(any(str(u.get("u_en") or "").upper() == "INCOMPLETE" for u in bc["uniques"]))

        # Every class used in default_template.json is translated in POE2_CLASS_CATALOG
        m = re.search(r"const POE2_CLASS_CATALOG = \[([\s\S]*?)\];", app_js)
        self.assertIsNotNone(m)
        mapped_cls = set(re.findall(r'en:\s*"([^"]+)"', m.group(1)))
        for cl in ("Talismans", "Traps", "Targes", "Tower Shields", "Crest Shields", "Flails", "Wombgifts"):
            self.assertIn(cl, mapped_cls)
        tpl_classes = {c for r in tpl_rules for c in (r.get("classes") or [])}
        self.assertEqual(tpl_classes - mapped_cls, set())

        # Every BaseType in default_template.json resolves to a Chinese name
        zh_by_en = {it["en"]: it["zh"] for it in bc["items"] if cjk.search(str(it.get("zh") or ""))}
        pc = storage.load_price_cache() or {}
        for it in pc.get("items") or []:
            if cjk.search(str(it.get("item_name") or "")):
                zh_by_en.setdefault(it["engname"], it["item_name"])
        missing_tpl_bts = sorted({bt for r in tpl_rules for bt in (r.get("base_types") or []) if bt not in zh_by_en})
        self.assertEqual(missing_tpl_bts, [])

        # 2. All built-in rules have plain-language notes and clean titles
        by_id = {r["id"]: r for r in tpl_rules}
        self.assertEqual(len(tpl_rules), 100)
        for r in tpl_rules:
            note = str(r.get("note") or "").strip()
            self.assertTrue(bool(note) and cjk.search(note), f"Rule {r['id']} ({r['title']}) missing Chinese note")
        self.assertEqual(by_id["rule_0165"]["title"], "其余先驱石板")
        self.assertEqual(by_id["rule_0221"]["title"], "魔法装备(40级以上)")
        self.assertEqual(by_id["rule_0224"]["title"], "普通装备(20级以上)")

        # 3. Explicit AreaLevel conditions on rule_0221 / rule_0224 (Scroll of Wisdom moved to Market tab)
        self.assertNotIn("rule_0029", by_id)
        self.assertNotIn("rule_0030", by_id)
        self.assertIn("AreaLevel >= 40", by_id["rule_0221"]["extra_conditions"])
        self.assertIn("AreaLevel >= 20", by_id["rule_0224"]["extra_conditions"])

        # 4. 1s hover tooltip & unified rule editor UI hooks
        self.assertIn('id="ruleNoteTooltip"', idx_html)
        self.assertIn('data-rule-note-target="', app_js)
        self.assertIn("}, 1000);", app_js)
        self.assertIn('data-unified-note="1"', app_js)

        # 5. Speed & MF regular white gear rules require ItemLevel >= 82 while keeping Chance/special bases intact
        for white_rid in ("rule_0186", "rule_0187", "rule_0206"):
            self.assertEqual(
                by_id[white_rid]["stage_conditions"]["speed"],
                ["Rarity Normal", "Corrupted False", "ItemLevel >= 82"],
            )
            self.assertEqual(
                by_id[white_rid]["stage_conditions"]["mf"],
                ["Rarity Normal", "Corrupted False", "ItemLevel >= 82"],
            )
        self.assertEqual(by_id["rule_0191"]["extra_conditions"], ["Rarity Normal", "Corrupted False"])
        self.assertEqual(by_id["rule_0192"]["extra_conditions"], ["Rarity Normal", "ItemLevel = 75"])
        cfg_def = storage.build_default_config()
        for sid in ("speed", "mf"):
            st_obj = next(s for s in cfg_def["stages"] if s["id"] == sid)
            txt_stage, _ = build_stage_filter_text(st_obj, cfg_def, None)
            blk_186 = next(b for b in txt_stage.split("\n\n") if "白装 · 武器" in b)
            blk_206 = next(b for b in txt_stage.split("\n\n") if "白装 · 实用基底底材" in b)
            self.assertIn("ItemLevel >= 82", blk_186)
            self.assertNotIn("ItemLevel >= 81", blk_186)
            self.assertIn("ItemLevel >= 82", blk_206)
            self.assertNotIn("ItemLevel >= 75", blk_206)

    def test_v29_per_stage_rule_condition_rows(self) -> None:
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()

        # 1. Built-in rule with default condition_rows + per-stage stage_condition_rows (including OR branch)
        r_186 = next(r for r in cfg["rules"] if r["id"] == "rule_0186")
        r_186["condition_rows"] = [
            {"logic": "AND", "type": "BaseType", "values": ["Gemini Bow"], "exact": True},
            {"logic": "AND", "type": "Rarity", "values": ["Normal"]},
            {"logic": "AND", "type": "ItemLevel", "op": ">=", "value": 78},
        ]
        r_186["stage_condition_rows"] = {
            "speed": [
                {"logic": "AND", "type": "BaseType", "values": ["Gemini Bow"], "exact": True},
                {"logic": "AND", "type": "Rarity", "values": ["Normal"]},
                {"logic": "AND", "type": "ItemLevel", "op": ">=", "value": 82},
            ],
            "mf": [
                {"logic": "AND", "type": "BaseType", "values": ["Gemini Bow"], "exact": True},
                {"logic": "AND", "type": "Rarity", "values": ["Normal"]},
                {"logic": "AND", "type": "ItemLevel", "op": ">=", "value": 83},
                {"logic": "OR", "type": "BaseType", "values": ["Warmonger Bow"], "exact": True},
                {"logic": "AND", "type": "Quality", "op": ">=", "value": 20},
            ],
        }

        # 2. Custom rule (Layer 2A priority path) with per-stage overrides
        custom_rule = {
            "id": "rule_custom_stage_cond_test",
            "order": 0,
            "section": "自定义规则",
            "title": "分阶段自定义测试底材",
            "action": "Show",
            "price_mode": "stage_default",
            "is_market_linked": False,
            "has_special_conditions": True,
            "classes": [],
            "base_types": ["Heavy Belt"],
            "base_type_exact": True,
            "extra_conditions": ["ItemLevel >= 65"],
            "condition_rows": [
                {"logic": "AND", "type": "BaseType", "values": ["Heavy Belt"], "exact": True},
                {"logic": "AND", "type": "ItemLevel", "op": ">=", "value": 65},
            ],
            "stage_condition_rows": {
                "speed": [
                    {"logic": "AND", "type": "BaseType", "values": ["Heavy Belt"], "exact": True},
                    {"logic": "AND", "type": "ItemLevel", "op": ">=", "value": 84},
                ]
            },
            "stage_actions": {s["id"]: "Show" for s in cfg["stages"]},
            "stage_conditions": {"speed": ["ItemLevel >= 84"]},
            "font_size": 42,
        }
        cfg["rules"].insert(0, custom_rule)

        stages_by_id = {s["id"]: s for s in cfg["stages"]}

        # Endgame inherits default condition_rows (ItemLevel >= 78 for rule_0186, >= 65 for custom)
        txt_end, _ = build_stage_filter_text(stages_by_id["endgame"], cfg, None)
        end_186 = [b for b in txt_end.split("\n\n") if "白装 · 武器" in b]
        self.assertEqual(len(end_186), 1)
        self.assertIn("ItemLevel >= 78", end_186[0])
        end_cust = [b for b in txt_end.split("\n\n") if "分阶段自定义测试底材" in b]
        self.assertEqual(len(end_cust), 1)
        self.assertIn("ItemLevel >= 65", end_cust[0])

        # Speed uses its stage_condition_rows override (ItemLevel >= 82 and >= 84)
        txt_spd, _ = build_stage_filter_text(stages_by_id["speed"], cfg, None)
        spd_186 = [b for b in txt_spd.split("\n\n") if "白装 · 武器" in b]
        self.assertEqual(len(spd_186), 1)
        self.assertIn("ItemLevel >= 82", spd_186[0])
        self.assertNotIn("ItemLevel >= 78", spd_186[0])
        spd_cust = [b for b in txt_spd.split("\n\n") if "分阶段自定义测试底材" in b]
        self.assertEqual(len(spd_cust), 1)
        self.assertIn("ItemLevel >= 84", spd_cust[0])
        self.assertNotIn("ItemLevel >= 65", spd_cust[0])

        # MF expands its OR branch into 2 sibling blocks without affecting other stages
        txt_mf, _ = build_stage_filter_text(stages_by_id["mf"], cfg, None)
        mf_186 = [b for b in txt_mf.split("\n\n") if "白装 · 武器" in b]
        self.assertEqual(len(mf_186), 2)
        self.assertIn("ItemLevel >= 83", mf_186[0])
        self.assertIn("Warmonger Bow", mf_186[1])
        self.assertIn("Quality >= 20", mf_186[1])

        # 3. Stage clone & delete propagate stage_condition_rows cleanly
        import shutil
        from core.service import KaKaFilterService

        with tempfile.TemporaryDirectory() as td:
            svc_root = pathlib.Path(td)
            shutil.copytree(PROJECT_ROOT / "data", svc_root / "data")
            shutil.copytree(PROJECT_ROOT / "assets", svc_root / "assets")
            svc = KaKaFilterService(svc_root)
            svc.storage.save_config(cfg)
            created = svc.create_stage("测试刷图", template_stage_id="mf", short_label="测")
            new_sid = created["stage"]["id"]
            cloned_186 = next(r for r in created["config"]["rules"] if r["id"] == "rule_0186")
            self.assertIn(new_sid, cloned_186.get("stage_condition_rows", {}))
            self.assertEqual(len(cloned_186["stage_condition_rows"][new_sid]), 5)

            deleted = svc.delete_stage(new_sid)
            cleaned_186 = next(r for r in deleted["config"]["rules"] if r["id"] == "rule_0186")
            self.assertNotIn(new_sid, cleaned_186.get("stage_condition_rows", {}))

        # 4. Frontend UI wiring & i18n keys exist
        idx_html = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")
        app_js = (PROJECT_ROOT / "web" / "app.js").read_text(encoding="utf-8")
        i18n_js = (PROJECT_ROOT / "web" / "i18n.js").read_text(encoding="utf-8")
        self.assertIn('id="ruleCondStageSelect"', idx_html)
        for token in (
            'id="condStageTabs"',
            "data-cond-scope",
            "ensureScopeMutable",
            "switchCondScope",
            "stage_condition_rows",
            "ruleCondStageSelect",
            "condBuilderDirtyStages",
            "btnRevertStageCond",
            "rule-cond-card",
            "cond-scope-card",
            "btnCopyStageCond",
            "btnCopySelectAll",
            "data-cb-toggle-chips",
            "data-cb-quick-add",
        ):
            self.assertIn(token, app_js)
        self.assertNotIn('data-cond-scope="__default__"', app_js)
        for key in (
            "tipRuleCondStageSelect",
            "condStageEditHintFmt",
            "condStageEditedHintFmt",
            "btnRevertStageCond",
            "btnCopyStageCond",
            "btnCopySelectAllStages",
        ):
            self.assertIn(key, i18n_js)

    def test_v30_currency_dedup_breach_section_notes_and_category_mgmt(self) -> None:
        import shutil

        from kaka_filter.core.models import KNOWN_ITEM_SOUNDS
        from kaka_filter.core.rule_notes import BUILTIN_RULE_NOTES

        storage = KaKaStorage(PROJECT_ROOT)
        tpl_rules = storage.load_default_rules()
        by_id = {r["id"]: r for r in tpl_rules}

        # 1. Redundant currency & uncut gem rules removed; Breach section separated; Breach jewelry kept in 全局装备
        for removed_id in (
            "rule_0029",
            "rule_0030",
            "rule_0122",
            "rule_0123",
            "rule_0127",
            "rule_0133",
            "rule_0139",
            "rule_0140",
            "rule_0141",
            "rule_0142",
            "rule_0143",
            "rule_0144",
        ):
            self.assertNotIn(removed_id, by_id)
            self.assertNotIn(removed_id, BUILTIN_RULE_NOTES)
        self.assertEqual(by_id["rule_0134"]["section"], "全局配置")
        self.assertEqual(by_id["rule_0134"]["title"], "其它孕育赠礼")
        self.assertEqual(by_id["rule_0202"]["section"], "特定基底")
        self.assertEqual(by_id["rule_0202"]["title"], "裂隙装备")
        self.assertEqual(by_id["rule_0230"]["title"], "未知新物品提醒")
        self.assertEqual(KNOWN_ITEM_SOUNDS.get("Thaumaturgic Flux (Level 18)"), "秘术溶剂.mp3")
        self.assertEqual(KNOWN_ITEM_SOUNDS.get("Thaumaturgic Flux (Level 20)"), "秘术溶剂.mp3")
        for kept_gem_id in ("rule_0145", "rule_0146", "rule_0147"):
            self.assertIn(kept_gem_id, by_id)
            self.assertEqual(by_id[kept_gem_id]["section"], "技能宝石")
        self.assertEqual(KNOWN_ITEM_SOUNDS.get("Uncut Skill Gem (Level 20)"), "超级技能宝石.mp3")
        self.assertEqual(KNOWN_ITEM_SOUNDS.get("Uncut Spirit Gem (Level 20)"), "超级精魂宝石.mp3")
        self.assertEqual(KNOWN_ITEM_SOUNDS.get("Uncut Skill Gem (Level 19)"), "技能宝石.mp3")
        self.assertEqual(KNOWN_ITEM_SOUNDS.get("Uncut Spirit Gem (Level 18)"), "精魂宝石.mp3")
        self.assertEqual(KNOWN_ITEM_SOUNDS.get("Uncut Support Gem (Level 5)"), "辅助宝石.mp3")

        # 2. High-tier Verisium items & Wombgift sound mappings exist in Market cache / KNOWN_ITEM_SOUNDS
        pc = storage.load_price_cache() or {}
        pc_by_en = {str(it.get("engname") or ""): it for it in (pc.get("items") or [])}
        for en, zh in (
            ("Mutated Verisium", "突变维金"),
            ("Corrupted Verisium", "腐化维金"),
            ("Founders Verisium", "先驱维金"),
        ):
            self.assertIn(en, pc_by_en)
            self.assertEqual(pc_by_en[en]["item_name"], zh)
            self.assertEqual(pc_by_en[en]["category"], "先祖秘藏")
        self.assertEqual(KNOWN_ITEM_SOUNDS.get("Exceptional Verisium"), "卓越维金.mp3")
        for wg in (
            "Lavish Wombgift",
            "Ornate Wombgift",
            "Banded Wombgift",
            "Signet Wombgift",
            "Revelatory Wombgift",
        ):
            self.assertEqual(KNOWN_ITEM_SOUNDS.get(wg), "孕育赠礼.mp3")

        # 3. Built-in rule notes contain zero positional phrases ("上方/上一条/上面/位于最底部")
        banned_phrases = ("上方", "上一条", "上面", "位于最底部")
        self.assertEqual(set(BUILTIN_RULE_NOTES.keys()), set(by_id.keys()))
        for rid, note in BUILTIN_RULE_NOTES.items():
            for phrase in banned_phrases:
                self.assertNotIn(phrase, note, f"Rule {rid} note still contains positional phrase '{phrase}': {note}")
            self.assertEqual(by_id[rid].get("note"), note)

        # 4. v27 -> v28 migration prunes untouched redundant rules, moves rule_0134, refreshes stale notes,
        #    and preserves user-customized rules/notes
        with tempfile.TemporaryDirectory() as td:
            tmp_root = pathlib.Path(td)
            shutil.copytree(PROJECT_ROOT / "data", tmp_root / "data")
            st = KaKaStorage(tmp_root)
            cfg_v27 = st.build_default_config()
            cfg_v27["version"] = 27
            cfg_v27["rules"].insert(
                0,
                {
                    "id": "rule_0029",
                    "order": 0,
                    "section": "全局通货",
                    "title": "知识卷轴(等级25)",
                    "base_types": ["Scroll of Wisdom"],
                    "stage_actions": {"campaign": "Show", "endgame": "Hide"},
                },
            )
            cfg_v27["rules"].insert(
                1,
                {
                    "id": "rule_0127",
                    "order": 1,
                    "section": "先祖秘藏",
                    "title": "卓越维金(自定义保留)",
                    "condition_rows": [{"logic": "AND", "type": "BaseType", "values": ["Exceptional Verisium"]}],
                    "stage_actions": {"campaign": "Show"},
                },
            )
            r134 = next(r for r in cfg_v27["rules"] if r["id"] == "rule_0134")
            r134["section"] = "先祖秘藏"
            r134["note"] = "除了上方 5 种孕育赠礼外其余隐藏"
            r165 = next(r for r in cfg_v27["rules"] if r["id"] == "rule_0165")
            r165["note"] = "未在上方石板白名单中的其余石板默认隐藏；若你从上一条删掉..."
            r053 = next(r for r in cfg_v27["rules"] if r["id"] == "rule_0053")
            r053["note"] = "我的自定义双瓦备注"
            st.save_config(cfg_v27)

            mig = st.load_config()
            self.assertEqual(mig["version"], 48)
            mig_by_id = {r["id"]: r for r in mig["rules"]}
            self.assertNotIn("rule_0029", mig_by_id)
            self.assertIn("rule_0127", mig_by_id)  # user-customized preserved
            self.assertEqual(mig_by_id["rule_0134"]["section"], "全局配置")
            self.assertEqual(mig_by_id["rule_0134"]["note"], BUILTIN_RULE_NOTES["rule_0134"])
            self.assertEqual(mig_by_id["rule_0165"]["note"], BUILTIN_RULE_NOTES["rule_0165"])
            self.assertEqual(mig_by_id["rule_0053"]["note"], "我的自定义双瓦备注")

        # 5. Frontend Rule Category Management, Custom Rule Tag & Reset-All custom toggle hooks exist
        idx_html = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")
        app_js = (PROJECT_ROOT / "web" / "app.js").read_text(encoding="utf-8")
        for dom_id in (
            'id="btnManageRuleSections"',
            'id="ruleSectionsModal"',
            'id="bulkRuleSection"',
            'id="btnBulkRuleSection"',
            'id="newRuleSectionInput"',
            'id="ruleSectionsList"',
            'id="confirmModalOptWrap"',
            'id="confirmModalOptChk"',
        ):
            self.assertIn(dom_id, idx_html)
        for token in (
            "getOrderedRuleSections",
            "relocateRuleToSection",
            "moveRuleSectionBlock",
            "renameRuleSection",
            "mergeOrDeleteRuleSection",
            "openRuleSectionsModal",
            'data-unified-section="1"',
            'data-unified-section-new="1"',
            "isCustomRule",
            "tag-custom-rule",
            "delete_custom_rules",
        ):
            self.assertIn(token, app_js)

        # 6. reset_to_defaults supports keeping vs deleting custom rules
        from core.service import KaKaFilterService

        with tempfile.TemporaryDirectory() as td:
            svc_root = pathlib.Path(td)
            shutil.copytree(PROJECT_ROOT / "data", svc_root / "data")
            shutil.copytree(PROJECT_ROOT / "assets", svc_root / "assets")
            svc = KaKaFilterService(svc_root)
            cfg = svc.storage.load_config()
            cfg["custom_rule_sections"] = ["空自定义分类"]
            cfg["rules"].insert(
                0,
                {
                    "id": "rule_custom_keep_me",
                    "is_custom": True,
                    "order": 0,
                    "section": "我的专属底材",
                    "title": "自用底材测试",
                    "action": "Show",
                    "price_mode": "stage_default",
                    "stage_actions": {"campaign": "Show"},
                    "base_types": ["Heavy Belt"],
                },
            )
            svc.storage.save_config(cfg)

            kept = svc.reset_to_defaults(delete_custom_rules=False)
            kept_ids = [r["id"] for r in kept["rules"]]
            self.assertIn("rule_custom_keep_me", kept_ids)
            self.assertEqual(len(kept["rules"]), 101)
            self.assertIn("空自定义分类", kept.get("custom_rule_sections") or [])
            kept_rule = next(r for r in kept["rules"] if r["id"] == "rule_custom_keep_me")
            self.assertIn("mf", kept_rule["stage_actions"])

            wiped = svc.reset_to_defaults(delete_custom_rules=True)
            wiped_ids = [r["id"] for r in wiped["rules"]]
            self.assertNotIn("rule_custom_keep_me", wiped_ids)
            self.assertEqual(len(wiped["rules"]), 100)

        # 7. Scheme B safety guard on rule_0230 ("未知新物品提醒"):
        #    (a) Default price_mode is fixed_show (all stages locked ON in UI)
        #    (b) Always emitted last even if moved to index 0 in config.rules
        #    (c) Never emits a bare Hide block even if forced to stage_default/Hide or fixed_hide
        cfg_b = storage.build_default_config()
        r230 = next(r for r in cfg_b["rules"] if r["id"] == "rule_0230")
        self.assertEqual(r230["price_mode"], "fixed_show")
        self.assertIn("isPinnedLastRule", app_js)
        cfg_b["rules"].remove(r230)
        cfg_b["rules"].insert(0, r230)
        mf_st = next(s for s in cfg_b["stages"] if s["id"] == "mf")
        txt_on, _ = build_stage_filter_text(mf_st, cfg_b, pc)
        self.assertIn("Show # 未知新物品提醒", txt_on)
        self.assertGreater(txt_on.index("Show # 未知新物品提醒"), txt_on.index("Show # 活动通货"))

        r230["price_mode"] = "stage_default"
        r230["stage_actions"]["mf"] = "Hide"
        txt_off, _ = build_stage_filter_text(mf_st, cfg_b, pc)
        self.assertNotIn("Show # 未知新物品提醒", txt_off)
        self.assertNotIn("Hide # 未知新物品提醒", txt_off)
        self.assertIn("[已关闭] 未知新物品提醒", txt_off)

        r230["price_mode"] = "fixed_hide"
        txt_fh, _ = build_stage_filter_text(mf_st, cfg_b, pc)
        self.assertNotIn("Hide # 未知新物品提醒", txt_fh)
        self.assertNotIn("Hide # [固定规则] 未知新物品提醒", txt_fh)
        self.assertIn("[已关闭] 未知新物品提醒", txt_fh)

    def test_v31_restructured_gear_sections_and_socket_salvage(self) -> None:
        import shutil

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        rules = cfg["rules"]
        sections_in_order = []
        for r in rules:
            s = r["section"]
            if not sections_in_order or sections_in_order[-1] != s:
                sections_in_order.append(s)

        # 1. All 7 new gear sections exist in exact top-to-bottom priority order (zero legacy 全局装备)
        self.assertNotIn("全局装备", sections_in_order)
        expected_gear_order = ["特定基底", "卓越装备", "已鉴定词缀", "白装底材", "魔法装备", "稀有装备", "开荒装备"]
        gear_positions = [sections_in_order.index(s) for s in expected_gear_order]
        self.assertEqual(gear_positions, sorted(gear_positions))

        by_id = {r["id"]: r for r in rules}
        # 2. Retired hot-gear catch-all rules removed; all 10 T1/T2 rare archetype rules + socket salvage exist
        for retired in ("rule_0188", "rule_0189", "rule_0190", "rule_0207", "rule_0208", "rule_0216"):
            self.assertNotIn(retired, by_id)
        for rid in ("rule_0301", "rule_0302", "rule_0303", "rule_0311", "rule_0312", "rule_0313", "rule_0314",
                    "rule_0315", "rule_0316", "rule_0317", "rule_0318", "rule_0319", "rule_0320", "rule_0321"):
            self.assertIn(rid, by_id)

        # 3. Socketed salvage rule (带孔装备) Shows in Campaign/Endgame and Hides in Late+, positioned AFTER 品质装备
        sock_r = by_id["rule_0321"]
        self.assertEqual(sock_r["section"], "开荒装备")
        self.assertIn("Sockets >= 1", sock_r["extra_conditions"])
        self.assertEqual(sock_r["stage_actions"]["campaign"], "Show")
        self.assertEqual(sock_r["stage_actions"]["endgame"], "Show")
        self.assertEqual(sock_r["stage_actions"]["late"], "Hide")

        camp_st = next(s for s in cfg["stages"] if s["id"] == "campaign")
        txt_camp, _ = build_stage_filter_text(camp_st, cfg, None)
        self.assertLess(txt_camp.index("Show # 品质装备(普通·换品质材料)"), txt_camp.index("Show # 带孔装备(拆巧匠石碎片)"))
        self.assertLess(txt_camp.index("Show # 军用武器 · 优秀底材"), txt_camp.index("Show # 军用武器 · 其余底材"))

        # 4. v30 -> v31 migration upgrades legacy 全局装备/开荒装备 while preserving user custom rules
        with tempfile.TemporaryDirectory() as td:
            tmp_root = pathlib.Path(td)
            shutil.copytree(PROJECT_ROOT / "data", tmp_root / "data")
            st = KaKaStorage(tmp_root)
            cfg_v30 = st.build_default_config()
            cfg_v30["version"] = 30
            # Simulate legacy 全局装备 rule + a user custom rule inside 全局装备
            cfg_v30["rules"] = [r for r in cfg_v30["rules"] if r["section"] not in expected_gear_order]
            cfg_v30["rules"].insert(
                -1,
                {
                    "id": "rule_0188",
                    "section": "全局装备",
                    "title": "热门装备(普通)",
                    "base_types": ["Gemini Bow"],
                    "stage_actions": {"campaign": "Show"},
                },
            )
            cfg_v30["rules"].insert(
                -1,
                {
                    "id": "rule_custom_my_bow",
                    "is_custom": True,
                    "section": "全局装备",
                    "title": "我自建的弓规则",
                    "base_types": ["Gemini Bow"],
                    "stage_actions": {"campaign": "Show"},
                },
            )
            st.save_config(cfg_v30)
            mig = st.load_config()
            self.assertEqual(mig["version"], 48)
            mig_ids = {r["id"] for r in mig["rules"]}
            self.assertNotIn("rule_0188", mig_ids)
            self.assertIn("rule_custom_my_bow", mig_ids)
            self.assertIn("rule_0311", mig_ids)
            self.assertIn("rule_0321", mig_ids)

    def test_v32_unique_equipment_tab_pricing_and_priority(self) -> None:
        """v32: Dedicated Unique Equipment tab, multi-base pricing aggregation, unified cutoffs & priority."""
        from core.uniques import (
            aggregate_unique_base_items,
            parse_ninja_unique_overview,
            parse_poe2scout_unique_items,
        )

        # 1. Parser & multi-unique shared-BaseType max-price aggregation
        ninja_payload = {
            "lines": [
                {"name": "Headhunter", "baseType": "Heavy Belt", "divineValue": 45.0, "icon": "https://img/hh.png"},
                {"name": "Meginord's Girdle", "baseType": "Heavy Belt", "exaltedValue": 2.0, "icon": "https://img/meg.png"},
                {"name": "Cheap Armour", "baseType": "Leather Vest", "exaltedValue": 0.4},
                {"name": "Corrupted Inflated", "baseType": "Leather Vest", "divineValue": 99.0, "corrupted": True},
            ]
        }
        quotes = parse_ninja_unique_overview(ninja_payload, "饰品", cn_divine_rate=700.0, cn_chaos_rate=50.0)
        self.assertEqual(len(quotes), 3)  # corrupted=True filtered out

        scout_quotes = parse_poe2scout_unique_items(
            {
                "Items": [
                    {"Name": "Astramentis", "Type": "Stellar Amulet", "CurrentPrice": 34663.0},
                    {"Name": "INCOMPLETE", "Type": "Dull Hatchet", "CurrentPrice": 9999.0},
                ]
            },
            "饰品",
            cn_divine_rate=700.0,
            cn_chaos_rate=50.0,
            scout_divine_rate=346.63,
        )
        self.assertEqual(len(scout_quotes), 1)
        self.assertAlmostEqual(scout_quotes[0]["price_d"], 100.0, places=1)
        self.assertAlmostEqual(scout_quotes[0]["price_e"], 70000.0, places=0)

        storage = KaKaStorage(PROJECT_ROOT)
        base_cat = storage.load_base_items_catalog()
        agg = aggregate_unique_base_items(
            base_cat,
            quotes + scout_quotes,
            cn_divine_rate=700.0,
            cn_chaos_rate=50.0,
        )
        self.assertGreater(len(agg), 440)
        # No Tablet uniques should leak into Unique Equipment tab
        self.assertFalse(any(str(x.get("cls") or "").lower() == "tablet" for x in agg))

        by_base = {x["base_en"]: x for x in agg}
        hb = by_base["Heavy Belt"]
        self.assertAlmostEqual(hb["price_d"], 45.0)  # priced by Headhunter, not Meginord's
        self.assertEqual(hb["top_unique_en"], "Headhunter")
        self.assertGreaterEqual(hb["unique_count"], 2)

        lv = by_base["Leather Vest"]
        self.assertAlmostEqual(lv["price_e"], 0.4)

        # 2. Priority & Unified Cutoff + Per-Row Overrides in filter_builder
        cfg = storage.build_default_config()
        self.assertEqual(cfg["version"], 48)
        self.assertEqual(len(cfg["rules"]), 100)
        rule_ids = {r["id"] for r in cfg["rules"]}
        for retired in ("rule_0056", "rule_0058", "rule_0060", "rule_0061", "rule_0062", "rule_0063", "rule_0064", "rule_0065", "rule_0070", "rule_0172", "rule_0180"):
            self.assertNotIn(retired, rule_ids)
        for kept_special in ("rule_0053", "rule_0054", "rule_0055", "rule_0057", "rule_0059"):
            self.assertIn(kept_special, rule_ids)

        snap = {
            "fetched_at_iso": "2027-01-02 15:00:00",
            "divine_to_exalted": 700.0,
            "chaos_to_exalted": 50.0,
            "items": [],
            "unique_items": [hb, lv, by_base["Stellar Amulet"], by_base["Silk Robe"]],
        }
        mf_stage = next(s for s in cfg["stages"] if s["id"] == "mf")  # cutoff 5E
        txt_mf, st_mf = build_stage_filter_text(mf_stage, cfg, snap, sound_prefix="卡卡音效")
        # Special Unique rules MUST appear BEFORE Dynamic Unique blocks!
        self.assertLess(txt_mf.index("Show # 双瓦传奇"), txt_mf.index("传奇装备动态分级"))
        self.assertLess(txt_mf.index("Show # 两孔传奇"), txt_mf.index("传奇装备动态分级"))
        # Headhunter (45D) & Astramentis (80D) & Limited Silk Robe Shown; Leather Vest (0.4E < 5E) Hidden!
        self.assertEqual(st_mf["uniques_shown"], 3)
        self.assertEqual(st_mf["uniques_hidden"], 1)
        u_blocks = txt_mf.split("传奇装备动态分级", 1)[1].split("# -------------------------- 咒符", 1)[0].split("\n\n")
        hb_blk = next(b for b in u_blocks if '"Heavy Belt"' in b)
        self.assertTrue(hb_blk.startswith("Show # [暗金:"))
        self.assertIn("Rarity == Unique", hb_blk)
        self.assertIn('CustomAlertSound "卡卡音效/超级传奇.mp3"', hb_blk)
        lv_blk = next(b for b in u_blocks if '"Leather Vest"' in b)
        self.assertTrue(lv_blk.startswith("Hide # [暗金隐藏]"))
        self.assertIn("Rarity == Unique", lv_blk)

        # 3. Per-Unique stage lock + floor tier + custom sound + custom minimap override
        cfg["unique_overrides"]["Leather Vest"] = {
            "mode": "stage_select",
            "stages": {"campaign": True, "endgame": True, "late": True, "speed": True, "mf": True},
            "min_tier_id": "tier_d10",
            "sound_mode": "custom",
            "sound_file": "神圣石.mp3",
            "sound_volume": 300,
            "minimap_override": True,
            "minimap_size": "0",
            "minimap_color": "Pink",
            "minimap_shape": "Diamond",
        }
        txt_mf2, _ = build_stage_filter_text(mf_stage, cfg, snap, sound_prefix="卡卡音效")
        u_blocks2 = txt_mf2.split("传奇装备动态分级", 1)[1].split("# -------------------------- 咒符", 1)[0].split("\n\n")
        lv_blk2 = next(b for b in u_blocks2 if '"Leather Vest"' in b)
        self.assertTrue(lv_blk2.startswith("Show # [暗金:"))
        self.assertIn('CustomAlertSound "卡卡音效/神圣石.mp3"', lv_blk2)
        self.assertIn("MinimapIcon 0 Pink Diamond", lv_blk2)

        # Strict Pure-Price stage ignores Leather Vest manual stage lock (0.4E < 1C=50E -> Hide)
        po_stage = next(s for s in cfg["stages"] if s["id"] == "price_only")
        txt_po, _ = build_stage_filter_text(po_stage, cfg, snap, sound_prefix="卡卡音效")
        u_blocks_po = txt_po.split("传奇装备动态分级", 1)[1].split("# -------------------------- 咒符", 1)[0].split("\n\n")
        lv_blk_po = next(b for b in u_blocks_po if '"Leather Vest"' in b)
        self.assertTrue(lv_blk_po.startswith("Hide # [暗金纯价格隐藏]"))

        # 4. v31 -> v32 non-destructive migration prunes untouched static unique rules & initializes unique_overrides
        import shutil

        with tempfile.TemporaryDirectory() as td:
            tmp_root = pathlib.Path(td)
            shutil.copytree(PROJECT_ROOT / "data", tmp_root / "data")
            st = KaKaStorage(tmp_root)
            cfg_v31 = st.build_default_config()
            cfg_v31["version"] = 31
            cfg_v31.pop("unique_overrides", None)
            cfg_v31["rules"].insert(
                7,
                {"id": "rule_0061", "section": "高价传奇", "title": "超级传奇", "base_types": ["Heavy Belt"]},
            )
            st.save_config(cfg_v31)
            mig = st.load_config()
            self.assertEqual(mig["version"], 48)
            self.assertIsInstance(mig.get("unique_overrides"), dict)
            self.assertNotIn("rule_0061", {r["id"] for r in mig["rules"]})

        # 5. Frontend HTML / JS / i18n hooks present
        html = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")
        app_js = (PROJECT_ROOT / "web" / "app.js").read_text(encoding="utf-8")
        self.assertIn('data-subview="uniques"', html)
        self.assertIn('id="uniquesTableBody"', html)
        self.assertIn("renderUniquesTable", app_js)
        self.assertIn("unique_overrides", app_js)

    def test_v33_mod_translations_section_consolidation_and_color_families(self) -> None:
        """v33: Chinese HasExplicitMod catalog, orphan section consolidation, and cohesive section palettes."""
        import re
        from core.mod_names import get_explicit_mod_catalog_payload

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        self.assertEqual(cfg["version"], 48)
        rules = cfg["rules"]
        by_id = {r["id"]: r for r in rules}

        # 1. Every HasExplicitMod name across all built-in rules has a Chinese translation + effect description
        mod_catalog = get_explicit_mod_catalog_payload()
        mod_map = {m["en"].lower(): m for m in mod_catalog}
        used_mods = set()
        for r in rules:
            for c in r.get("extra_conditions") or []:
                if "HasExplicitMod" in c:
                    used_mods.update(re.findall(r'"([^"]+)"', c))
        self.assertGreaterEqual(len(used_mods), 80)
        missing = [m for m in sorted(used_mods) if m.lower() not in mod_map]
        self.assertEqual(missing, [], f"Untranslated HasExplicitMod entries: {missing}")

        # 2. Zero 1-rule orphan sections: 全局通货 / 先祖秘藏 / 裂隙 consolidated cleanly into 全局配置
        sec_counts: dict[str, int] = {}
        for r in rules:
            sec_counts[r["section"]] = sec_counts.get(r["section"], 0) + 1
        for retired_sec in ("全局通货", "先祖秘藏", "裂隙"):
            self.assertNotIn(retired_sec, sec_counts)
        self.assertTrue(all(cnt >= 3 for cnt in sec_counts.values()), f"Unexpected tiny sections: {sec_counts}")
        for rid in ("rule_0016", "rule_0128", "rule_0134"):
            self.assertEqual(by_id[rid]["section"], "全局配置")

        # 3. 特定基底 upgraded to cosmic purple/indigo distinct styles (no dull khaki 48 44 34)
        for rid in ("rule_0202", "rule_0203", "rule_0204"):
            self.assertNotEqual(by_id[rid]["background_color"], "48 44 34 244")
        self.assertEqual(by_id["rule_0202"]["play_effect"], "Purple")
        self.assertEqual(by_id["rule_0203"]["play_effect"], "Cyan")
        self.assertNotEqual(by_id["rule_0202"]["background_color"], by_id["rule_0203"]["background_color"])

        # 4. 卓越装备 (including 双瓦装备 rule_0215) unified in Neon Plum-Magenta Pink family with distinct sub-tiers
        exc_rules = [r for r in rules if r["section"] == "卓越装备"]
        self.assertEqual(len(exc_rules), 6)
        self.assertTrue(all(r["minimap_color"] == "Pink" for r in exc_rules))
        self.assertTrue(all(r["play_effect"].startswith("Pink") for r in exc_rules))
        self.assertEqual(len({r["background_color"] for r in exc_rules}), 6)  # similar hue, distinct gradations

        # 5. Service bootstrap exposes explicit_mods_catalog & frontend renders bilingual mod picker
        from core.service import KaKaFilterService

        svc = KaKaFilterService(PROJECT_ROOT)
        boot = svc.get_bootstrap_state()
        self.assertGreaterEqual(len(boot.get("explicit_mods_catalog") or []), 90)
        app_js = (PROJECT_ROOT / "web" / "app.js").read_text(encoding="utf-8")
        self.assertIn("data-cb-mod-pick", app_js)
        self.assertIn("formatExplicitModShort", app_js)

    def test_v34_unique_tiers_always_voice_catchall_and_sidebar_ui(self) -> None:
        """v34: Independent Unique tiers, always-on Unique voices, Unique catch-all, simplified 高价传奇, and reusable sidebar UI."""
        from core.models import DEFAULT_UNIQUE_TIERS
        from core.uniques import pick_unique_default_sound

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        self.assertEqual(cfg["version"], 48)
        self.assertEqual(len(cfg["unique_tiers"]), 4)
        self.assertEqual([t["id"] for t in cfg["unique_tiers"]], [t["id"] for t in DEFAULT_UNIQUE_TIERS])

        # 1. Simplified 高价传奇 has 5 special rules only (双瓦/瓦尔/卡兰德之触/三孔/两孔)
        high_u_rules = [r for r in cfg["rules"] if r["section"] == "高价传奇"]
        self.assertEqual(len(high_u_rules), 5)
        r57 = next(r for r in high_u_rules if r["id"] == "rule_0057")
        self.assertEqual(r57["title"], "三孔及以上传奇")
        self.assertEqual(r57.get("classes") or [], [])
        self.assertIn("Sockets >= 3", r57.get("extra_conditions") or [])

        # 2. EVERY Unique tier — including low-value <1C (utier_low) — plays a non-empty Unique voice!
        utier_low = next(t for t in cfg["unique_tiers"] if t["id"] == "utier_low")
        sf_gear, vol_gear = pick_unique_default_sound({"group": "护甲", "cls": "Body Armours"}, utier_low, 4)
        self.assertEqual(sf_gear, "传奇装备.mp3")
        self.assertGreater(vol_gear, 0)
        sf_jewel, _ = pick_unique_default_sound({"group": "珠宝", "cls": "Jewels"}, utier_low, 4)
        self.assertEqual(sf_jewel, "传奇珠宝.mp3")
        sf_flask, _ = pick_unique_default_sound({"group": "药剂与咒符", "cls": "Life Flasks"}, utier_low, 4)
        self.assertEqual(sf_flask, "传奇药剂.mp3")

        # 3. Generated filter uses unique_tiers (NOT price_tiers) & includes non-tablet Unique catch-all
        camp_st = next(s for s in cfg["stages"] if s["id"] == "campaign")
        snap = {
            "fetched_at_iso": "2027-01-02 16:00:00",
            "divine_to_exalted": 700.0,
            "chaos_to_exalted": 50.0,
            "items": [],
            "unique_items": [
                {
                    "base_en": "Leather Vest",
                    "base_zh": "皮革背心",
                    "cls": "Body Armours",
                    "group": "护甲",
                    "price_e": 0.5,
                    "price_c": 0.01,
                    "price_d": 0.0007,
                    "top_unique_zh": "低价皮甲",
                    "top_unique_en": "Cheap Vest",
                    "fallback_tier_id": "utier_low",
                    "default_stages": {"campaign": True},
                }
            ],
        }
        txt_camp, _ = build_stage_filter_text(camp_st, cfg, snap, sound_prefix="卡卡音效")
        self.assertIn("[暗金:普通传奇 (<1C)]", txt_camp)
        lv_blk = next(b for b in txt_camp.split("\n\n") if '"Leather Vest"' in b and "Rarity == Unique" in b)
        self.assertIn('CustomAlertSound "卡卡音效/传奇装备.mp3"', lv_blk)
        self.assertIn("SetBackgroundColor 22 12 8 232", lv_blk)  # Unique dark copper, NOT Currency slate-blue!
        self.assertIn("Show # [暗金防漏] 其余未收录传奇装备", txt_camp)
        catch_blk = next(b for b in txt_camp.split("\n\n") if "[暗金防漏]" in b)
        self.assertIn("Rarity == Unique", catch_blk)
        self.assertNotIn('"Tablet"', catch_blk)

        # 4. Frontend architecture: top Colors tab removed, reusable sidebars + Tier Editor modal + corner disclaimers present
        html = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")
        app_js = (PROJECT_ROOT / "web" / "app.js").read_text(encoding="utf-8")
        self.assertNotIn('data-tab="colors"', html)
        self.assertNotIn('id="panel-colors"', html)
        self.assertIn('id="marketTiersList"', html)
        self.assertIn('id="uniqueTiersList"', html)
        self.assertIn('id="tierEditorModal"', html)
        self.assertEqual(html.count('class="subview-corner-footer"'), 3)
        self.assertNotIn("uniqueFallbackPriceTag", app_js)

    def test_v35_four_tier_uniques_kalandra_priority_modal_and_clean_notes(self) -> None:
        """v35: 4-tier Uniques + 进阶传奇.mp3, slot single voices, Kalandra exclusion, reusable Priority modal, zero counts/relative notes."""
        import re
        from core.rule_notes import BUILTIN_RULE_NOTES
        from core.uniques import aggregate_unique_base_items, pick_unique_default_sound

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        self.assertEqual(cfg["version"], 48)

        # 1. 4 Unique tiers + local TTS 进阶传奇.mp3 present & bound to utier_c1
        u_tiers = cfg["unique_tiers"]
        self.assertEqual([t["id"] for t in u_tiers], ["utier_d10", "utier_d1", "utier_c1", "utier_low"])
        self.assertEqual([t["sound_file"] for t in u_tiers], ["超级传奇.mp3", "高级传奇.mp3", "进阶传奇.mp3", "传奇装备.mp3"])
        jinjie_mp3 = PROJECT_ROOT / "卡卡音效" / "进阶传奇.mp3"
        self.assertTrue(jinjie_mp3.is_file() and jinjie_mp3.stat().st_size > 5000)

        # Slot uniques (Jewels / Flasks / Charms / Relics) always use their single slot voice even at utier_d10;
        # Equipment uniques map cleanly to all 4 value-tiered voices.
        t_by_id = {t["id"]: t for t in u_tiers}
        self.assertEqual(pick_unique_default_sound({"group": "护甲", "cls": "Body Armours"}, t_by_id["utier_d10"], 0)[0], "超级传奇.mp3")
        self.assertEqual(pick_unique_default_sound({"group": "护甲", "cls": "Body Armours"}, t_by_id["utier_d1"], 1)[0], "高级传奇.mp3")
        self.assertEqual(pick_unique_default_sound({"group": "护甲", "cls": "Body Armours"}, t_by_id["utier_c1"], 2)[0], "进阶传奇.mp3")
        self.assertEqual(pick_unique_default_sound({"group": "护甲", "cls": "Body Armours"}, t_by_id["utier_low"], 3)[0], "传奇装备.mp3")
        self.assertEqual(pick_unique_default_sound({"group": "珠宝", "cls": "Jewels"}, t_by_id["utier_d10"], 0)[0], "传奇珠宝.mp3")
        self.assertEqual(pick_unique_default_sound({"group": "药剂与咒符", "cls": "Life Flasks"}, t_by_id["utier_d10"], 0)[0], "传奇药剂.mp3")
        self.assertEqual(pick_unique_default_sound({"group": "药剂与咒符", "cls": "Charms"}, t_by_id["utier_d10"], 0)[0], "传奇咒符.mp3")
        self.assertEqual(pick_unique_default_sound({"group": "圣物", "cls": "Relics"}, t_by_id["utier_d10"], 0)[0], "传奇遗物.mp3")

        # 2. Kalandra's Touch stays in 高价传奇 (rule_0055, Mirrored True) AND appears live-priced in Ring row
        r55 = next(r for r in cfg["rules"] if r["id"] == "rule_0055")
        self.assertEqual(r55["section"], "高价传奇")
        self.assertIn("Mirrored True", r55.get("extra_conditions") or [])
        base_cat = storage.load_base_items_catalog()
        agg = aggregate_unique_base_items(
            base_cat,
            live_quotes=[
                {"u_en": "Kalandra's Touch", "base_en": "Ring", "price_e": 48000.0, "price_c": 960.0, "price_d": 68.5, "source": "poe2scout"},
                {"u_en": "Safrin's Resolve", "base_en": "Ring", "price_e": 12500.0, "price_c": 250.0, "price_d": 17.85, "source": "poe2scout"},
            ],
            cn_divine_rate=700.0,
            cn_chaos_rate=50.0,
        )
        ring_row = next(x for x in agg if x["base_en"] == "Ring")
        self.assertEqual(ring_row["top_unique_en"], "Kalandra's Touch")
        self.assertIn("Kalandra's Touch", [u["u_en"] for u in ring_row["uniques"]])

        # 3. Reusable Filter Priority buttons on Market / Uniques / Rules / Tablets + #priorityModal
        html = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")
        app_js = (PROJECT_ROOT / "web" / "app.js").read_text(encoding="utf-8")
        for ctx in ("market", "uniques", "rules", "tablets"):
            self.assertIn(f'data-priority-ctx="{ctx}"', html)
            self.assertIn(f'data-priority-tab="{ctx}"', html)
        self.assertIn('id="priorityModal"', html)
        self.assertIn("renderPriorityModal", app_js)
        self.assertNotIn("customCatalogCountBadge", app_js)

        # 4. ZERO base/unique counts and ZERO cross-rule/relative phrasing in BUILTIN_RULE_NOTES & i18n.js
        forbidden_re = re.compile(
            r"上方|上一条|上面|上几条|下面|位于最底部|优先于|独立保显|优先保留|优先处理|接管隐藏|交给|"
            r"等\s*\d+\s*[种类件个]|共\s*\d+\s*[种类件个]|这\s*\d+\s*[种类件个]|全\s*\d+\s*[种类件个]|"
            r"除「.*」外"
        )
        for rid, note in BUILTIN_RULE_NOTES.items():
            self.assertIsNone(forbidden_re.search(note), f"Rule {rid} has forbidden wording: {note}")
        i18n_js = (PROJECT_ROOT / "web" / "i18n.js").read_text(encoding="utf-8")
        self.assertIsNone(
            re.search(r"(?:2900|2,900|2800|500\+|729|749|3572|921)\s*(?:底材|传奇|装备|项|items|base items|uniques)", i18n_js)
        )

    def test_v37_audit_hardening_and_perfect_rune_release(self) -> None:
        """v37: Exact Ring/Gold/Jewel matching, narrow Gem class, complete weapon/shield classes, Rarity<=Rare guards, and live Perfect Runes."""
        from core.models import DEFAULT_MARKET_STAGE_OVERRIDES
        from core.uniques import NON_TABLET_UNIQUE_CLASSES

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        self.assertEqual(cfg["version"], 48)
        by_id = {r["id"]: r for r in cfg["rules"]}

        # 1. Exact BaseType on Kalandra's Touch, regular Jewels, and Gold
        for rid in ("rule_0055", "rule_0177", "rule_0178", "rule_0179", "rule_0227", "rule_0228"):
            self.assertTrue(by_id[rid].get("base_type_exact"), f"{rid} must have base_type_exact=True")

        # 2. rule_0147 narrows from "Gem" to ["Skill Gem", "Support Gem"] so future Uncut Gems never get hidden
        self.assertEqual(by_id["rule_0147"]["classes"], ["Skill Gem", "Support Gem"])

        # 3. Missing weapon & shield classes filled cleanly
        for rid in ("rule_0059", "rule_0184", "rule_0185"):
            self.assertIn("One Hand Axes", by_id[rid]["classes"])
            self.assertIn("Flails", by_id[rid]["classes"])
        for rid in ("rule_0182", "rule_0183"):
            self.assertIn("Two Hand Axes", by_id[rid]["classes"])
        for rid in ("rule_0181", "rule_0218", "rule_0220", "rule_0224", "rule_0321"):
            for cls_name in ("One Hand Axes", "Two Hand Axes", "Flails"):
                self.assertIn(cls_name, by_id[rid]["classes"])
        self.assertIn("Crest Shields", NON_TABLET_UNIQUE_CLASSES)
        self.assertIn("Tower Shields", NON_TABLET_UNIQUE_CLASSES)

        # 4. Non-Unique guard (Rarity <= Rare / Rarity <= Magic) on all 17 Charm/Flask/Relic/Jewel/Exceptional rules
        for rid in (
            "rule_0066", "rule_0067", "rule_0068", "rule_0069", "rule_0071",
            "rule_0173", "rule_0174", "rule_0175", "rule_0176", "rule_0177", "rule_0178", "rule_0179",
            "rule_0181", "rule_0182", "rule_0183", "rule_0184", "rule_0185",
        ):
            expected_guard = "Rarity <= Magic" if rid == "rule_0071" else "Rarity <= Rare"
            self.assertIn(expected_guard, by_id[rid].get("extra_conditions") or [])
            for sk, sv in (by_id[rid].get("stage_conditions") or {}).items():
                self.assertIn(expected_guard, sv, f"{rid} stage {sk} missing {expected_guard}")

        # 5. Perfect Runes released from static overrides -> live price cutoff shows Perfect Rebirth Rune (88E) in MF!
        self.assertNotIn("Perfect Rebirth Rune", DEFAULT_MARKET_STAGE_OVERRIDES)
        self.assertNotIn("Perfect Vision Rune", DEFAULT_MARKET_STAGE_OVERRIDES)
        self.assertNotIn("Perfect Rebirth Rune", cfg.get("item_overrides") or {})
        mf_stage = next(s for s in cfg["stages"] if s["id"] == "mf")
        snap = {
            "fetched_at_iso": "2027-01-02 17:35:00",
            "divine_to_exalted": 700.0,
            "chaos_to_exalted": 50.0,
            "items": [
                {
                    "engname": "Perfect Rebirth Rune",
                    "item_name": "完美重生符文",
                    "category": "符文",
                    "price_e": 88.0,
                    "price_c": 1.76,
                    "price_d": 0.1257,
                }
            ],
            "unique_items": [],
        }
        txt_mf, _ = build_stage_filter_text(mf_stage, cfg, snap, sound_prefix="卡卡音效")
        pr_blk = next(b for b in txt_mf.split("\n\n") if '"Perfect Rebirth Rune"' in b)
        self.assertTrue(pr_blk.startswith("Show # [物价:"), f"Expected Show via live tier, got:\n{pr_blk}")
        kt_blk = next(b for b in txt_mf.split("\n\n") if "Show # 卡兰德之触" in b)
        self.assertIn('BaseType == "Ring"', kt_blk)

        # 6. Runemastered/Runeforged duplicates excluded & Belts separated into dedicated "腰带" group
        from core.uniques import UNIQUE_GROUP_ORDER, aggregate_unique_base_items

        self.assertIn("腰带", UNIQUE_GROUP_ORDER)
        base_cat = storage.load_base_items_catalog()
        agg_clean = aggregate_unique_base_items(base_cat)
        self.assertFalse(
            any(x["base_en"].lower().startswith(("runemastered ", "runeforged ")) for x in agg_clean),
            "Runemastered/Runeforged anvil variants should be excluded from unique_items",
        )
        hb_row = next(x for x in agg_clean if x["base_en"] == "Heavy Belt")
        self.assertEqual(hb_row["group"], "腰带")
        sa_row = next(x for x in agg_clean if x["base_en"] == "Stellar Amulet")
        self.assertEqual(sa_row["group"], "饰品")
        distinct_u = {u["u_en"] for x in agg_clean for u in x.get("uniques") or [] if u.get("u_en")}
        self.assertGreaterEqual(len(distinct_u), 510)
        html_txt = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")
        app_js_txt = (PROJECT_ROOT / "web" / "app.js").read_text(encoding="utf-8")
        self.assertNotIn("poe2scout", html_txt)
        # 7. UI upgrades: floating dock, red/green service pill, settings gear icon, clickable changelog, distinct unique count
        self.assertIn('id="floatingActionDock"', html_txt)
        self.assertIn('id="btnRefreshPricesGlobal"', html_txt)
        self.assertNotIn('id="btnRefreshMarketPrices"', html_txt)
        self.assertNotIn('id="btnRefreshUniquePrices"', html_txt)
        self.assertNotIn('class="nav-tabs"', html_txt)
        self.assertIn('id="btnToggleSettings"', html_txt)
        self.assertIn('class="service-status-pill is-running"', html_txt)
        self.assertIn('id="changelogModal"', html_txt)
        self.assertIn("countDistinctUniques", app_js_txt)
        self.assertIn("renderChangelogModal", app_js_txt)

    def test_v38_high_ilvl_flask_white_bg_kalandra_delete_copy_idle_and_ui_modules(self) -> None:
        """v38: High-iLvl gear & flask hardening, white-base white bg, Kalandra in Uniques, delete-then-copy gen, 15m dynamic idle, modular UI lock & vertical dock."""
        import os
        from core.filter_builder import generate_all_filters

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        self.assertEqual(cfg["version"], 48)
        self.assertEqual(cfg["idle_timeout_minutes"], 30)
        by_id = {r["id"]: r for r in cfg["rules"]}

        # 1. High-iLvl White crafting bases NEVER fire on low-level items (78+ in campaign/endgame/late, 82+ in speed/mf/price_only)
        for rid in ("rule_0186", "rule_0187", "rule_0206"):
            r = by_id[rid]
            self.assertTrue(r.get("base_type_exact"), f"{rid} must use exact BaseType matching")
            self.assertIn("ItemLevel >= 78", r.get("extra_conditions") or [])
            sc = r.get("stage_conditions") or {}
            self.assertIn("ItemLevel >= 78", sc.get("endgame") or [])
            self.assertIn("ItemLevel >= 78", sc.get("late") or [])
            self.assertIn("ItemLevel >= 82", sc.get("speed") or [])
            self.assertIn("ItemLevel >= 82", sc.get("mf") or [])
            self.assertIn("ItemLevel >= 82", sc.get("price_only") or [])

        # 2. White-Base styling uses classic translucent transparent dark background (RGB 0 0 0, alpha <= 165) with bright text & zero green
        for rid in ("rule_0191", "rule_0192", "rule_0186", "rule_0187", "rule_0206", "rule_0205", "rule_0209"):
            bg_parts = [int(x) for x in str(by_id[rid].get("background_color") or "255 255 255 255").split()]
            self.assertEqual(bg_parts[:3], [0, 0, 0], f"{rid} background must be translucent dark transparent, got {bg_parts}")
            self.assertTrue(len(bg_parts) == 4 and 0 <= bg_parts[3] <= 165, f"{rid} alpha must be transparent, got {bg_parts}")
            tc_parts = [int(x) for x in str(by_id[rid].get("text_color") or "0 0 0").split()[:3]]
            self.assertGreaterEqual(max(tc_parts), 210, f"{rid} text must stay bright on transparent bg, got {tc_parts}")
            self.assertNotIn("Green", str(by_id[rid].get("minimap_color") or ""))
            self.assertNotIn("Green", str(by_id[rid].get("play_effect") or ""))

        # 3. Flask rules hardened: exact BaseType, Corrupted False on 高物等药剂, Rarity <= Magic & Speed/MF Hide on 品质药剂
        self.assertTrue(by_id["rule_0071"].get("base_type_exact"))
        self.assertTrue(by_id["rule_0072"].get("base_type_exact"))
        self.assertIn("Corrupted False", by_id["rule_0072"].get("extra_conditions") or [])
        for sk in ("speed", "mf", "price_only"):
            self.assertIn("Corrupted False", (by_id["rule_0072"].get("stage_conditions") or {}).get(sk) or [])
        self.assertIn("Rarity <= Magic", by_id["rule_0073"].get("extra_conditions") or [])
        self.assertEqual((by_id["rule_0073"].get("stage_actions") or {}).get("speed"), "Hide")
        self.assertEqual((by_id["rule_0073"].get("stage_actions") or {}).get("mf"), "Hide")

        # 4. rule_0217 restricted to equipment classes (no flask/charm/waystone leak) + ItemLevel floors on endgame Magic/Rare rules
        self.assertTrue(len(by_id["rule_0217"].get("classes") or []) >= 25)
        self.assertNotIn("Flasks", by_id["rule_0217"].get("classes") or [])
        self.assertIn("ItemLevel >= 80", (by_id["rule_0311"].get("stage_conditions") or {}).get("speed") or [])
        self.assertIn("ItemLevel >= 81", (by_id["rule_0311"].get("stage_conditions") or {}).get("mf") or [])

        # 5. Delete-then-copy fresh filter generation removes stale .filter files & writes brand-new synced files
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = pathlib.Path(tmp) / "卡卡过滤"
            out_dir.mkdir(parents=True, exist_ok=True)
            stale_file = out_dir / "卡卡过滤[99].旧残留.filter"
            stale_file.write_text("# stale", encoding="utf-8")
            old_stage_file = out_dir / cfg["stages"][0]["filename"]
            old_stage_file.write_text("# old content", encoding="utf-8")
            os.utime(old_stage_file, (1_600_000_000, 1_600_000_000))

            res = generate_all_filters(cfg, None, storage.sound_dir, resolved_output_dir=out_dir, replace_sounds=False)
            self.assertFalse(stale_file.exists(), "Stale .filter file must be deleted before copying fresh files")
            self.assertGreaterEqual(res["cleaned_stale_count"], 2)
            self.assertTrue(old_stage_file.exists())
            self.assertGreater(old_stage_file.stat().st_mtime, 1_700_000_000)
            self.assertIn("KaKaFilter::Official", old_stage_file.read_text(encoding="utf-8"))

        # 6. Dynamic configurable idle_timeout_minutes (default 15 min) updates running server live via POST /api/config
        with tempfile.TemporaryDirectory() as tmp:
            srv_root = pathlib.Path(tmp)
            srv = create_server(srv_root, host="127.0.0.1", port=0, idle_timeout_seconds=None, bundle_root=PROJECT_ROOT, auto_shutdown_on_close=False)
            t = threading.Thread(target=srv.serve_forever, daemon=True)
            t.start()
            try:
                base_url = f"http://127.0.0.1:{srv.server_address[1]}"
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                with opener.open(f"{base_url}/api/health", timeout=3) as resp:
                    h1 = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(h1["idle_timeout_minutes"], 30.0)

                req = urllib.request.Request(
                    f"{base_url}/api/config",
                    data=json.dumps({"idle_timeout_minutes": 45}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with opener.open(req, timeout=3) as resp:
                    saved = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(saved["config"]["idle_timeout_minutes"], 45)
                with opener.open(f"{base_url}/api/health", timeout=3) as resp:
                    h2 = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(h2["idle_timeout_minutes"], 45.0)
            finally:
                srv.stop_watchdog_event.set()
                srv.shutdown()
                srv.server_close()

        # 7. Modular frontend files (ui_lock.js & ui_components.js), updating lock banner, idle settings, and vertical dock
        html_txt = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")
        css_txt = (PROJECT_ROOT / "web" / "styles.css").read_text(encoding="utf-8")
        lock_js = (PROJECT_ROOT / "web" / "ui_lock.js").read_text(encoding="utf-8")
        comp_js = (PROJECT_ROOT / "web" / "ui_components.js").read_text(encoding="utf-8")
        self.assertIn('<script src="/ui_lock.js"></script>', html_txt)
        self.assertIn('<script src="/ui_components.js"></script>', html_txt)
        self.assertIn('id="updatingLockBanner"', html_txt)
        self.assertIn('id="idleTimeoutInput"', html_txt)
        self.assertIn('data-dock-tip-key="tipUpdatePrices"', html_txt)
        self.assertIn("flex-direction: column;", css_txt)
        self.assertIn("KaKaInteractionLock", lock_js)
        self.assertIn("createVerticalExpandDock", comp_js)

    def test_v39_30m_idle_late_quality_hide_section_resets_and_ui_refinements(self) -> None:
        """v39: 30m default idle, hide leveling quality gear in Late, per-page reset API, UI cleanups & HasExplicitMod chip expand fix."""
        from core.service import KaKaFilterService

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        self.assertEqual(cfg["version"], 48)
        self.assertEqual(cfg["idle_timeout_minutes"], 30)
        by_id = {r["id"]: r for r in cfg["rules"]}

        # 1. Leveling quality salvage rules (rule_0220 & rule_0223) Show in Campaign/Endgame, Hide from Late onward
        for rid in ("rule_0220", "rule_0223"):
            sa = by_id[rid]["stage_actions"]
            self.assertEqual(sa["campaign"], "Show")
            self.assertEqual(sa["endgame"], "Show")
            self.assertEqual(sa["late"], "Hide")
            self.assertEqual(sa["speed"], "Hide")
            self.assertEqual(sa["mf"], "Hide")

        # 2. v38 -> v39 migration updates untouched 15m -> 30m while preserving custom 45m
        with tempfile.TemporaryDirectory() as tmp:
            st = KaKaStorage(pathlib.Path(tmp), bundle_root=PROJECT_ROOT)
            v38_cfg = st.build_default_config()
            v38_cfg["version"] = 38
            v38_cfg["idle_timeout_minutes"] = 15
            st.save_config(v38_cfg)
            self.assertEqual(st.load_config()["idle_timeout_minutes"], 30)

            v38_custom = st.build_default_config()
            v38_custom["version"] = 38
            v38_custom["idle_timeout_minutes"] = 45
            st.save_config(v38_custom)
            self.assertEqual(st.load_config()["idle_timeout_minutes"], 45)

        # 3. Per-page reset (/api/reset-section) resets ONLY the targeted section without clobbering others
        with tempfile.TemporaryDirectory() as tmp:
            srv_root = pathlib.Path(tmp)
            svc = KaKaFilterService(srv_root, bundle_root=PROJECT_ROOT)
            c0 = svc.storage.load_config()
            c0["tablet_overrides"] = {"test_tablet": {"mode": "fixed_hide"}}
            c0["unique_overrides"] = {"Heavy Belt": {"mode": "fixed_show"}}
            c0["rules"].insert(0, {"id": "rule_custom_999", "is_custom": True, "section": "自定义规则", "title": "My Custom", "action": "Show", "stage_actions": {"campaign": "Show"}})
            svc.storage.save_config(c0)

            after_tab = svc.reset_section("tablets")
            self.assertEqual(after_tab["tablet_overrides"], {})
            self.assertIn("Heavy Belt", after_tab["unique_overrides"])

            after_rules_keep = svc.reset_section("rules", delete_custom_rules=False)
            self.assertTrue(any(r["id"] == "rule_custom_999" for r in after_rules_keep["rules"]))
            self.assertIn("Heavy Belt", after_rules_keep["unique_overrides"])

            after_rules_del = svc.reset_section("rules", delete_custom_rules=True)
            self.assertFalse(any(r["id"] == "rule_custom_999" for r in after_rules_del["rules"]))

            # Factory reset_to_defaults ALSO resets all Settings (output_dir, idle_timeout, replace_sounds, app_update, language)
            c_mod = svc.storage.load_config()
            c_mod["output_dir"] = "D:/CustomFilterDir"
            c_mod["replace_sounds_on_update"] = True
            c_mod["idle_timeout_minutes"] = 90
            c_mod["language"] = "en"
            c_mod["app_update"] = {"auto_check_on_startup": False, "download_dir": "D:/CustomDL", "ignored_version": "0.9.9"}
            svc.storage.save_config(c_mod)
            factory = svc.reset_to_defaults(delete_custom_rules=True)
            self.assertEqual(factory["output_dir"], "auto")
            self.assertFalse(factory["replace_sounds_on_update"])
            self.assertEqual(factory["idle_timeout_minutes"], 30)
            self.assertEqual(factory["language"], "zh")
            self.assertTrue(factory["app_update"]["auto_check_on_startup"])
            self.assertEqual(factory["app_update"]["download_dir"], "auto")
            self.assertEqual(factory["app_update"]["ignored_version"], "")

        # 4. UI refinements: no source filter, no tier card delete button, HasExplicitMod expand bug fixed,
        #    Reset All in Settings, per-page reset buttons in all 5 subviews, enlarged always-expanded dock.
        html_txt = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")
        app_js_txt = (PROJECT_ROOT / "web" / "app.js").read_text(encoding="utf-8")
        comp_js_txt = (PROJECT_ROOT / "web" / "ui_components.js").read_text(encoding="utf-8")
        self.assertNotIn('id="marketSourceFilter"', html_txt)
        self.assertNotIn('data-stc-del="', app_js_txt)
        self.assertNotIn("state.condExpandedChips.has(idx)", app_js_txt)
        for btn_id in ("btnResetMarketPage", "btnResetTabletsPage", "btnResetUniquesPage", "btnResetRulesPage", "btnResetStagesPage"):
            self.assertIn(f'id="{btn_id}"', html_txt)
        # btnResetAll must sit inside panel-settings, NOT inside floatingActionDock
        dock_pos = html_txt.index('id="floatingActionDock"')
        reset_all_pos = html_txt.index('id="btnResetAll"')
        settings_pos = html_txt.index('id="panel-settings"')
        self.assertTrue(settings_pos < reset_all_pos < dock_pos)
        self.assertIn("syncPosition", comp_js_txt)

    def test_v40_activity_heartbeat_plain_base_names_header_manage_and_tooltip_timing(self) -> None:
        """v40: Accurate idle reset on user_active heartbeat, plain base naming + explanations, header Manage button, clean sync toast, -0.2s tooltips."""
        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        self.assertEqual(cfg["version"], 48)
        by_id = {r["id"]: r for r in cfg["rules"]}

        # 1. Plain-language base naming replaces 升级制基底 / 选择制基底 and explains why in notes
        for r in cfg["rules"]:
            self.assertNotIn("升级制基底", r.get("title") or "")
            self.assertNotIn("选择制基底", r.get("title") or "")
        self.assertEqual(by_id["rule_0187"]["title"], "白装 · 优秀防具底材(高基础防)")
        self.assertEqual(by_id["rule_0206"]["title"], "白装 · 实用基底底材(胸甲/箭袋/首饰)")
        self.assertEqual(by_id["rule_0317"]["title"], "防具与副手 · 优秀底材")
        self.assertEqual(by_id["rule_0319"]["title"], "胸甲/箭袋/首饰 · 实用底材")
        for r in cfg["rules"]:
            self.assertNotIn("易出极品", r.get("title") or "")
            self.assertNotIn("低阶级", r.get("title") or "")
            if r.get("section") == "稀有装备":
                self.assertNotIn("高阶级", r.get("title") or "")
        self.assertIn("优秀防具底材", by_id["rule_0187"]["note"])
        self.assertIn("实用基底底材", by_id["rule_0206"]["note"])

        # 2. /api/client-heartbeat resets IdleMonitor ONLY when user_active=True (not on passive heartbeat)
        with tempfile.TemporaryDirectory() as tmp:
            srv = create_server(
                pathlib.Path(tmp),
                host="127.0.0.1",
                port=0,
                idle_timeout_seconds=10.0,
                bundle_root=PROJECT_ROOT,
                auto_shutdown_on_close=False,
            )
            t = threading.Thread(target=srv.serve_forever, daemon=True)
            t.start()
            try:
                base_url = f"http://127.0.0.1:{srv.server_address[1]}"
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                time.sleep(0.6)
                req_passive = urllib.request.Request(
                    f"{base_url}/api/client-heartbeat",
                    data=json.dumps({"client_id": "tab1", "user_active": False}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with opener.open(req_passive, timeout=3) as resp:
                    r1 = json.loads(resp.read().decode("utf-8"))
                self.assertLess(r1["idle_remaining_seconds"], 9.6)

                req_active = urllib.request.Request(
                    f"{base_url}/api/client-heartbeat",
                    data=json.dumps({"client_id": "tab1", "user_active": True}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with opener.open(req_active, timeout=3) as resp:
                    r2 = json.loads(resp.read().decode("utf-8"))
                self.assertGreater(r2["idle_remaining_seconds"], r1["idle_remaining_seconds"])
            finally:
                srv.stop_watchdog_event.set()
                srv.shutdown()
                srv.server_close()

        # 3. Manage Categories button placed inside Rules table Category <th> header, clean sync toast, -0.2s tooltips
        html_txt = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")
        i18n_txt = (PROJECT_ROOT / "web" / "i18n.js").read_text(encoding="utf-8")
        app_js_txt = (PROJECT_ROOT / "web" / "app.js").read_text(encoding="utf-8")
        thead_pos = html_txt.index('id="ruleCondStageSelect"')
        manage_pos = html_txt.index('id="btnManageRuleSections"')
        col_sec_pos = html_txt.index('data-i18n="colSection"')
        self.assertTrue(col_sec_pos < manage_pos < thead_pos)
        self.assertIn('toastSyncBaseItemsOk: "物品库同步完成：共 {total} 项"', i18n_txt)
        self.assertIn("tooltipDelayMs: 700", app_js_txt)
        self.assertIn("}, 800);", app_js_txt)
        self.assertIn("user_active: userActive", app_js_txt)

    def test_v41_input_limits_wrapping_table_height_and_purpose_base_names(self) -> None:
        """v41: Rule title wraps (max 150), category max 10, global input length/numeric bounds, adaptive wrapping table cells, and purpose-driven base names."""
        from core.service import KaKaFilterService

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        self.assertEqual(cfg["version"], 48)

        # 1. Backend save_config enforces strict text length caps & numeric bounds
        with tempfile.TemporaryDirectory() as tmp:
            svc = KaKaFilterService(pathlib.Path(tmp), bundle_root=PROJECT_ROOT)
            c0 = svc.storage.load_config()
            c0["idle_timeout_minutes"] = 99999
            c0["rules"][0]["title"] = "超长规则名称" * 40 + "\n换行符"
            c0["rules"][0]["section"] = "超长分类名称超过十个字"
            c0["rules"][0]["note"] = "注" * 500
            c0["rules"][0]["font_size"] = 500
            c0["price_tiers"][0]["name_zh"] = "超级无敌长档位名称超过二十个字" * 2
            c0["price_tiers"][0]["min_value"] = -50
            c0["stages"][0]["min_price"] = 10_000_000
            saved = svc.save_config(c0)

            self.assertEqual(saved["idle_timeout_minutes"], 1440)
            self.assertEqual(len(saved["rules"][0]["title"]), 150)
            self.assertNotIn("\n", saved["rules"][0]["title"])
            self.assertEqual(len(saved["rules"][0]["section"]), 10)
            self.assertEqual(len(saved["rules"][0]["note"]), 300)
            self.assertEqual(saved["rules"][0]["font_size"], 100)
            self.assertEqual(len(saved["price_tiers"][0]["name_zh"]), 20)
            self.assertEqual(saved["price_tiers"][0]["min_value"], 0.0)
            self.assertEqual(saved["stages"][0]["min_price"], 999999.0)

        # 2. Frontend wrapping rule title textarea (maxlength=150), category maxlength=10, adaptive wrapping CSS, & validation guards
        html_txt = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")
        css_txt = (PROJECT_ROOT / "web" / "styles.css").read_text(encoding="utf-8")
        app_js_txt = (PROJECT_ROOT / "web" / "app.js").read_text(encoding="utf-8")
        comp_js_txt = (PROJECT_ROOT / "web" / "ui_components.js").read_text(encoding="utf-8")
        self.assertIn('id="newRuleSectionInput" class="input" type="text" maxlength="10"', html_txt)
        self.assertIn('maxlength="10" data-rule-field="section"', app_js_txt)
        self.assertIn('class="input-cell rule-title-textarea auto-grow-textarea" rows="1" maxlength="150"', app_js_txt)
        self.assertIn('maxlength="150" data-single-line-submit="1" data-unified-title="1"', app_js_txt)
        self.assertIn('max="999999"', app_js_txt)
        self.assertIn("bindInputValidationGuards", comp_js_txt)
        self.assertIn("syncAutoTextareas", comp_js_txt)
        self.assertIn(".rule-title-textarea", css_txt)
        self.assertNotIn("height: auto !important;", css_txt)
        self.assertIn("overflow-wrap: anywhere;", css_txt)

    def test_v43_belt_bases_and_rare_quality_salvage(self) -> None:
        """v43: Heavy Belt & Utility Belt added to white/magic choice bases; dedicated leveling rare quality salvage rule added."""
        import copy
        from core.filter_builder import build_stage_filter_text

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        self.assertEqual(cfg["version"], 48)
        by_id = {r["id"]: r for r in cfg["rules"]}

        # 1. White & magic choice bases include Heavy Belt & Utility Belt (19 total, matching rare rule_0319)
        self.assertEqual(set(by_id["rule_0206"]["base_types"]), set(by_id["rule_0319"]["base_types"]))
        self.assertEqual(set(by_id["rule_0303"]["base_types"]), set(by_id["rule_0319"]["base_types"]))
        for rid in ("rule_0206", "rule_0303"):
            self.assertIn("Heavy Belt", by_id[rid]["base_types"])
            self.assertIn("Utility Belt", by_id[rid]["base_types"])
            self.assertIn("腰带", by_id[rid]["note"])

        # 2. Dedicated leveling rare quality salvage rule (rule_0322) + clean 25 salvagable classes on all 3 quality rules
        self.assertIn("rule_0322", by_id)
        r322 = by_id["rule_0322"]
        self.assertEqual(r322["section"], "开荒装备")
        self.assertEqual(r322["title"], "品质装备(稀有·换品质材料)")
        self.assertEqual(r322["stage_actions"]["campaign"], "Show")
        self.assertEqual(r322["stage_actions"]["endgame"], "Show")
        self.assertEqual(r322["stage_actions"]["late"], "Hide")
        self.assertEqual(r322["stage_actions"]["speed"], "Hide")
        self.assertEqual(r322["stage_actions"]["mf"], "Hide")
        self.assertIn("Rarity Rare", r322["extra_conditions"])
        self.assertIn("Quality >= 5", r322["extra_conditions"])
        self.assertIn("Quality >= 10", r322["stage_conditions"]["endgame"])

        for rid in ("rule_0322", "rule_0220", "rule_0223"):
            cls_set = set(by_id[rid]["classes"])
            self.assertEqual(len(cls_set), 25)
            for non_salvage in ("Quivers", "Amulets", "Rings", "Belts"):
                self.assertNotIn(non_salvage, cls_set)
            for wep_cls in ("One Hand Axes", "Two Hand Axes", "Flails"):
                self.assertIn(wep_cls, cls_set)

        # 3. v42 -> v43 migration adds belts, strips non-salvagable classes, and inserts rule_0322 before rule_0220
        with tempfile.TemporaryDirectory() as tmp:
            st = KaKaStorage(pathlib.Path(tmp), bundle_root=PROJECT_ROOT)
            v42_cfg = copy.deepcopy(cfg)
            v42_cfg["version"] = 42
            v42_cfg["rules"] = [r for r in v42_cfg["rules"] if r["id"] != "rule_0322"]
            for r in v42_cfg["rules"]:
                if r["id"] in ("rule_0206", "rule_0303"):
                    r["base_types"] = [b for b in r["base_types"] if b not in ("Heavy Belt", "Utility Belt")]
                elif r["id"] in ("rule_0220", "rule_0223"):
                    r["classes"] = list(r["classes"]) + ["Quivers", "Amulets", "Rings", "Belts"]
            st.save_config(v42_cfg)
            mig = st.load_config()
            self.assertEqual(mig["version"], 48)
            mig_by_id = {r["id"]: r for r in mig["rules"]}
            self.assertIn("Heavy Belt", mig_by_id["rule_0206"]["base_types"])
            self.assertIn("Utility Belt", mig_by_id["rule_0303"]["base_types"])
            self.assertIn("rule_0322", mig_by_id)
            self.assertLess(mig_by_id["rule_0322"]["order"], mig_by_id["rule_0220"]["order"])
            self.assertNotIn("Rings", mig_by_id["rule_0220"]["classes"])
            self.assertNotIn("Quivers", mig_by_id["rule_0223"]["classes"])

        # 4. Rendered campaign filter puts 品质装备(稀有·换品质材料) before 魔法/普通品质装 & 开荒稀有装备
        camp_stage = next(s for s in cfg["stages"] if s["id"] == "campaign")
        txt, _ = build_stage_filter_text(camp_stage, cfg, {})
        p_rare_q = txt.index("# 品质装备(稀有·换品质材料)")
        p_mag_q = txt.index("# 品质装备(魔法·换品质材料)")
        p_norm_q = txt.index("# 品质装备(普通·换品质材料)")
        p_sock = txt.index("# 带孔装备(拆巧匠石碎片)")
        p_rare_lvl = txt.index("# 开荒稀有装备")
        self.assertTrue(p_rare_q < p_mag_q < p_norm_q < p_sock < p_rare_lvl)
        p_white_choice = txt.index("# 白装 · 实用基底底材(胸甲/箭袋/首饰)")
        p_white_next = txt.index("# 白装 · 高物等首饰")
        self.assertIn('"Heavy Belt"', txt[p_white_choice:p_white_next])
        self.assertIn('"Utility Belt"', txt[p_white_choice:p_white_next])

    def test_v44_white_base_transparent_background_styles(self) -> None:
        """v44: All 7 white-base rules use translucent transparent dark bg with unique borders/text; v43->v44 preserves user custom bg."""
        import copy

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        self.assertEqual(cfg["version"], 48)
        by_id = {r["id"]: r for r in cfg["rules"]}

        white_rids = ("rule_0191", "rule_0192", "rule_0186", "rule_0187", "rule_0206", "rule_0205", "rule_0209")
        borders = [by_id[rid]["border_color"] for rid in white_rids]
        texts = [by_id[rid]["text_color"] for rid in white_rids]
        self.assertEqual(len(set(borders)), len(white_rids), "All 7 white-base rules should have distinct border colors")
        self.assertEqual(len(set(texts)), len(white_rids), "All 7 white-base rules should have distinct text colors")
        for rid in white_rids:
            tc = [int(x) for x in by_id[rid]["text_color"].split()[:3]]
            bc = [int(x) for x in by_id[rid]["border_color"].split()[:3]]
            self.assertGreaterEqual(min(tc), 215, f"{rid} text must stay predominantly white, got {tc}")
            self.assertLessEqual(max(tc) - min(tc), 16, f"{rid} text must stay low-saturation white, got {tc}")
            self.assertLessEqual(max(bc) - min(bc), 30, f"{rid} border must stay white/silver-white, got {bc}")

        with tempfile.TemporaryDirectory() as tmp:
            st = KaKaStorage(pathlib.Path(tmp), bundle_root=PROJECT_ROOT)
            v44_cfg = copy.deepcopy(cfg)
            v44_cfg["version"] = 44
            for r in v44_cfg["rules"]:
                if r["id"] == "rule_0186":
                    r["background_color"] = "0 0 0 160"  # previous v44 default -> should migrate to v45 pure white
                    r["border_color"] = "236 108 92"
                elif r["id"] == "rule_0191":
                    r["background_color"] = "88 12 44 220"  # user custom -> must preserve
            st.save_config(v44_cfg)
            mig = st.load_config()
            self.assertEqual(mig["version"], 48)
            m_by_id = {r["id"]: r for r in mig["rules"]}
            self.assertEqual(m_by_id["rule_0186"]["background_color"], "0 0 0 165")
            self.assertEqual(m_by_id["rule_0186"]["border_color"], "255 255 255")
            self.assertEqual(m_by_id["rule_0191"]["background_color"], "88 12 44 220")

    def test_v46_late_stage_ilvl_relaxed(self) -> None:
        """v46: Late-stage equipment ItemLevel thresholds relaxed (78+ white/magic top bases, 80+ white jewelry, 75+ rare/high-tier magic) while Speed/MF keep 82+ white."""
        import copy
        from core.filter_builder import build_stage_filter_text

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        self.assertEqual(cfg["version"], 48)
        by_id = {r["id"]: r for r in cfg["rules"]}

        # 1. White top bases (including Ancestral Tiara in rule_0187) allow ilvl 78-80 in Late, 82+ in Speed/MF
        self.assertIn("Ancestral Tiara", by_id["rule_0187"]["base_types"])
        for rid in ("rule_0186", "rule_0187", "rule_0206"):
            self.assertIn("ItemLevel >= 78", by_id[rid]["stage_conditions"]["late"])
            self.assertIn("ItemLevel >= 82", by_id[rid]["stage_conditions"]["speed"])
            self.assertIn("ItemLevel >= 82", by_id[rid]["stage_conditions"]["mf"])
        self.assertEqual(by_id["rule_0205"]["title"], "白装 · 高物等首饰")
        self.assertIn("ItemLevel >= 80", by_id["rule_0205"]["stage_conditions"]["late"])
        self.assertIn("ItemLevel >= 82", by_id["rule_0205"]["stage_conditions"]["speed"])

        # 2. Magic top bases 78+ in Late; high-tier magic & rare bases 75+ in Late
        for rid in ("rule_0301", "rule_0302", "rule_0303"):
            self.assertIn("ItemLevel >= 78", by_id[rid]["stage_conditions"]["late"])
        for rid in ("rule_0217", "rule_0311", "rule_0317", "rule_0319", "rule_0320"):
            self.assertIn("ItemLevel >= 75", by_id[rid]["stage_conditions"]["late"])

        # 3. Rendered Late filter emits ItemLevel >= 78 for rule_0187 (showing ilvl 80 Ancestral Tiara!)
        late_stage = next(s for s in cfg["stages"] if s["id"] == "late")
        late_txt, _ = build_stage_filter_text(late_stage, cfg, {})
        p187 = late_txt.index("# 白装 · 优秀防具底材(高基础防)")
        p206 = late_txt.index("# 白装 · 实用基底底材(胸甲/箭袋/首饰)")
        block_187 = late_txt[p187:p206]
        self.assertIn('"Ancestral Tiara"', block_187)
        self.assertIn("ItemLevel >= 78", block_187)

        # 4. v45 -> v46 migration relaxes thresholds cleanly
        with tempfile.TemporaryDirectory() as tmp:
            st = KaKaStorage(pathlib.Path(tmp), bundle_root=PROJECT_ROOT)
            v45_cfg = copy.deepcopy(cfg)
            v45_cfg["version"] = 45
            for r in v45_cfg["rules"]:
                if r["id"] == "rule_0187":
                    r["extra_conditions"] = ["Rarity Normal", "Corrupted False", "ItemLevel >= 81"]
                    r["stage_conditions"]["late"] = ["Rarity Normal", "Corrupted False", "ItemLevel >= 81"]
                elif r["id"] == "rule_0302":
                    r["stage_conditions"]["late"] = ["Rarity Magic", "Corrupted False", "ItemLevel >= 80", "UnidentifiedItemTier >= 2"]
                elif r["id"] == "rule_0317":
                    r["stage_conditions"]["late"] = ["Rarity Rare", "Corrupted False", "ItemLevel >= 78", "UnidentifiedItemTier >= 2"]
            st.save_config(v45_cfg)
            mig = st.load_config()
            self.assertEqual(mig["version"], 48)
            m_by_id = {r["id"]: r for r in mig["rules"]}
            self.assertIn("ItemLevel >= 78", m_by_id["rule_0187"]["stage_conditions"]["late"])
            self.assertIn("ItemLevel >= 78", m_by_id["rule_0302"]["stage_conditions"]["late"])
            self.assertIn("ItemLevel >= 75", m_by_id["rule_0317"]["stage_conditions"]["late"])

    def test_v47_weapon_base_stage_split(self) -> None:
        """v47: Superseded mid-tier martial weapons moved to campaign/endgame transition rule_0323; Fanatic Bow & Akoyan Spear added to endgame weapon rules."""
        import copy
        from core.filter_builder import build_stage_filter_text

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        self.assertEqual(cfg["version"], 48)
        by_id = {r["id"]: r for r in cfg["rules"]}

        mid_tier = ("Tribal Bow", "Greatbow", "Seaglass Spear", "Helix Spear", "Morning Star", "Giant Maul")
        for rid in ("rule_0186", "rule_0301", "rule_0311"):
            bts = by_id[rid]["base_types"]
            for old_bt in mid_tier:
                self.assertNotIn(old_bt, bts, f"{old_bt} should be removed from {rid}")
            self.assertIn("Fanatic Bow", bts)
            self.assertIn("Akoyan Spear", bts)

        # Unique-implicit endgame bases stay intact in rule_0186
        for keep_bt in ("Sinister Quarterstaff", "Trarthan Cannon", "Cinquedea", "Charged Dirk", "Withered Wand", "Rattling Sceptre"):
            self.assertIn(keep_bt, by_id["rule_0186"]["base_types"])

        # Transition rule_0323: Show in campaign & endgame (50..77), Hide from late onward
        self.assertIn("rule_0323", by_id)
        r323 = by_id["rule_0323"]
        self.assertEqual(r323["section"], "白装底材")
        self.assertEqual(set(r323["base_types"]), set(mid_tier))
        self.assertIn("ItemLevel >= 50", r323["extra_conditions"])
        self.assertIn("ItemLevel < 78", r323["extra_conditions"])
        self.assertEqual(r323["stage_actions"]["campaign"], "Show")
        self.assertEqual(r323["stage_actions"]["endgame"], "Show")
        for late_st in ("late", "speed", "mf", "price_only"):
            self.assertEqual(r323["stage_actions"][late_st], "Hide")

        # Late filter never Shows Tribal Bow as a white base
        late_stage = next(s for s in cfg["stages"] if s["id"] == "late")
        late_txt, _ = build_stage_filter_text(late_stage, cfg, {})
        p186 = late_txt.index("# 白装 · 武器")
        p323 = late_txt.index("# 白装 · 过渡武器底材")
        self.assertNotIn('"Tribal Bow"', late_txt[p186:p323])
        self.assertIn('"Fanatic Bow"', late_txt[p186:p323])
        self.assertIn("Hide # 白装 · 过渡武器底材", late_txt)

        # v46 -> v47 migration
        with tempfile.TemporaryDirectory() as tmp:
            st = KaKaStorage(pathlib.Path(tmp), bundle_root=PROJECT_ROOT)
            v46_cfg = copy.deepcopy(cfg)
            v46_cfg["version"] = 46
            v46_cfg["rules"] = [r for r in v46_cfg["rules"] if r["id"] != "rule_0323"]
            for r in v46_cfg["rules"]:
                if r["id"] == "rule_0186":
                    r["base_types"] = [b for b in r["base_types"] if b not in ("Fanatic Bow", "Akoyan Spear")] + ["Tribal Bow", "Greatbow"]
            st.save_config(v46_cfg)
            mig = st.load_config()
            self.assertEqual(mig["version"], 48)
            m_by_id = {r["id"]: r for r in mig["rules"]}
            self.assertIn("rule_0323", m_by_id)
            self.assertNotIn("Tribal Bow", m_by_id["rule_0186"]["base_types"])
            self.assertIn("Fanatic Bow", m_by_id["rule_0186"]["base_types"])

    def test_v48_shadowing_fixes_and_docs(self) -> None:
        """v48: Fix 3 Hide-before-Show shadowing bugs (Chance bases vs 82+ belts, Magic res rings vs T4/T5 magic rings, Prospero's Coin vs leveling gear) + sync Late desc."""
        import copy
        from core.filter_builder import build_stage_filter_text

        storage = KaKaStorage(PROJECT_ROOT)
        cfg = storage.build_default_config()
        self.assertEqual(cfg["version"], 48)
        by_id = {r["id"]: r for r in cfg["rules"]}

        # 1. Template order prevents Hide-before-Show shadowing
        self.assertLess(by_id["rule_0206"]["order"], by_id["rule_0191"]["order"])
        self.assertLess(by_id["rule_0205"]["order"], by_id["rule_0191"]["order"])
        self.assertLess(by_id["rule_0217"]["order"], by_id["rule_0210"]["order"])

        # 2. Rendered MF & Pure Price filters emit Show rules before overlapping Hide rules, and hoist Prospero's Coin before gear
        for sid in ("late", "speed", "mf", "price_only"):
            st_obj = next(s for s in cfg["stages"] if s["id"] == sid)
            txt, _ = build_stage_filter_text(st_obj, cfg, {})
            self.assertLess(txt.index("# 白装 · 实用基底底材(胸甲/箭袋/首饰)"), txt.index("# 机会石底材"))
            self.assertLess(txt.index("# 魔法 · 高阶级通用蓝装"), txt.index("# 魔法 · 抗性戒指"))
            self.assertLess(txt.index("# 灵魂硬币"), txt.index("# 开荒首饰(普通)"))
            self.assertLess(txt.index("# 任务道具"), txt.index("# 开荒首饰(普通)"))

        # 3. Late stage description updated & v47 -> v48 migration fixes legacy rule orders
        late_s = next(s for s in cfg["stages"] if s["id"] == "late")
        self.assertIn("78+", late_s["description_zh"])
        self.assertIn("75+", late_s["description_zh"])

        with tempfile.TemporaryDirectory() as tmp:
            st = KaKaStorage(pathlib.Path(tmp), bundle_root=PROJECT_ROOT)
            v47_cfg = copy.deepcopy(cfg)
            v47_cfg["version"] = 47
            # Simulate old v47 order: move rule_0191 before rule_0206 and rule_0210 before rule_0217
            rlist = v47_cfg["rules"]
            r191 = next(r for r in rlist if r["id"] == "rule_0191")
            rlist.remove(r191)
            rlist.insert(next(i for i, r in enumerate(rlist) if r["id"] == "rule_0206"), r191)
            r210 = next(r for r in rlist if r["id"] == "rule_0210")
            rlist.remove(r210)
            rlist.insert(next(i for i, r in enumerate(rlist) if r["id"] == "rule_0217"), r210)
            for s in v47_cfg["stages"]:
                if s["id"] == "late":
                    s["description_zh"] = "中后期进阶刷图阶段：实时隐藏低于 0.5E 的杂物材料，热门装备收紧至物等80+、阶级4+、品质15%+，保留核心功能通货。"
            st.save_config(v47_cfg)
            mig = st.load_config()
            self.assertEqual(mig["version"], 48)
            m_by_id = {r["id"]: r for r in mig["rules"]}
            self.assertLess(m_by_id["rule_0206"]["order"], m_by_id["rule_0191"]["order"])
            self.assertLess(m_by_id["rule_0217"]["order"], m_by_id["rule_0210"]["order"])
            m_late = next(s for s in mig["stages"] if s["id"] == "late")
            self.assertIn("78+", m_late["description_zh"])


if __name__ == "__main__":
    unittest.main()
