# -*- coding: utf-8 -*-
"""CLI Orchestrator & Markdown/JSON Report Generator for Systema Mercatuum Track A Engine."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from track_a_engine.core.http_bitemporal import BitemporalHttpClient
from track_a_engine.ledger.paper_desk import PaperShadowDesk
from track_a_engine.scanners.defi_amm_carry import run_defi_amm_carry_scan
from track_a_engine.scanners.prediction_parity import run_prediction_parity_scan
from track_a_engine.scanners.supply_chain_leadlag import run_supply_chain_leadlag_scan
from track_a_engine.scanners.tax_loss_and_spinoffs import run_tax_loss_and_spinoff_scan
from track_a_engine.shootout import run_full_strategy_shootout

DEFAULT_REPORTS_DIR = Path(__file__).resolve().parents[2] / "reports"


def render_markdown_report(bundle: Dict[str, Any]) -> str:
    """Format a friction-honest executive Markdown report from live Track A scanner outputs."""
    lines: List[str] = []
    cap = float(bundle.get("capital_usd") or 50_000.0)
    lines.append("# Systema Mercatuum — Track A Live Structural Alpha Scan")
    lines.append(f"- **Generated UTC:** `{bundle.get('generated_utc')}`")
    lines.append(f"- **Reference Capital Base:** `${cap:,.0f}` (Quarter-Kelly capped, exact venue fees, LVR & $\\sqrt{{Q/V}}$ impact deducted)")
    lines.append("")

    # Section 1: DeFi Delta-Hedged AMM + Perp Carry
    if "defi_amm_carry" in bundle:
        amm = bundle["defi_amm_carry"]
        lines.append("## 1. Track A #01 — Delta-Hedged Concentrated DEX LP + Hyperliquid Short-Perp Carry")
        lines.append(
            f"Evaluated **{amm.get('pools_evaluated', 0)}** live spot-stable CLMM pools (`TVL >= $1.5M`) paired 1:1 against "
            "live Hyperliquid perpetuals, matching **30-day organic swap fee APR** (`apyMean30d`, outlier-damped toward long-run `mu`) "
            "against **30-day realized annualized volatility** ($\\sqrt{365}$) to deduct exact concentrated LVR ($\\frac{1}{8}\\sigma^2 c_{\\text{tick}}$) and Leland rebalance drag."
        )
        lines.append("")
        vaults = amm.get("actionable_vaults") or []
        if vaults:
            lines.append("| Chain / DEX | Pool (Tier) | Pool TVL | 30d Organic Fee | HL Perp Fund | 30d Real Vol | LVR + Rebal | **Net Neutral APR** | v4 Hook APR | 0.25x Kelly |")
            lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
            for v in vaults[:8]:
                bleed = float(v["lvr_bleed_apr_pct"]) + float(v["rebalance_drag_apr_pct"])
                lines.append(
                    f"| {v['chain']} `{v['project']}` | `{v['symbol']}` (`{v['fee_tier_meta']}`) | ${v['tvl_usd']:,.0f} | "
                    f"{v['sustained_30d_fee_apr_pct']:.1f}% | {v['hl_funding_apr_pct']:+.1f}% | {v['realized_vol_30d_pct']:.1f}% | "
                    f"-{bleed:.1f}% | **{v['net_neutral_apr_pct']:+.2f}%** | {v['v4_hook_net_apr_pct']:+.2f}% | "
                    f"${v['suggested_vault_usd']:,.0f} |"
                )
        else:
            lines.append("> **No pools cleared the +2.5% post-LVR excess spread over 4.5% SOFR today.**")
        lines.append("")

        traps = amm.get("flagged_lvr_traps") or []
        if traps:
            lines.append("### Rejected LVR Convexity Traps (Flashy 24h Headline APY, Negative Sustained Net Carry)")
            for t in traps[:4]:
                lines.append(
                    f"- **REJECT `{t['chain']} {t['project']} {t['symbol']} ({t['fee_tier_meta']})`:** "
                    f"24h Fee `{t['fee_apr_24h_pct']:.1f}%` (30d Mean `{t['sustained_30d_fee_apr_pct']:.1f}%`) "
                    f"is overwhelmed by `-{t['lvr_bleed_apr_pct']:.1f}%` LVR bleed (`30d Vol = {t['realized_vol_30d_pct']:.1f}%`) "
                    f"-> **True Net APR = `{t['net_neutral_apr_pct']:+.2f}%`**."
                )
            lines.append("")

    # Section 2: December Tax-Loss Harvesting & Spin-Offs
    if "tax_loss_and_spinoffs" in bundle:
        tlh_mod = bundle["tax_loss_and_spinoffs"]
        wf = tlh_mod.get("walk_forward_backtest_5y") or {}
        dsr = wf.get("active_window_dsr") or {}
        lines.append("## 2. Track A #03 — Turn-of-Year Tax-Loss Harvesting Reversal & SEC Spin-Offs")
        lines.append(
            f"- **Critical Microstructure Finding:** Naive early entry (`Dec 15 -> Jan 12`) returned **`{wf.get('naive_dec15_mean_net_pct', 0):+.2f}%/winter`** "
            "because automated direct-indexing / SMA tax-loss harvesting liquidates losers straight through `Dec 26`."
        )
        lines.append(
            f"- **Refined Turn-of-Year Walk-Forward (`Dec 27 -> Jan 09`, Unexhausted Dec MTD `< IWM`, Beta-Neutral vs `IWM`):** "
            f"Win Rate **`{wf.get('win_rate_pct', 0):.1f}%`** ({wf.get('campaigns_tested', 0)} winters), "
            f"Mean 8-Trading-Day Net **`{wf.get('mean_campaign_net_return_pct', 0):+.2f}%`**, "
            f"Cumulative Net **`{wf.get('cumulative_net_return_pct', 0):+.2f}%`**, "
            f"Active-Window Sharpe **`{dsr.get('sr_annual', 0):.2f}`** (`DSR = {dsr.get('dsr_prob', 0):.3f}` at `N=12` trials)."
        )
        lines.append("")
        if wf.get("campaigns"):
            lines.append("| Winter | Entry -> Exit | Basket | Avg YTD Drop | Long Leg | `IWM` Bench | Friction | **Net Beta-Hedged Return** |")
            lines.append("|---|---|---:|---:|---:|---:|---:|---:|")
            for c in wf["campaigns"]:
                lines.append(
                    f"| `{c['winter']}` | `{c['entry_date']}` -> `{c['exit_date']}` | {c['basket_count']} | "
                    f"{c['avg_ytd_drop_pct']:.1f}% | {c['long_leg_return_pct']:+.2f}% | {c['iwm_return_pct']:+.2f}% | "
                    f"-{c['friction_deducted_bps']:.1f} bps | **{c['net_hedged_return_pct']:+.2f}%** |"
                )
            lines.append("")

        live = tlh_mod.get("live_dec2026_tlh_basket") or {}
        cands = live.get("candidates") or []
        hedge = live.get("iwm_hedge") or {}
        lines.append(f"### Pre-Staged December 26–28, 2026 Basket (As of `{live.get('as_of_date')}`)")
        lines.append(f"- **Execution Gate:** {live.get('execution_schedule')}")
        lines.append(
            f"- **Target Dec 27 Sleeve:** **`${live.get('target_dec27_long_usd', 0):,.0f}`** long basket vs "
            f"**Short `{hedge.get('target_short_shares', 0)}` shares of `IWM`** (`${hedge.get('target_short_notional_usd', 0):,.0f}` at `${hedge.get('latest_price', 0):.2f}`, $\\beta = {hedge.get('portfolio_beta', 1.0):.2f}$)."
        )
        lines.append("")
        if cands:
            lines.append("| Ticker | Price | 2026 YTD | Dec MTD vs `IWM` | 20d ADV | $\\beta_{\\text{IWM}}$ | RT Friction | **Exp Net** | Target Dec 27 Leg | Gate Status |")
            lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
            for c in cands:
                lines.append(
                    f"| **`{c['symbol']}`** | ${c['raw_price']:.2f} | {c['ytd_return_pct']:.1f}% | {c['dec_mtd_vs_iwm_pct']:+.2f}% | "
                    f"${c['adv_20d_usd']:,.0f} | {c['iwm_beta']:.2f} | {c['roundtrip_friction_bps']:.1f} bps | "
                    f"**+{c['expected_net_rebound_bps']:.0f} bps** | {c['target_dec27_shares']} sh (${c['target_dec27_usd']:,.0f}) | `{c['entry_gate_status']}` |"
                )
            lines.append("")

        spins = tlh_mod.get("recent_sec_form10_spinoffs") or []
        if spins:
            lines.append("### Recent SEC EDGAR Form 10-12B Corporate Spin-Off Registrations")
            for s in spins[:6]:
                lines.append(f"- **`{s['filing_date']}` (`{s['form']}`)** — {s['entity']} ([SEC Filing]({s['sec_filing_url']}))")
            lines.append("")

    # Section 3: Prediction Markets & Deribit Digital RV
    if "prediction_parity" in bundle:
        pred = bundle["prediction_parity"]
        lines.append("## 3. Track A #06 — Prediction-Market Parity & Exact-Horizon Deribit Digital RV")
        arbs = pred.get("actionable_dutch_books") or []
        if arbs:
            lines.append("### Taker-Executable Multi-Outcome Arbitrages")
            for a in arbs:
                lines.append(f"- **`{a['venue']} {a['arb_type']}` — {a['title']}:** Net Taker `${a['net_taker_profit_per_dollar']:+.4f}` (`{a['annualized_net_apr_pct']:+.1f}%` APR).")
            lines.append("")
        else:
            lines.append(
                "> **Zero instant Taker Dutch-books open after 2026 dynamic category taker fees (`sports_fees_v3 = 5% P(1-P)`, `politics = 5% P(1-P)`, `crypto/econ = 1% P(1-P)`).** "
                "Naive 0%-fee bots lose money crossing these spreads, whereas **Passive Makers (`takerOnly: True`, $0 fee + 15–25% fee rebate)** capture positive NegRisk over-rounds:"
            )
            lines.append("")

        makers = pred.get("maker_only_overrounds") or []
        if makers:
            lines.append("### Passive Maker-Only NegRisk Over-Round Opportunities (`NegRiskAdapter.convertPositions`)")
            lines.append("| Venue | Event | Active Bid Legs | `sum(bestBid)` | Taker Fee Trap | **Taker Net/$1** | **Passive Maker Net/$1** | Min Bucket Liq |")
            lines.append("|---|---|---:|---:|---:|---:|---:|---:|")
            for m in makers:
                sum_bid = 2.0 - float(m["gross_cost_per_payout"])
                lines.append(
                    f"| {m['venue']} | {m['title'][:48]} | {m['bucket_count']} | `${sum_bid:.4f}` | "
                    f"`-${m['taker_fees_per_payout']:.4f}` | `${m['net_taker_profit_per_dollar']:+.4f}` | "
                    f"**`${m['net_maker_profit_per_dollar']:+.4f}`** (+rebate) | ${m['min_bucket_liquidity_usd']:,.0f} |"
                )
            lines.append("")

        traps = pred.get("rejected_non_exhaustive_traps") or []
        if traps:
            lines.append("### Rejected Non-Exhaustive 'False Dutch-Book' Traps")
            for t in traps[:4]:
                lines.append(
                    f"- **TRAP REJECTED (`{t['venue']}` — {t['title'][:58]}):** {t['bucket_count']} listed YES asks sum to "
                    f"`${t['gross_cost_per_payout']:.4f}`, but partition omits catch-all `'Other'` outcome!"
                )
            lines.append("")

        rv = pred.get("crypto_digital_rv_matches") or []
        if rv:
            lines.append("### Exact-Horizon Interpolated Deribit Digital vs. Prediction Market Matches")
            lines.append("| Venue | Contract (`endDate` UTC) | Horizon | Pred Bid/Ask | Taker Fee | Deribit Exact-Horizon Digital (`Bracket`) | Verdict | **Net Edge** | 0.25x Kelly |")
            lines.append("|---|---|---:|---:|---:|---|---|---:|---:|")
            for m in rv[:8]:
                fee_used = m["pred_taker_fee_yes"] if m["recommended_side"] == "BUY_PRED_YES" else m["pred_taker_fee_no"]
                lines.append(
                    f"| {m['venue']} | {m['market_title'][:48]} | {m['days_to_expiry']:.2f}d | "
                    f"`{m['pred_yes_bid']:.3f}/{m['pred_yes_ask']:.3f}` | `${fee_used:.4f}` | "
                    f"`{m['deribit_prob_bid']:.3f}..{m['deribit_prob_ask']:.3f}` (Mid `{m['deribit_prob_mid']:.3f}`, `{m['deribit_bracket_expiries']}`) | "
                    f"**`{m['recommended_side']}`** | **{m['net_edge_bps']:+.0f} bps** | ${m['suggested_usd']:,.0f} |"
                )
            lines.append("")

    # Section 4: Supply-Chain Lead-Lag
    if "supply_chain_leadlag" in bundle:
        sc = bundle["supply_chain_leadlag"]
        wf2 = sc.get("walk_forward_2y_events") or {}
        dsr2 = wf2.get("dsr_metrics") or {}
        lines.append("## 4. Track A #05 — SEC Reg S-K Item 101 Customer–Supplier Lead-Lag")
        lines.append(
            f"- **2-Year Point-in-Time Event Verification ({sc.get('pairs_monitored', 0)} Disclosed Links, $|Z_{{\\text{{cust}}}}| \\ge 1.25$):** "
            f"**`{wf2.get('total_triggered_trades', 0)}`** non-overlapping 10d trades, Hit Rate **`{wf2.get('hit_rate_pct', 0):.1f}%`**, "
            f"Mean 10d Net **`{wf2.get('mean_10d_net_bps', 0):+.1f} bps`**, Event-Time Sharpe **`{dsr2.get('sr_annual', 0):.2f}`** (`DSR = {dsr2.get('dsr_prob', 0):.3f}`)."
        )
        lines.append("")
        sigs = sc.get("actionable_signals") or []
        if sigs:
            lines.append("| Customer -> Supplier | Hedge ETF | Rev Share | Cust 10d Ex ($Z$) | Sup 10d Ex ($Z$) | Trade Direction | **Exp 10d Net** | 0.25x Kelly Size |")
            lines.append("|---|---|---:|---:|---:|---|---:|---:|")
            for s in sigs:
                lines.append(
                    f"| **`{s['customer']}` -> `{s['supplier']}`** | `{s['sector_etf']}` | {s['rev_share_pct']:.0f}% | "
                    f"{s['cust_10d_excess_pct']:+.2f}% (`{s['cust_z_score']:+.2f}`) | {s['sup_10d_excess_pct']:+.2f}% (`{s['sup_z_score']:+.2f}`) | "
                    f"`{s['direction']}` | **+{s['expected_net_10d_bps']:.0f} bps** | ${s['suggested_notional_usd']:,.0f} |"
                )
        else:
            lines.append("> **No customer-supplier pair exceeded $|Z_{\\text{cust}}| \\ge 1.15$ with $>25\\text{ bps}$ post-friction gap today.**")
        lines.append("")

    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(prog="track-a", description="Systema Mercatuum Track A Live Structural Alpha Engine")
    sub = parser.add_subparsers(dest="cmd", required=True)

    for cmd_name, help_txt in (
        ("shootout", "Run 7-strategy multi-year empirical shootout (2011-2026) + live Dec 2026 scan"),
        ("scan-all", "Run all 4 Track A live scanners, backtesters, and generate Markdown/JSON report"),
        ("scan-pred", "Run Prediction-Market Parity + Exact-Horizon Deribit Digital RV scan"),
        ("scan-amm", "Run Delta-Hedged DeFi CLMM + Hyperliquid Perp Funding vs LVR scan"),
        ("scan-tlh", "Run 5y Walk-Forward Tax-Loss Backtest, Dec 2026 Staged Basket & SEC Spin-Offs"),
        ("scan-supply", "Run SEC Item 101 Customer-Supplier Lead-Lag scan"),
    ):
        p = sub.add_parser(cmd_name, help=help_txt)
        p.add_argument("--capital", type=float, default=50_000.0, help="Portfolio capital in USD (default: 50000)")
        p.add_argument("--record-paper", action="store_true", help="Log actionable/staged signals into SQLite shadow book")
        p.add_argument("--output-dir", type=Path, default=DEFAULT_REPORTS_DIR, help="Directory for JSON/MD reports")

    p_paper = sub.add_parser("paper-status", help="Inspect SQLite shadow paper-trading book & mark equities to market")
    p_paper.add_argument("--mark", action="store_true", help="Fetch latest equity/ETF prices to update unrealized P&L")

    args = parser.parse_args()
    client = BitemporalHttpClient()
    desk = PaperShadowDesk()

    if args.cmd == "paper-status":
        if args.mark:
            upd = desk.mark_equities_to_market(client)
            print(f"Marked {upd} open equity/ETF paper positions to market.")
        positions = desk.list_positions()
        print(f"Total Shadow Paper Positions: {len(positions)}")
        for pos in positions:
            print(
                f"  [{pos['opened_date']} | {pos['status']:<12}] {pos['strategy']:<22} {pos['instrument']:<32} "
                f"{pos['side']:<24} ${pos['notional_usd']:>8,.2f} | Exp={pos['expected_edge']:+.1f} {pos['edge_unit']} | "
                f"PnL=${pos['unrealized_pnl_usd']:+.2f}"
            )
        return

    cap = float(args.capital)
    if args.cmd == "shootout":
        print("Running 7-Strategy Multi-Year Empirical Shootout (2011-2026) + Live Dec 2026 Scan...")
        out_b = run_full_strategy_shootout(client, capital_usd=cap, output_dir=args.output_dir)
        if args.record_paper and "live_dec5_scan" in out_b:
            added = desk.record_from_scan(out_b["live_dec5_scan"])
            print(f"Recorded {added} new positions into SQLite Shadow Book.")
        print(f"Saved Shootout Report -> {args.output_dir / 'strategy_shootout_2026.md'}")
        return

    bundle: Dict[str, Any] = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "capital_usd": cap,
    }

    if args.cmd in ("scan-all", "scan-amm"):
        print("[1/4] Scanning DeFiLlama CLMM Pools + Hyperliquid Perp Funding & 30d Realized Vol...")
        bundle["defi_amm_carry"] = run_defi_amm_carry_scan(client, capital_usd=cap)
    if args.cmd in ("scan-all", "scan-tlh"):
        print("[2/4] Running 5-Winter Walk-Forward TLH Backtest, Dec 2026 Staged Basket & SEC Form 10-12B Spin-Offs...")
        bundle["tax_loss_and_spinoffs"] = run_tax_loss_and_spinoff_scan(client, capital_usd=cap)
    if args.cmd in ("scan-all", "scan-pred"):
        print("[3/4] Scanning Polymarket 2026 Fee-Adjusted NegRisk, Kalshi v2 & Exact-Horizon Deribit Surface...")
        bundle["prediction_parity"] = run_prediction_parity_scan(client, capital_usd=cap)
    if args.cmd in ("scan-all", "scan-supply"):
        print("[4/4] Running SEC Reg S-K Item 101 Customer-Supplier Lead-Lag Scanner...")
        bundle["supply_chain_leadlag"] = run_supply_chain_leadlag_scan(client, capital_usd=cap)

    out_dir: Path = args.output_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "latest_track_a_scan.json"
    md_path = out_dir / "latest_track_a_scan.md"

    json_path.write_text(json.dumps(bundle, indent=2), encoding="utf-8")
    md_report = render_markdown_report(bundle)
    md_path.write_text(md_report, encoding="utf-8")

    if args.record_paper:
        added = desk.record_from_scan(bundle)
        print(f"Recorded {added} new actionable/staged positions into SQLite Shadow Book ({desk.db_path}).")

    print(f"Saved JSON report -> {json_path}")
    print(f"Saved Markdown report -> {md_path}")


if __name__ == "__main__":
    main()
