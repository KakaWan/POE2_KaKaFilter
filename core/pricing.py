"""Original market price fetcher and statistical sanitizer for poecurrency.top (POE2 CN)."""

from __future__ import annotations

import json
import math
import statistics
import time
import urllib.error
import urllib.request
from typing import Any

from .models import BASE_TYPE_ALIASES, PRICE_API_URL, normalize_exchange_category, sort_exchange_categories


def _positive_float(value: Any) -> float | None:
    """Return a finite positive float or None."""
    if value is None or isinstance(value, bool):
        return None
    try:
        num = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(num) or num <= 0.0 or num > 1e9:
        return None
    return num


def _ratio_within(a: float, b: float, max_ratio: float) -> bool:
    hi = max(a, b)
    lo = min(a, b)
    return (hi / lo) <= max_ratio


def _historical_anchor(values: list[float | None]) -> float | None:
    """Compute a robust historical reference price using median of distinct positive windows."""
    valid = [v for v in values if v is not None]
    if not valid:
        return None
    return float(statistics.median(valid))


def _evaluate_side(
    latest: float | None,
    prev: float | None,
    avg_12h: float | None,
    avg_24h: float | None,
    avg_yesterday: float | None,
    has_api_error: bool,
    tolerance_ratio: float,
) -> tuple[float | None, str]:
    """Select a clean price estimate for one order-book side (buy or sell)."""
    # Deduplicate overlapping windows (e.g. buy_avg often equals buy_avg_12h)
    history_anchor = _historical_anchor([avg_12h, avg_24h, avg_yesterday, prev])

    if latest is not None:
        if history_anchor is not None:
            if _ratio_within(latest, history_anchor, tolerance_ratio):
                return latest, "normal"
            # Latest quote spiked/crashed well beyond tolerance: trust historical median
            return history_anchor, "history_fallback"
        # No historical reference available
        if not has_api_error:
            return latest, "normal"
        return None, "no_data"

    if history_anchor is not None:
        return history_anchor, "history_fallback"
    return None, "no_data"


def evaluate_item_quote(raw_item: dict[str, Any], tolerance_ratio: float = 3.0) -> tuple[float | None, str]:
    """Compute a robust, sanitized unit price for a single summary API entry."""
    has_err = bool(raw_item.get("error", False))

    buy_latest = _positive_float(raw_item.get("latest_buy1"))
    buy_prev = _positive_float(raw_item.get("prev_buy1"))
    buy_12h = _positive_float(raw_item.get("buy_avg_12h") or raw_item.get("buy_avg"))
    buy_24h = _positive_float(raw_item.get("buy_avg_24h"))
    buy_yest = _positive_float(raw_item.get("buy_avg_yesterday"))

    sell_latest = _positive_float(raw_item.get("latest_sell1"))
    sell_12h = _positive_float(raw_item.get("sell_avg_12h") or raw_item.get("sell_avg"))
    sell_24h = _positive_float(raw_item.get("sell_avg_24h"))
    sell_yest = _positive_float(raw_item.get("sell_avg_yesterday"))

    buy_val, buy_flag = _evaluate_side(
        buy_latest, buy_prev, buy_12h, buy_24h, buy_yest, has_err, tolerance_ratio
    )
    sell_val, sell_flag = _evaluate_side(
        sell_latest, None, sell_12h, sell_24h, sell_yest, has_err, tolerance_ratio
    )

    if buy_val is not None and sell_val is not None:
        if _ratio_within(buy_val, sell_val, 4.0):
            mid = math.sqrt(buy_val * sell_val)
            flag = "history_fallback" if ("history_fallback" in (buy_flag, sell_flag)) else "normal"
            return round(mid, 4), flag
        # Wide spread: buy-side quote is more representative of real acquisition value
        return round(buy_val, 4), "wide_spread"

    if buy_val is not None:
        return round(buy_val, 4), buy_flag
    if sell_val is not None:
        return round(sell_val, 4), sell_flag
    return None, "no_data"


def sanitize_summary_payload(
    payload: list[dict[str, Any]],
    fallback_divine_rate: float | None = None,
    fallback_chaos_rate: float | None = None,
) -> dict[str, Any]:
    """Transform raw poecurrency.top summary JSON into a normalized price snapshot."""
    if not isinstance(payload, list):
        raise ValueError("Unexpected API payload format: expected a list of categories.")

    raw_units: set[str] = set()
    divine_rate: float | None = None
    chaos_rate: float | None = None

    # Pass 1: locate Divine Orb and Chaos Orb to establish live D <-> C <-> E exchange rates
    for cat in payload:
        if not isinstance(cat, dict):
            continue
        for item in cat.get("items") or []:
            if not isinstance(item, dict):
                continue
            unit = str(item.get("currency_unit") or "").strip().lower()
            if unit in ("e", "c", "d"):
                raw_units.add(unit)
            eng = str(item.get("engname") or "").strip()
            if eng == "Divine Orb" and unit == "e":
                # Tighter 2x outlier tolerance for Divine Orb since it anchors global conversion
                val, _ = evaluate_item_quote(item, tolerance_ratio=2.0)
                if val is not None and val > 1.0:
                    divine_rate = val
            elif eng == "Chaos Orb" and unit == "e":
                val, _ = evaluate_item_quote(item, tolerance_ratio=2.5)
                if val is not None and val > 0.0:
                    chaos_rate = val

    if divine_rate is None and fallback_divine_rate and fallback_divine_rate > 1.0:
        divine_rate = float(fallback_divine_rate)
    if chaos_rate is None and fallback_chaos_rate and fallback_chaos_rate > 0.0:
        chaos_rate = float(fallback_chaos_rate)

    # Determine available unit choices strictly from API data capabilities
    available_units: list[str] = []
    if divine_rate is not None and divine_rate > 0:
        available_units.append("e")
        if chaos_rate is not None and chaos_rate > 0:
            available_units.append("c")
        available_units.append("d")
    else:
        available_units = [u for u in ("e", "c", "d") if u in raw_units] or ["d"]

    # Pass 2: normalize every item with canonical BaseType & E/C/D currency values
    items_by_id: dict[str, dict[str, Any]] = {}
    categories: list[str] = []

    for cat in payload:
        if not isinstance(cat, dict):
            continue
        raw_cat_label = str(cat.get("category_label") or "其他").strip()

        for raw in cat.get("items") or []:
            if not isinstance(raw, dict):
                continue
            raw_eng = str(raw.get("engname") or "").strip()
            if not raw_eng:
                continue
            canonical_eng = BASE_TYPE_ALIASES.get(raw_eng, raw_eng)
            cat_label = normalize_exchange_category(canonical_eng, raw_cat_label)
            if cat_label not in categories:
                categories.append(cat_label)
            item_name = str(raw.get("item_name") or canonical_eng).strip()
            unit = str(raw.get("currency_unit") or "e").strip().lower()
            if unit not in ("e", "c", "d"):
                unit = "e"

            # Anchor currencies
            if canonical_eng == "Exalted Orb":
                val_raw = 1.0
                confidence = "normal"
                price_e = 1.0
                price_c = round(1.0 / chaos_rate, 4) if chaos_rate else None
                price_d = round(1.0 / divine_rate, 6) if divine_rate else None
            elif canonical_eng == "Chaos Orb" and chaos_rate:
                val_raw = round(chaos_rate, 2)
                confidence = "normal"
                price_e = round(chaos_rate, 2)
                price_c = 1.0
                price_d = round(chaos_rate / divine_rate, 6) if divine_rate else None
            elif canonical_eng == "Divine Orb" and divine_rate:
                val_raw = round(divine_rate, 2)
                confidence = "normal"
                price_e = round(divine_rate, 2)
                price_c = round(divine_rate / chaos_rate, 2) if chaos_rate else None
                price_d = 1.0
            else:
                val_raw, confidence = evaluate_item_quote(raw, tolerance_ratio=3.0)
                if val_raw is None:
                    price_e = None
                    price_c = None
                    price_d = None
                elif unit == "d":
                    price_d = round(val_raw, 4)
                    price_e = round(val_raw * divine_rate, 2) if divine_rate else None
                    price_c = round(price_e / chaos_rate, 2) if (price_e is not None and chaos_rate) else None
                elif unit == "c":
                    price_c = round(val_raw, 4)
                    price_e = round(val_raw * chaos_rate, 2) if chaos_rate else None
                    price_d = round(price_e / divine_rate, 6) if (price_e is not None and divine_rate) else None
                else:
                    price_e = round(val_raw, 4)
                    price_c = round(val_raw / chaos_rate, 4) if chaos_rate else None
                    price_d = round(val_raw / divine_rate, 6) if divine_rate else None

            raw_icon = str(raw.get("item_icon") or "").replace(
                "/Art/2DItems/Currency/QuestItems/", "/Art/2DItems/QuestItems/"
            )
            record = {
                "id": canonical_eng,
                "engname": canonical_eng,
                "raw_engname": raw_eng,
                "item_name": item_name,
                "category": cat_label,
                "icon": raw_icon,
                "raw_unit": unit,
                "price_raw": val_raw,
                "price_e": price_e,
                "price_c": price_c,
                "price_d": price_d,
                "latest_buy1": _positive_float(raw.get("latest_buy1")),
                "latest_sell1": _positive_float(raw.get("latest_sell1")),
                "buy_avg_24h": _positive_float(raw.get("buy_avg_24h") or raw.get("buy_avg_yesterday")),
                "api_error": bool(raw.get("error", False)),
                "api_error_info": str(raw.get("error_info") or ""),
                "confidence": confidence,
                "source": "poecurrency_cn",
                "latest_datetime": str(raw.get("latest_datetime") or ""),
            }

            # Prefer non-aliased (new client name) entry if both legacy & new exist
            existing = items_by_id.get(canonical_eng)
            if existing is None or (existing["raw_engname"] != canonical_eng and raw_eng == canonical_eng):
                items_by_id[canonical_eng] = record

    items_list = sorted(
        items_by_id.values(),
        key=lambda x: (-(x["price_e"] or (x["price_d"] or 0.0) * 1000.0), x["item_name"]),
    )

    now_epoch = time.time()
    return {
        "source_url": PRICE_API_URL,
        "fetched_at_epoch": now_epoch,
        "fetched_at_iso": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now_epoch)),
        "divine_to_exalted": round(divine_rate, 2) if divine_rate else None,
        "chaos_to_exalted": round(chaos_rate, 2) if chaos_rate else None,
        "raw_units": sorted(raw_units),
        "available_units": available_units,
        "categories": sort_exchange_categories(categories),
        "item_count": len(items_list),
        "items": items_list,
    }


def fetch_market_prices(
    api_url: str = PRICE_API_URL,
    timeout: int = 15,
    fallback_divine_rate: float | None = None,
    fallback_chaos_rate: float | None = None,
) -> dict[str, Any]:
    """Fetch live POE2 CN summary JSON from poecurrency.top and sanitize it."""
    req = urllib.request.Request(
        api_url,
        headers={
            "User-Agent": "KaKaFilterStudio/1.0 (+POE2-CN-Filter)",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            charset = resp.headers.get_content_charset() or "utf-8"
            raw_text = resp.read().decode(charset, errors="replace")
    except urllib.error.URLError as exc:
        raise RuntimeError(f"无法连接物价接口 ({api_url}): {exc}") from exc

    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"物价接口返回了无效 JSON: {exc}") from exc

    return sanitize_summary_payload(
        payload,
        fallback_divine_rate=fallback_divine_rate,
        fallback_chaos_rate=fallback_chaos_rate,
    )
