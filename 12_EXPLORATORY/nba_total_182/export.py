"""Writes the file ``nba_engine/total_v2.py`` prices from: last season's team-games, each player's effect, last season's lineups,
the who-plays coefficients and the blend weight. Usage: export.py <NBA_EVENTS> [last season] [out]"""
import gzip
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

import model as M
from data import load, rd, safe_out, CACHE
from lineup import BASE_HL, CARRY, Effects, deltas
from minutes import oracle, players
from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name
from prediction_market_bot.nba_engine import total_v2 as V
from walk import PILOT, run

HERE = Path(__file__).resolve().parent


def names(root):
    pb = rd(root, "player_box", ["person_id", "first_name", "family_name"])
    return {int(p): norm_name(f"{a} {b}") for p, a, b in zip(pb.person_id, pb.first_name, pb.family_name)}


def coefficients(root, g, eff, played):
    """The who-plays coefficients, fitted on all the fitting seasons."""
    share, _ = oracle(g, played)
    md = M.features(g, deltas(g, eff, share, played))
    got = M.fit(run(g, M.DEV, **M.BASE), md, md.season.isin(M.DEV).values)["who"]
    return dict(eff=[float(v) for v in got[0]], pace=float(got[1][0]))


def blend_weight():
    """The share of the way from today's total to this one, fitted on the three judged seasons of ``pred.csv.gz``."""
    x = pd.read_csv(HERE / "pred.csv.gz", dtype={"game_id": str})
    x = x[x.season.isin([2023, 2024, 2025])]
    a = (x.full - x.ship).values
    return float(a @ (x.y - x.ship).values / (a @ a))


def build(root, g, last, eff=None, played=None, who=None):
    """The reference for the season after ``last``."""
    eff = eff or Effects(root, g)
    played = played or players(root)
    who = who or coefficients(root, g, eff, played)
    name = names(root)
    past = g[g.season <= last]
    start = (date(last, 10, 20) - g.date.min().date()).days
    off, dfn, dur = eff.walk([start])[start]
    effects = {}
    for i, p in enumerate(eff.ids):            # ids rise with debut, so a shared name keeps the newer player
        if int(p) in name:
            effects[name[int(p)]] = [round(float(v), 5) for v in (off[i], dfn[i], dur[i])]
    q = g[g.season == last]
    rows = {k: [] for k in V.FIELDS}
    for r in q.itertuples():
        for k, v in zip(V.FIELDS, (r.team_tricode, r.team_tricode_o, r.date.date().toordinal(), last, float(r.side == "home"),
                                   float(r.points), round(float(r.ps), 4), round(float(r.pace), 4), float(r.field_goals_made),
                                   float(r.threeM), float(r.threeA), float(r.ftA), float(r.ftM), float(r.ot))):
            rows[k].append(v)
    prev = {}
    for team, t in past.groupby("team_tricode"):
        hist = [(r.date.date().toordinal(), played[(r.game_id, team)]) for r in t.tail(90).itertuples() if (r.game_id, team) in played]
        ref_day = hist[-1][0]
        w_tot, share = 0.0, {}
        for d, got in hist:
            w, s = .5 ** ((ref_day - d) / BASE_HL), sum(got.values())
            w_tot += w
            for p, m in got.items():
                n = name.get(int(p), str(p))
                share[n] = share.get(n, 0.0) + w * m / s
        prev[team] = dict(day=ref_day, w=round(w_tot, 6), share={n: round(v, 6) for n, v in share.items()})
    return dict(version=V.VERSION, season=last + 1, params={k: PILOT[k] for k in ("hl", "lam", "luck", "carry", "lgcarry", "window")}
                | {"lghl": M.BASE["lghl"]}, level=dict(hl=10, k=60), base_hl=BASE_HL, carry=CARRY, who=who,
                weight=round(blend_weight(), 4), teams=sorted(set(q.team_tricode)), rows=rows, effects=effects, prev_shares=prev)


def main(root, last=2026, out=None):
    """Writes into ``cache/``; copy the file to ``data/reference/`` by hand (the fence keeps this folder's writes inside it)."""
    ref = build(root, load(root), int(last))
    out = safe_out(out or CACHE / Path(V.REFERENCE).name)
    with open(out, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as fh:   # same bytes on a re-run
        fh.write(json.dumps(ref, sort_keys=True, separators=(",", ":")).encode())
    print(out, len(ref["rows"]["team"]), "rows", len(ref["effects"]), "players", "weight", ref["weight"], "who", ref["who"])


if __name__ == "__main__":
    main(*sys.argv[1:])
