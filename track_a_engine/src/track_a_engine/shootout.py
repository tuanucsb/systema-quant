# -*- coding: utf-8 -*-
"""
Master 7-Strategy Empirical Shootout & Live Capital-Allocation Engine (`2011-2026` Multi-Asset Data).
Executes pathwise historical backtests + live Dec 2026 market scans and ranks strategies by friction-honest
Net CAGR, Deflated Sharpe Ratio (DSR), Max Drawdown, Crash Resilience, and US/Global Retail Accessibility.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from track_a_engine.backtests.crypto_carry_backtest import run_crypto_carry_backtests
from track_a_engine.backtests.equity_and_etf_backtest import run_all_equity_and_etf_backtests
from track_a_engine.core.http_bitemporal import BitemporalHttpClient
from track_a_engine.scanners.defi_amm_carry import run_defi_amm_carry_scan
from track_a_engine.scanners.prediction_parity import run_prediction_parity_scan
from track_a_engine.scanners.supply_chain_leadlag import run_supply_chain_leadlag_scan
from track_a_engine.scanners.tax_loss_and_spinoffs import run_tax_loss_and_spinoff_scan

DEFAULT_REPORTS_DIR = Path(__file__).resolve().parents[2] / "reports"


def render_shootout_markdown(data: Dict[str, Any]) -> str:
    lines: List[str] = []
    cap = float(data.get("capital_usd") or 50_000.0)
    lines.append("# Systema Mercatuum — Empirical Strategy Shootout & Money-Making Playbook")
    lines.append(f"- **Executed UTC:** `{data.get('generated_utc')}`")
    lines.append(f"- **Reference Capital:** `${cap:,.0f}` (All figures **NET** of real spreads, venue fees, $\\sqrt{{Q/V}}$ impact, LVR, and 1-bar execution delay; `DSR` penalized for `N=20` trials)")
    lines.append("")

    # Section 1: Master Head-to-Head Empirical Leaderboard
    lines.append("## 1. Head-to-Head Empirical Backtest Leaderboard")
    lines.append("| Strategy | Backtest Window | Realized Net CAGR / Mean | Ann. Sharpe | `DSR` (`N=20`) | Max Drawdown | Effort & Venue Access | Verdict |")
    lines.append("|---|---|---:|---:|---:|---:|---|---|")
    for row in data.get("leaderboard") or []:
        lines.append(
            f"| **{row['name']}** | `{row['window']}` | **{row['return_str']}** | `{row['sharpe']:.2f}` | "
            f"`{row['dsr']:.3f}` | `{row['max_dd_pct']:.2f}%` | {row['access']} | **{row['verdict']}** |"
        )
    lines.append("")

    # Section 2: Crypto Carry Stress Test (365d Pathwise + Live Dec 3-5 -28% Crash!)
    cc = data["crypto_backtests"]
    s1 = cc.get("s1_pathwise_clmm_perp") or {}
    s2 = cc.get("s2_pure_spot_perp_carry") or {}
    lines.append("## 2. On-Chain / Crypto Carry Deep Dive (365d Pathwise + Live Dec 3–5 `-28%` Crash Stress Test)")
    lines.append("### S1 — Pathwise Delta-Hedged Concentrated DEX LP + Short-Perp Simulation (`±18%` Tight Active Range)")
    lines.append("| Pool | Days | 365d Net Return | Net CAGR | Sharpe | Max DD | **Dec 2–5 `-28%` Crash 4d P&L** | Range Resets | Fee / Fund / Rebal Attribution |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---|")
    for pname, st in s1.items():
        lines.append(
            f"| `{pname}` | {st['days_simulated']} | `{st['net_total_return_pct']:+.2f}%` | **`{st['net_cagr_pct']:+.2f}%`** | "
            f"`{st['sharpe_annual']:.2f}` | `{st['max_drawdown_pct']:.2f}%` | **`{st['dec2026_crash_4d_pct']:+.2f}%`** | "
            f"{st['range_resets']} | `+{st['fees_attrib_pct']:.1f}%` / `{st['funding_attrib_pct']:+.1f}%` / `-{st['rebal_cost_attrib_pct']:.1f}%` |"
        )
    lines.append("")

    lines.append("### S2 — Pure 1:1 Spot + Short-Perp Basis Harvest (Zero-LVR, Zero-Gamma)")
    lines.append(f"- **365d Raw Coin Annualized Funding Rates:** `{json.dumps(s2.get('coin_365d_mean_funding_apr_pct', {}))}`")
    st_m = s2.get("static_majors_carry") or {}
    rg_m = s2.get("regime_gated_carry_plus_tbills") or {}
    lines.append(
        f"- **Static Always-On Majors (`65%` Spot + `35%` Margin):** Net CAGR **`{st_m.get('net_cagr_pct', 0):+.2f}%`**, "
        f"Sharpe **`{st_m.get('sharpe_annual', 0):.2f}`**, MaxDD **`{st_m.get('max_drawdown_pct', 0):.2f}%`**, "
        f"Dec 2–5 Crash 4d P&L **`{st_m.get('dec2026_crash_4d_pct', 0):+.2f}%`**."
    )
    lines.append(
        f"- **72h Regime-Gated Carry + `4.5%` T-Bill Rotation (`14 bps` switch cost deducted):** Net CAGR **`{rg_m.get('net_cagr_pct', 0):+.2f}%`**, "
        f"Sharpe **`{rg_m.get('sharpe_annual', 0):.2f}`** (`DSR = {rg_m.get('dsr_prob', 0):.3f}`), MaxDD **`{rg_m.get('max_drawdown_pct', 0):.2f}%`**, "
        f"Dec 2–5 Crash 4d P&L **`{rg_m.get('dec2026_crash_4d_pct', 0):+.2f}%`** (`{rg_m.get('pct_days_with_active_carry', 0):.1f}%` days active)."
    )
    lines.append("")

    # Section 3: 10-to-15-Year US Equity & ETF Structural Backtests
    eq = data["equity_etf_backtests"]
    s3 = eq["s3_decade_tlh_10w"]
    lines.append("## 3. US Equities & ETFs (100% Standard US Brokerage / IRA Accessible)")
    lines.append(
        f"### S3 — 10-Winter Turn-of-Year Tax-Loss Harvesting (`2016->2026`, `{s3.get('universe_size', 0)}` Cross-Sector Stocks)"
    )
    lines.append(
        f"- **10-Decade Naive Early Entry (`Dec 15 -> Jan 12`):** Mean **`{s3.get('naive_dec15_10w_mean_pct', 0):+.2f}%/winter`** (steps in front of institutional/SMA December tax selling)."
    )
    lines.append(
        f"- **10-Decade Structural Settlement Entry (`Dec 27 -> Jan 09`, Unexhausted Dec MTD `< IWM`):** "
        f"**`{s3.get('winters_tested', 0)}`** winters tested, Win Rate **`{s3.get('struct_dec27_win_rate_pct', 0):.1f}%`**, "
        f"Mean 8-Day Beta-Hedged Net **`{s3.get('struct_dec27_mean_8d_net_pct', 0):+.2f}%`** "
        f"(Best: `{s3.get('best_winter_pct', 0):+.2f}%`, Worst: `{s3.get('worst_winter_pct', 0):+.2f}%`)."
    )
    slv = s3.get("full_year_tbill_plus_tlh_sleeve") or {}
    lines.append(
        f"- **Full-Year Standalone Sleeve (`BIL` T-Bills 11.5 Months + 8-Day Hedged TLH):** "
        f"10y Net CAGR **`{slv.get('net_cagr_pct', 0):+.2f}%`**, Vol **`{slv.get('annual_vol_pct', 0):.2f}%`**, "
        f"Sharpe **`{slv.get('sharpe_annual', 0):.2f}`** (`DSR = {slv.get('dsr_prob', 0):.3f}`), MaxDD **`{slv.get('max_drawdown_pct', 0):.2f}%`**."
    )
    lines.append("")
    if s3.get("campaigns"):
        lines.append("| Winter | Entry -> Exit | Stocks | Sample Losers | **8-Day Beta-Neutral Net** |")
        lines.append("|---|---|---:|---|---:|")
        for c in s3["campaigns"]:
            lines.append(
                f"| `{c['winter']}` | `{c['entry']}` -> `{c['exit']}` | {c['count']} | `{', '.join(c['tickers_sample'])}` | **`{c['net_hedged_pct']:+.2f}%`** |"
            )
        lines.append("")

    s4 = eq["s4_supply_chain_5y"]
    ls4 = s4.get("long_short_5y") or {}
    lo4 = s4.get("retail_long_only_etf_hedged_5y") or {}
    lines.append("### S4 — 5-Year SEC Reg S-K Item 101 Customer–Supplier Lead-Lag (`2021->2026`)")
    lines.append(
        f"- **Long/Short (`|Z_cust| >= 1.35`):** `{ls4.get('trades', 0)}` trades, Win Rate `{ls4.get('win_rate_pct', 0):.1f}%`, "
        f"Mean 10d Net **`{ls4.get('mean_10d_net_bps', 0):+.1f} bps`**, Event Sharpe `{ls4.get('event_sharpe', 0):.2f}` (`DSR = {ls4.get('dsr_prob', 0):.3f}`)."
    )
    lines.append(
        f"- **Retail Long-Only Supplier + Short Sector ETF (`Z_cust >= +1.35`, zero small-cap borrow fees):** "
        f"`{lo4.get('trades', 0)}` trades, Win Rate `{lo4.get('win_rate_pct', 0):.1f}%`, "
        f"Mean 10d Net **`{lo4.get('mean_10d_net_bps', 0):+.1f} bps`**, Event Sharpe `{lo4.get('event_sharpe', 0):.2f}` (`DSR = {lo4.get('dsr_prob', 0):.3f}`)."
    )
    lines.append("")

    s5 = eq["s5_calendar_mandate_15y"]
    f15 = s5.get("full_15y_2011_2026") or {}
    r21 = s5.get("recent_regime_2021_2026") or {}
    lines.append("### S5 & S6 — Zero-Effort ETF Calendar Flows & Contango-Gated VRP (`2011->2026` vs `2021->2026`)")
    lines.append("| ETF Strategy (`2–4 bps` switch friction deducted) | 15y / 10y Net CAGR | Full Sharpe | Full MaxDD | **`2021–2026` Recent CAGR** | **`2021–2026` Sharpe** | **`2021–2026` MaxDD** |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for key, lbl in (
        ("s5a_tom_spy_plus_tbills", "S5a: Turn-of-Month `SPY` (`T-4..T+3`) + `BIL`"),
        ("s5b_tlt_monthend_plus_tbills", "S5b: Month-End `TLT` (`T-5..End`) + `BIL`"),
        ("benchmark_spy_buy_hold", "Benchmark: `SPY` Buy & Hold (100% Time)"),
        ("benchmark_bil_tbills", "Benchmark: `BIL` 1–3m T-Bills"),
    ):
        a = f15.get(key) or {}
        b = r21.get(key) or {}
        lines.append(
            f"| {lbl} | `{a.get('net_cagr_pct', 0):+.2f}%` | `{a.get('sharpe_annual', 0):.2f}` | `{a.get('max_drawdown_pct', 0):.2f}%` | "
            f"**`{b.get('net_cagr_pct', 0):+.2f}%`** | **`{b.get('sharpe_annual', 0):.2f}`** | `{b.get('max_drawdown_pct', 0):.2f}%` |"
        )
    s6 = eq["s6_vrp_contango_10y"]
    xy = s6.get("xyld_11y_option_write") or {}
    sv = s6.get("svol_5y_vix_short_carry") or {}
    if xy:
        ux, gx = xy["unconditional"], xy["contango_gated"]
        lines.append(
            f"| S6a: VIX Contango-Gated `XYLD` + `BIL` (`{xy['pct_time_in_vrp']:.0f}%` active vs Uncond `{ux['net_cagr_pct']:+.2f}%` / `{ux['max_drawdown_pct']:.1f}%` DD) | "
            f"`{gx.get('net_cagr_pct', 0):+.2f}%` | `{gx.get('sharpe_annual', 0):.2f}` | `{gx.get('max_drawdown_pct', 0):.2f}%` | — | — | — |"
        )
    if sv:
        us, gs = sv["unconditional"], sv["contango_gated"]
        lines.append(
            f"| S6b: VIX Contango-Gated `SVOL` + `BIL` (`2021–2026`, `{sv['pct_time_in_vrp']:.0f}%` active vs Uncond `{us['max_drawdown_pct']:.1f}%` DD) | "
            f"— | — | — | **`{gs.get('net_cagr_pct', 0):+.2f}%`** | **`{gs.get('sharpe_annual', 0):.2f}`** | `{gs.get('max_drawdown_pct', 0):.2f}%` |"
        )
    lines.append("")

    return "\n".join(lines) + "\n"


def run_full_strategy_shootout(
    client: BitemporalHttpClient,
    capital_usd: float = 50_000.0,
    output_dir: Path = DEFAULT_REPORTS_DIR,
) -> Dict[str, Any]:
    crypto_bt = run_crypto_carry_backtests(client)
    eq_bt = run_all_equity_and_etf_backtests(client, capital_usd=capital_usd)

    # Fresh Dec 5, 2026 live market scan across all 4 engines
    live_scan = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "capital_usd": capital_usd,
        "defi_amm_carry": run_defi_amm_carry_scan(client, capital_usd=capital_usd),
        "tax_loss_and_spinoffs": run_tax_loss_and_spinoff_scan(client, capital_usd=capital_usd),
        "prediction_parity": run_prediction_parity_scan(client, capital_usd=capital_usd),
        "supply_chain_leadlag": run_supply_chain_leadlag_scan(client, capital_usd=capital_usd),
    }

    # Assemble ranked leaderboard rows
    leaderboard: List[Dict[str, Any]] = []

    # S1 best major pool
    s1_pools = crypto_bt.get("s1_pathwise_clmm_perp") or {}
    if s1_pools:
        best_p_name, best_p = max(s1_pools.items(), key=lambda kv: kv[1]["sharpe_annual"])
        leaderboard.append({
            "name": f"S1: Delta-Hedged CLMM + Short Perp ({best_p_name.split()[0]} {best_p_name.split()[2]})",
            "window": "365d Pathwise (2025–2026)",
            "return_str": f"{best_p['net_cagr_pct']:+.2f}% CAGR",
            "sharpe": best_p["sharpe_annual"],
            "dsr": best_p["dsr_prob"],
            "max_dd_pct": best_p["max_drawdown_pct"],
            "access": "On-Chain Wallet + Perp DEX (Daily/Bot Rebal)",
            "verdict": "DEPLOYABLE" if best_p["net_cagr_pct"] > 10.0 and best_p["max_drawdown_pct"] > -15.0 else "HIGH-GAMMA RISK",
        })

    # S2 Regime-Gated Spot-Perp Carry
    s2_rg = (crypto_bt.get("s2_pure_spot_perp_carry") or {}).get("regime_gated_carry_plus_tbills") or {}
    if s2_rg:
        leaderboard.append({
            "name": "S2: Pure 1:1 Spot-Perp Funding Harvest + T-Bill Gate",
            "window": "365d Hourly (2025–2026)",
            "return_str": f"{s2_rg['net_cagr_pct']:+.2f}% CAGR",
            "sharpe": s2_rg["sharpe_annual"],
            "dsr": s2_rg["dsr_prob"],
            "max_dd_pct": s2_rg["max_drawdown_pct"],
            "access": "Zero-LVR Spot + Perp / CME Micro (Weekly Check)",
            "verdict": "TIER 1 CORE" if s2_rg["sharpe_annual"] >= 1.5 else "TIER 2 SLEEVE",
        })

    # S3 10-Winter Turn-of-Year TLH + T-Bills
    s3 = eq_bt["s3_decade_tlh_10w"]
    slv3 = s3.get("full_year_tbill_plus_tlh_sleeve") or {}
    if slv3:
        leaderboard.append({
            "name": "S3: Turn-of-Year Tax-Loss Reversal (`Dec 27->Jan 9`) + `BIL`",
            "window": f"10 Winters ({s3['winters_tested']}w, 2016–2026)",
            "return_str": f"{slv3['net_cagr_pct']:+.2f}% CAGR ({s3['struct_dec27_mean_8d_net_pct']:+.2f}%/8d)",
            "sharpe": slv3["sharpe_annual"],
            "dsr": slv3["dsr_prob"],
            "max_dd_pct": slv3["max_drawdown_pct"],
            "access": "100% US Brokerage (8 Days/Yr Active)",
            "verdict": "TIER 1 SEASONAL" if s3["struct_dec27_mean_8d_net_pct"] > 1.5 else "MARGINAL",
        })

    # S4 Supply-Chain Lead-Lag
    lo4 = (eq_bt["s4_supply_chain_5y"] or {}).get("retail_long_only_etf_hedged_5y") or {}
    if lo4:
        leaderboard.append({
            "name": "S4: SEC Item 101 Customer–Supplier Lead-Lag (Long + ETF Hedge)",
            "window": f"5y Events ({lo4['trades']} trades, 2021–2026)",
            "return_str": f"{lo4['mean_10d_net_bps']:+.0f} bps / 10d trade",
            "sharpe": lo4["event_sharpe"],
            "dsr": lo4["dsr_prob"],
            "max_dd_pct": lo4["worst_trade_pct"],
            "access": "100% US Brokerage (Weekly Scan)",
            "verdict": "TIER 2 TACTICAL" if lo4["mean_10d_net_bps"] > 40 else "WATCHLIST ONLY",
        })

    # S5a Turn-of-Month Payroll Flow
    s5a_rec = ((eq_bt["s5_calendar_mandate_15y"] or {}).get("recent_regime_2021_2026") or {}).get("s5a_tom_spy_plus_tbills") or {}
    if s5a_rec:
        leaderboard.append({
            "name": "S5a: Turn-of-Month 401(k)/Payroll Flow (`SPY` `T-4..T+3` + `BIL`)",
            "window": "15y & 2021–2026 OOS",
            "return_str": f"{s5a_rec['net_cagr_pct']:+.2f}% CAGR (2021–26)",
            "sharpe": s5a_rec["sharpe_annual"],
            "dsr": s5a_rec["dsr_prob"],
            "max_dd_pct": s5a_rec["max_drawdown_pct"],
            "access": "100% US IRA / Brokerage (2 Trades/Mo)",
            "verdict": "TIER 1 CORE" if s5a_rec["sharpe_annual"] >= 0.85 else "TIER 2 CORE",
        })

    # S5b Month-End TLT Duration Extension
    s5b_rec = ((eq_bt["s5_calendar_mandate_15y"] or {}).get("recent_regime_2021_2026") or {}).get("s5b_tlt_monthend_plus_tbills") or {}
    if s5b_rec:
        leaderboard.append({
            "name": "S5b: Bond Month-End Duration Flow (`TLT` `T-5..End` + `BIL`)",
            "window": "15y & 2021–2026 OOS",
            "return_str": f"{s5b_rec['net_cagr_pct']:+.2f}% CAGR (2021–26)",
            "sharpe": s5b_rec["sharpe_annual"],
            "dsr": s5b_rec["dsr_prob"],
            "max_dd_pct": s5b_rec["max_drawdown_pct"],
            "access": "100% US IRA / Brokerage (2 Trades/Mo)",
            "verdict": "TIER 2 DIVERSIFIER" if s5b_rec["net_cagr_pct"] > 3.5 else "REJECT (RATE REGIME)",
        })

    # S6b VIX Contango-Gated SVOL VRP
    sv_obj = (eq_bt["s6_vrp_contango_10y"] or {}).get("svol_5y_vix_short_carry") or {}
    s6_rec = sv_obj.get("contango_gated") or {}
    if s6_rec:
        leaderboard.append({
            "name": "S6: VIX Contango-Gated Volatility Carry (`SVOL` + `BIL`)",
            "window": "5.5y OOS (2021–2026)",
            "return_str": f"{s6_rec['net_cagr_pct']:+.2f}% CAGR",
            "sharpe": s6_rec["sharpe_annual"],
            "dsr": s6_rec["dsr_prob"],
            "max_dd_pct": s6_rec["max_drawdown_pct"],
            "access": "100% US IRA / Brokerage (1-Day Lag VIX Gate)",
            "verdict": "TIER 1 CORE" if s6_rec["sharpe_annual"] >= 0.55 else "TIER 2 SLEEVE",
        })

    leaderboard.sort(key=lambda r: r["sharpe"], reverse=True)

    bundle = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "capital_usd": capital_usd,
        "leaderboard": leaderboard,
        "crypto_backtests": crypto_bt,
        "equity_etf_backtests": eq_bt,
        "live_dec5_scan": live_scan,
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "strategy_shootout_2026.json").write_text(json.dumps(bundle, indent=2), encoding="utf-8")
    (output_dir / "strategy_shootout_2026.md").write_text(render_shootout_markdown(bundle), encoding="utf-8")
    return bundle
