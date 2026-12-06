# -*- coding: utf-8 -*-
"""Unit tests for Systema Mercatuum Track A Engine math, frictions, bitemporal firewall & trap filters."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from track_a_engine.backtests.crypto_carry_backtest import simulate_pathwise_clmm_perp_vault
from track_a_engine.core.http_bitemporal import BitemporalHttpClient
from track_a_engine.core.risk_and_frictions import (
    capacity_ceiling_usd,
    compute_delta_hedged_amm_apr,
    deflated_sharpe_ratio,
    fractional_kelly_binary,
    fractional_kelly_continuous,
    kalshi_taker_fee_per_contract,
    norm_cdf,
    norm_ppf,
    sqrt_market_impact_bps,
)
from track_a_engine.scanners.prediction_parity import (
    _check_polymarket_exhaustive,
    _extract_terminal_strike_query,
    interpolate_exact_horizon_digital,
    polymarket_taker_fee_per_contract,
)


def test_normal_cdf_ppf_roundtrip() -> None:
    for p in (0.005, 0.025, 0.10, 0.50, 0.8413447, 0.975, 0.995):
        z = norm_ppf(p)
        p_back = norm_cdf(z)
        assert abs(p_back - p) < 1e-6


def test_kalshi_quadratic_fee_schedule() -> None:
    # At P = 0.50, C = 1: 0.07 * 1 * 0.25 * 100 = 1.75 cents -> ceil = 2 cents = $0.02
    assert kalshi_taker_fee_per_contract(0.50, contracts=1) == 0.02
    # At P = 0.50, C = 100: 0.07 * 100 * 0.25 * 100 = 175 cents -> $0.0175 per contract
    assert abs(kalshi_taker_fee_per_contract(0.50, contracts=100) - 0.0175) < 1e-9
    # Tails are much cheaper than 50-cent midpoint
    assert kalshi_taker_fee_per_contract(0.05, contracts=100) < kalshi_taker_fee_per_contract(0.50, contracts=100)


def test_sqrt_impact_and_capacity_ceiling_optimality() -> None:
    gross_bps = 180.0
    spread_bps = 14.0
    adv = 10_000_000.0
    dvol = 0.025
    c_star = capacity_ceiling_usd(gross_bps, spread_bps, adv, dvol)
    assert c_star > 50_000.0

    def net_profit_dollars(c: float) -> float:
        rt_imp_bps = 2.0 * sqrt_market_impact_bps(c, adv, dvol)
        net_frac = (gross_bps - spread_bps - rt_imp_bps) / 10_000.0
        return c * net_frac

    # Verify c_star maximizes net dollar profit (beat 0.5x c_star and 1.5x c_star)
    p_opt = net_profit_dollars(c_star)
    assert p_opt > net_profit_dollars(0.5 * c_star)
    assert p_opt > net_profit_dollars(1.5 * c_star)


def test_lvr_kills_high_vol_amm_carry_and_hook_mitigates() -> None:
    # Low-vol strong fee + positive funding -> profitable net market-neutral carry (+8.33% net APR at 10.37x ±20% concentration)
    good = compute_delta_hedged_amm_apr(
        pool_fee_apr_pct=38.0,
        perp_funding_apr_pct=11.0,
        annual_vol=0.48,
        range_half_width_pct=0.20,
    )
    assert good.net_apr > 8.0

    # High-vol 110% annualized vol with modest 25% fee APR -> negative net APR (LVR trap!)
    trap = compute_delta_hedged_amm_apr(
        pool_fee_apr_pct=25.0,
        perp_funding_apr_pct=2.0,
        annual_vol=1.10,
        range_half_width_pct=0.15,
    )
    assert trap.net_apr < -15.0

    # Dynamic-fee v4 hook shielding 40% of toxic LVR improves net APR strictly
    shielded = compute_delta_hedged_amm_apr(
        pool_fee_apr_pct=25.0,
        perp_funding_apr_pct=2.0,
        annual_vol=1.10,
        range_half_width_pct=0.15,
        hook_lvr_shield=0.40,
    )
    assert shielded.net_apr > trap.net_apr


def test_quarter_kelly_caps_and_zero_edge() -> None:
    assert fractional_kelly_continuous(expected_excess_return=-0.02, annual_vol=0.20) == 0.0
    assert fractional_kelly_continuous(expected_excess_return=0.50, annual_vol=0.15, max_cap=0.15) == 0.15
    assert fractional_kelly_binary(true_prob=0.40, net_cost_dollars=0.45) == 0.0
    k_bin = fractional_kelly_binary(true_prob=0.60, net_cost_dollars=0.50, fraction=0.25, max_cap=0.10)
    # Full Kelly = (0.60 - 0.50) / 0.50 = 0.20 -> Quarter Kelly = 0.05
    assert abs(k_bin - 0.05) < 1e-9


def test_deflated_sharpe_multiple_testing_penalty() -> None:
    rets = [0.004, -0.001, 0.003, 0.002, -0.002, 0.005, 0.001, 0.003, -0.001, 0.004] * 6
    dsr_single = deflated_sharpe_ratio(rets, n_trials=1, periods_per_year=252.0)
    dsr_mined = deflated_sharpe_ratio(rets, n_trials=200, periods_per_year=252.0)
    assert dsr_single["sr_annual"] > 2.0
    assert dsr_mined["sr0_annual"] > 0.0
    assert dsr_mined["dsr_prob"] < dsr_single["dsr_prob"]


def test_bitemporal_cache_strict_assertion_firewall(tmp_path: Path) -> None:
    db_file = tmp_path / "pit_test.sqlite"
    client = BitemporalHttpClient(db_path=db_file, ttl_seconds=300)
    url = "https://example.org/pit-endpoint"
    key = client._make_key("GET", url, None)

    with sqlite3.connect(db_file) as conn:
        conn.execute(
            "INSERT INTO api_snapshots VALUES (?, ?, ?, ?, ?, ?)",
            (key, url, 1000.0, 1000.0, "2026-01-01T00:00:00Z", json.dumps({"value": "initial_unrevised"})),
        )
        conn.execute(
            "INSERT INTO api_snapshots VALUES (?, ?, ?, ?, ?, ?)",
            (key, url, 1000.0, 2000.0, "2026-02-01T00:00:00Z", json.dumps({"value": "restated_later"})),
        )

    snap_early = client.request_json(url, as_of_assertion_ts=1500.0)
    snap_late = client.request_json(url, as_of_assertion_ts=2500.0)
    assert snap_early["value"] == "initial_unrevised"
    assert snap_late["value"] == "restated_later"


def test_prediction_exhaustiveness_and_barrier_rejection() -> None:
    # FOMC partition is exhaustive
    assert _check_polymarket_exhaustive(
        "Fed decision in December?",
        ["50+ bps decrease", "25 bps decrease", "No change", "25+ bps increase"],
        closed_any_yes=False,
    )
    # Named candidates without 'Other' is NOT exhaustive
    assert not _check_polymarket_exhaustive(
        "Who will win MVP?",
        ["Player A", "Player B", "Player C"],
        closed_any_yes=False,
    )
    # Barrier/one-touch queries must be rejected when matching European Deribit digitals
    assert _extract_terminal_strike_query("Will Bitcoin reach $100,000 before December 31?") is None
    assert _extract_terminal_strike_query("Bitcoin above $50,000 on December 26?") == ("BTC", 50_000.0)


def test_polymarket_2026_dynamic_fee_schedule_and_horizon_interp() -> None:
    sports_mkt = {"feesEnabled": True, "feeSchedule": {"exponent": 1, "rate": 0.05, "takerOnly": True}}
    zero_mkt = {"feesEnabled": False, "feeSchedule": None}
    # At P = 0.20, 0.05 * 0.20 * 0.80 = 0.008 ($0.008 per contract)
    assert abs(polymarket_taker_fee_per_contract(0.20, sports_mkt) - 0.008) < 1e-9
    assert polymarket_taker_fee_per_contract(0.20, zero_mkt) == 0.0

    # Verify total-variance interpolation increases OTM digital probability when horizon expands from 0.5d to 0.85d
    ladders = [
        {
            "expiry_code": "5DEC26",
            "days": 0.48,
            "fwd_usd": 49000.0,
            "digitals": [{"strike": 51000.0, "q_mid": 0.14, "q_bid": 0.12, "q_ask": 0.16, "mark_iv": 0.55, "d_iv_dk": 0.0}],
        },
        {
            "expiry_code": "6DEC26",
            "days": 1.48,
            "fwd_usd": 49050.0,
            "digitals": [{"strike": 51000.0, "q_mid": 0.26, "q_bid": 0.24, "q_ask": 0.28, "mark_iv": 0.55, "d_iv_dk": 0.0}],
        },
    ]
    d_early = interpolate_exact_horizon_digital(ladders, strike=51000.0, target_days=0.50)
    d_late = interpolate_exact_horizon_digital(ladders, strike=51000.0, target_days=0.85)
    assert d_early is not None and d_late is not None
    assert d_late["q_mid"] > d_early["q_mid"]
    assert d_late["bracket_code"] == "5DEC26->6DEC26"


def test_pathwise_clmm_simulator_realizes_gamma_bleed_without_fees() -> None:
    # Oscillating price path (~76% ann vol) with 0% swap fees & 0% funding MUST lose money (realized LVR > 0)
    dates = [f"2026-01-{i:02d}" for i in range(1, 36)]
    prices = [100.0 * (1.02 if i % 2 == 1 else 0.98) for i in range(35)]
    zero_fees = [0.0] * 35
    zero_fund = [0.0] * 35
    sim_no_fee = simulate_pathwise_clmm_perp_vault(
        dates=dates, prices=prices, daily_fee_apy_pct=zero_fees, daily_funding_frac=zero_fund, range_half_width=0.20
    )
    assert sim_no_fee["net_total_return_pct"] < -1.0

    # High swap fees overcome the exact same price-oscillation gamma bleed
    high_fees = [140.0] * 35
    sim_high_fee = simulate_pathwise_clmm_perp_vault(
        dates=dates, prices=prices, daily_fee_apy_pct=high_fees, daily_funding_frac=zero_fund, range_half_width=0.20
    )
    assert sim_high_fee["net_total_return_pct"] > sim_no_fee["net_total_return_pct"]
    assert sim_high_fee["net_total_return_pct"] > 0.5
