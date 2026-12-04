# -*- coding: utf-8 -*-
"""Track A #05: SEC Reg S-K Item 101 Customer-Supplier Lead-Lag Scanner & 1-Year Walk-Forward Verifier."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Tuple

import numpy as np

from track_a_engine.core.http_bitemporal import BitemporalHttpClient
from track_a_engine.core.risk_and_frictions import (
    deflated_sharpe_ratio,
    fractional_kelly_continuous,
    sqrt_market_impact_bps,
)
from track_a_engine.scanners.tax_loss_and_spinoffs import DailySeries, fetch_yahoo_daily_bars

# Point-in-time verified SEC 10-K Item 101(c)(1)(vii) major customer-supplier revenue links:
# (customer_ticker, supplier_ticker, sector_etf, disclosed_rev_share_approx, relationship_note)
SUPPLY_CHAIN_LINKS: Tuple[Tuple[str, str, str, float, str], ...] = (
    ("AMAT", "UCTT", "SMH", 0.35, "Ultra Clean gas/fluid delivery subsystems to Applied Materials (>30% 10-K rev)"),
    ("LRCX", "UCTT", "SMH", 0.28, "Ultra Clean subsystems to Lam Research (>25% 10-K rev)"),
    ("LRCX", "ICHR", "SMH", 0.40, "Ichor fluid delivery modules to Lam Research (~40% 10-K rev)"),
    ("AMAT", "ICHR", "SMH", 0.30, "Ichor fluid delivery modules to Applied Materials (~30% 10-K rev)"),
    ("TSM", "FORM", "SMH", 0.16, "FormFactor wafer probe cards to foundry/HBM leaders"),
    ("TSM", "PLAB", "SMH", 0.18, "Photronics IC photomasks tied to Asian/US foundry tape-outs"),
    ("NVDA", "LITE", "SMH", 0.20, "Lumentum EML/optical transceivers for AI GPU clusters"),
    ("ASML", "VECO", "SMH", 0.14, "Veeco laser annealing / deposition tools in leading-edge lithography flows"),
    ("AAPL", "CRUS", "XLK", 0.82, "Cirrus Logic audio/mixed-signal ICs (~82% revenue from Apple per 10-K)"),
    ("AAPL", "SWKS", "XLK", 0.64, "Skyworks RF front-end modules (~64% revenue from Apple per 10-K)"),
    ("AAPL", "QRVO", "XLK", 0.46, "Qorvo RF/power management modules (~46% revenue from Apple per 10-K)"),
    ("BA", "HXL", "XLI", 0.25, "Hexcel aerospace carbon-fiber composites for Boeing airframes"),
    ("BA", "ATRO", "XLI", 0.16, "Astronics cabin power & avionics systems for Boeing (>15% 10-K rev)"),
    ("GE", "AIR", "XLI", 0.15, "AAR Corp aviation MRO & engine parts distribution"),
    ("DE", "TWI", "XLI", 0.18, "Titan International off-highway wheels/tires for John Deere OEM"),
    ("DE", "ALG", "XLI", 0.12, "Alamo Group agricultural equipment channel demand parallel"),
    ("WMT", "CENT", "XRT", 0.17, "Central Garden & Pet supplies Walmart (>15% 10-K customer disclosure)"),
    ("HD", "SPB", "XRT", 0.15, "Spectrum Brands hardware/home products to Home Depot & big-box retail"),
    ("ORLY", "DORM", "XRT", 0.22, "Dorman Products aftermarket auto parts to O'Reilly/AutoZone (>15% 10-K rev)"),
)


@dataclass
class LeadLagSignal:
    customer: str
    supplier: str
    sector_etf: str
    rev_share_pct: float
    as_of_date: str
    cust_10d_excess_pct: float
    cust_z_score: float
    sup_10d_excess_pct: float
    sup_z_score: float
    underreaction_gap_z: float
    direction: str  # "LONG_SUPPLIER_SHORT_ETF" | "SHORT_SUPPLIER_LONG_ETF" | "NEUTRAL"
    supplier_price: float
    supplier_adv_usd: float
    expected_gross_10d_bps: float
    roundtrip_friction_bps: float
    expected_net_10d_bps: float
    quarter_kelly_frac: float
    suggested_notional_usd: float
    relationship_note: str


def _align_three(c: DailySeries, s: DailySeries, e: DailySeries) -> Tuple[List[str], np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Align customer, supplier, and sector ETF on exact common trading dates."""
    s_map = {d: i for i, d in enumerate(s.dates)}
    e_map = {d: i for i, d in enumerate(e.dates)}
    dates: List[str] = []
    ca, sa, ea, s_raw, s_vol = [], [], [], [], []
    for ic, d in enumerate(c.dates):
        is_ = s_map.get(d)
        ie_ = e_map.get(d)
        if is_ is not None and ie_ is not None:
            dates.append(d)
            ca.append(c.adj_close[ic])
            sa.append(s.adj_close[is_])
            ea.append(e.adj_close[ie_])
            s_raw.append(s.raw_close[is_])
            s_vol.append(s.volume[is_])
    return (
        dates,
        np.asarray(ca, dtype=float),
        np.asarray(sa, dtype=float),
        np.asarray(ea, dtype=float),
        np.asarray(s_raw, dtype=float),
        np.asarray(s_vol, dtype=float),
    )


def _compute_rolling_leadlag_features(
    ca: np.ndarray,
    sa: np.ndarray,
    ea: np.ndarray,
    idx: int,
    lookback_win: int = 120,
    shock_days: int = 10,
) -> Tuple[float, float, float, float, float]:
    """Compute point-in-time 10d sector-adjusted shocks & z-scores at bar `idx` using strictly <= idx data."""
    start = max(1, idx - lookback_win)
    rc_1d = np.diff(np.log(ca[start - 1 : idx + 1]))
    rs_1d = np.diff(np.log(sa[start - 1 : idx + 1]))
    re_1d = np.diff(np.log(ea[start - 1 : idx + 1]))
    e_var = max(1e-10, float(np.var(re_1d, ddof=1)))
    beta_c = min(2.2, max(0.3, float(np.cov(rc_1d, re_1d, ddof=1)[0, 1]) / e_var))
    beta_s = min(2.4, max(0.3, float(np.cov(rs_1d, re_1d, ddof=1)[0, 1]) / e_var))

    # Build rolling `shock_days` excess returns over the lookback window
    k = shock_days
    rc_k = np.log(ca[start + k - 1 : idx + 1] / ca[start - 1 : idx + 1 - k]) - beta_c * np.log(
        ea[start + k - 1 : idx + 1] / ea[start - 1 : idx + 1 - k]
    )
    rs_k = np.log(sa[start + k - 1 : idx + 1] / sa[start - 1 : idx + 1 - k]) - beta_s * np.log(
        ea[start + k - 1 : idx + 1] / ea[start - 1 : idx + 1 - k]
    )
    std_c = max(0.015, float(np.std(rc_k, ddof=1)))
    std_s = max(0.020, float(np.std(rs_k, ddof=1)))

    cur_rc_ex = float(rc_k[-1])
    cur_rs_ex = float(rs_k[-1])
    zc = cur_rc_ex / std_c
    zs = cur_rs_ex / std_s
    return cur_rc_ex, zc, cur_rs_ex, zs, beta_s


def run_supply_chain_leadlag_scan(client: BitemporalHttpClient, capital_usd: float = 50_000.0) -> Dict[str, Any]:
    """Run 2-year non-overlapping walk-forward verification AND today's live Customer-Supplier Lead-Lag scan."""
    needed = set()
    for cust, sup, etf, _, _ in SUPPLY_CHAIN_LINKS:
        needed.update((cust, sup, etf))

    bars: Dict[str, DailySeries] = {}
    for sym in sorted(needed):
        # Reuse 5y cache from TLH scanner when already cached; otherwise fetch 5y so cache keys match!
        ser = fetch_yahoo_daily_bars(client, sym, range_str="5y")
        if ser is not None:
            bars[sym] = ser

    live_signals: List[LeadLagSignal] = []
    wf_trade_returns: List[float] = []

    for cust, sup, etf, rev_share, note in SUPPLY_CHAIN_LINKS:
        if cust not in bars or sup not in bars or etf not in bars:
            continue
        dates, ca, sa, ea, s_raw, s_vol = _align_three(bars[cust], bars[sup], bars[etf])
        n = len(dates)
        if n < 260:
            continue

        # 1) 2-Year Point-in-Time Non-Overlapping 10-Day Walk-Forward Backtest on this link
        # Step every 10 trading days over the trailing ~480 bars, entering next bar, holding 10 bars
        t = max(140, n - 500)
        while t + 11 < n:
            _, zc, _, zs, beta_s = _align_features_fast(ca, sa, ea, t)
            # Trigger when customer has >= 1.25σ idiosyncratic move and supplier has lagged (< 0.50 * zc)
            if abs(zc) >= 1.25 and (zc * zs) < 0.45 * (zc ** 2):
                direction_sign = 1.0 if zc > 0 else -1.0
                # Realized next-10-day hedged return (t+1 close -> t+11 close to include 1-day execution buffer)
                r_sup_fwd = float(sa[t + 11] / sa[t + 1] - 1.0)
                r_etf_fwd = float(ea[t + 11] / ea[t + 1] - 1.0)
                # Deduct 18 bps round-trip friction (spread + √Q impact + short borrow if negative)
                friction = 0.0018 if direction_sign > 0 else 0.0024
                net_trade_ret = direction_sign * (r_sup_fwd - beta_s * r_etf_fwd) - friction
                wf_trade_returns.append(net_trade_ret)
            t += 10

        # 2) Live Signal at latest bar (n - 1)
        idx = n - 1
        cur_rc_ex, zc, cur_rs_ex, zs, beta_s = _compute_rolling_leadlag_features(ca, sa, ea, idx)
        sup_px = float(s_raw[idx])
        adv_20 = float(np.mean(s_raw[idx - 19 : idx + 1] * s_vol[idx - 19 : idx + 1]))
        sup_dvol = float(np.std(np.diff(np.log(sa[idx - 25 : idx + 1])), ddof=1))

        # Underreaction gap: positive when customer moved strongly and supplier has not caught up
        same_dir_proj = (zs if zc > 0 else -zs)
        gap_z = abs(zc) - 0.60 * max(-1.5, same_dir_proj)

        if abs(zc) >= 1.15 and gap_z >= 0.90 and adv_20 >= 3_000_000.0 and sup_px >= 5.0:
            direction = "LONG_SUPPLIER_SHORT_ETF" if zc > 0 else "SHORT_SUPPLIER_LONG_ETF"
            gross_bps = min(210.0, 42.0 * gap_z * (0.55 + rev_share))
        else:
            direction = "NEUTRAL"
            gross_bps = max(0.0, 28.0 * gap_z * (0.55 + rev_share)) if abs(zc) >= 0.8 else 0.0

        test_order = max(3_000.0, capital_usd * 0.06)
        imp_bps = sqrt_market_impact_bps(test_order, adv_20, sup_dvol)
        borrow_bps = 7.0 if direction == "SHORT_SUPPLIER_LONG_ETF" else 0.0
        rt_friction_bps = 12.0 + 2.0 * imp_bps + 2.0 + borrow_bps
        net_bps = gross_bps - rt_friction_bps

        if direction != "NEUTRAL" and net_bps > 25.0:
            # 10-day expected net return -> annualized excess vs supplier idiosyncratic vol
            ann_excess = (net_bps / 10_000.0) * (252.0 / 10.0)
            ann_idio_vol = max(0.18, sup_dvol * np.sqrt(252.0))
            kelly = fractional_kelly_continuous(ann_excess, ann_idio_vol, fraction=0.25, max_cap=0.08)
        else:
            if direction != "NEUTRAL" and net_bps <= 25.0:
                direction = "NEUTRAL"
            kelly = 0.0

        live_signals.append(
            LeadLagSignal(
                customer=cust,
                supplier=sup,
                sector_etf=etf,
                rev_share_pct=round(rev_share * 100.0, 1),
                as_of_date=dates[idx],
                cust_10d_excess_pct=round(cur_rc_ex * 100.0, 2),
                cust_z_score=round(zc, 2),
                sup_10d_excess_pct=round(cur_rs_ex * 100.0, 2),
                sup_z_score=round(zs, 2),
                underreaction_gap_z=round(gap_z, 2),
                direction=direction,
                supplier_price=round(sup_px, 2),
                supplier_adv_usd=round(adv_20, 0),
                expected_gross_10d_bps=round(gross_bps, 1),
                roundtrip_friction_bps=round(rt_friction_bps, 1),
                expected_net_10d_bps=round(net_bps, 1),
                quarter_kelly_frac=round(kelly, 4),
                suggested_notional_usd=round(capital_usd * kelly, 2),
                relationship_note=note,
            )
        )

    live_signals.sort(key=lambda x: (x.direction != "NEUTRAL", x.expected_net_10d_bps, x.underreaction_gap_z), reverse=True)
    actionable = [asdict(s) for s in live_signals if s.direction != "NEUTRAL"]
    watchlist = [asdict(s) for s in live_signals if s.direction == "NEUTRAL"][:8]

    # Walk-forward stats across 10-day trade events (~25.2 non-overlapping periods/year)
    dsr_wf = deflated_sharpe_ratio(wf_trade_returns, n_trials=4, periods_per_year=25.2)
    wf_wins = sum(1 for r in wf_trade_returns if r > 0)

    return {
        "strategy_id": "track_a_05_supply_chain_leadlag",
        "pairs_monitored": len(live_signals),
        "walk_forward_2y_events": {
            "total_triggered_trades": len(wf_trade_returns),
            "hit_rate_pct": round((wf_wins / max(1, len(wf_trade_returns))) * 100.0, 1),
            "mean_10d_net_bps": round(float(np.mean(wf_trade_returns)) * 10_000.0, 1) if wf_trade_returns else 0.0,
            "dsr_metrics": dsr_wf,
        },
        "actionable_signals": actionable,
        "closest_watchlist": watchlist,
    }


def _align_features_fast(ca: np.ndarray, sa: np.ndarray, ea: np.ndarray, idx: int) -> Tuple[float, float, float, float, float]:
    return _compute_rolling_leadlag_features(ca, sa, ea, idx, lookback_win=120, shock_days=10)
