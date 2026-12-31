"""The prepared table against the full answer (step 4): error and time, one saved game a sport. Reads saved games in place, writes table.json."""
import json
import random
import statistics
import sys
import time
from pathlib import Path

from prediction_market_bot.decision_trees.game_board import clock
from prediction_market_bot.decision_trees.game_path import inplay as IP
from prediction_market_bot.quant import inplay_nfl as NFL

HERE = Path(__file__).parent
IP._keep = lambda *a: None          # the saved games belong to another copy: read only
N = 20000


def pct(v, q):
    v = sorted(v)
    return v[min(int(q * len(v)), len(v) - 1)]


def timed(f, states, batch=200):
    """Microseconds a call: median and slow tenth over batches, the worse of two passes reported by the caller running it twice."""
    got = []
    for i in range(0, len(states), batch):
        part = states[i:i + batch]
        t = time.perf_counter()
        for s in part:
            f(s)
        got.append((time.perf_counter() - t) / len(part) * 1e6)
    return round(statistics.median(got), 2), round(pct(got, 0.9), 2)


def score(full, table, states):
    err, off = [], 0
    for s in states:
        a, b = full(s), table(s)
        if a is None:
            continue
        if b is None:
            off += 1
        else:
            err.append(abs(a - b) * 100)
    return {"states": len(states), "off_grid": off, "err_c_p50": round(pct(err, .5), 4), "err_c_p90": round(pct(err, .9), 4),
            "err_c_p99": round(pct(err, .99), 4), "err_c_max": round(max(err), 3)}


def run(sport, root):
    rng = random.Random(190)
    for path in sorted((root / sport).glob("*.npz")):
        key = f"{sport}:{path.stem}"
        got = IP.start_of(key, root)
        if "start" in got:
            break
    if sport == "nfl":
        M = got["start"]
        t0 = time.perf_counter()
        table = clock.nfl_table(M, IP.NFL_SIGMA2_PM)
        made = time.perf_counter() - t0
        states = [(rng.randint(-28, 28), rng.uniform(0, 3600), rng.choice(("home", "away", "")), rng.randint(1, 99), rng.randint(1, 4))
                  for _ in range(N)]
        late = [(rng.randint(-8, 8), rng.uniform(0, 120), *s[2:]) for s, _ in zip(states, range(4000))]

        def full(s):
            return NFL.p_home_win(s[0], s[1], M, IP.NFL_SIGMA2_PM, s[2], s[3], s[4])

        def read(s):
            return table.get("moneyline", clock.nfl_x(*s), s[1])
        market = "moneyline"
    else:
        lh, la = got["start"]
        lines, strengths = (5.5, 6.5), ("EV", "PP_H", "PP_A")
        strengths = tuple(s for s in strengths if s in IP.NI.STATES) or ("EV",)
        t0 = time.perf_counter()
        table = clock.nhl_table(lh, la, lines, strengths)
        made = time.perf_counter() - t0
        states = [(rng.choice(lines), rng.randint(0, 5), rng.randint(0, 5), rng.choice(strengths), rng.uniform(0, 60)) for _ in range(N)]
        late = [(*s[:4], rng.uniform(0, 2)) for s in states[:4000]]

        def full(s):
            return IP.nhl_total_over(lh, la, {"minutes_left_reg": s[4], "strength": s[3], "score_h": s[1], "score_a": s[2],
                                              "period_type": "REG"}, s[0])

        def read(s):
            return table.get(s[:4], s[4])
        market = "game_total"
    cells = sum(len(g) * len(g[0]) for g in table.grids.values())
    return {"game": key, "market": market, "made_s": round(made, 3), "cells": cells, "all": score(full, read, states),
            "last_two_minutes": score(full, read, late),
            "full_us_p50_p90": [timed(full, states[:4000]), timed(full, states[:4000])],
            "table_us_p50_p90": [timed(read, states[:4000]), timed(read, states[:4000])]}


if __name__ == "__main__":
    root = Path(sys.argv[1])
    out = {s: run(s, root) for s in ("nfl", "nhl")}
    (HERE / "table.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
