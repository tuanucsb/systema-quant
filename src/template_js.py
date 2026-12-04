# -*- coding: utf-8 -*-
"""Client-side JS Engine for Systema Mercatuum (7 Views, ℚ↔ℙ Measure Switch, Glossary Popovers, Graph, 5 Quant Labs, 48 Books, 15 Opportunities & `/` Search)."""

APP_JS = r"""
(() => {
  const DATA = JSON.parse(document.getElementById('sys-data').textContent);
  const VIEW_ORDER = ['overview', 'journey', 'dissector', 'tree', 'labs', 'books', 'opps'];
  const VIEW_ALIASES = { equations: 'dissector', graph: 'tree', how: 'opps', opportunities: 'opps' };

  const state = {
    view: 'overview',
    measure: 'p', // 'q' (Risk-Neutral Pricing) or 'p' (Physical Alpha & Risk)
    floorIdx: 0,
    threadIdx: 0,
    stopIdx: 0,
    journeyMode: 'card', // 'card' or 'stairs'
    eqIdx: 0,
    chunkIdx: 0,
    treeNodeId: 'nd-ito',
    treeView: window.innerWidth < 820 ? 'cards' : 'svg',
    pathwayId: 'all',
    treeLens: 'all',
    labId: 'lab-kelly',
    // Lab 1: Ergodicity & Kelly
    kDrift: 12, kVol: 22, kLev: 2.5, kYears: 20,
    // Lab 2: Vol Smile & Greeks
    vSpot: 100, vStrike: 100, vTau: 0.25, vBaseVol: 20, vSkew: -14, vRealVol: 26,
    // Lab 3: Almgren-Chriss & Sqrt Impact
    ePov: 6, eVolD: 2.0, eUrg: 1.8, eAdv: 80,
    // Lab 4: Deflated Sharpe
    dObsSr: 1.95, dTrials: 180, dYears: 3.0, dKurt: 5.0,
    // Lab 5: Opportunity Stress-Tester
    oName: 'Uniswap v4 Vol-Adaptive Hook + Cross-L2 Solver',
    oForced: 85, oCapShield: 82, oPitClean: 90, oExecSurv: 78, oTailConv: 74, oDataMoat: 84,
    // Lab 6: Track A Structural Alpha Net-Edge Simulator
    taMode: 'pred', // 'pred' (#06), 'amm' (#01), 'flow' (#03/#05)
    taSumAsk: 0.945, taFeeBps: 110, taDays: 6,
    taFeeApr: 26, taFundApr: 12, taVol: 55, taConc: 4.0, taHookShield: 45,
    taCapK: 60, taAdvM: 8, taGrossBps: 380, taSpreadBps: 22,
    // Books & Opps filters
    bookCat: 'all',
    bookFreeOnly: false,
    bookQuery: '',
    oppTrack: 'all',
    trackAExpanded: false,
    expertOpen: false,
    doneStops: [],
    trapsTested: {},
    searchTab: 'search',
    searchHitIdx: 0,
  };

  try {
    const savedMeas = localStorage.getItem('systema-quant-measure');
    if (savedMeas === 'q' || savedMeas === 'p') state.measure = savedMeas;
    const savedStop = parseInt(localStorage.getItem('systema-quant-stop') || '0', 10);
    if (!Number.isNaN(savedStop) && savedStop >= 0 && savedStop < DATA.stops.length) state.stopIdx = savedStop;
    const savedDone = JSON.parse(localStorage.getItem('systema-quant-done') || '[]');
    if (Array.isArray(savedDone)) state.doneStops = savedDone;
  } catch (e) {}

  function esc(s) {
    return String(s ?? '')
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function announce(msg) {
    const el = document.getElementById('srAnnouncer');
    if (el) el.textContent = msg;
  }

  /* Offline-Resilient KaTeX + Unicode Math Fallback */
  function texToUnicode(tex) {
    return String(tex || '')
      .replace(/\\mathbb\{Q\}/g, 'ℚ').replace(/\\mathbb\{P\}/g, 'ℙ')
      .replace(/\\mathbb\{E\}/g, '𝔼').replace(/\\mathbb\{V\}\text\{ar\}/g, 'Var').replace(/\\mathbb\{R\}/g, 'ℝ')
      .replace(/\\mathcal\{F\}/g, 'ℱ').replace(/\\mathcal\{S\}/g, '𝒮').replace(/\\mathcal\{V\}/g, '𝒱')
      .replace(/\\mathcal\{N\}/g, '𝒩').replace(/\\mathcal\{A\}/g, '𝒜').replace(/\\mathcal\{D\}/g, '𝒟').replace(/\\mathcal\{I\}/g, 'ℐ')
      .replace(/\\tfrac\{1\}\{2\}/g, '½').replace(/\\frac\{1\}\{2\}/g, '½').replace(/\\frac\{1\}\{8\}/g, '⅛')
      .replace(/\\frac\{([^{}]+)\}\{([^{}]+)\}/g, '($1)/($2)')
      .replace(/\\sqrt\{([^{}]+)\}/g, '√($1)')
      .replace(/\\text\{([^{}]+)\}/g, '$1').replace(/\\operatorname\{([^{}]+)\}/g, '$1')
      .replace(/\\widehat\{([^{}]+)\}/g, '$1̂').replace(/\\tilde\{([^{}]+)\}/g, '$1̃').replace(/\\bar\{([^{}]+)\}/g, '$1̄')
      .replace(/\\alpha/g, 'α').replace(/\\beta/g, 'β').replace(/\\gamma/g, 'γ').replace(/\\Gamma/g, 'Γ')
      .replace(/\\delta/g, 'δ').replace(/\\Delta/g, 'Δ').replace(/\\varepsilon/g, 'ε').replace(/\\epsilon/g, 'ε')
      .replace(/\\theta/g, 'θ').replace(/\\Theta/g, 'Θ').replace(/\\kappa/g, 'κ').replace(/\\lambda/g, 'λ')
      .replace(/\\mu/g, 'μ').replace(/\\nu/g, 'ν').replace(/\\xi/g, 'ξ').replace(/\\pi/g, 'π').replace(/\\Pi/g, 'Π')
      .replace(/\\rho/g, 'ρ').replace(/\\sigma/g, 'σ').replace(/\\Sigma/g, 'Σ').replace(/\\tau/g, 'τ')
      .replace(/\\varphi/g, 'φ').replace(/\\phi/g, 'φ').replace(/\\Phi/g, 'Φ').replace(/\\omega/g, 'ω').replace(/\\Omega/g, 'Ω')
      .replace(/\\partial/g, '∂').replace(/\\int/g, '∫').replace(/\\sum/g, '∑').replace(/\\infty/g, '∞')
      .replace(/\\implies/g, '⇒').replace(/\\iff/g, '⟺').replace(/\\to/g, '→').replace(/\\sim/g, '∼')
      .replace(/\\approx/g, '≈').replace(/\\le/g, '≤').replace(/\\ge/g, '≥').replace(/\\pm/g, '±')
      .replace(/\\cdot/g, '·').replace(/\\times/g, '×').replace(/\\top/g, 'ᵀ').replace(/\\emptyset/g, '∅')
      .replace(/\\left|\\right|\\!|\\;|\\,|\\quad|\\qquad|\\Big|\\big/g, ' ')
      .replace(/[{}]/g, '').replace(/\s+/g, ' ').trim();
  }

  function mathHTML(tex, display = false) {
    if (window.katex && typeof window.katex.renderToString === 'function') {
      try {
        return window.katex.renderToString(tex, { displayMode: display, throwOnError: false, strict: false });
      } catch (e) {}
    }
    return `<span class="math-fallback" style="font-family:var(--mono);font-size:0.95em;">${esc(texToUnicode(tex))}</span>`;
  }

  /* Native <meta name="color-scheme"> Dark Mode Toggle (modern-web-guidance dark-mode-toggle) */
  const sysDarkMQ = window.matchMedia('(prefers-color-scheme: dark)');
  function isRenderedDark() {
    const m = document.querySelector('meta[name="color-scheme"]');
    if (m.content === 'dark') return true;
    if (m.content === 'light') return false;
    return sysDarkMQ.matches;
  }
  function syncThemeBtn() {
    const dark = isRenderedDark();
    const lbl = document.getElementById('themeBtnLabel');
    if (lbl) lbl.textContent = dark ? 'Light' : 'Dark';
    const btn = document.getElementById('themeBtn');
    if (btn) btn.setAttribute('aria-label', dark ? 'Switch to light color scheme' : 'Switch to dark color scheme');
  }
  window.toggleColorScheme = function () {
    const m = document.querySelector('meta[name="color-scheme"]');
    const target = isRenderedDark() ? 'light' : 'dark';
    const sys = sysDarkMQ.matches ? 'dark' : 'light';
    if (target === sys) {
      try { localStorage.removeItem('systema-quant-color-scheme'); } catch (e) {}
      m.content = 'light dark';
    } else {
      try { localStorage.setItem('systema-quant-color-scheme', target); } catch (e) {}
      m.content = target;
    }
    syncThemeBtn();
  };
  sysDarkMQ.addEventListener('change', syncThemeBtn);
  window.addEventListener('storage', (ev) => {
    if (ev.key === 'systema-quant-color-scheme') {
      document.querySelector('meta[name="color-scheme"]').content = ev.newValue ?? 'light dark';
      syncThemeBtn();
    }
  });

  /* Live ℚ ↔ ℙ Measure Switch */
  function syncMeasureBtn() {
    const btn = document.getElementById('measureBtn');
    if (!btn) return;
    if (state.measure === 'q') {
      btn.innerHTML = '<span style="font-family:var(--mono);color:var(--c-act2);">ℚ</span> <span class="hide-xs">Pricing</span>';
      btn.setAttribute('aria-pressed', 'true');
      btn.title = 'Active: Risk-Neutral Pricing Measure ℚ (Click to switch to Physical Alpha ℙ)';
    } else {
      btn.innerHTML = '<span style="font-family:var(--mono);color:var(--c-act3);">ℙ</span> <span class="hide-xs">Alpha &amp; Risk</span>';
      btn.setAttribute('aria-pressed', 'false');
      btn.title = 'Active: Physical Alpha & Risk Measure ℙ (Click to switch to Risk-Neutral Pricing ℚ)';
    }
  }
  window.toggleMeasure = function () {
    state.measure = state.measure === 'p' ? 'q' : 'p';
    try { localStorage.setItem('systema-quant-measure', state.measure); } catch (e) {}
    syncMeasureBtn();
    renderFloorDetail();
    renderStopCard();
    renderDissector();
    announce(state.measure === 'q' ? 'Switched to Risk-Neutral Pricing Measure Q' : 'Switched to Physical Alpha and Risk Measure P');
  };

  window.toggleExpertMode = function () {
    state.expertOpen = !state.expertOpen;
    const btn = document.getElementById('expertBtn');
    if (btn) {
      btn.setAttribute('aria-pressed', state.expertOpen ? 'true' : 'false');
      const sp = btn.querySelector('span');
      if (sp) sp.textContent = state.expertOpen ? 'Proofs: Open' : 'Formal Proofs';
    }
    document.querySelectorAll('details.grad-drawer').forEach((d) => { d.open = state.expertOpen; });
  };

  /* First-Occurrence Inline Glossary Auto-Linker + Singleton Popover */
  const glossById = {};
  const termPairs = [];
  DATA.glossary.forEach((g) => {
    glossById[g.id] = g;
    [g.term, ...(g.aliases || [])].forEach((ph) => {
      if (ph && ph.length >= 3) termPairs.push({ phrase: ph, id: g.id });
    });
  });
  termPairs.sort((a, b) => b.phrase.length - a.phrase.length);
  const escRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const GLOSS_RE = termPairs.length
    ? new RegExp(`\\b(${termPairs.map((p) => escRe(p.phrase)).join('|')})\\b`, 'gi')
    : null;
  const phraseToId = {};
  termPairs.forEach((p) => {
    const low = p.phrase.toLowerCase();
    if (!phraseToId[low]) phraseToId[low] = p.id;
  });

  function linkGlossary(rawText, seenSet) {
    if (!GLOSS_RE) return esc(rawText);
    const parts = String(rawText || '').split(/(\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\])/g);
    return parts.map((seg, i) => {
      if (i % 2 === 1) return esc(seg);
      let out = '';
      let last = 0;
      GLOSS_RE.lastIndex = 0;
      let m;
      while ((m = GLOSS_RE.exec(seg)) !== null) {
        const gid = phraseToId[m[0].toLowerCase()];
        out += esc(seg.slice(last, m.index));
        if (gid && !seenSet.has(gid)) {
          seenSet.add(gid);
          out += `<button type="button" class="gloss-term" data-gid="${gid}" aria-expanded="false">${esc(m[0])}</button>`;
        } else {
          out += esc(m[0]);
        }
        last = m.index + m[0].length;
      }
      out += esc(seg.slice(last));
      return out;
    }).join('');
  }

  let activeGlossBtn = null;
  const glossPop = document.getElementById('glossPopover');
  window.openGlossPopover = function (btn, gid) {
    const g = glossById[gid];
    if (!g || !glossPop) return;
    if (activeGlossBtn && activeGlossBtn !== btn) activeGlossBtn.setAttribute('aria-expanded', 'false');
    activeGlossBtn = btn;
    btn.setAttribute('aria-expanded', 'true');
    glossPop.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;margin-block-end:6px;">
        <div>
          <span class="pill-tag" style="margin-block-end:4px;">${esc(g.category)} · ${esc(g.symbol)}</span>
          <h4 id="gpTitle" style="font-size:16.5px;margin:0;">${esc(g.term)}</h4>
        </div>
        <button type="button" class="tool-pill" style="min-block-size:36px;min-inline-size:36px;padding:4px 10px;" onclick="document.getElementById('glossPopover').hidePopover()">✕</button>
      </div>
      <p style="margin-block-end:8px;">${esc(g.plain)}</p>
      <p style="font-size:13.5px;color:var(--ink-2);margin-block-end:10px;"><strong>Origin:</strong> ${esc(g.history)}</p>
      <button type="button" class="tool-pill" onclick="document.getElementById('glossPopover').hidePopover();switchView('journey','${g.stop_id}',true)">Jump to ${g.stop_id.toUpperCase()} →</button>
    `;
    try { glossPop.showPopover(); } catch (e) { glossPop.hidden = false; }
    if (window.innerWidth >= 640) {
      const r = btn.getBoundingClientRect();
      const pw = Math.min(360, window.innerWidth - 24);
      const left = Math.max(12, Math.min(r.left, window.innerWidth - pw - 12));
      const top = r.bottom + 8 + 230 > window.innerHeight ? Math.max(12, r.top - 220) : r.bottom + 8;
      glossPop.style.position = 'fixed';
      glossPop.style.inset = `${Math.round(top)}px auto auto ${Math.round(left)}px`;
    }
  };
  if (glossPop) {
    glossPop.addEventListener('toggle', (ev) => {
      if (ev.newState === 'closed' && activeGlossBtn) {
        activeGlossBtn.setAttribute('aria-expanded', 'false');
      }
    });
  }
  document.addEventListener('click', (ev) => {
    const gb = ev.target.closest && ev.target.closest('.gloss-term');
    if (gb) { ev.preventDefault(); window.openGlossPopover(gb, gb.dataset.gid); }
  });
  let hoverTimer = null;
  if (window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    document.addEventListener('mouseover', (ev) => {
      const gb = ev.target.closest && ev.target.closest('.gloss-term');
      if (!gb) return;
      clearTimeout(hoverTimer);
      hoverTimer = setTimeout(() => window.openGlossPopover(gb, gb.dataset.gid), 160);
    });
    document.addEventListener('mouseout', (ev) => {
      if (ev.target.closest && ev.target.closest('.gloss-term')) clearTimeout(hoverTimer);
    });
  }

  /* Directional View Navigation */
  window.switchView = function (rawView, subTarget = null, pushHash = false) {
    let targetView = VIEW_ALIASES[rawView] || rawView;
    if (!VIEW_ORDER.includes(targetView)) targetView = 'overview';
    const oldIdx = VIEW_ORDER.indexOf(state.view);
    const newIdx = VIEW_ORDER.indexOf(targetView);
    const direction = newIdx >= oldIdx ? 'forward' : 'backward';

    const applyUpdate = () => {
      state.view = targetView;
      VIEW_ORDER.forEach((v) => {
        const sec = document.getElementById('view-' + v);
        if (sec) sec.hidden = (v !== targetView);
      });
      document.querySelectorAll('[data-nav-view]').forEach((b) => {
        if (b.dataset.navView === targetView) b.setAttribute('aria-current', 'page');
        else b.removeAttribute('aria-current');
      });

      if (targetView === 'journey') {
        if (subTarget) {
          const sIdx = DATA.stops.findIndex((s) => s.id === subTarget);
          if (sIdx >= 0) { state.stopIdx = sIdx; state.journeyMode = 'card'; }
        }
        renderStopCard();
      } else if (targetView === 'dissector') {
        if (subTarget) {
          const eIdx = DATA.dissectors.findIndex((e) => e.id === subTarget);
          if (eIdx >= 0) { state.eqIdx = eIdx; state.chunkIdx = 0; }
        }
        renderDissector();
      } else if (targetView === 'tree') {
        if (subTarget && DATA.tree.some((n) => n.id === subTarget)) state.treeNodeId = subTarget;
        renderTree();
      } else if (targetView === 'labs') {
        if (subTarget && ['lab-kelly', 'lab-vol', 'lab-exec', 'lab-dsr', 'lab-opp', 'lab-tracka'].includes(subTarget)) state.labId = subTarget;
        renderLab();
      } else if (targetView === 'books') {
        if (subTarget && DATA.bookCats.some((c) => c.id === subTarget)) state.bookCat = subTarget;
        renderBooks();
      } else if (targetView === 'opps') {
        if (subTarget && DATA.oppTracks.some((t) => t.id === subTarget)) state.oppTrack = subTarget;
        renderOpps();
      }

      if (pushHash) {
        const h = subTarget ? `#${targetView}/${subTarget}` : `#${targetView}`;
        history.pushState(null, '', h);
      }
      window.scrollTo({ top: 0, behavior: 'instant' });
      announce(`Opened ${targetView} view`);
    };

    if (!document.startViewTransition || oldIdx === newIdx) {
      applyUpdate();
    } else {
      document.startViewTransition({ update: applyUpdate, types: [direction] });
    }
  };

  /* 1. OVERVIEW: 5 Floors, Cold-Open Traps & 6 Threads */
  window.selectFloor = function (idx) {
    state.floorIdx = idx;
    document.querySelectorAll('.floor-btn').forEach((b) => {
      b.setAttribute('aria-pressed', Number(b.dataset.floor) === idx ? 'true' : 'false');
    });
    renderFloorDetail();
  };

  function renderFloorDetail() {
    const box = document.getElementById('floorDetail');
    if (!box) return;
    const fl = DATA.floors[state.floorIdx];
    const eq = state.measure === 'q' ? fl.formula_q : fl.formula_p;
    const nextIdx = (state.floorIdx + 1) % DATA.floors.length;
    box.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-block-end:8px;">
        <span class="pill-tag" style="color:${fl.color};">Floor ${fl.num} of 5 · ${esc(fl.badge)}</span>
        <span class="pill-tag">Active Lens: ${state.measure === 'q' ? 'ℚ Risk-Neutral Pricing' : 'ℙ Physical Alpha & Risk'}</span>
      </div>
      <h3 style="font-size:20.5px;margin-block-end:8px;">${esc(fl.name)}</h3>
      <p style="font-size:15px;margin-block-end:8px;"><strong style="color:var(--c-crisis);">What broke below:</strong> ${esc(fl.crisis)}</p>
      <p style="font-size:15px;margin-block-end:12px;"><strong style="color:${fl.color};">How this floor solves it:</strong> ${esc(fl.breakthrough)}</p>
      <div style="padding:12px 14px;border-radius:10px;background:var(--surface);border:1px solid var(--line);overflow-x:auto;margin-block-end:12px;">
        ${mathHTML(eq, true)}
      </div>
      <p style="font-size:14px;color:var(--ink-2);margin-block-end:14px;"><strong>Canonical Textbook Synthesis:</strong> ${esc(fl.sources)}</p>
      <div style="display:flex;gap:10px;flex-wrap:wrap;">
        <button type="button" class="btn-primary" onclick="switchView('journey','${fl.first_stop}',true)">Start ${fl.first_stop.toUpperCase()} →</button>
        <button type="button" class="btn-ghost" onclick="selectFloor(${nextIdx})">${state.floorIdx < 4 ? 'Climb to Floor ' + (fl.num + 1) + ' ↑' : 'Return to Ground Floor 1 ↺'}</button>
      </div>
    `;
  }

  window.answerMirrorTrap = function (idx, choice) {
    const tr = DATA.traps[idx];
    state.trapsTested[idx] = choice;
    const rev = document.getElementById('trap-rev-' + idx);
    if (!rev) return;
    const wise = choice === 'wise';
    rev.hidden = false;
    rev.style.borderColor = wise ? 'var(--c-act2)' : 'var(--c-crisis)';
    rev.innerHTML = `
      <strong style="display:block;color:${wise ? 'var(--c-act2)' : 'var(--c-crisis)'};margin-block-end:4px;">
        ${esc(wise ? tr.passed : tr.caught)}
      </strong>
      <p style="margin-block-end:8px;color:var(--ink-2);">${esc(tr.explain)}</p>
      <button type="button" class="tool-pill" onclick="switchView('${tr.target_view}','${tr.target_sub}',true)">${esc(tr.cta)}</button>
    `;
    const badge = document.getElementById('mirrorScoreBadge');
    if (badge) badge.textContent = `Intuition Checked: ${Object.keys(state.trapsTested).length} / ${DATA.traps.length}`;
  };

  window.selectThread = function (idx) {
    state.threadIdx = idx;
    document.querySelectorAll('.thread-btn').forEach((b) => {
      b.setAttribute('aria-pressed', Number(b.dataset.thread) === idx ? 'true' : 'false');
    });
    const out = document.getElementById('threadOut');
    if (!out) return;
    const th = DATA.threads[idx];
    const chips = th.stops.map((sid) => {
      const st = DATA.stops.find((x) => x.id === sid);
      return `<button type="button" class="tool-pill" onclick="switchView('journey','${sid}',true)">Stop ${String(st.num).padStart(2, '0')}: ${esc(st.title.split(':')[0])} →</button>`;
    }).join('');
    out.innerHTML = `
      <div style="margin-block-start:14px;padding:16px 18px;border-radius:var(--r-md);background:var(--surface-2);border:1px solid var(--line);">
        <p style="font-size:15.5px;margin-block-end:12px;">${esc(th.answer)}</p>
        <div class="reading-row">${chips}</div>
      </div>
    `;
  };

  /* 2. JOURNEY: 18 6-Beat Stops + Act Staircase Toggle + Completion Checkmarks */
  window.setJourneyMode = function (m) {
    state.journeyMode = m;
    document.getElementById('jModeCardBtn')?.setAttribute('aria-pressed', m === 'card' ? 'true' : 'false');
    document.getElementById('jModeStairsBtn')?.setAttribute('aria-pressed', m === 'stairs' ? 'true' : 'false');
    document.getElementById('stopCardMount').hidden = (m !== 'card');
    document.getElementById('stairsMount').hidden = (m !== 'stairs');
  };

  window.jumpActFirstStop = function (actId) {
    const idx = DATA.stops.findIndex((s) => s.act === actId);
    if (idx >= 0) { state.journeyMode = 'card'; setJourneyMode('card'); window.goToStop(idx); }
  };

  window.toggleDoneStop = function (sid) {
    const i = state.doneStops.indexOf(sid);
    if (i >= 0) state.doneStops.splice(i, 1);
    else state.doneStops.push(sid);
    try { localStorage.setItem('systema-quant-done', JSON.stringify(state.doneStops)); } catch (e) {}
    renderStopCard();
  };

  window.goToStop = function (idx) {
    const n = DATA.stops.length;
    state.stopIdx = ((idx % n) + n) % n;
    try { localStorage.setItem('systema-quant-stop', String(state.stopIdx)); } catch (e) {}
    if (state.journeyMode !== 'card') setJourneyMode('card');
    renderStopCard();
    const st = DATA.stops[state.stopIdx];
    if (state.view === 'journey') history.replaceState(null, '', `#journey/${st.id}`);
    const activeDot = document.querySelector(`.stop-dot[data-sidx="${state.stopIdx}"]`);
    if (activeDot && window.innerWidth < 768) activeDot.scrollIntoView({ inline: 'center', block: 'nearest' });
  };

  function renderStopCard() {
    const mount = document.getElementById('stopCardMount');
    if (!mount) return;
    const st = DATA.stops[state.stopIdx];
    const act = DATA.acts.find((a) => a.id === st.act) || DATA.acts[0];
    const plate = DATA.plates.find((p) => p.id === st.plate_id) || DATA.plates[0];
    const isDone = state.doneStops.includes(st.id);
    const seen = new Set();

    document.querySelectorAll('.stop-dot').forEach((d) => {
      const idx = Number(d.dataset.sidx);
      const sid = DATA.stops[idx].id;
      if (idx === state.stopIdx) d.setAttribute('aria-current', 'step');
      else d.removeAttribute('aria-current');
      d.classList.toggle('is-done', state.doneStops.includes(sid));
    });
    document.querySelectorAll('.act-pill').forEach((p) => {
      p.setAttribute('aria-pressed', p.dataset.act === st.act ? 'true' : 'false');
    });
    const prog = document.getElementById('progressCounter');
    if (prog) prog.textContent = `Completed ${state.doneStops.length} / ${DATA.stops.length}`;
    const resBtn = document.getElementById('resumeStopBtn');
    if (resBtn) resBtn.textContent = `Resume Stop ${String(st.num).padStart(2, '0')} →`;

    const prereqHtml = (st.prereqs || []).length
      ? st.prereqs.map((pid) => {
          const ps = DATA.stops.find((x) => x.id === pid);
          return `<button type="button" class="tool-pill" onclick="switchView('journey','${pid}',true)">← Prereq ${String(ps.num).padStart(2, '0')}</button>`;
        }).join('')
      : '<span class="pill-tag">Entry Stop · Zero Prerequisites</span>';

    const subHtml = (st.subtopics || []).map((sb) => `
      <div style="margin-block-end:16px;">
        <h4 style="font-size:17px;margin-block-end:6px;"><span style="font-family:var(--mono);color:${act.color};">${esc(sb.code)}</span> · ${esc(sb.title)}</h4>
        <p class="lesson-prose" style="margin-block-end:6px;">${linkGlossary(sb.body, seen)}</p>
        <p style="font-size:14px;color:var(--ink-3);margin:0;"><em>Note:</em> ${esc(sb.hist_note)}</p>
      </div>
    `).join('');

    const coreFormula = state.measure === 'q' ? st.core_q : st.core_p;
    const symRows = (st.symbol_table || []).map((r) => `
      <tr>
        <th scope="row">${mathHTML(r.sym, false)}</th>
        <td data-lbl="Name"><strong>${esc(r.name)}</strong></td>
        <td data-lbl="Plain Meaning">${esc(r.plain)}</td>
        <td data-lbl="Units" style="font-family:var(--mono);font-size:13px;">${esc(r.units)}</td>
        <td data-lbl="Structure" style="font-size:14px;color:var(--ink-2);">${esc(r.indices)}</td>
      </tr>
    `).join('');

    const boardHtml = DATA.lanes.map((ln) => {
      const up = (st.upgraded || []).includes(ln.key);
      return `
        <div class="board-slot${up ? ' is-upgraded' : ''}" style="--bc:${ln.color}">
          <div style="display:flex;justify-content:space-between;gap:6px;margin-block-end:4px;">
            <strong style="font-size:13.5px;color:${ln.color};">${esc(ln.name)}</strong>
            ${up ? '<span class="pill-tag" style="padding:1px 6px;">UPGRADED</span>' : ''}
          </div>
          <div>${esc(st.board[ln.key] || '')}</div>
        </div>
      `;
    }).join('');

    const derivHtml = (st.derivation || []).map((step) => `<li style="margin-block-end:6px;">${esc(step)}</li>`).join('');
    const readHtml = (st.further_reading || []).map((fr) => `
      <a class="reading-pill" href="${esc(fr.url)}" target="_blank" rel="noopener noreferrer" title="${esc(fr.why)}">
        <span class="reading-badge">${esc(fr.badge)}</span>
        <span>${esc(fr.label)} ↗</span>
      </a>
    `).join('');

    mount.innerHTML = `
      <article class="lesson-sheet" style="border-block-start:4px solid ${act.color};">
        <div class="lesson-beat">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-block-end:10px;">
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
              <span class="pill-tag" style="color:${act.color};">Act ${act.roman} · Stop ${String(st.num).padStart(2, '0')} of ${DATA.stops.length}</span>
              ${st.crisis_flag ? '<span class="pill-tag" style="color:var(--c-crisis);">REGIME BREAKTHROUGH</span>' : ''}
              <button type="button" class="tool-pill" aria-pressed="${isDone ? 'true' : 'false'}" onclick="toggleDoneStop('${st.id}')">
                ${isDone ? '✓ Completed' : 'Mark Complete'}
              </button>
            </div>
            <div style="display:flex;gap:6px;">
              <button type="button" class="tool-pill" onclick="goToStop(${state.stopIdx - 1})">← Prev</button>
              <button type="button" class="tool-pill" onclick="goToStop(${state.stopIdx + 1})">Next →</button>
            </div>
          </div>
          <h2 style="font-size:clamp(1.45rem, 2.6vw, 2rem);margin-block-end:10px;">${st.num}. ${esc(st.title)}</h2>
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-block-end:10px;">
            <span class="eyebrow" style="margin:0;">Beat 1 · 30-Second Student Digest</span>
            <div style="display:flex;gap:6px;flex-wrap:wrap;">${prereqHtml}</div>
          </div>
          <ul class="lesson-prose" style="margin:0;padding-inline-start:20px;">
            ${(st.digest || []).map((b) => `<li style="margin-block-end:6px;">${linkGlossary(b, seen)}</li>`).join('')}
          </ul>
        </div>

        <div class="lesson-beat">
          <div class="hist-callout">
            <span class="eyebrow" style="color:var(--c-act3);">${esc(st.history.stamp)}</span>
            <strong style="display:block;font-size:16.5px;margin-block-end:6px;">${esc(st.history.headline)}</strong>
            <p style="margin:0;">${linkGlossary(st.history.body, seen)}</p>
          </div>
        </div>

        <div class="lesson-beat">
          <span class="eyebrow">Beat 3 · Core Intuition &amp; Mechanisms (Tap dotted terms for inline glossary)</span>
          ${subHtml}
          <p style="font-size:14px;color:var(--ink-3);margin:0;"><strong>Book Synthesis:</strong> ${esc(st.source_merge)}</p>
        </div>

        <div class="lesson-beat">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-block-end:8px;">
            <span class="eyebrow" style="margin:0;">Beat 4 · Master Equation (${state.measure === 'q' ? 'ℚ Risk-Neutral View' : 'ℙ Physical Alpha View'}) &amp; Complete Symbol Table</span>
            <div style="display:flex;gap:6px;flex-wrap:wrap;">
              <button type="button" class="tool-pill" onclick="toggleMeasure()">Flip ℚ ↔ ℙ</button>
              <button type="button" class="tool-pill" onclick="switchView('dissector','${st.eq_id}',true)">Open Term Dissector →</button>
            </div>
          </div>
          <h3 style="font-size:18px;">${esc(st.core_title)}</h3>
          <div style="padding:14px 16px;border-radius:var(--r-md);background:var(--surface-2);border:1.5px solid var(--line);overflow-x:auto;margin-block-end:10px;">
            ${mathHTML(coreFormula, true)}
          </div>
          <p style="font-size:15px;color:var(--ink-2);margin-block-end:12px;"><strong>Read aloud:</strong> ${esc(st.core_plain_read)}</p>
          <div tabindex="0" role="region" aria-label="Symbol table for ${esc(st.core_title)}" class="table-wrapper">
            <table class="data-table">
              <caption>Every Symbol in This Equation (Zero Mystery Letters)</caption>
              <thead><tr><th>Symbol</th><th>Name</th><th>Plain Meaning</th><th>Units</th><th>Structure</th></tr></thead>
              <tbody>${symRows}</tbody>
            </table>
          </div>
        </div>

        <div class="lesson-beat">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-block-end:8px;">
            <span class="eyebrow" style="margin:0;">Beat 5 · Adaptive Vector Plate, Repeating 7-Slot Spec-Board &amp; Checkpoint</span>
            <button type="button" class="tool-pill" onclick="switchView('labs','${st.lab_id}',true)">Experiment in Live Lab →</button>
          </div>
          <figure style="margin:0 0 16px;">
            <div class="plate-svg-wrap">${plate.svg.replaceAll(plate.id + '-', 'stop-' + plate.id + '-')}</div>
            <figcaption style="font-size:14.5px;color:var(--ink-2);margin-block-start:6px;">${esc(plate.say)}</figcaption>
          </figure>

          <h4 style="font-size:16.5px;margin-block-end:6px;">7-Slot Quant Spec-Board at Stop ${String(st.num).padStart(2, '0')}</h4>
          <div class="field-board">${boardHtml}</div>

          <details class="grad-drawer" ${state.expertOpen ? 'open' : ''}>
            <summary><span>Formal Mathematical Derivation (${(st.derivation || []).length} Steps)</span><span style="font-family:var(--mono);font-size:12px;">Toggle</span></summary>
            <ol style="margin:10px 0 0;padding-inline-start:20px;font-size:15px;">${derivHtml}</ol>
          </details>

          <div style="padding:16px 18px;border-radius:var(--r-md);background:var(--surface-2);border:1.5px solid var(--line-2);margin-block-start:14px;">
            <span class="eyebrow" style="color:var(--accent);">Active Desk Checkpoint</span>
            <p style="font-weight:700;font-size:15.5px;margin-block-end:10px;">${esc(st.exercise.prompt)}</p>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <button type="button" class="tool-pill" onclick="document.getElementById('ex-hint').hidden = !document.getElementById('ex-hint').hidden">Reveal Hint</button>
              <button type="button" class="tool-pill" onclick="document.getElementById('ex-sol').hidden = !document.getElementById('ex-sol').hidden">Reveal Worked Solution</button>
            </div>
            <p id="ex-hint" hidden style="margin-block-start:10px;padding:10px 12px;border-radius:8px;background:var(--surface);font-size:14.5px;"><strong>Hint:</strong> ${esc(st.exercise.hint)}</p>
            <p id="ex-sol" hidden style="margin-block-start:10px;padding:10px 12px;border-radius:8px;background:var(--surface);border:1px solid var(--c-act2);font-size:14.5px;"><strong>Solution:</strong> ${esc(st.exercise.solution)}</p>
          </div>
        </div>

        <div class="lesson-beat">
          <span class="eyebrow">Beat 6 · Curated Primary Sources &amp; Open PDFs</span>
          <div class="reading-row">${readHtml}</div>
          <div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-block-start:18px;">
            <button type="button" class="btn-ghost" onclick="goToStop(${state.stopIdx - 1})">← Previous Stop</button>
            <button type="button" class="btn-primary" onclick="goToStop(${state.stopIdx + 1})">Continue to Next Stop →</button>
          </div>
        </div>
      </article>
    `;
  }

  /* 3. EQUATION DISSECTOR (+ TWO-WAY SYMBOL TABLE & LIVE ℚ↔ℙ) */
  window.selectEquation = function (idx) { state.eqIdx = idx; state.chunkIdx = 0; renderDissector(); };
  window.selectChunk = function (cidx) { state.chunkIdx = cidx; renderDissector(); };

  function renderDissector() {
    const mount = document.getElementById('eqDissectorMount');
    if (!mount) return;
    document.querySelectorAll('.eq-pick-btn').forEach((b) => {
      b.setAttribute('aria-pressed', Number(b.dataset.eqidx) === state.eqIdx ? 'true' : 'false');
    });
    const eq = DATA.dissectors[state.eqIdx];
    const ch = eq.chunks[state.chunkIdx] || eq.chunks[0];
    const lhs = state.measure === 'q' ? eq.lhs_q : eq.lhs_p;

    const chunksHtml = eq.chunks.map((c, idx) => {
      const ctex = state.measure === 'q' ? c.tex_q : c.tex_p;
      return `<button type="button" class="eq-chunk" style="--tc:${c.color}" aria-pressed="${idx === state.chunkIdx ? 'true' : 'false'}" onclick="selectChunk(${idx})">${mathHTML(ctex, false)}</button>`;
    }).join('');

    const symRows = (eq.sym_table || []).map((s) => `
      <tr class="${s.chunk_idx === state.chunkIdx ? 'sym-row-active' : ''}" style="cursor:pointer;" onclick="selectChunk(${s.chunk_idx})">
        <th scope="row">${mathHTML(s.sym, false)}</th>
        <td data-lbl="Name"><strong>${esc(s.name)}</strong></td>
        <td data-lbl="Plain Meaning">${esc(s.plain)}</td>
        <td data-lbl="Units" style="font-family:var(--mono);font-size:13px;">${esc(s.units)}</td>
        <td data-lbl="Role" style="font-size:14px;color:var(--ink-2);">${esc(s.role)}</td>
      </tr>
    `).join('');

    mount.innerHTML = `
      <div class="sec-card">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-block-end:8px;">
          <span class="eyebrow" style="margin:0;">Equation #${esc(eq.num)} · ${esc(eq.sources)}</span>
          <div style="display:flex;gap:8px;flex-wrap:wrap;" class="no-print">
            <button type="button" class="tool-pill" onclick="toggleMeasure()">Flip ℚ ↔ ℙ (${state.measure.toUpperCase()})</button>
            <button type="button" class="tool-pill" onclick="window.print()">Print Desk Cheat-Sheet</button>
            <button type="button" class="tool-pill" onclick="switchView('journey','${eq.stop_id}',true)">Open ${eq.stop_id.toUpperCase()} →</button>
          </div>
        </div>
        <h2 style="font-size:24px;">${esc(eq.title)}</h2>
        <p style="font-size:15.5px;color:var(--ink-2);"><strong>In one breath:</strong> ${esc(eq.one_breath)}</p>
        <div class="eq-bar" role="group" aria-label="Clickable equation terms">
          <span style="padding-inline:4px;">${mathHTML(lhs, false)}</span>
          ${chunksHtml}
        </div>
        <div class="eq-inspector" style="--tc:${ch.color}">
          <div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-block-end:8px;">
            <span class="pill-tag" style="color:${ch.color};">Term ${state.chunkIdx + 1} of ${eq.chunks.length} · ${esc(ch.name)}</span>
            <span class="pill-tag">Units: ${esc(ch.units)}</span>
          </div>
          <p><strong>Plain Meaning:</strong> ${esc(ch.plain)}</p>
          <p style="color:var(--ink-2);"><strong>Mathematical Structure:</strong> ${esc(ch.structure)}</p>
          <p style="color:var(--ink-2);"><strong>ℚ ↔ ℙ Measure Note:</strong> ${esc(ch.measure_note)}</p>
          <div style="padding:10px 12px;border-radius:8px;background:color-mix(in oklab, var(--c-crisis) 10%, var(--surface));border:1px solid color-mix(in oklab, var(--c-crisis) 40%, var(--line));">
            <strong style="color:var(--c-crisis);">Desk &amp; Interview Pitfall:</strong> ${esc(ch.pitfall)}
          </div>
        </div>
        <div tabindex="0" role="region" aria-labelledby="eq-sym-cap" class="table-wrapper">
          <table class="data-table">
            <caption id="eq-sym-cap">100% Complete Symbol Legend (Click any row to highlight its formula chunk above)</caption>
            <thead><tr><th>Symbol</th><th>Name</th><th>Plain Meaning</th><th>Units</th><th>Role</th></tr></thead>
            <tbody>${symRows}</tbody>
          </table>
        </div>
      </div>
    `;
  }

  /* 4. 34-NODE KNOWLEDGE & CAREER LINEAGE GRAPH */
  const powersMap = {};
  DATA.tree.forEach((n) => { powersMap[n.id] = []; });
  DATA.tree.forEach((n) => (n.rests_on || []).forEach((p) => { if (powersMap[p]) powersMap[p].push(n.id); }));

  function getAncestorsAndDescendants(nid) {
    const vis = new Set([nid]);
    const qUp = [...(DATA.tree.find((x) => x.id === nid)?.rests_on || [])];
    while (qUp.length) {
      const cur = qUp.pop();
      if (!vis.has(cur)) {
        vis.add(cur);
        const nd = DATA.tree.find((x) => x.id === cur);
        if (nd) (nd.rests_on || []).forEach((p) => qUp.push(p));
      }
    }
    const qDn = [...(powersMap[nid] || [])];
    while (qDn.length) {
      const cur = qDn.pop();
      if (!vis.has(cur)) {
        vis.add(cur);
        (powersMap[cur] || []).forEach((c) => qDn.push(c));
      }
    }
    return vis;
  }

  window.setTreeView = function (mode) { state.treeView = mode; renderTree(); };
  window.setPathway = function (pid) {
    state.pathwayId = pid;
    const pw = DATA.pathways.find((x) => x.id === pid);
    if (pw && pw.nodes.length) state.treeNodeId = pw.nodes[0];
    renderTree();
  };
  window.setTreeLens = function (lens) { state.treeLens = lens; renderTree(); };
  window.selectTreeNode = function (nid, openModal = false) {
    state.treeNodeId = nid;
    renderTree();
    if (openModal) window.openNodeModal(nid);
  };

  window.openNodeModal = function (nid) {
    const nd = DATA.tree.find((x) => x.id === nid);
    const dlg = document.getElementById('nodeDialog');
    if (!nd || !dlg) return;
    document.getElementById('nodeDialogTitle').textContent = nd.title;
    const bks = (nd.books || []).map((bid) => DATA.books.find((b) => b.id === bid)).filter(Boolean);
    const opp = DATA.opps.find((o) => o.id === nd.opp);
    document.getElementById('nodeDialogBody').innerHTML = `
      <span class="pill-tag" style="margin-block-end:8px;">Act ${nd.stage} · Lens: ${esc(nd.lens)}</span>
      <p style="font-size:15.5px;color:var(--ink-2);">${esc(nd.plain)}</p>
      <div style="padding:12px;border-radius:8px;background:var(--surface-2);border:1px solid var(--line);margin-block:12px;overflow-x:auto;">${mathHTML(nd.signature, true)}</div>
      ${bks.length ? `<p style="font-size:14.5px;"><strong>Canonical Books:</strong> ${bks.map((b) => esc(b.title)).join(' · ')}</p>` : ''}
      ${opp ? `<p style="font-size:14.5px;color:var(--c-act6);"><strong>2026 Opportunity Link:</strong> #${esc(opp.num)} ${esc(opp.title)}</p>` : ''}
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-block-start:14px;">
        <button type="button" class="btn-primary" onclick="document.getElementById('nodeDialog').close();switchView('journey','${nd.stop}',true)">Study ${nd.stop.toUpperCase()} →</button>
        ${opp ? `<button type="button" class="btn-ghost" onclick="document.getElementById('nodeDialog').close();switchView('opps','all',true)">Inspect Opportunity #${esc(opp.num)} →</button>` : ''}
      </div>
    `;
    if (!dlg.open) dlg.showModal();
  };

  function renderTree() {
    const mount = document.getElementById('treeMount');
    const insp = document.getElementById('treeInspectorMount');
    if (!mount || !insp) return;

    document.querySelectorAll('[data-tmode]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.tmode === state.treeView ? 'true' : 'false'));
    document.querySelectorAll('[data-tlens]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.tlens === state.treeLens ? 'true' : 'false'));
    const pathSel = document.getElementById('pathwaySelect');
    if (pathSel && pathSel.value !== state.pathwayId) pathSel.value = state.pathwayId;

    const sel = DATA.tree.find((n) => n.id === state.treeNodeId) || DATA.tree[0];
    const pw = DATA.pathways.find((x) => x.id === state.pathwayId) || DATA.pathways[0];
    const lineageSet = pw.nodes.length ? new Set(pw.nodes) : getAncestorsAndDescendants(sel.id);
    const visibleNodes = DATA.tree.filter((n) => state.treeLens === 'all' || n.lens === state.treeLens);

    if (!visibleNodes.length) {
      mount.innerHTML = `<div style="padding:20px;text-align:center;"><p>No graph nodes match active lens.</p><button type="button" class="tool-pill" onclick="setTreeLens('all')">Reset Lens Filter</button></div>`;
    } else if (state.treeView === 'cards') {
      mount.innerHTML = `<div class="cards-2">${visibleNodes.map((n) => `
        <button type="button" class="door-card" aria-pressed="${n.id === sel.id ? 'true' : 'false'}" style="opacity:${lineageSet.has(n.id) ? 1 : 0.55};border-color:${n.id === sel.id ? 'var(--accent)' : 'var(--line)'};" onclick="selectTreeNode('${n.id}',false)">
          <div style="display:flex;justify-content:space-between;gap:6px;width:100%;">
            <span class="pill-tag">Act ${n.stage} · ${esc(n.lens)}</span>
            <span class="pill-tag">${n.stop.toUpperCase()}</span>
          </div>
          <strong style="font-size:16px;">${esc(n.title)}</strong>
          <span style="font-size:14.5px;color:var(--ink-2);">${esc(n.plain)}</span>
        </button>
      `).join('')}</div>`;
    } else {
      const colX = (s) => 195 + (s - 1) * 162;
      const rowY = (l) => 66 + l * 60;
      const cellCounts = {};
      const pos = {};
      DATA.tree.forEach((n) => {
        const key = `${n.stage}-${n.lane}`;
        const kIdx = cellCounts[key] || 0;
        cellCounts[key] = kIdx + 1;
        const offsetX = kIdx === 0 ? 0 : (kIdx % 2 === 1 ? 38 : -38);
        const offsetY = kIdx === 0 ? 0 : -20;
        pos[n.id] = { x: colX(n.stage) + offsetX, y: rowY(n.lane) + offsetY };
      });

      let svg = `<rect width="1060" height="492" rx="12" fill="var(--surface)"/>`;
      for (let s = 1; s <= 6; s++) {
        const act = DATA.acts[s - 1];
        svg += `<text x="${colX(s)}" y="28" text-anchor="middle" font-family="var(--mono)" font-size="12" font-weight="700" fill="${act.color}">Act ${act.roman}</text>`;
      }
      DATA.lanes.forEach((ln, idx) => {
        const y = rowY(idx);
        svg += `<line x1="158" y1="${y}" x2="1034" y2="${y}" stroke="var(--line)" stroke-dasharray="3 4"/>`;
        svg += `<text x="14" y="${y + 4}" font-size="11.8" font-weight="700" fill="${ln.color}">${esc(ln.name)}</text>`;
      });

      DATA.tree.forEach((n) => {
        const p2 = pos[n.id];
        (n.rests_on || []).forEach((pid) => {
          const p1 = pos[pid];
          if (!p1) return;
          const activeEdge = pw.nodes.length
            ? (lineageSet.has(n.id) && lineageSet.has(pid))
            : (n.id === sel.id || pid === sel.id || (lineageSet.has(n.id) && lineageSet.has(pid)));
          const mx = (p1.x + p2.x) / 2;
          svg += `<path d="M ${p1.x} ${p1.y} C ${mx} ${p1.y}, ${mx} ${p2.y}, ${p2.x} ${p2.y}" fill="none" stroke="${activeEdge ? 'var(--accent)' : 'var(--line-2)'}" stroke-width="${activeEdge ? 2.5 : 1.2}" opacity="${activeEdge ? 0.95 : 0.28}"/>`;
        });
      });

      DATA.tree.forEach((n) => {
        const p = pos[n.id];
        const isSel = n.id === sel.id;
        const lensMatch = state.treeLens === 'all' || n.lens === state.treeLens;
        const inLine = lineageSet.has(n.id) && lensMatch;
        const lensCol = n.lens === 'Q' ? 'var(--c-act2)' : (n.lens === 'P' ? 'var(--c-act3)' : (n.lens === 'Micro' ? 'var(--c-act4)' : 'var(--c-act6)'));
        svg += `<g tabindex="0" role="button" aria-label="${esc(n.title)}" style="cursor:pointer;" opacity="${inLine ? 1 : 0.26}" onclick="selectTreeNode('${n.id}',false)" ondblclick="openNodeModal('${n.id}')" onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();selectTreeNode('${n.id}',false);}">
          <circle cx="${p.x}" cy="${p.y}" r="${isSel ? 10.5 : 7.5}" fill="${isSel ? 'var(--accent)' : 'var(--surface-2)'}" stroke="${isSel ? 'var(--ink)' : lensCol}" stroke-width="2.5"/>
          <text x="${p.x}" y="${p.y + 21}" text-anchor="middle" font-size="11.5" font-weight="${isSel ? '800' : '600'}" fill="var(--ink)">${esc(n.short)}</text>
        </g>`;
      });

      mount.innerHTML = `
        <p style="font-size:14.5px;color:var(--ink-2);margin-block-end:10px;"><strong>Active Pathway:</strong> ${esc(pw.desc)} <em>(Click any node to trace ancestors &amp; descendants; double-click for full dossier.)</em></p>
        <div class="plate-svg-wrap" style="overflow-x:auto;"><svg viewBox="0 0 1060 492" style="min-inline-size:780px;" role="img" aria-label="34-node Quantitative Finance dependency cladogram">${svg}</svg></div>
      `;
    }

    const parents = (sel.rests_on || []).map((id) => DATA.tree.find((x) => x.id === id)).filter(Boolean);
    const kids = (powersMap[sel.id] || []).map((id) => DATA.tree.find((x) => x.id === id)).filter(Boolean);
    const bks = (sel.books || []).map((bid) => DATA.books.find((b) => b.id === bid)).filter(Boolean);
    const opp = DATA.opps.find((o) => o.id === sel.opp);

    insp.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-block-end:8px;">
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <span class="pill-tag">Act ${sel.stage} · Lens: ${esc(sel.lens)}</span>
          <span class="pill-tag">${esc(DATA.lanes[sel.lane]?.name || '')}</span>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <button type="button" class="tool-pill" onclick="openNodeModal('${sel.id}')">Full Dossier</button>
          <button type="button" class="btn-primary" style="padding:7px 14px;" onclick="switchView('journey','${sel.stop}',true)">Open ${sel.stop.toUpperCase()} →</button>
        </div>
      </div>
      <h3 style="font-size:21px;margin-block-end:6px;">${esc(sel.title)}</h3>
      <p style="font-size:15.5px;color:var(--ink-2);margin-block-end:10px;">${esc(sel.plain)}</p>
      <div style="padding:10px 14px;border-radius:8px;background:var(--surface-2);border:1px solid var(--line);overflow-x:auto;margin-block-end:14px;">${mathHTML(sel.signature, true)}</div>
      <div class="cards-2" style="margin-block-end:14px;">
        <div><strong>← Rests On (Prerequisites):</strong><div class="reading-row">${parents.length ? parents.map((p) => `<button type="button" class="tool-pill" onclick="selectTreeNode('${p.id}',false)">${esc(p.short)}</button>`).join('') : '<span style="color:var(--ink-3);">Foundational Ground Axiom</span>'}</div></div>
        <div><strong>→ Powers (Unlocks Downstream):</strong><div class="reading-row">${kids.length ? kids.map((c) => `<button type="button" class="tool-pill" onclick="selectTreeNode('${c.id}',false)">${esc(c.short)}</button>`).join('') : '<span style="color:var(--ink-3);">2026 Frontier Culmination</span>'}</div></div>
      </div>
      <div class="cards-2">
        <div><strong>Canonical Books for This Node:</strong><div class="reading-row">${bks.map((b) => `<button type="button" class="tool-pill" onclick="switchView('books','${b.cat}',true)">${esc(b.title.split(':')[0])}</button>`).join('')}</div></div>
        <div><strong>Unlocked 2026 Opportunity:</strong><div class="reading-row">${opp ? `<button type="button" class="tool-pill" style="border-color:var(--c-act6);color:var(--c-act6);" onclick="switchView('opps','${opp.track}',true)">Opp #${esc(opp.num)}: ${esc(opp.title.slice(0, 42))}… →</button>` : ''}</div></div>
      </div>
    `;
  }

  /* 5. FIVE LIVE INTERACTIVE QUANTITATIVE LABORATORIES */
  function normCDF(x) {
    const t = 1 / (1 + 0.2316419 * Math.abs(x));
    const d = 0.3989422804014327 * Math.exp(-0.5 * x * x);
    const p = d * t * (0.31938153 + t * (-0.356563782 + t * (1.781477937 + t * (-1.821255978 + 1.330274429 * t))));
    return x >= 0 ? 1 - p : p;
  }
  function normInv(p) {
    const q = Math.min(0.999999, Math.max(0.000001, p));
    const a = [-39.6968302866538, 220.946098424521, -275.928510446969, 138.357751867269, -30.6647980661472, 2.50662827745924];
    const b = [-54.4760987982241, 161.585836858041, -155.698979859887, 66.8013118877197, -13.2806815528857];
    const c = [-0.00778489400243029, -0.322396458041136, -2.40075827716184, -2.54973253934373, 4.37466414146497, 2.93816398269878];
    const d = [0.00778469570904146, 0.32246712907004, 2.445134137143, 3.75440866190742];
    if (q < 0.02425) {
      const r = Math.sqrt(-2 * Math.log(q));
      return (((((c[0]*r+c[1])*r+c[2])*r+c[3])*r+c[4])*r+c[5]) / ((((d[0]*r+d[1])*r+d[2])*r+d[3])*r+1);
    }
    if (q <= 0.97575) {
      const r = q - 0.5, s = r * r;
      return (((((a[0]*s+a[1])*s+a[2])*s+a[3])*s+a[4])*s+a[5])*r / (((((b[0]*s+b[1])*s+b[2])*s+b[3])*s+b[4])*s+1);
    }
    const r = Math.sqrt(-2 * Math.log(1 - q));
    return -(((((c[0]*r+c[1])*r+c[2])*r+c[3])*r+c[4])*r+c[5]) / ((((d[0]*r+d[1])*r+d[2])*r+d[3])*r+1);
  }

  window.selectLab = function (lid) {
    state.labId = lid;
    if (state.view === 'labs') history.replaceState(null, '', `#labs/${lid}`);
    renderLab();
  };
  window.updLab = function (k, v) { state[k] = Number(v); renderLab(); };
  window.updLabStr = function (k, v) { state[k] = String(v); renderLab(); };

  window.copyOppMemo = function (btn) {
    const avg = Math.round((state.oForced + state.oCapShield + state.oPitClean + state.oExecSurv + state.oTailConv + state.oDataMoat) / 6);
    const memo = [
      `# Quantitative Opportunity Stress-Test Memo: ${state.oName}`,
      `- **Composite Structural Edge Score:** ${avg} / 100`,
      `- **1. Forced Counterparty Clarity:** ${state.oForced}/100`,
      `- **2. C^(3/2) Capacity Shield vs. $60B Pods:** ${state.oCapShield}/100`,
      `- **3. Bitemporal Point-in-Time Leakage Immunity:** ${state.oPitClean}/100`,
      `- **4. Microstructure / LVR Execution Survival:** ${state.oExecSurv}/100`,
      `- **5. Tail Convexity & Ruin Protection (< ½ Kelly):** ${state.oTailConv}/100`,
      `- **6. Proprietary Data / Protocol Engineering Moat:** ${state.oDataMoat}/100`,
      `\nGenerated via Systema Mercatuum · Quantitative Finance & Opportunity Atlas.`
    ].join('\n');
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(memo).catch(() => {});
    }
    btn.dataset.copied = 'true';
    btn.textContent = '✓ Copied Markdown Memo!';
    announce('Copied structured Markdown research memo to clipboard');
    setTimeout(() => { btn.dataset.copied = 'false'; btn.textContent = 'Copy Markdown Research Memo'; }, 2200);
  };

  function renderLab() {
    document.querySelectorAll('[data-lab-btn]').forEach((b) => {
      b.setAttribute('aria-pressed', b.dataset.labBtn === state.labId ? 'true' : 'false');
    });
    const mount = document.getElementById('labMount');
    if (!mount) return;

    if (state.labId === 'lab-kelly') {
      const mu = state.kDrift / 100, sig = state.kVol / 100, f = state.kLev, T = state.kYears;
      const fStar = mu / (sig * sig);
      const gUser = f * mu - 0.5 * f * f * sig * sig;
      const gPeak = 0.5 * (mu * mu) / (sig * sig);
      const ensEnd = Math.exp(f * mu * T);
      const medEnd = Math.exp(gUser * T);

      const fMax = Math.max(6, Math.ceil(2.6 * fStar));
      let pts = '';
      for (let i = 0; i <= 60; i++) {
        const fi = (i / 60) * fMax;
        const gi = fi * mu - 0.5 * fi * fi * sig * sig;
        const x = 58 + (fi / fMax) * 520;
        const y = 195 - (gi / Math.max(0.05, gPeak * 1.35)) * 125;
        pts += `${i === 0 ? 'M' : 'L'} ${x.toFixed(1)} ${Math.max(30, Math.min(285, y)).toFixed(1)} `;
      }
      const xStar = 58 + Math.min(1, fStar / fMax) * 520;
      const yStar = 195 - (gPeak / Math.max(0.05, gPeak * 1.35)) * 125;
      const xUser = 58 + Math.min(1, f / fMax) * 520;
      const yUser = Math.max(30, Math.min(285, 195 - (gUser / Math.max(0.05, gPeak * 1.35)) * 125));
      const xRuin = 58 + Math.min(1, (2 * fStar) / fMax) * 520;

      mount.innerHTML = `
        <div class="orient-banner"><strong>Lab 1 · Ergodicity &amp; Kelly Leverage Simulator:</strong> Drag leverage <code>f</code> past <code>2f*</code> (${(2*fStar).toFixed(2)}×) to watch expected arithmetic wealth explode while your actual median single-timeline wealth decays toward bankruptcy!</div>
        <div class="sim-grid">
          <div class="sim-controls">
            <label>Excess Drift (μ − r): <strong>${state.kDrift.toFixed(1)}%/yr</strong>
              <input type="range" min="3" max="30" step="0.5" value="${state.kDrift}" oninput="updLab('kDrift', this.value)">
            </label>
            <label>Annual Volatility (σ): <strong>${state.kVol.toFixed(0)}%/yr</strong>
              <input type="range" min="8" max="60" step="1" value="${state.kVol}" oninput="updLab('kVol', this.value)">
            </label>
            <label>Chosen Leverage (f): <strong>${state.kLev.toFixed(2)}×</strong>
              <input type="range" min="0" max="8" step="0.1" value="${state.kLev}" oninput="updLab('kLev', this.value)">
            </label>
            <label>Compounding Horizon (T): <strong>${state.kYears} yrs</strong>
              <input type="range" min="5" max="40" step="1" value="${state.kYears}" oninput="updLab('kYears', this.value)">
            </label>
            <div style="display:flex;gap:6px;flex-wrap:wrap;">
              <button type="button" class="tool-pill" onclick="updLab('kLev', ${(0.5*fStar).toFixed(2)})">Set ½-Kelly (${(0.5*fStar).toFixed(2)}×)</button>
              <button type="button" class="tool-pill" onclick="updLab('kLev', ${fStar.toFixed(2)})">Set Full Kelly (${fStar.toFixed(2)}×)</button>
            </div>
          </div>
          <div class="sim-stage">
            <div class="kpi-strip">
              <div class="kpi-box"><span>Optimal Kelly f*</span><span class="kpi-val">${fStar.toFixed(2)}×</span></div>
              <div class="kpi-box"><span>Time-Avg Log Growth g(f)</span><span class="kpi-val" style="color:${gUser >= 0 ? 'var(--c-act2)' : 'var(--c-crisis)'};">${(gUser*100).toFixed(2)}%/yr</span></div>
              <div class="kpi-box"><span>${T}-Yr Median $1 →</span><span class="kpi-val" style="color:${medEnd >= 1 ? 'var(--c-act2)' : 'var(--c-crisis)'};">$${medEnd < 0.01 ? medEnd.toExponential(2) : medEnd.toFixed(2)}</span></div>
            </div>
            <p style="font-size:14px;color:var(--ink-2);margin-block-end:8px;"><strong>Ensemble Illusion Check:</strong> Arithmetic expected $1 grows to <strong>$${ensEnd > 9999 ? ensEnd.toExponential(2) : ensEnd.toFixed(2)}</strong>, while the median real trader lands at <strong>$${medEnd < 0.01 ? medEnd.toExponential(2) : medEnd.toFixed(2)}</strong>!</p>
            <div class="plate-svg-wrap">
              <svg viewBox="0 0 620 310" role="img" aria-label="Interactive Kelly growth parabola">
                <rect width="620" height="310" rx="10" fill="var(--surface)"/>
                <line x1="58" y1="195" x2="585" y2="195" stroke="var(--ink-3)" stroke-width="1.5"/>
                <line x1="58" y1="32" x2="58" y2="285" stroke="var(--line-2)"/>
                <text x="52" y="199" text-anchor="end" font-size="12" fill="var(--ink-3)">0%</text>
                <path d="${pts}" fill="none" stroke="var(--c-act2)" stroke-width="3"/>
                <line x1="${xStar.toFixed(1)}" y1="${yStar.toFixed(1)}" x2="${xStar.toFixed(1)}" y2="195" stroke="var(--c-act2)" stroke-dasharray="4 3"/>
                <circle cx="${xStar.toFixed(1)}" cy="${yStar.toFixed(1)}" r="5.5" fill="var(--c-act2)"/>
                <text x="${xStar.toFixed(1)}" y="${Math.max(22, yStar - 10).toFixed(1)}" text-anchor="middle" font-size="12" font-weight="700" fill="var(--c-act2)">f*=${fStar.toFixed(2)}×</text>
                <circle cx="${xRuin.toFixed(1)}" cy="195" r="5" fill="var(--c-crisis)"/>
                <text x="${Math.min(565, xRuin).toFixed(1)}" y="214" text-anchor="middle" font-size="12" font-weight="700" fill="var(--c-crisis)">2f* Cliff</text>
                <circle cx="${xUser.toFixed(1)}" cy="${yUser.toFixed(1)}" r="8" fill="${gUser >= 0 ? 'var(--accent)' : 'var(--c-crisis)'}" stroke="var(--ink)" stroke-width="2"/>
                <text x="${Math.min(555, Math.max(95, xUser)).toFixed(1)}" y="${Math.max(24, yUser - 12).toFixed(1)}" text-anchor="middle" font-size="12.5" font-weight="800" fill="var(--ink)">You (${f.toFixed(2)}×)</text>
                <text x="320" y="298" text-anchor="middle" font-family="var(--mono)" font-size="12" fill="var(--ink-2)">Leverage Multiplier f (0× to ${fMax}×)</text>
              </svg>
            </div>
          </div>
        </div>
      `;
    } else if (state.labId === 'lab-vol') {
      const S = state.vSpot, K = state.vStrike, tau = state.vTau, r = 0.04;
      const moneyness = Math.log(K / S);
      const sigImp = Math.max(0.05, (state.vBaseVol / 100) + (state.vSkew / 100) * moneyness + 0.18 * moneyness * moneyness);
      const sigReal = state.vRealVol / 100;
      const sqT = Math.sqrt(tau);
      const d1 = (Math.log(S / K) + (r + 0.5 * sigImp * sigImp) * tau) / (sigImp * sqT);
      const d2 = d1 - sigImp * sqT;
      const nd1 = Math.exp(-0.5 * d1 * d1) / 2.5066282746;
      const call = S * normCDF(d1) - K * Math.exp(-r * tau) * normCDF(d2);
      const delta = normCDF(d1);
      const gamma = nd1 / (S * sigImp * sqT);
      const vega = S * nd1 * sqT * 0.01;
      const dailyHedgedPnl = 0.5 * S * S * gamma * (sigReal * sigReal - sigImp * sigImp) * (1 / 252) * 100;

      let smilePts = '';
      for (let k = 75; k <= 125; k += 2) {
        const m = Math.log(k / S);
        const iv = Math.max(0.05, (state.vBaseVol / 100) + (state.vSkew / 100) * m + 0.18 * m * m) * 100;
        const x = 60 + ((k - 75) / 50) * 510;
        const y = 265 - ((iv - 5) / 45) * 205;
        smilePts += `${k === 75 ? 'M' : 'L'} ${x.toFixed(1)} ${Math.max(28, Math.min(270, y)).toFixed(1)} `;
      }
      const xK = 60 + Math.min(1, Math.max(0, (K - 75) / 50)) * 510;
      const yK = Math.max(28, Math.min(270, 265 - ((sigImp * 100 - 5) / 45) * 205));

      mount.innerHTML = `
        <div class="orient-banner"><strong>Lab 2 · Implied Volatility Smile, Greeks &amp; Hedged Variance P&amp;L:</strong> Steepening negative crash skew raises OTM put implied vol; watch how shorting maturity <code>τ → 0.02</code> (0DTE!) makes ATM Gamma explode!</div>
        <div class="sim-grid">
          <div class="sim-controls">
            <label>Underlying Spot (S): <strong>$${S}</strong>
              <input type="range" min="80" max="120" step="1" value="${S}" oninput="updLab('vSpot', this.value)">
            </label>
            <label>Option Strike (K): <strong>$${K}</strong>
              <input type="range" min="80" max="120" step="1" value="${K}" oninput="updLab('vStrike', this.value)">
            </label>
            <label>Time to Expiry (τ): <strong>${tau.toFixed(2)} yr (${Math.round(tau*252)}d)</strong>
              <input type="range" min="0.02" max="1.50" step="0.02" value="${tau}" oninput="updLab('vTau', this.value)">
            </label>
            <label>ATM Base Implied Vol: <strong>${state.vBaseVol}%</strong>
              <input type="range" min="10" max="45" step="1" value="${state.vBaseVol}" oninput="updLab('vBaseVol', this.value)">
            </label>
            <label>Equity Crash Skew Slope: <strong>${state.vSkew}%</strong>
              <input type="range" min="-35" max="10" step="1" value="${state.vSkew}" oninput="updLab('vSkew', this.value)">
            </label>
            <label>Realized Volatility (σ_real): <strong>${state.vRealVol}%</strong>
              <input type="range" min="8" max="55" step="1" value="${state.vRealVol}" oninput="updLab('vRealVol', this.value)">
            </label>
          </div>
          <div class="sim-stage">
            <div class="kpi-strip">
              <div class="kpi-box"><span>Call Price (IV ${(sigImp*100).toFixed(1)}%)</span><span class="kpi-val">$${call.toFixed(2)}</span></div>
              <div class="kpi-box"><span>Delta Δ / Gamma Γ</span><span class="kpi-val">${delta.toFixed(3)} / ${gamma.toFixed(4)}</span></div>
              <div class="kpi-box"><span>1-Day Δ-Hedged (100 sh)</span><span class="kpi-val" style="color:${dailyHedgedPnl >= 0 ? 'var(--c-act2)' : 'var(--c-crisis)'};">${dailyHedgedPnl >= 0 ? '+' : ''}$${dailyHedgedPnl.toFixed(2)}</span></div>
            </div>
            <p style="font-size:14px;color:var(--ink-2);margin-block-end:8px;"><strong>Vega per 1v:</strong> $${vega.toFixed(2)} · <strong>Dollar Gamma (½S²Γ × 100):</strong> $${(0.5*S*S*gamma*100).toFixed(0)} — positive hedged P&amp;L whenever σ_real (${state.vRealVol}%) &gt; σ_imp (${(sigImp*100).toFixed(1)}%).</p>
            <div class="plate-svg-wrap">
              <svg viewBox="0 0 620 300" role="img" aria-label="Implied volatility smile across strikes">
                <rect width="620" height="300" rx="10" fill="var(--surface)"/>
                <line x1="60" y1="265" x2="575" y2="265" stroke="var(--line-2)"/>
                <line x1="60" y1="28" x2="60" y2="265" stroke="var(--line-2)"/>
                <path d="${smilePts}" fill="none" stroke="var(--c-act7)" stroke-width="3.2"/>
                <circle cx="${xK.toFixed(1)}" cy="${yK.toFixed(1)}" r="7.5" fill="var(--accent)" stroke="var(--ink)" stroke-width="2"/>
                <text x="${xK.toFixed(1)}" y="${Math.max(22, yK - 12).toFixed(1)}" text-anchor="middle" font-size="12.5" font-weight="800">K=$${K} (${(sigImp*100).toFixed(1)}%)</text>
                <text x="318" y="290" text-anchor="middle" font-family="var(--mono)" font-size="12" fill="var(--ink-2)">Strike K ($75 OTM Puts → $125 OTM Calls)</text>
              </svg>
            </div>
          </div>
        </div>
      `;
    } else if (state.labId === 'lab-exec') {
      const pov = state.ePov / 100, sigD = state.eVolD / 100, urg = state.eUrg, adv = state.eAdv;
      const orderM = pov * adv;
      const sqrtImpactBps = 0.62 * (sigD * 10000) * Math.sqrt(pov);
      const impactDollars = orderM * 1e6 * (sqrtImpactBps / 10000);
      // Capacity ceiling assuming 45 bps raw alpha on turnover
      const alphaBps = 45;
      const capMaxOrderM = adv * Math.pow((2 * alphaBps) / (3 * 0.62 * sigD * 10000), 2);

      let acPts = '';
      const sinhT = Math.sinh(Math.max(0.05, urg));
      for (let i = 0; i <= 40; i++) {
        const u = i / 40;
        const rem = urg < 0.08 ? (1 - u) : Math.sinh(urg * (1 - u)) / sinhT;
        const x = 62 + u * 510;
        const y = 262 - rem * 210;
        acPts += `${i === 0 ? 'M' : 'L'} ${x.toFixed(1)} ${y.toFixed(1)} `;
      }

      mount.innerHTML = `
        <div class="orient-banner"><strong>Lab 3 · Almgren–Chriss Execution &amp; Square-Root Impact Wall:</strong> Raise participation <code>Q / V_daily</code> by 4× to confirm bps impact doubles (<code>√4 = 2</code>) while dollar slippage jumps <strong>8×</strong>!</div>
        <div class="sim-grid">
          <div class="sim-controls">
            <label>Order Size (% of Daily Volume Q/V): <strong>${state.ePov.toFixed(1)}% ($${orderM.toFixed(1)}M)</strong>
              <input type="range" min="0.5" max="25" step="0.5" value="${state.ePov}" oninput="updLab('ePov', this.value)">
            </label>
            <label>Stock Daily Volatility (σ_d): <strong>${state.eVolD.toFixed(1)}%</strong>
              <input type="range" min="0.8" max="6.0" step="0.2" value="${state.eVolD}" oninput="updLab('eVolD', this.value)">
            </label>
            <label>Stock Average Daily Volume (ADV): <strong>$${state.eAdv}M</strong>
              <input type="range" min="10" max="500" step="10" value="${state.eAdv}" oninput="updLab('eAdv', this.value)">
            </label>
            <label>Almgren–Chriss Urgency (κT): <strong>${state.eUrg.toFixed(1)}</strong>
              <input type="range" min="0.0" max="5.0" step="0.2" value="${state.eUrg}" oninput="updLab('eUrg', this.value)">
            </label>
          </div>
          <div class="sim-stage">
            <div class="kpi-strip">
              <div class="kpi-box"><span>Peak √Q Impact</span><span class="kpi-val" style="color:var(--c-act3);">${sqrtImpactBps.toFixed(1)} bps</span></div>
              <div class="kpi-box"><span>Expected Impact Cost</span><span class="kpi-val" style="color:var(--c-crisis);">$${Math.round(impactDollars).toLocaleString()}</span></div>
              <div class="kpi-box"><span>45-bps Alpha Max Order</span><span class="kpi-val">$${capMaxOrderM.toFixed(1)}M</span></div>
            </div>
            <div class="plate-svg-wrap">
              <svg viewBox="0 0 620 300" role="img" aria-label="Almgren-Chriss optimal inventory liquidation curve versus TWAP">
                <rect width="620" height="300" rx="10" fill="var(--surface)"/>
                <line x1="62" y1="262" x2="572" y2="262" stroke="var(--line-2)"/>
                <line x1="62" y1="44" x2="62" y2="262" stroke="var(--line-2)"/>
                <line x1="62" y1="52" x2="572" y2="262" stroke="var(--ink-3)" stroke-width="2" stroke-dasharray="6 4"/>
                <path d="${acPts}" fill="none" stroke="var(--c-act4)" stroke-width="3.4"/>
                <text x="355" y="146" font-size="12.5" font-weight="700" fill="var(--ink-3)">Linear TWAP (λ → 0)</text>
                <text x="195" y="232" font-size="12.5" font-weight="800" fill="var(--c-act4)">Optimal sinh(κ(T−t)) Schedule</text>
                <text x="317" y="288" text-anchor="middle" font-family="var(--mono)" font-size="12" fill="var(--ink-2)">Execution Horizon t = 0 → T (100% Liquidated)</text>
              </svg>
            </div>
          </div>
        </div>
      `;
    } else if (state.labId === 'lab-dsr') {
      const srObs = state.dObsSr, N = Math.max(1, Math.round(state.dTrials)), Tyr = state.dYears, kurt = state.dKurt;
      const Tobs = Math.round(Tyr * 252);
      const gammaE = 0.5772156649;
      const sr0Ann = N === 1 ? 0 : (1 / Math.sqrt(Tyr)) * ((1 - gammaE) * normInv(1 - 1 / N) + gammaE * normInv(1 - 1 / (N * Math.E)));
      const srPerDay = srObs / Math.sqrt(252);
      const sr0PerDay = sr0Ann / Math.sqrt(252);
      const denom = Math.sqrt(Math.max(0.1, 1 + ((kurt - 1) / 4) * srPerDay * srPerDay));
      const zDsr = ((srPerDay - sr0PerDay) * Math.sqrt(Tobs - 1)) / denom;
      const dsrPct = normCDF(zDsr) * 100;
      const trueCells = Math.round(dsrPct);

      let grid = '';
      for (let i = 0; i < 100; i++) {
        const cx = 42 + (i % 10) * 34;
        const cy = 32 + Math.floor(i / 10) * 25;
        const col = i < trueCells ? 'var(--m-act2)' : 'var(--m-crisis)';
        grid += `<rect x="${cx - 11}" y="${cy - 8}" width="22" height="16" rx="4" fill="${col}"/>`;
      }

      mount.innerHTML = `
        <div class="orient-banner"><strong>Lab 4 · Deflated Sharpe Ratio &amp; 100-World Survival Grid:</strong> Notice how an impressive <strong>1.95 Sharpe</strong> over 3 years collapses below the 95% institutional bar once mined across <code>N = 180+</code> configurations!</div>
        <div class="sim-grid">
          <div class="sim-controls">
            <label>Observed Backtest Sharpe (SR̂): <strong>${srObs.toFixed(2)}</strong>
              <input type="range" min="0.6" max="3.5" step="0.05" value="${srObs}" oninput="updLab('dObsSr', this.value)">
            </label>
            <label>Independent Trials Searched (N): <strong>${N} trials</strong>
              <input type="range" min="1" max="1000" step="5" value="${N}" oninput="updLab('dTrials', this.value)">
            </label>
            <label>Backtest Sample Span (T): <strong>${Tyr.toFixed(1)} years</strong>
              <input type="range" min="1.0" max="15.0" step="0.5" value="${Tyr}" oninput="updLab('dYears', this.value)">
            </label>
            <label>Return Kurtosis (γ_4, Normal=3): <strong>${kurt.toFixed(1)}</strong>
              <input type="range" min="3.0" max="18.0" step="0.5" value="${kurt}" oninput="updLab('dKurt', this.value)">
            </label>
          </div>
          <div class="sim-stage">
            <div class="kpi-strip">
              <div class="kpi-box"><span>Expected Noise Max SR_0(N)</span><span class="kpi-val" style="color:var(--c-crisis);">${sr0Ann.toFixed(2)}</span></div>
              <div class="kpi-box"><span>Deflated Sharpe Confidence</span><span class="kpi-val" style="color:${dsrPct >= 95 ? 'var(--c-act2)' : 'var(--c-crisis)'};">${dsrPct.toFixed(1)}%</span></div>
              <div class="kpi-box"><span>Allocation Verdict</span><span class="kpi-val" style="color:${dsrPct >= 95 ? 'var(--c-act6)' : 'var(--c-crisis)'};">${dsrPct >= 95 ? 'PASS (≥95%)' : 'REJECT / OVERFIT'}</span></div>
            </div>
            <div style="display:flex;gap:16px;flex-wrap:wrap;font-size:14px;margin-block-end:8px;">
              <span><strong style="color:var(--c-act2);">■ Genuine Skill Worlds:</strong> ${trueCells} / 100</span>
              <span><strong style="color:var(--c-crisis);">■ Noise Selection-Bias Worlds:</strong> ${100 - trueCells} / 100</span>
            </div>
            <div class="plate-svg-wrap">
              <svg viewBox="0 0 390 282" role="img" aria-label="100-unit Deflated Sharpe probability grid">
                <rect width="390" height="282" rx="10" fill="var(--surface)"/>
                ${grid}
              </svg>
            </div>
          </div>
        </div>
      `;
    } else if (state.labId === 'lab-opp') {
      const axes = [
        { k: 'oForced', lbl: '1. Forced Counterparty', val: state.oForced },
        { k: 'oCapShield', lbl: '2. Capacity Shield', val: state.oCapShield },
        { k: 'oPitClean', lbl: '3. PIT Leakage Hygiene', val: state.oPitClean },
        { k: 'oExecSurv', lbl: '4. Execution / LVR Net', val: state.oExecSurv },
        { k: 'oTailConv', lbl: '5. Tail Convexity', val: state.oTailConv },
        { k: 'oDataMoat', lbl: '6. Data / Infra Moat', val: state.oDataMoat },
      ];
      const avg = Math.round(axes.reduce((s, a) => s + a.val, 0) / axes.length);
      const weakest = [...axes].sort((a, b) => a.val - b.val)[0];
      const cx = 240, cy = 148, R = 104;
      const pt = (i, rFrac) => {
        const ang = -Math.PI / 2 + (i * 2 * Math.PI) / 6;
        return [cx + R * rFrac * Math.cos(ang), cy + R * rFrac * Math.sin(ang)];
      };
      const ring = (f) => axes.map((_, i) => pt(i, f).map((v) => v.toFixed(1)).join(',')).join(' ');
      const poly = axes.map((a, i) => pt(i, a.val / 100).map((v) => v.toFixed(1)).join(',')).join(' ');
      const spokes = axes.map((a, i) => {
        const [x2, y2] = pt(i, 1);
        const [lx, ly] = pt(i, 1.24);
        return `<line x1="${cx}" y1="${cy}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="var(--line-2)"/>
                <text x="${lx.toFixed(1)}" y="${(ly + 4).toFixed(1)}" text-anchor="middle" font-size="11.8" font-weight="700">${esc(a.lbl.slice(3))} (${a.val})</text>`;
      }).join('');

      mount.innerHTML = `
        <div class="orient-banner"><strong>Lab 5 · Personal Quant Opportunity &amp; Strategy Stress-Tester:</strong> Score your own trading thesis or FinTech product across the 6 Systema Mercatuum structural survival axes, then export a formatted Markdown Research Memo.</div>
        <div class="sim-grid">
          <div class="sim-controls">
            <label>Strategy / Startup Thesis Name:
              <input type="text" class="search-input" value="${esc(state.oName)}" oninput="updLabStr('oName', this.value)">
            </label>
            ${axes.map((a) => `
              <label>${esc(a.lbl)}: <strong>${a.val} / 100</strong>
                <input type="range" min="10" max="100" step="2" value="${a.val}" oninput="updLab('${a.k}', this.value)">
              </label>
            `).join('')}
          </div>
          <div class="sim-stage">
            <div class="kpi-strip">
              <div class="kpi-box"><span>Composite Moat Score</span><span class="kpi-val" style="color:${avg >= 75 ? 'var(--c-act6)' : 'var(--c-act3)'};">${avg} / 100</span></div>
              <div class="kpi-box"><span>Primary Bottleneck</span><span class="kpi-val" style="font-size:13.5px;color:var(--c-crisis);">${esc(weakest.lbl.slice(3))}</span></div>
              <div class="kpi-box"><span>Readiness Tier</span><span class="kpi-val" style="font-size:14px;">${avg >= 80 ? 'High-Conviction Wedge' : (avg >= 65 ? 'Needs Friction Fix' : 'Crowded / Fragile')}</span></div>
            </div>
            <div class="plate-svg-wrap" style="margin-block-end:12px;">
              <svg viewBox="0 0 480 296" role="img" aria-label="6-axis radar chart of quantitative strategy moat">
                <rect width="480" height="296" rx="10" fill="var(--surface)"/>
                <polygon points="${ring(1)}" fill="none" stroke="var(--line-2)"/>
                <polygon points="${ring(0.66)}" fill="none" stroke="var(--line)" stroke-dasharray="3 3"/>
                <polygon points="${ring(0.33)}" fill="none" stroke="var(--line)" stroke-dasharray="3 3"/>
                ${spokes}
                <polygon points="${poly}" fill="color-mix(in oklab, var(--accent) 24%, transparent)" stroke="var(--accent)" stroke-width="2.8"/>
              </svg>
            </div>
            <button type="button" class="btn-primary" onclick="copyOppMemo(this)">Copy Markdown Research Memo</button>
          </div>
        </div>
      `;
    } else if (state.labId === 'lab-tracka') {
      const modeTabs = `
        <div class="filter-row" style="margin-block-end:14px;">
          <button type="button" class="tool-pill" aria-pressed="${state.taMode === 'pred' ? 'true' : 'false'}" onclick="updLabStr('taMode','pred')">A · Prediction Ladder Parity (#06)</button>
          <button type="button" class="tool-pill" aria-pressed="${state.taMode === 'amm' ? 'true' : 'false'}" onclick="updLabStr('taMode','amm')">B · v4 Hook + Perp-Hedged LP (#01)</button>
          <button type="button" class="tool-pill" aria-pressed="${state.taMode === 'flow' ? 'true' : 'false'}" onclick="updLabStr('taMode','flow')">C · Small-Cap Forced Flow &amp; Supply Chain (#03/#05)</button>
        </div>
      `;
      if (state.taMode === 'pred') {
        const grossEdgePct = (1 - state.taSumAsk) * 100;
        const feePct = state.taFeeBps / 100;
        const lockCostPct = 4.5 * (state.taDays / 365);
        const netPct = grossEdgePct - feePct - lockCostPct;
        const annApr = netPct * (365 / Math.max(1, state.taDays));
        const b1 = Math.max(4, grossEdgePct * 24), b2 = Math.max(4, (feePct + lockCostPct) * 24), b3 = Math.max(4, Math.abs(netPct) * 24);
        mount.innerHTML = `
          <div class="orient-banner"><strong>Lab 6A · Track A Prediction-Market Dutch-Book &amp; Digital Parity Simulator (Opp #06):</strong> Sweep a mutually exclusive outcome ladder when <code>∑ Ask &lt; $1.00 − Fees − LockupCost</code>.</div>
          ${modeTabs}
          <div class="sim-grid">
            <div class="sim-controls">
              <label>Sum of Outcome Bucket Asks (∑ P_ask): <strong>$${state.taSumAsk.toFixed(3)}</strong>
                <input type="range" min="0.900" max="1.010" step="0.005" value="${state.taSumAsk}" oninput="updLab('taSumAsk', this.value)">
              </label>
              <label>Combined Taker/Winner Fees &amp; Slippage: <strong>${state.taFeeBps} bps</strong>
                <input type="range" min="20" max="350" step="10" value="${state.taFeeBps}" oninput="updLab('taFeeBps', this.value)">
              </label>
              <label>Days Until Settlement Lockup: <strong>${state.taDays} days</strong>
                <input type="range" min="1" max="60" step="1" value="${state.taDays}" oninput="updLab('taDays', this.value)">
              </label>
            </div>
            <div class="sim-stage">
              <div class="kpi-strip">
                <div class="kpi-box"><span>Gross Parity Gap</span><span class="kpi-val">${grossEdgePct.toFixed(2)}%</span></div>
                <div class="kpi-box"><span>Net Locked Profit</span><span class="kpi-val" style="color:${netPct > 0 ? 'var(--c-act6)' : 'var(--c-crisis)'};">${netPct >= 0 ? '+' : ''}${netPct.toFixed(2)}%</span></div>
                <div class="kpi-box"><span>Annualized Simple Yield</span><span class="kpi-val" style="color:${annApr > 0 ? 'var(--c-act2)' : 'var(--c-crisis)'};">${annApr.toFixed(1)}%/yr</span></div>
              </div>
              <div class="plate-svg-wrap">
                <svg viewBox="0 0 560 230" role="img" aria-label="Prediction market arbitrage waterfall">
                  <rect width="560" height="230" rx="10" fill="var(--surface)"/>
                  <line x1="50" y1="186" x2="510" y2="186" stroke="var(--line-2)"/>
                  <rect x="92" y="${186 - Math.min(145, b1)}" width="92" height="${Math.min(145, b1)}" rx="6" fill="var(--m-act2)"/>
                  <text x="138" y="208" text-anchor="middle" font-size="12" font-weight="700">Gross Gap (+${grossEdgePct.toFixed(2)}%)</text>
                  <rect x="234" y="${186 - Math.min(145, b2)}" width="92" height="${Math.min(145, b2)}" rx="6" fill="var(--m-crisis)"/>
                  <text x="280" y="208" text-anchor="middle" font-size="12" font-weight="700">Fees+SOFR (−${(feePct+lockCostPct).toFixed(2)}%)</text>
                  <rect x="376" y="${186 - Math.min(145, b3)}" width="92" height="${Math.min(145, b3)}" rx="6" fill="${netPct > 0 ? 'var(--m-act6)' : 'var(--m-crisis)'}"/>
                  <text x="422" y="208" text-anchor="middle" font-size="12" font-weight="800">Net Arb (${netPct >= 0 ? '+' : ''}${netPct.toFixed(2)}%)</text>
                </svg>
              </div>
            </div>
          </div>
        `;
      } else if (state.taMode === 'amm') {
        const sig = state.taVol / 100;
        const rawLvrPct = (1 / 8) * sig * sig * state.taConc * 100;
        const effLvrPct = rawLvrPct * (1 - state.taHookShield / 100);
        const rebalPct = 0.85 * Math.sqrt(state.taConc) * sig * 2.2;
        const grossIn = state.taFeeApr + state.taFundApr;
        const netApr = grossIn - effLvrPct - rebalPct;
        mount.innerHTML = `
          <div class="orient-banner"><strong>Lab 6B · Uniswap v4 Dynamic-Hook + Short-Perp Funding Simulator (Opp #01):</strong> Balance Swap Fees + Perp Funding against concentrated <code>LVR = ⅛ σ² · c_tick</code> and hedge rebalance drag.</div>
          ${modeTabs}
          <div class="sim-grid">
            <div class="sim-controls">
              <label>Pool Swap Fee APR: <strong>${state.taFeeApr}%/yr</strong>
                <input type="range" min="4" max="70" step="2" value="${state.taFeeApr}" oninput="updLab('taFeeApr', this.value)">
              </label>
              <label>Short Perp Funding Rate (r_fund): <strong>${state.taFundApr >= 0 ? '+' : ''}${state.taFundApr}%/yr</strong>
                <input type="range" min="-20" max="40" step="1" value="${state.taFundApr}" oninput="updLab('taFundApr', this.value)">
              </label>
              <label>Token Realized Volatility (σ): <strong>${state.taVol}%/yr</strong>
                <input type="range" min="20" max="110" step="5" value="${state.taVol}" oninput="updLab('taVol', this.value)">
              </label>
              <label>Tick Concentration Multiplier (c_tick): <strong>${state.taConc.toFixed(1)}×</strong>
                <input type="range" min="1.0" max="12.0" step="0.5" value="${state.taConc}" oninput="updLab('taConc', this.value)">
              </label>
              <label>v4 Dynamic-Fee Hook LVR Shield: <strong>${state.taHookShield}%</strong>
                <input type="range" min="0" max="75" step="5" value="${state.taHookShield}" oninput="updLab('taHookShield', this.value)">
              </label>
            </div>
            <div class="sim-stage">
              <div class="kpi-strip">
                <div class="kpi-box"><span>Fees + Funding In</span><span class="kpi-val">+${grossIn.toFixed(1)}%/yr</span></div>
                <div class="kpi-box"><span>Mitigated LVR + Rebal</span><span class="kpi-val" style="color:var(--c-crisis);">−${(effLvrPct + rebalPct).toFixed(1)}%/yr</span></div>
                <div class="kpi-box"><span>Net Market-Neutral APR</span><span class="kpi-val" style="color:${netApr > 0 ? 'var(--c-act6)' : 'var(--c-crisis)'};">${netApr >= 0 ? '+' : ''}${netApr.toFixed(1)}%/yr</span></div>
              </div>
              <div class="plate-svg-wrap">
                <svg viewBox="0 0 560 230" role="img" aria-label="Delta-hedged AMM yield decomposition">
                  <rect width="560" height="230" rx="10" fill="var(--surface)"/>
                  <line x1="48" y1="184" x2="512" y2="184" stroke="var(--line-2)"/>
                  <rect x="74" y="${184 - Math.min(140, Math.max(6, grossIn * 2.1))}" width="84" height="${Math.min(140, Math.max(6, grossIn * 2.1))}" rx="6" fill="var(--m-act2)"/>
                  <text x="116" y="206" text-anchor="middle" font-size="11.8" font-weight="700">Carry (+${grossIn.toFixed(0)}%)</text>
                  <rect x="196" y="${184 - Math.min(140, Math.max(6, rawLvrPct * 2.1))}" width="84" height="${Math.min(140, Math.max(6, rawLvrPct * 2.1))}" rx="6" fill="var(--surface-3)" stroke="var(--c-crisis)" stroke-dasharray="4 3"/>
                  <text x="238" y="206" text-anchor="middle" font-size="11.8" fill="var(--ink-2)">Unshielded LVR</text>
                  <rect x="318" y="${184 - Math.min(140, Math.max(6, (effLvrPct + rebalPct) * 2.1))}" width="84" height="${Math.min(140, Math.max(6, (effLvrPct + rebalPct) * 2.1))}" rx="6" fill="var(--m-crisis)"/>
                  <text x="360" y="206" text-anchor="middle" font-size="11.8" font-weight="700">v4 Bleed (−${(effLvrPct+rebalPct).toFixed(1)}%)</text>
                  <rect x="432" y="${184 - Math.min(140, Math.max(6, Math.abs(netApr) * 2.1))}" width="72" height="${Math.min(140, Math.max(6, Math.abs(netApr) * 2.1))}" rx="6" fill="${netApr > 0 ? 'var(--m-act6)' : 'var(--m-crisis)'}"/>
                  <text x="468" y="206" text-anchor="middle" font-size="11.8" font-weight="800">Net (${netApr.toFixed(1)}%)</text>
                </svg>
              </div>
            </div>
          </div>
        `;
      } else {
        // Small-cap Forced-Flow & Supply-Chain Lead-Lag (20-stock equal-weight basket)
        const perStockDollars = (state.taCapK * 1000) / 20;
        const pov = perStockDollars / (state.taAdvM * 1e6);
        const rtImpactBps = 2 * 0.65 * 260 * Math.sqrt(pov); // round-trip √Q impact at σ_d=2.6%
        const netUserBps = state.taGrossBps - state.taSpreadBps - rtImpactBps;
        // Compare against a $50M institutional pod slice ($2.5M per stock!)
        const podPov = 2.5 / state.taAdvM;
        const podImpactBps = 2 * 0.65 * 260 * Math.sqrt(podPov);
        const netPodBps = state.taGrossBps - state.taSpreadBps - podImpactBps;

        mount.innerHTML = `
          <div class="orient-banner"><strong>Lab 6C · Small-Cap Forced-Flow &amp; Supply-Chain Capacity Shield (Opps #03 &amp; #05):</strong> Compare your net post-impact bps on a 20-stock small-cap basket against a <strong>$50M institutional pod</strong> crushed by <code>√(Q/V)</code> slippage!</div>
          ${modeTabs}
          <div class="sim-grid">
            <div class="sim-controls">
              <label>Your 20-Stock Basket Capital: <strong>$${state.taCapK.toLocaleString()}k ($${(perStockDollars/1000).toFixed(1)}k / stock)</strong>
                <input type="range" min="10" max="2000" step="10" value="${state.taCapK}" oninput="updLab('taCapK', this.value)">
              </label>
              <label>Target Small-Cap Stock ADV: <strong>$${state.taAdvM}M / day</strong>
                <input type="range" min="2" max="50" step="1" value="${state.taAdvM}" oninput="updLab('taAdvM', this.value)">
              </label>
              <label>Gross Event / Lead-Lag Alpha: <strong>+${state.taGrossBps} bps</strong>
                <input type="range" min="120" max="650" step="10" value="${state.taGrossBps}" oninput="updLab('taGrossBps', this.value)">
              </label>
              <label>Round-Trip Spread + Borrow Cost: <strong>${state.taSpreadBps} bps</strong>
                <input type="range" min="8" max="65" step="2" value="${state.taSpreadBps}" oninput="updLab('taSpreadBps', this.value)">
              </label>
            </div>
            <div class="sim-stage">
              <div class="kpi-strip">
                <div class="kpi-box"><span>Your √Q Slippage</span><span class="kpi-val">${rtImpactBps.toFixed(1)} bps</span></div>
                <div class="kpi-box"><span>Your Net Trade Edge</span><span class="kpi-val" style="color:${netUserBps > 0 ? 'var(--c-act6)' : 'var(--c-crisis)'};">${netUserBps >= 0 ? '+' : ''}${netUserBps.toFixed(0)} bps</span></div>
                <div class="kpi-box"><span>$50M Pod Net Edge</span><span class="kpi-val" style="color:${netPodBps > 50 ? 'var(--c-act3)' : 'var(--c-crisis)'};">${netPodBps >= 0 ? '+' : ''}${netPodBps.toFixed(0)} bps</span></div>
              </div>
              <p style="font-size:14px;color:var(--ink-2);margin-block-end:8px;">At <strong>$${state.taAdvM}M ADV</strong>, your $${(perStockDollars/1000).toFixed(1)}k order is <strong>${(pov*100).toFixed(3)}% of ADV</strong>, whereas a $50M pod ($2.5M/name = ${(podPov*100).toFixed(1)}% ADV) burns <strong>${podImpactBps.toFixed(0)} bps</strong> in round-trip impact!</p>
              <div class="plate-svg-wrap">
                <svg viewBox="0 0 560 220" role="img" aria-label="Solo trader versus institutional pod net alpha comparison">
                  <rect width="560" height="220" rx="10" fill="var(--surface)"/>
                  <line x1="60" y1="168" x2="500" y2="168" stroke="var(--line-2)"/>
                  <rect x="130" y="${168 - Math.min(130, Math.max(6, netUserBps * 0.24))}" width="110" height="${Math.min(130, Math.max(6, Math.abs(netUserBps) * 0.24))}" rx="6" fill="${netUserBps > 0 ? 'var(--m-act6)' : 'var(--m-crisis)'}"/>
                  <text x="185" y="192" text-anchor="middle" font-size="12.5" font-weight="800">You (+${netUserBps.toFixed(0)} bps)</text>
                  <rect x="320" y="${168 - (netPodBps > 0 ? Math.min(130, netPodBps * 0.24) : 4)}" width="110" height="${Math.min(130, Math.max(8, Math.abs(netPodBps) * 0.24))}" rx="6" fill="${netPodBps > 40 ? 'var(--m-act3)' : 'var(--m-crisis)'}"/>
                  <text x="375" y="192" text-anchor="middle" font-size="12.5" font-weight="800">$50M Pod (${netPodBps >= 0 ? '+' : ''}${netPodBps.toFixed(0)} bps)</text>
                </svg>
              </div>
            </div>
          </div>
        `;
      }
    }
  }

  /* 6. COMPLETE 48-BOOK QUANTITATIVE FINANCE LIBRARY */
  window.setBookCat = function (cat) { state.bookCat = cat; renderBooks(); };
  window.toggleBookFree = function () { state.bookFreeOnly = !state.bookFreeOnly; renderBooks(); };
  window.setBookQuery = function (q) { state.bookQuery = q; renderBooks(); };

  function renderBooks() {
    const mount = document.getElementById('booksMount');
    if (!mount) return;
    document.querySelectorAll('[data-bcat]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.bcat === state.bookCat ? 'true' : 'false'));
    document.getElementById('freeBooksBtn')?.setAttribute('aria-pressed', state.bookFreeOnly ? 'true' : 'false');

    const q = state.bookQuery.trim().toLowerCase();
    const list = DATA.books.filter((b) => {
      if (state.bookCat !== 'all' && b.cat !== state.bookCat) return false;
      if (state.bookFreeOnly && !b.is_free) return false;
      if (q && !(b.title + ' ' + b.author + ' ' + b.teaches + ' ' + b.lens).toLowerCase().includes(q)) return false;
      return true;
    });

    const countEl = document.getElementById('booksCountLabel');
    if (countEl) countEl.textContent = `Showing ${list.length} of ${DATA.books.length} Canonical Works`;

    if (!list.length) {
      mount.innerHTML = `<div class="sec-card"><p>No books matched <strong>“${esc(state.bookQuery)}”</strong> under current filters.</p><button type="button" class="tool-pill" onclick="setBookCat('all');state.bookFreeOnly=false;document.getElementById('bookSearchInput').value='';setBookQuery('');">Clear Book Filters</button></div>`;
      return;
    }

    mount.innerHTML = `<div class="cards-2">${list.map((b) => `
      <article class="sec-card" style="margin-block-end:0;padding:18px 20px;border-block-start:4px solid ${b.color};display:flex;flex-direction:column;justify-content:space-between;gap:10px;">
        <div>
          <div style="display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap;margin-block-end:6px;">
            <span class="pill-tag" style="color:${b.color};">${esc(b.lens)} · ${esc(b.level)}</span>
            <span class="pill-tag" style="${b.is_free ? 'border-color:var(--c-act6);color:var(--c-act6);' : ''}">${esc(b.access)}</span>
          </div>
          <h3 style="font-size:18px;margin-block-end:4px;">${esc(b.title)}</h3>
          <p style="font-family:var(--mono);font-size:12.5px;color:var(--ink-3);margin-block-end:8px;">${esc(b.author)}</p>
          <p style="font-size:14.5px;margin-block-end:6px;"><strong>What it teaches best:</strong> ${esc(b.teaches)}</p>
          <p style="font-size:14px;color:var(--ink-2);margin:0;"><strong style="color:var(--c-crisis);">What it leaves out:</strong> ${esc(b.blind_spot)}</p>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <a class="tool-pill" href="${esc(b.url)}" target="_blank" rel="noopener noreferrer">Open Book / Resource ↗</a>
          <button type="button" class="tool-pill" onclick="switchView('journey','${b.stop}',true)">Taught in ${b.stop.toUpperCase()} →</button>
        </div>
      </article>
    `).join('')}</div>`;
  }

  /* 7. 15-OPPORTUNITY 2026-2030 RADAR + TRACK A EXECUTION PLAYBOOKS */
  window.setOppTrack = function (tr) { state.oppTrack = tr; renderOpps(); };
  window.toggleAllPlaybooks = function () {
    const drawers = [...document.querySelectorAll('#oppsMount details.playbook-drawer')];
    if (!drawers.length) return;
    const allOpen = drawers.every((d) => d.open);
    const next = !allOpen;
    drawers.forEach((d) => { d.open = next; });
    state.trackAExpanded = next;
    const btn = document.getElementById('togglePlaybooksBtn');
    if (btn) {
      btn.setAttribute('aria-expanded', next ? 'true' : 'false');
      btn.textContent = next ? 'Collapse All Track A Playbooks' : 'Expand All Track A Playbooks';
    }
  };
  document.addEventListener('toggle', (ev) => {
    if (!ev.target.matches || !ev.target.matches('#oppsMount details.playbook-drawer')) return;
    const drawers = [...document.querySelectorAll('#oppsMount details.playbook-drawer')];
    const allOpen = drawers.length > 0 && drawers.every((d) => d.open);
    const btn = document.getElementById('togglePlaybooksBtn');
    if (btn) {
      btn.setAttribute('aria-expanded', allOpen ? 'true' : 'false');
      btn.textContent = allOpen ? 'Collapse All Track A Playbooks' : 'Expand All Track A Playbooks';
    }
  }, { capture: true });

  function renderOpps() {
    const mount = document.getElementById('oppsMount');
    if (!mount) return;
    document.querySelectorAll('[data-otrack]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.otrack === state.oppTrack ? 'true' : 'false'));
    const trackABox = document.getElementById('trackADeepSection');
    if (trackABox) trackABox.hidden = (state.oppTrack !== 'all' && state.oppTrack !== 'alpha');
    const list = DATA.opps.filter((o) => state.oppTrack === 'all' || o.track === state.oppTrack);

    mount.innerHTML = `<div class="cards-2">${list.map((o) => {
      const tc = o.track === 'alpha' ? 'var(--c-act2)' : (o.track === 'infra' ? 'var(--c-act7)' : 'var(--c-act1)');
      const bks = (o.books || []).map((bid) => DATA.books.find((b) => b.id === bid)).filter(Boolean);
      const pb = o.playbook;
      const pbHtml = pb ? `
        <details class="playbook-drawer" ${state.trackAExpanded ? 'open' : ''}>
          <summary><span>Execution Playbook, Exact Math, Free APIs &amp; Retail Verdict</span></summary>
          <div style="padding-block-start:10px;display:grid;gap:8px;font-size:14px;">
            <p style="margin:0;"><strong style="color:var(--c-act6);">Retail / Solo Feasibility:</strong> ${esc(pb.retail_verdict)}</p>
            <div style="padding:8px 10px;border-radius:8px;background:var(--surface);border:1px solid var(--line);overflow-x:auto;">${mathHTML(pb.formula, false)}</div>
            <p style="margin:0;"><strong>Data Feeds &amp; Cost:</strong> ${esc(pb.data_apis)}</p>
            <p style="margin:0;"><strong>Step-by-Step Rules:</strong> ${esc(pb.entry_exit)}</p>
            <p style="margin:0;color:var(--ink-2);"><strong>Worked Trade P&amp;L:</strong> ${esc(pb.worked_trade)}</p>
          </div>
        </details>
      ` : '';
      return `
        <article class="sec-card" style="margin-block-end:0;padding:20px;border-block-start:4px solid ${tc};display:flex;flex-direction:column;justify-content:space-between;gap:12px;">
          <div>
            <div style="display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap;margin-block-end:6px;">
              <span class="pill-tag" style="color:${tc};">#${esc(o.num)} · ${esc(o.badge)}</span>
              <span class="pill-tag">${esc(o.capital)}</span>
            </div>
            <h3 style="font-size:18.5px;margin-block-end:8px;">${esc(o.title)}</h3>
            <div class="cards-2" style="gap:10px;margin-block-end:10px;">
              <div>
                <div style="display:flex;justify-content:space-between;font-size:12.5px;font-weight:700;"><span>Structural Moat</span><span>${o.moat}/100</span></div>
                <div class="meter-track"><div class="meter-fill" style="width:${o.moat}%;background:${tc};"></div></div>
              </div>
              <div>
                <div style="display:flex;justify-content:space-between;font-size:12.5px;font-weight:700;"><span>Uncrowdedness</span><span>${o.uncrowded}/100</span></div>
                <div class="meter-track"><div class="meter-fill" style="width:${o.uncrowded}%;background:var(--c-act6);"></div></div>
              </div>
            </div>
            <p style="font-size:14.5px;margin-block-end:6px;"><strong>Why It Exists (Forced Counterparty / Wedge):</strong> ${esc(o.forced_counterparty)}</p>
            <p style="font-size:14.5px;margin-block-end:6px;"><strong>Quantitative Blueprint:</strong> ${esc(o.mechanism)}</p>
            <p style="font-size:14px;color:var(--ink-2);margin-block-end:6px;"><strong>Math &amp; Book Stack:</strong> ${esc(o.math_stack)}</p>
            <p style="font-size:14px;color:var(--c-crisis);margin:0;"><strong>#1 Failure Trap:</strong> ${esc(o.trap)}</p>
            ${pbHtml}
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button type="button" class="tool-pill" onclick="switchView('journey','${o.stop_id}',true)">Study ${o.stop_id.toUpperCase()} →</button>
            ${pb ? `<button type="button" class="tool-pill" style="border-color:var(--c-act2);color:var(--c-act2);" onclick="switchView('labs','lab-tracka',true)">Simulate in Lab 6 →</button>` : `<button type="button" class="tool-pill" onclick="updLabStr('oName','${esc(o.title)}');switchView('labs','lab-opp',true)">Stress-Test in Lab 5 →</button>`}
            ${bks[0] ? `<button type="button" class="tool-pill" onclick="switchView('books','${bks[0].cat}',true)">Book: ${esc(bks[0].title.split(':')[0])}</button>` : ''}
          </div>
        </article>
      `;
    }).join('')}</div>`;
  }

  /* 8. GLOBAL `/` SEARCH + A-Z GLOSSARY MODAL */
  const searchDlg = document.getElementById('searchDialog');
  const searchInput = document.getElementById('globalSearchInput');
  const searchOut = document.getElementById('searchResults');
  let currentHits = [];

  window.openSearch = function (tab = 'search') {
    state.searchTab = tab;
    state.searchHitIdx = 0;
    if (!searchDlg) return;
    if (!searchDlg.open) searchDlg.showModal();
    window.renderSearch();
    if (tab === 'search' && searchInput) searchInput.focus();
  };

  window.renderSearch = function () {
    if (!searchOut) return;
    document.querySelectorAll('[data-stab]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.stab === state.searchTab ? 'true' : 'false'));
    if (state.searchTab === 'az') {
      const sorted = [...DATA.glossary].sort((a, b) => a.term.localeCompare(b.term));
      searchOut.innerHTML = sorted.map((g) => `
        <button type="button" class="search-hit" onclick="document.getElementById('searchDialog').close();switchView('journey','${g.stop_id}',true)">
          <span><strong>${esc(g.term)}</strong> <span style="font-family:var(--mono);font-size:12px;color:var(--ink-3);">(${esc(g.symbol)})</span> — <span style="color:var(--ink-2);">${esc(g.plain)}</span></span>
          <span class="pill-tag">${g.stop_id.toUpperCase()}</span>
        </button>
      `).join('');
      return;
    }

    const q = (searchInput ? searchInput.value : '').trim().toLowerCase();
    const hits = [];
    DATA.stops.forEach((s) => {
      const hay = `${s.title} ${(s.digest || []).join(' ')} ${s.history.headline}`.toLowerCase();
      if (!q || hay.includes(q)) hits.push({ kind: 'Lesson', title: `Stop ${String(s.num).padStart(2, '0')} · ${s.title}`, view: 'journey', sub: s.id });
    });
    DATA.dissectors.forEach((e) => {
      if (!q || (e.title + ' ' + e.one_breath).toLowerCase().includes(q)) hits.push({ kind: 'Equation', title: `Eq #${e.num} · ${e.title}`, view: 'dissector', sub: e.id });
    });
    DATA.books.forEach((b) => {
      if (q && (b.title + ' ' + b.author + ' ' + b.teaches).toLowerCase().includes(q)) hits.push({ kind: 'Book', title: `${b.title} — ${b.author}`, view: 'books', sub: b.cat });
    });
    DATA.opps.forEach((o) => {
      if (q && (o.title + ' ' + o.mechanism + ' ' + o.badge).toLowerCase().includes(q)) hits.push({ kind: 'Opportunity', title: `Opp #${o.num} · ${o.title}`, view: 'opps', sub: o.track });
    });
    DATA.glossary.forEach((g) => {
      if (!q || (g.term + ' ' + g.plain + ' ' + (g.aliases || []).join(' ')).toLowerCase().includes(q)) {
        hits.push({ kind: g.category, title: `${g.term} — ${g.plain}`, view: 'journey', sub: g.stop_id });
      }
    });

    currentHits = hits.slice(0, 18);
    if (state.searchHitIdx >= currentHits.length) state.searchHitIdx = 0;

    if (!currentHits.length) {
      const suggestions = ['Girsanov', 'Rough volatility', 'Marchenko', 'LVR', 'Paleologo', 'Bitemporal'];
      searchOut.innerHTML = `
        <div style="padding:16px;border-radius:10px;background:var(--surface-2);">
          <p style="margin-block-end:10px;">No matches for <strong>“${esc(q)}”</strong> across lessons, equations, books, or opportunities. Try one of these:</p>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            ${suggestions.map((sg) => `<button type="button" class="tool-pill" onclick="document.getElementById('globalSearchInput').value='${sg}';renderSearch();">${sg}</button>`).join('')}
            <button type="button" class="tool-pill" onclick="document.getElementById('globalSearchInput').value='';renderSearch();">Clear search</button>
          </div>
        </div>
      `;
      return;
    }

    searchOut.innerHTML = currentHits.map((h, i) => `
      <button type="button" class="search-hit" aria-selected="${i === state.searchHitIdx ? 'true' : 'false'}" onclick="document.getElementById('searchDialog').close();switchView('${h.view}','${h.sub}',true)">
        <span>${esc(h.title)}</span><span class="pill-tag">${esc(h.kind)}</span>
      </button>
    `).join('');
  };

  if (searchInput) {
    searchInput.addEventListener('keydown', (ev) => {
      if (!currentHits.length) return;
      if (ev.key === 'ArrowDown') { ev.preventDefault(); state.searchHitIdx = (state.searchHitIdx + 1) % currentHits.length; window.renderSearch(); }
      else if (ev.key === 'ArrowUp') { ev.preventDefault(); state.searchHitIdx = (state.searchHitIdx - 1 + currentHits.length) % currentHits.length; window.renderSearch(); }
      else if (ev.key === 'Enter') {
        ev.preventDefault();
        const h = currentHits[state.searchHitIdx];
        if (h) { searchDlg.close(); window.switchView(h.view, h.sub, true); }
      }
    });
  }

  /* Safari light-dismiss fallback for <dialog closedby="any"> (modern-web-guidance light-dismiss-a-dialog) */
  document.querySelectorAll('dialog[closedby="any"]').forEach((dialog) => {
    if (!('closedBy' in HTMLDialogElement.prototype)) {
      dialog.addEventListener('click', (event) => {
        if (event.target !== dialog) return;
        const rect = dialog.getBoundingClientRect();
        const isDialogContent = (
          rect.top <= event.clientY && event.clientY <= rect.top + rect.height &&
          rect.left <= event.clientX && event.clientX <= rect.left + rect.width
        );
        if (!isDialogContent) dialog.close();
      });
    }
  });

  /* Global Keyboard Shortcuts */
  window.addEventListener('keydown', (ev) => {
    if (ev.target && ['INPUT', 'TEXTAREA', 'SELECT'].includes(ev.target.tagName)) return;
    if (ev.key === '/') { ev.preventDefault(); window.openSearch('search'); }
    if (state.view === 'journey' && state.journeyMode === 'card') {
      if (ev.key === 'ArrowRight') window.goToStop(state.stopIdx + 1);
      if (ev.key === 'ArrowLeft') window.goToStop(state.stopIdx - 1);
    }
  });

  /* Boot & Hash Router */
  function applyHash() {
    const raw = (location.hash || '').replace(/^#/, '');
    syncThemeBtn();
    syncMeasureBtn();
    renderFloorDetail();
    selectThread(state.threadIdx);
    renderStopCard();
    renderDissector();
    renderTree();
    renderLab();
    renderBooks();
    renderOpps();
    if (raw) {
      const [v, sub] = raw.split('/');
      window.switchView(v, sub || null, false);
    }
  }

  window.addEventListener('hashchange', applyHash);
  applyHash();

  window.__onKatexReady = function () {
    renderFloorDetail();
    renderStopCard();
    renderDissector();
    renderTree();
    renderOpps();
  };
})();
"""
