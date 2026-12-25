#!/usr/bin/env python3
"""W168.2: join settlement onto the board challenger ledger (every row the engines priced, bet or not).

``--run``: for every logged row without a settled copy, ask Kalshi for the market's result (``pregame_shadow.kalshi_results``, the ticker-keyed source the
shadow settle steps use) and APPEND a settled copy (every logged field unchanged plus ``challenger.SETTLEMENT_FIELDS``) to ``settled/`` beside the ledger.
The logged ledger is opened read-only. Idempotent on (ticker, ts, row_source). A market with no yes/no result yet (open, void, unreachable, over the call
cap) gets no copy and is retried on the next run: an outcome is never guessed.

W175.1: a player row settles on the market's settlement VALUE (``outcome`` = what a YES paid, 0..1; source ``kalshi_settlement_value``), so a player who
did not play settles at the fair price Kalshi paid instead of never settling (``classify`` answers only yes / no, and is unchanged for every other row).

``--counts`` (default): logged / settled / unsettled / sealed per sport and family, and per player stat and band. No outcome is read into the output.

SEALS: H-POOLED-1 (12_EXPLORATORY/exec_backfill/sealed.py) covers NFL / NBA / NHL spread and puck line games starting at or after its date: their result
is never requested and never attached here (period spreads too, on the safe side). A combo with one such leg is sealed. Orders nothing, Kelly 0.
"""
from __future__ import annotations

import argparse
import json
import math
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
from prediction_market_bot.c5_execution import market_type_registry as REG  # noqa: E402
from prediction_market_bot.pregame_shadow import kalshi_results as K  # noqa: E402
from prediction_market_bot.quant.variance import games_needed  # noqa: E402

SOURCE = "kalshi_result"
VALUE_SOURCE = "kalshi_settlement_value"
VALUES_CACHE = K.DEFAULT_CACHE.with_name("kalshi_settled_values.jsonl")   # its own file: the shared result cache keeps no settlement value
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


def is_player(row: dict) -> bool:
    return row.get("row_source") != C.COMBO_SOURCE and (row.get("leg") or {}).get("kind") == "player"


def paid_value(market: dict) -> float | None:
    """What a YES of a settled market paid (0..1), else None (open, unreachable, over the cap, or no value published)."""
    if not market or market.get("status") not in K.SETTLED_STATUSES:
        return None
    try:
        v = float(market.get("settlement_value_dollars"))
    except (TypeError, ValueError):
        return None
    return v if 0.0 <= v <= 1.0 else None


class ValueCache(K.ResultCache):
    """``ResultCache`` that also keeps ``settlement_value_dollars`` of a terminal market, in ``VALUES_CACHE``."""

    def __init__(self, path: Path | None = None, **kw) -> None:
        super().__init__(path or VALUES_CACHE, **kw)
        if self.path.exists():
            with self.path.open() as fh:  # ledger-read-ok: the value cache, one short line per market, streamed
                for line in fh:
                    try:
                        d = json.loads(line)
                    except ValueError:
                        continue
                    if d.get("ticker") in self._mem and d.get("settlement_value_dollars") is not None:
                        self._mem[d["ticker"]]["settlement_value_dollars"] = d["settlement_value_dollars"]

    def get(self, ticker: str) -> dict:
        m = super().get(ticker)
        v = m.get("settlement_value_dollars")
        if v is not None and ticker in self._mem and "settlement_value_dollars" not in self._mem[ticker]:
            self._mem[ticker]["settlement_value_dollars"] = v
            with self.path.open("a") as fh:
                fh.write(json.dumps({"ticker": ticker, **self._mem[ticker]}, sort_keys=True) + "\n")
        return m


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
        y, source = K.classify(market), SOURCE
        if is_player(row):
            v = paid_value(market)
            if v is not None:
                y, source = (int(v) if v in (0.0, 1.0) else v), VALUE_SOURCE
        elif y is not None:
            y = int(y)
        if y is None:
            n["unsettled"] += 1
            continue
        stamped = market.get("settlement_ts")
        append({**row, "outcome": int(y) if y in (0, 1) else y, "settled_at": stamped or now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "settled_at_basis": "settlement_ts" if stamped else "written_at", "settlement_source": source})
        done.add(k)
        n["newly_settled"] += 1
    return {**{k: n[k] for k in ("newly_settled", "already_settled", "unsettled", "not_started", "sealed")},
            "api_calls": cache.calls, "call_cap_hits": cache.capped}


def counts(ledger: Path) -> dict:
    """{sport|family: logged, settled, unsettled, sealed}; settled + unsettled + sealed = logged. Reads keys only from the settled file."""
    done = {key_of(r) for r in rows_of(settled_path(ledger))}
    fam: dict = {}
    props: dict = {}
    for row in rows_of(ledger):
        c = fam.setdefault("|".join(family_of(row)), Counter())
        c["logged"] += 1
        state = "sealed" if is_sealed(row) else ("settled" if key_of(row) in done else "unsettled")
        c[state] += 1
        if is_player(row):
            pc = props.setdefault("|".join((row.get("sport") or "?", str((row.get("leg") or {}).get("stat")), row.get("band") or "no_band")), Counter())
            pc["logged"] += 1
            pc[state] += 1
    keys = ("logged", "settled", "unsettled", "sealed")
    return {"families": {f: {k: c[k] for k in keys} for f, c in sorted(fam.items())},
            "player_stat_band": {f: {k: c[k] for k in keys} for f, c in sorted(props.items())},
            "total": {k: sum(c[k] for c in fam.values()) for k in keys}}


# W180.6: the per-cell count. Games needed uses the W141.1 convention (sd 0.5 ceiling, 3c, one-sided 5%, 80% power) on this ledger's own
# rows per game, ICC 0.5 (an assumption, not measured). It is computed from quotes and row counts only; no result and no score is read.
NEED_SD, NEED_EFFECT, NEED_ICC = 0.5, 0.03, 0.5


def fact_leaves(block) -> tuple:
    """(filled, total) over the leaves of a ``context`` / ``game_facts`` block. None, "unknown..." and error blocks are not filled."""
    if not isinstance(block, dict) or "error" in block:
        return 0, 1
    if "filters" in block and "note" in block:
        block = block["filters"]
        if not block:
            return 0, 1
    ok = n = 0
    for k, v in block.items():
        if k == "why":
            continue
        if isinstance(v, dict) and "value" not in v:
            a, b = fact_leaves(v)
        else:
            x = v.get("value") if isinstance(v, dict) else v
            a, b = int(x is not None and x != "" and not str(x).startswith("unknown")), 1
        ok, n = ok + a, n + b
    return ok, n


def cell_counts(ledger: Path, registered=()) -> dict:
    """{market_type|band: rows, games, settled, facts filled, games needed}. A registered cell with no row is listed with 0."""
    done = {key_of(r) for r in rows_of(settled_path(ledger))}
    cells: dict = {f"{m}|{b}": {"rows": 0, "games": set(), "settled": 0, "sealed": 0, "facts": Counter()} for m, b in registered}
    for row in rows_of(ledger):
        c = cells.setdefault(f"{row.get('market_type')}|{row.get('band') or 'no_band'}",
                             {"rows": 0, "games": set(), "settled": 0, "sealed": 0, "facts": Counter()})
        c["rows"] += 1
        c["games"].add(row.get("game_key"))
        if is_sealed(row):
            c["sealed"] += 1
        elif key_of(row) in done:
            c["settled"] += 1
        for name, block in (("game", row.get("game_facts")), ("player", row.get("context"))):
            if name == "game" or is_player(row):
                ok, n = fact_leaves(block)
                c["facts"][name + "_ok"] += ok
                c["facts"][name + "_n"] += n
    out = {}
    for key, c in sorted(cells.items()):
        games, f = len(c["games"]), c["facts"]
        need = games_needed(NEED_SD, c["rows"] / games, NEED_ICC, NEED_EFFECT) if games else None
        out[key] = {"rows": c["rows"], "games": games, "settled": c["settled"], "sealed": c["sealed"],
                    "game_facts_filled": round(f["game_ok"] / f["game_n"], 3) if f["game_n"] else None,
                    "player_facts_filled": round(f["player_ok"] / f["player_n"], 3) if f["player_n"] else None,
                    "games_needed_before_a_score": math.ceil(need) if need else None}
    return {"cells": out, "assumed": {"sd": NEED_SD, "effect": NEED_EFFECT, "icc": NEED_ICC}}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", default=str(ROOT / C.LEDGER))
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--run", action="store_true", help="append settled copies (network: Kalshi public market results)")
    g.add_argument("--counts", action="store_true", help="counts only (default)")
    g.add_argument("--cells", action="store_true", help="per cell: rows, games, settled, facts filled, games needed (no score)")
    ap.add_argument("--max-calls", type=int, default=3000)
    a = ap.parse_args(argv)
    ledger = Path(a.ledger)
    if not ledger.exists() and not io_jsonl.has_segments(ledger):
        print(json.dumps({"error": "ledger_missing", "ledger": str(ledger)}))
        return 0
    if a.cells:
        reg = sorted((m.name, b.value) for m, b in REG.W180_6_BOARD_CELLS)
        res, event = cell_counts(ledger, reg), "BOARD_LEDGER_SETTLE_CELLS"
    elif a.run:
        res, event = run(ledger, ValueCache(max_calls=a.max_calls)), "BOARD_LEDGER_SETTLE"
    else:
        res, event = counts(ledger), "BOARD_LEDGER_SETTLE_COUNTS"
    print(json.dumps({"event": event, "ledger": str(ledger), **res}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
