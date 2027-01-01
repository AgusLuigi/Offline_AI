# Offline-safe online market quote & CSV series downloader for Trading Cockpit (`GOAL-08/09`).
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any


def fetch_or_cache_market_quotes(symbols: list[str], workspace_root: Path) -> dict[str, Any]:
    # Downloads latest daily OHLCV CSV rows from Stooq/public endpoints with explicit 10s timeout & local cache.
    cache_p = workspace_root / "data" / "trading_quotes_cache.json"
    cache_p.parent.mkdir(parents=True, exist_ok=True)
    existing: dict[str, Any] = {}
    if cache_p.is_file():
        try:
            existing = json.loads(cache_p.read_text(encoding="utf-8"))
        except Exception:
            existing = {}

    fetched: dict[str, Any] = {}
    for sym in symbols[:10]:
        clean_s = sym.strip().lower()
        url = f"https://stooq.com/q/l/?s={urllib.parse.quote(clean_s)}&f=sd2t2ohlcv&h&e=csv"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "OfflineAI-TradingCockpit/1.0"})
            with urllib.request.urlopen(req, timeout=10.0) as resp:
                lines = resp.read().decode("utf-8", errors="replace").strip().splitlines()
            if len(lines) >= 2:
                hdr = lines[0].split(",")
                vals = lines[1].split(",")
                row = dict(zip(hdr, vals))
                if row.get("Close") and row.get("Close") != "N/D":
                    fetched[sym.upper()] = row
        except Exception:
            continue

    merged = {**(existing.get("quotes") or {}), **fetched}
    out = {
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "online_fetched_count": len(fetched),
        "quotes": merged,
    }
    cache_p.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    return out
