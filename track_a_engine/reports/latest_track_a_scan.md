# Systema Mercatuum — Track A Live Structural Alpha Scan
- **Generated UTC:** `2026-12-06T00:57:38.873619+00:00`
- **Reference Capital Base:** `$50,000` (Quarter-Kelly capped, exact venue fees, LVR & $\sqrt{Q/V}$ impact deducted)

## 1. Track A #01 — Delta-Hedged Concentrated DEX LP + Hyperliquid Short-Perp Carry
Evaluated **40** live spot-stable CLMM pools (`TVL >= $1.5M`) paired 1:1 against live Hyperliquid perpetuals, matching **30-day organic swap fee APR** (`apyMean30d`, outlier-damped toward long-run `mu`) against **30-day realized annualized volatility** ($\sqrt{365}$) to deduct exact concentrated LVR ($\frac{1}{8}\sigma^2 c_{\text{tick}}$) and Leland rebalance drag.

| Chain / DEX | Pool (Tier) | Pool TVL | 30d Organic Fee | HL Perp Fund | 30d Real Vol | LVR + Rebal | **Net Neutral APR** | v4 Hook APR | 0.25x Kelly |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Solana `meteora-dlmm` | `CBBTC-USDC` (`0.04% - binStep 4`) | $1,851,319 | 159.0% | +10.9% | 71.3% | -28.9% | **+74.20%** | +83.79% | $6,000 |
| Solana `meteora-dlmm` | `SOL-USDC` (`0.04% - binStep 4`) | $2,233,455 | 123.2% | +4.9% | 82.4% | -29.9% | **+56.23%** | +66.16% | $6,000 |
| Base `uniswap-v3` | `WETH-USDC` (`0.3%`) | $66,191,834 | 100.8% | +10.9% | 69.6% | -27.6% | **+36.06%** | +45.20% | $6,000 |
| Solana `meteora-dlmm` | `SOL-USDC` (`0.1% - binStep 10`) | $2,539,929 | 84.6% | +4.9% | 82.4% | -29.9% | **+31.84%** | +41.77% | $6,000 |
| Solana `orca-dex` | `SOL-USDC` (`std`) | $13,235,817 | 78.5% | +4.9% | 82.4% | -29.9% | **+28.37%** | +38.30% | $6,000 |
| Base `uniswap-v3` | `WETH-USDC` (`0.05%`) | $3,885,630 | 62.6% | +10.9% | 69.6% | -27.6% | **+19.06%** | +28.20% | $6,000 |
| Ethereum `uniswap-v4` | `USDC-CBBTC` (`0.30%`) | $2,579,377 | 58.3% | +10.9% | 71.3% | -28.9% | **+14.36%** | +23.94% | $6,000 |
| Ethereum `uniswap-v3` | `USDC-WETH` (`0.3%`) | $52,068,504 | 50.4% | +10.9% | 69.6% | -27.6% | **+12.60%** | +21.74% | $6,000 |

### Rejected LVR Convexity Traps (Flashy 24h Headline APY, Negative Sustained Net Carry)
- **REJECT `Ethereum uniswap-v3 WBTC-USDT (0.3%)`:** 24h Fee `374.1%` (30d Mean `25.9%`) is overwhelmed by `-27.4%` LVR bleed (`30d Vol = 71.3%`) -> **True Net APR = `-6.31%`**.
- **REJECT `Ethereum uniswap-v3 DAI-WETH (0.3%)`:** 24h Fee `257.8%` (30d Mean `28.1%`) is overwhelmed by `-26.1%` LVR bleed (`30d Vol = 69.6%`) -> **True Net APR = `-3.43%`**.
- **REJECT `Base aerodrome-slipstream WETH-USDC (CL100 - 0.0696%)`:** 24h Fee `126.5%` (30d Mean `5.4%`) is overwhelmed by `-26.1%` LVR bleed (`30d Vol = 69.6%`) -> **True Net APR = `-19.79%`**.
- **REJECT `Arbitrum uniswap-v3 WETH-USDC (0.05%)`:** 24h Fee `85.0%` (30d Mean `28.9%`) is overwhelmed by `-26.1%` LVR bleed (`30d Vol = 69.6%`) -> **True Net APR = `-2.89%`**.

## 2. Track A #03 — Turn-of-Year Tax-Loss Harvesting Reversal & SEC Spin-Offs
- **Critical Microstructure Finding:** Naive early entry (`Dec 15 -> Jan 12`) returned **`-2.71%/winter`** because automated direct-indexing / SMA tax-loss harvesting liquidates losers straight through `Dec 26`.
- **Refined Turn-of-Year Walk-Forward (`Dec 27 -> Jan 09`, Unexhausted Dec MTD `< IWM`, Beta-Neutral vs `IWM`):** Win Rate **`100.0%`** (4 winters), Mean 8-Trading-Day Net **`+3.15%`**, Cumulative Net **`+13.18%`**, Active-Window Sharpe **`4.75`** (`DSR = 0.511` at `N=12` trials).

| Winter | Entry -> Exit | Basket | Avg YTD Drop | Long Leg | `IWM` Bench | Friction | **Net Beta-Hedged Return** |
|---|---|---:|---:|---:|---:|---:|---:|
| `2022->2023` | `2022-12-27` -> `2023-01-09` | 8 | -57.8% | +7.85% | +2.69% | -21.6 bps | **+3.08%** |
| `2023->2024` | `2023-12-27` -> `2024-01-09` | 6 | -39.1% | -3.91% | -4.81% | -20.0 bps | **+2.62%** |
| `2024->2025` | `2024-12-27` -> `2025-01-10` | 8 | -48.5% | +3.42% | -2.50% | -20.6 bps | **+4.95%** |
| `2025->2026` | `2025-12-29` -> `2026-01-09` | 7 | -42.3% | +7.33% | +4.14% | -21.6 bps | **+1.95%** |

### Pre-Staged December 26–28, 2026 Basket (As of `2026-12-04`)
- **Execution Gate:** DO NOT ENTER EARLY ON DEC 4-15 (backtest proves -2.71% drag from ongoing SMA tax-loss selling). Re-verify Dec MTD < IWM on Dec 26 close, enter Dec 27-28, 2026, and exit Jan 8-11, 2027.
- **Target Dec 27 Sleeve:** **`$9,790`** long basket vs **Short `40` shares of `IWM`** (`$11,105` at `$275.80`, $\beta = 1.13$).

| Ticker | Price | 2026 YTD | Dec MTD vs `IWM` | 20d ADV | $\beta_{\text{IWM}}$ | RT Friction | **Exp Net** | Target Dec 27 Leg | Gate Status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`RUN`** | $7.10 | -63.5% | -0.80% | $79,322,951 | 0.94 | 16.5 bps | **+299 bps** | 176 sh ($1,250) | `STAGE_FOR_DEC27 (DEC_SELLING_ACTIVE)` |
| **`AMBA`** | $35.47 | -52.8% | -7.35% | $112,073,719 | 1.32 | 16.7 bps | **+284 bps** | 35 sh ($1,241) | `STAGE_FOR_DEC27 (DEC_SELLING_ACTIVE)` |
| **`UPST`** | $17.01 | -62.9% | -3.26% | $81,487,999 | 2.06 | 16.1 bps | **+278 bps** | 73 sh ($1,242) | `STAGE_FOR_DEC27 (DEC_SELLING_ACTIVE)` |
| **`IRTC`** | $101.00 | -42.4% | +4.35% | $107,010,351 | 0.30 | 16.6 bps | **+273 bps** | 12 sh ($1,212) | `WATCH_DEC26 (WAIT_FOR_DEC_DIP)` |
| **`WING`** | $158.61 | -37.7% | -0.47% | $153,797,936 | 0.81 | 15.7 bps | **+264 bps** | 7 sh ($1,110) | `STAGE_FOR_DEC27 (DEC_SELLING_ACTIVE)` |
| **`TNDM`** | $15.61 | -27.6% | -7.18% | $48,784,367 | 1.29 | 17.3 bps | **+257 bps** | 80 sh ($1,249) | `STAGE_FOR_DEC27 (DEC_SELLING_ACTIVE)` |
| **`OXM`** | $22.94 | -31.1% | -10.18% | $14,493,757 | 1.18 | 18.3 bps | **+256 bps** | 54 sh ($1,239) | `STAGE_FOR_DEC27 (DEC_SELLING_ACTIVE)` |
| **`XRAY`** | $8.10 | -28.1% | -10.20% | $47,751,474 | 1.12 | 16.5 bps | **+254 bps** | 154 sh ($1,247) | `STAGE_FOR_DEC27 (DEC_SELLING_ACTIVE)` |

## 3. Track A #06 — Prediction-Market Parity & Exact-Horizon Deribit Digital RV
> **Zero instant Taker Dutch-books open after 2026 dynamic category taker fees (`sports_fees_v3 = 5% P(1-P)`, `politics = 5% P(1-P)`, `crypto/econ = 1% P(1-P)`).** Naive 0%-fee bots lose money crossing these spreads, whereas **Passive Makers (`takerOnly: True`, $0 fee + 15–25% fee rebate)** capture positive NegRisk over-rounds:

### Passive Maker-Only NegRisk Over-Round Opportunities (`NegRiskAdapter.convertPositions`)
| Venue | Event | Active Bid Legs | `sum(bestBid)` | Taker Fee Trap | **Taker Net/$1** | **Passive Maker Net/$1** | Min Bucket Liq |
|---|---|---:|---:|---:|---:|---:|---:|
| Polymarket | NBA: 2027 Champion | 23 | `$1.0060` | `-$0.0448` | `$-0.0388` | **`$+0.0060`** (+rebate) | $143,662 |

### Rejected Non-Exhaustive 'False Dutch-Book' Traps
- **TRAP REJECTED (`Polymarket` — Presidential Election Winner 2028):** 58 listed YES asks sum to `$0.9240`, but partition omits catch-all `'Other'` outcome!
- **TRAP REJECTED (`Polymarket` — Democratic Presidential Nominee 2028):** 58 listed YES asks sum to `$0.9500`, but partition omits catch-all `'Other'` outcome!
- **TRAP REJECTED (`Polymarket` — Republican Presidential Nominee 2028):** 43 listed YES asks sum to `$0.9630`, but partition omits catch-all `'Other'` outcome!

### Exact-Horizon Interpolated Deribit Digital vs. Prediction Market Matches
| Venue | Contract (`endDate` UTC) | Horizon | Pred Bid/Ask | Taker Fee | Deribit Exact-Horizon Digital (`Bracket`) | Verdict | **Net Edge** | 0.25x Kelly |
|---|---|---:|---:|---:|---|---|---:|---:|
| Polymarket | Will the price of Ethereum be above $1,500 on De | 1.67d | `0.080/0.090` | `$0.0007` | `0.027..0.068` (Mid `0.048`, `7DEC26->8DEC26`) | **`NO_EDGE`** | **+111 bps** | $0 |
| Polymarket | Will the price of Bitcoin be above $50,000 on De | 1.67d | `0.060/0.061` | `$0.0006` | `0.006..0.048` (Mid `0.027`, `7DEC26->8DEC26`) | **`NO_EDGE`** | **+110 bps** | $0 |
| Polymarket | Will the price of Bitcoin be above $48,000 on De | 1.67d | `0.120/0.123` | `$0.0011` | `0.058..0.110` (Mid `0.084`, `7DEC26->8DEC26`) | **`NO_EDGE`** | **+91 bps** | $0 |
| Polymarket | Will the price of Ethereum be above $1,400 on De | 0.67d | `0.132/0.142` | `$0.0011` | `0.076..0.131` (Mid `0.103`, `6DEC26->7DEC26`) | **`NO_EDGE`** | **+2 bps** | $0 |
| Polymarket | Will the price of Ethereum be above $1,600 on De | 1.67d | `0.032/0.038` | `$0.0003` | `0.001..0.032` (Mid `0.014`, `7DEC26->8DEC26`) | **`NO_EDGE`** | **-0 bps** | $0 |
| Polymarket | Will the price of Ethereum be above $1,300 on De | 0.67d | `0.722/0.723` | `$0.0020` | `0.723..0.803` (Mid `0.763`, `6DEC26->7DEC26`) | **`NO_EDGE`** | **-24 bps** | $0 |
| Polymarket | Will the price of Ethereum be above $1,300 on De | 1.67d | `0.632/0.643` | `$0.0023` | `0.638..0.718` (Mid `0.678`, `7DEC26->8DEC26`) | **`NO_EDGE`** | **-69 bps** | $0 |
| Polymarket | Will the price of Bitcoin be above $52,000 on De | 1.67d | `0.021/0.026` | `$0.0002` | `0.001..0.030` (Mid `0.012`, `7DEC26->8DEC26`) | **`NO_EDGE`** | **-91 bps** | $0 |

## 4. Track A #05 — SEC Reg S-K Item 101 Customer–Supplier Lead-Lag
- **2-Year Point-in-Time Event Verification (18 Disclosed Links, $|Z_{\text{cust}}| \ge 1.25$):** **`142`** non-overlapping 10d trades, Hit Rate **`57.7%`**, Mean 10d Net **`+130.5 bps`**, Event-Time Sharpe **`0.74`** (`DSR = 0.754`).

| Customer -> Supplier | Hedge ETF | Rev Share | Cust 10d Ex ($Z$) | Sup 10d Ex ($Z$) | Trade Direction | **Exp 10d Net** | 0.25x Kelly Size |
|---|---|---:|---:|---:|---|---:|---:|
| **`HD` -> `SPB`** | `XRT` | 15% | +6.66% (`+1.69`) | +1.48% (`+0.31`) | `LONG_SUPPLIER_SHORT_ETF` | **+26 bps** | $2,895 |

