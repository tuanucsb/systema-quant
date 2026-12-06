# Systema Mercatuum — Empirical Strategy Shootout & Money-Making Playbook
- **Executed UTC:** `2026-12-06T01:00:32.242581+00:00`
- **Reference Capital:** `$50,000` (All figures **NET** of real spreads, venue fees, $\sqrt{Q/V}$ impact, LVR, and 1-bar execution delay; `DSR` penalized for `N=20` trials)

## 1. Head-to-Head Empirical Backtest Leaderboard
| Strategy | Backtest Window | Realized Net CAGR / Mean | Ann. Sharpe | `DSR` (`N=20`) | Max Drawdown | Effort & Venue Access | Verdict |
|---|---|---:|---:|---:|---:|---|---|
| **S1: Delta-Hedged CLMM + Short Perp (Base WETH-USDC)** | `365d Pathwise (2025–2026)` | **+13.91% CAGR** | `1.75` | `0.425` | `-2.60%` | On-Chain Wallet + Perp DEX (Daily/Bot Rebal) | **DEPLOYABLE** |
| **S3: Turn-of-Year Tax-Loss Reversal (`Dec 27->Jan 9`) + `BIL`** | `10 Winters (9w, 2016–2026)` | **+3.72% CAGR (+2.11%/8d)** | `0.44` | `0.325` | `-12.95%` | 100% US Brokerage (8 Days/Yr Active) | **TIER 1 SEASONAL** |
| **S5a: Turn-of-Month 401(k)/Payroll Flow (`SPY` `T-4..T+3` + `BIL`)** | `15y & 2021–2026 OOS` | **+6.58% CAGR (2021–26)** | `0.40` | `0.176` | `-13.85%` | 100% US IRA / Brokerage (2 Trades/Mo) | **TIER 2 CORE** |
| **S5b: Bond Month-End Duration Flow (`TLT` `T-5..End` + `BIL`)** | `15y & 2021–2026 OOS` | **+5.39% CAGR (2021–26)** | `0.34` | `0.140` | `-6.23%` | 100% US IRA / Brokerage (2 Trades/Mo) | **TIER 2 DIVERSIFIER** |
| **S4: SEC Item 101 Customer–Supplier Lead-Lag (Long + ETF Hedge)** | `5y Events (154 trades, 2021–2026)` | **+59 bps / 10d trade** | `0.33` | `0.132` | `-31.95%` | 100% US Brokerage (Weekly Scan) | **TIER 2 TACTICAL** |
| **S6: VIX Contango-Gated Volatility Carry (`SVOL` + `BIL`)** | `5.5y OOS (2021–2026)` | **+2.10% CAGR** | `-0.03` | `0.024` | `-18.89%` | 100% US IRA / Brokerage (1-Day Lag VIX Gate) | **TIER 2 SLEEVE** |
| **S2: Pure 1:1 Spot-Perp Funding Harvest + T-Bill Gate** | `365d Hourly (2025–2026)` | **+3.77% CAGR** | `-4.74` | `0.000` | `-0.04%` | Zero-LVR Spot + Perp / CME Micro (Weekly Check) | **TIER 2 SLEEVE** |

## 2. On-Chain / Crypto Carry Deep Dive (365d Pathwise + Live Dec 3–5 `-28%` Crash Stress Test)
### S1 — Pathwise Delta-Hedged Concentrated DEX LP + Short-Perp Simulation (`±18%` Tight Active Range)
| Pool | Days | 365d Net Return | Net CAGR | Sharpe | Max DD | **Dec 2–5 `-28%` Crash 4d P&L** | Range Resets | Fee / Fund / Rebal Attribution |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `Base uniswap-v3 WETH-USDC (0.3%)` | 331 | `+12.54%` | **`+13.91%`** | `1.75` | `-2.60%` | **`+0.19%`** | 9 | `+51.4%` / `+1.7%` / `-1.7%` |
| `Arbitrum uniswap-v3 WETH-USDC (0.05%)` | 364 | `-15.83%` | **`-15.87%`** | `-4.52` | `-16.26%` | **`-1.73%`** | 9 | `+18.0%` / `+1.6%` / `-1.5%` |
| `Solana orca-dex SOL-USDC` | 364 | `+5.43%` | **`+5.45%`** | `0.19` | `-4.79%` | **`-1.89%`** | 9 | `+45.4%` / `+0.4%` / `-1.7%` |
| `Ethereum uniswap-v3 WBTC-USDT (0.05%)` | 364 | `-5.19%` | **`-5.21%`** | `-2.64` | `-6.40%` | **`-3.51%`** | 7 | `+15.8%` / `+1.8%` / `-1.2%` |

### S2 — Pure 1:1 Spot + Short-Perp Basis Harvest (Zero-LVR, Zero-Gamma)
- **365d Raw Coin Annualized Funding Rates:** `{"BTC": 5.7, "ETH": 6.05, "SOL": 1.22, "DOGE": 5.44}`
- **Static Always-On Majors (`65%` Spot + `35%` Margin):** Net CAGR **`+2.79%`**, Sharpe **`-7.92`**, MaxDD **`-0.40%`**, Dec 2–5 Crash 4d P&L **`+0.05%`**.
- **72h Regime-Gated Carry + `4.5%` T-Bill Rotation (`14 bps` switch cost deducted):** Net CAGR **`+3.77%`**, Sharpe **`-4.74`** (`DSR = 0.000`), MaxDD **`-0.04%`**, Dec 2–5 Crash 4d P&L **`+0.04%`** (`82.5%` days active).

## 3. US Equities & ETFs (100% Standard US Brokerage / IRA Accessible)
### S3 — 10-Winter Turn-of-Year Tax-Loss Harvesting (`2016->2026`, `130` Cross-Sector Stocks)
- **10-Decade Naive Early Entry (`Dec 15 -> Jan 12`):** Mean **`+3.18%/winter`** (steps in front of institutional/SMA December tax selling).
- **10-Decade Structural Settlement Entry (`Dec 27 -> Jan 09`, Unexhausted Dec MTD `< IWM`):** **`9`** winters tested, Win Rate **`77.8%`**, Mean 8-Day Beta-Hedged Net **`+2.11%`** (Best: `+8.88%`, Worst: `-5.54%`).
- **Full-Year Standalone Sleeve (`BIL` T-Bills 11.5 Months + 8-Day Hedged TLH):** 10y Net CAGR **`+3.72%`**, Vol **`3.64%`**, Sharpe **`0.44`** (`DSR = 0.325`), MaxDD **`-12.95%`**.

| Winter | Entry -> Exit | Stocks | Sample Losers | **8-Day Beta-Neutral Net** |
|---|---|---:|---|---:|
| `2016->2017` | `2016-12-27` -> `2017-01-09` | 5 | `SEDG, ANF, HALO, CROX, SYNA` | **`+8.88%`** |
| `2017->2018` | `2017-12-27` -> `2018-01-09` | 5 | `VECO, RRC, CHRD, RIG, FN` | **`+4.98%`** |
| `2018->2019` | `2018-12-27` -> `2019-01-09` | 10 | `UCTT, THO, SPB, PTEN, OZK` | **`+4.82%`** |
| `2020->2021` | `2020-12-28` -> `2021-01-11` | 5 | `ATRO, HP, HXL, GIII, PLAB` | **`-4.29%`** |
| `2021->2022` | `2021-12-27` -> `2022-01-10` | 6 | `ARRY, CDE, RUN, RNG, NVCR` | **`-5.54%`** |
| `2022->2023` | `2022-12-27` -> `2023-01-09` | 10 | `ASAN, TREX, SYNA, WWW, BILL` | **`+3.71%`** |
| `2023->2024` | `2023-12-27` -> `2024-01-09` | 10 | `NVCR, FHN, ICUI, CMP, SHLS` | **`+0.05%`** |
| `2024->2025` | `2024-12-27` -> `2025-01-10` | 10 | `AMN, ARRY, CMP, HELE, RUN` | **`+2.10%`** |
| `2025->2026` | `2025-12-29` -> `2026-01-09` | 9 | `OXM, SM, FIVN, TREX, CRI` | **`+4.29%`** |

### S4 — 5-Year SEC Reg S-K Item 101 Customer–Supplier Lead-Lag (`2021->2026`)
- **Long/Short (`|Z_cust| >= 1.35`):** `277` trades, Win Rate `49.5%`, Mean 10d Net **`+52.8 bps`**, Event Sharpe `0.33` (`DSR = 0.201`).
- **Retail Long-Only Supplier + Short Sector ETF (`Z_cust >= +1.35`, zero small-cap borrow fees):** `154` trades, Win Rate `48.1%`, Mean 10d Net **`+58.8 bps`**, Event Sharpe `0.33` (`DSR = 0.132`).

### S5 & S6 — Zero-Effort ETF Calendar Flows & Contango-Gated VRP (`2011->2026` vs `2021->2026`)
| ETF Strategy (`2–4 bps` switch friction deducted) | 15y / 10y Net CAGR | Full Sharpe | Full MaxDD | **`2021–2026` Recent CAGR** | **`2021–2026` Sharpe** | **`2021–2026` MaxDD** |
|---|---:|---:|---:|---:|---:|---:|
| S5a: Turn-of-Month `SPY` (`T-4..T+3`) + `BIL` | `+7.62%` | `0.68` | `-13.85%` | **`+6.58%`** | **`0.40`** | `-13.85%` |
| S5b: Month-End `TLT` (`T-5..End`) + `BIL` | `+6.42%` | `0.78` | `-9.92%` | **`+5.39%`** | **`0.34`** | `-6.23%` |
| Benchmark: `SPY` Buy & Hold (100% Time) | `+14.40%` | `0.80` | `-33.72%` | **`+13.41%`** | **`0.65`** | `-24.50%` |
| Benchmark: `BIL` 1–3m T-Bills | `+1.54%` | `5.56` | `-0.39%` | **`+3.14%`** | **`10.80`** | `-0.31%` |
| S6a: VIX Contango-Gated `XYLD` + `BIL` (`66%` active vs Uncond `+7.70%` / `-33.5%` DD) | `+4.75%` | `0.47` | `-13.78%` | — | — | — |
| S6b: VIX Contango-Gated `SVOL` + `BIL` (`2021–2026`, `68%` active vs Uncond `-33.5%` DD) | — | — | — | **`+2.10%`** | **`-0.03`** | `-18.89%` |

