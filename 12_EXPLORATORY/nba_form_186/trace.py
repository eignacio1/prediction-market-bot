"""W186.3 step 1: one player, every number from his box lines to the board's mean.
PYTHONPATH=src python trace.py [AWAY HOME "Name"]"""
import json
import math
import sys

import common as C

from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name
from prediction_market_bot.nba_engine import player_credit as PC, props_v2 as V, shot_volume as SHOTS
from prediction_market_bot.nba_engine import props_v2 as PS
from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2P

away, home, name = sys.argv[1:4] if len(sys.argv) > 3 else ("MIN", "DEN", "Nikola Jokic")
team, other = home, away
date, key = "2026-12-28", norm_name(name)
src, g = C.source(), C.game(away, home)
src._load()
fc = src._forecaster(C.AS_OF)
log = sorted((x["date"], float(r["min"]), float(r["points"])) for x in V2P.season_rows(json.loads((C.PROPS / "box.json").read_text())) if x["team"] == team and x["date"] < date
             for r in x["rows"] if norm_name(r["name"]) == key)
log = [g for g in log if g[1] > 0]
pts = [p for _d, _m, p in log]
print("box lines, last five (date, minutes, points):", log[-5:])
print(f"games {len(pts)}, season points {sum(pts)/len(pts):.2f}, last five {sum(pts[-5:])/5:.2f}, last ten {sum(pts[-10:])/len(pts[-10:]):.2f}; "
      f"season minutes {sum(g[1] for g in log)/len(log):.2f}, last five {sum(g[1] for g in log[-5:])/5:.2f}")
fc.out_lookup = lambda *_a: ()
parsed = {"game_date": date, "home": home, "away": away}
ros, mu = fc.team_means(team, date, parsed, C.AS_OF)
i = [n for _m, n, _r in ros].index(name)
print(f"1. today's roster mean (C2): minutes {ros[i][0]:.2f}, points {mu['points'][i]:.2f}")
captured = {}
orig = src._tries


def spy(game, d, as_of, f, sides):
    captured["in"] = {s: (list(v[0]), list(v[1]), {k: list(x) for k, x in v[2].items()}) for s, v in sides.items()}
    got = orig(game, d, as_of, f, sides)
    captured["out"] = got
    return got


src._tries = spy
inp, model = src.nba(g, C.AS_OF)
v2 = src._v2
ctx = v2.context(team, other, date, None, None) if False else None
base = v2.base_means(team, other, date, [name])
mins, means = base[key]
season = v2._season if hasattr(v2, "_season") else None
SHOTS_OFF = dict(means)
f = {s: None for s in SHOTS.STATS}
print(f"2. player price (v2 base_means): minutes {mins:.2f}, points {means['points']:.2f}")
# ---- what makes step 2 ----
hist = [r for x in v2.games if x["team"] == team and x["date"] < date for r in x["rows"] if norm_name(r["name"]) == key]
M, tot = sum(r["min"] for r in hist), sum(r["points"] for r in hist)
pv = v2.consts["prev"].get(key)
rate = v2._rate(key, hist, "points")
players, _n = PC.team_tonight(team, date, v2.pl, v2.credit, {}, None, v2.rates)
print("   minutes rule:", {k: players[key].get(k) for k in ("season", "last5", "vacated", "min_if", "p", "status")})
print(f"   points a minute: this season {tot / M:.4f} over {M:.0f} min; last season {pv['points'] / pv['min'] if pv else float('nan'):.4f}; "
      f"shrunk (K {PS.S.K['points']}) {rate:.4f}")
from prediction_market_bot.pregame_shadow.nba_engine_props_v2_forecaster import opponent_terms, defence_counters
xo = opponent_terms(v2.consts["defence"], defence_counters(v2.games, date), other, v2.consts["shot_k"], v2.consts["team_k"])["points"]
ssn = v2.season(date)
c = SHOTS.COEF["points"]
d5, d10 = SHOTS.deviations([(r["min"], SHOTS.opportunity("points", r)) for r in ssn.hist.get(key, []) if SHOTS.opportunity("points", r) is not None], c["k"])
fac = ssn.factor(key, "points", team, other, date)
print(f"   tries a minute, last5 v season (shrunk) {d5:+.3f} x {c['a']} = {c['a'] * d5:+.4f}; last10 {d10:+.3f} x {c['b']} = {c['b'] * d10:+.4f}; "
      f"opponent {c['opp']} x {ssn.opp(key, other, 'points'):+.3f} = {c['opp'] * ssn.opp(key, other, 'points'):+.4f}; factor {fac:.4f}")
opp_x = math.exp(v2.consts["b_b"]["points"] * xo)
print(f"   chain: season 23.24 -> shrunk rate x season min {rate * ros[i][0]:.2f} -> x expected min {rate * mins:.2f} "
      f"-> x opponent {rate * mins * opp_x:.2f} -> x tries factor {rate * mins * opp_x * fac:.2f}")
rec = src.late.get(g.game_key) or {}
j = captured["in"]["home"][0].index(name)
print(f"3. into the tries step: minutes {captured['in']['home'][1][j]:.2f}, points {captured['in']['home'][2]['points'][j]:.2f}")
mpg, m = captured["out"][0]["home"]
print(f"4. after the tries step (mean x v2/C2): minutes {mpg[j]:.2f}, points {m['points'][j]:.2f}  [{captured['out'][1]}]")
k = list(inp.home_names).index(name)
print(f"5. after absences are shared out (compose): minutes {inp.home_roster.mpg[k]:.2f}, points {inp.home_roster.mu['points'][k]:.2f}")
print("   follow_pace", rec.get("follow_pace"), "usual_pts", rec.get("usual_pts"))
# ---- the board's draw, tries on and off ----
import os
from prediction_market_bot.board_draws import producers as PR
for label, on in (("6. board draw mean, tries ON", "on"), ("   board draw mean, tries OFF", "")):
    os.environ["PM_NBA_TRIES"] = on
    s2 = C.source()
    os.environ["PM_NBA_TRIES"] = on
    g2 = PR.produce_nba(C.timed(away, home), C.AS_OF, source=s2)
    k2 = next(k for k in g2.players if k[2] == "points" and k[1].upper().endswith(name.split()[-1].upper()))
    pts_draw = g2.players[k2]
    print(label, f"mean {pts_draw.mean():.2f}; 20+ {(pts_draw >= 20).mean():.3f}, 30+ {(pts_draw >= 30).mean():.3f}")
# ---- inside the draw ----
import numpy as np
os.environ["PM_NBA_TRIES"] = "on"
s3 = C.source()
os.environ["PM_NBA_TRIES"] = "on"
g3 = PR.produce_nba(C.timed(away, home), C.AS_OF, source=s3)
print("7. draw stamps:", {k: v for k, v in g3.inputs_stamp.items() if "player" in k or "total" in k or "season" in k})
pk = next(k for k in g3.players if k[2] == "points" and k[1].upper().endswith(name.split()[-1].upper()))
team_key = next(k for k in (pk,))
tm_pts = sum(v for k, v in g3.players.items() if k[0] == pk[0] and k[2] == "points")
print(f"   team points in the draw {np.mean(g3.home if pk[0] == 'home' else g3.away):.1f}; listed players' sum {tm_pts.mean():.1f}; "
      f"this player {g3.players[pk].mean():.2f}")
print(f"   sum of players' means going in {sum(inp.home_roster.mu['points']):.1f}")
from prediction_market_bot.nba_engine import follow_game as FG
from dataclasses import replace
usual = s3.late[g.game_key]["usual_pts"]
m_, t_ = (float(x) for x in g3.inputs_stamp["mean_margin_total"].split("/"))
side = 0 if pk[0] == "home" else 1
ros_in = inp.home_roster if side == 0 else inp.away_roster
exp = (t_ + (m_ if side == 0 else -m_)) / 2
poss = s3.late[g.game_key]["follow_pace"]
moved = FG.follow(replace(ros_in, team_mean_pts=exp), exp, usual[side], (poss[0], poss[1 + side]))
jj = list(inp.home_names if side == 0 else inp.away_names).index(name)
print(f"8. follow the game: team expected {exp:.2f} against usual {usual[side]:.2f}: {ros_in.mu['points'][jj]:.2f} -> {moved.mu['points'][jj]:.2f}; "
      f"after the minutes and shot-share draw {g3.players[pk].mean():.2f}")
# ---- why the draw lands under the mean handed to it: one change at a time, same team scores ----
from prediction_market_bot.nba_engine import joint as J
_i, model3 = s3.nba(C.timed(away, home), C.AS_OF)
ros = replace(moved, team_mean_pts=exp)
T = np.asarray(g3.home if side == 0 else g3.away)
opp = np.asarray(g3.away if side == 0 else g3.home)
print("   usage tilt:", None if ros.usage is None else round(float(ros.usage[jj]), 3), "| chance he plays:",
      None if ros.p_play is None else round(float(ros.p_play[jj]), 3), "| minutes:", round(float(ros.mpg[jj]), 2))
for label, r in (("as drawn", ros), ("everyone sure to play", replace(ros, p_play=None))):
    d = J.simulate_team(T, np.abs(T - opp), r, np.random.default_rng(1), model3.joint, opp_pts=opp, opp_mean_pts=t_ - exp)
    print(f"9. {label}: {d.stat['points'][:, jj].mean():.2f} (sum of named means x chance {sum(np.asarray(r.mu['points']) * (1 if r.p_play is None else np.asarray(r.p_play))):.1f})")
for label, p in (("no blowout trim", replace(model3.joint, blow_k=0.0)), ("blowout trim centred on the average game", replace(model3.joint, blow_center=True))):
    d = J.simulate_team(T, np.abs(T - opp), ros, np.random.default_rng(1), p, opp_pts=opp, opp_mean_pts=t_ - exp)
    print(f"10. {label}: {d.stat['points'][:, jj].mean():.2f}")
print("    model blow_k", model3.joint.blow_k, "thresh", model3.joint.blow_thresh, "centre", model3.joint.blow_center,
      "| share of draws with a margin over the threshold", round(float(np.mean(np.abs(T - opp) > model3.joint.blow_thresh)), 3))
