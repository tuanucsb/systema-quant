# -*- coding: utf-8 -*-
"""Bitemporal HTTP Client using stdlib urllib + Native OS Keychain TLS (`truststore`), Rate-Limiting & SQLite PIT Cache."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

import truststore

# Inject native OS trust store (macOS Keychain / Windows / Linux system certs) — zero CERT_NONE!
truststore.inject_into_ssl()

DEFAULT_CACHE_DB = Path(__file__).resolve().parents[3] / "data" / "bitemporal_cache.sqlite"
SEC_USER_AGENT = "SystemaMercatuumQuant/0.1 (research@tuanucsb.github.io)"
STD_USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"


class BitemporalHttpClient:
    """Fetches public market APIs and logs every payload with both effective_ts and assertion_ts."""

    def __init__(self, db_path: Path = DEFAULT_CACHE_DB, ttl_seconds: int = 300):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.ttl_seconds = ttl_seconds
        self._last_host_call: Dict[str, float] = {}
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS api_snapshots (
                    cache_key TEXT NOT NULL,
                    url TEXT NOT NULL,
                    effective_ts REAL NOT NULL,
                    assertion_ts REAL NOT NULL,
                    assertion_iso TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                )
                """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_cache_key_ts ON api_snapshots(cache_key, assertion_ts)")

    @staticmethod
    def _make_key(method: str, url: str, body: Optional[Dict[str, Any]]) -> str:
        raw = f"{method.upper()}|{url}|{json.dumps(body, sort_keys=True) if body else ''}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:32]

    def _throttle(self, url: str, min_gap: float = 0.14) -> None:
        host = urllib.parse.urlparse(url).netloc
        now = time.monotonic()
        prev = self._last_host_call.get(host, 0.0)
        wait = min_gap - (now - prev)
        if wait > 0:
            time.sleep(wait)
        self._last_host_call[host] = time.monotonic()

    def request_json(
        self,
        url: str,
        method: str = "GET",
        json_body: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        ttl_override: Optional[int] = None,
        effective_ts: Optional[float] = None,
        as_of_assertion_ts: Optional[float] = None,
    ) -> Any:
        """Fetch JSON with bitemporal caching. If as_of_assertion_ts is set, returns strict PIT snapshot <= tau."""
        if params:
            qs = urllib.parse.urlencode(params, doseq=True)
            sep = "&" if "?" in url else "?"
            full_url = f"{url}{sep}{qs}"
        else:
            full_url = url

        key = self._make_key(method, full_url, json_body)
        now_ts = time.time()
        ttl = self.ttl_seconds if ttl_override is None else ttl_override

        with sqlite3.connect(self.db_path) as conn:
            if as_of_assertion_ts is not None:
                row = conn.execute(
                    "SELECT payload_json FROM api_snapshots WHERE cache_key = ? AND assertion_ts <= ? ORDER BY assertion_ts DESC LIMIT 1",
                    (key, as_of_assertion_ts),
                ).fetchone()
                if row:
                    return json.loads(row[0])

            if ttl > 0:
                row = conn.execute(
                    "SELECT payload_json, assertion_ts FROM api_snapshots WHERE cache_key = ? ORDER BY assertion_ts DESC LIMIT 1",
                    (key,),
                ).fetchone()
                if row and (now_ts - float(row[1])) <= ttl:
                    return json.loads(row[0])

        self._throttle(full_url)
        host = urllib.parse.urlparse(full_url).netloc.lower()
        ua = SEC_USER_AGENT if host.endswith("sec.gov") else STD_USER_AGENT
        headers = {"User-Agent": ua, "Accept": "application/json"}
        data_bytes = None
        if json_body is not None:
            headers["Content-Type"] = "application/json"
            data_bytes = json.dumps(json_body).encode("utf-8")

        req = urllib.request.Request(full_url, data=data_bytes, headers=headers, method=method.upper())
        raw_text = ""
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    raw_text = resp.read().decode("utf-8")
                    data = json.loads(raw_text)
                break
            except urllib.error.HTTPError as exc:
                if exc.code == 429 and attempt < 3:
                    time.sleep(1.8 * (2 ** attempt))
                    continue
                raise

        assert_ts = time.time()
        eff_ts = effective_ts if effective_ts is not None else assert_ts
        assert_iso = datetime.fromtimestamp(assert_ts, tz=timezone.utc).isoformat()

        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO api_snapshots (cache_key, url, effective_ts, assertion_ts, assertion_iso, payload_json) VALUES (?, ?, ?, ?, ?, ?)",
                (key, full_url, eff_ts, assert_ts, assert_iso, raw_text),
            )
        return data

    def close(self) -> None:
        pass
