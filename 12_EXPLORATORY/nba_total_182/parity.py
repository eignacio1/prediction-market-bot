"""Ten games of 2025-26: the live module (``total_v2.total``, fed the current-season table's own columns) against the same
definition computed by the research scripts. Writes PARITY.json. Usage: parity.py <NBA_EVENTS>"""
import json
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

import model as M
from data import load, rd, safe_out
from export import build, coefficients, names
from lineup import Effects, deltas
from minutes import N_ROT, oracle, players
from prediction_market_bot.nba_engine import total_v2 as V
from serving_def import Frozen
from walk import level, run, totals

SEASON = 2026


def main(root, marks):
    g = load(root)
    played, name = players(root), names(root)
    eff = Effects(root, g)
    who = coefficients(root, g, eff, played)
    ref = build(root, g, SEASON - 1, eff, played, who)
    day = (g.date - g.date.min()).dt.days
    starts = sorted(day.groupby(g.season).min())
    share, _ = oracle(g, played, marks)
    md = M.features(g, deltas(g, Frozen(eff, starts), share, played))
    base = run(g, [SEASON], **M.BASE)
    coef = {s: {"who": (np.array(who["eff"]), np.array([who["pace"]]))} for s in range(2017, 2027)}
    off = level(totals(g, base, True), 10, 60).set_index("game_id").offset
    offline = totals(g, M.adjust(base, md, coef, ("who",)), True).set_index("game_id")
    offline["T"] += off.reindex(offline.index)

    q = g[g.season == SEASON]
    frame = pd.DataFrame(dict(game_id=q.game_id, team_id=q.team_tricode, side=q.side, pts=q.points,
                              ortg=100 * q.points / q.poss, pace=q.poss * 48 / q["min"], field_goals_made=q.field_goals_made,
                              three_pointers_made=q.threeM, three_pointers_attempted=q.threeA, season=SEASON,
                              season_type=np.where(q.season_type_id.astype(str) == "2", "regular-season", "post-season"),
                              game_date=q.date.dt.strftime("%Y-%m-%d")))
    free = {(r.date.strftime("%Y-%m-%d"), r.team_tricode): (r.ftM, r.ftA) for r in q.itertuples()}
    now = V.current_rows(frame, {t: t for t in ref["teams"]}, free, SEASON)
    player_games = {}
    for r in q.itertuples():
        got = played.get((r.game_id, r.team_tricode))
        if got:
            player_games.setdefault(r.team_tricode, []).append(
                (r.date.strftime("%Y-%m-%d"), {name[int(p)]: m for p, m in got.items()}, r.game_id))

    homes = q[(q.side == "home") & (q.season_type_id.astype(str) == "2")].reset_index(drop=True)
    picks = homes.iloc[np.linspace(60, len(homes) - 1, 10).astype(int)]
    out = []
    for r in picks.itertuples():
        iso = r.date.strftime("%Y-%m-%d")
        before = [i for i, d in enumerate(now["day"]) if d < date.fromisoformat(iso).toordinal()]
        rows = V.table(ref["rows"], {k: [v[i] for i in before] for k, v in now.items()})
        sg, official = {}, {}
        for side, team in (("home", r.team_tricode), ("away", r.team_tricode_o)):
            sg[side] = [(d, m) for d, m, _ in player_games[team] if d < iso]
            tonight = {name[int(p)] for p in played[(r.game_id, team)]}
            official.update({n: "Out" for _, m in sg[side][-N_ROT:] for n in m if n not in tonight})
        t0 = time.time()
        got = V.total(ref, rows, iso, r.team_tricode, r.team_tricode_o, sg, dict(official=official if marks else {}, lineup=None),
                      {"Unreported": .9, "Out": 0.})
        out.append(dict(date=iso, game=f"{r.team_tricode_o}@{r.team_tricode}", live=round(got["total"], 3),
                        offline=round(float(offline["T"][r.game_id]), 3), seconds=round(time.time() - t0, 2)))
    gap = [abs(x["live"] - x["offline"]) for x in out]
    return dict(games=out, largest_gap=round(max(gap), 3), mean_gap=round(float(np.mean(gap)), 3))


if __name__ == "__main__":
    res = {"as_judged_no_injury_news": main(sys.argv[1], False), "out_marks_applied": main(sys.argv[1], True)}
    safe_out(Path(__file__).parent / "PARITY.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: (v["largest_gap"], v["mean_gap"]) for k, v in res.items()}))
