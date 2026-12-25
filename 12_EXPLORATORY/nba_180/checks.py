"""W180.1 step 2's check: ten real mid-season trades and ten long absences, read off the walk. Run after walk.py."""
from __future__ import annotations

import collections
import pickle
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
W = pickle.load(open(HERE / "cache" / "minutes.pkl", "rb"))
by_team = collections.defaultdict(list)            # (season, team) -> [(date, game, minutes)]
mine = collections.defaultdict(list)               # (season, name) -> [(date, team, minutes)]
for s, date, gid, team, mins in W["played"]:
    by_team[(s, team)].append((date, gid, mins))
    for n, m in mins.items():
        mine[(s, n)].append((date, team, m))


def p_of(gid, team, name):
    r = W["who"].get((gid, team, 60), {}).get("players", {}).get(name)
    return "not listed" if r is None else f"p {r['p']:.2f}, {r['exp_min']:.0f} min ({r['status']})"


trades = []
for (s, n), rows in mine.items():
    if s < 2023:
        continue
    teams = [t for _d, t, _m in rows]
    moves = [i for i in range(1, len(teams)) if teams[i] != teams[i - 1]]
    if len(moves) == 1 and moves[0] >= 15 and len(teams) - moves[0] >= 10:
        i = moves[0]
        trades.append((-sum(m for _d, _t, m in rows) / len(rows), s, n, rows[i - 1], rows[i]))
trades.sort()
lines = ["## Ten trades (biggest minutes first, one per season and name)", "",
         "| season | player | move | old team's next game | new team's 1st game | new team's 2nd game |", "|---|---|---|---|---|---|"]
for _k, s, n, (d0, old, _m0), (d1, new, _m1) in trades[:10]:
    nxt = next(((d, g) for d, g, _x in by_team[(s, old)] if d > d0), None)
    newg = [(d, g) for d, g, _x in by_team[(s, new)] if d >= d1][:2]
    lines.append(f"| {s} | {n} | {old} to {new}, debut {d1} | {nxt[0]}: {p_of(nxt[1], old, n)} | "
                 f"{p_of(newg[0][1], new, n)} | {p_of(newg[1][1], new, n) if len(newg) > 1 else '-'} |")

absences = []
for (s, team), games in by_team.items():
    if s < 2023:
        continue
    names = {n for _d, _g, m in games for n in m}
    for n in names:
        played = [i for i, (_d, _g, m) in enumerate(games) if n in m]
        avg = sum(games[i][2][n] for i in played) / len(played)
        if avg < 28 or len(played) < 20:
            continue
        for a, b in zip(played, played[1:]):
            if b - a > 15 and {t for d, t, _m in mine[(s, n)]} == {team}:
                absences.append((-(b - a - 1), s, team, n, a, b))
absences.sort()
lines += ["", "## Ten long absences (longest first, 28+ minute players)", "",
          "| season | player | missed | 1st game missed | 6th game missed | last game missed | return |", "|---|---|---|---|---|---|---|"]
for k, s, team, n, a, b in absences[:10]:
    g = by_team[(s, team)]
    lines.append(f"| {s} | {n} ({team}) | {-k} | {p_of(g[a + 1][1], team, n)} | {p_of(g[a + 6][1], team, n)} | "
                 f"{p_of(g[b - 1][1], team, n)} | {p_of(g[b][1], team, n)} |")

# every long absence, not only the ten: what share of missed games got zero
tot = zero = 0
for k, s, team, n, a, b in absences:
    for i in range(a + 1, b):
        r = W["who"].get((by_team[(s, team)][i][1], team, 60), {}).get("players", {}).get(n)
        tot += 1
        zero += r is None or r["p"] < 0.1
lines += ["", f"All {len(absences)} long absences: {zero} of {tot} missed games had the player at play probability under 0.1."]
safe_out(HERE / "MINUTES_CHECKS.md").write_text("# Tonight's minutes: the two checks (report 60 minutes before tip)\n\n" + "\n".join(lines) + "\n")
print("\n".join(lines))
