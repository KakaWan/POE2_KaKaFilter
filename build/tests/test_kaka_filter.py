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
        self.assertEqual(by_id["tier_low"]["text_color"], "255 244 214")
        self.assertEqual(by_id["tier_low"]["border_color"], "224 182 96")
        self.assertEqual(by_id["tier_low"]["background_color"], "56 44 28 242")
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
            self.assertEqual(len(res["files"]), 5)
            out_dir = pathlib.Path(tmp)
            expected_names = {
                "卡卡过滤[1].剧情.filter",
                "卡卡过滤[2].异界.filter",
                "卡卡过滤[3].后期.filter",
                "卡卡过滤[4].速刷.filter",
                "卡卡过滤[5].打宝.filter",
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
                self.assertEqual(len(data["config"]["stages"]), 5)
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
        self.assertEqual(by_eng["Uncut Skill Gem (Level 20)"]["item_name"], "未切割技能宝石 (20级)")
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
        self.assertNotEqual(tiers_by_id["tier_d1"]["background_color"], by_title["稀有装备"]["background_color"])
        self.assertNotEqual(tiers_by_id["tier_d1"]["text_color"], by_title["稀有装备"]["text_color"])
        self.assertEqual(by_title["稀有装备"]["play_effect"], "")

        # 100D White-Red-Gold must be the ONLY pure white background (no clash with tablets, meta normal gear, or uniques)
        t0_bg = tiers_by_id["tier_d100"]["background_color"]
        for title in ("先驱石板筛选", "热门装备(普通)", "卡兰德之触", "先祖秘藏日志"):
            self.assertNotEqual(by_title[title]["background_color"], t0_bg)

        # 30D Red-Gold must NOT clash with high-iLvl gear (emerald green)
        self.assertNotEqual(tiers_by_id["tier_d30"]["background_color"], by_title["高物等武器"]["background_color"])
        self.assertEqual(by_title["高物等武器"]["play_effect"], "Green")

        # 10D Purple-Gold must NOT clash with exceptional gear (deep plum-magenta / Pink)
        self.assertNotEqual(tiers_by_id["tier_d10"]["background_color"], by_title["卓越品质装备"]["background_color"])
        self.assertEqual(by_title["卓越品质装备"]["play_effect"], "Pink")

        # 1C Bright-Blue must NOT clash with Magic gear or Identified gear
        self.assertNotEqual(tiers_by_id["tier_c1"]["background_color"], by_title["魔法装备(40级后兜底)"]["background_color"])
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

    def test_new_item_discovery_class_inference_and_standalone_rules(self) -> None:
        from core.models import infer_poe2_item_class
        from core.service import KaKaFilterService

        # 1. Verify accurate POE2 Class inference for various new item types
        self.assertEqual(infer_poe2_item_class("Azmeri Reliquary Key", "地图碎片"), "Vault Keys")
        self.assertEqual(infer_poe2_item_class("Bat Idol", "雕像"), "Augment")
        self.assertEqual(infer_poe2_item_class("Jiquani's Soul Core of Severing", "灵核"), "Augment")
        self.assertEqual(infer_poe2_item_class("Perfect Charging Rune", "符文"), "Augment")
        self.assertEqual(infer_poe2_item_class("Omen of Light", "预兆"), "Omen")
        self.assertEqual(infer_poe2_item_class("Uncut Spirit Gem (Level 8)", "技能宝石"), "Uncut Spirit Gems")
        self.assertEqual(infer_poe2_item_class("Bloodbound Essence", "精华"), "Stackable Currency")
        self.assertEqual(infer_poe2_item_class("Abyss Tablet", "先驱徽记"), "Tablet")

        # 1b. Verify true POE2 template matching produces zero false positives on existing items
        real_svc = KaKaFilterService(PROJECT_ROOT)
        matcher = real_svc._build_template_matcher()
        self.assertTrue(matcher("Uncut Spirit Gem (Level 8)", "Uncut Spirit Gems"))
        self.assertTrue(matcher("Azmeri Reliquary Key", "Vault Keys"))
        self.assertTrue(matcher("Jiquani's Soul Core of Severing", "Augment"))
        self.assertTrue(matcher("Bat Idol", "Augment"))
        self.assertTrue(matcher("Lesser Essence of Abrasion", "Stackable Currency"))
        # Truly uncovered new 1.0.1 Essences must be detected!
        self.assertFalse(matcher("Bloodbound Essence", "Stackable Currency"))
        self.assertFalse(matcher("Essence of the Sanguar", "Stackable Currency"))

        # 2. Verify persistent 7-day delta-new detection, persistence across re-fetches, acknowledge, & standalone rule emission
        with tempfile.TemporaryDirectory() as tmp:
            svc = KaKaFilterService(pathlib.Path(tmp))
            prev_snap = sanitize_summary_payload(SAMPLE_API_PAYLOAD)
            new_payload = [
                *SAMPLE_API_PAYLOAD,
                {
                    "category_label": "雕像",
                    "items": [
                        {
                            "item_name": "蝙蝠雕像",
                            "engname": "Bat Idol",
                            "currency_unit": "d",
                            "latest_buy1": 20,
                            "latest_sell1": 20,
                            "error": False,
                        }
                    ],
                },
            ]
            t0 = 1_800_000_000.0
            cur_snap = sanitize_summary_payload(new_payload)
            cur_snap = svc._annotate_items_discovery(cur_snap, prev_snapshot=prev_snap, mark_diff=True, now_epoch=t0)
            self.assertEqual(cur_snap["discovery"]["new_market_count"], 1)
            bat = next(it for it in cur_snap["items"] if it["engname"] == "Bat Idol")
            self.assertTrue(bat["is_new"])
            self.assertEqual(bat["inferred_class"], "Augment")

            # Subsequent update 10 days later must KEEP Bat Idol marked as NEW (within 14-day window!)
            cur_snap2 = sanitize_summary_payload(new_payload)
            cur_snap2 = svc._annotate_items_discovery(cur_snap2, prev_snapshot=cur_snap, mark_diff=True, now_epoch=t0 + 10 * 86400)
            self.assertEqual(cur_snap2["discovery"]["new_market_count"], 1)
            bat2 = next(it for it in cur_snap2["items"] if it["engname"] == "Bat Idol")
            self.assertTrue(bat2["is_new"])

            # After 15 days (past 14-day window), NEW flag naturally expires
            cur_snap3 = sanitize_summary_payload(new_payload)
            cur_snap3 = svc._annotate_items_discovery(cur_snap3, prev_snapshot=cur_snap2, mark_diff=True, now_epoch=t0 + 15 * 86400)
            self.assertEqual(cur_snap3["discovery"]["new_market_count"], 0)

            # Manual acknowledge clears active NEW badges immediately
            svc.acknowledge_new_items()
            cur_snap4 = sanitize_summary_payload(new_payload)
            cur_snap4 = svc._annotate_items_discovery(cur_snap4, prev_snapshot=cur_snap, mark_diff=True, now_epoch=t0 + 3600)
            self.assertEqual(cur_snap4["discovery"]["new_market_count"], 0)

            cfg = KaKaStorage(PROJECT_ROOT).build_default_config()
            speed_stage = next(s for s in cfg["stages"] if s["id"] == "speed")
            txt, _ = build_stage_filter_text(speed_stage, cfg, cur_snap)
            self.assertIn("新增物品独立规则", txt)
            self.assertIn("[本次新增·Augment·", txt)
            self.assertIn('BaseType == "Bat Idol"', txt)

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

        # In 开荒装备, 阶级装备(稀有) MUST precede 稀有装备, and 阶级装备(魔法) MUST precede 魔法装备!
        pos_tier_rare = txt.find("Show # 阶级装备(稀有)")
        pos_rare = txt.find("Show # 稀有装备")
        pos_tier_magic = txt.find("Show # 阶级装备(魔法)")
        pos_magic = txt.find("Hide # 魔法装备")
        self.assertGreater(pos_tier_rare, 0)
        self.assertGreater(pos_rare, pos_tier_rare, "阶级装备(稀有) was shadowed by 稀有装备!")
        self.assertGreater(pos_tier_magic, 0)
        self.assertGreater(pos_magic, pos_tier_magic, "阶级装备(魔法) was shadowed by Hide # 魔法装备!")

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
                "id": "rule_stage_chance",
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
        # 3. Single-item lock (Priority 1) on Divine Orb MUST beat fixed_hide rule (Priority 2) on Divine Orb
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

        # Verify key progression differences from Endgame -> Late (referencing 进阶 defaults)
        self.assertIn("ItemLevel >= 80", find_block("Show # 热门装备(普通)"))
        self.assertIn("UnidentifiedItemTier >= 4", find_block("Show # 阶级装备(稀有)"))
        self.assertIn("Quality >= 15", find_block("Show # 品质装备(普通)"))
        self.assertIn("Quality >= 10", find_block("Show # 品质药剂"))
        self.assertIn("Quality >= 10", find_block("Show # 品质咒符"))
        self.assertTrue(find_block("Hide # 稀有装备").startswith("Hide"))
        self.assertTrue(find_block("Hide # 剩余项链、戒指(稀有)").startswith("Hide"))
        self.assertTrue(find_block("Hide # 终极生命/魔力药剂(普通)").startswith("Hide"))
        # Orb of Augmentation remains Show in Late (only hidden starting in Speed)
        aug_blk = next(b for b in blocks if '"Orb of Augmentation"' in b)
        self.assertTrue(aug_blk.startswith("Show"))
        # Shards (Transmutation/Regal/Artificer) are Show in Campaign & Endgame, Hide in Late+
        shards = next(r for r in cfg["rules"] if r["title"] == "蜕变、富豪、巧匠碎片")
        self.assertEqual(shards["stage_actions"]["campaign"], "Show")
        self.assertEqual(shards["stage_actions"]["endgame"], "Show")
        self.assertEqual(shards["stage_actions"]["late"], "Hide")
        # Duplicate-titled 卓越三孔装备(单手/防具) keeps Sockets 3 without Corrupted False across all stages
        sock3_onehand = next(r for r in cfg["rules"] if r["title"] == "卓越三孔装备(单手/防具)")
        self.assertEqual(sock3_onehand["extra_conditions"], ["Sockets 3"])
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
            self.assertEqual([s["id"] for s in migrated["stages"]], ["campaign", "endgame", "late", "speed", "mf"])
            self.assertEqual([s["filename"] for s in migrated["stages"]], [
                "卡卡过滤[1].剧情.filter",
                "卡卡过滤[2].异界.filter",
                "卡卡过滤[3].后期.filter",
                "卡卡过滤[4].速刷.filter",
                "卡卡过滤[5].打宝.filter",
            ])
            # User's custom min_price on speed (2.0 E) preserved, and deprecated price_only removed cleanly!
            sp = next(s for s in migrated["stages"] if s["id"] == "speed")
            self.assertEqual(sp["min_price"], 2.0)
            # Custom rule inherits endgame action ("Show"); template rule "稀有装备" gets late default ("Hide")!
            r_custom = next(r for r in migrated["rules"] if r["id"] == "rule_custom_keep")
            r_rare = next(r for r in migrated["rules"] if r["id"] == "rule_tpl_rare")
            self.assertEqual(r_custom["stage_actions"]["late"], "Show")
            self.assertEqual(r_rare["stage_actions"]["late"], "Hide")
            self.assertNotIn("price_only", r_custom["stage_actions"])
            self.assertNotIn("price_only", r_rare["stage_actions"])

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
            self.assertEqual(len(list(out_dir.glob("*.filter"))), 5)
            self.assertEqual(custom_divine.read_bytes(), b"CUSTOM_USER_VOICE_KEEP")
            self.assertGreater(res_keep["sound_sync"]["added"], 100)

            # 2. replace_sounds=True: deletes entire 卡卡过滤 folder and recreates everything fresh
            (out_dir / "卡卡过滤[6].仅价格.filter").write_text("# stale again", encoding="utf-8")
            res_rep = generate_all_filters(
                cfg, snap, storage.sound_dir, resolved_output_dir=out_dir, replace_sounds=True
            )
            self.assertFalse((out_dir / "卡卡过滤[6].仅价格.filter").exists())
            self.assertEqual(len(list(out_dir.glob("*.filter"))), 5)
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
            self.assertEqual(len(cfg0["stages"]), 5)

            # 1. Create custom stage #6 cloned from 'mf'
            res6 = service.create_stage(
                name="攻坚",
                template_stage_id="mf",
                short_label="攻",
                min_price=1.0,
                min_price_unit="c",
                hide_below_min=True,
            )
            st6 = res6["stage"]
            self.assertEqual(st6["order"], 6)
            self.assertEqual(st6["filename"], "卡卡过滤[6].攻坚.filter")
            self.assertEqual(st6["short_label"], "攻")
            self.assertTrue(st6["is_custom"])
            # Every rule must have stage_actions[st6.id] cloned identically from 'mf'
            for r in res6["config"]["rules"]:
                self.assertEqual(r["stage_actions"][st6["id"]], r["stage_actions"]["mf"])
                if "mf" in (r.get("stage_conditions") or {}):
                    self.assertEqual(r["stage_conditions"][st6["id"]], r["stage_conditions"]["mf"])

            # 2. Generate filters -> produces 6 files including 卡卡过滤[6].攻坚.filter
            out_dir = tmp_root / "WeGameFilters" / "卡卡过滤"
            gen6 = generate_all_filters(res6["config"], snap, service.storage.sound_dir, resolved_output_dir=out_dir)
            self.assertEqual(len(gen6["files"]), 6)
            self.assertTrue((out_dir / "卡卡过滤[6].攻坚.filter").is_file())

            # 3. Create stages #7..#10 (cloning #7 from custom stage #6), then #11 MUST fail!
            res7 = service.create_stage(name="刷碑牌", template_stage_id=st6["id"], short_label="碑")
            st7_id = res7["stage"]["id"]
            self.assertEqual(res7["stage"]["filename"], "卡卡过滤[7].刷碑牌.filter")
            service.create_stage(name="阶段8", template_stage_id="late")
            service.create_stage(name="阶段9", template_stage_id="speed")
            res10 = service.create_stage(name="阶段10", template_stage_id="endgame")
            self.assertEqual(len(res10["config"]["stages"]), 10)
            with self.assertRaises(ValueError):
                service.create_stage(name="阶段11", template_stage_id="campaign")

            # 4. Built-in stage cannot be deleted
            with self.assertRaises(ValueError):
                service.delete_stage("mf")

            # 5. Delete custom stage #6 -> remaining renumber cleanly (#7 becomes [6]) & rule toggles cleaned
            del_res = service.delete_stage(st6["id"])
            rem_stages = del_res["config"]["stages"]
            self.assertEqual(len(rem_stages), 9)
            st7_after = next(s for s in rem_stages if s["id"] == st7_id)
            self.assertEqual(st7_after["order"], 6)
            self.assertEqual(st7_after["filename"], "卡卡过滤[6].刷碑牌.filter")
            for r in del_res["config"]["rules"]:
                self.assertNotIn(st6["id"], r.get("stage_actions") or {})
                self.assertIn(st7_id, r.get("stage_actions") or {})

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

        # 1. Campaign & Endgame: 点金石 / 瓦尔宝珠 / 崇高石 get Jianxin orange highlight + minimap + beam + voice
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
                self.assertIn("SetFontSize 44", blks[0])
                self.assertIn("MinimapIcon 1 Orange Circle", blks[0])
                self.assertIn("PlayEffect Orange Temp", blks[0])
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
            self.assertEqual(len(ore), 1)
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
            self.assertEqual(migrated["version"], 9)
            tl = next(t for t in migrated["price_tiers"] if t["id"] == "tier_low")
            self.assertEqual(tl["sound_mode"], "keep")
            self.assertEqual(tl["voice_level"], "low")
            self.assertEqual(tl["font_size"], 40)
            self.assertEqual(tl["background_color"], "56 44 28 242")
            for tr in migrated["price_tiers"]:
                self.assertFalse(tr["disable_drop_sound"])
                self.assertIn(tr.get("voice_level"), ("jackpot", "ultra", "high", "mid", "low"))
            for bt in ("Orb of Alchemy", "Vaal Orb", "Orb of Chance", "Vaal Arcanist's Infuser", "Vaal Siphoner"):
                r_hit = next(r for r in migrated["rules"] if r.get("base_types") == [bt])
                self.assertEqual(r_hit["price_mode"], "stage_default", f"{bt} should migrate to stage_default")
            # Synthetic international "(Level N)" uncut gem rows must never emit bogus BaseType blocks in Layer 3
            snap_with_gem = {
                **snapshot,
                "items": [
                    *snapshot["items"],
                    {"engname": "Uncut Spirit Gem (Level 11)", "item_name": "未切割精魂宝石 (11级)", "category": "技能宝石", "price_e": 30.0, "price_c": 0.88},
                ],
            }
            eg_txt2, _ = build_stage_filter_text(eg_st, cfg, snap_with_gem, sound_prefix="卡卡音效", available_sounds=available_sounds)
            self.assertNotIn("Uncut Spirit Gem (Level 11)", eg_txt2)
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
                self.assertEqual(sim_first_match(txt, "Stackable Currency", "Scroll of Wisdom", area_level=35), "Hide")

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


if __name__ == "__main__":
    unittest.main()
