"""TRUTH: one story a sport counted straight from the npz with numpy, no route code: chance, five strings, overlap, cost.
    python by_hand.py <path_lines_189 folder>"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pages as P  # noqa: E402

root = Path(sys.argv[1])
GAMES = {"nba": "26DEC28CLEBOS", "nfl": "27JAN03DETCHI", "nhl": "26DEC28TBCAR"}
CLOSE = {"nba": 5, "nfl": 3, "nhl": 1}


def fee(p):
    return 0.07 * p * (1 - p)  # Kalshi's taker rate on game lines, as quant/money.py has it


for sport, game in GAMES.items():
    z = np.load(root / "_raw/draws" / sport / f"{game}.npz")
    h, a = z["home"].astype(float), z["away"].astype(float)
    m, tot = h - a, h + a
    story = np.abs(m) <= CLOSE[sport]
    home, away = game[-3:], game[-6:-3]
    if sport == "nhl":
        home, away = "CAR", "TB"
    if sport == "nfl":
        q = {r["ticker"]: (r["bid"], r["ask"]) for r in map(json.loads, (root / "night_nfl.jsonl").read_text().splitlines())}
    else:
        q = {r["ticker"]: (r.get("yes_bid"), r.get("yes_ask")) for r in json.loads((root / "_raw/quotes" / f"{sport}_1228.json").read_text())}
    print(f"\n{sport} {game}: close at the end (within {CLOSE[sport]}) = {int(story.sum())}/{len(m)} = {story.mean():.4f}")
    # five strings: both moneylines, the home side minus its first spread, the middle total over, and under it
    mine = sorted(t for t in q if t.split("-")[1] == game)
    ml = [t for t in mine if "GAME-" in t][:2]
    spread = sorted((t for t in mine if "SPREAD-" in t), key=lambda t: abs(float(q[t][1]) - .5))[0]
    totals = [t for t in mine if t.split("-")[0].endswith("TOTAL") and "TEAM" not in t.split("-")[0]]
    team_total = not totals  # the saved football night lists no game total: a team total instead
    total = sorted(totals or [t for t in mine if "TEAMTOTAL-" in t], key=lambda t: abs(float(q[t][1]) - .5))[0]
    picks = []
    for t in ml:
        side = m if t.endswith(home) else -m
        picks.append((t, "YES", side >= 1, float(q[t][1]), float(q[t][0])))
    tail = spread.split("-")[-1]
    team = tail.rstrip("0123456789")
    n = float(tail[len(team):])
    wins = (m if team == home else -m) > (n - .5)
    picks.append((spread, "NO", ~wins, 1 - float(q[spread][0]), 1 - float(q[spread][1])))
    tail = total.split("-")[-1]
    team = tail.rstrip("0123456789")
    n = float(tail[len(team):])
    if team_total:
        tot_or_team = h if team == home else a
    else:
        tot_or_team = tot
    picks.append((total, "YES", tot_or_team > n - .5, float(q[total][1]), float(q[total][0])))
    picks.append((total, "NO", tot_or_team < n - .5, 1 - float(q[total][0]), 1 - float(q[total][1])))
    for t, s, w, ask, bid in picks:
        cost = ask + fee(ask)
        print(f"  {t} {s}: wins {w.mean():.3f}, in story {w[story].mean():.3f}, outside {w[~story].mean():.3f}, "
              f"cost {ask:.2f}+{fee(ask):.3f}={cost:.3f}, toll {(cost - (ask + bid) / 2) / cost:+.3f}")
    w = np.array([p[2] for p in picks], dtype=float)
    print("  overlap (phi):", " ".join(f"{i + 1}{j + 1}={np.corrcoef(w[i], w[j])[0, 1]:+.2f}" for i in range(5) for j in range(i + 1, 5)))
    # the route code on the same rows must say the same
    g, given = P.rows(sport, root)
    plan = P.R.plan(P.B.build(given, {"sport": sport.upper(), "draws": g}, P.ENV)["strings"], g)
    assert abs(P.R.stories(g, home, away)["close at the end"]["chance"] - story.mean()) < 1e-9
    for t, s, won, ask, bid in picks:
        b = next(b for b in plan["bets"] if b["key"] == (t, s, "take"))
        assert abs(b["win"] - won.mean()) < 1e-9 and abs(b["wins"][P.R.stories(g, home, away)["close at the end"]["mask"]].mean() - won[story].mean()) < 1e-9
        assert abs(b["cost"] - (ask + fee(ask))) < 1e-4, (t, s, b["cost"], ask + fee(ask))
    print("  route code agrees: story chance, each string's win, inside-story share and cost")
