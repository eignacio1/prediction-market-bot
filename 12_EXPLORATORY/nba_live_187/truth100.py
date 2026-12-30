#!/usr/bin/env python3
"""W187.1 TRUTH: 100 of 182.1's saved 2025-26 quotes (seed 187) re-checked against the listing's own floor_strike and result
(Kalshi's public historical market record) and against the player box read straight from the store. usage: truth100.py STORE"""
import gzip, json, sys, time, urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
API = "https://api.elections.kalshi.com/trade-api/v2/historical/markets/"
COL = {"points": "points", "rebounds": "rebounds_total", "assists": "assists", "threes": "three_pointers_made"}
d = json.loads(gzip.open(HERE.parent / "nba_props_tree_182/quotes.json.gz", "rt").read())
q = pd.DataFrame(d["rows"], columns=d["columns"])
q = q[q.played & q.over.notna() & q.mid60.notna()].sample(100, random_state=187)
box = pd.read_parquet(Path(sys.argv[1]) / "player_box/player_box_2026.parquet")
box["gk"] = box.game_id.astype(str).str.lstrip("0")
line = {(r.gk, r.person_id): r for r in box.itertuples()}
bad = []
for r in q.itertuples():
    time.sleep(0.25)
    m = json.load(urllib.request.urlopen(urllib.request.Request(API + r.ticker, headers={"User-Agent": "pm-research"}), timeout=60))["market"]
    got = int(getattr(line[(r.game.lstrip("0"), r.player)], COL[r.stat]))
    floor, yes = float(m["floor_strike"]), m["result"] == "yes"
    if not (floor == float(r.strike) and got == int(r.actual) and yes == (got > floor) and int(r.over) == int(got > floor)):
        bad.append((r.ticker, floor, float(r.strike), got, int(r.actual), m["result"]))
print(f"checked {len(q)}: {len(q) - len(bad)} agree on line, box score and settlement; {len(bad)} do not", *bad, sep="\n")
