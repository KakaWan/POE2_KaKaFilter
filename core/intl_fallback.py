"""International reference price source (poe.ninja POE2) — strictly fill-missing-only, never overwrites CN."""

from __future__ import annotations

import base64
import concurrent.futures
import gzip
import json
import math
import re
import time
import urllib.parse
import urllib.request
from typing import Any

from .models import BASE_TYPE_ALIASES, normalize_exchange_category, sort_exchange_categories
from .tablets import DEFAULT_TABLET_API_BASE
from .zh_names import translate_item_name_zh

POE2DB_ICON_BASE = "https://cdn.poe2db.tw/image/Art/"


def decode_trade2_static_icon(img_raw: str) -> tuple[str, str]:
    """Decode official Trade2 `/gen/image/<base64>/...` into (primary_poe2db_webp, cn_qq_fallback).

    Decoding the embedded official `{"f": "2DItems/..."}` path yields a fast, CORS-free
    `cdn.poe2db.tw/image/Art/{f}.webp` primary icon while retaining Tencent's official
    `https://poe.game.qq.com/gen/image/...` as automatic browser fallback.
    """
    raw = str(img_raw or "").strip()
    if not raw:
        return "", ""
    qq_url = f"{CN_TRADE2_ICON_BASE}{raw}" if raw.startswith("/") else raw
    if "/gen/image/" in raw:
        try:
            b64_part = raw.split("/gen/image/", 1)[1].split("/", 1)[0]
            pad = "=" * (-len(b64_part) % 4)
            decoded = base64.b64decode(b64_part + pad).decode("utf-8", errors="ignore")
            arr = json.loads(decoded)
            if isinstance(arr, list) and len(arr) >= 3 and isinstance(arr[2], dict):
                art_f = str(arr[2].get("f") or "").strip().lstrip("/")
                if art_f:
                    primary = f"{POE2DB_ICON_BASE}{art_f}.webp"
                    return primary, qq_url
        except Exception:
            pass
    return qq_url, ""

_LEVEL_SUFFIX_RE = re.compile(r"\s+\(Level\s+\d+\)$")
_VALID_LEVEL_BASE_PREFIXES = (
    "Uncut Skill Gem",
    "Uncut Spirit Gem",
    "Uncut Support Gem",
    "Thaumaturgic Flux",
)

CN_TRADE2_STATIC_URL = "https://poe.game.qq.com/api/trade2/data/static"
CN_TRADE2_ICON_BASE = "https://poe.game.qq.com"

# Explicit Trade2 /api/trade2/data/static id -> canonical POE2 English BaseType mappings
# (handles Zarokh Reliquary Key sub-variants sharing 1 BaseType, plus newest 0.5/1.0 entries)
TRADE2_STATIC_ID_TO_EN: dict[str, str] = {
    "against-the-darkness": "Zarokh's Reliquary Key",
    "sandstorm-visage": "Zarokh's Reliquary Key",
    "blessed-bonds": "Zarokh's Reliquary Key",
    "sekhemas-resolve": "Zarokh's Reliquary Key",
    "temporalis": "Zarokh's Reliquary Key",
    "idol-of-estazunti": "Idol of Estazunti",
    "runic-splinter": "Runic Splinter",
    "primary-calamity-fragment": "Primary Calamity Fragment",
    "secondary-calamity-fragment": "Secondary Calamity Fragment",
    "tertiary-calamity-fragment": "Tertiary Calamity Fragment",
    "bloodstone-of-sevira": "Bloodstone of Sevira",
    "liquid-verisium": "Liquid Verisium",
    "lesser-vision-rune": "Lesser Vision Rune",
    "vision-rune": "Vision Rune",
    "greater-vision-rune": "Greater Vision Rune",
    "perfect-vision-rune": "Perfect Vision Rune",
    "lesser-charging-rune": "Lesser Charging Rune",
    "lavish-wombgift": "Lavish Wombgift",
    "ornate-wombgift": "Ornate Wombgift",
    "banded-wombgift": "Banded Wombgift",
    "signet-wombgift": "Signet Wombgift",
    "revelatory-wombgift": "Revelatory Wombgift",
    "petition-splinter": "Petition Splinter",
    "omen-of-corruption": "Omen of Corruption",
    "omen-of-homogenising-exaltation": "Omen of Homogenising Exaltation",
    "omen-of-homogenising-coronation": "Omen of Homogenising Coronation",
}

_STATIC_UNCUT_ID_RE = re.compile(r"^uncut-(skill|spirit|support)-gem-(\d+)$")
_STATIC_FLUX_ID_RE = re.compile(r"^thaumaturgic-flux-(\d+)$")
_NORM_ZH_RE = re.compile(r"[\s\(\)（）的]+")


def _normalize_intl_basetype(raw_name: str) -> str | None:
    """Clean poe.ninja display variants into valid POE2 BaseType strings (or None if non-filterable)."""
    name = raw_name.strip()
    if not name or '"' in name:
        return None
    # poe.ninja appends ": <Variant>" to some Reliquary Keys (e.g. "Zarokh's Reliquary Key: Against the Darkness")
    if ":" in name:
        name = name.split(":", 1)[0].strip()
    # Only Uncut Skill/Spirit/Support Gems have "(Level N)" as part of their true POE2 BaseType
    if _LEVEL_SUFFIX_RE.search(name) and not name.startswith(_VALID_LEVEL_BASE_PREFIXES):
        return None
    return BASE_TYPE_ALIASES.get(name, name)

NINJA_EXCHANGE_URL = "https://poe.ninja/poe2/api/economy/exchange/current/overview"
NINJA_INDEX_URL = "https://poe.ninja/poe2/api/data/index-state"

# Exchange categories to query concurrently for filling items missing from CN poecurrency.top
NINJA_EXCHANGE_CATEGORIES: list[tuple[str, str]] = [
    ("Currency", "通货仓库"),
    ("Fragments", "地图碎片"),
    ("Essences", "精华"),
    ("Delirium", "液化情感"),
    ("Ritual", "预兆"),
    ("Breach", "催化剂"),
    ("Expedition", "先祖秘藏"),
    ("Abyss", "深渊通货"),
    ("Runes", "符文"),
    ("SoulCores", "灵核"),
    ("Idols", "雕像"),
    ("LineageSupportGems", "血脉辅助宝石"),
    ("UncutGems", "技能宝石"),
]


def _fetch_json_gzip(url: str, timeout: int = 10, retries: int = 2) -> Any:
    """Fetch JSON supporting gzip with brief backoff retries on transient partial reads."""
    last_exc: Exception | None = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) KaKaFilter/1.0",
                    "Accept": "application/json",
                    "Accept-Encoding": "gzip",
                },
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
                if (resp.headers.get("Content-Encoding") or "").lower() == "gzip":
                    raw = gzip.decompress(raw)
                return json.loads(raw.decode("utf-8", errors="replace"))
        except Exception as exc:
            last_exc = exc
            if attempt < retries:
                time.sleep(0.35 * (attempt + 1))
    raise RuntimeError(str(last_exc))


def fetch_available_leagues(
    tablet_api_base: str = DEFAULT_TABLET_API_BASE,
    timeout: int = 7,
) -> tuple[str, list[str]]:
    """Return (default_league, league_names) from public POE2 league catalog."""
    default_league = "Conquerors of Wraeclast"
    names: list[str] = []

    try:
        data = _fetch_json_gzip(f"{tablet_api_base.rstrip('/')}/api/v1/leagues", timeout=timeout, retries=0)
        if isinstance(data, dict):
            if data.get("default"):
                default_league = str(data["default"]).strip()
            for row in data.get("data") or []:
                if isinstance(row, dict) and row.get("name"):
                    nm = str(row["name"]).strip()
                    if nm and nm not in names:
                        names.append(nm)
    except Exception:
        pass

    if not names:
        try:
            idx = _fetch_json_gzip(NINJA_INDEX_URL, timeout=timeout, retries=1)
            if isinstance(idx, dict):
                for lg in idx.get("economyLeagues") or []:
                    if isinstance(lg, dict) and lg.get("name"):
                        nm = str(lg["name"]).strip()
                        if nm and nm not in names:
                            names.append(nm)
                if names:
                    default_league = names[0]
        except Exception:
            pass

    if default_league not in names:
        names.insert(0, default_league)
    return default_league, names


def discover_intl_league(
    configured_league: str = "",
    tablet_api_base: str = DEFAULT_TABLET_API_BASE,
    timeout: int = 7,
) -> tuple[str, list[str]]:
    """Resolve active international POE2 league plus discovered league options."""
    default_league, names = fetch_available_leagues(tablet_api_base=tablet_api_base, timeout=timeout)
    if configured_league and configured_league.strip().lower() not in ("", "auto"):
        chosen = configured_league.strip()
        if chosen not in names:
            names.append(chosen)
        return chosen, names
    return default_league, names


def parse_ninja_exchange_overview(
    payload: dict[str, Any],
    category_label_zh: str,
    cn_divine_rate: float | None,
    cn_chaos_rate: float | None = None,
    cn_name_lookup: dict[str, str] | None = None,
) -> list[dict[str, Any]]:
    """Convert a poe.ninja POE2 exchange overview response into normalized fallback items."""
    if not isinstance(payload, dict):
        return []
    core = payload.get("core") or {}
    primary = str(core.get("primary") or "divine").lower()
    rates = core.get("rates") or {}
    intl_d_to_e = float(rates.get("exalted") or 0.0) if primary == "divine" else 0.0

    # Map item id -> metadata
    meta_by_id: dict[str, dict[str, Any]] = {}
    for it in payload.get("items") or []:
        if isinstance(it, dict) and it.get("id"):
            meta_by_id[str(it["id"])] = it

    out: list[dict[str, Any]] = []
    for line in payload.get("lines") or []:
        if not isinstance(line, dict):
            continue
        item_id = str(line.get("id") or "")
        meta = meta_by_id.get(item_id)
        if not meta:
            continue
        raw_eng = str(meta.get("name") or "").strip()
        eng = _normalize_intl_basetype(raw_eng)
        if not eng:
            continue

        val_primary = line.get("primaryValue")
        try:
            pval = float(val_primary)
        except (TypeError, ValueError):
            continue
        if not math.isfinite(pval) or pval <= 0.0:
            continue

        # Convert primaryValue into Divine, Chaos & Exalted using CN's own rates
        if primary == "divine":
            price_d = round(pval, 6)
            eff_rate = cn_divine_rate if (cn_divine_rate and cn_divine_rate > 0) else intl_d_to_e
            price_e = round(price_d * eff_rate, 2) if eff_rate > 0 else None
            price_c = round(price_e / cn_chaos_rate, 2) if (price_e is not None and cn_chaos_rate and cn_chaos_rate > 0) else None
            raw_unit = "d" if price_d >= 0.5 else "e"
            price_raw = price_d if raw_unit == "d" else price_e
        else:
            price_e = round(pval, 4)
            price_c = round(price_e / cn_chaos_rate, 2) if (cn_chaos_rate and cn_chaos_rate > 0) else None
            price_d = round(price_e / cn_divine_rate, 6) if (cn_divine_rate and cn_divine_rate > 0) else None
            raw_unit = "e"
            price_raw = price_e

        eff_category = normalize_exchange_category(eng, category_label_zh)

        out.append(
            {
                "id": eng,
                "engname": eng,
                "raw_engname": raw_eng,
                "item_name": translate_item_name_zh(eng, cn_name_lookup=cn_name_lookup),
                "category": eff_category,
                "icon": str(meta.get("image") or ""),
                "raw_unit": raw_unit,
                "price_raw": price_raw,
                "price_e": price_e,
                "price_c": price_c,
                "price_d": price_d,
                "latest_buy1": None,
                "latest_sell1": None,
                "buy_avg_24h": None,
                "api_error": False,
                "api_error_info": "",
                "confidence": "intl_fallback",
                "source": "intl_ninja",
                "latest_datetime": "",
            }
        )
    return out


def merge_intl_fill_missing_only(
    cn_snapshot: dict[str, Any],
    intl_items: list[dict[str, Any]],
) -> tuple[dict[str, Any], dict[str, int]]:
    """Merge international reference items into CN snapshot STRICTLY without overwriting valid CN prices."""
    cn_items: list[dict[str, Any]] = list(cn_snapshot.get("items") or [])
    by_eng: dict[str, dict[str, Any]] = {}
    categories: list[str] = list(cn_snapshot.get("categories") or [])

    for it in cn_items:
        it.setdefault("source", "poecurrency_cn")
        by_eng[it["engname"]] = it

    added_new = 0
    filled_missing_price = 0
    skipped_existing_cn = 0

    for ref in intl_items:
        eng = ref["engname"]
        existing = by_eng.get(eng)
        if existing is not None:
            has_cn_price = (existing.get("price_e") is not None) or (existing.get("price_d") is not None)
            if has_cn_price:
                # Strict rule: NEVER overwrite an existing CN price!
                skipped_existing_cn += 1
                continue
            # CN entry existed in catalog but had no valid quote -> fill missing price only, keep CN Chinese name
            existing["price_raw"] = ref["price_raw"]
            existing["price_e"] = ref["price_e"]
            existing["price_c"] = ref.get("price_c")
            existing["price_d"] = ref["price_d"]
            existing["confidence"] = "intl_fallback"
            existing["source"] = "intl_ninja"
            filled_missing_price += 1
        else:
            by_eng[eng] = ref
            if ref["category"] not in categories:
                categories.append(ref["category"])
            added_new += 1

    merged_items = sorted(
        by_eng.values(),
        key=lambda x: (-(x["price_e"] or (x["price_d"] or 0.0) * 1000.0), x["item_name"]),
    )

    updated = dict(cn_snapshot)
    updated["items"] = merged_items
    updated["categories"] = sort_exchange_categories(categories)
    updated["item_count"] = len(merged_items)
    return updated, {
        "added_new": added_new,
        "filled_missing_price": filled_missing_price,
        "skipped_existing_cn": skipped_existing_cn,
    }


def fetch_intl_fallback_items(
    configured_league: str = "",
    cn_divine_rate: float | None = None,
    cn_chaos_rate: float | None = None,
    tablet_api_base: str = DEFAULT_TABLET_API_BASE,
    timeout: int = 10,
    cn_name_lookup: dict[str, str] | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Concurrently fetch poe.ninja POE2 exchange categories for fill-missing-only fallback."""
    league, league_list = discover_intl_league(configured_league, tablet_api_base=tablet_api_base, timeout=timeout)
    collected: list[dict[str, Any]] = []
    ok_cats = 0
    failed_cats: list[str] = []

    def _worker(cat_pair: tuple[str, str]) -> tuple[str, list[dict[str, Any]] | None]:
        cat_type, cat_zh = cat_pair
        q = urllib.parse.urlencode({"league": league, "type": cat_type})
        try:
            payload = _fetch_json_gzip(f"{NINJA_EXCHANGE_URL}?{q}", timeout=timeout, retries=2)
            return cat_type, parse_ninja_exchange_overview(
                payload, cat_zh, cn_divine_rate, cn_chaos_rate, cn_name_lookup=cn_name_lookup
            )
        except Exception:
            return cat_type, None

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        for cat_type, rows in pool.map(_worker, NINJA_EXCHANGE_CATEGORIES):
            if rows is None:
                failed_cats.append(cat_type)
            else:
                ok_cats += 1
                collected.extend(rows)

    health = {
        "status": "ok" if ok_cats > 0 else "error",
        "league": league,
        "available_leagues": league_list,
        "categories_ok": ok_cats,
        "categories_total": len(NINJA_EXCHANGE_CATEGORIES),
        "failed_categories": failed_cats,
        "fetched_items": len(collected),
    }
    return collected, health


def _infer_trade2_static_category(group_id: str, engname: str, sep: str = "") -> str:
    """Map an official CN Trade2 /api/trade2/data/static entry to the exact 15 in-game exchange tabs."""
    return normalize_exchange_category(engname, static_group=group_id, static_sep=sep)


def _slugify_basetype(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (name or "").lower().replace("'", "")).strip("-")


def parse_cn_trade2_static_exchange(
    payload: dict[str, Any],
    base_items_catalog: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Convert official Tencent CN /api/trade2/data/static into canonical Currency Exchange records.

    Skips UI separators ('sep') and map Waystones (handled by base rules in '装备与基础规则').
    """
    groups = payload.get("result") if isinstance(payload, dict) else (payload if isinstance(payload, list) else [])
    if not isinstance(groups, list):
        return []

    bi_by_zh: dict[str, str] = {}
    bi_by_slug: dict[str, str] = {}
    for it in (base_items_catalog or {}).get("items") or []:
        if not isinstance(it, dict):
            continue
        en = str(it.get("en") or "").strip()
        zh = str(it.get("zh") or "").strip()
        if not en:
            continue
        bi_by_slug[_slugify_basetype(en)] = en
        if zh:
            bi_by_zh[_NORM_ZH_RE.sub("", zh).lower()] = en

    seen_eng: set[str] = set()
    out: list[dict[str, Any]] = []
    for grp in groups:
        if not isinstance(grp, dict):
            continue
        gid = str(grp.get("id") or "").strip()
        if gid in ("Waystones", "Misc", ""):
            continue
        cur_sep = ""
        for entry in grp.get("entries") or []:
            if not isinstance(entry, dict):
                continue
            eid = str(entry.get("id") or "").strip()
            if not eid:
                continue
            if eid == "sep":
                cur_sep = str(entry.get("text") or "").strip()
                continue
            text_zh = str(entry.get("text") or "").strip()
            img_raw = str(entry.get("image") or "").strip()
            icon_url, icon_fallback = decode_trade2_static_icon(img_raw)

            eng = TRADE2_STATIC_ID_TO_EN.get(eid)
            if not eng:
                m_gem = _STATIC_UNCUT_ID_RE.match(eid)
                if m_gem:
                    eng = f"Uncut {m_gem.group(1).title()} Gem (Level {m_gem.group(2)})"
            if not eng:
                m_flux = _STATIC_FLUX_ID_RE.match(eid)
                if m_flux:
                    eng = f"Thaumaturgic Flux (Level {m_flux.group(1)})"
            if not eng and text_zh:
                eng = bi_by_zh.get(_NORM_ZH_RE.sub("", text_zh).lower())
            if not eng:
                eng = bi_by_slug.get(eid.lower())
            if not eng:
                continue

            eng = BASE_TYPE_ALIASES.get(eng, eng)
            if eng in seen_eng:
                continue
            seen_eng.add(eng)

            # Avoid suffix-polluted Zarokh key text like "扎洛卡的圣物厅钥匙：抗衡黑暗" when canonical BaseType is shared
            item_name = text_zh
            if eng == "Zarokh's Reliquary Key":
                item_name = "扎洛卡的圣物厅钥匙"
            elif not item_name:
                item_name = translate_item_name_zh(eng)

            out.append(
                {
                    "id": eng,
                    "engname": eng,
                    "raw_engname": eng,
                    "item_name": item_name,
                    "category": _infer_trade2_static_category(gid, eng, cur_sep),
                    "icon": icon_url,
                    "icon_fallback": icon_fallback,
                    "raw_unit": "e",
                    "price_raw": None,
                    "price_e": None,
                    "price_c": None,
                    "price_d": None,
                    "latest_buy1": None,
                    "latest_sell1": None,
                    "buy_avg_24h": None,
                    "api_error": False,
                    "api_error_info": "",
                    "confidence": "catalog_only",
                    "source": "trade2_cn_static",
                    "latest_datetime": "",
                }
            )

    # Ensure Thaumaturgic Flux (Level 5..7) shown in game's 先祖秘藏 tab are always present
    flux_template = next((x for x in out if str(x.get("engname") or "").startswith("Thaumaturgic Flux (Level ")), None)
    if flux_template is not None:
        for lvl in (5, 6, 7):
            f_eng = f"Thaumaturgic Flux (Level {lvl})"
            if f_eng not in seen_eng:
                seen_eng.add(f_eng)
                out.append(
                    {
                        **flux_template,
                        "id": f_eng,
                        "engname": f_eng,
                        "raw_engname": f_eng,
                        "item_name": f"秘术溶剂（等级{lvl}）",
                    }
                )

    # Ensure special high-tier Verisium variants (formerly in rule_0127) are managed cleanly in 先祖秘藏
    ver_template = next(
        (x for x in out if str(x.get("engname") or "") in ("Liquid Verisium", "Exceptional Verisium")),
        None,
    )
    if ver_template is not None:
        for v_eng, v_zh in (
            ("Mutated Verisium", "突变维金"),
            ("Corrupted Verisium", "腐化维金"),
            ("Founders Verisium", "先驱维金"),
        ):
            if v_eng not in seen_eng:
                seen_eng.add(v_eng)
                out.append(
                    {
                        **ver_template,
                        "id": v_eng,
                        "engname": v_eng,
                        "raw_engname": v_eng,
                        "item_name": v_zh,
                        "category": "先祖秘藏",
                    }
                )
    return out


def fetch_cn_trade2_exchange_catalog(
    base_items_catalog: dict[str, Any] | None = None,
    timeout: int = 10,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Fetch official Tencent CN POE2 Trade2 Currency Exchange catalog (domestic server, no VPN needed)."""
    try:
        payload = _fetch_json_gzip(CN_TRADE2_STATIC_URL, timeout=timeout, retries=1)
        items = parse_cn_trade2_static_exchange(payload, base_items_catalog=base_items_catalog)
        return items, {"status": "ok", "catalog_count": len(items)}
    except Exception as exc:
        return [], {"status": "error", "error": str(exc), "catalog_count": 0}


def preserve_cached_items_on_partial_failure(
    snapshot: dict[str, Any],
    prev_cache: dict[str, Any] | None,
) -> tuple[dict[str, Any], int]:
    """Keep previously cached international/catalog items when a transient timeout drops categories."""
    if not prev_cache or not isinstance(prev_cache.get("items"), list):
        return snapshot, 0

    cur_items: list[dict[str, Any]] = list(snapshot.get("items") or [])
    by_eng = {it["engname"]: it for it in cur_items if it.get("engname")}
    categories: list[str] = list(snapshot.get("categories") or [])
    preserved = 0

    for old in prev_cache.get("items") or []:
        if not isinstance(old, dict):
            continue
        eng = old.get("engname")
        if not eng or eng in by_eng:
            continue
        if old.get("source") in ("intl_ninja", "trade2_cn_static"):
            carried = dict(old)
            if carried.get("price_e") is not None or carried.get("price_d") is not None:
                carried["confidence"] = "cached_fallback"
            by_eng[eng] = carried
            cat = carried.get("category")
            if cat and cat not in categories:
                categories.append(cat)
            preserved += 1

    if preserved == 0:
        return snapshot, 0

    merged_items = sorted(
        by_eng.values(),
        key=lambda x: (
            -(x["price_e"] if x.get("price_e") is not None else ((x.get("price_d") or 0.0) * 1000.0 if x.get("price_d") is not None else -1.0)),
            x.get("item_name") or "",
        ),
    )
    updated = dict(snapshot)
    updated["items"] = merged_items
    updated["categories"] = categories
    updated["item_count"] = len(merged_items)
    return updated, preserved


def merge_trade2_exchange_catalog_fill_missing(
    snapshot: dict[str, Any],
    catalog_items: list[dict[str, Any]],
) -> tuple[dict[str, Any], int]:
    """Add official CN Trade2 Currency Exchange items missing from price APIs (never overwrites priced items)."""
    if not catalog_items:
        return snapshot, 0

    cur_items: list[dict[str, Any]] = list(snapshot.get("items") or [])
    by_eng = {it["engname"]: it for it in cur_items if it.get("engname")}
    categories: list[str] = list(snapshot.get("categories") or [])
    added = 0

    calibrated = 0
    for cat_it in catalog_items:
        eng = cat_it.get("engname")
        if not eng:
            continue
        if eng in by_eng:
            existing = by_eng[eng]
            # Calibrate icon & fallback against official Trade2 decoded Art path (fixes broken
            # poecurrency.top /Currency/QuestItems/ 404s, poe.game.qq.com hotlink issues, and overseas ninja URLs)
            if cat_it.get("icon"):
                if existing.get("icon") != cat_it["icon"]:
                    existing["icon"] = cat_it["icon"]
                    calibrated += 1
            if cat_it.get("icon_fallback") and existing.get("icon_fallback") != cat_it["icon_fallback"]:
                existing["icon_fallback"] = cat_it["icon_fallback"]
                calibrated += 1
            # Calibrate official in-game Currency Exchange category
            if cat_it.get("category") and existing.get("category") != cat_it["category"]:
                existing["category"] = cat_it["category"]
                if cat_it["category"] not in categories:
                    categories.append(cat_it["category"])
                calibrated += 1
            # Calibrate display name against live official Tencent CN Trade2 static data (never alters prices!)
            if cat_it.get("item_name") and existing.get("item_name") != cat_it["item_name"]:
                existing["item_name"] = cat_it["item_name"]
                calibrated += 1
            continue
        by_eng[eng] = cat_it
        cat = cat_it.get("category")
        if cat and cat not in categories:
            categories.append(cat)
        added += 1

    if added == 0 and calibrated == 0:
        return snapshot, 0

    merged_items = sorted(
        by_eng.values(),
        key=lambda x: (
            -(x["price_e"] if x.get("price_e") is not None else ((x.get("price_d") or 0.0) * 1000.0 if x.get("price_d") is not None else -1.0)),
            x.get("item_name") or "",
        ),
    )
    active_cats = {it.get("category") for it in merged_items if it.get("category")}
    updated = dict(snapshot)
    updated["items"] = merged_items
    updated["categories"] = sort_exchange_categories(active_cats)
    updated["item_count"] = len(merged_items)
    return updated, added
