"""Pilot for 186.2: does the last game say who is out tonight? Usage: python nhl_out.py <folder of NHL API json files from muse_nhl_184/build_rows_api.py>"""
import collections
import glob
import json
import sys

C = sys.argv[1].rstrip("/") + "/"
sched, A = {}, collections.Counter()
for f in glob.glob(C + "club-schedule-season_*_20262027.json"):
    d = json.load(open(f))
    sched[f.split("season_")[1][:3]] = sorted((x["gameDate"], x["id"]) for x in d["games"] if x["gameType"] == 2 and x["gameState"] in ("OFF", "FINAL") and x["gameDate"] < "2026-12-29")
for f in glob.glob(C + "player_*_game-log_20262027_2.json"):
    log = json.load(open(f)).get("gameLog", [])
    if len(log) < 10 or "shotsAgainst" in log[0] or len({x["teamAbbrev"] for x in log}) != 1:
        continue
    on, g = {x["gameId"] for x in log}, sched.get(log[0]["teamAbbrev"], [])
    p = [x[1] in on for x in g]
    p = p[p.index(True):]
    for i in range(5, len(p)):
        A[("in" if p[i - 1] else "out1" if p[i - 2] else "out2+", p[i])] += 1
for k in ("in", "out1", "out2+"):
    n = A[(k, True)] + A[(k, False)]
    print(k, n, "plays tonight", round(A[(k, True)] / n, 3))
