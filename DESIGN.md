# Systema Mercatuum — Design System & Pedagogical Architecture (`DESIGN.md`)

**Systema Mercatuum** (*Quantitative Finance, Canonical Books & Frontier Opportunities*) applies the **Systema Intelligentiae** natural-history design system (synthesizing *Systema Camporum*, *Systema Ratio*, and *Sci-Fi AI Atlas*) to unify sell-side mathematical finance ($\mathbb{Q}$-measure), buy-side statistical arbitrage and portfolio engineering ($\mathbb{P}$-measure), market microstructure, financial machine learning, the 48-book canon, and 2026–2030 structural opportunities into one self-contained interactive edition.

---

## 1. Seven *Systema Intelligentiae* Principles Applied to Quantitative Finance

1. **Intuition First, Rigor on Demand**: Every curriculum stop opens with a 30-second plain-English digest, an archival historical crisis (`1900 · PARIS BOURSE`, `1973 · CHICAGO CBOE`, `1998 · GREENWICH LTCM`, `2007 · QUANT QUAKE`), and cold-open intuition paradoxes; formal measure-theoretic derivations live behind a 1-click **Formal Proofs** toggle.
2. **One Architectural Spine Read Ground-Up**: Five stacked **Architectural Floors** (`flex-direction: column-reverse`) where every floor explicitly solves the empirical blowup or mathematical breakdown of the floor below it—from non-ergodic geometric growth up to rough volatility, limit-order-book impact, leakage-proof ML, and decentralized automated market makers.
3. **One Picture That Repeats (7-Slot Quant Spec-Board)**: Every single stop populates the exact same 7-slot desk architecture and highlights `UPGRADED` slots:
   - `state` · **1. State & Filtration** (`var(--c-act1)`)
   - `measure` · **2. Measure & No-Arb Law** (`var(--c-act5)`)
   - `dynamics` · **3. Stochastic Generator** (`var(--c-act2)`)
   - `friction` · **4. Friction & Impact** (`var(--c-act3)`)
   - `estimator` · **5. Calibration / Solver** (`var(--c-act4)`)
   - `breakdown` · **6. Tail / Regime Trap** (`var(--c-crisis)`)
   - `edge` · **7. Desk Observable & Edge** (`var(--c-act6)`)
4. **Everything Rests on Something Older**: Interactive **34-Node Knowledge & Book Lineage Cladogram** (`6 Acts × 7 Spec-Board Lanes`) with `rests_on` and `powers` edges, 5 Guided Career/Study Pathways, measure lens filters, book cross-links, and accessible mobile stage cards.
5. **Anatomy on Click + Live $\mathbb{Q} \leftrightarrow \mathbb{P}$ Measure Switch**: Ten Master Equation Dissectors with clickable color-coded terms, two-way synchronized 100%-complete Symbol Tables, first-occurrence inline `popover="auto"` glossary/pioneer tooltips, and a live top-bar **$\mathbb{Q}$ (Risk-Neutral Pricing) $\leftrightarrow$ $\mathbb{P}$ (Physical Alpha)** measure switch translating drifts, expectations, and desk interpretations across the entire atlas.
6. **Colour Carries Meaning, Never Wallpaper**: Studio Daylight (`#f6f4ee`) and Midnight Cinema (`#090c15`) grounds with a subtle `24px` dot-grid; six WCAG AA text-safe Act jewel colors (`>= 4.6:1`) paired with vivid `--m-*` graphical marks (`>= 3.0:1`); crimson (`--c-crisis`) reserved strictly for tail blowups, arbitrage violations, lookahead leakage, and cognitive traps.
7. **Empirical Honesty, Complete Book Canon & Opportunity Radar**: Ties every formula to real market blowups (Black Monday 1987, LTCM 1998, Quant Quake 2007, Knight Capital 2012, Volmageddon 2018, Archegos 2021), indexes **48 canonical & open-access books** with verified links, and maps **15 concrete 2026–2030 opportunities** across Alpha/Market Structure, Quant FinTech Infrastructure, and Pedagogical White-Space.

---

## 2. Adaptive Studio Daylight & Midnight Cinema Tokens

| Role | CSS Token | Light Ground (`#f6f4ee`) | Dark Ground (`#090c15`) | Contrast Guarantee |
|---|---|---|---|---|
| Page Canvas | `--bg` | `#f6f4ee` | `#090c15` | Base archival surface |
| Primary Surface | `--surface` | `#ffffff` | `#121726` | Cards, lesson sheet, SVG plate ground |
| Secondary Surface | `--surface-2` | `#eeeae0` | `#192036` | Spec-board slots, lab controls, table headers |
| Recessed Surface | `--surface-3` | `#e2dccf` | `#232c48` | Active hovers, recessed badges |
| Primary Ink | `--ink` | `#11141c` | `#eff3fc` | `>= 15.2:1` |
| Secondary Ink | `--ink-2` | `#363e4d` | `#c4cde8` | `>= 8.4:1` |
| Muted / Mono Ink | `--ink-3` | `#50586a` | `#94a0c4` | `>= 5.1:1` |
| Primary Accent | `--accent` | `#0b7a72` | `#2ee6c5` | `>= 4.8:1` |
| Archival History | `--bg-hist` / `--border-hist` | `#f8f1df` / `#d8bc7e` | `#1c1912` / `#594822` | Warm archival callouts |
| **Crisis / Ruin / Trap** | `--c-crisis` | `#c41c38` | `#ff6b84` | Strictly paradoxes, ruin & leakage |
| **Act I · Foundations** | `--c-act1` | `#155e75` | `#38bdf8` | Stochastic Calculus & Ergodicity |
| **Act II · $\mathbb{Q}$-World** | `--c-act2` | `#0f766e` | `#2dd4bf` | Derivatives, Vol Surfaces & Rates |
| **Act III · $\mathbb{P}$-World** | `--c-act3` | `#9c4808` | `#fbbf24` | Portfolios, Factors & StatArb |
| **Act IV · Microstructure** | `--c-act4` | `#4338ca` | `#818cf8` | Limit Order Books & Execution |
| **Act V · Quant ML** | `--c-act6` | `#0b7547` | `#34d399` | Leakage-Free ML & Convex Hedging |
| **Act VI · 2026 Frontier** | `--c-act7` | `#7e22ce` | `#c084fc` | DeFi AMMs/LVR, 0DTE & Pod Alpha |

---

## 3. Navigation Spine (7 Calm Single-Row Views)

1. `Overview` — 5-Floor Ground-Up Building, 3-Door Onboarding, 3 Cold-Open Quant Paradoxes, 7-Slot Spec-Board Milestone Matrix, 6 Cross-Cutting Threads.
2. `Journey (18)` — 18 sequenced 6-beat lessons across 6 Acts + Act Staircase Syllabus toggle + `localStorage` completion checkmarks.
3. `Equations (10)` — Term-by-Term Interactive Equation Dissector + 100% Symbol Tables + Live $\mathbb{Q} \leftrightarrow \mathbb{P}$ Measure Switch + Printable Cheat-Sheet.
4. `Graph (34)` — Interactive DAG Cladogram + 5 Guided Career/Research Pathways + Measure Lens Filters + Book & Opportunity Inspector.
5. `Labs (5)` — 5 reactive SVG simulators: (1) Ergodicity & Kelly Ruin, (2) Implied Vol Smile & Greeks, (3) Almgren–Chriss Execution Impact, (4) Deflated Sharpe Overfitting Grid, (5) Personal Opportunity & Edge Stress-Tester with 1-click Markdown Memo export.
6. `Books (48)` — Faceted 48-book Quantitative Finance Canon across 8 subfields (`Free Official PDF` vs `Print/Desk`, `ℚ` vs `ℙ`, Beginner → PhD) + Curriculum Gap Matrix.
7. `Opportunities (15)` — Scored 2026–2030 Opportunity Radar (Alpha/Market Structure, FinTech Infrastructure, Pedagogical/Book White-Space) + 8 Historical Blowups Ledger + 10 Desk Traps + 14 Downloadable Vector SVG Plates.

---

## 4. Typography, Modern Web Primitives & Anti-Slop Hard Rules

- **Strict 3-Font Stack**: `Fraunces` (editorial serif `h1`/`h2`), `Plus Jakarta Sans` (`16.5px` lesson prose, `15px` secondary minimum, `tabular-nums lining-nums`), `JetBrains Mono` (`>= 12px` hard floor for units, timestamps, source badges, formulas).
- **Modern Web Primitives**: `<meta name="color-scheme" content="light dark">` + `:root:has(...)` + `light-dark()` theme architecture; `<dialog closedby="any">` with Safari backdrop fallback; `popover="auto"` singleton glossary tooltip; `@container` responsive stacked tables; `document.startViewTransition({ update, types: [direction] })`; `@media (prefers-reduced-motion: reduce)`; `@media (forced-colors: active)`; `@media print` desk cheat-sheet.
- **Zero AI Slop**: Zero decorative UI emoji (100% inline `<svg><symbol>` sprite + semantic `.adot` dots); zero `border-left: 3px solid` callout stripes; flat hairline-separated 6-beat lesson sheets; offline `texToUnicode()` math fallback whenever KaTeX CDN is unreachable.
