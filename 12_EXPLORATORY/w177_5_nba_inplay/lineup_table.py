"""W177.5 step 2: how lineups run, 2022-23 to 2024-25. Writes lineup_table.json.

rho = slope of (on the floor x seconds later - usual share) on (on the floor now - usual share), through the origin.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from _fence import safe_out  # noqa: E402
from common import N, STEP, Usual, season_games  # noqa: E402

XS = [30, 90, 180, 300, 480, 720, 1080, 1440, 2160]
STATE = (9, 20)                       # |margin|: <=8, 9-19, 20+
OFF_SECS = [360, 600, 900, 1200]


def state(m) -> int:
    return int(np.searchsorted(STATE, abs(m), side="right"))


def main():
    num, den = defaultdict(float), defaultdict(float)          # rho
    foul = defaultdict(lambda: [0.0, 0.0])                      # key -> [actual, expected]
    gone = defaultdict(lambda: [0.0, 0.0, 0, 0])                # k -> [actual, expected, returned, n]
    ctl = defaultdict(lambda: [0.0, 0.0])
    change = defaultdict(list)
    starters_on = defaultdict(lambda: [0.0, 0])
    games = 0
    for season in (2023, 2024, 2025):
        usual = Usual()
        for meta, h, a in season_games(season):
            games += 1
            for tg in (h, a):
                sh = usual.shares(tg)
                usual.add(tg)
                if sh is None:
                    continue
                pids, on = tg["pids"], tg["on"].astype(float)
                keep = np.array([p not in tg["out"] for p in pids])
                s = np.array([sh.get(p, 0.0) for p in pids])
                fouls, margin = tg["fouls"], tg["margin"]
                seen = np.maximum.accumulate(on, axis=1) > 0
                top = np.argsort(-s * keep)[:5]
                for k in range(N):
                    st, per = state(margin[k]), k * STEP // 720 + 1
                    starters_on[(per, st)][0] += on[top, k].sum()
                    starters_on[(per, st)][1] += 1
                    if k % 2:
                        continue
                    # minutes until the five changes, within the game
                    j = k + 1
                    while j < N and (on[:, j] == on[:, k]).all():
                        j += 1
                    change[(per, st)].append((j - k) * STEP)
                points = [("live", k, k) for k in range(1, N, 2)] + [("break", b, b - 1) for b in (24, 48, 72)]
                for kind, at, src in points:
                    per = src * STEP // 720 + 1
                    st = state(margin[min(at, N - 1)])
                    m = keep & (seen[:, src] | ((s > 0) & (at * STEP < 720)))
                    z = (on[:, src] - s)[m]
                    for x in XS:
                        j = at + x // STEP - (0 if kind == "break" else 0)
                        if j >= N:
                            break
                        y = (on[:, j] - s)[m]
                        key = (kind, per, st, x)
                        num[key] += float(y @ z)
                        den[key] += float(z @ z)
                # foul trouble and absence, players who usually play at least half the game
                big = np.flatnonzero((s >= 0.5) & keep)
                off_run = np.zeros(len(pids), int)
                done5 = set()
                for k in range(N):
                    off_run = np.where(on[:, k] > 0, 0, off_run + STEP)
                    left = N - k - 1
                    if left < 2:
                        continue
                    st = state(margin[k])
                    cell = (k * STEP // 360, st)
                    for i in big:
                        if not seen[i, k]:
                            continue
                        act, exp = on[i, k + 1:].sum(), s[i] * left
                        if fouls[i, k] >= 5 and i not in done5 and fouls[i, k] < 6:
                            done5.add(i)
                            foul[cell][0] += act
                            foul[cell][1] += exp
                        if k % 4 == 0 and fouls[i, k] < 5:
                            ctl[cell][0] += act
                            ctl[cell][1] += exp
                        if off_run[i] in OFF_SECS and fouls[i, k] < 6:
                            g = gone[(off_run[i], k * STEP // 720 + 1)]
                            g[0] += act
                            g[1] += exp
                            g[2] += int(act > 0)
                            g[3] += 1
        print(season, "games so far", games, flush=True)

    rho = {f"{kind}|{per}|{st}|{x}": round(num[(kind, per, st, x)] / den[(kind, per, st, x)], 4)
           for (kind, per, st, x) in sorted(num) if den[(kind, per, st, x)] > 500}
    a5 = sum(v[0] for v in foul.values())
    e5 = sum(v[1] for v in foul.values())
    matched = sum(v[1] * (ctl[c][0] / ctl[c][1]) for c, v in foul.items() if ctl[c][1])
    foul5 = a5 / matched
    base = sum(v[0] for v in ctl.values()) / sum(v[1] for v in ctl.values())
    absence = {f"{k}|{p}": dict(factor=round(min(1.0, v[0] / v[1] / base), 4), returned=round(v[2] / v[3], 4), n=v[3])
               for (k, p), v in sorted(gone.items()) if v[3] >= 100}
    table = dict(
        fit="NBA 2022-23..2024-25 regulation, 30 s samples", games=games, xs=XS, state_edges=STATE,
        rho=rho, foul5_factor=round(float(min(1.0, foul5)), 4), foul5_cells=len(foul), absence=absence,
        secs_to_change={f"{p}|{s}": float(np.median(v)) for (p, s), v in sorted(change.items())},
        usual_starters_on={f"{p}|{s}": round(v[0] / v[1], 3) for (p, s), v in sorted(starters_on.items())})
    safe_out(HERE / "lineup_table.json").write_text(json.dumps(table, indent=1))
    print(json.dumps({k: table[k] for k in ("games", "foul5_factor", "absence", "secs_to_change", "usual_starters_on")}, indent=1))
    for k, v in rho.items():
        kind, per, st, x = k.split("|")
        if st in "02" and x in ("90", "300", "720"):
            print(k, v)


if __name__ == "__main__":
    main()
