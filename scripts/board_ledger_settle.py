#!/usr/bin/env python3
"""W168.2: join settlement onto the board challenger ledger (every row the engines priced, bet or not).

``--run``: for every logged row without a settled copy, ask Kalshi for the market's result (``pregame_shadow.kalshi_results``, the ticker-keyed source the
shadow settle steps use) and APPEND a settled copy (every logged field unchanged plus ``challenger.SETTLEMENT_FIELDS``) to ``settled/`` beside the ledger.
The logged ledger is opened read-only. Idempotent on (ticker, ts, row_source). A market with no yes/no result yet (open, void, unreachable, over the call
cap) gets no copy and is retried on the next run: an outcome is never guessed.

``--counts`` (default): logged / settled / unsettled / sealed per sport and family. No outcome is read into the output.

SEALS: H-POOLED-1 (12_EXPLORATORY/exec_backfill/sealed.py) covers NFL / NBA / NHL spread and puck line games starting at or after its date: their result
is never requested and never attached here (period spreads too, on the safe side). A combo with one such leg is sealed. Orders nothing, Kelly 0.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.append(str(ROOT / "12_EXPLORATORY" / "exec_backfill"))

import sealed  # noqa: E402
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.board_draws import challenger as C  # noqa: E402
from prediction_market_bot.pregame_shadow import kalshi_results as K  # noqa: E402

SOURCE = "kalshi_result"
_SPREAD = re.compile(r"^KX(NFL|NBA|NHL)(?:[1-4][HQP]|2H)?SPREAD-(\d{2}[A-Z]{3}\d{2})")
_POOLED = next(s for s in sealed.SEALS if s[0] == "H-POOLED-1")
_SEAL_FROM = _POOLED[3]


def settled_path(ledger: Path) -> Path:
    return Path(ledger).parent / "settled" / Path(ledger).name


def parse_utc(x) -> datetime | None:
    try:
        d = datetime.fromisoformat(str(x).replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def tip_of(row: dict) -> datetime | None:
    """The game start the producer stamped on the draws this row was priced from (earliest one on a combo); None when no draws carried it."""
    d = row.get("draws") or {}
    stamps = [v for v in d.values() if isinstance(v, dict) and "inputs_stamp" in v] if row.get("row_source") == C.COMBO_SOURCE else [d]
    tips = [t for t in (parse_utc((v.get("inputs_stamp") or {}).get("tip_utc")) for v in stamps) if t]
    return min(tips) if tips else None


def ticker_sealed(ticker: str, tip: datetime | None) -> bool:
    """True when this market's result is inside H-POOLED-1. Without a tip the ticker's local date decides, one day early (an evening game is next day UTC)."""
    m = _SPREAD.match(str(ticker))
    if not m:
        return False
    if tip is not None:
        return tip >= _SEAL_FROM
    try:
        day = datetime.strptime(m.group(2), "%y%b%d").replace(tzinfo=timezone.utc)
    except ValueError:
        return True
    return (_SEAL_FROM - day).total_seconds() <= 86400


def is_sealed(row: dict) -> bool:
    tip = tip_of(row)
    if row.get("row_source") == C.COMBO_SOURCE:
        return any(ticker_sealed(l.get("ticker", ""), None) for l in row.get("legs") or [])   # the combo's tip is its earliest leg's, not this leg's
    return ticker_sealed(row.get("ticker", ""), tip)


def key_of(row: dict) -> tuple:
    return (row.get("ticker"), row.get("ts"), row.get("row_source") or "shadow")


def family_of(row: dict) -> tuple:
    if row.get("row_source") == C.COMBO_SOURCE:
        return (row.get("sport") or "?", "combo")
    return (row.get("sport") or "?", row.get("family") or str(row.get("ticker", "")).split("-")[0])


def rows_of(path: Path):
    """Priced ledger rows of one file (error rows and torn lines carry no price and are skipped)."""
    if not Path(path).exists():
        return
    for line in io_jsonl.iter_ledger_lines(path):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if not r.get("error") and r.get("ticker") and r.get("ts"):
            yield r


def run(ledger: Path, cache: "K.ResultCache", now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    out = settled_path(ledger)
    done = {key_of(r) for r in rows_of(out)}
    append = C.append_jsonl(out)
    n: Counter = Counter()
    for row in rows_of(ledger):
        k = key_of(row)
        if k in done:
            n["already_settled"] += 1
            continue
        if is_sealed(row):
            n["sealed"] += 1
            continue
        tip = tip_of(row)
        if tip is not None and tip > now:
            n["not_started"] += 1
            continue
        market = cache.get(row["ticker"])
        y = K.classify(market)
        if y is None:
            n["unsettled"] += 1
            continue
        stamped = market.get("settlement_ts")
        append({**row, "outcome": int(y), "settled_at": stamped or now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "settled_at_basis": "settlement_ts" if stamped else "written_at", "settlement_source": SOURCE})
        done.add(k)
        n["newly_settled"] += 1
    return {**{k: n[k] for k in ("newly_settled", "already_settled", "unsettled", "not_started", "sealed")},
            "api_calls": cache.calls, "call_cap_hits": cache.capped}


def counts(ledger: Path) -> dict:
    """{sport|family: logged, settled, unsettled, sealed}; settled + unsettled + sealed = logged. Reads keys only from the settled file."""
    done = {key_of(r) for r in rows_of(settled_path(ledger))}
    fam: dict = {}
    for row in rows_of(ledger):
        c = fam.setdefault("|".join(family_of(row)), Counter())
        c["logged"] += 1
        c["sealed" if is_sealed(row) else ("settled" if key_of(row) in done else "unsettled")] += 1
    keys = ("logged", "settled", "unsettled", "sealed")
    return {"families": {f: {k: c[k] for k in keys} for f, c in sorted(fam.items())},
            "total": {k: sum(c[k] for c in fam.values()) for k in keys}}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", default=str(ROOT / C.LEDGER))
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--run", action="store_true", help="append settled copies (network: Kalshi public market results)")
    g.add_argument("--counts", action="store_true", help="counts only (default)")
    ap.add_argument("--max-calls", type=int, default=3000)
    a = ap.parse_args(argv)
    ledger = Path(a.ledger)
    if not ledger.exists() and not io_jsonl.has_segments(ledger):
        print(json.dumps({"error": "ledger_missing", "ledger": str(ledger)}))
        return 0
    res = run(ledger, K.ResultCache(max_calls=a.max_calls)) if a.run else counts(ledger)
    print(json.dumps({"event": "BOARD_LEDGER_SETTLE" if a.run else "BOARD_LEDGER_SETTLE_COUNTS", "ledger": str(ledger), **res}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
