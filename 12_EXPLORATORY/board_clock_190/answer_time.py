"""Part 4: how long the tree takes to answer, on 189.1's saved nights and saved games. Two passes. No result is read, nothing is written but stdout.

  PYTHONPATH=src python3.11 -B answer_time.py <189.1 path_lines_189 dir> > answer_time.json

"first" is a game's first row in a process (its saved game is loaded); "row" is every later one (line answered, then every string opened)."""
import json
import os
import socket
import sys
import time
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path


def _no_fetch(*a, **k):
    raise OSError("no network in a timing run")


socket.socket.connect = _no_fetch

from prediction_market_bot.decision_trees import game_board as B  # noqa: E402
from prediction_market_bot.decision_trees import game_path as GP  # noqa: E402
from prediction_market_bot.decision_trees import line_answers as LA  # noqa: E402

SRC = Path(sys.argv[1])


def pct(v):
    v = sorted(v)
    return {"n": len(v), "p50_ms": round(v[len(v) // 2], 3), "p90_ms": round(v[min(len(v) - 1, int(len(v) * 0.9))], 3)} if v else {"n": 0}


def night(sport):
    games = defaultdict(list)
    for line in (SRC / f"night_{sport}.jsonl").read_text().splitlines():  # ledger-read-ok: one saved night
        r = json.loads(line)
        market, band = r["cell"].split("|")
        as_of = r.get("price_as_of")
        ts = None if not as_of else (datetime.fromisoformat(as_of.replace("Z", "+00:00")) + timedelta(hours=1)).isoformat()
        games[r["ticker"].split("-")[1]].append({"sport": sport.upper(), "market_type": market.upper(), "band": band, "market_ticker": r["ticker"],
                                                  "event_ticker": r["ticker"].rsplit("-", 1)[0], "yes_bid": r["bid"], "yes_ask": r["ask"], "ts_utc": ts})
    return games


def one_pass(sport, games):
    first, row, answered = defaultdict(list), defaultdict(list), 0
    for rows in games.values():
        LA._GAMES.clear()
        for i, r in enumerate(rows):
            ctx = {"draws_root": SRC / "_raw" / "draws", "prev_mid": (r["yes_bid"] + r["yes_ask"]) / 2, "ledger_path": "/nonexistent"}
            t0 = time.perf_counter()
            d = GP.decide(r, ctx, env={"PM_GAME_PATH": "lines"}).get("game_decision")
            B.build([(r, d)], {}, env={"PM_GAME_BOARD": "arms"})
            ms = (time.perf_counter() - t0) * 1000
            (first if i == 0 else row)[r["market_type"].lower().split("_", 1)[1]].append(ms)
            answered += bool(d and d.get("our_p") is not None)
    return {"answered": answered, "rows": sum(map(len, games.values())),
            "first_row": pct([x for v in first.values() for x in v]), "row": pct([x for v in row.values() for x in v]),
            "row_by_kind": {k: pct(v) for k, v in sorted(row.items())}}


def main():
    os.environ.pop("PM_ONE_MACHINE", None)
    out = {"load_1m": round(os.getloadavg()[0], 1), "cpus": os.cpu_count()}
    for sport in ("nba", "nfl", "nhl"):
        games = night(sport)
        one_pass(sport, games)                       # warm-up: imports
        out[sport] = [one_pass(sport, games), one_pass(sport, games)]
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
