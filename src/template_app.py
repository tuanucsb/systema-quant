# -*- coding: utf-8 -*-
"""Renders the self-contained Systema Mercatuum HTML edition (7 Views, 18 Stops, 10 Equations, 34-Node Graph, 5 Labs, 48 Books & 15 Opportunities)."""
import html
import json
import re
from src.template_css import APP_CSS
from src.template_js import APP_JS


def pq(s: str) -> str:
    txt = str(s)
    txt = re.sub(r"(\w)'(\w)", r"\1’\2", txt)
    txt = re.sub(r'(^|[\s(\[—–:-])"', r"\1“", txt)
    txt = txt.replace('"', "”")
    return txt


def esc(s: str) -> str:
    return html.escape(pq(str(s)), quote=True)


def esc_raw(s: str) -> str:
    return html.escape(str(s), quote=True)


SVG_SPRITE = """<svg xmlns="http://www.w3.org/2000/svg" hidden aria-hidden="true">
  <symbol id="ic-search" viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></symbol>
  <symbol id="ic-spark" viewBox="0 0 24 24"><path d="m12 3 2.2 5.8L20 11l-5.8 2.2L12 19l-2.2-5.8L4 11l5.8-2.2L12 3Z"/></symbol>
  <symbol id="ic-download" viewBox="0 0 24 24"><path d="M12 4v11m0 0-4-4m4 4 4-4M4 19h16"/></symbol>
</svg>"""


def render_app(
    meta, acts, lanes, floors, traps, spec_rows, threads, stops, dissectors,
    glossary, tree_nodes, pathways, myths, ledger, books, book_cats, book_gaps,
    opps, opp_tracks, track_a_matrix, plates
) -> str:
    plates_by_id = {p["id"]: p for p in plates}
    acts_by_id = {a["id"]: a for a in acts}

    hero_cover_svg = plates_by_id["p01"]["svg"].replace("p01-", "hero-p01-")
    opp_quad_svg = plates_by_id["p14"]["svg"].replace("p14-", "opp-p14-")
    track_a_svg = plates_by_id["p15"]["svg"].replace("p15-", "ta-p15-")

    track_a_rows_html = "".join(
        f'<tr><th scope="row">{esc(r["opp"])}</th>'
        f'<td data-lbl="Min Capital" style="font-family:var(--mono);font-size:13px;">{esc(r["min_cap"])}</td>'
        f'<td data-lbl="Data Cost">{esc(r["data_cost"])}</td>'
        f'<td data-lbl="Latency">{esc(r["latency"])}</td>'
        f'<td data-lbl="Gross Edge" style="font-family:var(--mono);font-size:13px;">{esc(r["gross_edge"])}</td>'
        f'<td data-lbl="Retail Verdict"><strong style="color:var(--c-act6);">{esc(r["retail_tier"])}</strong></td></tr>'
        for r in track_a_matrix
    )

    floors_html = "".join(
        f'<button type="button" class="floor-btn" data-floor="{i}" aria-pressed="{"true" if i == 0 else "false"}" style="--fc:{fl["color"]}" onclick="selectFloor({i})">'
        f'<span class="floor-bar" aria-hidden="true"></span>'
        f'<span><strong style="display:block;font-size:16px;">{esc(fl["name"])}</strong><span style="font-size:14.5px;color:var(--ink-2);">{esc(fl["one_line"])}</span></span>'
        f'<span style="font-family:var(--mono);font-size:12px;color:var(--ink-3);white-space:nowrap;">{esc(fl["badge"])}</span></button>'
        for i, fl in enumerate(floors)
    )

    traps_html = "".join(
        f'<article class="trap-quiz-card"><div><span class="pill-tag"><strong style="color:var(--c-crisis);">{esc(tr["num"])}</strong> {esc(tr["tag"])}</span>'
        f'<h3 style="font-size:17.5px;margin-block:6px;">{esc(tr["title"])}</h3><p style="font-size:15px;color:var(--ink-2);">{esc(tr["q"])}</p></div>'
        f'<div><div class="quiz-choices">'
        f'<button type="button" class="quiz-opt" onclick="answerMirrorTrap({idx}, \'trap\')">{esc(tr["opt_trap"])}</button>'
        f'<button type="button" class="quiz-opt" onclick="answerMirrorTrap({idx}, \'wise\')">{esc(tr["opt_wise"])}</button>'
        f'</div><div id="trap-rev-{idx}" class="quiz-reveal" hidden style="margin-block-start:10px;"></div></div></article>'
        for idx, tr in enumerate(traps)
    )

    spec_rows_html = "".join(
        f'<tr><th scope="row">{esc(r["part"])}</th>'
        f'<td data-lbl="1973 BSM">{esc(r["bsm"])}</td>'
        f'<td data-lbl="Rough Vol">{esc(r["rough_vol"])}</td>'
        f'<td data-lbl="Pod StatArb">{esc(r["statarb"])}</td>'
        f'<td data-lbl="LOB / HFT">{esc(r["lob"])}</td>'
        f'<td data-lbl="2026 Frontier">{esc(r["frontier"])}</td></tr>'
        for r in spec_rows
    )

    threads_html = "".join(
        f'<button type="button" class="thread-btn" data-thread="{i}" aria-pressed="{"true" if i == 0 else "false"}" onclick="selectThread({i})">'
        f'<span class="eyebrow" style="margin-block-end:3px;">{esc(th["tag"])}</span>{esc(th["q"])}</button>'
        for i, th in enumerate(threads)
    )

    act_rail_html = "".join(
        f'<button type="button" class="act-pill" data-act="{ac["id"]}" aria-pressed="{"true" if i == 0 else "false"}" style="--ac:{ac["color"]}" onclick="jumpActFirstStop(\'{ac["id"]}\')">'
        f'<span style="display:block;font-family:var(--mono);font-size:12px;font-weight:700;color:{ac["color"]};">Act {ac["roman"]} · {esc(ac["stops_span"])}</span>'
        f'<strong style="font-size:13.5px;">{esc(ac["name"])}</strong></button>'
        for i, ac in enumerate(acts)
    )

    stop_dots_html = "".join(
        f'<button type="button" class="stop-dot" data-sidx="{idx}" style="--sc:{acts_by_id[st["act"]]["color"]}" '
        f'title="Stop {st["num"]}: {esc(st["title"])}" onclick="goToStop({idx})">{st["num"]:02d}</button>'
        for idx, st in enumerate(stops)
    )

    crisis_pill = '<span class="pill-tag" style="color:var(--c-crisis);padding:1px 6px;">CRISIS</span>'
    stairs_html = ""
    for ac in acts:
        ac_stops = [s for s in stops if s["act"] == ac["id"]]
        cards = "".join(
            f'<button type="button" class="door-card" onclick="goToStop({s["num"] - 1})">'
            f'<div style="display:flex;justify-content:space-between;width:100%;"><span style="font-family:var(--mono);font-size:12px;font-weight:700;color:{ac["color"]};">Stop {s["num"]:02d}</span>'
            f'{crisis_pill if s["crisis_flag"] else ""}</div>'
            f'<strong style="font-size:15.5px;">{esc(s["title"])}</strong>'
            f'<span style="font-size:14px;color:var(--ink-2);">{esc(s["core_plain_read"])}</span></button>'
            for s in ac_stops
        )
        stairs_html += (
            f'<div class="sec-card" style="border-block-start:4px solid {ac["color"]};">'
            f'<span class="eyebrow" style="color:{ac["color"]};">Act {ac["roman"]} · {esc(ac["stops_span"])} · {esc(ac["sources"])}</span>'
            f'<h3 style="font-size:21px;margin-block-end:4px;">{esc(ac["name"])}</h3>'
            f'<p style="color:var(--ink-2);font-size:15px;margin-block-end:14px;">{esc(ac["summary"])}</p>'
            f'<div class="cards-3">{cards}</div></div>'
        )

    eq_btns_html = "".join(
        f'<button type="button" class="tool-pill eq-pick-btn" data-eqidx="{idx}" aria-pressed="{"true" if idx == 0 else "false"}" onclick="selectEquation({idx})">'
        f'<span style="font-family:var(--mono);color:{acts_by_id[eq["act"]]["color"]};">#{eq["num"]}</span> '
        f'<span>{esc(eq["title"].split("(")[0].strip())}</span></button>'
        for idx, eq in enumerate(dissectors)
    )

    pathway_opts_html = "".join(
        f'<option value="{esc_raw(pw["id"])}">{esc(pw["name"])} ({esc(pw["badge"])})</option>'
        for pw in pathways
    )

    book_cat_btns = "".join(
        f'<button type="button" class="tool-pill" data-bcat="{esc_raw(c["id"])}" aria-pressed="{"true" if idx == 0 else "false"}" onclick="setBookCat(\'{esc_raw(c["id"])}\')">{esc(c["name"])}</button>'
        for idx, c in enumerate(book_cats)
    )

    book_gaps_html = "".join(
        f'<article class="sec-card" style="margin-block-end:0;padding:18px;border-block-start:4px solid var(--c-act7);">'
        f'<h3 style="font-size:17.5px;margin-block-end:6px;">{esc(g["gap"])}</h3>'
        f'<p style="font-size:14.5px;color:var(--ink-2);margin-block-end:6px;"><strong>Audit Finding:</strong> {esc(g["evidence"])}</p>'
        f'<p style="font-size:14.5px;color:var(--c-act6);margin:0;"><strong>Opportunity:</strong> {esc(g["opportunity"])}</p></article>'
        for g in book_gaps
    )

    opp_track_btns = "".join(
        f'<button type="button" class="tool-pill" data-otrack="{esc_raw(t["id"])}" aria-pressed="{"true" if idx == 0 else "false"}" onclick="setOppTrack(\'{esc_raw(t["id"])}\')">{esc(t["name"])}</button>'
        for idx, t in enumerate(opp_tracks)
    )

    ledger_html = "".join(
        f'<tr><th scope="row">{esc(row["item"])}</th>'
        f'<td data-lbl="Domain">{esc(row["sector"])}</td>'
        f'<td data-lbl="Broken Model" style="font-family:var(--mono);font-size:13px;">{esc(row["model"])}</td>'
        f'<td data-lbl="Real-World Outcome">{esc(row["outcome"])}</td>'
        f'<td data-lbl="Field Upgrade"><strong style="color:var(--c-act2);">{esc(row["verdict"])}</strong></td>'
        f'<td data-lbl="Source"><a href="{esc_raw(row["url"])}" target="_blank" rel="noopener noreferrer">{esc(row["ref_label"])} ↗</a></td></tr>'
        for row in ledger
    )

    myths_html = "".join(
        f'<article class="sec-card" style="margin-block-end:0;padding:18px;border-color:color-mix(in oklab, var(--c-crisis) 35%, var(--line));">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-block-end:6px;">'
        f'<span class="pill-tag" style="color:var(--c-crisis);">Trap #{m["num"]:02d} · {esc(m["cat"])}</span>'
        f'<button type="button" class="tool-pill" onclick="switchView(\'journey\',\'{m["stop"]}\',true)">{m["stop"].upper()} →</button></div>'
        f'<p style="font-weight:800;font-size:15.5px;color:var(--c-crisis);margin-block-end:6px;">{esc(m["myth"])}</p>'
        f'<p style="font-weight:700;font-size:15px;color:var(--c-act2);margin-block-end:6px;">Desk Reality: {esc(m["truth"])}</p>'
        f'<p style="font-size:14.5px;color:var(--ink-2);margin:0;">{esc(m["detail"])}</p></article>'
        for m in myths
    )

    plates_html = "".join(
        f'<figure class="sec-card"><div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-block-end:8px;">'
        f'<div><span class="eyebrow" style="margin:0;">{esc(p["act"])}</span><h3 style="font-size:18.5px;margin:0;">{esc(p["title"])}</h3></div>'
        f'<a class="tool-pill" href="plates/{esc_raw(p["slug"])}.svg" download="{esc_raw(p["slug"])}.svg">'
        f'<svg class="ic" width="16" height="16" aria-hidden="true"><use href="#ic-download"/></svg><span>Download SVG</span></a></div>'
        f'<div class="plate-svg-wrap">{p["svg"]}</div>'
        f'<figcaption style="font-size:15px;color:var(--ink-2);margin-block-start:8px;">{esc(p["say"])}</figcaption></figure>'
        for p in plates
    )

    payload = json.dumps({
        "acts": acts, "lanes": lanes, "floors": floors, "traps": traps,
        "threads": threads, "stops": stops, "dissectors": dissectors,
        "glossary": glossary, "tree": tree_nodes, "pathways": pathways,
        "books": books, "bookCats": book_cats, "opps": opps, "oppTracks": opp_tracks,
        "plates": plates,
    }, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="color-scheme" content="light dark">
  <script>
    try {{
      document.querySelector('meta[name="color-scheme"]').content = localStorage.getItem("systema-quant-color-scheme") ?? "light dark";
    }} catch (e) {{}}
  </script>
  <title>{esc(meta["title"])} · {esc(meta["subtitle"])}</title>
  <meta name="description" content="{esc(meta["eyebrow"])} — {esc(meta["subtitle"])}">
  <meta property="og:title" content="Systema Mercatuum · Quantitative Finance, 52-Book Canon &amp; Frontier Opportunities">
  <meta property="og:description" content="18 step-by-step quantitative finance lessons, 10 decoded equations with live Q↔P measure switch, 34-node lineage cladogram, 5 interactive quant labs, 52 canonical books, and 15 asymmetric 2026–2030 opportunities.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://tuanucsb.github.io/systema-quant/">
  <link rel="canonical" href="https://tuanucsb.github.io/systema-quant/">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600..900;1,9..144,600..800&family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400..800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">
  <style>{APP_CSS}</style>
</head>
<body>
  {SVG_SPRITE}
  <div id="scrollProgress"></div>
  <a href="#main-heading" class="skip-link visually-hidden">Skip to main content</a>
  <div id="srAnnouncer" class="visually-hidden" aria-live="polite"></div>

  <header class="site-head">
    <div class="head-wrap">
      <a class="brand" href="#overview" onclick="switchView('overview', null, true);return false;">
        <span class="brand-mark" aria-hidden="true">
          <i style="background:var(--m-act1)"></i><i style="background:var(--m-act2)"></i><i style="background:var(--m-act3)"></i>
          <i style="background:var(--m-act4)"></i><i style="background:var(--m-act6)"></i><i style="background:var(--m-act7)"></i>
        </span>
        <span lang="la">{esc(meta["title"])}</span>
      </a>

      <nav class="site-nav" aria-label="Primary sections">
        <button type="button" class="nav-link" data-nav-view="overview" aria-current="page" onclick="switchView('overview', null, true)">Overview</button>
        <button type="button" class="nav-link" data-nav-view="journey" onclick="switchView('journey', null, true)">Journey <span class="nav-count">{len(stops)}</span></button>
        <button type="button" class="nav-link" data-nav-view="dissector" onclick="switchView('dissector', null, true)">Equations <span class="nav-count">{len(dissectors)}</span></button>
        <button type="button" class="nav-link" data-nav-view="tree" onclick="switchView('tree', null, true)">Graph <span class="nav-count">{len(tree_nodes)}</span></button>
        <button type="button" class="nav-link" data-nav-view="labs" onclick="switchView('labs', null, true)">Labs <span class="nav-count">6</span></button>
        <button type="button" class="nav-link" data-nav-view="books" onclick="switchView('books', null, true)">Books <span class="nav-count">{len(books)}</span></button>
        <button type="button" class="nav-link" data-nav-view="opps" onclick="switchView('opps', null, true)">Opportunities <span class="nav-count">{len(opps)}</span></button>
      </nav>

      <div class="head-tools">
        <button type="button" class="tool-pill" onclick="openSearch('search')" aria-label="Search lessons, books, equations, and glossary">
          <svg class="ic" width="16" height="16" aria-hidden="true"><use href="#ic-search"/></svg>
          <span class="hide-sm">Search /</span>
        </button>
        <button type="button" id="measureBtn" class="tool-pill" aria-pressed="false" onclick="toggleMeasure()" aria-label="Switch between Q risk-neutral pricing measure and P physical alpha measure">
          <span style="font-family:var(--mono);color:var(--c-act3);">ℙ</span> <span class="hide-xs">Alpha &amp; Risk</span>
        </button>
        <button type="button" id="expertBtn" class="tool-pill hide-sm" aria-pressed="false" onclick="toggleExpertMode()">
          <svg class="ic" width="16" height="16" aria-hidden="true"><use href="#ic-spark"/></svg>
          <span>{esc(meta["rigor_label"])}</span>
        </button>
        <button type="button" id="themeBtn" class="tool-pill" onclick="toggleColorScheme()" aria-label="Toggle color scheme">
          <span id="themeBtnLabel">Dark</span>
        </button>
      </div>
    </div>
  </header>

  <main class="wrap">
    <!-- 1. OVERVIEW -->
    <section id="view-overview">
      <div class="hero-grid">
        <div>
          <span class="eyebrow">{esc(meta["eyebrow"])}</span>
          <h1 id="main-heading" tabindex="-1" class="hero-title">
            <span lang="la">{esc(meta["title"])}:</span> <em class="hero-accent">{esc(meta["subtitle"])}</em>
          </h1>
          <div class="spectrum-bar" aria-hidden="true">
            <span style="background:var(--m-act1)"></span><span style="background:var(--m-act2)"></span>
            <span style="background:var(--m-act3)"></span><span style="background:var(--m-act4)"></span>
            <span style="background:var(--m-act6)"></span><span style="background:var(--m-act7)"></span>
          </div>
          <p class="lede">A ground-up, intuition-first visual atlas unifying sell-side mathematical finance (<strong>ℚ-measure</strong>), buy-side statistical arbitrage &amp; pod engineering (<strong>ℙ-measure</strong>), limit-order-book microstructure, leakage-proof financial ML, the <strong>52-book canon</strong>, and <strong>15 asymmetric 2026–2030 opportunities</strong>.</p>
          <div class="edition-ledger">
            <span><strong>5</strong> Ground-Up Floors</span><span>·</span>
            <span><strong>18</strong> 6-Beat Stops</span><span>·</span>
            <span><strong>10</strong> Decoded Equations</span><span>·</span>
            <span><strong>34-Node</strong> Graph</span><span>·</span>
            <span><strong>52</strong> Books</span><span>·</span>
            <span><strong>15</strong> Opportunities</span>
          </div>
          <div class="cta-row">
            <button type="button" id="resumeStopBtn" class="btn-primary" onclick="switchView('journey', null, true)">Start Step-by-Step (Stop 01) →</button>
            <button type="button" class="btn-ghost" onclick="switchView('tree', null, true)">Explore 34-Node Graph →</button>
            <button type="button" class="btn-ghost" onclick="switchView('books', null, true)">Browse 52-Book Canon →</button>
            <button type="button" class="btn-ghost" onclick="switchView('opps', null, true)">2026 Opportunity Radar →</button>
          </div>
        </div>
        <div class="plate-svg-wrap">{hero_cover_svg}</div>
      </div>

      <div class="door-grid" aria-label="Start by your goal">
        <button type="button" class="door-card" onclick="switchView('journey','stop-01',true)">
          <span class="eyebrow" style="color:var(--c-act1);margin:0;">Door 1 · Master the Field</span>
          <strong style="font-size:16.5px;">Walk All 18 Guided Lessons →</strong>
          <span style="font-size:14.5px;color:var(--ink-2);">From Kelly ergodicity &amp; Itô calculus to Rough Vol, RMT, LOBs &amp; DeFi LVR.</span>
        </button>
        <button type="button" class="door-card" onclick="switchView('books','all',true)">
          <span class="eyebrow" style="color:var(--c-act3);margin:0;">Door 2 · Complete Reading Map</span>
          <strong style="font-size:16.5px;">Filter All 52 Quant Books &amp; Free PDFs →</strong>
          <span style="font-size:14.5px;color:var(--ink-2);">Every classic &amp; 2025 text ranked by what it teaches best—and what it misses.</span>
        </button>
        <button type="button" class="door-card" onclick="switchView('opps','all',true)">
          <span class="eyebrow" style="color:var(--c-act6);margin:0;">Door 3 · Build &amp; Deploy</span>
          <strong style="font-size:16.5px;">Inspect 15 Uncrowded Opportunities →</strong>
          <span style="font-size:14.5px;color:var(--ink-2);">Capacity-shielded alpha wedges, Bitemporal/LOB FinTech infra &amp; book gaps.</span>
        </button>
      </div>

      <div class="sec-card">
        <span class="eyebrow">Principle 1 · One Architectural Spine Read Ground-Up</span>
        <h2 style="font-size:25px;">Five Architectural Floors: each floor solves the blowup that broke the floor below</h2>
        <div class="floors-building" role="group" aria-label="Architectural floors">{floors_html}</div>
        <div id="floorDetail" class="floor-detail" aria-live="polite"></div>
      </div>

      <div class="sec-card">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;">
          <div>
            <span class="eyebrow" style="color:var(--c-crisis);">Prologue · Cold-Open Quantitative Intuition Test</span>
            <h2 style="font-size:25px;">Three 10-second paradoxes where smart intuition misfires</h2>
          </div>
          <span id="mirrorScoreBadge" class="pill-tag">Intuition Checked: 0 / {len(traps)}</span>
        </div>
        <div class="mirror-grid">{traps_html}</div>
      </div>

      <div class="sec-card">
        <span class="eyebrow">Principle 2 · One Picture That Repeats Across Every Subfield</span>
        <h2 style="font-size:25px;">The 7-Part Quant Spec-Board Across Five Historical Regimes</h2>
        <div tabindex="0" role="region" aria-labelledby="spec-cap" class="table-wrapper">
          <table class="data-table">
            <caption id="spec-cap">Comparative 7-Slot Desk Architecture Across Quantitative Finance Eras</caption>
            <thead><tr><th>Spec-Board Slot</th><th>1973 Black–Scholes</th><th>Rough &amp; Stoch Vol</th><th>Pod Factor StatArb</th><th>L3 LOB &amp; HFT</th><th>2026 ML / DeFi Frontier</th></tr></thead>
            <tbody>{spec_rows_html}</tbody>
          </table>
        </div>
      </div>

      <div class="sec-card">
        <span class="eyebrow">Principle 3 · Vertical Synthesis Threads</span>
        <h2 style="font-size:25px;">Six Deep Questions Cutting Across Quantitative Finance</h2>
        <div class="threads-grid">{threads_html}</div>
        <div id="threadOut" aria-live="polite"></div>
      </div>
    </section>

    <!-- 2. JOURNEY (18 STOPS) -->
    <section id="view-journey" hidden>
      <div class="spine-wrap">
        <div class="orient-banner"><strong>How to study here:</strong> Every stop follows six calm beats—30-Second Digest, Historical Crisis, Core Intuition (tap dotted terms for inline glossary popovers), Master Equation + 100% Symbol Table, Vector Plate + 7-Slot Spec-Board, and Verified Primary Sources. Use <code>←</code> / <code>→</code> keys to step, or flip <strong>ℚ ↔ ℙ</strong> in the header.</div>
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-block-end:12px;">
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
            <h2 style="font-size:27px;margin:0;">6-Act Mastery Journey</h2>
            <span id="progressCounter" class="pill-tag">Completed 0 / {len(stops)}</span>
          </div>
          <div style="display:flex;gap:6px;">
            <button type="button" id="jModeCardBtn" class="tool-pill" aria-pressed="true" onclick="setJourneyMode('card')">Guided Lesson</button>
            <button type="button" id="jModeStairsBtn" class="tool-pill" aria-pressed="false" onclick="setJourneyMode('stairs')">6-Act Syllabus Map</button>
          </div>
        </div>
        <div class="act-rail" role="group" aria-label="Jump by Act">{act_rail_html}</div>
        <div class="stop-scrubber" role="group" aria-label="Curriculum stops">{stop_dots_html}</div>
        <div id="stopCardMount" aria-live="polite"></div>
        <div id="stairsMount" hidden>{stairs_html}</div>
      </div>
    </section>

    <!-- 3. EQUATION DISSECTOR (10 MASTER EQUATIONS) -->
    <section id="view-dissector" hidden>
      <div class="orient-banner"><strong>How to use the Equation Dissector:</strong> Select any of the 10 cornerstone formulas of Quantitative Finance, click any color-coded term (or row in the 100% Symbol Table) to unpack its plain meaning and desk pitfall, and toggle <strong>ℚ ↔ ℙ</strong> to watch drifts and pricing kernels transform live.</div>
      <div class="filter-row" role="group" aria-label="Select master equation">{eq_btns_html}</div>
      <div id="eqDissectorMount" aria-live="polite"></div>
    </section>

    <!-- 4. KNOWLEDGE & BOOK LINEAGE GRAPH (34 NODES) -->
    <section id="view-tree" hidden>
      <div class="orient-banner"><strong>Interactive Quantitative Finance Cladogram:</strong> Every theorem, surface, portfolio cleaner, and DeFi primitive rests on older foundations (<code>← Rests On</code>) and unlocks downstream edges (<code>→ Powers</code>). Choose a <strong>Career Pathway</strong> or <strong>Measure Lens</strong> below to illuminate your exact study sequence and linked textbooks.</div>
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-block-end:14px;">
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
          <label for="pathwaySelect" style="font-weight:700;font-size:14px;">Career / Study Pathway:</label>
          <select id="pathwaySelect" class="tool-pill" style="border-radius:var(--r-sm);" onchange="setPathway(this.value)">{pathway_opts_html}</select>
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;">
          <button type="button" class="tool-pill" data-tlens="all" aria-pressed="true" onclick="setTreeLens('all')">All</button>
          <button type="button" class="tool-pill" data-tlens="Q" aria-pressed="false" onclick="setTreeLens('Q')"><span class="adot" style="background:var(--m-act2)"></span>ℚ Pricing</button>
          <button type="button" class="tool-pill" data-tlens="P" aria-pressed="false" onclick="setTreeLens('P')"><span class="adot" style="background:var(--m-act3)"></span>ℙ Alpha</button>
          <button type="button" class="tool-pill" data-tlens="Micro" aria-pressed="false" onclick="setTreeLens('Micro')"><span class="adot" style="background:var(--m-act4)"></span>Micro / HFT</button>
          <button type="button" class="tool-pill" data-tlens="ML" aria-pressed="false" onclick="setTreeLens('ML')"><span class="adot" style="background:var(--m-act6)"></span>Quant ML</button>
          <button type="button" class="tool-pill" data-tmode="svg" aria-pressed="true" onclick="setTreeView('svg')">Cladogram</button>
          <button type="button" class="tool-pill" data-tmode="cards" aria-pressed="false" onclick="setTreeView('cards')">Cards</button>
        </div>
      </div>
      <div class="sec-card" id="treeMount"></div>
      <div class="sec-card" id="treeInspectorMount" aria-live="polite"></div>
    </section>

    <!-- 5. INTERACTIVE QUANT LABORATORIES (6 SIMULATORS) -->
    <section id="view-labs" hidden>
      <div class="filter-row" role="group" aria-label="Select interactive laboratory">
        <button type="button" class="tool-pill" data-lab-btn="lab-kelly" aria-pressed="true" onclick="selectLab('lab-kelly')">Lab 1 · Ergodicity &amp; Kelly</button>
        <button type="button" class="tool-pill" data-lab-btn="lab-vol" aria-pressed="false" onclick="selectLab('lab-vol')">Lab 2 · Vol Smile &amp; Greeks</button>
        <button type="button" class="tool-pill" data-lab-btn="lab-exec" aria-pressed="false" onclick="selectLab('lab-exec')">Lab 3 · Almgren–Chriss &amp; √Q</button>
        <button type="button" class="tool-pill" data-lab-btn="lab-dsr" aria-pressed="false" onclick="selectLab('lab-dsr')">Lab 4 · Deflated Sharpe Grid</button>
        <button type="button" class="tool-pill" data-lab-btn="lab-opp" aria-pressed="false" onclick="selectLab('lab-opp')">Lab 5 · Moat Radar</button>
        <button type="button" class="tool-pill" data-lab-btn="lab-tracka" aria-pressed="false" onclick="selectLab('lab-tracka')">Lab 6 · Track A Alpha Sim</button>
      </div>
      <div class="sec-card" id="labMount" aria-live="polite"></div>
    </section>

    <!-- 6. COMPLETE 52-BOOK QUANTITATIVE FINANCE CANON -->
    <section id="view-books" hidden>
      <div class="orient-banner"><strong>The Complete 52-Book Quantitative Finance Library:</strong> Every canonical textbook, modern practitioner manual (including Paleologo 2025, Bouchaud, Gatheral, AFML), and <strong>100% Free Official PDF / Open-Access Monograph</strong>—annotated with what each book teaches best and its critical blind spot.</div>
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-block-end:12px;">
        <div>
          <span class="eyebrow">8 Subfields · Print Classics + Open-Access PDFs</span>
          <h2 style="font-size:27px;margin:0;">Quantitative Finance Bookshelf &amp; Gap Audit</h2>
        </div>
        <span id="booksCountLabel" class="pill-tag">Showing {len(books)} of {len(books)} Canonical Works</span>
      </div>
      <div class="filter-row">{book_cat_btns}</div>
      <div class="book-search-row">
        <input id="bookSearchInput" type="search" class="search-input" placeholder="Filter books by author, topic, Shreve, Gatheral, Paleologo, DeFi, C++..." oninput="setBookQuery(this.value)" aria-label="Filter quantitative finance books">
        <button type="button" id="freeBooksBtn" class="tool-pill" aria-pressed="false" onclick="toggleBookFree()">Free PDFs &amp; Open Access Only</button>
      </div>
      <div id="booksMount" style="margin-block-end:26px;" aria-live="polite"></div>

      <div class="sec-card">
        <span class="eyebrow" style="color:var(--c-act7);">Publishing &amp; Curriculum Gap Audit</span>
        <h2 style="font-size:24px;">Four Missing Books Exposed by Auditing the Canon</h2>
        <div class="cards-2">{book_gaps_html}</div>
      </div>
    </section>

    <!-- 7. 2026-2030 OPPORTUNITIES, BLOWUP LEDGER, TRAPS & SVG PLATES -->
    <section id="view-opps" hidden>
      <div class="orient-banner"><strong>2026–2030 Quantitative Opportunity Atlas:</strong> Concrete, structurally grounded wedges across <strong>Alpha &amp; Market Structure</strong>, <strong>FinTech / Data Infrastructure</strong>, and <strong>Interactive Pedagogy</strong>—each naming the forced counterparty, math stack, and #1 failure trap.</div>

      <figure class="sec-card">
        <div class="plate-svg-wrap">{opp_quad_svg}</div>
        <figcaption style="font-size:14.5px;color:var(--ink-2);margin-block-start:8px;">{esc(plates_by_id["p14"]["say"])}</figcaption>
      </figure>

      <div class="filter-row" role="group" aria-label="Filter opportunities by track">
        {opp_track_btns}
        <button type="button" id="togglePlaybooksBtn" class="tool-pill" aria-expanded="false" onclick="toggleAllPlaybooks()">Expand All Track A Playbooks</button>
        <button type="button" class="tool-pill" style="border-color:var(--c-act2);color:var(--c-act2);" onclick="switchView('labs','lab-tracka',true)">Open Lab 6: Track A Net-Edge Simulator →</button>
      </div>

      <div id="trackADeepSection" class="sec-card">
        <span class="eyebrow" style="color:var(--c-act6);">Track A Deep-Dive · Solo Retail ($2k) to Boutique Quant ($25M)</span>
        <h2 style="font-size:24px;">Six Forced-Counterparty Alpha Engines Ranked by Accessibility</h2>
        <div class="plate-svg-wrap" style="margin-block-end:16px;">{track_a_svg}</div>
        <div tabindex="0" role="region" aria-labelledby="ta-mat-cap" class="table-wrapper">
          <table class="data-table">
            <caption id="ta-mat-cap">Track A Execution Matrix (Expand any card below for exact formulas, APIs &amp; worked P&amp;L)</caption>
            <thead><tr><th>Track A Strategy</th><th>Min Viable Capital</th><th>Data Stack Cost</th><th>Latency Needed</th><th>Historical Gross Edge</th><th>Solo / Retail Tier</th></tr></thead>
            <tbody>{track_a_rows_html}</tbody>
          </table>
        </div>
      </div>

      <div id="oppsMount" style="margin-block-end:26px;" aria-live="polite"></div>

      <div class="sec-card">
        <span class="eyebrow">Empirical &amp; Historical Honesty</span>
        <h2 style="font-size:24px;">Eight Historic Quant Blowups &amp; Regime Stress-Tests</h2>
        <div tabindex="0" role="region" aria-labelledby="led-cap" class="table-wrapper">
          <table class="data-table">
            <caption id="led-cap">How Violated Model Assumptions Rewrote Quantitative Finance (1987–2025)</caption>
            <thead><tr><th>Episode</th><th>Sector</th><th>Broken Assumption</th><th>Realized Outcome</th><th>Architectural Upgrade</th><th>Reference</th></tr></thead>
            <tbody>{ledger_html}</tbody>
          </table>
        </div>
      </div>

      <div class="sec-card">
        <span class="eyebrow" style="color:var(--c-crisis);">Misconception Inoculation</span>
        <h2 style="font-size:24px;">Ten Seductive Quantitative Finance Myths &amp; Desk Traps</h2>
        <div class="cards-2">{myths_html}</div>
      </div>

      <div>
        <h2 style="font-size:24px;margin-block-end:12px;">All {len(plates)} Standalone Adaptive Vector Plates (Print &amp; Dark-Mode Ready SVG)</h2>
        {plates_html}
      </div>
    </section>
  </main>

  <nav class="mob-bar" aria-label="Mobile sections">
    <button type="button" class="mob-btn" data-nav-view="overview" aria-current="page" onclick="switchView('overview', null, true)">Overview</button>
    <button type="button" class="mob-btn" data-nav-view="journey" onclick="switchView('journey', null, true)">Journey</button>
    <button type="button" class="mob-btn" data-nav-view="dissector" onclick="switchView('dissector', null, true)">Eqs</button>
    <button type="button" class="mob-btn" data-nav-view="tree" onclick="switchView('tree', null, true)">Graph</button>
    <button type="button" class="mob-btn" data-nav-view="labs" onclick="switchView('labs', null, true)">Labs</button>
    <button type="button" class="mob-btn" data-nav-view="books" onclick="switchView('books', null, true)">Books</button>
    <button type="button" class="mob-btn" data-nav-view="opps" onclick="switchView('opps', null, true)">Opps</button>
  </nav>

  <div id="glossPopover" class="gloss-popover" popover="auto" role="dialog" aria-labelledby="gpTitle"></div>

  <dialog id="nodeDialog" closedby="any" aria-labelledby="nodeDialogTitle">
    <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;margin-block-end:10px;">
      <h3 id="nodeDialogTitle" style="font-size:21px;margin:0;"></h3>
      <button type="button" class="tool-pill" onclick="document.getElementById('nodeDialog').close()">Close</button>
    </div>
    <div id="nodeDialogBody"></div>
  </dialog>

  <dialog id="searchDialog" closedby="any" aria-labelledby="searchDialogTitle">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-block-end:12px;">
      <h3 id="searchDialogTitle" style="font-size:20px;margin:0;">Search Atlas &amp; A–Z Glossary</h3>
      <div style="display:flex;gap:6px;flex-wrap:wrap;">
        <button type="button" class="tool-pill" data-stab="search" aria-pressed="true" onclick="openSearch('search')">Search All</button>
        <button type="button" class="tool-pill" data-stab="az" aria-pressed="false" onclick="openSearch('az')">A–Z Glossary ({len(glossary)})</button>
        <button type="button" class="tool-pill" onclick="document.getElementById('searchDialog').close()">Close</button>
      </div>
    </div>
    <input id="globalSearchInput" class="search-input" type="search" placeholder="Search 18 stops, 10 equations, 52 books, 15 opportunities, pioneers..." oninput="renderSearch()" aria-label="Search Systema Mercatuum">
    <div id="searchResults" style="margin-block-start:12px;max-block-size:54vh;overflow:auto;"></div>
  </dialog>

  <script id="sys-data" type="application/json">{payload}</script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous" onload="if(window.__onKatexReady)window.__onKatexReady()"></script>
  <script>{APP_JS}</script>
</body>
</html>
"""
