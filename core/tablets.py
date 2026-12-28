"""Original client & price normalizer for CN Whole/Unique Tablets and CN Tablet Affixes (server=cn)."""

from __future__ import annotations

import json
import math
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

_INTERNAL_MOD_ID_RE = re.compile(r"[a-z][A-Z]|[_0-9]")


def is_valid_poe_mod_name(mod_name: str) -> bool:
    """Return True if mod_name is a valid human-readable POE2 HasExplicitMod name (not an internal CamelCase ID)."""
    cleaned = (mod_name or "").replace('"', "").strip()
    if not cleaned:
        return False
    if _INTERNAL_MOD_ID_RE.search(cleaned):
        return False
    if any(ord(ch) > 127 for ch in cleaned):
        return False
    return True

DEFAULT_TABLET_API_BASE = "http://125.122.32.215:2083"

# Mapping from CN base tablet name to canonical POE2 English BaseType
CN_TABLET_BASE_TO_EN: dict[str, str] = {
    "深渊石板": "Abyss Tablet",
    "裂隙石板": "Breach Tablet",
    "惊悸迷雾石板": "Delirium Tablet",
    "先祖秘藏石板": "Expedition Tablet",
    "能量辐照石板": "Irradiated Tablet",
    "霸主石板": "Overseer Tablet",
    "驱灵仪式石板": "Ritual Tablet",
    "神庙石板": "Temple Tablet",
}

TABLET_ID_TO_EN: dict[str, str] = {
    "Abyss_Tablet": "Abyss Tablet",
    "Breach_Tablet": "Breach Tablet",
    "Delirium_Tablet": "Delirium Tablet",
    "Expedition_Tablet": "Expedition Tablet",
    "Irradiated_Tablet": "Irradiated Tablet",
    "Overseer_Tablet": "Overseer Tablet",
    "Ritual_Tablet": "Ritual Tablet",
    "Temple_Tablet": "Temple Tablet",
}


def _http_get_json(url: str, timeout: int = 12) -> Any:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "KaKaFilterStudio/1.0 (+POE2-CN-Filter)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        charset = resp.headers.get_content_charset() or "utf-8"
        return json.loads(resp.read().decode(charset, errors="replace"))


def _positive_num(val: Any) -> float | None:
    if val is None or isinstance(val, bool):
        return None
    try:
        num = float(val)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(num) or num <= 0.0 or num > 1e9:
        return None
    return num


def _build_currency_rate_table(
    tablet_currency_values: dict[str, Any] | None,
    cn_divine_rate: float | None,
    cn_items_by_eng: dict[str, dict[str, Any]] | None,
) -> dict[str, float]:
    """Build a slug -> Exalted Orb rate map anchored strictly to CN market rates."""
    rates: dict[str, float] = {"exalted": 1.0}

    # Seed from tablet API's own CN currency table (already derived from poecurrency.top)
    if isinstance(tablet_currency_values, dict):
        for slug, val in tablet_currency_values.items():
            num = _positive_num(val)
            if num is not None:
                rates[str(slug).strip().lower()] = num

    # Overlay freshest live CN main-source rates when available
    if cn_divine_rate and cn_divine_rate > 1.0:
        rates["divine"] = float(cn_divine_rate)

    if cn_items_by_eng:
        slug_to_eng = {
            "divine": "Divine Orb",
            "chaos": "Chaos Orb",
            "alch": "Orb of Alchemy",
            "annul": "Orb of Annulment",
            "regal": "Regal Orb",
            "vaal": "Vaal Orb",
            "chance": "Orb of Chance",
            "gcp": "Gemcutter's Prism",
        }
        for slug, eng in slug_to_eng.items():
            it = cn_items_by_eng.get(eng)
            if it and _positive_num(it.get("price_e")):
                rates[slug] = float(it["price_e"])

    return rates


def _resolve_bucketed_price(
    prices_map: dict[str, Any] | None,
    currency_rates: dict[str, float],
    divine_rate: float | None,
    chaos_rate: float | None = None,
) -> tuple[float | None, float | None, float | None, str, float | None]:
    """Convert multi-currency low-sample buckets into (price_e, price_c, price_d, native_unit, native_val)."""
    if not isinstance(prices_map, dict) or not prices_map:
        return None, None, None, "", None

    candidates: list[tuple[float, int, str, float]] = []
    for raw_slug, bucket in prices_map.items():
        if not isinstance(bucket, dict):
            continue
        slug = str(raw_slug).strip().lower()
        median_val = _positive_num(bucket.get("low_sample_median") or bucket.get("min"))
        if median_val is None:
            continue
        count = max(1, int(bucket.get("count") or 1))
        rate_e = currency_rates.get(slug)
        if rate_e is None:
            continue
        val_e = median_val * rate_e
        candidates.append((val_e, count, slug, median_val))

    if not candidates:
        return None, None, None, "", None

    candidates.sort(key=lambda x: x[0])
    total_weight = sum(c[1] for c in candidates)
    half = total_weight / 2.0
    acc = 0
    chosen = candidates[0]
    for cand in candidates:
        acc += cand[1]
        if acc >= half:
            chosen = cand
            break

    eff_chaos = chaos_rate if (chaos_rate and chaos_rate > 0) else currency_rates.get("chaos")
    price_e = round(chosen[0], 2)
    price_c = round(price_e / eff_chaos, 2) if (eff_chaos and eff_chaos > 0) else None
    price_d = round(price_e / divine_rate, 4) if (divine_rate and divine_rate > 0) else None
    return price_e, price_c, price_d, chosen[2], chosen[3]


def normalize_whole_tablets_payload(
    payload: dict[str, Any],
    currency_rates: dict[str, float],
    divine_rate: float | None,
) -> dict[str, Any]:
    """Normalize CN whole & unique tablet prices into structured entries."""
    rows = payload.get("data") or []
    whole_items: list[dict[str, Any]] = []
    unique_items: list[dict[str, Any]] = []
    unique_by_base: dict[str, dict[str, Any]] = {}

    for raw in rows:
        if not isinstance(raw, dict):
            continue
        item_id = str(raw.get("id") or "").strip()
        rarity = str(raw.get("rarity") or "").strip().lower()
        name_zh = str(raw.get("name") or item_id).strip()
        name_en = str(raw.get("name_en") or name_zh).strip()
        base_name_zh = str(raw.get("base_name") or name_zh).strip()
        base_id = str(raw.get("base_id") or "").strip()
        base_en = (
            TABLET_ID_TO_EN.get(base_id)
            or CN_TABLET_BASE_TO_EN.get(base_name_zh)
            or (name_en if rarity != "unique" else "")
        )
        if not base_en:
            continue

        price_e, price_c, price_d, native_cur, native_val = _resolve_bucketed_price(
            raw.get("prices"), currency_rates, divine_rate
        )
        record = {
            "id": item_id or f"{base_en}:{rarity}",
            "kind": "unique_tablet" if rarity == "unique" else "whole_tablet",
            "rarity": rarity,
            "name": name_zh,
            "name_en": name_en,
            "base_name": base_name_zh,
            "base_en": base_en,
            "price_e": price_e,
            "price_c": price_c,
            "price_d": price_d,
            "native_currency": native_cur,
            "native_price": native_val,
            "sample_count": int(raw.get("sample_count") or 0),
            "listing_count": int(raw.get("listing_count") or 0),
            "source": "cn_whole_tablets",
            "updated_at": str(raw.get("fetched_at") or payload.get("updated_at") or ""),
        }

        if rarity == "unique":
            unique_items.append(record)
            # Track highest-value unique per BaseType (POE2 filters match unidentified uniques by BaseType + Rarity Unique)
            if price_e is not None:
                prev = unique_by_base.get(base_en)
                if prev is None or (prev.get("price_e") or 0.0) < price_e:
                    unique_by_base[base_en] = {
                        "base_en": base_en,
                        "base_name": base_name_zh,
                        "top_unique_name": name_zh,
                        "top_unique_en": name_en,
                        "price_e": price_e,
                        "price_c": price_c,
                        "price_d": price_d,
                        "uniques": [],
                    }
        else:
            whole_items.append(record)

    # Attach all unique names per base for clear filter comments
    for u in unique_items:
        agg = unique_by_base.get(u["base_en"])
        if agg is not None:
            agg["uniques"].append({"name": u["name"], "name_en": u["name_en"], "price_e": u["price_e"]})

    whole_items.sort(key=lambda x: -(x["price_e"] or 0.0))
    unique_items.sort(key=lambda x: -(x["price_e"] or 0.0))

    return {
        "server": str(payload.get("server") or "cn"),
        "league": str(payload.get("league") or ""),
        "updated_at": str(payload.get("updated_at") or ""),
        "stale": bool(payload.get("stale", False)),
        "whole_tablets": whole_items,
        "unique_tablets": unique_items,
        "unique_bases": sorted(unique_by_base.values(), key=lambda x: -(x["price_e"] or 0.0)),
    }


def normalize_tablet_affixes_payload(
    rows: list[dict[str, Any]],
    currency_rates: dict[str, float],
    divine_rate: float | None,
    league: str = "",
) -> list[dict[str, Any]]:
    """Normalize CN tablet affix entries (server=cn) into filter-ready affix records."""
    normalized: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for raw in rows:
        if not isinstance(raw, dict):
            continue
        rarity = str(raw.get("rarity") or "rare").strip().lower()
        tablet_id = str(raw.get("tablet") or "").strip()
        tablet_en = str(raw.get("tablet_en") or TABLET_ID_TO_EN.get(tablet_id, "")).strip()
        tablet_name = str(raw.get("tablet_name") or tablet_en).strip()
        mod_name_zh = str(raw.get("name") or "").strip()
        mod_name_en = str(raw.get("name_en") or "").strip()
        if not tablet_en or not is_valid_poe_mod_name(mod_name_en):
            continue

        uid = f"{rarity}:{tablet_en}:{mod_name_en}:{raw.get('id', '')}"
        if uid in seen_ids:
            continue
        seen_ids.add(uid)

        price_e, price_c, price_d, native_cur, native_val = _resolve_bucketed_price(
            raw.get("prices"), currency_rates, divine_rate
        )
        normalized.append(
            {
                "id": f"affix:{rarity}:{tablet_en}:{mod_name_en}",
                "rarity": rarity,
                "tablet_en": tablet_en,
                "tablet_name": tablet_name,
                "generation": str(raw.get("generation") or ""),
                "name": mod_name_zh or mod_name_en,
                "name_en": mod_name_en,
                "text": str(raw.get("text") or ""),
                "text_en": str(raw.get("text_en") or ""),
                "price_e": price_e,
                "price_c": price_c,
                "price_d": price_d,
                "native_currency": native_cur,
                "native_price": native_val,
                "sample_count": int(raw.get("sample_count") or 0),
                "status": str(raw.get("status") or ""),
                "league": str(raw.get("league") or league),
                "source": "cn_tablet_affixes",
            }
        )

    # Deduplicate same (rarity, tablet_en, name_en) keeping highest price
    dedup: dict[str, dict[str, Any]] = {}
    for row in normalized:
        k = row["id"]
        prev = dedup.get(k)
        if prev is None or (row["price_e"] or 0.0) > (prev["price_e"] or 0.0):
            dedup[k] = row

    result = list(dedup.values())
    result.sort(key=lambda x: -(x["price_e"] or 0.0))
    return result


def fetch_cn_tablet_market(
    api_base: str = DEFAULT_TABLET_API_BASE,
    enable_whole: bool = True,
    enable_affixes: bool = True,
    cn_divine_rate: float | None = None,
    cn_items_by_eng: dict[str, dict[str, Any]] | None = None,
    timeout: int = 12,
) -> dict[str, Any]:
    """Fetch CN whole/unique tablets and CN tablet affixes (server=cn) independently."""
    base = api_base.rstrip("/")
    health: dict[str, dict[str, Any]] = {}

    # 1. Fetch CN tablet currency rates (lightweight, helps convert alch/chaos/annul buckets)
    tablet_currency_values: dict[str, Any] = {}
    try:
        cur_payload = _http_get_json(f"{base}/api/v1/currencies?server=cn", timeout=timeout)
        if isinstance(cur_payload, dict) and isinstance(cur_payload.get("values"), dict):
            tablet_currency_values = cur_payload["values"]
            if cn_divine_rate is None and _positive_num(tablet_currency_values.get("divine")):
                cn_divine_rate = float(tablet_currency_values["divine"])
    except Exception:
        pass

    currency_rates = _build_currency_rate_table(
        tablet_currency_values, cn_divine_rate, cn_items_by_eng
    )

    whole_result: dict[str, Any] = {
        "server": "cn",
        "league": "",
        "updated_at": "",
        "stale": False,
        "whole_tablets": [],
        "unique_tablets": [],
        "unique_bases": [],
    }

    if enable_whole:
        try:
            wt_payload = _http_get_json(f"{base}/api/v1/whole-tablets/prices", timeout=timeout)
            whole_result = normalize_whole_tablets_payload(wt_payload, currency_rates, cn_divine_rate)
            health["cn_whole_tablets"] = {
                "status": "ok",
                "league": whole_result["league"],
                "whole_count": len(whole_result["whole_tablets"]),
                "unique_count": len(whole_result["unique_tablets"]),
                "stale": whole_result["stale"],
            }
        except Exception as exc:
            health["cn_whole_tablets"] = {"status": "error", "error": str(exc)}
    else:
        health["cn_whole_tablets"] = {"status": "disabled"}

    affix_items: list[dict[str, Any]] = []
    affix_league = whole_result.get("league", "")

    if enable_affixes:
        try:
            raw_rows: list[dict[str, Any]] = []
            for rarity in ("rare", "magic"):
                offset = 0
                limit = 200
                for _ in range(10):  # Safety page cap
                    q = urllib.parse.urlencode(
                        {"server": "cn", "rarity": rarity, "limit": limit, "offset": offset}
                    )
                    page = _http_get_json(f"{base}/api/v1/prices?{q}", timeout=timeout)
                    if not isinstance(page, dict):
                        break
                    if not affix_league and page.get("league"):
                        affix_league = str(page["league"])
                    if isinstance(page.get("exchange_rates"), dict):
                        ex_vals = page["exchange_rates"].get("values")
                        if isinstance(ex_vals, dict) and not tablet_currency_values:
                            currency_rates = _build_currency_rate_table(
                                ex_vals, cn_divine_rate, cn_items_by_eng
                            )
                    batch = page.get("data") or []
                    if not batch:
                        break
                    raw_rows.extend(batch)
                    total = int(page.get("total") or 0)
                    offset += len(batch)
                    if offset >= total or len(batch) < limit:
                        break

            affix_items = normalize_tablet_affixes_payload(
                raw_rows, currency_rates, cn_divine_rate, league=affix_league
            )
            health["cn_tablet_affixes"] = {
                "status": "ok",
                "league": affix_league,
                "count": len(affix_items),
            }
        except Exception as exc:
            health["cn_tablet_affixes"] = {"status": "error", "error": str(exc)}
    else:
        health["cn_tablet_affixes"] = {"status": "disabled"}

    return {
        "fetched_at_iso": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
        "league": affix_league or whole_result.get("league", ""),
        "whole_tablets": whole_result["whole_tablets"],
        "unique_tablets": whole_result["unique_tablets"],
        "unique_bases": whole_result["unique_bases"],
        "affixes": affix_items,
        "health": health,
    }
