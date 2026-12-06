# -*- coding: utf-8 -*-
"""SQLite Paper Shadow Book for Track A Forward Validation (Zero Capital at Risk Before 30d Live Proof)."""
from __future__ import annotations

import hashlib
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from track_a_engine.core.http_bitemporal import BitemporalHttpClient
from track_a_engine.scanners.tax_loss_and_spinoffs import fetch_yahoo_daily_bars

DEFAULT_SHADOW_DB = Path(__file__).resolve().parents[3] / "data" / "track_a_shadow_book.sqlite"


class PaperShadowDesk:
    """Stores forward paper-trading positions and marks equity/ETF legs to market."""

    def __init__(self, db_path: Path = DEFAULT_SHADOW_DB):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS paper_positions (
                    trade_id TEXT PRIMARY KEY,
                    opened_date TEXT NOT NULL,
                    opened_iso TEXT NOT NULL,
                    strategy TEXT NOT NULL,
                    instrument TEXT NOT NULL,
                    hedge_leg TEXT NOT NULL,
                    side TEXT NOT NULL,
                    notional_usd REAL NOT NULL,
                    entry_price REAL NOT NULL,
                    hedge_entry_price REAL NOT NULL,
                    hedge_beta REAL NOT NULL,
                    expected_edge REAL NOT NULL,
                    edge_unit TEXT NOT NULL,
                    status TEXT NOT NULL,
                    last_mark_price REAL NOT NULL,
                    last_hedge_price REAL NOT NULL,
                    unrealized_pnl_usd REAL NOT NULL,
                    notes TEXT NOT NULL
                )
                """
            )

    @staticmethod
    def _make_id(date_str: str, strategy: str, instrument: str, side: str) -> str:
        raw = f"{date_str}|{strategy}|{instrument}|{side}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]

    def record_from_scan(self, full_scan: Dict[str, Any]) -> int:
        """Idempotently record actionable signals from a full Track A scan into the SQLite shadow book."""
        now_dt = datetime.now(timezone.utc)
        today = now_dt.strftime("%Y-%m-%d")
        now_iso = now_dt.isoformat()
        inserted = 0

        rows_to_insert = []

        # 1) Prediction-Market Actionable Dutch Books & Digital RV
        pred = full_scan.get("prediction_parity") or {}
        for db in pred.get("actionable_dutch_books") or []:
            inst = f"{db['venue']}:{db['event_id']}"
            tid = self._make_id(today, "track_a_06_dutch_book", inst, db["arb_type"])
            notional = min(2_500.0, float(db.get("min_bucket_liquidity_usd") or 0.0) * 0.20)
            if notional <= 0:
                continue
            rows_to_insert.append(
                (
                    tid, today, now_iso, "track_a_06_dutch_book", inst, "SELF_HEDGED_PARTITION",
                    db["arb_type"], round(notional, 2), float(db["gross_cost_per_payout"]), 1.0, 0.0,
                    float(db["annualized_net_apr_pct"]), "apr_pct", "OPEN",
                    float(db["gross_cost_per_payout"]), 1.0, 0.0, str(db["title"])[:120],
                )
            )
        for rv in pred.get("crypto_digital_rv_matches") or []:
            if rv.get("recommended_side") in ("BUY_PRED_YES", "BUY_PRED_NO") and float(rv.get("suggested_usd") or 0) >= 50:
                inst = f"{rv['venue']}:{rv['coin']}>{int(rv['strike_usd'])}"
                tid = self._make_id(today, "track_a_06_digital_rv", inst, rv["recommended_side"])
                entry_px = float(rv["pred_yes_ask"]) if rv["recommended_side"] == "BUY_PRED_YES" else (1.0 - float(rv["pred_yes_bid"]))
                rows_to_insert.append(
                    (
                        tid, today, now_iso, "track_a_06_digital_rv", inst, f"DERIBIT_{rv['deribit_bracket_expiries']}",
                        rv["recommended_side"], float(rv["suggested_usd"]), round(entry_px, 4), 1.0, 0.0,
                        float(rv["net_edge_bps"]), "bps", "OPEN",
                        round(entry_px, 4), 1.0, 0.0, str(rv["market_title"])[:120],
                    )
                )

        # 2) DeFi Delta-Hedged AMM + Hyperliquid Short-Perp Vaults (Top 3)
        amm = full_scan.get("defi_amm_carry") or {}
        for v in (amm.get("actionable_vaults") or [])[:3]:
            if float(v.get("suggested_vault_usd") or 0) < 100:
                continue
            inst = f"{v['chain']}:{v['project']}:{v['symbol']}({v['fee_tier_meta']})"
            tid = self._make_id(today, "track_a_01_amm_carry", inst, "LP_PLUS_SHORT_PERP")
            rows_to_insert.append(
                (
                    tid, today, now_iso, "track_a_01_amm_carry", inst, f"HL_SHORT_{v['hl_coin']}",
                    "LP_PLUS_SHORT_PERP", float(v["suggested_vault_usd"]), 1.0, 1.0, 0.36,
                    float(v["net_neutral_apr_pct"]), "apr_pct", "OPEN",
                    1.0, 1.0, 0.0,
                    f"30dFee={v['sustained_30d_fee_apr_pct']}%, HLFund={v['hl_funding_apr_pct']}%, 30dVol={v['realized_vol_30d_pct']}%",
                )
            )

        # 3) Dec 2026 Tax-Loss Harvesting Basket (Only enter OPEN on/after Dec 26; otherwise STAGED_DEC27)
        tlh = ((full_scan.get("tax_loss_and_spinoffs") or {}).get("live_dec2026_tlh_basket")) or {}
        iwm_px = float((tlh.get("iwm_hedge") or {}).get("latest_price") or 0.0)
        tlh_status = "OPEN" if tlh.get("entry_window_open_today") else "STAGED_DEC27"
        for c in tlh.get("candidates") or []:
            if float(c.get("target_dec27_usd") or 0) < 100 or iwm_px <= 0:
                continue
            sym = str(c["symbol"])
            tid = self._make_id(str(c["last_date"]), "track_a_03_dec_tlh", sym, "LONG_STOCK_SHORT_IWM")
            rows_to_insert.append(
                (
                    tid, str(c["last_date"]), now_iso, "track_a_03_dec_tlh", sym, "IWM",
                    "LONG_STOCK_SHORT_IWM", float(c["target_dec27_usd"]), float(c["raw_price"]), iwm_px,
                    float(c["iwm_beta"]), float(c["expected_net_rebound_bps"]), "bps", tlh_status,
                    float(c["raw_price"]), iwm_px, 0.0,
                    f"YTD={c['ytd_return_pct']}%, DecEx={c['dec_mtd_vs_iwm_pct']:+.1f}%, {c['entry_gate_status']}",
                )
            )

        # 4) Customer-Supplier Lead-Lag Signals
        sc = full_scan.get("supply_chain_leadlag") or {}
        for s in sc.get("actionable_signals") or []:
            if float(s.get("suggested_notional_usd") or 0) < 100:
                continue
            sym = str(s["supplier"])
            etf = str(s["sector_etf"])
            tid = self._make_id(str(s["as_of_date"]), "track_a_05_leadlag", sym, str(s["direction"]))
            rows_to_insert.append(
                (
                    tid, str(s["as_of_date"]), now_iso, "track_a_05_leadlag", sym, etf,
                    str(s["direction"]), float(s["suggested_notional_usd"]), float(s["supplier_price"]), 1.0,
                    1.0, float(s["expected_net_10d_bps"]), "bps", "OPEN",
                    float(s["supplier_price"]), 1.0, 0.0,
                    f"Cust={s['customer']} (Z={s['cust_z_score']}), SupZ={s['sup_z_score']}",
                )
            )

        with sqlite3.connect(self.db_path) as conn:
            for row in rows_to_insert:
                cur = conn.execute(
                    """
                    INSERT OR IGNORE INTO paper_positions (
                        trade_id, opened_date, opened_iso, strategy, instrument, hedge_leg,
                        side, notional_usd, entry_price, hedge_entry_price, hedge_beta,
                        expected_edge, edge_unit, status, last_mark_price, last_hedge_price,
                        unrealized_pnl_usd, notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    row,
                )
                if cur.rowcount > 0:
                    inserted += 1
        return inserted

    def mark_equities_to_market(self, client: BitemporalHttpClient) -> int:
        """Update unrealized P&L on open equity/ETF-hedged paper trades."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            open_rows = conn.execute(
                "SELECT * FROM paper_positions WHERE status = 'OPEN' AND strategy IN ('track_a_03_dec_tlh', 'track_a_05_leadlag')"
            ).fetchall()

        if not open_rows:
            return 0

        updated = 0
        px_cache: Dict[str, float] = {}
        for r in open_rows:
            for ticker in (r["instrument"], r["hedge_leg"]):
                if ticker not in px_cache and ticker.isalpha() and len(ticker) <= 5:
                    ser = fetch_yahoo_daily_bars(client, ticker, range_str="6mo", ttl_seconds=300)
                    if ser is not None:
                        px_cache[ticker] = float(ser.raw_close[-1])

        with sqlite3.connect(self.db_path) as conn:
            for r in open_rows:
                sym = r["instrument"]
                h_sym = r["hedge_leg"]
                if sym not in px_cache:
                    continue
                cur_px = px_cache[sym]
                r_stock = (cur_px / float(r["entry_price"])) - 1.0
                r_hedge = 0.0
                cur_h_px = float(r["last_hedge_price"])
                if h_sym in px_cache and float(r["hedge_entry_price"]) > 1.01:
                    cur_h_px = px_cache[h_sym]
                    r_hedge = (cur_h_px / float(r["hedge_entry_price"])) - 1.0

                sign = -1.0 if "SHORT_SUPPLIER" in str(r["side"]) else 1.0
                net_ret = sign * (r_stock - float(r["hedge_beta"]) * r_hedge)
                pnl = float(r["notional_usd"]) * net_ret
                conn.execute(
                    "UPDATE paper_positions SET last_mark_price = ?, last_hedge_price = ?, unrealized_pnl_usd = ? WHERE trade_id = ?",
                    (round(cur_px, 2), round(cur_h_px, 2), round(pnl, 2), r["trade_id"]),
                )
                updated += 1
        return updated

    def list_positions(self) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("SELECT * FROM paper_positions ORDER BY opened_iso DESC, strategy ASC").fetchall()
            return [dict(r) for r in rows]
