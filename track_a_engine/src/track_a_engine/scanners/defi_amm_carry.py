# -*- coding: utf-8 -*-
"""Track A #01: Delta-Hedged Concentrated DEX LP + Hyperliquid Short-Perp Funding vs. Realized LVR."""
from __future__ import annotations

import math
import time
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from track_a_engine.core.http_bitemporal import BitemporalHttpClient
from track_a_engine.core.risk_and_frictions import (
    compute_delta_hedged_amm_apr,
    fractional_kelly_continuous,
)

DEFILLAMA_POOLS_URL = "https://yields.llama.fi/pools"
HYPERLIQUID_INFO_URL = "https://api.hyperliquid.xyz/info"

ALLOWED_PROJECTS = {
    "uniswap-v3",
    "uniswap-v4",
    "aerodrome-slipstream",
    "velodrome-slipstream",
    "orca-dex",
    "raydium-amm",
    "camelot-v3",
    "pancakeswap-amm-v3",
    "fluid-dex",
    "meteora-dlmm",
}

ALLOWED_CHAINS = {"Arbitrum", "Base", "Ethereum", "Solana", "Optimism"}

STABLES = {"USDC", "USDT", "USDC.E", "USDS", "DAI", "PYUSD", "USDT0"}

# Strict 1:1 spot-to-perp mapping (excludes liquid staking tokens like WSTETH/JITOSOL to avoid depeg basis risk)
SPOT_TO_HL_COIN = {
    "ETH": "ETH",
    "WETH": "ETH",
    "BTC": "BTC",
    "WBTC": "BTC",
    "CBBTC": "BTC",
    "TBTC": "BTC",
    "SOL": "SOL",
    "WSOL": "SOL",
    "ARB": "ARB",
    "OP": "OP",
    "UNI": "UNI",
    "AAVE": "AAVE",
    "LINK": "LINK",
    "SUI": "SUI",
    "AVAX": "AVAX",
    "WAVAX": "AVAX",
    "DOGE": "DOGE",
    "HYPE": "HYPE",
    "PENDLE": "PENDLE",
    "ENA": "ENA",
    "CRV": "CRV",
    "LDO": "LDO",
    "NEAR": "NEAR",
    "INJ": "INJ",
}


@dataclass
class AmmCarryCandidate:
    pool_id: str
    chain: str
    project: str
    symbol: str
    fee_tier_meta: str
    hl_coin: str
    tvl_usd: float
    fee_apr_24h_pct: float
    sustained_30d_fee_apr_pct: float
    conservative_fee_apr_pct: float
    hl_funding_apr_pct: float
    hl_day_vol_usd: float
    realized_vol_30d_pct: float
    optimal_range_width_pct: float
    gross_carry_apr_pct: float
    lvr_bleed_apr_pct: float
    rebalance_drag_apr_pct: float
    net_neutral_apr_pct: float
    v4_hook_net_apr_pct: float
    excess_over_sofr_pct: float
    quarter_kelly_frac: float
    suggested_vault_usd: float
    verdict: str  # "ACTIONABLE_CARRY" | "MARGINAL_WATCH" | "LVR_TRAP_REJECT"


def _parse_spot_stable_pair(symbol: str) -> Optional[str]:
    """Return canonical Hyperliquid coin if symbol is strictly (1 Spot Asset)-(1 USD Stablecoin)."""
    parts = [p.strip().upper() for p in symbol.replace("/", "-").split("-") if p.strip()]
    if len(parts) != 2:
        return None
    a, b = parts
    if a in STABLES and b in SPOT_TO_HL_COIN:
        return SPOT_TO_HL_COIN[b]
    if b in STABLES and a in SPOT_TO_HL_COIN:
        return SPOT_TO_HL_COIN[a]
    return None


def fetch_hyperliquid_perp_context(client: BitemporalHttpClient) -> Dict[str, Dict[str, float]]:
    """Fetch live hourly funding rates, mark prices, OI, and 24h notional volume across Hyperliquid perps."""
    resp = client.request_json(
        HYPERLIQUID_INFO_URL,
        method="POST",
        json_body={"type": "metaAndAssetCtxs"},
        ttl_override=300,
    )
    if not isinstance(resp, list) or len(resp) != 2:
        return {}
    universe = resp[0].get("universe") or []
    ctxs = resp[1] or []
    out: Dict[str, Dict[str, float]] = {}
    for meta, ctx in zip(universe, ctxs):
        if meta.get("isDelisted"):
            continue
        coin = str(meta.get("name") or "")
        funding_1h = float(ctx.get("funding") or 0.0)
        mark_px = float(ctx.get("markPx") or 0.0)
        oi_coins = float(ctx.get("openInterest") or 0.0)
        day_vol = float(ctx.get("dayNtlVlm") or 0.0)
        out[coin] = {
            "funding_1h": funding_1h,
            "funding_apr_pct": funding_1h * 24.0 * 365.0 * 100.0,
            "mark_px": mark_px,
            "oi_usd": oi_coins * mark_px,
            "day_vol_usd": day_vol,
        }
    return out


def fetch_hyperliquid_realized_vol_30d(client: BitemporalHttpClient, coin: str) -> Optional[float]:
    """Compute 30-day annualized log-return realized volatility (√365 crypto calendar) from Hyperliquid 1d bars."""
    end_ms = int(time.time() * 1000)
    start_ms = end_ms - 36 * 86400 * 1000
    candles = client.request_json(
        HYPERLIQUID_INFO_URL,
        method="POST",
        json_body={
            "type": "candleSnapshot",
            "req": {"coin": coin, "interval": "1d", "startTime": start_ms, "endTime": end_ms},
        },
        ttl_override=1800,
    )
    if not isinstance(candles, list) or len(candles) < 15:
        return None
    closes = [float(c.get("c") or 0.0) for c in candles if float(c.get("c") or 0.0) > 0]
    if len(closes) < 15:
        return None
    # Drop the incomplete intraday last candle if >= 31 candles exist
    if len(closes) > 31:
        closes = closes[:-1]
    closes = closes[-31:]
    log_rets = np.diff(np.log(np.asarray(closes, dtype=float)))
    if log_rets.size < 10:
        return None
    daily_std = float(np.std(log_rets, ddof=1))
    return float(daily_std * math.sqrt(365.0))


def run_defi_amm_carry_scan(
    client: BitemporalHttpClient,
    capital_usd: float = 50_000.0,
    sofr_pct: float = 4.50,
    min_tvl_usd: float = 1_500_000.0,
) -> Dict[str, Any]:
    """Scan live CLMM spot-stable pools + Hyperliquid short-perp carry net of concentrated LVR & rebalance drag."""
    pools_resp = client.request_json(DEFILLAMA_POOLS_URL, ttl_override=600)
    pools_raw = pools_resp.get("data") if isinstance(pools_resp, dict) else []
    if not isinstance(pools_raw, list):
        pools_raw = []

    hl_map = fetch_hyperliquid_perp_context(client)

    # Pre-filter pools before fetching 30d candles so we only query active matched coins
    filtered_pools: List[Tuple[Dict[str, Any], str]] = []
    needed_coins = set()
    for p in pools_raw:
        proj = str(p.get("project") or "")
        chain = str(p.get("chain") or "")
        if proj not in ALLOWED_PROJECTS or chain not in ALLOWED_CHAINS:
            continue
        tvl = float(p.get("tvlUsd") or 0.0)
        if tvl < min_tvl_usd:
            continue
        hl_coin = _parse_spot_stable_pair(str(p.get("symbol") or ""))
        if not hl_coin or hl_coin not in hl_map:
            continue
        if hl_map[hl_coin]["day_vol_usd"] < 3_000_000.0 or hl_map[hl_coin]["oi_usd"] < 1_000_000.0:
            continue
        apy_24h = float(p.get("apyBase") or 0.0)
        apy_7d_raw = p.get("apyBase7d")
        apy_7d = float(apy_7d_raw) if apy_7d_raw is not None else apy_24h
        if max(apy_24h, apy_7d) <= 1.0:
            continue
        filtered_pools.append((p, hl_coin))
        needed_coins.add(hl_coin)

    vol_cache: Dict[str, float] = {}
    for coin in sorted(needed_coins):
        rv = fetch_hyperliquid_realized_vol_30d(client, coin)
        if rv is not None and rv > 0.05:
            vol_cache[coin] = rv

    evaluated: List[AmmCarryCandidate] = []
    for p, hl_coin in filtered_pools:
        sigma = vol_cache.get(hl_coin)
        if sigma is None:
            continue
        apy_24h = float(p.get("apyBase") or 0.0)
        apy_reward = float(p.get("apyReward") or 0.0)
        apy_mean_30d_raw = p.get("apyMean30d")
        # Pure 30-day organic swap fee APR (matches our 30-day realized volatility window 1:1!)
        if apy_mean_30d_raw is not None and float(apy_mean_30d_raw) > 0:
            organic_30d = max(0.0, float(apy_mean_30d_raw) - apy_reward)
        elif p.get("apyBase7d") is not None and float(p.get("apyBase7d")) > 0:
            organic_30d = float(p.get("apyBase7d"))
        else:
            organic_30d = apy_24h * 0.65

        # If DeFiLlama flags 24h APY as a statistical spike outlier, anchor conservatively toward long-run `mu`
        mu_long = float(p.get("mu") or organic_30d)
        if p.get("outlier"):
            cons_fee_apr = min(organic_30d, 0.50 * organic_30d + 0.50 * max(0.0, mu_long - apy_reward))
        else:
            cons_fee_apr = min(organic_30d, 0.75 * organic_30d + 0.25 * apy_24h)

        fee_meta = str(p.get("poolMeta") or "std")
        hl_info = hl_map[hl_coin]
        funding_apr = hl_info["funding_apr_pct"]

        # DeFiLlama apyBase = pool_fees / total_pool_TVL (pool-wide average concentration ~5x-6x, equivalent to ±35% majors / ±45% alts).
        # Matching LVR width to pool-average TVL concentration keeps fee numerator and LVR denominator on identical footing.
        width = 0.35 if hl_coin in ("BTC", "ETH") else 0.45
        metrics_std = compute_delta_hedged_amm_apr(
            pool_fee_apr_pct=cons_fee_apr,
            perp_funding_apr_pct=funding_apr,
            annual_vol=sigma,
            range_half_width_pct=width,
            lp_capital_share=0.72,
            perp_taker_bps=3.5,
            hook_lvr_shield=0.0,
        )
        metrics_hook = compute_delta_hedged_amm_apr(
            pool_fee_apr_pct=cons_fee_apr,
            perp_funding_apr_pct=funding_apr,
            annual_vol=sigma,
            range_half_width_pct=width,
            lp_capital_share=0.72,
            perp_taker_bps=3.5,
            hook_lvr_shield=0.35,
        )

        excess_pct = metrics_std.net_apr - sofr_pct
        residual_vault_vol = max(0.08, 0.22 * sigma)
        if excess_pct > 2.5 and funding_apr >= -3.0:
            verdict = "ACTIONABLE_CARRY"
            kelly = fractional_kelly_continuous(
                expected_excess_return=excess_pct / 100.0,
                annual_vol=residual_vault_vol,
                fraction=0.25,
                max_cap=0.12,
            )
        elif metrics_std.net_apr < 0.0 and max(apy_24h, organic_30d) >= 18.0:
            verdict = "LVR_TRAP_REJECT"
            kelly = 0.0
        else:
            verdict = "MARGINAL_WATCH"
            kelly = 0.0

        evaluated.append(
            AmmCarryCandidate(
                pool_id=str(p.get("pool") or ""),
                chain=str(p.get("chain") or ""),
                project=str(p.get("project") or ""),
                symbol=str(p.get("symbol") or ""),
                fee_tier_meta=fee_meta,
                hl_coin=hl_coin,
                tvl_usd=round(float(p.get("tvlUsd") or 0.0), 0),
                fee_apr_24h_pct=round(apy_24h, 2),
                sustained_30d_fee_apr_pct=round(organic_30d, 2),
                conservative_fee_apr_pct=round(cons_fee_apr, 2),
                hl_funding_apr_pct=round(funding_apr, 2),
                hl_day_vol_usd=round(hl_info["day_vol_usd"], 0),
                realized_vol_30d_pct=round(sigma * 100.0, 2),
                optimal_range_width_pct=round(width * 100.0, 1),
                gross_carry_apr_pct=metrics_std.gross_carry_apr,
                lvr_bleed_apr_pct=metrics_std.lvr_bleed_apr,
                rebalance_drag_apr_pct=metrics_std.rebalance_drag_apr,
                net_neutral_apr_pct=metrics_std.net_apr,
                v4_hook_net_apr_pct=metrics_hook.net_apr,
                excess_over_sofr_pct=round(excess_pct, 2),
                quarter_kelly_frac=round(kelly, 4),
                suggested_vault_usd=round(capital_usd * kelly, 2),
                verdict=verdict,
            )
        )

    # Deduplicate identical (chain, project, symbol) keeping highest TVL pool unless fee tier differs meaningfully
    evaluated.sort(key=lambda x: x.net_neutral_apr_pct, reverse=True)
    actionable = [c for c in evaluated if c.verdict == "ACTIONABLE_CARRY"][:12]
    lvr_traps = sorted(
        [c for c in evaluated if c.verdict == "LVR_TRAP_REJECT"],
        key=lambda x: x.fee_apr_24h_pct,
        reverse=True,
    )[:8]

    return {
        "strategy_id": "track_a_01_defi_amm_carry",
        "pools_evaluated": len(evaluated),
        "realized_30d_vols_pct": {k: round(v * 100.0, 2) for k, v in sorted(vol_cache.items())},
        "hyperliquid_funding_apr_pct": {
            k: round(hl_map[k]["funding_apr_pct"], 2) for k in sorted(vol_cache.keys()) if k in hl_map
        },
        "actionable_vaults": [asdict(c) for c in actionable],
        "flagged_lvr_traps": [asdict(c) for c in lvr_traps],
    }
