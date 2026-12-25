#!/usr/bin/env python3
"""Read-only: can this machine read the league's injury report right now, and which days does it hold? Writes nothing.

Prints one JSON line: cached files by day (last 10 days) and, for today's published slots, the outcome of one plain GET each (at most 5),
through the same address and the same fetch the bot uses. A refusal is reported, never worked around (DOCTRINE 8).
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src")]


def probe(now: datetime, cache: Path, fetch) -> dict:
    from prediction_market_bot.c1_signal_ingestion import nba_injury_reports as IR
    d = IR.et_date(now)
    base = IR.et_midnight_utc(d)
    days = Counter(p.name.split("_")[1] for p in cache.glob("inj_*.json")) if cache.is_dir() else {}
    out = []
    for h, ap in IR.SLOTS:
        hh, mm = IR.slot_key(h, ap).split(":")
        t = base + timedelta(hours=int(hh), minutes=int(mm))
        if t > now:
            continue
        r = {"slot_et": f"{d} {hh}:{mm}", "minutes_ago": round((now - t).total_seconds() / 60)}
        try:
            b = fetch(IR.url_for(str(d), h, ap))
            r.update(bytes=len(b), pdf=b[:4] == b"%PDF")
            r["players"] = len(IR.parse_pdf_bytes(b)) if r["pdf"] else 0
        except Exception as e:  # noqa: BLE001 - the error is the answer
            r["error"] = f"{type(e).__name__}: {e}"[:200]
        out.append(r)
    return {"event": "NBA_INJURY_FEED_PROBE", "now": now.isoformat(), "cached_last_days": dict(sorted(days.items())[-10:]), "today": out}


if __name__ == "__main__":
    from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import _http_get
    print(json.dumps(probe(datetime.now(timezone.utc), ROOT / "data" / "raw" / "nba_injury", _http_get)))
