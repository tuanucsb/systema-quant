# Track A Structural Alpha Engine (`track_a_engine`)

Friction-honest discovery scanners, point-in-time walk-forward backtesters, and a SQLite paper shadow desk for the solo/boutique **Track A** strategies in [Systema Mercatuum](https://tuanucsb.github.io/systema-quant/).

All scanners query **live public market endpoints with zero API keys required**, enforce native OS Keychain TLS (`truststore`), cache responses in a **bitemporal SQLite store** (`effective_ts` vs. `assertion_ts`), and deduct real execution frictions before recommending any trade.

## Strategies Implemented

1. **Track A #01 — Delta-Hedged Concentrated DEX LP + Hyperliquid Short-Perp Carry (`scanners/defi_amm_carry.py`)**
   - Pulls live spot-stable CLMM fee yields (`DeFiLlama`), live hourly perpetual funding rates (`Hyperliquid`), and 30-day realized volatility ($\sqrt{365}$) from Hyperliquid daily bars.
   - Deducts concentrated **Loss-Versus-Rebalancing** ($\text{LVR} = \frac{1}{8}\sigma^2 c_{\text{tick}}$) and Leland/Whalley–Wilmott no-trade-band rebalance drag, ranking positive market-neutral carry vaults and explicitly rejecting high-APY LVR traps.
2. **Track A #03 — December Tax-Loss Harvesting Reversal & SEC Form 10-12B Spin-Offs (`scanners/tax_loss_and_spinoffs.py`)**
   - Runs a 5-winter point-in-time walk-forward backtest (`Dec 12` signal $\to$ `Dec 15` entry $\to$ `Jan 12` exit) hedged beta-neutral against `IWM` with round-trip half-spread + $2\times \sqrt{Q/V}$ market impact deducted and Bailey–López de Prado **Deflated Sharpe Ratio (`DSR`)** verification.
   - Generates the live **December 2026** small/mid-cap TLH basket (exact share counts, `IWM` short hedge shares, and solo capacity ceiling $C^*$) plus live SEC EDGAR `10-12B` corporate spin-off filings.
3. **Track A #06 — Prediction-Market Parity & Deribit Options Digital RV (`scanners/prediction_parity.py`)**
   - Scans `Polymarket` (`negRisk` multi-outcome events) and `Kalshi` v2 brackets, enforcing the mathematical asymmetry between **Buy-All-YES** (requires strict partition exhaustiveness) and **Buy-All-NO / Mint-Sell-YES** (requires only mutual exclusivity), net of Kalshi's quadratic taker fee $\lceil 0.07 \cdot C \cdot P(1-P)\cdot 100\rceil$ and SOFR collateral lockup.
   - Builds live **Deribit** `BTC` & `ETH` Breeden–Litzenberger call-spread digital probability ladders and rejects path-dependent one-touch barrier contracts (`"reach/touch"`).
4. **Track A #05 — SEC Reg S-K Item 101 Customer–Supplier Lead-Lag (`scanners/supply_chain_leadlag.py`)**
   - Monitors 19 disclosed major customer–supplier revenue links (`AAPL -> CRUS/SWKS/QRVO`, `AMAT/LRCX -> UCTT/ICHR`, `BA -> HXL/ATRO`, `WMT -> CENT`, etc.), pairing a 2-year non-overlapping 10-day event backtest with live sector-ETF-hedged underreaction signals.

## Quickstart (via `uv`)

```bash
# 1. Run unit tests
uv run --project track_a_engine --extra dev pytest

# 2. Run all 4 live scanners for a $50,000 account and log paper trades
uv run --project track_a_engine track-a scan-all --capital 50000 --record-paper

# 3. Mark open paper shadow positions to market
uv run --project track_a_engine track-a paper-status --mark
```

Reports are written to `track_a_engine/reports/latest_track_a_scan.md` and `latest_track_a_scan.json`.
