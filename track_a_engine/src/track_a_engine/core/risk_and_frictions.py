# -*- coding: utf-8 -*-
"""Exact Execution Frictions, LVR Convexity, √Q Market Impact, Quarter-Kelly Sizing & Deflated Sharpe Math."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np

EULER_GAMMA = 0.5772156649015329


def norm_cdf(x: float) -> float:
    """Standard normal cumulative distribution Φ(x) via math.erf."""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p: float) -> float:
    """Acklam's high-precision rational inverse normal Φ⁻¹(p), accurate to ~1e-9."""
    q = min(0.999999999, max(1e-9, float(p)))
    a = (-39.69683028665376, 220.9460984245205, -275.9285104469687, 138.3577518672690, -30.66479806614716, 2.506628277459239)
    b = (-54.47609879822406, 161.5858368580409, -155.6989798598866, 66.80131188771972, -13.28068155288572)
    c = (-0.007784894002430293, -0.3223964580411365, -2.400758277161838, -2.549732539343734, 4.374664141464968, 2.938163982698783)
    d = (0.007784695709041462, 0.3224671290700398, 2.445134137142996, 3.754408661907416)
    if q < 0.02425:
        r = math.sqrt(-2.0 * math.log(q))
        return (((((c[0] * r + c[1]) * r + c[2]) * r + c[3]) * r + c[4]) * r + c[5]) / (
            (((d[0] * r + d[1]) * r + d[2]) * r + d[3]) * r + 1.0
        )
    if q <= 0.97575:
        r = q - 0.5
        s = r * r
        return (((((a[0] * s + a[1]) * s + a[2]) * s + a[3]) * s + a[4]) * s + a[5]) * r / (
            ((((b[0] * s + b[1]) * s + b[2]) * s + b[3]) * s + b[4]) * s + 1.0
        )
    r = math.sqrt(-2.0 * math.log(1.0 - q))
    return -(((((c[0] * r + c[1]) * r + c[2]) * r + c[3]) * r + c[4]) * r + c[5]) / (
        (((d[0] * r + d[1]) * r + d[2]) * r + d[3]) * r + 1.0
    )


def kalshi_taker_fee_per_contract(price_dollars: float, contracts: int = 1, coeff: float = 0.07) -> float:
    """Official Kalshi quadratic fee schedule: ceil(0.07 * C * P * (1 - P) * 100) cents / C."""
    p = min(0.999, max(0.001, float(price_dollars)))
    c = max(1, int(contracts))
    total_cents = math.ceil(coeff * c * p * (1.0 - p) * 100.0 - 1e-12)
    return (total_cents / 100.0) / c


def sqrt_market_impact_bps(
    order_usd: float,
    adv_usd: float,
    daily_vol: float,
    y_const: float = 0.65,
) -> float:
    """Universal square-root metaorder impact law (Eq #07): ΔP/P ≈ Y * σ_daily * √(Q / V_daily) in bps."""
    if order_usd <= 0 or adv_usd <= 0 or daily_vol <= 0:
        return 0.0
    pov = order_usd / adv_usd
    return float(y_const * daily_vol * math.sqrt(pov) * 10_000.0)


def capacity_ceiling_usd(gross_alpha_bps: float, spread_bps: float, adv_usd: float, daily_vol: float, y_const: float = 0.65) -> float:
    """Maximum capital per name C* where marginal round-trip √Q impact equals net alpha after spread."""
    net_before_impact = (gross_alpha_bps - spread_bps) / 10_000.0
    if net_before_impact <= 0 or daily_vol <= 0 or adv_usd <= 0:
        return 0.0
    # Round-trip impact fraction ~ 2 * Y * σ_d * √(C / ADV); max dollar profit C* solves d/dC [C * net - 2 Y σ_d C^(3/2)/√ADV] = 0
    k_rt = 2.0 * y_const * daily_vol
    return float(adv_usd * ((2.0 * net_before_impact) / (3.0 * k_rt)) ** 2)


def clmm_concentration_multiplier(width_pct: float) -> float:
    """Uniswap v3/v4 concentrated liquidity multiplier c_tick = 1 / (1 - (P_a / P_b)^(1/4)) for symmetric ±width_pct."""
    w = max(0.01, min(0.95, float(width_pct)))
    pa_over_pb = (1.0 - w) / (1.0 + w)
    denom = max(1e-4, 1.0 - (pa_over_pb ** 0.25))
    return 1.0 / denom


@dataclass
class AmmCarryMetrics:
    gross_carry_apr: float
    lvr_bleed_apr: float
    rebalance_drag_apr: float
    net_apr: float
    concentration: float


def compute_delta_hedged_amm_apr(
    pool_fee_apr_pct: float,
    perp_funding_apr_pct: float,
    annual_vol: float,
    range_half_width_pct: float = 0.15,
    lp_capital_share: float = 0.72,
    perp_taker_bps: float = 3.5,
    hook_lvr_shield: float = 0.0,
) -> AmmCarryMetrics:
    """Computes net market-neutral APR of LP + Short-Perp hedge (split 72% pool / 28% margin collateral)."""
    c_tick = clmm_concentration_multiplier(range_half_width_pct)
    # Instantaneous LVR rate = (1/8) * σ² * c_tick on LP capital (Eq #10)
    raw_lvr_rate = (1.0 / 8.0) * (annual_vol ** 2) * c_tick * (1.0 - hook_lvr_shield)
    lvr_apr_on_total = lp_capital_share * raw_lvr_rate * 100.0

    # Leland / Whalley-Wilmott no-trade band rebalance drag scales as ~(fee * σ² * Γ²)^(1/3)
    fee_frac = perp_taker_bps / 10_000.0
    rebal_apr_on_total = lp_capital_share * ((fee_frac * (annual_vol ** 2) * (c_tick ** 1.25)) ** (1.0 / 3.0)) * 18.0

    # At midpoint of symmetric range, ~50% of LP value is in risky token X ⇒ short perp notional ≈ 0.50 * lp_capital_share
    hedged_notional_share = 0.50 * lp_capital_share
    gross_apr = (lp_capital_share * pool_fee_apr_pct) + (hedged_notional_share * perp_funding_apr_pct)
    net_apr = gross_apr - lvr_apr_on_total - rebal_apr_on_total
    return AmmCarryMetrics(
        gross_carry_apr=round(gross_apr, 2),
        lvr_bleed_apr=round(lvr_apr_on_total, 2),
        rebalance_drag_apr=round(rebal_apr_on_total, 2),
        net_apr=round(net_apr, 2),
        concentration=round(c_tick, 2),
    )


def fractional_kelly_continuous(
    expected_excess_return: float,
    annual_vol: float,
    fraction: float = 0.25,
    max_cap: float = 0.15,
) -> float:
    """Quarter-Kelly continuous portfolio weight f = 0.25 * (μ - r) / σ², capped at max_cap."""
    if expected_excess_return <= 0 or annual_vol <= 0:
        return 0.0
    raw = fraction * (expected_excess_return / (annual_vol ** 2))
    return float(min(max_cap, max(0.0, raw)))


def fractional_kelly_binary(
    true_prob: float,
    net_cost_dollars: float,
    fraction: float = 0.25,
    max_cap: float = 0.05,
) -> float:
    """Quarter-Kelly bet size on a $1 binary contract costing c < p_true: f* = (p_true - c) / (1 - c)."""
    p = min(0.999, max(0.001, float(true_prob)))
    c = min(0.995, max(0.005, float(net_cost_dollars)))
    if p <= c:
        return 0.0
    raw = fraction * ((p - c) / (1.0 - c))
    return float(min(max_cap, max(0.0, raw)))


def deflated_sharpe_ratio(
    returns: Sequence[float],
    n_trials: int = 1,
    periods_per_year: float = 252.0,
) -> dict:
    """Bailey & López de Prado (2014) Deflated Sharpe Ratio accounting for N trials, skew & kurtosis."""
    arr = np.asarray(returns, dtype=float)
    t_obs = arr.size
    if t_obs < 8 or float(np.std(arr, ddof=1)) == 0.0:
        return {"sr_annual": 0.0, "sr0_annual": 0.0, "dsr_prob": 0.0, "skew": 0.0, "kurtosis": 3.0}

    mean_r = float(np.mean(arr))
    std_r = float(np.std(arr, ddof=1))
    sr_per_period = mean_r / std_r
    sr_annual = sr_per_period * math.sqrt(periods_per_year)

    z = (arr - mean_r) / std_r
    skew = float(np.mean(z ** 3))
    kurt = float(np.mean(z ** 4))

    n_eff = max(1, int(n_trials))
    if n_eff == 1:
        sr0_per_period = 0.0
    else:
        max_z = (1.0 - EULER_GAMMA) * norm_ppf(1.0 - 1.0 / n_eff) + EULER_GAMMA * norm_ppf(1.0 - 1.0 / (n_eff * math.e))
        sr0_per_period = max_z / math.sqrt(t_obs)

    denom_sq = max(0.05, 1.0 - skew * sr_per_period + ((kurt - 1.0) / 4.0) * (sr_per_period ** 2))
    z_dsr = ((sr_per_period - sr0_per_period) * math.sqrt(t_obs - 1.0)) / math.sqrt(denom_sq)
    dsr = norm_cdf(z_dsr)
    return {
        "sr_annual": round(sr_annual, 3),
        "sr0_annual": round(sr0_per_period * math.sqrt(periods_per_year), 3),
        "dsr_prob": round(dsr, 4),
        "skew": round(skew, 3),
        "kurtosis": round(kurt, 3),
    }
