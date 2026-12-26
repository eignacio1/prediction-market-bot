"""W182.4 step 4: the goalie who really started (NHL box scores, never the archive's goalie history), on top of today's price with him named.

    python goalie.py fit      # 2022-23..2024-25, kept only if a left-out season improves; writes goalie_fit.json
    python goalie.py judge    # 2025-26: the totals candidate (declared spread, plus the goalie terms if kept) against shipped
Env NHL_EVENTS_DIR."""
import json
import os
import sys
from collections import defaultdict, deque
from math import erf

import numpy as np
import pandas as pd

import totals as T
from prediction_market_bot.nhl_engine import inputs as INP

NI, SH, M = T.NI, T.SH, T.SH.M
FEATS = ("worth", "started_yesterday", "backup", "rested_3d")


def starters(root):
    """Per (game, is_home): the starter's shrunk goals-saved-above-expected per shot before this game, and what was known about his workload."""
    fr, bx, ev, _ = NI.build_frame(root)
    g = pd.concat(
        [pd.read_parquet(f"{root}/games_{s}.parquet") for s in NI.SEASONS], ignore_index=True)
    g = g[g.game_id.astype("int64").isin(fr.game_id)]
    sx = INP.xg_by_season(INP.shots(ev), NI.XG_FIRST)
    faced = sx.assign(is_home=~sx.owner_is_home.astype(bool)).groupby(["game_id", "is_home"]).xg.sum().to_dict()
    gl = bx[(bx["group"] == "goalies") & (bx["starter"] == True)].drop_duplicates(["game_id", "team_id"])  # noqa: E712
    gl = {(int(r.game_id), int(r.team_id)): (int(r.player_id), float(r.goals_against), float(r.shots_against)) for r in gl.itertuples()}
    g = g.assign(start=pd.to_datetime(g.start_time_utc, utc=True), day=pd.to_datetime(g.game_date_et)).sort_values(["start", "game_id"])
    sn, sd, last_start = defaultdict(float), defaultdict(float), {}
    team_starts = defaultdict(lambda: deque(maxlen=20))
    decay, out = 0.5 ** (1 / 40.0), {}
    for r in g.itertuples():
        for is_home, team in ((True, int(r.home_team_id)), (False, int(r.away_team_id))):
            key = (int(r.game_id), team)
            if key not in gl:
                continue
            pid, ga, sa = gl[key]
            hist = team_starts[team]
            gap = (r.day - last_start[pid]).days if pid in last_start else None
            out[(int(r.game_id), is_home)] = dict(
                gs=sn[pid] / (sd[pid] + 400.0),
                started_yesterday=float(gap == 1),
                backup=float(len(hist) >= 10 and hist.count(pid) < len(hist) / 2),
                rested_3d=float(gap is not None and gap >= 4))
            sn[pid] = sn[pid] * decay + (faced.get((int(r.game_id), is_home), ga) - ga)
            sd[pid] = sd[pid] * decay + sa
            last_start[pid] = r.day
            hist.append(pid)
    return fr, out


def data():
    """games (with lh/la as shipped with the previous-starter proxy, and lh_n/la_n with the real starter named) and each side's features."""
    m, _, games, _ = T.load()
    fr, st = starters(os.environ["NHL_EVENTS_DIR"])
    fr = fr.set_index("game_id").loc[[g["gid"] for g in games]].reset_index()
    named = fr.copy()
    for side, is_home in (("h", True), ("a", False)):
        named[f"gs_{side}"] = [st[(g["gid"], is_home)]["gs"] if (g["gid"], is_home) in st else fr[f"gs_{side}"].iloc[i]
                               for i, g in enumerate(games)]
    lh, la = m.rates(named)
    for i, g in enumerate(games):
        g["lh_n"], g["la_n"] = float(lh[i]), float(la[i])
        for side, is_home in (("h", True), ("a", False)):
            s = st.get((g["gid"], is_home))
            proxy = fr[f"gs_{side}"].iloc[i]
            x = [0.0] * len(FEATS)
            if s is not None:
                x = [(s["gs"] - (0.0 if np.isnan(proxy) else proxy)) * 100] + [s[k] for k in FEATS[1:]]
            g[f"x_{side}"] = np.array(x, float)
    return m, games


def design(games):
    """One row per (game, defending side): features of the goalie, offset the other team's named-starter rate, goals he faced in regulation."""
    x = np.vstack([[g["x_a"] for g in games], [g["x_h"] for g in games]])            # away goalie faces home goals
    off = np.log([g["lh_n"] for g in games] + [g["la_n"] for g in games])
    y = np.array([g["rh"] for g in games] + [g["ra"] for g in games], float)
    return x, off, y


def fit_offset(x, off, y, l2=1.0, iters=50):
    X = np.column_stack([np.ones(len(x)), x])
    b = np.zeros(X.shape[1])
    pen = l2 * np.eye(len(b))
    pen[0, 0] = 0
    for _ in range(iters):
        mu = np.exp(off + X @ b)
        hess = X.T @ (X * mu[:, None]) + pen
        step = np.linalg.solve(hess, X.T @ (y - mu) - pen @ b)
        b += step
    return b, np.sqrt(np.diag(np.linalg.inv(hess)))


def adjusted(games, b):
    """(lh, la) with the goalie terms; the intercept is left out so the league level stays the shipped one."""
    lh = np.array([g["lh_n"] * np.exp(g["x_a"] @ b) for g in games])
    la = np.array([g["la_n"] * np.exp(g["x_h"] @ b) for g in games])
    return lh, la


def total_tables(m, games, lh, la, arm):
    """Tables with the given rates through ``arm``; mean total from those rates, winner held at the shipped (proxy) price."""
    slh, sla = np.array([g["lh"] for g in games]), np.array([g["la"] for g in games])
    ship = T.base_tables(slh, sla, m.k, m.tie_odds)
    win = T.mean_and_win(ship, m.p_home_ot)[1]
    target = np.column_stack([T.mean_and_win(T.base_tables(lh, la, m.k, m.tie_odds), m.p_home_ot)[0], win])
    return ship, T.held(lh, la, m, arm, target)


def total_loss(m, games, tables):
    y = np.stack([[g["fh"] + g["fa"] > x for x in T.LINES] for g in games]).astype(float)
    return T.loss(T.probs(tables, m.p_home_ot)[0], y).mean(axis=1)


def setup():
    f = json.loads((T.HERE / "totals_fit.json").read_text())
    m, games = data()
    return f, m, games, T.arms(m, f["q1"], f["q2"], f["d"])[f["declared"]]


def fit():
    f, m, games, arm = setup()
    train = [g for g in games if g["season"] < NI.TEST]
    b, se = fit_offset(*design(train))
    res = dict(coef=dict(zip(("const",) + FEATS, b.tolist())), se=dict(zip(("const",) + FEATS, se.tolist())),
               share={k: float(np.mean([g[f"x_{s}"][i] for g in train for s in "ha"])) for i, k in enumerate(FEATS)}, held_out={})
    loss = defaultdict(list)
    for season in sorted({g["season"] for g in train}):
        out = [g for g in train if g["season"] == season]
        b_o = fit_offset(*design([g for g in train if g["season"] != season]))[0][1:]
        for name, rates in (("proxy", (np.array([g["lh"] for g in out]), np.array([g["la"] for g in out]))),
                            ("named", adjusted(out, np.zeros(len(FEATS)))), ("terms", adjusted(out, b_o))):
            tabs = total_tables(m, out, *rates, arm)[1]
            part = total_loss(m, out, tabs)
            loss[name] += part.tolist()
            res["held_out"].setdefault(name, {})[str(season)] = float(part.mean())
    res["held_out"]["all"] = {k: float(np.mean(v)) for k, v in loss.items()}
    res["keep_terms"] = res["held_out"]["all"]["terms"] < res["held_out"]["all"]["named"]
    print(json.dumps(res, indent=1))
    T.safe_out(T.HERE / "goalie_fit.json").write_text(json.dumps(res, indent=1))


def judge():
    f, m, games, arm = setup()
    g_fit = json.loads((T.HERE / "goalie_fit.json").read_text())
    games = [g for g in games if g["season"] == NI.TEST]
    b = np.array([g_fit["coef"][k] for k in FEATS]) if g_fit["keep_terms"] else np.zeros(len(FEATS))
    lh, la = adjusted(games, b)
    ship, cand = total_tables(m, games, lh, la, arm)
    diff = total_loss(m, games, cand) - total_loss(m, games, ship)
    mean, lo, hi = T.cluster_bootstrap({g["gid"]: [float(x)] for g, x in zip(games, diff)}, alpha=0.10)
    se = float(diff.std(ddof=1) / np.sqrt(len(diff)))
    ps, pc = T.probs(ship, m.p_home_ot)[0], T.probs(cand, m.p_home_ot)[0]
    spread = total_tables(m, games, np.array([g["lh"] for g in games]), np.array([g["la"] for g in games]), arm)[1]       # the new spread, yesterday's starter
    named = total_tables(m, games, *adjusted(games, np.zeros(len(FEATS))), arm)[1]
    parts = {}
    for name, x, y in (("goalie_over_spread", cand, spread), ("named_over_spread", named, spread), ("terms_over_named", cand, named)):
        d = total_loss(m, games, x) - total_loss(m, games, y)
        mu, a, c = T.cluster_bootstrap({g["gid"]: [float(z)] for g, z in zip(games, d)}, alpha=0.10)
        parts[name] = dict(diff=mu, lo90=a, hi90=c)
    res = dict(parts=parts, n_games=len(games), terms=g_fit["keep_terms"], diff=mean, lo90=lo, hi90=hi, p_one=0.5 * (1 + erf(mean / se / 2 ** 0.5)),
               winner_moved_max_c=float(100 * np.abs(T.mean_and_win(cand, m.p_home_ot)[1] - T.mean_and_win(ship, m.p_home_ot)[1]).max()),
               lines={str(x): dict(move_c=float(100 * (pc - ps)[:, i].mean()), abs_move_c=float(100 * np.abs(pc - ps)[:, i].mean()))
                      for i, x in enumerate(T.LINES)})
    print(json.dumps(res, indent=1))
    T.safe_out(T.HERE / "goalie_judge.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"fit": fit, "judge": judge}[sys.argv[1]]()
