# -*- coding: utf-8 -*-
"""Kinetic Editorial CSS System for Systema Mercatuum (Studio Daylight & Midnight Cinema, 7 Views, @container Tables, Print)."""

APP_CSS = r"""
:root {
  color-scheme: light dark;
  --target-size: 44px;

  --bg-light: #f6f4ee;           --bg-dark: #090c15;
  --surface-light: #ffffff;      --surface-dark: #121726;
  --surface-2-light: #eeeae0;    --surface-2-dark: #192036;
  --surface-3-light: #e2dccf;    --surface-3-dark: #232c48;

  --ink-light: #11141c;          --ink-dark: #eff3fc;
  --ink-2-light: #363e4d;        --ink-2-dark: #c4cde8;
  --ink-3-light: #50586a;        --ink-3-dark: #94a0c4;

  --line-light: #d5cfc2;         --line-dark: #283152;
  --line-2-light: #b3aa99;       --line-2-dark: #3e4b7a;
  --ctrl-border-light: #6f6a5e;  --ctrl-border-dark: #7580b0;

  --accent-light: #0b7a72;       --accent-dark: #2ee6c5;
  --accent-ink-light: #ffffff;   --accent-ink-dark: #04241e;
  --link-visited-light: #7422bf; --link-visited-dark: #c99bff;
  --btn-light: #11141c;          --btn-dark: #eff3fc;
  --btn-ink-light: #ffffff;      --btn-ink-dark: #090c15;

  --bg-hist-light: #f8f1df;      --bg-hist-dark: #1c1912;
  --border-hist-light: #d8bc7e;  --border-hist-dark: #594822;

  /* Systema Intelligentiae WCAG AA Text-Safe Jewel Palette (>= 4.6:1) */
  --c-crisis-l: #c41c38;         --c-crisis-d: #ff6b84;
  --c-act1-l: #155e75;           --c-act1-d: #38bdf8;
  --c-act2-l: #0f766e;           --c-act2-d: #2dd4bf;
  --c-act3-l: #9c4808;           --c-act3-d: #fbbf24;
  --c-act4-l: #4338ca;           --c-act4-d: #818cf8;
  --c-act5-l: #1d4ed8;           --c-act5-d: #60a5fa;
  --c-act6-l: #0b7547;           --c-act6-d: #34d399;
  --c-act7-l: #7e22ce;           --c-act7-d: #c084fc;

  /* Vivid Graphical Marks (>= 3.0:1 non-text) */
  --m-crisis-l: #d92642;         --m-crisis-d: #ff6b84;
  --m-act1-l: #0e7c9b;           --m-act1-d: #38bdf8;
  --m-act2-l: #0f8c82;           --m-act2-d: #2dd4bf;
  --m-act3-l: #b85d0a;           --m-act3-d: #fbbf24;
  --m-act4-l: #4f46e5;           --m-act4-d: #818cf8;
  --m-act5-l: #2563eb;           --m-act5-d: #60a5fa;
  --m-act6-l: #0d9158;           --m-act6-d: #34d399;
  --m-act7-l: #9333ea;           --m-act7-d: #c084fc;

  /* Fallback light defaults */
  --bg: var(--bg-light); --surface: var(--surface-light);
  --surface-2: var(--surface-2-light); --surface-3: var(--surface-3-light);
  --ink: var(--ink-light); --ink-2: var(--ink-2-light); --ink-3: var(--ink-3-light);
  --line: var(--line-light); --line-2: var(--line-2-light); --ctrl-border: var(--ctrl-border-light);
  --accent: var(--accent-light); --accent-ink: var(--accent-ink-light);
  --link-visited: var(--link-visited-light);
  --btn: var(--btn-light); --btn-ink: var(--btn-ink-light);
  --bg-hist: var(--bg-hist-light); --border-hist: var(--border-hist-light);
  --c-crisis: var(--c-crisis-l);
  --c-act1: var(--c-act1-l); --c-act2: var(--c-act2-l); --c-act3: var(--c-act3-l);
  --c-act4: var(--c-act4-l); --c-act5: var(--c-act5-l); --c-act6: var(--c-act6-l); --c-act7: var(--c-act7-l);
  --m-crisis: var(--m-crisis-l);
  --m-act1: var(--m-act1-l); --m-act2: var(--m-act2-l); --m-act3: var(--m-act3-l);
  --m-act4: var(--m-act4-l); --m-act5: var(--m-act5-l); --m-act6: var(--m-act6-l); --m-act7: var(--m-act7-l);
  --scrollbar-thumb: #6f6a5e; --scrollbar-track: #eeeae0;

  @media (prefers-color-scheme: dark) {
    --bg: var(--bg-dark); --surface: var(--surface-dark);
    --surface-2: var(--surface-2-dark); --surface-3: var(--surface-3-dark);
    --ink: var(--ink-dark); --ink-2: var(--ink-2-dark); --ink-3: var(--ink-3-dark);
    --line: var(--line-dark); --line-2: var(--line-2-dark); --ctrl-border: var(--ctrl-border-dark);
    --accent: var(--accent-dark); --accent-ink: var(--accent-ink-dark);
    --link-visited: var(--link-visited-dark);
    --btn: var(--btn-dark); --btn-ink: var(--btn-ink-dark);
    --bg-hist: var(--bg-hist-dark); --border-hist: var(--border-hist-dark);
    --c-crisis: var(--c-crisis-d);
    --c-act1: var(--c-act1-d); --c-act2: var(--c-act2-d); --c-act3: var(--c-act3-d);
    --c-act4: var(--c-act4-d); --c-act5: var(--c-act5-d); --c-act6: var(--c-act6-d); --c-act7: var(--c-act7-d);
    --m-crisis: var(--m-crisis-d);
    --m-act1: var(--m-act1-d); --m-act2: var(--m-act2-d); --m-act3: var(--m-act3-d);
    --m-act4: var(--m-act4-d); --m-act5: var(--m-act5-d); --m-act6: var(--m-act6-d); --m-act7: var(--m-act7-d);
    --scrollbar-thumb: #7580b0; --scrollbar-track: #192036;
  }

  /* Reflect <meta name="color-scheme"> override in CSS (modern-web-guidance dark-mode-toggle) */
  &:has(> head > meta[name="color-scheme"][content="dark"]) {
    color-scheme: dark;
    --bg: var(--bg-dark); --surface: var(--surface-dark);
    --surface-2: var(--surface-2-dark); --surface-3: var(--surface-3-dark);
    --ink: var(--ink-dark); --ink-2: var(--ink-2-dark); --ink-3: var(--ink-3-dark);
    --line: var(--line-dark); --line-2: var(--line-2-dark); --ctrl-border: var(--ctrl-border-dark);
    --accent: var(--accent-dark); --accent-ink: var(--accent-ink-dark);
    --link-visited: var(--link-visited-dark);
    --btn: var(--btn-dark); --btn-ink: var(--btn-ink-dark);
    --bg-hist: var(--bg-hist-dark); --border-hist: var(--border-hist-dark);
    --c-crisis: var(--c-crisis-d);
    --c-act1: var(--c-act1-d); --c-act2: var(--c-act2-d); --c-act3: var(--c-act3-d);
    --c-act4: var(--c-act4-d); --c-act5: var(--c-act5-d); --c-act6: var(--c-act6-d); --c-act7: var(--c-act7-d);
    --m-crisis: var(--m-crisis-d);
    --m-act1: var(--m-act1-d); --m-act2: var(--m-act2-d); --m-act3: var(--m-act3-d);
    --m-act4: var(--m-act4-d); --m-act5: var(--m-act5-d); --m-act6: var(--m-act6-d); --m-act7: var(--m-act7-d);
  }

  &:has(> head > meta[name="color-scheme"][content="light"]) {
    color-scheme: light;
    --bg: var(--bg-light); --surface: var(--surface-light);
    --surface-2: var(--surface-2-light); --surface-3: var(--surface-3-light);
    --ink: var(--ink-light); --ink-2: var(--ink-2-light); --ink-3: var(--ink-3-light);
    --line: var(--line-light); --line-2: var(--line-2-light); --ctrl-border: var(--ctrl-border-light);
    --accent: var(--accent-light); --accent-ink: var(--accent-ink-light);
    --link-visited: var(--link-visited-light);
    --btn: var(--btn-light); --btn-ink: var(--btn-ink-light);
    --bg-hist: var(--bg-hist-light); --border-hist: var(--border-hist-light);
    --c-crisis: var(--c-crisis-l);
    --c-act1: var(--c-act1-l); --c-act2: var(--c-act2-l); --c-act3: var(--c-act3-l);
    --c-act4: var(--c-act4-l); --c-act5: var(--c-act5-l); --c-act6: var(--c-act6-l); --c-act7: var(--c-act7-l);
    --m-crisis: var(--m-crisis-l);
    --m-act1: var(--m-act1-l); --m-act2: var(--m-act2-l); --m-act3: var(--m-act3-l);
    --m-act4: var(--m-act4-l); --m-act5: var(--m-act5-l); --m-act6: var(--m-act6-l); --m-act7: var(--m-act7-l);
  }

  @supports (color: light-dark(white, black)) {
    --bg: light-dark(var(--bg-light), var(--bg-dark));
    --surface: light-dark(var(--surface-light), var(--surface-dark));
    --surface-2: light-dark(var(--surface-2-light), var(--surface-2-dark));
    --surface-3: light-dark(var(--surface-3-light), var(--surface-3-dark));
    --ink: light-dark(var(--ink-light), var(--ink-dark));
    --ink-2: light-dark(var(--ink-2-light), var(--ink-2-dark));
    --ink-3: light-dark(var(--ink-3-light), var(--ink-3-dark));
    --line: light-dark(var(--line-light), var(--line-dark));
    --line-2: light-dark(var(--line-2-light), var(--line-2-dark));
    --ctrl-border: light-dark(var(--ctrl-border-light), var(--ctrl-border-dark));
    --accent: light-dark(var(--accent-light), var(--accent-dark));
    --accent-ink: light-dark(var(--accent-ink-light), var(--accent-ink-dark));
    --link-visited: light-dark(var(--link-visited-light), var(--link-visited-dark));
    --btn: light-dark(var(--btn-light), var(--btn-dark));
    --btn-ink: light-dark(var(--btn-ink-light), var(--btn-ink-dark));
    --bg-hist: light-dark(var(--bg-hist-light), var(--bg-hist-dark));
    --border-hist: light-dark(var(--border-hist-light), var(--border-hist-dark));
    --c-crisis: light-dark(var(--c-crisis-l), var(--c-crisis-d));
    --c-act1: light-dark(var(--c-act1-l), var(--c-act1-d));
    --c-act2: light-dark(var(--c-act2-l), var(--c-act2-d));
    --c-act3: light-dark(var(--c-act3-l), var(--c-act3-d));
    --c-act4: light-dark(var(--c-act4-l), var(--c-act4-d));
    --c-act5: light-dark(var(--c-act5-l), var(--c-act5-d));
    --c-act6: light-dark(var(--c-act6-l), var(--c-act6-d));
    --c-act7: light-dark(var(--c-act7-l), var(--c-act7-d));
    --m-crisis: light-dark(var(--m-crisis-l), var(--m-crisis-d));
    --m-act1: light-dark(var(--m-act1-l), var(--m-act1-d));
    --m-act2: light-dark(var(--m-act2-l), var(--m-act2-d));
    --m-act3: light-dark(var(--m-act3-l), var(--m-act3-d));
    --m-act4: light-dark(var(--m-act4-l), var(--m-act4-d));
    --m-act5: light-dark(var(--m-act5-l), var(--m-act5-d));
    --m-act6: light-dark(var(--m-act6-l), var(--m-act6-d));
    --m-act7: light-dark(var(--m-act7-l), var(--m-act7-d));
  }

  accent-color: var(--accent);
  scrollbar-color: var(--scrollbar-thumb) var(--scrollbar-track);
  --display: 'Fraunces', Georgia, serif;
  --body: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
  --mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
  --r-sm: 8px; --r-md: 12px; --r-lg: 16px;
}

/* Scroll Progress Hairline */
#scrollProgress {
  position: fixed; inset: 0 0 auto 0; height: 3.5px; z-index: 90;
  background: linear-gradient(90deg, var(--m-act1), var(--m-act2), var(--m-act3), var(--m-act4), var(--m-act6), var(--m-act7));
  transform-origin: 0 50%; transform: scaleX(0); pointer-events: none;
}
@media (prefers-reduced-motion: no-preference) {
  @supports (animation-timeline: scroll()) {
    @keyframes grow-progress { from { transform: scaleX(0); } to { transform: scaleX(1); } }
    #scrollProgress { animation: grow-progress auto linear; animation-timeline: scroll(root block); }
  }
}

/* Directional View Transitions (modern-web-guidance directional-navigation-transitions) */
@keyframes slide-to-left { to { transform: translateX(-28px); opacity: 0; } }
@keyframes slide-from-right { from { transform: translateX(28px); opacity: 0; } }
@keyframes slide-to-right { to { transform: translateX(28px); opacity: 0; } }
@keyframes slide-from-left { from { transform: translateX(-28px); opacity: 0; } }
::view-transition-group(root) { animation: 0.26s cubic-bezier(0.22, 1, 0.36, 1) both; }
html:active-view-transition-type(forward)::view-transition-old(root) { animation-name: slide-to-left; }
html:active-view-transition-type(forward)::view-transition-new(root) { animation-name: slide-from-right; }
html:active-view-transition-type(backward)::view-transition-old(root) { animation-name: slide-to-right; }
html:active-view-transition-type(backward)::view-transition-new(root) { animation-name: slide-from-left; }

*, *::before, *::after { box-sizing: border-box; }
[hidden] { display: none !important; }
html { scroll-behavior: smooth; scroll-padding-top: 5rem; }
body {
  margin: 0; background-color: var(--bg);
  background-image: radial-gradient(var(--line) 0.85px, transparent 0.85px);
  background-size: 24px 24px;
  color: var(--ink); font-family: var(--body); font-size: 16px; line-height: 1.62;
  font-variant-numeric: tabular-nums lining-nums; padding-block-end: 88px;
}
h1, h2 { font-family: var(--display); line-height: 1.15; margin: 0 0 0.45em; text-wrap: balance; }
h3, h4 { font-family: var(--body); line-height: 1.24; margin: 0 0 0.4em; text-wrap: balance; }
p, li { text-wrap: pretty; }
p { margin: 0 0 0.85em; }
a { color: var(--accent); text-underline-offset: 3px; }
a:visited { color: var(--link-visited); }
img, svg { max-inline-size: 100%; }
svg text { fill: var(--ink); font-family: var(--body); }
svg .mono { font-family: var(--mono); }
svg .serif { font-family: var(--display); }
button, input, select { font: inherit; color: inherit; }

.ic { width: 16px; height: 16px; flex: none; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.visually-hidden { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0,0,0,0); white-space: nowrap; border: 0; }
.skip-link:focus {
  position: fixed; inset-block-start: 10px; inset-inline-start: 10px; z-index: 999;
  width: auto; height: auto; clip: auto; padding: 10px 16px; min-block-size: 44px;
  background: var(--btn); color: var(--btn-ink); border-radius: var(--r-sm); font-weight: 700; text-decoration: none;
}
:where(a:any-link, button, input, select, summary, [tabindex="0"]):focus-visible {
  outline: 2.5px solid var(--accent); outline-offset: 2px;
}

/* Sticky Single-Row Header */
.site-head {
  position: sticky; inset-block-start: 0; z-index: 100;
  background: color-mix(in oklab, var(--surface) 92%, transparent);
  backdrop-filter: blur(12px); border-block-end: 1.5px solid var(--line);
}
.head-wrap {
  max-width: 1420px; margin-inline: auto; padding: 5px 16px;
  display: flex; align-items: center; justify-content: space-between; gap: 8px;
}
.brand {
  display: inline-flex; align-items: center; gap: 8px; min-block-size: 44px;
  text-decoration: none; color: var(--ink) !important; font-family: var(--display); font-weight: 800; font-size: 18px; white-space: nowrap;
}
.brand-mark { display: inline-grid; grid-template-columns: repeat(3, 6px); gap: 2.5px; }
.brand-mark i { display: block; width: 6px; height: 6px; border-radius: 2px; }

.site-nav { display: flex; align-items: center; gap: 2px; padding: 3px; border-radius: 999px; background: var(--surface-2); border: 1px solid var(--line); }
.nav-link {
  border: 1px solid transparent; background: transparent; color: var(--ink-2);
  padding: 6px 10px; min-block-size: 44px; border-radius: 999px; font-size: 13px; font-weight: 700;
  cursor: pointer; white-space: nowrap; display: inline-flex; align-items: center; gap: 4px;
}
.nav-link:hover { color: var(--ink); background: var(--surface); }
.nav-link[aria-current="page"] { background: var(--btn); color: var(--btn-ink); border-color: var(--btn); }
.nav-count { font-family: var(--mono); font-size: 12px; padding: 1px 5px; border-radius: 999px; background: color-mix(in oklab, var(--accent) 14%, var(--surface)); color: var(--accent); }
.nav-link[aria-current="page"] .nav-count { background: color-mix(in oklab, var(--btn-ink) 20%, transparent); color: var(--btn-ink); }

.head-tools { display: flex; align-items: center; gap: 5px; }
.tool-pill {
  display: inline-flex; align-items: center; justify-content: center; gap: 5px;
  padding: 6px 11px; min-block-size: var(--target-size); min-inline-size: var(--target-size);
  border-radius: 999px; border: 1.5px solid var(--line-2); background: var(--surface);
  color: var(--ink); font-size: 12.5px; font-weight: 700; cursor: pointer; text-decoration: none; white-space: nowrap;
}
.tool-pill:hover { border-color: var(--accent); }
.tool-pill[aria-pressed="true"] { border-color: var(--accent); background: color-mix(in oklab, var(--accent) 14%, var(--surface)); }
select.tool-pill { max-inline-size: min(100%, calc(100vw - 40px)); min-inline-size: 0; overflow: hidden; text-overflow: ellipsis; }
.book-search-row { display: grid; grid-template-columns: 1fr auto; gap: 10px; margin-block-end: 18px; }
.pill-tag {
  display: inline-flex; align-items: center; gap: 5px; font-family: var(--mono); font-size: 12px; font-weight: 700;
  padding: 3px 9px; border-radius: 999px; background: var(--surface-2); border: 1px solid var(--line); color: var(--ink-2);
}
.adot { display: inline-block; width: 8px; height: 8px; border-radius: 999px; flex: none; }

.btn-primary, .btn-ghost {
  display: inline-flex; align-items: center; justify-content: center; gap: 8px;
  padding: 10px 18px; min-block-size: var(--target-size); border-radius: var(--r-sm);
  font-size: 14.5px; font-weight: 700; cursor: pointer; text-decoration: none; border: 1.5px solid transparent;
}
.btn-primary { background: var(--btn); color: var(--btn-ink); border-color: var(--btn); }
.btn-ghost { background: var(--surface); color: var(--ink); border-color: var(--line-2); }
.btn-ghost:hover { border-color: var(--accent); }

/* Layout & Sections */
.wrap { max-width: 1340px; margin-inline: auto; padding: 24px 20px; }
.spine-wrap { max-width: 880px; margin-inline: auto; }
.eyebrow { display: block; font-family: var(--mono); font-size: 12px; font-weight: 700; color: var(--ink-3); margin-block-end: 6px; }
.hero-grid { display: grid; grid-template-columns: minmax(0, 1.12fr) minmax(0, 0.98fr); gap: 28px; align-items: center; margin-block-end: 24px; }
.hero-title { font-size: clamp(2rem, 3.8vw, 3.05rem); font-weight: 800; }
.hero-accent { font-style: italic; color: var(--accent); }
.spectrum-bar { display: grid; grid-template-columns: repeat(6, 1fr); gap: 4px; height: 6px; margin-block: 12px 16px; }
.spectrum-bar span { border-radius: 999px; }
.lede { font-size: 16.5px; color: var(--ink-2); max-width: 64ch; }
.edition-ledger { display: flex; flex-wrap: wrap; gap: 8px 12px; font-size: 14px; color: var(--ink-2); padding: 10px 14px; background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-md); margin-block-end: 16px; }
.cta-row { display: flex; flex-wrap: wrap; gap: 10px; }
.sec-card { background: var(--surface); border: 1.5px solid var(--line); border-radius: var(--r-lg); padding: 22px 24px; margin-block-end: 20px; overflow-x: clip; }
.katex-display { overflow-x: auto; overflow-y: hidden; max-inline-size: 100%; }
.plate-svg-wrap svg { display: block; inline-size: 100%; block-size: auto; border-radius: var(--r-md); border: 1px solid var(--line); }

/* 3-Door Onboarding & Banners */
.door-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin-block-end: 22px; }
.door-card {
  text-align: start; padding: 16px 18px; border-radius: var(--r-md); border: 1.5px solid var(--line);
  background: var(--surface); color: var(--ink); cursor: pointer; display: grid; gap: 4px;
}
.door-card:hover { border-color: var(--accent); }
.orient-banner {
  padding: 12px 16px; border-radius: var(--r-md); background: var(--surface-2); border: 1px solid var(--line);
  font-size: 15px; color: var(--ink-2); margin-block-end: 18px;
}

/* Ground-Up Architectural Floors */
.floors-building { display: flex; flex-direction: column-reverse; gap: 8px; margin-block: 16px; }
.floor-btn {
  display: grid; grid-template-columns: 8px 1fr auto; gap: 14px; align-items: center; text-align: start;
  padding: 14px 16px; border-radius: var(--r-md); border: 1.5px solid var(--line);
  background: var(--surface-2); color: var(--ink); cursor: pointer; min-block-size: 62px;
}
.floor-btn .floor-bar { align-self: stretch; border-radius: 4px; background: var(--fc); }
.floor-btn[aria-pressed="true"] { background: color-mix(in oklab, var(--fc) 11%, var(--surface)); border-color: var(--fc); box-shadow: inset 0 -2.5px 0 var(--fc); }
.floor-detail { padding: 20px; border-radius: var(--r-md); background: var(--surface-2); border: 1.5px solid var(--line-2); }

/* Cold-Open Mirror Traps */
.mirror-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin-block-start: 16px; }
.trap-quiz-card { display: flex; flex-direction: column; justify-content: space-between; padding: 18px; border-radius: var(--r-md); background: var(--surface-2); border: 1.5px solid var(--line); gap: 12px; }
.quiz-choices { display: grid; gap: 8px; }
.quiz-opt { text-align: start; padding: 10px 12px; min-block-size: var(--target-size); border-radius: var(--r-sm); border: 1.5px solid var(--line-2); background: var(--surface); font-size: 14.5px; font-weight: 600; cursor: pointer; }
.quiz-opt:hover { border-color: var(--accent); }
.quiz-reveal { padding: 12px; border-radius: var(--r-sm); background: var(--surface); border: 1.5px solid var(--line-2); font-size: 14.5px; }

/* 6-Beat Single-Column Lesson Spine */
.lesson-sheet { background: var(--surface); border: 1.5px solid var(--line); border-radius: var(--r-lg); padding: 26px 28px; }
.lesson-beat { padding-block: 18px; border-block-start: 1px solid var(--line); }
.lesson-beat:first-child { padding-block-start: 0; border-block-start: 0; }
.lesson-prose { font-size: 16.5px; line-height: 1.64; color: var(--ink); }
.hist-callout {
  padding: 16px 18px; border-radius: var(--r-md);
  background: var(--bg-hist); border: 1.5px solid var(--border-hist); font-size: 15px;
}
.act-rail { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; margin-block-end: 14px; }
.act-pill {
  text-align: start; padding: 10px 12px; min-block-size: 48px; border-radius: var(--r-sm);
  border: 1.5px solid var(--line); background: var(--surface); cursor: pointer;
}
.act-pill[aria-pressed="true"] { border-color: var(--ac); background: color-mix(in oklab, var(--ac) 10%, var(--surface)); }
.stop-scrubber { display: flex; flex-wrap: wrap; gap: 6px; margin-block-end: 16px; }
.stop-dot {
  min-inline-size: 44px; min-block-size: 44px; border-radius: var(--r-sm);
  border: 1.5px solid var(--line); background: var(--surface); color: var(--ink-2);
  font-family: var(--mono); font-size: 12.5px; font-weight: 700; cursor: pointer; position: relative;
}
.stop-dot.is-done { border-color: var(--c-act6); color: var(--c-act6); }
.stop-dot[aria-current="step"] { background: var(--sc); color: var(--btn-ink); border-color: var(--sc); }

/* Repeating 7-Slot Spec-Board */
.field-board { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; margin-block: 12px; }
.board-slot { padding: 12px 14px; border-radius: var(--r-sm); background: var(--surface-2); border: 1.5px solid var(--line); font-size: 15px; }
.board-slot.is-upgraded { background: color-mix(in oklab, var(--bc) 11%, var(--surface)); border-color: var(--bc); }

/* Inline Glossary Trigger + Native Popover */
.gloss-term {
  display: inline; padding: 0; margin: 0; border: 0; background: transparent;
  color: var(--ink); font: inherit; cursor: help;
  border-block-end: 1.5px dotted var(--accent);
}
.gloss-term:hover { color: var(--accent); }
.gloss-popover {
  margin: 0; max-inline-size: min(360px, calc(100vw - 24px)); padding: 16px 18px;
  border-radius: var(--r-md); border: 2px solid var(--line-2); background: var(--surface);
  color: var(--ink); box-shadow: 0 18px 44px rgba(0,0,0,0.28); font-size: 15px;
}

/* Reading Pills & Filter Rows */
.reading-row, .filter-row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.reading-row { margin-block-start: 10px; }
.filter-row { margin-block-end: 16px; }
.reading-pill {
  display: inline-flex; align-items: center; gap: 8px; padding: 8px 12px; min-block-size: 44px;
  border-radius: var(--r-sm); border: 1.5px solid var(--line-2); background: var(--surface-2);
  text-decoration: none; font-size: 14px; font-weight: 700;
}
.reading-pill:hover { border-color: var(--accent); }
.reading-badge { font-family: var(--mono); font-size: 12px; padding: 2px 6px; border-radius: 6px; background: var(--surface); border: 1px solid var(--line); color: var(--ink-2); }

/* Dissector & Symbol Table */
.eq-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; padding: 14px; border-radius: var(--r-md); background: var(--surface-2); border: 1.5px solid var(--line); overflow-x: auto; }
.eq-chunk {
  padding: 8px 12px; min-block-size: var(--target-size); border-radius: var(--r-sm);
  border: 1.5px solid color-mix(in oklab, var(--tc) 45%, var(--line));
  background: color-mix(in oklab, var(--tc) 8%, var(--surface)); color: var(--ink); cursor: pointer; font-size: 1rem;
}
.eq-chunk[aria-pressed="true"] { background: color-mix(in oklab, var(--tc) 18%, var(--surface)); border-color: var(--tc); box-shadow: inset 0 -3px 0 var(--tc); }
.eq-inspector { margin-block: 14px; padding: 18px; border-radius: var(--r-md); background: var(--surface-2); border: 2px solid var(--tc, var(--accent)); font-size: 15px; }
.sym-row-active { background: color-mix(in oklab, var(--accent) 13%, var(--surface)) !important; }

/* Rigor / Derivation & Track A Playbook Accordion Drawers (modern-web-guidance accordion) */
.grad-drawer, .playbook-drawer { margin-block: 14px; border-radius: var(--r-md); border: 1.5px solid color-mix(in oklab, var(--c-act5) 40%, var(--line)); background: color-mix(in oklab, var(--c-act5) 6%, var(--surface)); padding: 12px 16px; }
.playbook-drawer { margin-block: 10px 0; border-color: color-mix(in oklab, var(--c-act2) 45%, var(--line)); background: color-mix(in oklab, var(--c-act2) 6%, var(--surface)); }
.grad-drawer summary, .playbook-drawer summary {
  list-style: none; cursor: pointer; font-weight: 800; font-size: 14.5px; color: var(--c-act5);
  min-block-size: 38px; display: flex; align-items: center; gap: 8px;
}
.playbook-drawer summary { color: var(--c-act2); }
.grad-drawer summary::-webkit-details-marker, .playbook-drawer summary::-webkit-details-marker { display: none; }
.playbook-drawer summary::before {
  content: "▸"; display: inline-block; font-size: 14px; line-height: 1; flex-shrink: 0;
}
.playbook-drawer[open] > summary::before { rotate: 90deg; }
.playbook-drawer::details-content {
  interpolate-size: allow-keywords; overflow: clip; contain: layout;
}
.playbook-drawer:not([open])::details-content { block-size: 0; }
@media (prefers-reduced-motion: no-preference) {
  .playbook-drawer summary::before { transition: rotate 0.2s ease; }
  .playbook-drawer::details-content {
    transition: block-size 0.25s ease-in-out, content-visibility 0.25s ease-in-out;
    transition-behavior: allow-discrete;
  }
}

/* Responsive @container Tables with Sticky Headers (modern-web-guidance responsive-table) */
.table-wrapper { overflow: auto; max-inline-size: 100%; container-type: inline-size; border: 1.5px solid var(--line); border-radius: var(--r-md); background: var(--surface); }
.data-table { inline-size: 100%; border-collapse: separate; border-spacing: 0; font-size: 15px; }
.data-table caption { text-align: start; padding: 12px 14px; font-weight: 800; background: var(--surface-2); border-block-end: 1px solid var(--line); }
.data-table thead { position: sticky; inset-block-start: 0; z-index: 2; }
.data-table thead th { background: var(--surface-2); font-family: var(--mono); font-size: 12px; color: var(--ink-2); padding: 10px 12px; text-align: start; border-block-end: 1px solid var(--line); }
.data-table tbody th { position: sticky; inset-inline-start: 0; z-index: 1; background: var(--surface); padding: 10px 12px; text-align: start; border-block-end: 1px solid var(--line); vertical-align: top; }
.data-table tbody td { padding: 10px 12px; text-align: start; border-block-end: 1px solid var(--line); vertical-align: top; }
@container (width < 660px) {
  .data-table, .data-table thead, .data-table tbody, .data-table tr, .data-table th, .data-table td { display: block; }
  .data-table thead { display: none; }
  .data-table tr { margin: 10px; border: 1px solid var(--line-2); border-radius: var(--r-sm); overflow: hidden; }
  .data-table tbody th { position: static; background: var(--surface-2); }
  .data-table td[data-lbl]::before { content: attr(data-lbl) ": "; font-weight: 700; color: var(--ink-2); }
}

/* Simulators, Book Cards, Opportunity Cards & Dialogs */
.sim-grid { display: grid; grid-template-columns: 350px 1fr; gap: 20px; align-items: start; }
.sim-controls, .sim-stage { padding: 18px; border-radius: var(--r-md); background: var(--surface-2); border: 1.5px solid var(--line); }
.sim-controls { display: grid; gap: 13px; }
.sim-controls label { display: grid; gap: 4px; font-size: 14.5px; font-weight: 700; }
.sim-controls input[type="range"] { inline-size: 100%; min-block-size: 32px; }
.kpi-strip { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin-block-end: 14px; }
.kpi-box { padding: 10px 12px; border-radius: var(--r-sm); background: var(--surface); border: 1px solid var(--line); font-size: 14px; }
.kpi-val { display: block; font-family: var(--mono); font-size: 17px; font-weight: 700; color: var(--accent); }

.cards-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
.cards-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
.threads-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; }
.thread-btn { text-align: start; padding: 12px 14px; min-block-size: 44px; border-radius: var(--r-md); border: 1.5px solid var(--line); background: var(--surface-2); font-size: 14.5px; font-weight: 700; cursor: pointer; }
.thread-btn[aria-pressed="true"] { border-color: var(--accent); background: color-mix(in oklab, var(--accent) 12%, var(--surface)); }

.meter-track { height: 7px; border-radius: 999px; background: var(--surface-3); overflow: hidden; margin-block-start: 4px; }
.meter-fill { height: 100%; border-radius: 999px; }

dialog {
  max-inline-size: min(740px, 94vw); inline-size: 100%; border: 2px solid var(--line-2);
  border-radius: var(--r-lg); background: var(--surface); color: var(--ink); padding: 24px;
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
}
dialog::backdrop { background: rgba(6, 9, 20, 0.62); backdrop-filter: blur(3px); }

.search-input {
  inline-size: 100%; padding: 10px 14px; min-block-size: 44px; border-radius: var(--r-sm);
  border: 1.5px solid var(--ctrl-border); background: var(--surface-2); color: var(--ink); font-size: 15px;
}
.search-hit {
  display: flex; justify-content: space-between; align-items: center; gap: 10px; inline-size: 100%;
  text-align: start; padding: 10px 12px; min-block-size: 44px; border-radius: var(--r-sm);
  border: 1px solid var(--line); background: var(--surface); cursor: pointer; margin-block-end: 6px; font-size: 14.5px;
}
.search-hit:hover, .search-hit[aria-selected="true"] { border-color: var(--accent); background: var(--surface-2); }

/* Mobile Bottom Nav & Responsive Breakpoints */
.mob-bar { display: none; }
@media (max-width: 1180px) {
  .site-nav { display: none; }
  .mob-bar {
    display: grid; grid-template-columns: repeat(7, 1fr); position: fixed; inset: auto 0 0 0; z-index: 120;
    background: var(--surface); border-block-start: 1.5px solid var(--line-2);
    padding: 4px 4px calc(4px + env(safe-area-inset-bottom, 0px));
  }
  .mob-btn { min-block-size: 46px; padding-inline: 2px; border: 0; background: transparent; color: var(--ink-2); font-size: 12px; font-weight: 700; cursor: pointer; border-radius: var(--r-sm); }
  .mob-btn[aria-current="page"] { color: var(--accent); background: var(--surface-2); box-shadow: inset 0 -2.5px 0 var(--accent); }
}
@media (max-width: 980px) {
  .hero-grid, .door-grid, .mirror-grid, .threads-grid, .sim-grid, .field-board, .cards-2, .cards-3, .act-rail, .kpi-strip { grid-template-columns: 1fr; }
  .lesson-sheet { padding: 18px 16px; }
}
@media (max-width: 768px) {
  .hide-sm { display: none !important; }
  .stop-scrubber { flex-wrap: nowrap; overflow-x: auto; scroll-snap-type: inline proximity; padding-block-end: 6px; }
  .stop-dot { flex: none; scroll-snap-align: center; }
}
@media (max-width: 640px) {
  .hide-xs { display: none !important; }
  .book-search-row { grid-template-columns: 1fr; }
  .head-wrap { padding: 4px 10px; gap: 4px; }
  .brand { font-size: 15.5px; gap: 6px; }
  .head-tools { gap: 4px; }
  .head-tools .tool-pill { padding: 5px 8px; font-size: 12px; }
  .filter-row .tool-pill, .sec-card .tool-pill, .lesson-sheet .tool-pill { white-space: normal; text-align: start; max-inline-size: 100%; }
  #pathwaySelect { inline-size: 100%; max-inline-size: 100%; }
  .wrap { padding: 16px 12px; }
  .sec-card { padding: 16px 14px; }
  .gloss-term { padding-block: 8px; margin-block: -8px; }
  .gloss-popover { position: fixed; inset: auto 10px 68px 10px !important; max-inline-size: none; inline-size: auto; }
}

@media (forced-colors: active) {
  #scrollProgress { background: Highlight; }
  .nav-link[aria-current="page"], .mob-btn[aria-current="page"], .stop-dot[aria-current="step"] { outline: 2px solid Highlight; outline-offset: -2px; }
}
@media (prefers-reduced-motion: reduce) {
  ::view-transition-group(root) { animation: none !important; }
  *, *::before, *::after { animation: none !important; transition-duration: 0.01ms !important; scroll-behavior: auto !important; }
}
@media print {
  .site-head, .mob-bar, #scrollProgress, .no-print { display: none !important; }
  body { background: #ffffff !important; background-image: none !important; color: #000000 !important; padding: 0 !important; }
  .sec-card, .lesson-sheet { box-shadow: none !important; border-color: #bbb !important; break-inside: avoid; }
}
"""
