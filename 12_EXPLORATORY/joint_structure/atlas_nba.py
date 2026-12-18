"""W161.4 item 1, NBA: correlation atlas, realised vs draws, on admissible games. Run: PYTHONPATH=src python3 atlas_nba.py <NBA_EVENTS raw> [--limit N] [--joint ID] [--split train|test|all] [--out json]
Optional ``--anchor``: weights from board_draws.anchor once 161.2 has pushed it (until then the stub, w uniform, and the row says so)."""
from __future__ import annotations

import argparse, json, pickle, sys, time
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import atlas_lib as A  # noqa: E402
import nba_inputs as N  # noqa: E402
from prediction_market_bot.nba_engine import board_draws_nba as B, joint as J  # noqa: E402

PAIRS = ("pts_x_3pm", "pts_x_reb", "pts_x_ast", "reb_x_ast", "teammates_pts", "teammates_pts_top2", "player_pts_x_team_pts", "player_pts_x_team_margin", "margin_x_total")


def build(g_inp, model, joint_version):
    return B.build_game_draws(g_inp, model, joint_version)


def anchor_weights(g, inp, use):
    if not use:
        return None, "raw"
    try:
        from prediction_market_bot.board_draws import anchor as AN, quotes as QU      # 161.2 owns these
    except ImportError:
        return None, "anchor_unavailable_stub_uniform"
    qs = QU.quotes_at([], inp.as_of.isoformat(), max_age_s=3600, root="")           # 161.2's tickers for this game: wired at TO RUN
    a = AN.anchor(g, qs, decision_ts=inp.as_of.isoformat(), ess_floor=200, max_age_s=3600)
    return (a.w if a.status == "ok" else None), a.status


def game_units(gm, g, w, rng):
    us = []
    P = lambda side, code, stat: np.asarray(g.players[(side, code, stat)], float)
    H, Aw = np.asarray(g.home, float), np.asarray(g.away, float)
    rl = lambda x: max(1, int(round(float(np.average(x, weights=w)))))

    def lg(xd, xr):          # the typical parlay leg "stat >= round(mean)": over the draws, and as it settled
        k = rl(xd)
        return xd >= k, xr >= k
    for side in ("home", "away"):
        own, opp = (H, Aw) if side == "home" else (Aw, H)
        own_pts, opp_pts = (gm["home_pts"], gm["away_pts"]) if side == "home" else (gm["away_pts"], gm["home_pts"])
        codes = [c for (s, c) in gm["real"] if s == side]
        for c in codes:
            r = gm["real"][(side, c)]
            pts, thr, reb, ast = (P(side, c, s) for s in ("points", "threes", "rebounds", "assists"))
            for pair, (xd, yd, xr, yr) in {"pts_x_3pm": (pts, thr, r["points"], r["threes"]), "pts_x_reb": (pts, reb, r["points"], r["rebounds"]),
                                           "pts_x_ast": (pts, ast, r["points"], r["assists"]), "reb_x_ast": (reb, ast, r["rebounds"], r["assists"])}.items():
                (lx, rx), (ly, ry) = lg(xd, xr), lg(yd, yr)
                u = A.make_unit(pair, gm["gid"], xd, yd, xr, yr, lx, ly, rng, w, f"{side}:{c}", rx, ry)
                if u: us.append(u)
            lp, rp = lg(pts, r["points"])
            for pair, (yd, yr, ly, ry) in {"player_pts_x_team_pts": (own, own_pts, *lg(own, own_pts)), "player_pts_x_team_margin": (own - opp, own_pts - opp_pts, own > opp, own_pts > opp_pts)}.items():
                u = A.make_unit(pair, gm["gid"], pts, yd, r["points"], yr, lp, ly, rng, w, f"{side}:{c}", rp, ry)
                if u: us.append(u)
        for i, c1 in enumerate(codes):
            for c2 in codes[i + 1:]:
                x, y = P(side, c1, "points"), P(side, c2, "points")
                pr = "teammates_pts_top2" if (i == 0 and c2 == codes[1]) else None
                for pair in filter(None, ("teammates_pts", pr)):
                    (lx, rx), (ly, ry) = lg(x, gm["real"][(side, c1)]["points"]), lg(y, gm["real"][(side, c2)]["points"])
                    u = A.make_unit(pair, gm["gid"], x, y, gm["real"][(side, c1)]["points"], gm["real"][(side, c2)]["points"], lx, ly, rng, w, f"{side}:{c1}|{c2}", rx, ry)
                    if u: us.append(u)
    tot, mar = H + Aw, H - Aw
    lt, rt = lg(tot, gm["home_pts"] + gm["away_pts"])
    u = A.make_unit("margin_x_total", gm["gid"], mar, tot, gm["home_pts"] - gm["away_pts"], gm["home_pts"] + gm["away_pts"], mar > 0, lt, rng, w, "game", gm["home_pts"] > gm["away_pts"], rt)
    if u: us.append(u)
    return us


def run(data, joint_version="base", split="all", use_anchor=False, n_boot=1000):
    t0 = time.time()
    units, stat = [], {}
    for k, gm in enumerate(data["games"]):
        if split != "all" and gm["split"] != split:
            continue
        g = build(gm["inp"], data["model"], joint_version)
        w, st = anchor_weights(g, gm["inp"], use_anchor)
        stat[st] = stat.get(st, 0) + 1
        units += game_units(gm, g, w, np.random.default_rng(1000 + gm["gid"] % 100000))
    res = A.summarize(units, n_boot)
    return dict(joint_version=joint_version, split=split, anchor_status=stat, n_games=sum(1 for g in data["games"] if split in ("all", g["split"])), pairs=res, seconds=time.time() - t0), units


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("--limit", type=int); ap.add_argument("--joint", default="base"); ap.add_argument("--split", default="all")
    ap.add_argument("--anchor", action="store_true"); ap.add_argument("--cache", default=None); ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if a.cache and Path(a.cache).exists():
        data = pickle.load(open(a.cache, "rb"))
    else:
        data = N.load(a.raw, a.limit)
        if a.cache: pickle.dump(data, open(safe_out(a.cache), "wb"))
    r, _ = run(data, a.joint, a.split, a.anchor)
    print(json.dumps(r, indent=1, default=float))
    if a.out: safe_out(a.out).write_text(json.dumps(r, indent=1, default=float))
