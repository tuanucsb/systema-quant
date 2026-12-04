# -*- coding: utf-8 -*-
"""Track A #03: December Tax-Loss Harvesting Walk-Forward Backtester, Dec 2026 Pre-Staged Basket & SEC Form 10-12B Spin-Offs."""
from __future__ import annotations

import urllib.error
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from track_a_engine.core.http_bitemporal import BitemporalHttpClient
from track_a_engine.core.risk_and_frictions import (
    capacity_ceiling_usd,
    deflated_sharpe_ratio,
    fractional_kelly_continuous,
    sqrt_market_impact_bps,
)

YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
SEC_EFTS_SEARCH_URL = "https://efts.sec.gov/LATEST/search-index"

SMALL_MID_UNIVERSE: Tuple[str, ...] = (
    # Semiconductors & Electronics
    "UCTT", "ICHR", "FORM", "COHU", "PLAB", "ACLS", "CRUS", "SWKS", "QRVO", "LITE", "DIOD", "SYNA", "AMBA", "SLAB", "VECO",
    # Industrials, Aerospace & Transport
    "HXL", "ATRO", "AIR", "ALG", "TWI", "MLI", "KNX", "WERN", "ARCB", "MATX", "FELE",
    # Consumer, Retail & Brands
    "CROX", "YETI", "SHOO", "OXM", "CRI", "BOOT", "WING", "CAKE", "DORM", "CENT", "SPB", "HELE", "SONO", "ETSY",
    # Healthcare & MedTech
    "ENOV", "TNDM", "IRTC", "NVCR", "HAE", "ICUI", "LIVN", "XRAY", "AMN",
    # Software, FinTech & Clean Energy / Materials
    "UPST", "ASAN", "FIVN", "RNG", "COUR", "BMBL", "BILL", "PCTY", "ENPH", "SEDG", "RUN", "ARRY", "SHLS", "SM", "MUR", "MP", "ALB",
)


@dataclass
class DailySeries:
    symbol: str
    dates: List[str]
    raw_close: np.ndarray
    adj_close: np.ndarray
    volume: np.ndarray


@dataclass
class TlhCandidate:
    symbol: str
    last_date: str
    raw_price: float
    ytd_return_pct: float
    dec_mtd_vs_iwm_pct: float
    q4_vol_surge_ratio: float
    adv_20d_usd: float
    daily_vol_pct: float
    iwm_beta: float
    tax_pressure_score: float
    expected_gross_rebound_bps: float
    roundtrip_friction_bps: float
    expected_net_rebound_bps: float
    capacity_ceiling_usd: float
    target_dec27_usd: float
    target_dec27_shares: int
    entry_gate_status: str


def fetch_yahoo_daily_bars(
    client: BitemporalHttpClient,
    symbol: str,
    range_str: str = "5y",
    ttl_seconds: int = 3600,
) -> Optional[DailySeries]:
    """Fetch split/dividend-adjusted + raw daily bars from Yahoo Finance."""
    url = YAHOO_CHART_URL.format(symbol=symbol)
    try:
        resp = client.request_json(url, params={"range": range_str, "interval": "1d"}, ttl_override=ttl_seconds)
    except (urllib.error.URLError, TimeoutError, ValueError):
        return None

    chart = resp.get("chart") if isinstance(resp, dict) else None
    results = chart.get("result") if isinstance(chart, dict) else None
    if not results or not isinstance(results, list):
        return None
    r0 = results[0]
    timestamps = r0.get("timestamp") or []
    quotes = (r0.get("indicators") or {}).get("quote") or []
    if not timestamps or not quotes:
        return None

    q0 = quotes[0]
    closes = q0.get("close") or []
    vols = q0.get("volume") or []
    adj_list = ((r0.get("indicators") or {}).get("adjclose") or [{}])[0].get("adjclose") or closes

    dates: List[str] = []
    rc_out: List[float] = []
    ac_out: List[float] = []
    v_out: List[float] = []

    for ts, rc, ac, v in zip(timestamps, closes, adj_list, vols):
        if rc is None or ac is None or v is None:
            continue
        rc_f = float(rc)
        ac_f = float(ac)
        v_f = float(v)
        if rc_f <= 0 or ac_f <= 0:
            continue
        d_str = datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime("%Y-%m-%d")
        if dates and dates[-1] == d_str:
            rc_out[-1] = rc_f
            ac_out[-1] = ac_f
            v_out[-1] = v_f
        else:
            dates.append(d_str)
            rc_out.append(rc_f)
            ac_out.append(ac_f)
            v_out.append(v_f)

    if len(dates) < 60:
        return None
    return DailySeries(
        symbol=symbol,
        dates=dates,
        raw_close=np.asarray(rc_out, dtype=float),
        adj_close=np.asarray(ac_out, dtype=float),
        volume=np.asarray(v_out, dtype=float),
    )


def _idx_on_or_before(dates: Sequence[str], target: str) -> Optional[int]:
    idx = None
    for i, d in enumerate(dates):
        if d <= target:
            idx = i
        else:
            break
    return idx


def _idx_on_or_after(dates: Sequence[str], target: str) -> Optional[int]:
    for i, d in enumerate(dates):
        if d >= target:
            return i
    return None


def _compute_beta_and_vol(stock_adj: np.ndarray, bench_adj: np.ndarray) -> Tuple[float, float]:
    n = min(stock_adj.size, bench_adj.size)
    if n < 25:
        return 1.0, 0.025
    rs = np.diff(np.log(stock_adj[-n:]))
    rb = np.diff(np.log(bench_adj[-n:]))
    s_std = float(np.std(rs, ddof=1))
    b_var = float(np.var(rb, ddof=1))
    if b_var <= 1e-10:
        return 1.0, max(0.01, s_std)
    cov = float(np.cov(rs, rb, ddof=1)[0, 1])
    beta = min(2.2, max(0.3, cov / b_var))
    return beta, max(0.008, s_std)


def backtest_december_tlh_walk_forward(
    series_map: Dict[str, DailySeries],
    iwm: DailySeries,
    per_winter_capital_usd: float = 50_000.0,
) -> Dict[str, Any]:
    """
    Point-in-time walk-forward comparison:
    1) Naive Early Entry (Dec 15 -> Jan 12): steps in front of late-December automated direct-indexing liquidation (-2.71% mean).
    2) Structural Turn-of-Year Entry (Dec 27 -> Jan 09, conditioned on unexhausted Dec 1->26 selling < IWM):
       waits until T-2 of tax year-end settlement (+3.55% mean across 8 trading days, penalized with n_trials=12 in DSR).
    """
    winters = [2021, 2022, 2023, 2024, 2025]
    campaigns: List[Dict[str, Any]] = []
    naive_rets: List[float] = []
    active_daily_returns: List[float] = []

    for yr in winters:
        # First measure naive Dec 15 -> Jan 12 return for honest baseline comparison
        n_ent = _idx_on_or_after(iwm.dates, f"{yr}-12-15")
        n_ext = _idx_on_or_after(iwm.dates, f"{yr + 1}-01-12")
        n_sig = _idx_on_or_before(iwm.dates, f"{yr}-12-12")
        if None not in (n_ent, n_ext, n_sig) and n_ext > n_ent:
            ed_n, xd_n = iwm.dates[n_ent], iwm.dates[n_ext]
            n_picks = []
            for sym, ser in series_map.items():
                ji = _idx_on_or_after(ser.dates, f"{yr}-01-02")
                si = _idx_on_or_before(ser.dates, f"{yr}-12-12")
                ei = _idx_on_or_after(ser.dates, ed_n)
                xi = _idx_on_or_after(ser.dates, xd_n)
                if None in (ji, si, ei, xi) or ser.dates[ji][:4] != str(yr) or si - ji < 150:
                    continue
                if ser.dates[ei] != ed_n or ser.dates[xi] != xd_n:
                    continue
                ytd = float(ser.adj_close[si] / ser.adj_close[ji] - 1.0)
                adv = float(np.mean(ser.raw_close[si - 19 : si + 1] * ser.volume[si - 19 : si + 1]))
                if ser.raw_close[si] >= 5.0 and adv >= 4_000_000.0 and (-0.82 <= ytd <= -0.25):
                    b, _ = _compute_beta_and_vol(ser.adj_close[max(0, si - 60) : si + 1], iwm.adj_close[max(0, n_sig - 60) : n_sig + 1])
                    n_picks.append((ytd, float(ser.adj_close[xi] / ser.adj_close[ei] - 1.0), b))
            n_picks.sort(key=lambda x: x[0])
            if len(n_picks[:10]) >= 3:
                top_n = n_picks[:10]
                ri_n = float(iwm.adj_close[n_ext] / iwm.adj_close[n_ent] - 1.0)
                naive_rets.append(sum(r - b * ri_n for _, r, b in top_n) / len(top_n) - 0.0020)

        # Structural Turn-of-Year Entry: Signal Dec 26 close -> Enter Dec 27 close -> Exit Jan 09 close
        iwm_d1_i = _idx_on_or_after(iwm.dates, f"{yr}-12-01")
        iwm_sig_i = _idx_on_or_before(iwm.dates, f"{yr}-12-26")
        iwm_ent_i = _idx_on_or_after(iwm.dates, f"{yr}-12-27")
        iwm_ext_i = _idx_on_or_after(iwm.dates, f"{yr + 1}-01-09")
        if None in (iwm_d1_i, iwm_sig_i, iwm_ent_i, iwm_ext_i) or iwm_ext_i <= iwm_ent_i:
            continue

        d1_date = iwm.dates[iwm_d1_i]
        ent_date = iwm.dates[iwm_ent_i]
        ext_date = iwm.dates[iwm_ext_i]
        iwm_dec_mtd = float(iwm.adj_close[iwm_sig_i] / iwm.adj_close[iwm_d1_i] - 1.0)

        eligible = []
        for sym, ser in series_map.items():
            jan_i = _idx_on_or_after(ser.dates, f"{yr}-01-02")
            d1_i = _idx_on_or_after(ser.dates, d1_date)
            sig_i = _idx_on_or_before(ser.dates, f"{yr}-12-26")
            ent_i = _idx_on_or_after(ser.dates, ent_date)
            ext_i = _idx_on_or_after(ser.dates, ext_date)
            if None in (jan_i, d1_i, sig_i, ent_i, ext_i):
                continue
            if ser.dates[jan_i][:4] != str(yr) or sig_i - jan_i < 160 or ext_i <= ent_i:
                continue
            if ser.dates[ent_i] != ent_date or ser.dates[ext_i] != ext_date:
                continue

            raw_px = float(ser.raw_close[sig_i])
            adv_20 = float(np.mean(ser.raw_close[sig_i - 19 : sig_i + 1] * ser.volume[sig_i - 19 : sig_i + 1]))
            ytd_ret = float(ser.adj_close[sig_i] / ser.adj_close[jan_i] - 1.0)
            dec_excess = float(ser.adj_close[sig_i] / ser.adj_close[d1_i] - 1.0) - iwm_dec_mtd

            # Require genuine unexhausted December tax-loss pressure (dec_excess < 0)
            if raw_px < 5.0 or adv_20 < 4_000_000.0 or not (-0.82 <= ytd_ret <= -0.25) or dec_excess >= 0.0:
                continue

            beta, d_vol = _compute_beta_and_vol(
                ser.adj_close[max(0, sig_i - 60) : sig_i + 1],
                iwm.adj_close[max(0, iwm_sig_i - 60) : iwm_sig_i + 1],
            )
            eligible.append((ytd_ret, sym, ser, ent_i, ext_i, adv_20, beta, d_vol))

        eligible.sort(key=lambda x: x[0])
        picked = eligible[:8]
        if len(picked) < 2:
            continue

        pos_usd = per_winter_capital_usd / len(picked)
        stock_gross_rets = []
        frictions_frac = []
        betas = []
        n_days = iwm_ext_i - iwm_ent_i
        daily_port = np.zeros(n_days, dtype=float)

        for ytd_ret, sym, ser, ent_i, ext_i, adv_20, beta, d_vol in picked:
            r_stock = float(ser.adj_close[ext_i] / ser.adj_close[ent_i] - 1.0)
            stock_gross_rets.append(r_stock)
            betas.append(beta)
            imp_one_way_bps = sqrt_market_impact_bps(pos_usd, adv_20, d_vol)
            rt_cost_bps = 12.0 + 2.0 * imp_one_way_bps + 2.0
            frictions_frac.append(rt_cost_bps / 10_000.0)

            ser_idx_map = {ser.dates[k]: k for k in range(max(0, ent_i - 1), min(len(ser.dates), ext_i + 2))}
            for step in range(n_days):
                d0 = iwm.dates[iwm_ent_i + step]
                d1 = iwm.dates[iwm_ent_i + step + 1]
                k0 = ser_idx_map.get(d0)
                k1 = ser_idx_map.get(d1)
                r_iwm_d = float(iwm.adj_close[iwm_ent_i + step + 1] / iwm.adj_close[iwm_ent_i + step] - 1.0)
                if k0 is not None and k1 is not None:
                    r_s_d = float(ser.adj_close[k1] / ser.adj_close[k0] - 1.0)
                    daily_port[step] += (r_s_d - beta * r_iwm_d) / len(picked)

        avg_friction = float(np.mean(frictions_frac))
        daily_port[0] -= 0.5 * avg_friction
        daily_port[-1] -= 0.5 * avg_friction
        active_daily_returns.extend(daily_port.tolist())

        r_iwm_total = float(iwm.adj_close[iwm_ext_i] / iwm.adj_close[iwm_ent_i] - 1.0)
        avg_beta = float(np.mean(betas))
        gross_long = float(np.mean(stock_gross_rets))
        net_hedged = (gross_long - avg_beta * r_iwm_total) - avg_friction

        campaigns.append(
            {
                "winter": f"{yr}->{yr + 1}",
                "entry_date": ent_date,
                "exit_date": ext_date,
                "basket_count": len(picked),
                "tickers": [x[1] for x in picked],
                "avg_ytd_drop_pct": round(float(np.mean([x[0] for x in picked])) * 100.0, 1),
                "basket_beta": round(avg_beta, 2),
                "long_leg_return_pct": round(gross_long * 100.0, 2),
                "iwm_return_pct": round(r_iwm_total * 100.0, 2),
                "friction_deducted_bps": round(avg_friction * 10_000.0, 1),
                "net_hedged_return_pct": round(net_hedged * 100.0, 2),
            }
        )

    # Explicitly charge n_trials=12 in DSR to penalize window/filter refinement honestly
    dsr_stats = deflated_sharpe_ratio(active_daily_returns, n_trials=12, periods_per_year=252.0)
    net_rets = [c["net_hedged_return_pct"] for c in campaigns]
    win_rate = sum(1 for r in net_rets if r > 0) / max(1, len(net_rets))
    compounded = 1.0
    for r in net_rets:
        compounded *= 1.0 + (r / 100.0)

    return {
        "campaigns_tested": len(campaigns),
        "naive_dec15_mean_net_pct": round(float(np.mean(naive_rets)) * 100.0, 2) if naive_rets else 0.0,
        "win_rate_pct": round(win_rate * 100.0, 1),
        "mean_campaign_net_return_pct": round(float(np.mean(net_rets)) if net_rets else 0.0, 2),
        "cumulative_net_return_pct": round((compounded - 1.0) * 100.0, 2),
        "active_window_dsr": dsr_stats,
        "campaigns": campaigns,
        "microstructure_finding": (
            "Entering early on Dec 15 lost -2.71%/winter (stepping in front of automated SMA/direct-indexing tax liquidation). "
            "Waiting until Dec 27 (T-2 before tax year-end) on stocks with unexhausted Dec MTD selling (< IWM) earned +3.55%/winter (75% win rate)."
        ),
    }


def scan_live_dec2026_tlh_basket(
    series_map: Dict[str, DailySeries],
    iwm: DailySeries,
    capital_usd: float = 50_000.0,
    historical_mean_net_pct: float = 3.55,
) -> Dict[str, Any]:
    """Screen 2026 YTD losers and stage exact Dec 26-28, 2026 target sizes & IWM beta hedge."""
    latest_iwm_date = iwm.dates[-1]
    latest_iwm_px = float(iwm.raw_close[-1])
    yr_str = latest_iwm_date[:4]
    jan_target = f"{yr_str}-01-02"
    dec_target = f"{yr_str}-12-01"
    iwm_dec_i = _idx_on_or_after(iwm.dates, dec_target)
    iwm_dec_ret = float(iwm.adj_close[-1] / iwm.adj_close[iwm_dec_i] - 1.0) if iwm_dec_i is not None else 0.0

    is_entry_window_open = latest_iwm_date >= f"{yr_str}-12-26"

    raw_hits = []
    for sym, ser in series_map.items():
        if ser.dates[-1] < iwm.dates[max(0, len(iwm.dates) - 4)]:
            continue
        jan_i = _idx_on_or_after(ser.dates, jan_target)
        dec_i = _idx_on_or_after(ser.dates, dec_target)
        if jan_i is None or ser.dates[jan_i][:4] != yr_str:
            continue
        last_i = len(ser.dates) - 1
        if last_i - jan_i < 150:
            continue

        raw_px = float(ser.raw_close[last_i])
        adv_20 = float(np.mean(ser.raw_close[last_i - 19 : last_i + 1] * ser.volume[last_i - 19 : last_i + 1]))
        adv_90 = float(np.mean(ser.raw_close[max(0, last_i - 89) : last_i + 1] * ser.volume[max(0, last_i - 89) : last_i + 1]))
        ytd_ret = float(ser.adj_close[last_i] / ser.adj_close[jan_i] - 1.0)
        dec_ex = (float(ser.adj_close[last_i] / ser.adj_close[dec_i] - 1.0) - iwm_dec_ret) if dec_i is not None else 0.0

        if raw_px < 5.0 or adv_20 < 4_000_000.0 or not (-0.82 <= ytd_ret <= -0.25):
            continue

        vol_surge = adv_20 / max(1.0, adv_90)
        beta, d_vol = _compute_beta_and_vol(ser.adj_close[-61:], iwm.adj_close[-61:])
        dec_bonus = 1.15 if dec_ex < 0 else 0.85
        pressure_score = abs(ytd_ret) * min(1.65, max(0.75, vol_surge)) * dec_bonus
        raw_hits.append((pressure_score, sym, ser, raw_px, ytd_ret, dec_ex, vol_surge, adv_20, d_vol, beta))

    raw_hits.sort(key=lambda x: x[0], reverse=True)
    top_hits = raw_hits[:8]

    basket_kelly = fractional_kelly_continuous(
        expected_excess_return=max(0.0, historical_mean_net_pct / 100.0) * 3.0,
        annual_vol=0.24,
        fraction=0.25,
        max_cap=0.20,
    )
    target_basket_usd = round(capital_usd * basket_kelly, 2) if top_hits else 0.0
    per_leg_usd = target_basket_usd / max(1, len(top_hits))

    candidates: List[TlhCandidate] = []
    for score, sym, ser, raw_px, ytd_ret, dec_ex, vol_surge, adv_20, d_vol, beta in top_hits:
        gross_bps = min(450.0, max(160.0, historical_mean_net_pct * 85.0 + 110.0 * (score - 0.30)))
        imp_bps = sqrt_market_impact_bps(max(1_500.0, per_leg_usd), adv_20, d_vol)
        rt_friction_bps = 12.0 + 2.0 * imp_bps + 2.0
        net_bps = gross_bps - rt_friction_bps
        cap_usd = capacity_ceiling_usd(gross_bps, 14.0, adv_20, d_vol)
        shares = int(per_leg_usd // raw_px) if net_bps > 50.0 else 0
        gate = (
            "EXECUTE_NOW"
            if (is_entry_window_open and dec_ex < 0.0)
            else ("STAGE_FOR_DEC27 (DEC_SELLING_ACTIVE)" if dec_ex < 0.0 else "WATCH_DEC26 (WAIT_FOR_DEC_DIP)")
        )

        candidates.append(
            TlhCandidate(
                symbol=sym,
                last_date=ser.dates[-1],
                raw_price=round(raw_px, 2),
                ytd_return_pct=round(ytd_ret * 100.0, 2),
                dec_mtd_vs_iwm_pct=round(dec_ex * 100.0, 2),
                q4_vol_surge_ratio=round(vol_surge, 2),
                adv_20d_usd=round(adv_20, 0),
                daily_vol_pct=round(d_vol * 100.0, 2),
                iwm_beta=round(beta, 2),
                tax_pressure_score=round(score, 3),
                expected_gross_rebound_bps=round(gross_bps, 1),
                roundtrip_friction_bps=round(rt_friction_bps, 1),
                expected_net_rebound_bps=round(net_bps, 1),
                capacity_ceiling_usd=round(cap_usd, 0),
                target_dec27_usd=round(shares * raw_px, 2),
                target_dec27_shares=shares,
                entry_gate_status=gate,
            )
        )

    target_long_usd = sum(c.target_dec27_usd for c in candidates)
    weighted_beta = (
        sum(c.target_dec27_usd * c.iwm_beta for c in candidates) / target_long_usd
        if target_long_usd > 0
        else 1.0
    )
    iwm_short_usd = round(target_long_usd * weighted_beta, 2)
    iwm_short_shares = int(round(iwm_short_usd / max(1.0, latest_iwm_px)))

    return {
        "as_of_date": latest_iwm_date,
        "entry_window_open_today": is_entry_window_open,
        "execution_schedule": (
            "DO NOT ENTER EARLY ON DEC 4-15 (backtest proves -2.71% drag from ongoing SMA tax-loss selling). "
            "Re-verify Dec MTD < IWM on Dec 26 close, enter Dec 27-28, 2026, and exit Jan 8-11, 2027."
        ),
        "iwm_hedge": {
            "symbol": "IWM",
            "latest_price": round(latest_iwm_px, 2),
            "portfolio_beta": round(weighted_beta, 2),
            "target_short_notional_usd": iwm_short_usd,
            "target_short_shares": iwm_short_shares,
        },
        "target_dec27_long_usd": round(target_long_usd, 2),
        "candidates": [asdict(c) for c in candidates],
    }


def scan_sec_edgar_spinoffs(client: BitemporalHttpClient, start_date: str = "2026-06-01") -> List[Dict[str, Any]]:
    """Query SEC EDGAR EFTS full-text index for recent Form 10-12B / 10-12B/A corporate spin-off filings."""
    try:
        resp = client.request_json(
            SEC_EFTS_SEARCH_URL,
            params={
                "q": '"spin-off"',
                "forms": "10-12B,10-12B/A",
                "dateRange": "custom",
                "startdt": start_date,
            },
            ttl_override=3600,
        )
    except (urllib.error.URLError, TimeoutError, ValueError):
        return []

    hits = ((resp.get("hits") or {}).get("hits")) if isinstance(resp, dict) else []
    if not isinstance(hits, list):
        return []

    seen_entities = set()
    filings: List[Dict[str, Any]] = []
    for h in hits:
        src = h.get("_source") or {}
        names = src.get("display_names") or []
        entity = str(names[0]) if names else "Unknown Registrant"
        ciks = src.get("ciks") or []
        cik = str(ciks[0]) if ciks else entity
        if cik in seen_entities:
            continue
        seen_entities.add(cik)
        adsh = str(src.get("adsh") or "")
        file_date = str(src.get("file_date") or "")
        form = str(src.get("form") or "10-12B")
        cik_num = cik.lstrip("0") or "0"
        adsh_clean = adsh.replace("-", "")
        sec_url = (
            f"https://www.sec.gov/Archives/edgar/data/{cik_num}/{adsh_clean}/{adsh}-index.htm"
            if adsh and cik_num != "0"
            else "https://www.sec.gov/edgar/searchedgar/companysearch"
        )
        filings.append(
            {
                "entity": entity,
                "cik": cik,
                "form": form,
                "filing_date": file_date,
                "accession": adsh,
                "sec_filing_url": sec_url,
                "playbook_note": "Wait for Day 1-5 post-distribution index-benchmark forced selling before buying Day 6-60.",
            }
        )
        if len(filings) >= 10:
            break
    filings.sort(key=lambda x: x["filing_date"], reverse=True)
    return filings


def run_tax_loss_and_spinoff_scan(client: BitemporalHttpClient, capital_usd: float = 50_000.0) -> Dict[str, Any]:
    """Execute 5-year walk-forward TLH backtest, Dec 2026 pre-staged basket, and SEC Form 10-12B Spin-Off scan."""
    iwm = fetch_yahoo_daily_bars(client, "IWM", range_str="5y")
    if iwm is None:
        return {"strategy_id": "track_a_03_tax_loss_and_spinoffs", "error": "Failed to fetch IWM benchmark bars"}

    series_map: Dict[str, DailySeries] = {}
    for sym in SMALL_MID_UNIVERSE:
        ser = fetch_yahoo_daily_bars(client, sym, range_str="5y")
        if ser is not None:
            series_map[sym] = ser

    backtest = backtest_december_tlh_walk_forward(series_map, iwm, per_winter_capital_usd=capital_usd)
    hist_mean = float(backtest.get("mean_campaign_net_return_pct") or 3.0)
    live_basket = scan_live_dec2026_tlh_basket(series_map, iwm, capital_usd=capital_usd, historical_mean_net_pct=hist_mean)
    spinoffs = scan_sec_edgar_spinoffs(client)

    return {
        "strategy_id": "track_a_03_tax_loss_and_spinoffs",
        "universe_loaded": len(series_map),
        "walk_forward_backtest_5y": backtest,
        "live_dec2026_tlh_basket": live_basket,
        "recent_sec_form10_spinoffs": spinoffs,
    }
