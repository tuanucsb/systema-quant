# Systema Mercatuum · Quantitative Finance, Canonical Books & Frontier Opportunities

**Live Interactive Edition:** https://tuanucsb.github.io/systema-quant/

**Systema Mercatuum** (*System of Markets*) applies the natural-history architecture and step-by-step learning system of *Systema Intelligentiae* to **Quantitative Finance**—unifying sell-side mathematical finance ($\mathbb{Q}$-measure), buy-side statistical arbitrage and multi-manager pod engineering ($\mathbb{P}$-measure), limit-order-book microstructure, leakage-proof financial machine learning, the **52-book canon**, and **15 asymmetric 2026–2030 opportunities**.

## Highlights

- **5-Floor Ground-Up Architectural Spine (`Overview`) + Live `ℚ ↔ ℙ` Measure Switch**: Climbs from non-ergodic multiplicative growth, Itô quadratic variation, and Girsanov's tilt up through rough volatility surfaces, RMT covariance cleaning, Level-3 limit order books, and programmable DeFi automated market makers.
- **18 Sequenced 6-Beat Stops Across 6 Acts (`Journey`)**: Each stop pairs a 30-second plain digest, an archival historical crisis (`1900 · PARIS BOURSE` to `2022–2026 · LVR & 0DTE`), inline `popover="auto"` glossary tooltips, a `ℚ/ℙ` master equation with a 100%-complete Symbol Table, a 7-Slot Repeating Quant Spec-Board, formal proofs, and worked checkpoints.
- **10 Interactive Equation Dissectors (`Equations`)**: Clickable color-coded terms synchronized two-way with full symbol tables—from Itô's Lemma, Black–Scholes–Merton, and Rough Volatility ($H \approx 0.1$) to Kelly, Grinold–Kahn, Marchenko–Pastur RMT, Almgren–Chriss, Avellaneda–Stoikov, Deflated Sharpe Ratio, and Uniswap `LVR`.
- **34-Node Knowledge & Book Lineage Graph (`Graph`)**: Directed acyclic cladogram (`6 Acts × 7 Spec-Board Lanes`) with 5 Guided Career Pathways (*Derivatives `ℚ`*, *Pod StatArb `ℙ`*, *HFT/Microstructure*, *Quant ML*, *DeFi/Cross-Venue*).
- **6 Live Quantitative Laboratories (`Labs`)**: (1) Ergodicity & Kelly Ruin Simulator, (2) Implied Volatility Smile & Greeks Lab, (3) Almgren–Chriss & Square-Root Impact Lab, (4) Deflated Sharpe 100-World Grid, (5) Personal Quant Opportunity Stress-Tester, and (6) Track A Net-Edge & Capacity Simulator.
- **52-Book Canon (`Books`) & 15 Scored Opportunities (`Opportunities`)**: Complete searchable library across 8 subfields (with 1-click Free PDFs filter + 4 publishing white-space audits), 6 expandable **Track A Execution Playbooks**, and 15 adaptive light/dark SVG vector plates (`plates/*.svg`).
- **`track_a_engine/` — Live Track A Discovery, Backtesting & Paper Shadow Package**: Python CLI (`uv run --project track_a_engine track-a scan-all --capital 50000 --record-paper`) querying live zero-key feeds (`DeFiLlama`, `Hyperliquid`, `Polymarket`, `Kalshi v2`, `Deribit`, `Yahoo Finance`, `SEC EDGAR Form 10-12B`) with bitemporal SQLite caching, exact venue fees, LVR convexity deduction, Quarter-Kelly sizing, and `DSR` validation.

## Rebuild & Validate Locally

```bash
python3 build_systema_quant.py
python3 ../.agents/skills/systema-intelligentia/scripts/check_contrast.py index.html
python3 ../.agents/skills/systema-intelligentia/scripts/validate_build.py .
uv run --project track_a_engine --extra dev pytest
```
