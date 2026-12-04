#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deterministic static builder for Systema Mercatuum: compiles index.html, favicon.svg, .nojekyll & 14 standalone plates/*.svg."""
from pathlib import Path
from src.data_overview import SITE_META, ACTS, BOARD_LANES, FIVE_FLOORS, MIRROR_TRAPS, SPEC_COMPARISON_ROWS, SIX_THREADS
from src.data_units import STOPS
from src.data_dissector import MASTER_DISSECTORS
from src.data_glossary import GLOSSARY
from src.data_tree_and_how import TREE_NODES, GRAPH_PATHWAYS, MYTHS_AND_TRAPS, EMPIRICAL_LEDGER
from src.data_books import BOOK_CATEGORIES, BOOKS_CANON, BOOK_WHITE_SPACES
from src.data_opportunities import OPP_TRACKS, OPPORTUNITIES, TRACK_A_MATRIX
from src.svg_plates import build_plates
from src.template_app import render_app

ROOT = Path(__file__).resolve().parent

FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="14" fill="#090c15"/>
  <polygon points="28,11 11,51 45,51" fill="#121726" stroke="#eff3fc" stroke-width="2.5"/>
  <line x1="35" y1="22" x2="55" y2="14" stroke="#38bdf8" stroke-width="3" stroke-linecap="round"/>
  <line x1="37" y1="30" x2="55" y2="28" stroke="#2dd4bf" stroke-width="3" stroke-linecap="round"/>
  <line x1="39" y1="38" x2="55" y2="41" stroke="#fbbf24" stroke-width="3" stroke-linecap="round"/>
  <line x1="41" y1="45" x2="55" y2="52" stroke="#c084fc" stroke-width="3" stroke-linecap="round"/>
</svg>
"""


def main():
    plates_inline = build_plates(standalone=False)
    plates_print = build_plates(standalone=True)

    out_plates = ROOT / "plates"
    out_plates.mkdir(parents=True, exist_ok=True)
    for old_svg in out_plates.glob("*.svg"):
        old_svg.unlink()
    for p in plates_print:
        (out_plates / f'{p["slug"]}.svg').write_text(p["svg"], encoding="utf-8")

    html_doc = render_app(
        SITE_META, ACTS, BOARD_LANES, FIVE_FLOORS, MIRROR_TRAPS, SPEC_COMPARISON_ROWS,
        SIX_THREADS, STOPS, MASTER_DISSECTORS, GLOSSARY, TREE_NODES, GRAPH_PATHWAYS,
        MYTHS_AND_TRAPS, EMPIRICAL_LEDGER, BOOKS_CANON, BOOK_CATEGORIES, BOOK_WHITE_SPACES,
        OPPORTUNITIES, OPP_TRACKS, TRACK_A_MATRIX, plates_inline,
    )
    (ROOT / "index.html").write_text(html_doc, encoding="utf-8")
    (ROOT / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    print(
        f"Built {ROOT / 'index.html'} ({len(html_doc):,} bytes), favicon.svg, .nojekyll, "
        f"and {len(plates_print)} adaptive SVG plates in plates/."
    )


if __name__ == "__main__":
    main()
