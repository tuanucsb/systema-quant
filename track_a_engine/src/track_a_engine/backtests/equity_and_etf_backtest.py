# -*- coding: utf-8 -*-
"""
10-to-15-Year Empirical US Equity & ETF Structural Strategy Backtesters (Strict 1-Bar Execution Lag, Real Frictions & DSR):
  - S3: 10-Winter Turn-of-Year Tax-Loss Harvesting (`2016->2026`, ~130 cross-sector small/mid-caps, hedged vs `IWM` + `BIL` T-bills rest of year)
  - S4: 5-Year SEC Item 101 Customer-Supplier Lead-Lag (`2021->2026`, comparing Long/Short vs Retail-Friendly Long-Only + Sector ETF Hedge)
  - S5a: Cash-Flow-Driven Turn-of-Month (`TOM`) 401(k)/Payroll Equity Inflow (`SPY` `T-4 -> T+3`, `BIL` T-bills `T+4 -> T-5`, `2011->2026` & `2021->2026`)
  - S5b: Treasury Month-End Index Duration Extension (`TLT` `T-5 -> Month-End`, `BIL` rest of month, `2011->2026` & `2021->2026`)
  - S6: Term-Structure-Gated Volatility Risk Premium (`PUTW` gated by 1d-lagged `^VIX / ^VIX3M < 0.92`, `BIL` shelter, `2016->2026`)
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from track_a_engine.core.http_bitemporal import BitemporalHttpClient
from track_a_engine.core.risk_and_frictions import deflated_sharpe_ratio, sqrt_market_impact_bps
from track_a_engine.scanners.supply_chain_leadlag import (
    SUPPLY_CHAIN_LINKS,
    _align_three,
    _compute_rolling_leadlag_features,
)
from track_a_engine.scanners.tax_loss_and_spinoffs import (
    SMALL_MID_UNIVERSE,
    DailySeries,
    _compute_beta_and_vol,
    _idx_on_or_after,
    _idx_on_or_before,
    fetch_yahoo_daily_bars,
)

# Expanded ~130-ticker cross-sector small/mid-cap universe with 10+ year histories across 8 GICS sectors
EXPANDED_DECADE_UNIVERSE: Tuple[str, ...] = tuple(
    dict.fromkeys(
        list(SMALL_MID_UNIVERSE)
        + [
            # Additional Semis / Tech / Hardware
            "ONTO", "MKSI", "NOVT", "SANM", "JBL", "FN", "OSIS", "POWI", "VSH", "BELFB", "KLIC",
            # Additional Industrials / Materials / Building
            "DY", "PRIM", "EME", "MTZ", "UFPI", "SSD", "TREX", "APOG", "KWR", "CMP", "SXT", "KALU", "CRS",
            # Additional Consumer / Retail / Leisure
            "ANF", "AEO", "URBN", "GIII", "WWW", "CAL", "HIBB", "EAT", "TXRH", "BJRI", "DIN", "THO", "WGO", "BC",
            # Additional Healthcare / Biotech / Services
            "MEDP", "EXEL", "HALO", "NBIX", "ACAD", "PTCT", "IRON", "OPCH", "ENSG", "NHC", "PINC", "OMCL",
            # Additional Energy / Tankers / Mining
            "PDCE", "CNX", "RRC", "AR", "CHRD", "RIG", "HP", "PTEN", "HL", "CDE", "ARCH",
            # Additional Regional Financials / Specialty
            "EWBC", "ZION", "CMA", "FHN", "SNV", "OZK", "CADE", "SF", "PIPR", "EVR",
        ]
    )
)


def _curve_metrics(daily_rets: Sequence[float], rf_rets: Optional[Sequence[float]] = None, n_trials: int = 20) -> Dict[str, Any]:
    if len(daily_rets) == 0:
        return {}
    arr_r = np.asarray(daily_rets, dtype=float)
    eq = np.cumprod(1.0 + arr_r)
    peaks = np.maximum.accumulate(eq)
    max_dd = float(np.min(eq / peaks - 1.0))
    n_days = arr_r.size
    cagr = float(eq[-1] ** (252.0 / max(1, n_days)) - 1.0)
    ann_vol = float(np.std(arr_r, ddof=1) * math.sqrt(252.0))
    if rf_rets is not None and len(rf_rets) == n_days:
        ex_r = arr_r - np.asarray(rf_rets, dtype=float)
    else:
        ex_r = arr_r
    dsr = deflated_sharpe_ratio(ex_r, n_trials=n_trials, periods_per_year=252.0)
    return {
        "trading_days": int(n_days),
        "net_cagr_pct": round(cagr * 100.0, 2),
        "annual_vol_pct": round(ann_vol * 100.0, 2),
        "max_drawdown_pct": round(max_dd * 100.0, 2),
        "sharpe_annual": dsr["sr_annual"],
        "dsr_prob": dsr["dsr_prob"],
    }


def backtest_s3_decade_tlh(
    client: BitemporalHttpClient,
    capital_usd: float = 50_000.0,
) -> Dict[str, Any]:
    """Run 10-Winter (`2016->2026`) Turn-of-Year Tax-Loss Harvesting Backtest + T-Bill Cash Parking."""
    iwm = fetch_yahoo_daily_bars(client, "IWM", range_str="11y")
    bil = fetch_yahoo_daily_bars(client, "BIL", range_str="11y")
    if iwm is None or bil is None:
        return {"error": "Missing IWM or BIL 11y series"}

    smap: Dict[str, DailySeries] = {}
    for sym in EXPANDED_DECADE_UNIVERSE:
        ser = fetch_yahoo_daily_bars(client, sym, range_str="11y")
        if ser is not None:
            smap[sym] = ser

    winters = list(range(2016, 2026))
    naive_campaigns = []
    struct_campaigns = []

    # Build a continuous 10-year daily equity curve: BIL T-bills outside Dec 27->Jan 09, 100% Beta-Neutral TLH inside window
    bil_idx_map = {d: i for i, d in enumerate(bil.dates)}
    active_override_ret: Dict[str, float] = {}

    for yr in winters:
        # 1) Naive Dec 15 -> Jan 12
        n_sig = _idx_on_or_before(iwm.dates, f"{yr}-12-12")
        n_ent = _idx_on_or_after(iwm.dates, f"{yr}-12-15")
        n_ext = _idx_on_or_after(iwm.dates, f"{yr + 1}-01-12")
        if None not in (n_sig, n_ent, n_ext) and n_ext > n_ent:
            ed_n, xd_n = iwm.dates[n_ent], iwm.dates[n_ext]
            npicks = []
            for sym, ser in smap.items():
                ji = _idx_on_or_after(ser.dates, f"{yr}-01-02")
                si = _idx_on_or_before(ser.dates, f"{yr}-12-12")
                ei = _idx_on_or_after(ser.dates, ed_n)
                xi = _idx_on_or_after(ser.dates, xd_n)
                if None in (ji, si, ei, xi) or ser.dates[ji][:4] != str(yr) or si - ji < 160:
                    continue
                if ser.dates[ei] != ed_n or ser.dates[xi] != xd_n:
                    continue
                ytd = float(ser.adj_close[si] / ser.adj_close[ji] - 1.0)
                adv = float(np.mean(ser.raw_close[si - 19 : si + 1] * ser.volume[si - 19 : si + 1]))
                if ser.raw_close[si] >= 5.0 and adv >= 4_000_000.0 and (-0.82 <= ytd <= -0.25):
                    b, _ = _compute_beta_and_vol(ser.adj_close[max(0, si - 60) : si + 1], iwm.adj_close[max(0, n_sig - 60) : n_sig + 1])
                    npicks.append((ytd, float(ser.adj_close[xi] / ser.adj_close[ei] - 1.0), b))
            npicks.sort(key=lambda x: x[0])
            if len(npicks[:10]) >= 3:
                top_n = npicks[:10]
                ri_n = float(iwm.adj_close[n_ext] / iwm.adj_close[n_ent] - 1.0)
                naive_campaigns.append(round((sum(r - b * ri_n for _, r, b in top_n) / len(top_n) - 0.0020) * 100.0, 2))

        # 2) Structural Dec 27 -> Jan 09 (Unexhausted Dec MTD < IWM)
        id1 = _idx_on_or_after(iwm.dates, f"{yr}-12-01")
        isig = _idx_on_or_before(iwm.dates, f"{yr}-12-26")
        ient = _idx_on_or_after(iwm.dates, f"{yr}-12-27")
        iext = _idx_on_or_after(iwm.dates, f"{yr + 1}-01-09")
        if None in (id1, isig, ient, iext) or iext <= ient:
            continue

        d1_d, ent_d, ext_d = iwm.dates[id1], iwm.dates[ient], iwm.dates[iext]
        iwm_dec = float(iwm.adj_close[isig] / iwm.adj_close[id1] - 1.0)

        elig = []
        for sym, ser in smap.items():
            ji = _idx_on_or_after(ser.dates, f"{yr}-01-02")
            di = _idx_on_or_after(ser.dates, d1_d)
            si = _idx_on_or_before(ser.dates, f"{yr}-12-26")
            ei = _idx_on_or_after(ser.dates, ent_d)
            xi = _idx_on_or_after(ser.dates, ext_d)
            if None in (ji, di, si, ei, xi) or ser.dates[ji][:4] != str(yr) or si - ji < 160:
                continue
            if ser.dates[ei] != ent_d or ser.dates[xi] != ext_d:
                continue
            raw_px = float(ser.raw_close[si])
            adv = float(np.mean(ser.raw_close[si - 19 : si + 1] * ser.volume[si - 19 : si + 1]))
            ytd = float(ser.adj_close[si] / ser.adj_close[ji] - 1.0)
            dec_ex = float(ser.adj_close[si] / ser.adj_close[di] - 1.0) - iwm_dec
            if raw_px < 5.0 or adv < 4_000_000.0 or not (-0.82 <= ytd <= -0.25) or dec_ex >= 0.0:
                continue
            b, dvol = _compute_beta_and_vol(ser.adj_close[max(0, si - 60) : si + 1], iwm.adj_close[max(0, isig - 60) : isig + 1])
            elig.append((ytd, sym, ser, ei, xi, adv, b, dvol))

        elig.sort(key=lambda x: x[0])
        picked = elig[:10]
        if len(picked) < 3:
            continue

        pos_usd = capital_usd / len(picked)
        n_steps = iext - ient
        daily_vec = np.zeros(n_steps, dtype=float)
        frics = []
        long_rets = []
        betas = []

        for ytd, sym, ser, ei, xi, adv, b, dvol in picked:
            long_rets.append(float(ser.adj_close[xi] / ser.adj_close[ei] - 1.0))
            betas.append(b)
            imp = sqrt_market_impact_bps(pos_usd, adv, dvol)
            frics.append((12.0 + 2.0 * imp + 2.0) / 10_000.0)
            s_idx = {ser.dates[k]: k for k in range(max(0, ei - 1), min(len(ser.dates), xi + 2))}
            for st in range(n_steps):
                d0, d1 = iwm.dates[ient + st], iwm.dates[ient + st + 1]
                k0, k1 = s_idx.get(d0), s_idx.get(d1)
                ri_d = float(iwm.adj_close[ient + st + 1] / iwm.adj_close[ient + st] - 1.0)
                if k0 is not None and k1 is not None:
                    rs_d = float(ser.adj_close[k1] / ser.adj_close[k0] - 1.0)
                    daily_vec[st] += (rs_d - b * ri_d) / len(picked)

        avg_f = float(np.mean(frics))
        daily_vec[0] -= 0.5 * avg_f
        daily_vec[-1] -= 0.5 * avg_f
        for st in range(n_steps):
            active_override_ret[iwm.dates[ient + st + 1]] = float(daily_vec[st])

        ri_tot = float(iwm.adj_close[iext] / iwm.adj_close[ient] - 1.0)
        net_c = (float(np.mean(long_rets)) - float(np.mean(betas)) * ri_tot) - avg_f
        struct_campaigns.append(
            {
                "winter": f"{yr}->{yr + 1}",
                "entry": ent_d,
                "exit": ext_d,
                "count": len(picked),
                "tickers_sample": [x[1] for x in picked[:5]],
                "net_hedged_pct": round(net_c * 100.0, 2),
            }
        )

    # Full-year T-bill + 8-day TLH sleeve daily return series (2016-01-04 -> latest)
    start_bi = _idx_on_or_after(bil.dates, "2016-01-04") or 1
    combined_rets: List[float] = []
    bil_bench_rets: List[float] = []
    for k in range(max(1, start_bi), len(bil.dates)):
        d = bil.dates[k]
        rb = float(bil.adj_close[k] / bil.adj_close[k - 1] - 1.0)
        bil_bench_rets.append(rb)
        if d in active_override_ret:
            combined_rets.append(active_override_ret[d] + rb)
        else:
            combined_rets.append(rb)

    c_rets = [c["net_hedged_pct"] for c in struct_campaigns]
    wins = sum(1 for r in c_rets if r > 0)
    return {
        "universe_size": len(smap),
        "winters_tested": len(struct_campaigns),
        "naive_dec15_10w_mean_pct": round(float(np.mean(naive_campaigns)), 2) if naive_campaigns else 0.0,
        "struct_dec27_win_rate_pct": round(wins / max(1, len(c_rets)) * 100.0, 1),
        "struct_dec27_mean_8d_net_pct": round(float(np.mean(c_rets)), 2) if c_rets else 0.0,
        "worst_winter_pct": round(min(c_rets), 2) if c_rets else 0.0,
        "best_winter_pct": round(max(c_rets), 2) if c_rets else 0.0,
        "campaigns": struct_campaigns,
        "full_year_tbill_plus_tlh_sleeve": _curve_metrics(combined_rets, rf_rets=bil_bench_rets, n_trials=20),
    }


def backtest_s4_supply_chain_variants(client: BitemporalHttpClient) -> Dict[str, Any]:
    """Compare 5-Year (`2021->2026`) Customer-Supplier Lead-Lag: Long/Short vs Retail-Friendly Long-Only + Sector ETF Short."""
    needed = set()
    for c, s, e, _, _ in SUPPLY_CHAIN_LINKS:
        needed.update((c, s, e))
    bars = {sym: fetch_yahoo_daily_bars(client, sym, range_str="5y") for sym in sorted(needed)}
    bars = {k: v for k, v in bars.items() if v is not None}

    ls_rets: List[float] = []
    long_only_rets: List[float] = []

    for cust, sup, etf, _, _ in SUPPLY_CHAIN_LINKS:
        if cust not in bars or sup not in bars or etf not in bars:
            continue
        dates, ca, sa, ea, _, _ = _align_three(bars[cust], bars[sup], bars[etf])
        n = len(dates)
        if n < 260:
            continue
        t = 140
        while t + 11 < n:
            _, zc, _, zs, beta_s = _compute_rolling_leadlag_features(ca, sa, ea, t)
            if abs(zc) >= 1.35 and (zc * zs) < 0.40 * (zc ** 2):
                # Strict t+1 execution delay -> t+11 exit
                r_sup = float(sa[t + 11] / sa[t + 1] - 1.0)
                r_etf = float(ea[t + 11] / ea[t + 1] - 1.0)
                if zc > 0:
                    net_long = (r_sup - beta_s * r_etf) - 0.0018
                    ls_rets.append(net_long)
                    long_only_rets.append(net_long)
                else:
                    net_short = -(r_sup - beta_s * r_etf) - 0.0026  # includes small-cap short borrow drag
                    ls_rets.append(net_short)
            t += 10

    def _ev_stats(rlist: List[float]) -> Dict[str, Any]:
        if not rlist:
            return {}
        dsr = deflated_sharpe_ratio(rlist, n_trials=20, periods_per_year=25.2)
        return {
            "trades": len(rlist),
            "win_rate_pct": round(sum(1 for x in rlist if x > 0) / len(rlist) * 100.0, 1),
            "mean_10d_net_bps": round(float(np.mean(rlist)) * 10_000.0, 1),
            "median_10d_net_bps": round(float(np.median(rlist)) * 10_000.0, 1),
            "worst_trade_pct": round(min(rlist) * 100.0, 2),
            "event_sharpe": dsr["sr_annual"],
            "dsr_prob": dsr["dsr_prob"],
        }

    return {
        "long_short_5y": _ev_stats(ls_rets),
        "retail_long_only_etf_hedged_5y": _ev_stats(long_only_rets),
    }


def backtest_s5_calendar_mandate_flows(client: BitemporalHttpClient) -> Dict[str, Any]:
    """
    15-Year (`2011->2026`) + Recent Post-COVID (`2021->2026`) Institutional Calendar Flow Backtests:
      - S5a: Turn-of-Month (`TOM`) Payroll/401(k) Equity Inflow (`SPY` `T-4 -> T+3`, `BIL` T-bills rest of month, 2 bps/mo switch cost)
      - S5b: Bond-Index Month-End Duration Extension (`TLT` `T-5 -> Month-End`, `BIL` rest of month, 2 bps/mo switch cost)
      - Benchmarks: `SPY` Buy-and-Hold and `BIL` T-Bills
    """
    spy = fetch_yahoo_daily_bars(client, "SPY", range_str="15y")
    tlt = fetch_yahoo_daily_bars(client, "TLT", range_str="15y")
    bil = fetch_yahoo_daily_bars(client, "BIL", range_str="15y")
    if spy is None or tlt is None or bil is None:
        return {"error": "Missing SPY/TLT/BIL 15y series"}

    # Align common trading dates
    t_map = {d: i for i, d in enumerate(tlt.dates)}
    b_map = {d: i for i, d in enumerate(bil.dates)}
    dates: List[str] = []
    sa, ta, ba = [], [], []
    for i, d in enumerate(spy.dates):
        if d in t_map and d in b_map:
            dates.append(d)
            sa.append(spy.adj_close[i])
            ta.append(tlt.adj_close[t_map[d]])
            ba.append(bil.adj_close[b_map[d]])

    s_arr = np.asarray(sa, dtype=float)
    t_arr = np.asarray(ta, dtype=float)
    b_arr = np.asarray(ba, dtype=float)

    # Group trading day indices by YYYY-MM month — NOTE: within any month M, knowing whether today is T+1..T+3 (start of month)
    # or T-4..T-1 (last 4 NYSE trading days of calendar month, since NYSE holiday calendar is 100% deterministic ex-ante!) has ZERO lookahead!
    by_month: Dict[str, List[int]] = {}
    for idx, d in enumerate(dates):
        by_month.setdefault(d[:7], []).append(idx)

    tom_hold = np.zeros(len(dates), dtype=bool)
    tlt_hold = np.zeros(len(dates), dtype=bool)
    for ym, idxs in by_month.items():
        m_len = len(idxs)
        for pos, g_idx in enumerate(idxs):
            # TOM: last 4 trading days of month (entering at close of T-5 -> earning returns on last 4 days) + first 3 days of month
            if pos <= 2 or pos >= m_len - 4:
                tom_hold[g_idx] = True
            # TLT Month-End: last 5 trading days of month
            if pos >= m_len - 5:
                tlt_hold[g_idx] = True

    r_spy = np.diff(s_arr) / s_arr[:-1]
    r_tlt = np.diff(t_arr) / t_arr[:-1]
    r_bil = np.diff(b_arr) / b_arr[:-1]

    # Return on day k (from k-1 close to k close) uses position held FOR day k (`tom_hold[k]`)
    r_tom = np.where(tom_hold[1:], r_spy, r_bil).copy()
    r_tlt_me = np.where(tlt_hold[1:], r_tlt, r_bil).copy()

    # Deduct 1 bp one-way (2 bps round-trip) every time allocation switches!
    tom_switches = np.abs(np.diff(tom_hold.astype(float)))
    tlt_switches = np.abs(np.diff(tlt_hold.astype(float)))
    r_tom -= tom_switches * 0.0001
    r_tlt_me -= tlt_switches * 0.0001

    ret_dates = dates[1:]
    idx_2021 = next((i for i, d in enumerate(ret_dates) if d >= "2021-01-01"), 0)

    return {
        "full_15y_2011_2026": {
            "s5a_tom_spy_plus_tbills": _curve_metrics(r_tom, rf_rets=r_bil, n_trials=20),
            "s5b_tlt_monthend_plus_tbills": _curve_metrics(r_tlt_me, rf_rets=r_bil, n_trials=20),
            "benchmark_spy_buy_hold": _curve_metrics(r_spy, rf_rets=r_bil, n_trials=1),
            "benchmark_bil_tbills": _curve_metrics(r_bil, n_trials=1),
        },
        "recent_regime_2021_2026": {
            "s5a_tom_spy_plus_tbills": _curve_metrics(r_tom[idx_2021:], rf_rets=r_bil[idx_2021:], n_trials=20),
            "s5b_tlt_monthend_plus_tbills": _curve_metrics(r_tlt_me[idx_2021:], rf_rets=r_bil[idx_2021:], n_trials=20),
            "benchmark_spy_buy_hold": _curve_metrics(r_spy[idx_2021:], rf_rets=r_bil[idx_2021:], n_trials=1),
            "benchmark_bil_tbills": _curve_metrics(r_bil[idx_2021:], n_trials=1),
        },
    }


def backtest_s6_vrp_contango_gate(client: BitemporalHttpClient) -> Dict[str, Any]:
    """
    11-Year (`2015->2026`) `XYLD` Option-Write & 5.5-Year (`2021->2026`) `SVOL` VIX Short-Vol Carry Backtest:
      - Compares Unconditional Short-Vol (`XYLD` & `SVOL`) vs 1-Day-Lagged VIX Term-Structure Contango Gate
        (`^VIX / ^VIX3M < 0.92` & `^VIX < 24` -> VRP ETF, else `BIL` T-Bills, 4 bps round-trip switch cost).
    """
    xyld = fetch_yahoo_daily_bars(client, "XYLD", range_str="11y")
    svol = fetch_yahoo_daily_bars(client, "SVOL", range_str="11y")
    vix = fetch_yahoo_daily_bars(client, "%5EVIX", range_str="11y")
    vix3m = fetch_yahoo_daily_bars(client, "%5EVIX3M", range_str="11y")
    bil = fetch_yahoo_daily_bars(client, "BIL", range_str="11y")
    if None in (xyld, svol, vix, vix3m, bil):
        return {"error": "Missing XYLD/SVOL/^VIX/^VIX3M/BIL series"}

    def _eval_vrp_etf(etf: DailySeries) -> Dict[str, Any]:
        v_map = {d: i for i, d in enumerate(vix.dates)}
        v3_map = {d: i for i, d in enumerate(vix3m.dates)}
        b_map = {d: i for i, d in enumerate(bil.dates)}

        dates: List[str] = []
        pa, va, v3a, ba = [], [], [], []
        for i, d in enumerate(etf.dates):
            if d in v_map and d in v3_map and d in b_map:
                dates.append(d)
                pa.append(etf.adj_close[i])
                va.append(vix.raw_close[v_map[d]])
                v3a.append(vix3m.raw_close[v3_map[d]])
                ba.append(bil.adj_close[b_map[d]])

        p_arr = np.asarray(pa, dtype=float)
        v_arr = np.asarray(va, dtype=float)
        v3_arr = np.asarray(v3a, dtype=float)
        b_arr = np.asarray(ba, dtype=float)

        r_etf = np.diff(p_arr) / p_arr[:-1]
        r_bil = np.diff(b_arr) / b_arr[:-1]

        # Strict 1-bar execution delay: signal observed at day t-1 close -> executed at day t close -> earns return on day t+1
        ratio = v_arr / np.maximum(1.0, v3_arr)
        sig_raw = (ratio < 0.92) & (v_arr < 24.0)
        pos = np.zeros(r_etf.size, dtype=bool)
        pos[0] = bool(sig_raw[0])
        pos[1:] = sig_raw[:-2] if sig_raw.size >= 2 else False

        switches = np.zeros(r_etf.size, dtype=float)
        switches[1:] = np.abs(np.diff(pos.astype(float)))
        r_gated = np.where(pos, r_etf, r_bil) - switches * 0.0002

        return {
            "start_date": dates[0],
            "end_date": dates[-1],
            "pct_time_in_vrp": round(float(np.mean(pos)) * 100.0, 1),
            "unconditional": _curve_metrics(r_etf, rf_rets=r_bil, n_trials=1),
            "contango_gated": _curve_metrics(r_gated, rf_rets=r_bil, n_trials=20),
        }

    return {
        "xyld_11y_option_write": _eval_vrp_etf(xyld),
        "svol_5y_vix_short_carry": _eval_vrp_etf(svol),
    }


def run_all_equity_and_etf_backtests(client: BitemporalHttpClient, capital_usd: float = 50_000.0) -> Dict[str, Any]:
    return {
        "s3_decade_tlh_10w": backtest_s3_decade_tlh(client, capital_usd=capital_usd),
        "s4_supply_chain_5y": backtest_s4_supply_chain_variants(client),
        "s5_calendar_mandate_15y": backtest_s5_calendar_mandate_flows(client),
        "s6_vrp_contango_10y": backtest_s6_vrp_contango_gate(client),
    }
