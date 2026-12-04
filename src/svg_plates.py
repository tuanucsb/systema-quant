# -*- coding: utf-8 -*-
"""Generates 14 Dual-Mode Adaptive Light/Dark Vector SVG Plates for Systema Mercatuum."""

STANDALONE_STYLE = """<style>
  :root {
    --bg: #f6f4ee; --surface: #ffffff; --surface-2: #eeeae0; --surface-3: #e2dccf;
    --ink: #11141c; --ink-2: #363e4d; --ink-3: #50586a;
    --line: #d5cfc2; --line-2: #b3aa99; --accent: #0b7a72;
    --c-crisis: #c41c38; --c-act1: #155e75; --c-act2: #0f766e; --c-act3: #9c4808;
    --c-act4: #4338ca; --c-act5: #1d4ed8; --c-act6: #0b7547; --c-act7: #7e22ce;
    --m-crisis: #d92642; --m-act1: #0e7c9b; --m-act2: #0f8c82; --m-act3: #b85d0a;
    --m-act4: #4f46e5; --m-act6: #0d9158; --m-act7: #9333ea;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --bg: #090c15; --surface: #121726; --surface-2: #192036; --surface-3: #232c48;
      --ink: #eff3fc; --ink-2: #c4cde8; --ink-3: #94a0c4;
      --line: #283152; --line-2: #3e4b7a; --accent: #2ee6c5;
      --c-crisis: #ff6b84; --c-act1: #38bdf8; --c-act2: #2dd4bf; --c-act3: #fbbf24;
      --c-act4: #818cf8; --c-act5: #60a5fa; --c-act6: #34d399; --c-act7: #c084fc;
      --m-crisis: #ff6b84; --m-act1: #38bdf8; --m-act2: #2dd4bf; --m-act3: #fbbf24;
      --m-act4: #818cf8; --m-act6: #34d399; --m-act7: #c084fc;
    }
  }
  text { font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif; fill: var(--ink); }
  .mono { font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace; }
  .serif { font-family: 'Fraunces', Georgia, serif; }
</style>"""


def wrap_svg(pid: str, viewbox: str, label: str, body: str, standalone: bool) -> str:
    w, h = viewbox.split()[2], viewbox.split()[3]
    st = STANDALONE_STYLE if standalone else ""
    defs = (
        f'<defs>'
        f'<pattern id="{pid}-dots" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<circle cx="12" cy="12" r="0.95" fill="var(--line-2)" opacity="0.42"/></pattern>'
        f'<marker id="{pid}-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        f'<path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>'
        f'</defs>'
    )
    bg = (
        f'<rect width="{w}" height="{h}" rx="14" fill="var(--surface)"/>'
        f'<rect width="{w}" height="{h}" rx="14" fill="url(#{pid}-dots)"/>'
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}" '
        f'role="img" aria-label="{label}"><title>{label}</title>{st}{defs}{bg}{body}</svg>'
    )


def build_plates(standalone: bool = False) -> list:
    plates = []

    # Plate 01: Architectural Cover Prism
    p01_body = """
      <text x="28" y="34" class="mono" font-size="12" font-weight="700" fill="var(--ink-3)">PLATE 01 · ARCHITECTURAL PRISM OF QUANTITATIVE FINANCE</text>
      <text x="28" y="60" class="serif" font-size="21" font-weight="800">From Raw Non-Stationary Market Noise to Six Disciplined Quant Beams</text>

      <rect x="28" y="84" width="210" height="296" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="42" y="110" font-size="13" font-weight="800" fill="var(--c-crisis)">RAW MARKET CHAOS</text>
      <path d="M 42 162 L 66 138 L 85 184 L 108 130 L 130 198 L 154 148 L 178 210 L 204 140 L 224 176" fill="none" stroke="var(--c-crisis)" stroke-width="2.4"/>
      <text x="42" y="238" font-size="12.5" fill="var(--ink-2)">• Leverage &amp; non-ergodic ruin</text>
      <text x="42" y="260" font-size="12.5" fill="var(--ink-2)">• Crash skew &amp; rough jumps</text>
      <text x="42" y="282" font-size="12.5" fill="var(--ink-2)">• SNR ~ 10⁻³ &amp; RMT noise</text>
      <text x="42" y="304" font-size="12.5" fill="var(--ink-2)">• Adverse selection &amp; √Q impact</text>
      <text x="42" y="326" font-size="12.5" fill="var(--ink-2)">• Lookahead &amp; Sharpe mirages</text>
      <path d="M 238 228 L 288 228" stroke="var(--c-crisis)" stroke-width="2.6" stroke-dasharray="5 4"/>

      <polygon points="356,104 282,344 430,344" fill="var(--surface-2)" stroke="var(--ink)" stroke-width="2.6"/>
      <polygon points="356,136 306,324 406,324" fill="var(--surface)" stroke="var(--accent)" stroke-width="1.6"/>
      <text x="356" y="246" text-anchor="middle" class="mono" font-size="12.5" font-weight="700" fill="var(--accent)">NO-ARB ℚ</text>
      <text x="356" y="266" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="var(--ink-2)">× ITÔ ×</text>
      <text x="356" y="286" text-anchor="middle" class="mono" font-size="12.5" font-weight="700" fill="var(--c-act3)">BAYES ℙ</text>
      <text x="356" y="368" text-anchor="middle" font-size="12" font-weight="700" fill="var(--ink-3)">7-Slot Repeating Spec-Board</text>

      <path d="M 392 178 C 445 140, 470 112, 516 112" fill="none" stroke="var(--m-act1)" stroke-width="3.2"/>
      <path d="M 398 198 C 448 175, 474 158, 516 158" fill="none" stroke="var(--m-act2)" stroke-width="3.2"/>
      <path d="M 404 218 C 452 208, 476 204, 516 204" fill="none" stroke="var(--m-act3)" stroke-width="3.2"/>
      <path d="M 410 238 C 454 244, 478 250, 516 250" fill="none" stroke="var(--m-act4)" stroke-width="3.2"/>
      <path d="M 416 258 C 456 280, 480 296, 516 296" fill="none" stroke="var(--m-act6)" stroke-width="3.2"/>
      <path d="M 422 278 C 458 316, 482 342, 516 342" fill="none" stroke="var(--m-act7)" stroke-width="3.2"/>

      <rect x="516" y="94" width="276" height="34" rx="7" fill="var(--surface-2)" stroke="var(--m-act1)" stroke-width="1.6"/>
      <text x="528" y="116" font-size="12.5" font-weight="700" fill="var(--c-act1)">Act I · Ergodicity, Itô &amp; Girsanov</text>
      <rect x="516" y="140" width="276" height="34" rx="7" fill="var(--surface-2)" stroke="var(--m-act2)" stroke-width="1.6"/>
      <text x="528" y="162" font-size="12.5" font-weight="700" fill="var(--c-act2)">Act II · Surfaces, Rough Vol &amp; XVA (ℚ)</text>
      <rect x="516" y="186" width="276" height="34" rx="7" fill="var(--surface-2)" stroke="var(--m-act3)" stroke-width="1.6"/>
      <text x="528" y="208" font-size="12.5" font-weight="700" fill="var(--c-act3)">Act III · RMT, Factors &amp; StatArb (ℙ)</text>
      <rect x="516" y="232" width="276" height="34" rx="7" fill="var(--surface-2)" stroke="var(--m-act4)" stroke-width="1.6"/>
      <text x="528" y="254" font-size="12.5" font-weight="700" fill="var(--c-act4)">Act IV · LOB Queues &amp; √Q Execution</text>
      <rect x="516" y="278" width="276" height="34" rx="7" fill="var(--surface-2)" stroke="var(--m-act6)" stroke-width="1.6"/>
      <text x="528" y="300" font-size="12.5" font-weight="700" fill="var(--c-act6)">Act V · Purged ML, DSR &amp; Deep Hedging</text>
      <rect x="516" y="324" width="276" height="34" rx="7" fill="var(--surface-2)" stroke="var(--m-act7)" stroke-width="1.6"/>
      <text x="528" y="346" font-size="12.5" font-weight="700" fill="var(--c-act7)">Act VI · DeFi LVR, 0DTE &amp; 2026 Wedges</text>
    """
    plates.append({
        "id": "p01", "slug": "01-cover-mercatuum-prism", "act": "Overview · Hero",
        "title": "Plate 01 · The Quantitative Prism: Refracting Market Chaos into Six Ordered Acts",
        "say": "Tangled non-stationary price noise, leverage traps, and adverse selection refract through No-Arbitrage (ℚ), Itô Convexity, and Bayesian Physical Inference (ℙ) into the 6-Act curriculum.",
        "svg": wrap_svg("p01", "0 0 820 404", "Cover prism refracting raw market chaos into six ordered quantitative finance acts", p01_body, standalone),
    })

    # Plate 02: The Grand P vs Q Duality Map
    p02_body = """
      <text x="28" y="32" class="mono" font-size="12" font-weight="700" fill="var(--ink-3)">PLATE 02 · MEUCCI'S CENTRAL DUALITY OF QUANTITATIVE FINANCE</text>
      <text x="28" y="58" class="serif" font-size="20" font-weight="800">The Two Worlds: Risk-Neutral Pricing (ℚ) vs. Physical Alpha &amp; Risk (ℙ)</text>

      <rect x="28" y="78" width="336" height="296" rx="12" fill="var(--surface-2)" stroke="var(--c-act2)" stroke-width="2"/>
      <text x="46" y="106" font-size="15" font-weight="800" fill="var(--c-act2)">ℚ-WORLD · SELL-SIDE &amp; DERIVATIVES</text>
      <text x="46" y="128" class="mono" font-size="12" fill="var(--ink-2)">dS = (r − q)S dt + σ S dW^ℚ</text>
      <line x1="46" y1="140" x2="346" y2="140" stroke="var(--line-2)"/>
      <text x="46" y="164" font-size="13" font-weight="700">Goal: Extrapolate liquid quotes by replication</text>
      <text x="46" y="188" font-size="12.5" fill="var(--ink-2)">• Input: Today's cross-section of vanillas &amp; swaps</text>
      <text x="46" y="210" font-size="12.5" fill="var(--ink-2)">• Math: Martingales, PDEs, FFT, Rough Vol, HJM</text>
      <text x="46" y="232" font-size="12.5" fill="var(--ink-2)">• Drift μ: Cancels out via Δ-hedging!</text>
      <text x="46" y="254" font-size="12.5" fill="var(--ink-2)">• Horizon: Instantaneous cross-sectional fit</text>
      <text x="46" y="276" font-size="12.5" fill="var(--ink-2)">• Core Books: Shreve, Hull, Gatheral, Brigo</text>
      <rect x="46" y="298" width="300" height="56" rx="8" fill="var(--surface)" stroke="var(--line)"/>
      <text x="58" y="320" font-size="12" font-weight="700" fill="var(--c-crisis)">Trap: Treating ℚ implied probs as real forecasts</text>
      <text x="58" y="340" font-size="12" fill="var(--ink-2)">OTM puts fold crash risk aversion into price!</text>

      <rect x="456" y="78" width="336" height="296" rx="12" fill="var(--surface-2)" stroke="var(--c-act3)" stroke-width="2"/>
      <text x="474" y="106" font-size="15" font-weight="800" fill="var(--c-act3)">ℙ-WORLD · BUY-SIDE ALPHA &amp; RISK</text>
      <text x="474" y="128" class="mono" font-size="12" fill="var(--ink-2)">r_t = B_t f_t + ε_t,  IR = IC · √BR · TC</text>
      <line x1="474" y1="140" x2="774" y2="140" stroke="var(--line-2)"/>
      <text x="474" y="164" font-size="13" font-weight="700">Goal: Forecast distribution &amp; compound wealth</text>
      <text x="474" y="188" font-size="12.5" fill="var(--ink-2)">• Input: Historical PIT panels, L3 ticks, filings</text>
      <text x="474" y="210" font-size="12.5" fill="var(--ink-2)">• Math: RMT shrinkage, econometrics, convex MPC</text>
      <text x="474" y="232" font-size="12.5" fill="var(--ink-2)">• Drift μ / α: The entire prize (~1–3% IC)</text>
      <text x="474" y="254" font-size="12.5" fill="var(--ink-2)">• Horizon: Milliseconds (HFT) to months (Pods)</text>
      <text x="474" y="276" font-size="12.5" fill="var(--ink-2)">• Core Books: Paleologo, Grinold, AFML, Bouchaud</text>
      <rect x="474" y="298" width="300" height="56" rx="8" fill="var(--surface)" stroke="var(--line)"/>
      <text x="486" y="320" font-size="12" font-weight="700" fill="var(--c-crisis)">Trap: Overfitting noise &amp; ignoring √Q impact</text>
      <text x="486" y="340" font-size="12" fill="var(--ink-2)">Requires Purged CV, DSR &gt; 0.95 &amp; factor neutrality.</text>

      <rect x="372" y="176" width="76" height="96" rx="10" fill="var(--surface)" stroke="var(--accent)" stroke-width="2"/>
      <text x="410" y="204" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="var(--accent)">GIRSANOV</text>
      <text x="410" y="224" text-anchor="middle" class="mono" font-size="12" font-weight="700">dℚ / dℙ</text>
      <text x="410" y="246" text-anchor="middle" font-size="11.5" fill="var(--ink-2)">θ=(μ−r)/σ</text>
      <path d="M 364 206 L 372 206" stroke="var(--accent)" stroke-width="2.5"/>
      <path d="M 448 206 L 456 206" stroke="var(--accent)" stroke-width="2.5"/>
    """
    plates.append({
        "id": "p02", "slug": "02-p-vs-q-duality-map", "act": "Act I · Stop 03",
        "title": "Plate 02 · The Grand ℚ ↔ ℙ Bridge: Risk-Neutral Interpolation vs. Physical Forecasting",
        "say": "Girsanov's Radon–Nikodym kernel links sell-side replication (ℚ) and buy-side alpha/risk engineering (ℙ) while keeping quadratic variation σ² identical in both worlds.",
        "svg": wrap_svg("p02", "0 0 820 396", "Comparison of Q risk-neutral pricing and P physical alpha bridged by Girsanov's theorem", p02_body, standalone),
    })

    # Plate 03: Ergodicity & Kelly Divergence
    p03_body = """
      <text x="28" y="32" class="mono" font-size="12" font-weight="700" fill="var(--ink-3)">PLATE 03 · ERGODICITY BREAKDOWN &amp; THE KELLY RUIN CLIFF</text>
      <text x="28" y="58" class="serif" font-size="20" font-weight="800">Panel A: Ensemble Mirage vs. Typical Ruin · Panel B: Concave Growth g(f)</text>

      <rect x="28" y="78" width="370" height="292" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="44" y="102" font-size="13" font-weight="800">A. Multiplicative Wealth Paths (Over-Leveraged)</text>
      <line x1="56" y1="330" x2="378" y2="330" stroke="var(--line-2)" stroke-width="1.5"/>
      <line x1="56" y1="118" x2="56" y2="330" stroke="var(--line-2)" stroke-width="1.5"/>
      <path d="M 56 260 Q 180 220, 372 126" fill="none" stroke="var(--c-act3)" stroke-width="2.8" stroke-dasharray="6 4"/>
      <text x="210" y="144" font-size="12" font-weight="700" fill="var(--c-act3)">Ensemble Mean E[W_t] ↑</text>
      <path d="M 56 260 L 96 244 L 136 278 L 176 266 L 216 302 L 266 316 L 320 325 L 372 328" fill="none" stroke="var(--c-crisis)" stroke-width="2.8"/>
      <path d="M 56 260 L 96 274 L 136 292 L 186 308 L 246 322 L 372 329" fill="none" stroke="var(--c-crisis)" stroke-width="1.8" opacity="0.65"/>
      <path d="M 56 260 L 106 238 L 156 218 L 216 198 L 296 176 L 372 156" fill="none" stroke="var(--c-act2)" stroke-width="2.8"/>
      <text x="234" y="196" font-size="12" font-weight="700" fill="var(--c-act2)">Optimal Kelly f* ↑</text>
      <text x="196" y="318" font-size="12" font-weight="700" fill="var(--c-crisis)">99% Paths at f &gt; 2f* → $0</text>
      <text x="56" y="354" class="mono" font-size="12" fill="var(--ink-3)">Time Horizon T →</text>

      <rect x="422" y="78" width="370" height="292" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="438" y="102" font-size="13" font-weight="800">B. Time-Average Log Growth g(f) = f(μ−r) − ½f²σ²</text>
      <line x1="452" y1="264" x2="772" y2="264" stroke="var(--ink-3)" stroke-width="1.5"/>
      <line x1="452" y1="118" x2="452" y2="342" stroke="var(--line-2)" stroke-width="1.5"/>
      <path d="M 452 264 Q 564 96, 676 264 T 764 344" fill="none" stroke="var(--c-act2)" stroke-width="3"/>
      <line x1="564" y1="180" x2="564" y2="264" stroke="var(--c-act2)" stroke-dasharray="4 3"/>
      <circle cx="564" cy="180" r="5.5" fill="var(--c-act2)"/>
      <text x="564" y="166" text-anchor="middle" font-size="12" font-weight="800" fill="var(--c-act2)">Peak f* = (μ−r)/σ²</text>
      <circle cx="508" cy="202" r="5" fill="var(--c-act1)"/>
      <text x="498" y="194" text-anchor="end" font-size="12" font-weight="700" fill="var(--c-act1)">½f* (75% growth, ¼ var)</text>
      <circle cx="676" cy="264" r="5.5" fill="var(--c-crisis)"/>
      <text x="676" y="252" text-anchor="middle" font-size="12" font-weight="800" fill="var(--c-crisis)">2f* Cliff</text>
      <text x="720" y="328" font-size="12" font-weight="800" fill="var(--c-crisis)">RUIN ZONE</text>
      <text x="452" y="356" class="mono" font-size="12" fill="var(--ink-3)">Leverage Multiplier f →</text>
    """
    plates.append({
        "id": "p03", "slug": "03-ergodicity-kelly-divergence", "act": "Act I · Stop 01",
        "title": "Plate 03 · Non-Ergodic Ruin vs. The Kelly Compounding Parabola",
        "say": "Expected ensemble wealth rises forever with leverage f, yet real single-timeline wealth peaks at f* = (μ−r)/σ², thrives safely at Half-Kelly ½f*, and collapses past 2f*.",
        "svg": wrap_svg("p03", "0 0 820 392", "Two-panel chart showing non-ergodic wealth ruin vs concave Kelly growth parabola", p03_body, standalone),
    })

    # Plate 04: Ito Quadratic Variation
    p04_body = """
      <text x="28" y="32" class="mono" font-size="12" font-weight="700" fill="var(--ink-3)">PLATE 04 · QUADRATIC VARIATION &amp; ITÔ CONVEXITY DRIFT</text>
      <text x="28" y="58" class="serif" font-size="20" font-weight="800">Why Smooth Curves Flatten (dx² → 0) While Brownian Paths Curve Upward (dW² = dt)</text>

      <rect x="28" y="78" width="370" height="290" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="44" y="104" font-size="13" font-weight="800" fill="var(--c-act1)">Smooth C¹ Path: Zooming In Gives Straight Line</text>
      <path d="M 54 294 C 140 278, 230 164, 368 140" fill="none" stroke="var(--c-act1)" stroke-width="3"/>
      <circle cx="212" cy="212" r="34" fill="none" stroke="var(--ink-2)" stroke-dasharray="4 3"/>
      <text x="60" y="154" class="mono" font-size="12.5" fill="var(--ink-2)">Δx ~ Δt</text>
      <text x="60" y="176" class="mono" font-size="12.5" fill="var(--ink-2)">∑(Δx)² ~ T · Δt → 0</text>
      <text x="44" y="336" font-size="12.5" fill="var(--ink-2)">Newton–Leibniz drops ½ f''(x)(dx)² cleanly.</text>

      <rect x="422" y="78" width="370" height="290" rx="10" fill="var(--surface-2)" stroke="var(--c-act2)" stroke-width="1.8"/>
      <text x="438" y="104" font-size="13" font-weight="800" fill="var(--c-act2)">Brownian Path W_t: Self-Similar √dt Roughness</text>
      <path d="M 446 250 L 464 218 L 482 262 L 500 206 L 518 242 L 536 184 L 554 228 L 572 172 L 590 214 L 608 164 L 626 202 L 644 152 L 662 194 L 680 144 L 698 182 L 716 148 L 734 176 L 764 136" fill="none" stroke="var(--c-act2)" stroke-width="2.5"/>
      <text x="448" y="300" class="mono" font-size="12.5" font-weight="700" fill="var(--c-act2)">ΔW ~ √Δt  ⇒  ∑(ΔW_i)² → T (Exact!)</text>
      <text x="448" y="326" font-size="12.5" fill="var(--ink-2)">Jaggedness pumps +½ σ² S² f''(S) dt into every</text>
      <text x="448" y="346" font-size="12.5" fill="var(--ink-2)">convex option, variance swap, and AMM pool!</text>
    """
    plates.append({
        "id": "p04", "slug": "04-ito-quadratic-variation", "act": "Act I · Stop 02",
        "title": "Plate 04 · Smooth Calculus vs. Brownian Quadratic Variation [W, W]_t = t",
        "say": "Zooming into a differentiable curve flattens it so (dx)² vanishes; zooming into Brownian motion reveals fresh √dt jiggles whose squares sum deterministically to elapsed time t.",
        "svg": wrap_svg("p04", "0 0 820 390", "Comparison of smooth differentiable curve versus rough Brownian path accumulating quadratic variation", p04_body, standalone),
    })

    # Plate 05: BSM Replication & Greeks
    p05_body = """
      <text x="28" y="32" class="mono" font-size="12" font-weight="700" fill="var(--ink-3)">PLATE 05 · BLACK–SCHOLES–MERTON CONVEXITY ENGINE</text>
      <text x="28" y="58" class="serif" font-size="20" font-weight="800">Dynamic Δ-Hedging Cancels Direction, Leaving Pure Gamma Convexity vs. Theta Bleed</text>

      <rect x="28" y="78" width="460" height="290" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <line x1="62" y1="326" x2="458" y2="326" stroke="var(--line-2)" stroke-width="1.5"/>
      <line x1="62" y1="104" x2="62" y2="326" stroke="var(--line-2)" stroke-width="1.5"/>
      <path d="M 74 326 L 236 326 L 434 128" fill="none" stroke="var(--ink-3)" stroke-width="2" stroke-dasharray="5 4"/>
      <path d="M 74 316 C 172 312, 244 274, 434 114" fill="none" stroke="var(--c-act2)" stroke-width="3.2"/>
      <line x1="156" y1="320" x2="346" y2="196" stroke="var(--c-act4)" stroke-width="2.2"/>
      <circle cx="250" cy="258" r="6" fill="var(--c-act2)"/>
      <path d="M 250 258 L 250 292" stroke="var(--c-crisis)" stroke-width="2.4"/>
      <text x="262" y="282" font-size="12" font-weight="700" fill="var(--c-crisis)">Θ Decay ↓</text>
      <text x="312" y="144" font-size="12.5" font-weight="800" fill="var(--c-act2)">Option Value V(t, S)</text>
      <text x="312" y="232" font-size="12.5" font-weight="700" fill="var(--c-act4)">Tangent Hedge Δ·S</text>
      <text x="76" y="298" font-size="12" fill="var(--ink-3)">Intrinsic max(S−K, 0)</text>
      <text x="236" y="348" text-anchor="middle" class="mono" font-size="12" fill="var(--ink-2)">Strike K (ATM Peak Γ)</text>

      <rect x="508" y="78" width="284" height="290" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="526" y="108" font-size="14" font-weight="800">Desk P&amp;L Balance Law</text>
      <rect x="526" y="124" width="248" height="62" rx="8" fill="var(--surface)" stroke="var(--c-act2)"/>
      <text x="538" y="148" class="mono" font-size="12" font-weight="700" fill="var(--c-act2)">dΠ_hedged =</text>
      <text x="538" y="170" class="mono" font-size="12" font-weight="700">½ S² Γ (σ_real² − σ_imp²) dt</text>
      <text x="526" y="214" font-size="12.5" fill="var(--ink-2)">• Long Γ profits on ANY large move</text>
      <text x="526" y="236" font-size="12.5" fill="var(--ink-2)">  exceeding implied variance σ_imp².</text>
      <text x="526" y="264" font-size="12.5" fill="var(--ink-2)">• Short Γ collects daily Θ rent</text>
      <text x="526" y="286" font-size="12.5" fill="var(--ink-2)">  until a crash gap blows past Δ.</text>
      <text x="526" y="318" font-size="12" font-weight="700" fill="var(--c-crisis)">Pin Risk: Γ → ∞ at S = K, τ → 0!</text>
    """
    plates.append({
        "id": "p05", "slug": "05-bsm-replication-greeks", "act": "Act II · Stop 04",
        "title": "Plate 05 · Dynamic Delta-Gamma Replication & The Trader's Variance P&L Equation",
        "say": "Subtracting the tangent line Δ·S leaves a smile-shaped convexity bowl above the tangent—earning ½S²Γσ_real² dt whenever spot oscillates while paying daily time rent Θ.",
        "svg": wrap_svg("p05", "0 0 820 390", "Black-Scholes option curve above linear delta hedge showing convexity gamma vs theta decay", p05_body, standalone),
    })

    # Plate 06: Vol Smile & Rough Surface
    p06_body = """
      <text x="28" y="32" class="mono" font-size="12" font-weight="700" fill="var(--ink-3)">PLATE 06 · POST-1987 IMPLIED SKEW &amp; ROUGH VOLATILITY (H ≈ 0.10)</text>
      <text x="28" y="58" class="serif" font-size="20" font-weight="800">Left: Equity Crash Skew σ_IV(K) · Right: Power-Law ATM Skew Explosion T^(H−1/2)</text>

      <rect x="28" y="78" width="370" height="290" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="44" y="104" font-size="13" font-weight="800">Implied Volatility Across Moneyness K / S</text>
      <line x1="58" y1="324" x2="374" y2="324" stroke="var(--line-2)"/>
      <line x1="58" y1="120" x2="58" y2="324" stroke="var(--line-2)"/>
      <line x1="68" y1="246" x2="366" y2="246" stroke="var(--ink-3)" stroke-width="2" stroke-dasharray="5 4"/>
      <text x="242" y="238" font-size="12" fill="var(--ink-3)">Pre-1987 Flat BSM σ</text>
      <path d="M 68 134 C 148 188, 228 242, 304 258 C 334 262, 354 252, 368 240" fill="none" stroke="var(--c-crisis)" stroke-width="3.2"/>
      <text x="78" y="152" font-size="12.5" font-weight="800" fill="var(--c-crisis)">OTM Crash Puts (+12v)</text>
      <text x="216" y="348" text-anchor="middle" class="mono" font-size="12" fill="var(--ink-2)">80% Put ··· 100% ATM ··· 120% Call</text>

      <rect x="422" y="78" width="370" height="290" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="438" y="104" font-size="13" font-weight="800">ATM Skew |∂_k σ_IV| as Expiry T → 0 (0DTE!)</text>
      <line x1="454" y1="324" x2="770" y2="324" stroke="var(--line-2)"/>
      <line x1="454" y1="120" x2="454" y2="324" stroke="var(--line-2)"/>
      <path d="M 464 128 C 492 232, 558 286, 762 308" fill="none" stroke="var(--c-act7)" stroke-width="3.2"/>
      <path d="M 464 248 C 530 250, 620 278, 762 306" fill="none" stroke="var(--ink-3)" stroke-width="2.2" stroke-dasharray="5 4"/>
      <text x="488" y="152" font-size="12.5" font-weight="800" fill="var(--c-act7)">Rough Vol: T^(−0.40) (Matches SPX!)</text>
      <text x="530" y="242" font-size="12" fill="var(--ink-3)">Classical Heston: Flat as T → 0</text>
      <text x="612" y="348" text-anchor="middle" class="mono" font-size="12" fill="var(--ink-2)">0DTE / 1w ······ Maturity T ······ 2y</text>
    """
    plates.append({
        "id": "p06", "slug": "06-vol-smile-rough-surface", "act": "Act II · Stop 05",
        "title": "Plate 06 · Post-1987 Crash Skew & Rough Volatility's T^{−0.4} Short-Dated Explosion",
        "say": "Equity OTM puts carry a steep crash skew since Black Monday 1987, and ATM skew blows up as T^{H−1/2} (H ≈ 0.1) into 0DTE expiry—refuting smooth Markovian vol models.",
        "svg": wrap_svg("p06", "0 0 820 390", "Equity implied volatility skew and rough volatility short-maturity power-law skew", p06_body, standalone),
    })

    # Plate 07: Multi-Curve SOFR & XVA Stack
    p07_body = """
      <text x="28" y="32" class="mono" font-size="12" font-weight="700" fill="var(--ink-3)">PLATE 07 · POST-2008 MULTI-CURVE DISCOUNTING &amp; THE XVA VALUATION STACK</text>
      <text x="28" y="58" class="serif" font-size="20" font-weight="800">Why Unsecured Credit Split From SOFR OIS—And How Banks Price Real Trades</text>

      <rect x="28" y="80" width="380" height="288" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="44" y="106" font-size="13.5" font-weight="800">Multi-Curve Term Structure Separation</text>
      <path d="M 58 292 C 150 264, 250 244, 384 234" fill="none" stroke="var(--c-act2)" stroke-width="3"/>
      <path d="M 58 242 C 150 206, 250 184, 384 172" fill="none" stroke="var(--c-crisis)" stroke-width="2.6" stroke-dasharray="6 4"/>
      <text x="64" y="164" font-size="12.5" font-weight="700" fill="var(--c-crisis)">Unsecured Credit / Funding Curve</text>
      <text x="64" y="316" font-size="12.5" font-weight="800" fill="var(--c-act2)">SOFR OIS CSA Collateral Discount Curve</text>
      <path d="M 224 202 L 224 254" stroke="var(--c-act3)" stroke-width="2.4"/>
      <text x="234" y="232" class="mono" font-size="12" font-weight="700" fill="var(--c-act3)">LOIS / Credit Basis</text>

      <rect x="430" y="80" width="362" height="288" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="448" y="106" font-size="13.5" font-weight="800">All-In Desk Price = Clean OIS − XVA</text>
      <rect x="448" y="122" width="326" height="40" rx="7" fill="var(--surface)" stroke="var(--c-act2)" stroke-width="1.8"/>
      <text x="462" y="147" font-size="13" font-weight="700" fill="var(--c-act2)">V_clean · Risk-Free SOFR OIS Price</text>
      <rect x="448" y="170" width="326" height="38" rx="7" fill="var(--surface)" stroke="var(--c-crisis)"/>
      <text x="462" y="194" font-size="12.5" font-weight="700" fill="var(--c-crisis)">− CVA (+ DVA) · Counterparty Default</text>
      <rect x="448" y="216" width="326" height="38" rx="7" fill="var(--surface)" stroke="var(--c-act3)"/>
      <text x="462" y="240" font-size="12.5" font-weight="700" fill="var(--c-act3)">− FVA · Uncollateralized Treasury Funding</text>
      <rect x="448" y="262" width="326" height="38" rx="7" fill="var(--surface)" stroke="var(--c-act4)"/>
      <text x="462" y="286" font-size="12.5" font-weight="700" fill="var(--c-act4)">− MVA · ISDA SIMM Initial Margin Cost</text>
      <rect x="448" y="308" width="326" height="38" rx="7" fill="var(--surface)" stroke="var(--c-act7)"/>
      <text x="462" y="332" font-size="12.5" font-weight="700" fill="var(--c-act7)">− KVA · Basel III Regulatory Capital Hurdle</text>
    """
    plates.append({
        "id": "p07", "slug": "07-yield-curve-multi-curve-xva", "act": "Act II · Stop 06",
        "title": "Plate 07 · Post-2008 SOFR Multi-Curve Separation & The XVA Valuation Waterfall",
        "say": "Collateralized swaps discount at repo-backed SOFR OIS while uncollateralized corporate exposures carry layered CVA, FVA, MVA, and KVA balance-sheet charges.",
        "svg": wrap_svg("p07", "0 0 820 390", "Multi-curve SOFR OIS discounting versus unsecured credit spread and XVA stack", p07_body, standalone),
    })

    # Plate 08: Random Matrix Marchenko-Pastur
    p08_body = """
      <text x="28" y="32" class="mono" font-size="12" font-weight="700" fill="var(--ink-3)">PLATE 08 · RANDOM MATRIX THEORY (RMT) COVARIANCE CLEANING</text>
      <text x="28" y="58" class="serif" font-size="20" font-weight="800">94% of Sample Eigenvalues Sit Inside the Marchenko–Pastur Noise Sea [λ_−, λ_+]</text>

      <rect x="28" y="80" width="764" height="288" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <line x1="68" y1="318" x2="762" y2="318" stroke="var(--line-2)" stroke-width="1.6"/>
      <line x1="68" y1="112" x2="68" y2="318" stroke="var(--line-2)" stroke-width="1.6"/>

      <path d="M 118 318 C 126 144, 210 156, 336 318 Z" fill="var(--surface-3)" stroke="var(--c-act3)" stroke-width="2.6"/>
      <rect x="92" y="132" width="44" height="186" rx="4" fill="none" stroke="var(--c-crisis)" stroke-width="2" stroke-dasharray="5 3"/>
      <text x="114" y="124" text-anchor="middle" font-size="12" font-weight="800" fill="var(--c-crisis)">1/λ_min Trap!</text>
      <text x="228" y="232" text-anchor="middle" font-size="13" font-weight="800" fill="var(--c-act3)">Marchenko–Pastur Noise Bulk</text>
      <text x="228" y="252" text-anchor="middle" class="mono" font-size="12" fill="var(--ink-2)">Shrink to Mean / RIE Floor</text>

      <line x1="336" y1="120" x2="336" y2="318" stroke="var(--c-act1)" stroke-width="2" stroke-dasharray="4 4"/>
      <text x="344" y="140" class="mono" font-size="12" font-weight="700" fill="var(--c-act1)">λ_+ = σ²(1+√q)² Cutoff</text>

      <rect x="406" y="268" width="16" height="50" rx="3" fill="var(--m-act2)"/>
      <rect x="442" y="276" width="16" height="42" rx="3" fill="var(--m-act2)"/>
      <rect x="484" y="282" width="16" height="36" rx="3" fill="var(--m-act2)"/>
      <text x="454" y="256" text-anchor="middle" font-size="12" font-weight="700" fill="var(--c-act2)">Sector / Style Factors</text>

      <rect x="704" y="146" width="22" height="172" rx="4" fill="var(--m-act7)"/>
      <text x="715" y="134" text-anchor="middle" font-size="12.5" font-weight="800" fill="var(--c-act7)">λ_1 Market Mode</text>
      <text x="415" y="348" text-anchor="middle" class="mono" font-size="12" fill="var(--ink-2)">λ_- (Near-Zero) ····· Eigenvalue Spectrum λ ····· λ_1 ≫ λ_+</text>
    """
    plates.append({
        "id": "p08", "slug": "08-rmt-marchenko-pastur-spectrum", "act": "Act III · Stop 07",
        "title": "Plate 08 · Marchenko–Pastur Eigenvalue Cleaning vs. Markowitz's 1/λ_min Inversion Trap",
        "say": "Unregularized Σ̂⁻¹ puts huge weights on the left-edge noise eigenvalues near λ_−; RMT & Ledoit–Wolf flatten the noise bulk while preserving genuine Sector and Market spikes above λ_+.",
        "svg": wrap_svg("p08", "0 0 820 390", "Marchenko-Pastur eigenvalue spectrum showing random noise bulk vs genuine market and sector spikes", p08_body, standalone),
    })

    # Plate 09: Factor Neutral Alpha Funnel
    p09_body = """
      <text x="28" y="32" class="mono" font-size="12" font-weight="700" fill="var(--ink-3)">PLATE 09 · MULTI-FACTOR NEUTRALIZATION &amp; GRINOLD–KAHN BREADTH</text>
      <text x="28" y="58" class="serif" font-size="20" font-weight="800">Strip Common Betas (70% Variance) to Isolate Orthogonal Idiosyncratic Residuals ε_i</text>

      <rect x="28" y="96" width="208" height="248" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="44" y="124" font-size="13.5" font-weight="800">1. Raw Stock Returns r_t</text>
      <text x="44" y="152" font-size="12.5" fill="var(--ink-2)">• Market Beta (~50% var)</text>
      <text x="44" y="176" font-size="12.5" fill="var(--ink-2)">• Tech / Energy Sectors</text>
      <text x="44" y="200" font-size="12.5" fill="var(--ink-2)">• Momentum, Value, Size</text>
      <text x="44" y="224" font-size="12.5" fill="var(--c-crisis)">Effective Breadth ≈ 4</text>
      <text x="44" y="246" font-size="12" fill="var(--ink-3)">Unsafe for 6× pod leverage!</text>

      <path d="M 236 220 L 292 220" stroke="var(--ink-2)" stroke-width="2.4" marker-end="url(#p09-arr)"/>

      <rect x="296" y="96" width="228" height="248" rx="10" fill="var(--surface-2)" stroke="var(--c-act3)" stroke-width="2"/>
      <text x="314" y="124" font-size="13.5" font-weight="800" fill="var(--c-act3)">2. Orthogonal Projection</text>
      <text x="314" y="152" class="mono" font-size="12" fill="var(--ink)">ε_t = r_t − B_t f̂_t</text>
      <text x="314" y="176" class="mono" font-size="12" fill="var(--c-act2)">Constraint: B_tᵀ w_t = 0</text>
      <line x1="314" y1="194" x2="504" y2="194" stroke="var(--line-2)"/>
      <text x="314" y="218" font-size="12.5" fill="var(--ink-2)">Barra Fundamental +</text>
      <text x="314" y="240" font-size="12.5" fill="var(--ink-2)">Residual Statistical PCA</text>
      <text x="314" y="274" font-size="12" font-weight="700" fill="var(--c-crisis)">Watch Crowding Factor!</text>

      <path d="M 524 220 L 580 220" stroke="var(--ink-2)" stroke-width="2.4" marker-end="url(#p09-arr)"/>

      <rect x="584" y="96" width="208" height="248" rx="10" fill="var(--surface-2)" stroke="var(--c-act6)" stroke-width="2"/>
      <text x="600" y="124" font-size="13.5" font-weight="800" fill="var(--c-act6)">3. Pure α Compounding</text>
      <text x="600" y="154" class="mono" font-size="13" font-weight="700" fill="var(--c-act6)">IR = IC · √BR · TC</text>
      <text x="600" y="184" font-size="12.5" fill="var(--ink-2)">• IC = 0.015 (tiny!)</text>
      <text x="600" y="208" font-size="12.5" fill="var(--ink-2)">• BR = 60,000 bets/yr</text>
      <text x="600" y="232" font-size="12.5" fill="var(--ink-2)">• TC = 0.65 (Convex MPC)</text>
      <text x="600" y="266" font-size="13" font-weight="800" fill="var(--c-act2)">⇒ Net IR ≈ 2.39 Sharpe</text>
    """
    plates.append({
        "id": "p09", "slug": "09-factor-neutral-alpha-funnel", "act": "Act III · Stop 08",
        "title": "Plate 09 · Factor-Neutral Projection Funnel & The Fundamental Law of Active Management",
        "say": "Stripping common Barra and PCA factor betas turns 4 noisy macro bets into tens of thousands of independent residual bets—allowing tiny 1.5% correlations to compound past 2.0+ Sharpe.",
        "svg": wrap_svg("p09", "0 0 820 384", "Three-stage pipeline stripping factor betas from stock returns to achieve high-breadth idiosyncratic Information Ratio", p09_body, standalone),
    })

    # Plate 10: Limit Order Book & Adverse Selection
    p10_body = """
      <text x="28" y="32" class="mono" font-size="12" font-weight="700" fill="var(--ink-3)">PLATE 10 · LEVEL-3 LIMIT ORDER BOOK QUEUE &amp; ADVERSE SELECTION</text>
      <text x="28" y="58" class="serif" font-size="20" font-weight="800">FIFO Queue Priority, Imbalance Microprice &amp; Why Toxic Flow Sweeps Passive Quotes</text>

      <rect x="28" y="80" width="460" height="286" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="46" y="106" font-size="13" font-weight="800">Continuous Double-Auction Depth &amp; Queue Position</text>
      <line x1="258" y1="122" x2="258" y2="328" stroke="var(--accent)" stroke-width="2" stroke-dasharray="4 3"/>
      <text x="258" y="348" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="var(--accent)">Microprice Skew →</text>

      <rect x="86" y="220" width="154" height="96" rx="5" fill="var(--m-act2)" opacity="0.82"/>
      <rect x="136" y="250" width="84" height="66" rx="5" fill="var(--m-act2)"/>
      <circle cx="230" cy="284" r="7" fill="var(--surface)" stroke="var(--ink)" stroke-width="2"/>
      <text x="150" y="208" text-anchor="middle" font-size="12.5" font-weight="800" fill="var(--c-act2)">Thick Bids (9,000 sh)</text>

      <rect x="276" y="268" width="44" height="48" rx="5" fill="var(--m-crisis)"/>
      <rect x="332" y="210" width="96" height="106" rx="5" fill="var(--m-crisis)" opacity="0.78"/>
      <text x="348" y="196" text-anchor="middle" font-size="12.5" font-weight="800" fill="var(--c-crisis)">Thin Best Ask (1,000 sh)</text>

      <rect x="508" y="80" width="284" height="286" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="526" y="108" font-size="13.5" font-weight="800" fill="var(--c-crisis)">The Passive Fill Asymmetry</text>
      <text x="526" y="138" font-size="12.5" fill="var(--ink-2)">1. Alpha is REAL (stock jumps ↑):</text>
      <text x="526" y="158" font-size="12.5" font-weight="700" fill="var(--c-crisis)">   Your resting Bid gets 0% fill!</text>
      <text x="526" y="192" font-size="12.5" fill="var(--ink-2)">2. Informed seller dumps toxic size:</text>
      <text x="526" y="212" font-size="12.5" font-weight="700" fill="var(--c-crisis)">   Your Bid fills 100% → instant loss!</text>
      <line x1="526" y1="232" x2="772" y2="232" stroke="var(--line-2)"/>
      <text x="526" y="258" font-size="12.5" font-weight="700" fill="var(--c-act4)">Avellaneda–Stoikov Defense:</text>
      <text x="526" y="280" class="mono" font-size="12" fill="var(--ink)">r(s,q,t) = s − q γ σ²(T−t)</text>
      <text x="526" y="304" font-size="12" fill="var(--ink-2)">Skew quotes + widen on Hawkes</text>
      <text x="526" y="324" font-size="12" fill="var(--ink-2)">toxic-flow imbalance surges.</text>
    """
    plates.append({
        "id": "p10", "slug": "10-lob-queue-adverse-selection", "act": "Act IV · Stops 10 & 12",
        "title": "Plate 10 · Inside the Limit Order Book: Imbalance Microprice & Adverse Selection",
        "say": "Heavy bid depth pushes Stoikov's fair microprice right against the thin ask—while resting passive quotes face adverse selection whenever toxic sweeps exhaust the queue.",
        "svg": wrap_svg("p10", "0 0 820 388", "Limit order book bid and ask depth queues showing microprice skew and adverse selection", p10_body, standalone),
    })

    # Plate 11: Almgren-Chriss & Square-Root Impact
    p11_body = """
      <text x="28" y="32" class="mono" font-size="12" font-weight="700" fill="var(--ink-3)">PLATE 11 · ALMGREN–CHRISS TRAJECTORY &amp; UNIVERSAL SQUARE-ROOT IMPACT</text>
      <text x="28" y="58" class="serif" font-size="20" font-weight="800">Left: Inventory Schedule x*(t) · Right: Concave Metaorder Impact ΔP/P ≈ Y σ √(Q/V)</text>

      <rect x="28" y="80" width="370" height="286" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="44" y="106" font-size="13" font-weight="800">Remaining Parent Inventory x(t) Over [0, T]</text>
      <line x1="60" y1="322" x2="372" y2="322" stroke="var(--line-2)"/>
      <line x1="60" y1="126" x2="60" y2="322" stroke="var(--line-2)"/>
      <line x1="60" y1="136" x2="364" y2="322" stroke="var(--ink-3)" stroke-width="2.2" stroke-dasharray="6 4"/>
      <path d="M 60 136 C 110 248, 204 306, 364 322" fill="none" stroke="var(--c-act4)" stroke-width="3.2"/>
      <text x="236" y="212" font-size="12.5" font-weight="700" fill="var(--ink-3)">Risk-Neutral TWAP (λ=0)</text>
      <text x="120" y="286" font-size="12.5" font-weight="800" fill="var(--c-act4)">Urgent sinh(κ(T−t)) ↑λ</text>
      <text x="216" y="346" text-anchor="middle" class="mono" font-size="12" fill="var(--ink-2)">Execution Clock t → T</text>

      <rect x="422" y="80" width="370" height="286" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="438" y="106" font-size="13" font-weight="800">Universal √Q Impact &amp; Post-Trade Relaxation</text>
      <line x1="454" y1="322" x2="768" y2="322" stroke="var(--line-2)"/>
      <line x1="454" y1="126" x2="454" y2="322" stroke="var(--line-2)"/>
      <path d="M 454 322 Q 496 196, 624 156 C 668 206, 712 224, 764 232" fill="none" stroke="var(--c-act3)" stroke-width="3.2"/>
      <line x1="624" y1="156" x2="624" y2="322" stroke="var(--line-2)" stroke-dasharray="4 3"/>
      <text x="536" y="150" font-size="12.5" font-weight="800" fill="var(--c-act3)">Peak ~ Y σ √(Q/V)</text>
      <text x="698" y="212" font-size="12" font-weight="700" fill="var(--c-act2)">Propagator Decay</text>
      <text x="624" y="346" text-anchor="middle" class="mono" font-size="12" fill="var(--ink-2)">Metaorder Ends (t = T)</text>
    """
    plates.append({
        "id": "p11", "slug": "11-almgren-chriss-sqrt-impact", "act": "Act IV · Stop 11",
        "title": "Plate 11 · Almgren–Chriss Front-Loading & Bouchaud's Concave √(Q/V) Impact Trajectory",
        "say": "Risk-averse execution front-loads child slices via sinh(κ(T−t)), while real order-book impact climbs concavely as √(Q/V) during execution and relaxes partially once slicing finishes.",
        "svg": wrap_svg("p11", "0 0 820 388", "Almgren-Chriss execution schedule and universal square-root market impact curve with decay", p11_body, standalone),
    })

    # Plate 12: Purged CV & Deflated Sharpe
    p12_body = """
      <text x="28" y="32" class="mono" font-size="12" font-weight="700" fill="var(--ink-3)">PLATE 12 · ANTI-LEAKAGE FINANCIAL ML: PURGED CV &amp; DEFLATED SHARPE</text>
      <text x="28" y="58" class="serif" font-size="20" font-weight="800">Stop Overlapping-Label Contamination &amp; Penalize Multiple-Testing Selection Bias</text>

      <rect x="28" y="80" width="376" height="286" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="44" y="106" font-size="13" font-weight="800">Purged + Embargoed Cross-Validation Split</text>
      <rect x="46" y="132" width="340" height="32" rx="6" fill="var(--surface)" stroke="var(--c-crisis)"/>
      <text x="58" y="153" font-size="12" font-weight="700" fill="var(--c-crisis)">Naive K-Fold: Train labels overlap Test window!</text>

      <rect x="46" y="188" width="92" height="36" rx="5" fill="var(--m-act2)"/>
      <rect x="142" y="188" width="38" height="36" rx="5" fill="var(--surface-3)" stroke="var(--c-crisis)" stroke-dasharray="3 2"/>
      <rect x="184" y="188" width="76" height="36" rx="5" fill="var(--m-act4)"/>
      <rect x="264" y="188" width="44" height="36" rx="5" fill="var(--surface-3)" stroke="var(--c-act3)" stroke-dasharray="3 2"/>
      <rect x="312" y="188" width="74" height="36" rx="5" fill="var(--m-act2)"/>
      <text x="92" y="211" text-anchor="middle" font-size="12" font-weight="800" fill="var(--surface)">TRAIN</text>
      <text x="161" y="242" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--c-crisis)">Purge</text>
      <text x="222" y="211" text-anchor="middle" font-size="12" font-weight="800" fill="var(--surface)">TEST</text>
      <text x="286" y="242" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--c-act3)">Embargo</text>
      <text x="349" y="211" text-anchor="middle" font-size="12" font-weight="800" fill="var(--surface)">TRAIN</text>
      <text x="46" y="286" font-size="12.5" fill="var(--ink-2)">Deletes every train sample whose [t_i, T_i] label</text>
      <text x="46" y="306" font-size="12.5" fill="var(--ink-2)">horizon touches Test + serial-correlation buffer.</text>

      <rect x="424" y="80" width="368" height="286" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="440" y="106" font-size="13" font-weight="800">Expected Best Noise Sharpe SR_0(N) ~ √(2 ln N / T)</text>
      <line x1="456" y1="316" x2="768" y2="316" stroke="var(--line-2)"/>
      <line x1="456" y1="130" x2="456" y2="316" stroke="var(--line-2)"/>
      <path d="M 456 314 C 492 224, 578 182, 760 156" fill="none" stroke="var(--c-crisis)" stroke-width="3.2"/>
      <line x1="456" y1="202" x2="760" y2="202" stroke="var(--c-act6)" stroke-width="2" stroke-dasharray="5 4"/>
      <text x="614" y="148" font-size="12.5" font-weight="800" fill="var(--c-crisis)">Spurious Max Noise Winner ↑</text>
      <text x="466" y="194" font-size="12" font-weight="700" fill="var(--c-act6)">Candidate SR = 1.8 (Passes at N=5, Fails at N=300!)</text>
      <text x="612" y="344" text-anchor="middle" class="mono" font-size="12" fill="var(--ink-2)">N = 1 ··· 50 ··· 250 ··· 1,000 Trials</text>
    """
    plates.append({
        "id": "p12", "slug": "12-purged-cv-deflated-sharpe", "act": "Act V · Stops 13 & 14",
        "title": "Plate 12 · Purged Embargo Cross-Validation & The Multiple-Testing Sharpe Mirage",
        "say": "Purging and embargoing seal overlapping-horizon train/test leaks, while the Deflated Sharpe Ratio raises the hurdle SR_0(N) as trial count N grows.",
        "svg": wrap_svg("p12", "0 0 820 388", "Purged embargo cross-validation diagram and spurious maximum Sharpe growth curve across N trials", p12_body, standalone),
    })

    # Plate 13: CFMM AMM & LVR Geometry
    p13_body = """
      <text x="28" y="32" class="mono" font-size="12" font-weight="700" fill="var(--ink-3)">PLATE 13 · PROGRAMMABLE DEFI MICROSTRUCTURE: CFMM INVARIANT &amp; LVR</text>
      <text x="28" y="58" class="serif" font-size="20" font-weight="800">Why Constant-Product Bonding Curves Bleed dLVR = ½|x''(P)|σ²P² dt to Arbitrageurs</text>

      <rect x="28" y="80" width="430" height="286" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <line x1="68" y1="324" x2="426" y2="324" stroke="var(--line-2)"/>
      <line x1="68" y1="108" x2="68" y2="324" stroke="var(--line-2)"/>
      <path d="M 96 122 C 132 238, 224 294, 404 310" fill="none" stroke="var(--c-act7)" stroke-width="3.2"/>
      <circle cx="176" cy="242" r="6" fill="var(--c-act2)"/>
      <circle cx="256" cy="280" r="6" fill="var(--c-crisis)"/>
      <line x1="120" y1="194" x2="314" y2="316" stroke="var(--c-act2)" stroke-width="1.8" stroke-dasharray="5 3"/>
      <line x1="176" y1="242" x2="256" y2="280" stroke="var(--c-crisis)" stroke-width="2.8"/>
      <text x="190" y="232" font-size="12" font-weight="700" fill="var(--c-act2)">A: Old Price P_t</text>
      <text x="270" y="274" font-size="12" font-weight="700" fill="var(--c-crisis)">B: Arb Rebalance P_{t+dt}</text>
      <text x="292" y="156" class="mono" font-size="13" font-weight="700" fill="var(--c-act7)">x · y = L²</text>
      <text x="248" y="348" text-anchor="middle" class="mono" font-size="12" fill="var(--ink-2)">Risky Reserve x →</text>

      <rect x="478" y="80" width="314" height="286" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <text x="496" y="110" font-size="14" font-weight="800">LP Economics = Fees − LVR</text>
      <text x="496" y="142" font-size="12.5" fill="var(--ink-2)">• CEX rebalancing trades AT new P_{t+dt}.</text>
      <text x="496" y="166" font-size="12.5" fill="var(--ink-2)">• On-chain AMM sells along chord A→B</text>
      <text x="496" y="188" font-size="12.5" font-weight="700" fill="var(--c-crisis)">  at worse average price than CEX!</text>
      <rect x="496" y="208" width="278" height="58" rx="8" fill="var(--surface)" stroke="var(--c-act7)"/>
      <text x="510" y="232" class="mono" font-size="12" font-weight="700" fill="var(--c-act7)">xy = k Bleed = ⅛ σ² · TVL</text>
      <text x="510" y="252" font-size="12" fill="var(--ink-2)">At σ = 80%, LPs bleed 8.0%/yr!</text>
      <text x="496" y="294" font-size="12.5" font-weight="700" fill="var(--c-act6)">2026 Opportunity:</text>
      <text x="496" y="316" font-size="12" fill="var(--ink-2)">Uniswap v4 vol-oracle fee hooks,</text>
      <text x="496" y="336" font-size="12" fill="var(--ink-2)">batch auctions &amp; intent solvers.</text>
    """
    plates.append({
        "id": "p13", "slug": "13-cfmm-amm-lvr-geometry", "act": "Act VI · Stop 16",
        "title": "Plate 13 · Constant-Product Bonding Curve Convexity & Loss-Versus-Rebalancing (LVR)",
        "say": "Arbitrageurs slide the pool along chord A→B whenever external CEX spot jumps, extracting instantaneous short-Gamma rent dLVR = ½|x''(P)|σ²P² dt from passive LPs.",
        "svg": wrap_svg("p13", "0 0 820 388", "Uniswap constant product curve showing stale-price chord execution and LVR arbitrage bleed", p13_body, standalone),
    })

    # Plate 14: 2026-2030 Opportunity Quadrant Map
    p14_body = """
      <text x="28" y="32" class="mono" font-size="12" font-weight="700" fill="var(--ink-3)">PLATE 14 · 2026–2030 QUANTITATIVE FINANCE OPPORTUNITY QUADRANT</text>
      <text x="28" y="58" class="serif" font-size="18.5" font-weight="800">Mapping Structural Moat vs. Nimble Accessibility (Avoiding $60B Pod Traps)</text>

      <rect x="28" y="78" width="764" height="292" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <line x1="92" y1="328" x2="762" y2="328" stroke="var(--line-2)" stroke-width="1.6"/>
      <line x1="92" y1="98" x2="92" y2="328" stroke="var(--line-2)" stroke-width="1.6"/>
      <line x1="427" y1="98" x2="427" y2="328" stroke="var(--line)" stroke-dasharray="5 4"/>
      <line x1="92" y1="213" x2="762" y2="213" stroke="var(--line)" stroke-dasharray="5 4"/>

      <rect x="444" y="106" width="306" height="96" rx="8" fill="var(--surface)" stroke="var(--c-act6)" stroke-width="1.8"/>
      <text x="458" y="128" font-size="12.5" font-weight="800" fill="var(--c-act6)">ASYMMETRIC FRONTIER WEDGES</text>
      <circle cx="476" cy="150" r="6" fill="var(--m-act7)"/><text x="490" y="154" font-size="12">Bitemporal PIT Store &amp; Rust L3 LOB Sim</text>
      <circle cx="476" cy="172" r="6" fill="var(--m-act2)"/><text x="490" y="176" font-size="12">DeFi v4 Hooks / Solver Auctions / Event Arb</text>
      <circle cx="476" cy="192" r="6" fill="var(--m-act3)"/><text x="490" y="196" font-size="12">Nodal Power BESS &amp; Small-Cap Cross-Asset</text>

      <rect x="112" y="106" width="296" height="96" rx="8" fill="var(--surface)" stroke="var(--line-2)"/>
      <text x="126" y="128" font-size="12.5" font-weight="800" fill="var(--c-act4)">INSTITUTIONAL FORTRESS ($50M+ Infra)</text>
      <circle cx="140" cy="154" r="6" fill="var(--m-act4)"/><text x="154" y="158" font-size="12">Multi-Pod Global Equity Internal Crossing</text>
      <circle cx="140" cy="178" r="6" fill="var(--m-act1)"/><text x="154" y="182" font-size="12">FPGA / Microwave CME–Nasdaq Colocation</text>

      <rect x="112" y="226" width="296" height="86" rx="8" fill="var(--surface)" stroke="var(--c-crisis)"/>
      <text x="126" y="248" font-size="12.5" font-weight="800" fill="var(--c-crisis)">DEAD ZONE · COMMODITIZED / CROWDED</text>
      <text x="126" y="272" font-size="12" fill="var(--ink-2)">• Naive S&amp;P 500 daily OHLCV XGBoost</text>
      <text x="126" y="294" font-size="12" fill="var(--ink-2)">• Unhedged short-vol / static v3 LPing</text>

      <rect x="444" y="226" width="306" height="86" rx="8" fill="var(--surface)" stroke="var(--c-act1)"/>
      <text x="458" y="248" font-size="12.5" font-weight="800" fill="var(--c-act1)">EDUCATION &amp; OPEN-SOURCE LEVERAGE</text>
      <text x="458" y="272" font-size="12" fill="var(--ink-2)">• Interactive ℙ↔ℚ Atlas &amp; DeFi Microstructure Book</text>
      <text x="458" y="294" font-size="12" fill="var(--ink-2)">• DSR-Ops Leakage Benchmark &amp; Tax-Convex APIs</text>

      <text x="427" y="352" text-anchor="middle" class="mono" font-size="12" fill="var(--ink-2)">← Requires $100M+ Colocation ····· Accessibility to Nimble Quants &amp; Founders →</text>
    """
    plates.append({
        "id": "p14", "slug": "14-opportunity-whitespace-map", "act": "Act VI · Opportunities",
        "title": "Plate 14 · The 2026–2030 Opportunity Quadrant: Structural Moat vs. Nimble Accessibility",
        "say": "Avoid head-on collisions with $60B pod fortresses or crowded OHLCV ML—target capacity-shielded alpha wedges, bitemporal/LOB developer infrastructure, and interactive quant pedagogy.",
        "svg": wrap_svg("p14", "0 0 820 390", "Quadrant map plotting quantitative finance opportunities by structural moat versus capital accessibility", p14_body, standalone),
    })

    # Plate 15: Track A Structural Alpha Taxonomy (Horizon vs Capital Floor)
    p15_body = """
      <text x="28" y="32" class="mono" font-size="12" font-weight="700" fill="var(--ink-3)">PLATE 15 · TRACK A STRUCTURAL ALPHA BLUEPRINT (SOLO RETAIL TO BOUTIQUE DESK)</text>
      <text x="28" y="58" class="serif" font-size="18.5" font-weight="800">Six Forced-Counterparty Engines Plotted by Holding Horizon vs. Capital Floor</text>

      <rect x="28" y="78" width="764" height="292" rx="10" fill="var(--surface-2)" stroke="var(--line)"/>
      <line x1="108" y1="328" x2="762" y2="328" stroke="var(--line-2)" stroke-width="1.6"/>
      <line x1="108" y1="98" x2="108" y2="328" stroke="var(--line-2)" stroke-width="1.6"/>

      <text x="98" y="132" text-anchor="end" class="mono" font-size="11.5" fill="var(--ink-2)">$250k+ ISO</text>
      <text x="98" y="214" text-anchor="end" class="mono" font-size="11.5" fill="var(--ink-2)">$25k–$50k</text>
      <text x="98" y="298" text-anchor="end" class="mono" font-size="11.5" fill="var(--c-act6)">$2k–$15k</text>
      <line x1="108" y1="252" x2="762" y2="252" stroke="var(--c-act6)" stroke-dasharray="5 4"/>
      <text x="754" y="244" text-anchor="end" font-size="11.5" font-weight="800" fill="var(--c-act6)">↑ Tier-2 Python / Options · ↓ Tier-1 Solo Sweet Spot</text>

      <rect x="336" y="106" width="246" height="48" rx="8" fill="var(--surface)" stroke="var(--c-act3)" stroke-width="1.8"/>
      <text x="350" y="127" font-size="12" font-weight="800" fill="var(--c-act3)">#04 Nodal Power INC/DEC</text>
      <text x="350" y="144" font-size="11.5" fill="var(--ink-2)">Weather ramp vs utility DAM</text>

      <rect x="128" y="176" width="222" height="52" rx="8" fill="var(--surface)" stroke="var(--c-act7)" stroke-width="1.8"/>
      <text x="140" y="197" font-size="12" font-weight="800" fill="var(--c-act7)">#02 0DTE Gamma &amp; Dispersion</text>
      <text x="140" y="215" font-size="11.5" fill="var(--ink-2)">OPRA signed flow · Defined risk</text>

      <rect x="372" y="176" width="218" height="52" rx="8" fill="var(--surface)" stroke="var(--c-act2)" stroke-width="1.8"/>
      <text x="384" y="197" font-size="12" font-weight="800" fill="var(--c-act2)">#01 v4 Hook + Perp-Hedged LP</text>
      <text x="384" y="215" font-size="11.5" fill="var(--ink-2)">Fees + Funding − Mitigated LVR</text>

      <rect x="128" y="264" width="204" height="52" rx="8" fill="var(--surface)" stroke="var(--c-act6)" stroke-width="2"/>
      <text x="140" y="285" font-size="12" font-weight="800" fill="var(--c-act6)">#06 Prediction Ladder Parity</text>
      <text x="140" y="303" font-size="11.5" fill="var(--ink-2)">Dutch-book &amp; CME/Deribit RV</text>

      <rect x="346" y="264" width="200" height="52" rx="8" fill="var(--surface)" stroke="var(--c-act6)" stroke-width="2"/>
      <text x="358" y="285" font-size="12" font-weight="800" fill="var(--c-act6)">#05 SEC 10-K Supply-Chain</text>
      <text x="358" y="303" font-size="11.5" fill="var(--ink-2)">Customer → small-cap lag</text>

      <rect x="560" y="264" width="194" height="52" rx="8" fill="var(--surface)" stroke="var(--c-act6)" stroke-width="2"/>
      <text x="572" y="285" font-size="12" font-weight="800" fill="var(--c-act6)">#03 Tax-Loss &amp; Spin-Offs</text>
      <text x="572" y="303" font-size="11.5" fill="var(--ink-2)">Dec TLH &amp; ETF cap orphans</text>

      <text x="435" y="352" text-anchor="middle" class="mono" font-size="12" fill="var(--ink-2)">Sub-Minute / Intraday ····· Holding Horizon ····· Multi-Day / 6-Week Swing →</text>
    """
    plates.append({
        "id": "p15", "slug": "15-track-a-alpha-taxonomy", "act": "Track A · Structural Alpha",
        "title": "Plate 15 · Track A Structural Alpha Map: Holding Horizon vs. Minimum Viable Capital",
        "say": "Three Track A engines (#06 Prediction Parity, #05 SEC Supply-Chain Lead-Lag, and #03 Tax-Loss / Spin-Off Forced Flows) sit squarely in the $2k–$50k solo-quant sweet spot.",
        "svg": wrap_svg("p15", "0 0 820 390", "Map of all six Track A structural alpha strategies plotted across holding horizon and minimum capital", p15_body, standalone),
    })

    return plates
