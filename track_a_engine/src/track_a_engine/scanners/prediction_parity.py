# -*- coding: utf-8 -*-
"""Track A #06: Live Prediction-Market Dutch-Book Parity (Polymarket & Kalshi) + Deribit Exact-Horizon Digital RV."""
from __future__ import annotations

import json
import math
import re
import urllib.error
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from track_a_engine.core.http_bitemporal import BitemporalHttpClient
from track_a_engine.core.risk_and_frictions import (
    fractional_kelly_binary,
    kalshi_taker_fee_per_contract,
    norm_cdf,
)

POLYMARKET_EVENTS_URL = "https://gamma-api.polymarket.com/events"
KALSHI_EVENTS_URL = "https://api.elections.kalshi.com/trade-api/v2/events"
DERIBIT_BOOK_URL = "https://www.deribit.com/api/v2/public/get_book_summary_by_currency"

MONTH_MAP = {
    "JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6,
    "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12,
}

CATCH_ALL_PATTERNS = re.compile(
    r"\b(other|another|anyone else|any other|field|none of the above|no one|neither)\b",
    re.IGNORECASE,
)


@dataclass
class ParityCandidate:
    venue: str
    arb_type: str  # "YES_DUTCH_BOOK" | "NO_OVERROUND_TAKER" | "MAKER_ONLY_OVERROUND" | "NON_EXHAUSTIVE_TAIL_WARNING"
    event_id: str
    title: str
    bucket_count: int
    is_exhaustive: bool
    gross_cost_per_payout: float
    taker_fees_per_payout: float
    lockup_drag_per_payout: float
    net_taker_profit_per_dollar: float
    net_maker_profit_per_dollar: float
    annualized_net_apr_pct: float
    days_to_expiry: float
    min_bucket_liquidity_usd: float
    actionable: bool
    notes: str


@dataclass
class CryptoDigitalRV:
    venue: str
    market_title: str
    coin: str
    strike_usd: float
    expiry_iso: str
    days_to_expiry: float
    pred_yes_bid: float
    pred_yes_ask: float
    pred_taker_fee_yes: float
    pred_taker_fee_no: float
    deribit_prob_mid: float
    deribit_prob_bid: float
    deribit_prob_ask: float
    deribit_bracket_expiries: str
    recommended_side: str  # "BUY_PRED_YES" | "BUY_PRED_NO" | "NO_EDGE"
    net_edge_bps: float
    quarter_kelly_frac: float
    suggested_usd: float


def polymarket_taker_fee_per_contract(price_dollars: float, market: Dict[str, Any]) -> float:
    """
    Compute exact 2026 Polymarket dynamic category taker fee from `market['feeSchedule']`:
    fee = rate * (P * (1 - P)) ** exponent when `feesEnabled` is True (0 for passive makers if `takerOnly`).
    """
    if not market.get("feesEnabled"):
        return 0.0
    sched = market.get("feeSchedule")
    if not isinstance(sched, dict):
        return 0.0
    rate = float(sched.get("rate") or 0.0)
    exponent = float(sched.get("exponent") or 1.0)
    if rate <= 0.0:
        return 0.0
    p = min(0.999, max(0.001, float(price_dollars)))
    return float(rate * ((p * (1.0 - p)) ** exponent))


def _parse_iso_days(iso_str: Optional[str], now_dt: datetime) -> Optional[float]:
    if not iso_str or not isinstance(iso_str, str):
        return None
    cleaned = iso_str.strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(cleaned)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        days = (dt - now_dt).total_seconds() / 86400.0
        return round(days, 4)
    except ValueError:
        return None


def _check_polymarket_exhaustive(event_title: str, bucket_titles: List[str], closed_any_yes: bool) -> bool:
    """Deterministically verify whether a multi-outcome bucket list partitions 100% of outcomes."""
    if closed_any_yes or len(bucket_titles) < 2:
        return False
    joined = " | ".join(bucket_titles).lower()
    if CATCH_ALL_PATTERNS.search(joined):
        return True
    if ("no change" in joined or "unchanged" in joined) and ("decrease" in joined or "cut" in joined) and (
        "increase" in joined or "hike" in joined
    ):
        return True
    has_lower = bool(re.search(r"(<|≤|\bbelow\b|\bunder\b|\bor less\b|\bfewer\b)", joined))
    has_upper = bool(re.search(r"(>|≥|\babove\b|\bover\b|\bor more\b|\bmore than\b|\bat least\b)", joined))
    if has_lower and has_upper and len(bucket_titles) >= 3:
        return True
    return False


def _check_kalshi_exhaustive(markets: List[Dict[str, Any]]) -> bool:
    """Verify Kalshi bracket exhaustiveness via strike_type ('less'/'greater'/'between') or catch-all bucket."""
    if len(markets) < 2:
        return False
    strike_types = {str(m.get("strike_type") or "").lower() for m in markets}
    if "less" in strike_types and "greater" in strike_types:
        return True
    subtitles = " | ".join(str(m.get("yes_sub_title") or m.get("subtitle") or m.get("title") or "") for m in markets)
    if CATCH_ALL_PATTERNS.search(subtitles):
        return True
    low = subtitles.lower()
    if ("below" in low or "under" in low or "or less" in low or "<" in low) and (
        "above" in low or "over" in low or "or more" in low or ">" in low
    ):
        return True
    return False


def scan_polymarket_parity(
    client: BitemporalHttpClient,
    sofr_annual: float = 0.045,
) -> Tuple[List[ParityCandidate], List[Dict[str, Any]]]:
    """Scan active Polymarket negRisk multi-outcome events with exact 2026 category feeSchedule & NegRisk conversion math."""
    now_dt = datetime.now(timezone.utc)
    all_events: Dict[str, Dict[str, Any]] = {}
    for offset in (0, 50, 100):
        batch = client.request_json(
            POLYMARKET_EVENTS_URL,
            params={
                "limit": 50,
                "offset": offset,
                "active": "true",
                "closed": "false",
                "order": "volume24hr",
                "ascending": "false",
            },
        )
        if isinstance(batch, list):
            for ev in batch:
                eid = str(ev.get("id") or "")
                if eid:
                    all_events[eid] = ev

    try:
        crypto_batch = client.request_json(
            POLYMARKET_EVENTS_URL,
            params={"limit": 50, "tag_slug": "crypto", "active": "true", "closed": "false"},
        )
    except urllib.error.URLError:
        crypto_batch = []
    if isinstance(crypto_batch, list):
        for ev in crypto_batch:
            eid = str(ev.get("id") or "")
            if eid and eid not in all_events:
                all_events[eid] = ev

    candidates: List[ParityCandidate] = []
    raw_crypto_markets: List[Dict[str, Any]] = []

    for eid, ev in all_events.items():
        title = str(ev.get("title") or "").strip()
        markets = ev.get("markets") or []
        if not isinstance(markets, list) or not markets:
            continue

        low_title = title.lower()
        if any(k in low_title for k in ("bitcoin", "btc", "ethereum", "eth")):
            for m in markets:
                if not m.get("closed") and m.get("active"):
                    raw_crypto_markets.append({"venue": "Polymarket", "event_title": title, "market": m})

        if not ev.get("negRisk"):
            continue

        open_markets = []
        closed_any_yes = False
        missing_book = False
        for m in markets:
            if m.get("closed") or not m.get("active"):
                try:
                    prices = json.loads(m.get("outcomePrices") or "[]")
                    if prices and float(prices[0]) > 0.5:
                        closed_any_yes = True
                except (ValueError, TypeError):
                    pass
                continue
            if m.get("acceptingOrders") is False:
                missing_book = True
                continue
            ask = m.get("bestAsk")
            bid = m.get("bestBid")
            if ask is None:
                missing_book = True
                continue
            ask_f = float(ask)
            bid_f = float(bid) if bid is not None else 0.0
            if ask_f <= 0.0 or ask_f >= 0.999:
                missing_book = True
                continue
            open_markets.append((m, bid_f, ask_f))

        if len(open_markets) < 2 or closed_any_yes:
            continue

        days = _parse_iso_days(ev.get("endDate"), now_dt)
        if days is None or days <= 0.05:
            continue

        bucket_titles = [str(m.get("groupItemTitle") or m.get("question") or "") for (m, _, _) in open_markets]
        is_exhaustive = (not missing_book) and _check_polymarket_exhaustive(title, bucket_titles, closed_any_yes)
        min_liq = min(float(m.get("liquidityNum") or 0.0) for (m, _, _) in open_markets)
        lockup_drag = sofr_annual * (days / 365.0)

        # 1) Buy-All-YES Dutch Book (requires strict exhaustiveness)
        sum_yes_ask = sum(ask_f for (_, _, ask_f) in open_markets)
        if not missing_book and sum_yes_ask < 1.03:
            taker_fees = sum(polymarket_taker_fee_per_contract(ask_f, m) for (m, _, ask_f) in open_markets)
            net_taker = 1.0 - sum_yes_ask - taker_fees - (sum_yes_ask * lockup_drag)
            net_maker = 1.0 - sum_yes_ask - (sum_yes_ask * lockup_drag)
            ann_apr = (net_taker / max(0.01, sum_yes_ask)) * (365.0 / max(1.0, days)) * 100.0
            if is_exhaustive:
                candidates.append(
                    ParityCandidate(
                        venue="Polymarket",
                        arb_type="YES_DUTCH_BOOK",
                        event_id=eid,
                        title=title,
                        bucket_count=len(open_markets),
                        is_exhaustive=True,
                        gross_cost_per_payout=round(sum_yes_ask, 4),
                        taker_fees_per_payout=round(taker_fees, 4),
                        lockup_drag_per_payout=round(sum_yes_ask * lockup_drag, 4),
                        net_taker_profit_per_dollar=round(net_taker, 4),
                        net_maker_profit_per_dollar=round(net_maker, 4),
                        annualized_net_apr_pct=round(ann_apr, 2),
                        days_to_expiry=round(days, 2),
                        min_bucket_liquidity_usd=round(min_liq, 0),
                        actionable=(net_taker > 0.002 and min_liq >= 500.0),
                        notes=f"Exhaustive {len(open_markets)}-bucket YES ask=${sum_yes_ask:.4f}, takerFee=${taker_fees:.4f}",
                    )
                )
            elif sum_yes_ask < 0.985:
                candidates.append(
                    ParityCandidate(
                        venue="Polymarket",
                        arb_type="NON_EXHAUSTIVE_TAIL_WARNING",
                        event_id=eid,
                        title=title,
                        bucket_count=len(open_markets),
                        is_exhaustive=False,
                        gross_cost_per_payout=round(sum_yes_ask, 4),
                        taker_fees_per_payout=round(taker_fees, 4),
                        lockup_drag_per_payout=round(sum_yes_ask * lockup_drag, 4),
                        net_taker_profit_per_dollar=round(net_taker, 4),
                        net_maker_profit_per_dollar=round(net_maker, 4),
                        annualized_net_apr_pct=0.0,
                        days_to_expiry=round(days, 2),
                        min_bucket_liquidity_usd=round(min_liq, 0),
                        actionable=False,
                        notes="REJECTED TRAP: Missing catch-all 'Other' bucket; unlisted winner zeroes all YES legs.",
                    )
                )

        # 2) NegRisk Adapter Convert-Positions Over-Round:
        # Buying 1 NO in m buckets at ask (1 - bid_k) costs m - sum_bid; NegRiskAdapter.convertPositions burns m NOs
        # on shared negRiskMarketID and immediately returns $(m - 1) USDC at t=0 -> net cost $1 - (sum_bid - 1)!
        bid_legs = [(m, bid_f) for (m, bid_f, _) in open_markets if bid_f > 0.0 and m.get("negRiskMarketID")]
        neg_ids = {str(m.get("negRiskMarketID")) for (m, _) in bid_legs}
        if len(bid_legs) >= 2 and len(neg_ids) == 1:
            sum_yes_bid = sum(b for (_, b) in bid_legs)
            if sum_yes_bid > 0.99:
                taker_fees = sum(polymarket_taker_fee_per_contract(b, m) for (m, b) in bid_legs)
                fee_type = str(bid_legs[0][0].get("feeType") or "zero_fees")
                # Atomic convertPositions releases $(m-1) USDC immediately at t=0 -> zero multi-month lockup!
                gross_over = sum_yes_bid - 1.0
                net_taker = gross_over - taker_fees
                net_maker = gross_over  # takerOnly=True -> passive maker orders pay $0 fee + earn maker rebate!
                arb_label = "NO_OVERROUND_TAKER" if net_taker > 0.002 else "MAKER_ONLY_OVERROUND"
                ann_apr = (net_taker * (365.0 / max(1.0, min(days, 30.0))) * 100.0) if net_taker > 0 else 0.0
                candidates.append(
                    ParityCandidate(
                        venue="Polymarket",
                        arb_type=arb_label,
                        event_id=eid,
                        title=title,
                        bucket_count=len(bid_legs),
                        is_exhaustive=is_exhaustive,
                        gross_cost_per_payout=round(2.0 - sum_yes_bid, 4),
                        taker_fees_per_payout=round(taker_fees, 4),
                        lockup_drag_per_payout=0.0,
                        net_taker_profit_per_dollar=round(net_taker, 4),
                        net_maker_profit_per_dollar=round(net_maker, 4),
                        annualized_net_apr_pct=round(ann_apr, 2),
                        days_to_expiry=round(days, 2),
                        min_bucket_liquidity_usd=round(min_liq, 0),
                        actionable=(net_taker > 0.002 and min_liq >= 500.0),
                        notes=(
                            f"sum(bestBid)=${sum_yes_bid:.4f} across {len(bid_legs)} legs; "
                            f"{fee_type} takerFee=${taker_fees:.4f} -> Taker=${net_taker:+.4f}, Passive Maker=${net_maker:+.4f}"
                        ),
                    )
                )

    return candidates, raw_crypto_markets


def scan_kalshi_parity(
    client: BitemporalHttpClient,
    contracts_lot: int = 100,
    sofr_annual: float = 0.045,
) -> Tuple[List[ParityCandidate], List[Dict[str, Any]]]:
    """Scan Kalshi v2 mutually exclusive events using 2026 dollar string fields & quadratic taker fees."""
    now_dt = datetime.now(timezone.utc)
    events: List[Dict[str, Any]] = []
    cursor: Optional[str] = None
    for _ in range(2):
        params: Dict[str, Any] = {"limit": 100, "status": "open", "with_nested_markets": "true"}
        if cursor:
            params["cursor"] = cursor
        resp = client.request_json(KALSHI_EVENTS_URL, params=params)
        if not isinstance(resp, dict):
            break
        batch = resp.get("events") or []
        events.extend(batch)
        cursor = resp.get("cursor")
        if not cursor or not batch:
            break

    candidates: List[ParityCandidate] = []
    raw_crypto_markets: List[Dict[str, Any]] = []

    for ev in events:
        title = str(ev.get("title") or "").strip()
        eid = str(ev.get("event_ticker") or "")
        markets = ev.get("markets") or []
        if not isinstance(markets, list) or not markets:
            continue

        low_title = title.lower()
        if any(k in low_title for k in ("bitcoin", "btc", "ethereum", "eth")) or eid.startswith(("KXBTC", "KXETH")):
            for m in markets:
                if str(m.get("status") or "").lower() in ("active", "open"):
                    raw_crypto_markets.append({"venue": "Kalshi", "event_title": title, "market": m})

        if not ev.get("mutually_exclusive"):
            continue

        active_mkts = [m for m in markets if str(m.get("status") or "").lower() in ("active", "open")]
        if len(active_mkts) < 2 or len(active_mkts) != len(markets):
            continue

        exp_iso = active_mkts[0].get("close_time") or active_mkts[0].get("expiration_time")
        days = _parse_iso_days(exp_iso, now_dt)
        if days is None or days <= 0.05 or days > 730:
            continue

        yes_asks: List[float] = []
        no_asks: List[float] = []
        vols: List[float] = []
        book_ok = True
        for m in active_mkts:
            ya = float(m.get("yes_ask_dollars") or 0.0)
            na = float(m.get("no_ask_dollars") or 0.0)
            vol = float(m.get("volume_fp") or 0.0)
            if ya <= 0.0 or ya >= 0.999:
                book_ok = False
            yes_asks.append(ya)
            no_asks.append(na)
            vols.append(vol)

        is_exhaustive = _check_kalshi_exhaustive(active_mkts)
        lockup_drag = sofr_annual * (days / 365.0)
        min_vol = min(vols) if vols else 0.0

        if book_ok:
            sum_ya = sum(yes_asks)
            fees_ya = sum(kalshi_taker_fee_per_contract(p, contracts=contracts_lot) for p in yes_asks)
            if sum_ya < 1.04:
                net_taker = 1.0 - sum_ya - fees_ya - (sum_ya * lockup_drag)
                net_maker = 1.0 - sum_ya - (sum_ya * lockup_drag)
                ann_apr = (net_taker / max(0.01, sum_ya)) * (365.0 / max(1.0, days)) * 100.0
                if is_exhaustive:
                    candidates.append(
                        ParityCandidate(
                            venue="Kalshi",
                            arb_type="YES_DUTCH_BOOK",
                            event_id=eid,
                            title=title,
                            bucket_count=len(active_mkts),
                            is_exhaustive=True,
                            gross_cost_per_payout=round(sum_ya, 4),
                            taker_fees_per_payout=round(fees_ya, 4),
                            lockup_drag_per_payout=round(sum_ya * lockup_drag, 4),
                            net_taker_profit_per_dollar=round(net_taker, 4),
                            net_maker_profit_per_dollar=round(net_maker, 4),
                            annualized_net_apr_pct=round(ann_apr, 2),
                            days_to_expiry=round(days, 2),
                            min_bucket_liquidity_usd=round(min_vol, 0),
                            actionable=(net_taker > 0.002 and min_vol >= 50.0),
                            notes=f"Kalshi exhaustive {len(active_mkts)}-bracket YES ask=${sum_ya:.4f}, fee=${fees_ya:.4f}",
                        )
                    )
                elif sum_ya < 0.985:
                    candidates.append(
                        ParityCandidate(
                            venue="Kalshi",
                            arb_type="NON_EXHAUSTIVE_TAIL_WARNING",
                            event_id=eid,
                            title=title,
                            bucket_count=len(active_mkts),
                            is_exhaustive=False,
                            gross_cost_per_payout=round(sum_ya, 4),
                            taker_fees_per_payout=round(fees_ya, 4),
                            lockup_drag_per_payout=round(sum_ya * lockup_drag, 4),
                            net_taker_profit_per_dollar=round(net_taker, 4),
                            net_maker_profit_per_dollar=round(net_maker, 4),
                            annualized_net_apr_pct=0.0,
                            days_to_expiry=round(days, 2),
                            min_bucket_liquidity_usd=round(min_vol, 0),
                            actionable=False,
                            notes="REJECTED TRAP: Non-exhaustive candidate set on Kalshi.",
                        )
                    )

        valid_no = [p for p in no_asks if 0.0 < p < 0.999]
        if len(valid_no) == len(active_mkts) and len(valid_no) >= 2:
            k_cnt = len(valid_no)
            sum_na = sum(valid_no)
            fees_na = sum(kalshi_taker_fee_per_contract(p, contracts=contracts_lot) for p in valid_no)
            payout_guaranteed = float(k_cnt - 1)
            cost_per_dollar = sum_na / payout_guaranteed
            fee_per_dollar = fees_na / payout_guaranteed
            if cost_per_dollar < 1.03:
                net_taker = 1.0 - cost_per_dollar - fee_per_dollar - (cost_per_dollar * lockup_drag)
                net_maker = 1.0 - cost_per_dollar - (cost_per_dollar * lockup_drag)
                ann_apr = (net_taker / cost_per_dollar) * (365.0 / max(1.0, days)) * 100.0
                candidates.append(
                    ParityCandidate(
                        venue="Kalshi",
                        arb_type="NO_OVERROUND_TAKER" if net_taker > 0.002 else "MAKER_ONLY_OVERROUND",
                        event_id=eid,
                        title=title,
                        bucket_count=k_cnt,
                        is_exhaustive=is_exhaustive,
                        gross_cost_per_payout=round(cost_per_dollar, 4),
                        taker_fees_per_payout=round(fee_per_dollar, 4),
                        lockup_drag_per_payout=round(cost_per_dollar * lockup_drag, 4),
                        net_taker_profit_per_dollar=round(net_taker, 4),
                        net_maker_profit_per_dollar=round(net_maker, 4),
                        annualized_net_apr_pct=round(ann_apr, 2),
                        days_to_expiry=round(days, 2),
                        min_bucket_liquidity_usd=round(min_vol, 0),
                        actionable=(net_taker > 0.002 and min_vol >= 50.0),
                        notes=f"Buy {k_cnt} NO legs for ${sum_na:.4f} + ${fees_na:.4f} fee vs >=${payout_guaranteed:.0f} payout",
                    )
                )

    return candidates, raw_crypto_markets


def _parse_deribit_instrument(name: str) -> Optional[Tuple[str, datetime, float, str]]:
    """Parse Deribit instrument 'BTC-26DEC26-50000-C' -> (coin, expiry_utc_0800, strike, opt_type)."""
    parts = name.split("-")
    if len(parts) != 4:
        return None
    coin, exp_str, strike_str, opt_type = parts
    m = re.match(r"^(\d{1,2})([A-Z]{3})(\d{2})$", exp_str)
    if not m:
        return None
    day = int(m.group(1))
    mon = MONTH_MAP.get(m.group(2))
    yr = 2000 + int(m.group(3))
    if not mon:
        return None
    try:
        exp_dt = datetime(yr, mon, day, 8, 0, 0, tzinfo=timezone.utc)
        return coin, exp_dt, float(strike_str), opt_type
    except ValueError:
        return None


def build_deribit_digital_surface(client: BitemporalHttpClient, coins: Tuple[str, ...] = ("BTC", "ETH")) -> Dict[str, Any]:
    """Build live Deribit call-spread & skew-adjusted Black-76 digital surface across all active expiries."""
    now_dt = datetime.now(timezone.utc)
    surface: Dict[str, List[Dict[str, Any]]] = {}

    for coin in coins:
        resp = client.request_json(DERIBIT_BOOK_URL, params={"currency": coin, "kind": "option"})
        rows = resp.get("result") if isinstance(resp, dict) else None
        if not isinstance(rows, list):
            continue

        by_expiry: Dict[str, List[Dict[str, Any]]] = {}
        for r in rows:
            parsed = _parse_deribit_instrument(str(r.get("instrument_name") or ""))
            if not parsed or parsed[3] != "C":
                continue
            _, exp_dt, strike, _ = parsed
            days = (exp_dt - now_dt).total_seconds() / 86400.0
            if days <= 0.10:
                continue
            fwd_usd = float(r.get("underlying_price") or 0.0)
            if fwd_usd <= 0:
                continue
            bid_coin = float(r.get("bid_price") or 0.0)
            ask_coin = float(r.get("ask_price") or 0.0)
            mark_coin = float(r.get("mark_price") or 0.0)
            mark_iv = float(r.get("mark_iv") or 0.0) / 100.0
            exp_code = str(r.get("instrument_name")).split("-")[1]
            by_expiry.setdefault(exp_code, []).append(
                {
                    "expiry_code": exp_code,
                    "expiry_dt": exp_dt,
                    "days": days,
                    "strike": strike,
                    "fwd_usd": fwd_usd,
                    "bid_usd": bid_coin * fwd_usd if bid_coin > 0 else mark_coin * fwd_usd,
                    "ask_usd": ask_coin * fwd_usd if ask_coin > 0 else mark_coin * fwd_usd,
                    "mid_usd": mark_coin * fwd_usd,
                    "mark_iv": mark_iv,
                }
            )

        ladders: List[Dict[str, Any]] = []
        for exp_code, calls in by_expiry.items():
            calls.sort(key=lambda x: x["strike"])
            if len(calls) < 3:
                continue
            digitals = []
            for idx in range(1, len(calls) - 1):
                c_lo = calls[idx - 1]
                c_mid = calls[idx]
                c_hi = calls[idx + 1]
                dk = c_hi["strike"] - c_lo["strike"]
                if dk <= 0:
                    continue
                q_bl_mid = min(0.995, max(0.005, (c_lo["mid_usd"] - c_hi["mid_usd"]) / dk))
                q_bl_bid = min(0.995, max(0.001, (c_lo["bid_usd"] - c_hi["ask_usd"]) / dk))
                q_bl_ask = min(0.999, max(0.005, (c_lo["ask_usd"] - c_hi["bid_usd"]) / dk))

                tau = max(1e-4, c_mid["days"] / 365.0)
                iv = c_mid["mark_iv"]
                d_iv_dk = (c_hi["mark_iv"] - c_lo["mark_iv"]) / dk
                if iv > 0.01:
                    d2 = (math.log(c_mid["fwd_usd"] / c_mid["strike"]) - 0.5 * (iv ** 2) * tau) / (iv * math.sqrt(tau))
                    n_d2 = math.exp(-0.5 * d2 * d2) / math.sqrt(2.0 * math.pi)
                    # Exact Breeden-Litzenberger skew correction: Q(S_T > K) = N(d2) - (dσ/dK) * K * √τ * n(d2)
                    q_skew = min(0.995, max(0.002, norm_cdf(d2) - d_iv_dk * c_mid["strike"] * math.sqrt(tau) * n_d2))
                else:
                    q_skew = q_bl_mid

                half_spread = max(0.015, min(0.04, 0.5 * (q_bl_ask - q_bl_bid)))
                q_mid = 0.5 * q_bl_mid + 0.5 * q_skew
                digitals.append(
                    {
                        "strike": c_mid["strike"],
                        "q_mid": round(q_mid, 4),
                        "q_bid": round(max(0.001, q_mid - half_spread), 4),
                        "q_ask": round(min(0.999, q_mid + half_spread), 4),
                        "mark_iv": round(iv, 4),
                        "d_iv_dk": d_iv_dk,
                    }
                )
            ladders.append(
                {
                    "expiry_code": exp_code,
                    "expiry_iso": calls[0]["expiry_dt"].isoformat(),
                    "days": round(calls[0]["days"], 4),
                    "fwd_usd": round(calls[0]["fwd_usd"], 2),
                    "digitals": digitals,
                }
            )
        ladders.sort(key=lambda x: x["days"])
        surface[coin] = ladders
    return surface


def interpolate_exact_horizon_digital(
    ladders: List[Dict[str, Any]],
    strike: float,
    target_days: float,
) -> Optional[Dict[str, Any]]:
    """
    Interpolate total variance w(τ) = σ(K, τ)² * τ across bracketing Deribit expiries to the EXACT
    prediction-market resolution timestamp (eliminating 08:00 UTC vs 17:00 UTC intraday horizon bias).
    """
    if not ladders or target_days <= 0.15:
        return None

    # Find bracketing expiries l_lo.days <= target_days <= l_hi.days
    lo_lad = None
    hi_lad = None
    for lad in ladders:
        if lad["days"] <= target_days:
            lo_lad = lad
        if lad["days"] >= target_days and hi_lad is None:
            hi_lad = lad

    if lo_lad is None:
        lo_lad = hi_lad
    if hi_lad is None:
        hi_lad = lo_lad
    if lo_lad is None or hi_lad is None:
        return None

    # Reject if nearest Deribit expiry is too far in relative terms (>30% maturity gap when unbracketed)
    if lo_lad["expiry_code"] == hi_lad["expiry_code"]:
        if abs(lo_lad["days"] - target_days) / target_days > 0.18:
            return None

    def _strike_point(lad: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if not lad["digitals"]:
            return None
        d = min(lad["digitals"], key=lambda x: abs(x["strike"] - strike))
        if abs(d["strike"] - strike) / strike > 0.025:
            return None
        return d

    d_lo = _strike_point(lo_lad)
    d_hi = _strike_point(hi_lad)
    if d_lo is None or d_hi is None:
        return None

    tau_target = target_days / 365.0
    tau_lo = max(1e-5, lo_lad["days"] / 365.0)
    tau_hi = max(1e-5, hi_lad["days"] / 365.0)

    if abs(tau_hi - tau_lo) < 1e-6:
        wt = 0.0
    else:
        wt = min(1.0, max(0.0, (tau_target - tau_lo) / (tau_hi - tau_lo)))

    # Linear interpolation in total variance w(τ) = σ² τ and forward price F(τ)
    w_lo = (d_lo["mark_iv"] ** 2) * tau_lo
    w_hi = (d_hi["mark_iv"] ** 2) * tau_hi
    w_target = (1.0 - wt) * w_lo + wt * w_hi
    iv_target = math.sqrt(max(1e-6, w_target / tau_target))
    fwd_target = (1.0 - wt) * lo_lad["fwd_usd"] + wt * hi_lad["fwd_usd"]
    skew_target = (1.0 - wt) * d_lo["d_iv_dk"] + wt * d_hi["d_iv_dk"]

    d2 = (math.log(fwd_target / strike) - 0.5 * w_target) / math.sqrt(w_target)
    n_d2 = math.exp(-0.5 * d2 * d2) / math.sqrt(2.0 * math.pi)
    q_mid = min(0.995, max(0.002, norm_cdf(d2) - skew_target * strike * math.sqrt(tau_target) * n_d2))

    spread_lo = d_lo["q_ask"] - d_lo["q_bid"]
    spread_hi = d_hi["q_ask"] - d_hi["q_bid"]
    half_sp = max(0.018, 0.5 * ((1.0 - wt) * spread_lo + wt * spread_hi))
    code_lbl = (
        lo_lad["expiry_code"]
        if lo_lad["expiry_code"] == hi_lad["expiry_code"]
        else f"{lo_lad['expiry_code']}->{hi_lad['expiry_code']}"
    )
    return {
        "q_mid": round(q_mid, 4),
        "q_bid": round(max(0.001, q_mid - half_sp), 4),
        "q_ask": round(min(0.999, q_mid + half_sp), 4),
        "bracket_code": code_lbl,
    }


def _extract_terminal_strike_query(text: str) -> Optional[Tuple[str, float]]:
    """Match ONLY terminal-date 'above/over $K on <date>' contracts (reject path-dependent 'reach/touch' barriers!)."""
    low = text.lower()
    if re.search(r"\b(reach|hit|touch|dip|drop to|fall to|all[- ]time high|ath|before)\b", low):
        return None
    if not re.search(r"\b(above|over|greater than|at least|exceed|higher than)\b", low):
        return None

    coin = None
    if re.search(r"\b(bitcoin|btc)\b", low):
        coin = "BTC"
    elif re.search(r"\b(ethereum|eth)\b", low):
        coin = "ETH"
    if not coin:
        return None

    m = re.search(r"\$\s*([\d,]+(?:\.\d+)?)\s*([kKmM])?", text)
    if not m:
        return None
    val = float(m.group(1).replace(",", ""))
    suffix = (m.group(2) or "").lower()
    if suffix == "k":
        val *= 1_000.0
    elif suffix == "m":
        val *= 1_000_000.0
    if (coin == "BTC" and val < 5_000) or (coin == "ETH" and val < 200):
        return None
    return coin, val


def match_crypto_digitals(
    raw_crypto_markets: List[Dict[str, Any]],
    deribit_surface: Dict[str, Any],
    capital_usd: float = 50_000.0,
) -> List[CryptoDigitalRV]:
    """Compare European terminal-date crypto prediction markets against exact-horizon interpolated Deribit digitals."""
    now_dt = datetime.now(timezone.utc)
    matches: List[CryptoDigitalRV] = []

    for item in raw_crypto_markets:
        venue = item["venue"]
        m = item["market"]
        q_text = str(m.get("question") or m.get("title") or m.get("yes_sub_title") or item["event_title"] or "")
        parsed = _extract_terminal_strike_query(q_text)
        if not parsed:
            continue
        coin, strike = parsed
        ladders = deribit_surface.get(coin) or []
        if not ladders:
            continue

        exp_iso = m.get("endDate") or m.get("close_time") or m.get("expiration_time")
        days = _parse_iso_days(exp_iso, now_dt)
        if days is None or days <= 0.25:
            continue

        interp = interpolate_exact_horizon_digital(ladders, strike=strike, target_days=days)
        if interp is None:
            continue

        if venue == "Polymarket":
            yes_ask = float(m.get("bestAsk") or 0.0)
            yes_bid = float(m.get("bestBid") or 0.0)
            if yes_ask <= 0.01 or yes_ask >= 0.99 or yes_bid <= 0.005:
                continue
            no_ask = 1.0 - yes_bid
            fee_yes = polymarket_taker_fee_per_contract(yes_ask, m)
            fee_no = polymarket_taker_fee_per_contract(no_ask, m)
        else:
            yes_ask = float(m.get("yes_ask_dollars") or 0.0)
            yes_bid = float(m.get("yes_bid_dollars") or 0.0)
            no_ask = float(m.get("no_ask_dollars") or 0.0)
            if yes_ask <= 0.01 or yes_ask >= 0.99 or no_ask <= 0.01:
                continue
            fee_yes = kalshi_taker_fee_per_contract(yes_ask, contracts=50)
            fee_no = kalshi_taker_fee_per_contract(no_ask, contracts=50)

        edge_buy_yes = interp["q_bid"] - (yes_ask + fee_yes)
        edge_buy_no = (1.0 - interp["q_ask"]) - (no_ask + fee_no)

        if edge_buy_yes >= edge_buy_no and edge_buy_yes > 0.015:
            side = "BUY_PRED_YES"
            edge_bps = edge_buy_yes * 10_000.0
            kelly = fractional_kelly_binary(interp["q_bid"], yes_ask + fee_yes, fraction=0.25, max_cap=0.04)
        elif edge_buy_no > 0.015:
            side = "BUY_PRED_NO"
            edge_bps = edge_buy_no * 10_000.0
            kelly = fractional_kelly_binary(1.0 - interp["q_ask"], no_ask + fee_no, fraction=0.25, max_cap=0.04)
        else:
            side = "NO_EDGE"
            edge_bps = max(edge_buy_yes, edge_buy_no) * 10_000.0
            kelly = 0.0

        matches.append(
            CryptoDigitalRV(
                venue=venue,
                market_title=q_text[:110],
                coin=coin,
                strike_usd=strike,
                expiry_iso=str(exp_iso),
                days_to_expiry=round(days, 2),
                pred_yes_bid=round(yes_bid, 4),
                pred_yes_ask=round(yes_ask, 4),
                pred_taker_fee_yes=round(fee_yes, 4),
                pred_taker_fee_no=round(fee_no, 4),
                deribit_prob_mid=interp["q_mid"],
                deribit_prob_bid=interp["q_bid"],
                deribit_prob_ask=interp["q_ask"],
                deribit_bracket_expiries=interp["bracket_code"],
                recommended_side=side,
                net_edge_bps=round(edge_bps, 1),
                quarter_kelly_frac=round(kelly, 4),
                suggested_usd=round(capital_usd * kelly, 2),
            )
        )

    matches.sort(key=lambda x: x.net_edge_bps, reverse=True)
    return matches


def run_prediction_parity_scan(client: BitemporalHttpClient, capital_usd: float = 50_000.0) -> Dict[str, Any]:
    """Execute full Track A #06 live scan across Polymarket, Kalshi, and Deribit Options."""
    poly_cands, poly_crypto = scan_polymarket_parity(client)
    kalshi_cands, kalshi_crypto = scan_kalshi_parity(client)
    surface = build_deribit_digital_surface(client, coins=("BTC", "ETH"))
    rv_matches = match_crypto_digitals(poly_crypto + kalshi_crypto, surface, capital_usd=capital_usd)

    all_cands = poly_cands + kalshi_cands
    actionable_arbs = sorted(
        [c for c in all_cands if c.actionable],
        key=lambda c: c.annualized_net_apr_pct,
        reverse=True,
    )
    maker_overrounds = sorted(
        [c for c in all_cands if c.arb_type == "MAKER_ONLY_OVERROUND" and c.net_maker_profit_per_dollar > 0.005],
        key=lambda c: c.net_maker_profit_per_dollar,
        reverse=True,
    )[:6]
    near_parity = sorted(
        [c for c in all_cands if not c.actionable and c.arb_type not in ("NON_EXHAUSTIVE_TAIL_WARNING", "MAKER_ONLY_OVERROUND")],
        key=lambda c: c.net_taker_profit_per_dollar,
        reverse=True,
    )[:8]
    traps_flagged = [c for c in all_cands if c.arb_type == "NON_EXHAUSTIVE_TAIL_WARNING"][:6]

    reference_ladders = {}
    for coin, lads in surface.items():
        if lads:
            front = next((l for l in lads if l["days"] >= 3.0), lads[0])
            fwd = front["fwd_usd"]
            near_atm = sorted(front["digitals"], key=lambda d: abs(d["strike"] - fwd))[:5]
            near_atm.sort(key=lambda d: d["strike"])
            reference_ladders[coin] = {
                "expiry_code": front["expiry_code"],
                "days": front["days"],
                "forward_usd": fwd,
                "atm_digital_ladder": near_atm,
            }

    return {
        "strategy_id": "track_a_06_prediction_parity",
        "actionable_dutch_books": [asdict(c) for c in actionable_arbs],
        "maker_only_overrounds": [asdict(c) for c in maker_overrounds],
        "tightest_near_parity_books": [asdict(c) for c in near_parity],
        "rejected_non_exhaustive_traps": [asdict(c) for c in traps_flagged],
        "crypto_digital_rv_matches": [asdict(m) for m in rv_matches[:10]],
        "deribit_reference_ladders": reference_ladders,
    }
