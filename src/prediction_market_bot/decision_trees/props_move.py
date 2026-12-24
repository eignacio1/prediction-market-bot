"""SW-12 (GG-2175): the last-move input of the frozen NBA props map, from the props runner's own ledgers.

EXP-NBAPROPS-001 defines move as this row's YES mid minus the same ticker's mid at the latest snapshot 6 to 18 hours earlier (none =
"na"; ``12_EXPLORATORY/nba_props_splits/score_props.py``). The live rows used the previous-row lookup of the game cells, which reads
another folder, so every prop row was "na" and 7 of the 14 kept leaves could never fire. Read-only; never raises."""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

MIN_AGE, MAX_AGE = timedelta(hours=6), timedelta(hours=18)
TAIL_LINES = 4000      # about 165 rows an hour per market type: 24 hours of one ledger
BANDS = ("T1", "T2", "T3")
# writers that label rows by engine, not by sport
ENGINE_LABELS = {"NBAENG": "NBA", "NBAMIN": "NBA"}
_CACHE: dict = {}


def sport_of(label) -> str:
    s = str(label or "").upper()
    return ENGINE_LABELS.get(s, s)


def _ts(v) -> datetime:
    t = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def _quotes(ledger_dir: Path, label: str, market_type: str, now: datetime) -> dict:
    """{ticker: (ts, mid)}: the latest quote per ticker in [now - 18h, now - 6h] across the three band ledgers."""
    from prediction_market_bot.io_jsonl import ledger_tail_lines
    out: dict = {}
    for band in BANDS:
        try:
            lines = ledger_tail_lines(ledger_dir / f"{label}_{market_type}_{band}.jsonl", TAIL_LINES)
        except OSError:
            continue
        for line in lines:
            try:
                r = json.loads(line)
                t, tk, mid = _ts(r["ts_utc"]), r["market_ticker"], float(r["mid"])
            except (ValueError, KeyError, TypeError):
                continue
            if MIN_AGE <= now - t <= MAX_AGE and (tk not in out or t > out[tk][0]):
                out[tk] = (t, mid)
    return out


def prev_mid(row: dict, ledger_dir) -> Optional[float]:
    try:
        now = _ts(row["ts_utc"])
        key = (str(ledger_dir), str(row["sport"]), str(row["market_type"]), now)
        if key not in _CACHE:
            if len(_CACHE) > 16:
                _CACHE.clear()
            _CACHE[key] = _quotes(Path(ledger_dir), key[1], key[2], now)
        hit = _CACHE[key].get(row["market_ticker"])
        return hit[1] if hit else None
    except Exception:  # noqa: BLE001 - a missing move is "na", never a lost row
        return None
