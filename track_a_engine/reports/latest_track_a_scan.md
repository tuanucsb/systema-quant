# Systema Mercatuum — Track A Live Structural Alpha Scan
- **Generated UTC:** `2026-12-04T20:42:27.857888+00:00`
- **Reference Capital Base:** `$50,000` (Quarter-Kelly capped, exact venue fees, LVR & $\sqrt{Q/V}$ impact deducted)

## 1. Track A #01 — Delta-Hedged Concentrated DEX LP + Hyperliquid Short-Perp Carry
Evaluated **41** live spot-stable CLMM pools (`TVL >= $1.5M`) paired 1:1 against live Hyperliquid perpetuals, matching **30-day organic swap fee APR** (`apyMean30d`, outlier-damped toward long-run `mu`) against **30-day realized annualized volatility** ($\sqrt{365}$) to deduct exact concentrated LVR ($\frac{1}{8}\sigma^2 c_{\text{tick}}$) and Leland rebalance drag.

| Chain / DEX | Pool (Tier) | Pool TVL | 30d Organic Fee | HL Perp Fund | 30d Real Vol | LVR + Rebal | **Net Neutral APR** | v4 Hook APR | 0.25x Kelly |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Solana `meteora-dlmm` | `SOL-USDC` (`0.04% - binStep 4`) | $2,424,150 | 94.1% | +10.9% | 63.0% | -17.8% | **+53.09%** | +58.90% | $6,000 |
| Solana `meteora-dlmm` | `SOL-USDC` (`0.1% - binStep 10`) | $2,584,741 | 73.5% | +10.9% | 63.0% | -17.8% | **+39.01%** | +44.81% | $6,000 |
| Solana `orca-dex` | `SOL-USDC` (`std`) | $15,719,470 | 71.7% | +10.9% | 63.0% | -17.8% | **+37.70%** | +43.50% | $6,000 |
| Base `uniswap-v3` | `WETH-USDC` (`0.3%`) | $98,711,257 | 94.3% | +10.9% | 64.2% | -23.6% | **+37.60%** | +45.37% | $6,000 |
| Ethereum `uniswap-v4` | `USDC-CBBTC` (`0.30%`) | $2,579,377 | 58.1% | +10.9% | 56.7% | -18.6% | **+24.53%** | +30.59% | $6,000 |
| Solana `raydium-amm` | `WSOL-USDC` (`Concentrated - 0.04%`) | $5,070,000 | 52.2% | +10.9% | 63.0% | -17.8% | **+23.69%** | +29.49% | $6,000 |
| Base `uniswap-v3` | `WETH-USDC` (`0.05%`) | $5,342,503 | 59.8% | +10.9% | 64.2% | -23.6% | **+22.01%** | +29.78% | $6,000 |
| Solana `orca-dex` | `CBBTC-USDC` (`std`) | $2,938,747 | 52.2% | +10.9% | 56.7% | -18.6% | **+19.07%** | +25.14% | $6,000 |

### Rejected LVR Convexity Traps (Flashy 24h Headline APY, Negative Sustained Net Carry)
- **REJECT `Ethereum uniswap-v3 USDC-WETH (0.3%)`:** 24h Fee `68.0%` (30d Mean `21.4%`) is overwhelmed by `-22.2%` LVR bleed (`30d Vol = 64.2%`) -> **True Net APR = `-4.25%`**.
- **REJECT `Ethereum uniswap-v3 WBTC-USDT (0.3%)`:** 24h Fee `39.6%` (30d Mean `14.0%`) is overwhelmed by `-17.3%` LVR bleed (`30d Vol = 56.7%`) -> **True Net APR = `-4.63%`**.
- **REJECT `Ethereum uniswap-v3 DAI-WETH (0.3%)`:** 24h Fee `36.9%` (30d Mean `20.3%`) is overwhelmed by `-22.2%` LVR bleed (`30d Vol = 64.2%`) -> **True Net APR = `-5.05%`**.
- **REJECT `Ethereum uniswap-v4 UNI-USDC (0.30%)`:** 24h Fee `34.1%` (30d Mean `28.4%`) is overwhelmed by `-43.0%` LVR bleed (`30d Vol = 101.3%`) -> **True Net APR = `-33.52%`**.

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
- **Target Dec 27 Sleeve:** **`$9,768`** long basket vs **Short `40` shares of `IWM`** (`$11,128` at `$275.35`, $\beta = 1.14$).

| Ticker | Price | 2026 YTD | Dec MTD vs `IWM` | 20d ADV | $\beta_{\text{IWM}}$ | RT Friction | **Exp Net** | Target Dec 27 Leg | Gate Status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`RUN`** | $7.01 | -63.9% | -1.83% | $78,729,183 | 0.94 | 16.5 bps | **+299 bps** | 178 sh ($1,249) | `STAGE_FOR_DEC27 (DEC_SELLING_ACTIVE)` |
| **`AMBA`** | $35.56 | -52.7% | -6.95% | $111,214,937 | 1.33 | 16.7 bps | **+284 bps** | 35 sh ($1,245) | `STAGE_FOR_DEC27 (DEC_SELLING_ACTIVE)` |
| **`UPST`** | $16.69 | -63.6% | -4.95% | $80,557,207 | 2.06 | 16.1 bps | **+279 bps** | 74 sh ($1,235) | `STAGE_FOR_DEC27 (DEC_SELLING_ACTIVE)` |
| **`IRTC`** | $100.50 | -42.6% | +4.00% | $105,229,609 | 0.30 | 16.6 bps | **+272 bps** | 12 sh ($1,206) | `WATCH_DEC26 (WAIT_FOR_DEC_DIP)` |
| **`WING`** | $157.70 | -38.1% | -0.87% | $151,040,074 | 0.82 | 15.7 bps | **+264 bps** | 7 sh ($1,104) | `STAGE_FOR_DEC27 (DEC_SELLING_ACTIVE)` |
| **`TNDM`** | $15.56 | -27.8% | -7.29% | $48,235,084 | 1.30 | 17.3 bps | **+257 bps** | 80 sh ($1,245) | `STAGE_FOR_DEC27 (DEC_SELLING_ACTIVE)` |
| **`OXM`** | $22.88 | -31.3% | -10.25% | $14,185,580 | 1.19 | 18.3 bps | **+255 bps** | 54 sh ($1,236) | `STAGE_FOR_DEC27 (DEC_SELLING_ACTIVE)` |
| **`XRAY`** | $8.06 | -28.5% | -10.54% | $47,052,705 | 1.12 | 16.5 bps | **+254 bps** | 155 sh ($1,249) | `STAGE_FOR_DEC27 (DEC_SELLING_ACTIVE)` |

## 3. Track A #06 — Prediction-Market Parity & Exact-Horizon Deribit Digital RV
> **Zero instant Taker Dutch-books open after 2026 dynamic category taker fees (`sports_fees_v3 = 5% P(1-P)`, `politics = 5% P(1-P)`, `crypto/econ = 1% P(1-P)`).** Naive 0%-fee bots lose money crossing these spreads, whereas **Passive Makers (`takerOnly: True`, $0 fee + 15–25% fee rebate)** capture positive NegRisk over-rounds:

### Passive Maker-Only NegRisk Over-Round Opportunities (`NegRiskAdapter.convertPositions`)
| Venue | Event | Active Bid Legs | `sum(bestBid)` | Taker Fee Trap | **Taker Net/$1** | **Passive Maker Net/$1** | Min Bucket Liq |
|---|---|---:|---:|---:|---:|---:|---:|
| Polymarket | NBA: 2027 Champion | 24 | `$1.0390` | `-$0.0463` | `$-0.0073` | **`$+0.0390`** (+rebate) | $142,036 |
| Polymarket | PGL Major Singapore 2026: Winner | 14 | `$1.0080` | `-$0.0418` | `$-0.0338` | **`$+0.0080`** (+rebate) | $36,648 |

### Rejected Non-Exhaustive 'False Dutch-Book' Traps
- **TRAP REJECTED (`Polymarket` — Democratic Presidential Nominee 2028):** 58 listed YES asks sum to `$0.9470`, but partition omits catch-all `'Other'` outcome!
- **TRAP REJECTED (`Polymarket` — Republican Presidential Nominee 2028):** 43 listed YES asks sum to `$0.9800`, but partition omits catch-all `'Other'` outcome!
- **TRAP REJECTED (`Polymarket` — Presidential Election Winner 2028):** 58 listed YES asks sum to `$0.9400`, but partition omits catch-all `'Other'` outcome!

### Exact-Horizon Interpolated Deribit Digital vs. Prediction Market Matches
| Venue | Contract (`endDate` UTC) | Horizon | Pred Bid/Ask | Taker Fee | Deribit Exact-Horizon Digital (`Bracket`) | Verdict | **Net Edge** | 0.25x Kelly |
|---|---|---:|---:|---:|---|---|---:|---:|
| Polymarket | Will the price of Bitcoin be above $54,000 on De | 2.85d | `0.114/0.127` | `$0.0010` | `0.052..0.098` (Mid `0.075`, `7DEC26->8DEC26`) | **`NO_EDGE`** | **+147 bps** | $0 |
| Polymarket | Will the price of Bitcoin be above $50,000 on De | 0.85d | `0.316/0.333` | `$0.0022` | `0.242..0.302` (Mid `0.272`, `5DEC26->6DEC26`) | **`NO_EDGE`** | **+121 bps** | $0 |
| Polymarket | Will the price of Ethereum be above $1,600 on De | 0.85d | `0.160/0.170` | `$0.0013` | `0.105..0.149` (Mid `0.127`, `5DEC26->6DEC26`) | **`NO_EDGE`** | **+94 bps** | $0 |
| Polymarket | Will the price of Bitcoin be above $54,000 on De | 0.85d | `0.028/0.034` | `$0.0003` | `0.001..0.025` (Mid `0.007`, `5DEC26->6DEC26`) | **`NO_EDGE`** | **+27 bps** | $0 |
| Polymarket | Will the price of Bitcoin be above $56,000 on De | 2.85d | `0.043/0.048` | `$0.0004` | `0.004..0.040` (Mid `0.022`, `7DEC26->8DEC26`) | **`NO_EDGE`** | **+27 bps** | $0 |
| Polymarket | Will the price of Ethereum be above $1,700 on De | 0.85d | `0.026/0.029` | `$0.0003` | `0.001..0.025` (Mid `0.007`, `5DEC26->6DEC26`) | **`NO_EDGE`** | **+6 bps** | $0 |
| Polymarket | Will the price of Bitcoin be above $52,000 on De | 0.85d | `0.081/0.117` | `$0.0007` | `0.041..0.083` (Mid `0.062`, `5DEC26->6DEC26`) | **`NO_EDGE`** | **-29 bps** | $0 |
| Polymarket | Will the price of Bitcoin be above $54,000 on De | 1.85d | `0.051/0.058` | `$0.0005` | `0.015..0.055` (Mid `0.035`, `6DEC26->7DEC26`) | **`NO_EDGE`** | **-47 bps** | $0 |

## 4. Track A #05 — SEC Reg S-K Item 101 Customer–Supplier Lead-Lag
- **2-Year Point-in-Time Event Verification (18 Disclosed Links, $|Z_{\text{cust}}| \ge 1.25$):** **`142`** non-overlapping 10d trades, Hit Rate **`57.7%`**, Mean 10d Net **`+130.5 bps`**, Event-Time Sharpe **`0.74`** (`DSR = 0.754`).

| Customer -> Supplier | Hedge ETF | Rev Share | Cust 10d Ex ($Z$) | Sup 10d Ex ($Z$) | Trade Direction | **Exp 10d Net** | 0.25x Kelly Size |
|---|---|---:|---:|---:|---|---:|---:|
| **`HD` -> `SPB`** | `XRT` | 15% | +7.13% (`+1.81`) | +1.53% (`+0.32`) | `LONG_SUPPLIER_SHORT_ETF` | **+29 bps** | $3,246 |

