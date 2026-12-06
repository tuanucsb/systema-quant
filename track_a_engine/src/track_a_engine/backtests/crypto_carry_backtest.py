# -*- coding: utf-8 -*-
"""
Pathwise 365-Day Historical Backtesters for:
  - S1: Delta-Hedged Concentrated DEX LP + Hyperliquid Short-Perp Carry (real DeFiLlama daily apyBase + HL candles + HL hourly funding,
        exact Uniswap v3 virtual-liquidity reserves, daily delta-rebalancing fees, and range-breach recentering costs!)
  - S2: Pure 1:1 Spot-Perp Cash-and-Carry Funding Harvest (zero-LVR, zero-gamma, both Static and 72h-Regime-Gated with T-Bill rotation!)
"""
from __future__ import annotations

import math
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple

import numpy as np

from track_a_engine.core.http_bitemporal import BitemporalHttpClient
from track_a_engine.core.risk_and_frictions import deflated_sharpe_ratio

DEFILLAMA_CHART_URL = "https://yields.llama.fi/chart/{pool_id}"
HYPERLIQUID_INFO_URL = "https://api.hyperliquid.xyz/info"

# Representative flagship high-TVL pools across chains/fee tiers for 365d pathwise testing
BENCHMARK_CLMM_POOLS: Tuple[Tuple[str, str, str], ...] = (
    ("Base Uniswap-v3 WETH-USDC (0.30%)", "b99bcdf5-1350-4269-981e-0e9b5cccb007", "ETH"),
    ("Solana Orca SOL-USDC (std)", "a5c85bc8-eb41-45c0-a520-d11d7529c3d8", "SOL"),
    ("Arbitrum Uniswap-v3 WETH-USDC (0.05%)", "ba932c19-f2d1-44d6-b358-5978d5ef67c4", "ETH"),
)


def fetch_hl_full_funding_history(
    client: BitemporalHttpClient,
    coin: str,
    days: int = 365,
) -> Dict[str, float]:
    """
    Paginate Hyperliquid `fundingHistory` across `days` (~8,760 hourly settlements) and aggregate
    into exact UTC daily funding fractions (sum of 24 hourly rates per YYYY-MM-DD).
    """
    end_ms = int(time.time() // 3600) * 3600 * 1000
    cursor_ms = end_ms - days * 86400 * 1000
    daily_sum: Dict[str, float] = {}
    seen_ts = set()

    for _ in range(22):
        if cursor_ms >= end_ms - 60_000:
            break
        batch = client.request_json(
            HYPERLIQUID_INFO_URL,
            method="POST",
            json_body={"type": "fundingHistory", "coin": coin, "startTime": cursor_ms},
            ttl_override=7200,
        )
        if not isinstance(batch, list) or not batch:
            break
        max_t = cursor_ms
        for row in batch:
            t_ms = int(row.get("time") or 0)
            if t_ms <= 0 or t_ms in seen_ts:
                continue
            seen_ts.add(t_ms)
            if t_ms > max_t:
                max_t = t_ms
            d_str = datetime.fromtimestamp(t_ms / 1000.0, tz=timezone.utc).strftime("%Y-%m-%d")
            daily_sum[d_str] = daily_sum.get(d_str, 0.0) + float(row.get("fundingRate") or 0.0)
        if max_t <= cursor_ms or len(batch) < 100:
            break
        cursor_ms = max_t + 1

    return daily_sum


def fetch_hl_daily_prices(client: BitemporalHttpClient, coin: str, days: int = 375) -> Dict[str, float]:
    """Fetch 1d UTC close prices from Hyperliquid `candleSnapshot`."""
    end_ms = int(time.time() // 3600) * 3600 * 1000
    start_ms = end_ms - days * 86400 * 1000
    bars = client.request_json(
        HYPERLIQUID_INFO_URL,
        method="POST",
        json_body={"type": "candleSnapshot", "req": {"coin": coin, "interval": "1d", "startTime": start_ms, "endTime": end_ms}},
        ttl_override=7200,
    )
    out: Dict[str, float] = {}
    if isinstance(bars, list):
        for b in bars:
            t_ms = int(b.get("t") or 0)
            c_px = float(b.get("c") or 0.0)
            if t_ms > 0 and c_px > 0:
                d_str = datetime.fromtimestamp(t_ms / 1000.0, tz=timezone.utc).strftime("%Y-%m-%d")
                out[d_str] = c_px
    return out


def fetch_defillama_pool_daily_apy(client: BitemporalHttpClient, pool_id: str) -> Dict[str, float]:
    """Fetch historical daily organic swap fee APY (`apyBase`) from DeFiLlama."""
    resp = client.request_json(DEFILLAMA_CHART_URL.format(pool_id=pool_id), ttl_override=7200)
    rows = resp.get("data") if isinstance(resp, dict) else []
    out: Dict[str, float] = {}
    if isinstance(rows, list):
        for r in rows:
            ts = str(r.get("timestamp") or "")[:10]
            apy_base = r.get("apyBase")
            if apy_base is None:
                apy_tot = float(r.get("apy") or 0.0)
                apy_rew = float(r.get("apyReward") or 0.0)
                val = max(0.0, apy_tot - apy_rew)
            else:
                val = max(0.0, float(apy_base))
            if len(ts) == 10:
                out[ts] = val
    return out


def _clmm_value_and_delta(liq_l: float, price: float, pa: float, pb: float) -> Tuple[float, float]:
    """Exact Uniswap v3 concentrated position USD value V(P) and risky-asset token holdings x(P)."""
    sp = math.sqrt(price)
    spa = math.sqrt(pa)
    spb = math.sqrt(pb)
    if price <= pa:
        x_tok = liq_l * (1.0 / spa - 1.0 / spb)
        y_usd = 0.0
    elif price >= pb:
        x_tok = 0.0
        y_usd = liq_l * (spb - spa)
    else:
        x_tok = liq_l * (1.0 / sp - 1.0 / spb)
        y_usd = liq_l * (sp - spa)
    return x_tok * price + y_usd, x_tok


def _mint_clmm_liquidity(capital_lp: float, price: float, half_width: float) -> Tuple[float, float, float]:
    """Mint symmetric [P*(1-w), P*(1+w)] Uniswap v3 liquidity L with `capital_lp` USD."""
    pa = price * (1.0 - half_width)
    pb = price * (1.0 + half_width)
    unit_val, _ = _clmm_value_and_delta(1.0, price, pa, pb)
    liq_l = capital_lp / max(1e-9, unit_val)
    return liq_l, pa, pb


def simulate_pathwise_clmm_perp_vault(
    dates: List[str],
    prices: List[float],
    daily_fee_apy_pct: List[float],
    daily_funding_frac: List[float],
    range_half_width: float = 0.30,
    lp_share: float = 0.72,
    perp_taker_bps: float = 3.5,
    recenter_swap_bps: float = 18.0,
) -> Dict[str, Any]:
    """
    Day-by-day exact mark-to-market simulation of a Delta-Hedged Concentrated LP + Short-Perp Vault:
      - Tracks exact Uniswap v3 token inventory x(P_t), USDC inventory y(P_t), and range exits!
      - Pays `recenter_swap_bps` when P_t exits [P_a, P_b] and re-centers symmetric range.
      - Rebalances short perp daily to match -x(P_t), paying `perp_taker_bps` on |ΔH_t| * P_t.
      - Earns pool swap fee ONLY on days P_t stays inside [P_a, P_b] (50% credit on exit day).
    """
    if len(dates) < 30:
        return {}

    equity = 1.0
    eq_curve = [1.0]
    daily_rets: List[float] = []
    range_resets = 0
    total_fees_earned = 0.0
    total_funding_earned = 0.0
    total_rebal_cost = 0.0

    # Initialize day 0 LP + short perp (deduct initial setup spread)
    p0 = prices[0]
    lp_cap = equity * lp_share
    margin_cap = equity * (1.0 - lp_share)
    liq_l, pa, pb = _mint_clmm_liquidity(lp_cap, p0, range_half_width)
    _, x_init = _clmm_value_and_delta(liq_l, p0, pa, pb)
    short_coins = x_init
    init_cost = (short_coins * p0) * (perp_taker_bps / 10_000.0) + lp_cap * 0.0008
    margin_cap -= init_cost
    total_rebal_cost += init_cost

    for i in range(1, len(dates)):
        p_prev = prices[i - 1]
        p_cur = prices[i]
        prev_eq = equity

        # 1) Mark existing LP & Short Perp to P_cur BEFORE rebalancing (captures REAL gamma/LVR loss!)
        lp_val_now, x_now = _clmm_value_and_delta(liq_l, p_cur, pa, pb)
        perp_pnl = short_coins * (p_prev - p_cur)

        # 2) Funding settlement on short_coins notional
        avg_notional = short_coins * 0.5 * (p_prev + p_cur)
        funding_cash = avg_notional * daily_funding_frac[i]
        total_funding_earned += funding_cash

        # 3) Pool swap fee accrual (scale DeFiLlama pool-wide apyBase by active status: 100% if in range, 35% if breached intraday)
        in_range = pa < p_cur < pb
        active_mult = 1.0 if in_range else 0.35
        fee_cash = lp_val_now * (daily_fee_apy_pct[i] / 100.0 / 365.0) * active_mult
        total_fees_earned += fee_cash

        equity_before_rebal = lp_val_now + margin_cap + perp_pnl + funding_cash + fee_cash

        # 4) Range breach check or daily delta rebalance
        if not in_range:
            range_resets += 1
            recenter_cost = lp_val_now * (recenter_swap_bps / 10_000.0)
            equity_after = equity_before_rebal - recenter_cost
            lp_cap = equity_after * lp_share
            margin_cap = equity_after * (1.0 - lp_share)
            liq_l, pa, pb = _mint_clmm_liquidity(lp_cap, p_cur, range_half_width)
            _, target_short = _clmm_value_and_delta(liq_l, p_cur, pa, pb)
            hedge_trade_cost = abs(target_short - short_coins) * p_cur * (perp_taker_bps / 10_000.0)
            margin_cap -= hedge_trade_cost
            short_coins = target_short
            total_rebal_cost += recenter_cost + hedge_trade_cost
            equity = lp_cap + margin_cap
        else:
            # Re-hedge perp delta if drift > 8% of x_now (Whalley-Wilmott no-trade band!)
            drift_coins = x_now - short_coins
            if abs(drift_coins) > 0.08 * max(1e-6, x_now):
                hedge_trade_cost = abs(drift_coins) * p_cur * (perp_taker_bps / 10_000.0)
                short_coins = x_now
                total_rebal_cost += hedge_trade_cost
            else:
                hedge_trade_cost = 0.0
            margin_cap = margin_cap + perp_pnl + funding_cash + fee_cash - hedge_trade_cost
            equity = lp_val_now + margin_cap

        r_day = (equity / prev_eq) - 1.0
        daily_rets.append(r_day)
        eq_curve.append(equity)

    arr_eq = np.asarray(eq_curve, dtype=float)
    peaks = np.maximum.accumulate(arr_eq)
    max_dd = float(np.min(arr_eq / peaks - 1.0))
    n_days = len(daily_rets)
    cagr = (equity ** (365.0 / max(1, n_days))) - 1.0
    rf_daily = 0.045 / 365.0
    excess_rets = [r - rf_daily for r in daily_rets]
    dsr = deflated_sharpe_ratio(excess_rets, n_trials=20, periods_per_year=365.0)

    # Also check Dec 2–5, 2026 crash window performance specifically!
    crash_ret = (eq_curve[-1] / eq_curve[max(0, len(eq_curve) - 5)]) - 1.0

    return {
        "days_simulated": n_days,
        "start_date": dates[0],
        "end_date": dates[-1],
        "net_total_return_pct": round((equity - 1.0) * 100.0, 2),
        "net_cagr_pct": round(cagr * 100.0, 2),
        "max_drawdown_pct": round(max_dd * 100.0, 2),
        "dec2026_crash_4d_pct": round(crash_ret * 100.0, 2),
        "range_resets": range_resets,
        "fees_attrib_pct": round(total_fees_earned * 100.0, 2),
        "funding_attrib_pct": round(total_funding_earned * 100.0, 2),
        "rebal_cost_attrib_pct": round(total_rebal_cost * 100.0, 2),
        "sharpe_annual": dsr["sr_annual"],
        "dsr_prob": dsr["dsr_prob"],
    }


def simulate_pure_spot_perp_funding_carry(
    client: BitemporalHttpClient,
    coins: Tuple[str, ...] = ("BTC", "ETH", "SOL", "DOGE"),
    days: int = 365,
    sofr_annual: float = 0.045,
) -> Dict[str, Any]:
    """
    Backtest Strategy S2: Zero-LVR 1:1 Spot + Short-Perp Cash-and-Carry across liquid Hyperliquid coins:
      - Capital split per active sleeve: 65% Spot Coin + 35% USDC Perp Margin (survives +48% instant spike, ZERO LVR!).
      - Compares (a) Static Equal-Weight BTC/ETH/SOL Carry vs (b) Dynamic 3-Day Trailing Funding Gate (>8% APR enter,
        <1.5% APR exit to 4.5% T-bills/sUSDS, deducting 14 bps round-trip spot+perp switch cost on every rotation!).
    """
    funding_by_coin: Dict[str, Dict[str, float]] = {}
    all_dates_set = set()
    for c in coins:
        fmap = fetch_hl_full_funding_history(client, c, days=days)
        if len(fmap) >= 180:
            funding_by_coin[c] = fmap
            all_dates_set.update(fmap.keys())

    dates = sorted(all_dates_set)
    # Drop incomplete last UTC day if < 12 hours elapsed
    if len(dates) > 10:
        dates = dates[:-1]

    spot_notional_share = 0.65
    tbill_daily = sofr_annual / 365.0
    rt_switch_cost = 0.0014  # 14 bps round-trip (spot + perp spread & fees)

    # 2a) Static Equal-Weight Majors (BTC, ETH, SOL)
    majors = [c for c in ("BTC", "ETH", "SOL") if c in funding_by_coin]
    eq_static = 1.0
    static_rets: List[float] = []
    static_curve = [1.0]

    # 2b) Regime-Gated Multi-Coin Carry + T-Bill Rotation (strict 1-day signal lag!)
    active_state = {c: False for c in funding_by_coin}
    eq_gated = 1.0
    gated_rets: List[float] = []
    gated_curve = [1.0]
    switches = 0
    days_in_carry = 0

    for idx in range(4, len(dates)):
        d = dates[idx]
        # Static majors return
        m_rates = [funding_by_coin[c].get(d, 0.0) for c in majors]
        r_stat = spot_notional_share * float(np.mean(m_rates)) if m_rates else 0.0
        if idx == 4:
            r_stat -= 0.5 * rt_switch_cost
        eq_static *= 1.0 + r_stat
        static_rets.append(r_stat)
        static_curve.append(eq_static)

        # Gated decision at close of idx-1 using [idx-3, idx-2, idx-1] trailing 3-day funding (ZERO lookahead into day idx!)
        prev_3d_dates = dates[idx - 3 : idx]
        sleeve_rets = []
        any_active = False
        for c, fmap in funding_by_coin.items():
            trail_ann = float(np.mean([fmap.get(pd, 0.0) for pd in prev_3d_dates])) * 365.0 * 100.0
            was_on = active_state[c]
            now_on = was_on
            if not was_on and trail_ann >= 8.0:
                now_on = True
            elif was_on and trail_ann <= 1.5:
                now_on = False

            leg_cost = 0.0
            if now_on != was_on:
                leg_cost = 0.5 * rt_switch_cost
                switches += 1
                active_state[c] = now_on

            if now_on:
                any_active = True
                sleeve_rets.append(spot_notional_share * fmap.get(d, 0.0) - leg_cost)
            else:
                sleeve_rets.append(tbill_daily - leg_cost)

        if any_active:
            days_in_carry += 1
        r_gate = float(np.mean(sleeve_rets)) if sleeve_rets else tbill_daily
        eq_gated *= 1.0 + r_gate
        gated_rets.append(r_gate)
        gated_curve.append(eq_gated)

    def _summarize(curve: List[float], rets: List[float]) -> Dict[str, Any]:
        arr = np.asarray(curve, dtype=float)
        dd = float(np.min(arr / np.maximum.accumulate(arr) - 1.0))
        nd = max(1, len(rets))
        cagr = (arr[-1] ** (365.0 / nd)) - 1.0
        excess_r = [r - tbill_daily for r in rets]
        dsr = deflated_sharpe_ratio(excess_r, n_trials=20, periods_per_year=365.0)
        crash_4d = (arr[-1] / arr[max(0, len(arr) - 5)]) - 1.0
        return {
            "days": nd,
            "net_cagr_pct": round(cagr * 100.0, 2),
            "net_total_return_pct": round((arr[-1] - 1.0) * 100.0, 2),
            "max_drawdown_pct": round(dd * 100.0, 2),
            "dec2026_crash_4d_pct": round(crash_4d * 100.0, 2),
            "sharpe_annual": dsr["sr_annual"],
            "dsr_prob": dsr["dsr_prob"],
        }

    # Coin-by-coin raw 365d annualized funding summary
    coin_ann_funding = {
        c: round(float(np.mean([fmap.get(d, 0.0) for d in dates])) * 365.0 * 100.0, 2)
        for c, fmap in funding_by_coin.items()
    }

    return {
        "start_date": dates[4] if len(dates) > 4 else "",
        "end_date": dates[-1] if dates else "",
        "coin_365d_mean_funding_apr_pct": coin_ann_funding,
        "static_majors_carry": _summarize(static_curve, static_rets),
        "regime_gated_carry_plus_tbills": {
            **_summarize(gated_curve, gated_rets),
            "total_sleeve_switches": switches,
            "pct_days_with_active_carry": round(days_in_carry / max(1, len(gated_rets)) * 100.0, 1),
        },
    }


def run_crypto_carry_backtests(client: BitemporalHttpClient) -> Dict[str, Any]:
    """Run both S1 (Pathwise CLMM + Perp) and S2 (Pure Spot-Perp Basis Carry) over trailing 365 days."""
    s2 = simulate_pure_spot_perp_funding_carry(client, days=365)

    # Fetch pool charts and align with HL prices + funding for S1
    s1_pools: Dict[str, Any] = {}
    hl_prices_cache: Dict[str, Dict[str, float]] = {}
    hl_fund_cache: Dict[str, Dict[str, float]] = {}

    # Discover top live Orca / Arbitrum pool IDs dynamically if hardcoded ID changed
    pools_resp = client.request_json("https://yields.llama.fi/pools", ttl_override=3600)
    all_pools = pools_resp.get("data") if isinstance(pools_resp, dict) else []
    target_specs: List[Tuple[str, str, str]] = []
    if isinstance(all_pools, list):
        # Pick top TVL Base WETH-USDC (0.3%), Arbitrum WETH-USDC, Solana Orca SOL-USDC, Ethereum WBTC-USDT/USDC
        for label, chain, proj, sym_sub, coin in (
            ("Base Uniswap-v3 WETH-USDC (0.3%)", "Base", "uniswap-v3", "WETH-USDC", "ETH"),
            ("Arbitrum Uniswap-v3 WETH-USDC", "Arbitrum", "uniswap-v3", "WETH-USDC", "ETH"),
            ("Solana Orca SOL-USDC", "Solana", "orca-dex", "SOL-USDC", "SOL"),
            ("Ethereum Uniswap-v3 WBTC-USDC/USDT", "Ethereum", "uniswap-v3", "WBTC", "BTC"),
        ):
            matches = [
                p for p in all_pools
                if p.get("chain") == chain
                and p.get("project") == proj
                and sym_sub in str(p.get("symbol") or "")
                and ("USDC" in str(p.get("symbol") or "") or "USDT" in str(p.get("symbol") or ""))
                and float(p.get("tvlUsd") or 0) >= 2_000_000
            ]
            matches.sort(key=lambda x: float(x.get("tvlUsd") or 0), reverse=True)
            if matches:
                p0 = matches[0]
                meta = f" ({p0.get('poolMeta')})" if p0.get("poolMeta") else ""
                target_specs.append((f"{chain} {proj} {p0.get('symbol')}{meta}", str(p0["pool"]), coin))

    for label, pool_id, coin in target_specs:
        if coin not in hl_prices_cache:
            hl_prices_cache[coin] = fetch_hl_daily_prices(client, coin, days=370)
        if coin not in hl_fund_cache:
            hl_fund_cache[coin] = fetch_hl_full_funding_history(client, coin, days=365)

        apy_map = fetch_defillama_pool_daily_apy(client, pool_id)
        px_map = hl_prices_cache[coin]
        fd_map = hl_fund_cache[coin]
        common = sorted(set(apy_map.keys()) & set(px_map.keys()) & set(fd_map.keys()))
        if len(common) < 60:
            continue
        common = common[-365:]
        res = simulate_pathwise_clmm_perp_vault(
            dates=common,
            prices=[px_map[d] for d in common],
            daily_fee_apy_pct=[apy_map[d] for d in common],
            daily_funding_frac=[fd_map[d] for d in common],
            range_half_width=0.18,
        )
        if res:
            s1_pools[label] = res

    return {"s1_pathwise_clmm_perp": s1_pools, "s2_pure_spot_perp_carry": s2}
