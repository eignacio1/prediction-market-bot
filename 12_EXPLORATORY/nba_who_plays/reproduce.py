"""W177.1 step 2: does ``who_plays`` reproduce the study's 2025-26 gain with coefficients fitted before 2025-26? See SPEC.md.

Usage: PYTHONPATH=src python3 reproduce.py <NBA_EVENTS root holding raw/> <cache dir>
Writes reproduce.json beside this file. Nothing fitted on 2025-26 touches a score.
"""
from __future__ import annotations

import json
import pickle
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
for d in ("nba_engine_v3", "nba_availability", "nba_board", "nba_engine_live", "."):
    sys.path.insert(0, str(EXP / d))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import build_frozen_v3 as BF  # noqa: E402
import study_a as SA  # noqa: E402
import study_v2 as S2  # noqa: E402
import study_v3 as SV  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nba_availability as A  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nba_factors as NF  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nba_lineups as L  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nba_point_in_time as P  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nba_current_season as CS, nba_ingest as NI  # noqa: E402
from prediction_market_bot.nba_engine import engine_v2 as V, engine_v3 as V3, engine_v4 as V4, engine_v4_pam as VP, who_plays as WP  # noqa: E402

T = 2026
FAMS = ("spread", "team_total", "total", "ml")
SEASON_START = date(2025, 10, 21)


def cached(path: Path, make):
    if path.exists():
        return pickle.loads(path.read_bytes())
    v = make()
    safe_out(path).write_bytes(pickle.dumps(v))
    return v


def every_rating(b, rot):
    """rel_net as of each game for EVERY rotation player, played or not: a zero row in a shadow copy of the game (zero team totals)."""
    pg, tg_t, gm = b["pg"], b["tg_t"], b["gm"]
    r = rot[["game_id", "person_id"]].copy()
    r["game_id"] = "X_" + r["game_id"].astype(str)
    add = r.assign(side="home", **{c: 0.0 for c in pg.columns if c not in ("game_id", "person_id", "side")})
    gids = r.game_id.unique()
    add_tg = pd.DataFrame({"game_id": gids, "side": "home", **{c: 0.0 for c in tg_t.columns if c not in ("game_id", "side")}})
    add_gm = gm.loc[[g[2:] for g in gids]].copy()
    add_gm.index = gids
    rt = L.player_asof_ratings(pd.concat([pg, add[pg.columns]]), pd.concat([tg_t, add_tg[tg_t.columns]]), pd.concat([gm, add_gm]))
    rt = rt[rt.game_id.astype(str).str.startswith("X_")].copy()
    rt["game_id"] = rt.game_id.str[2:]
    return rt


def honest_frame(b, F):
    """The study's factor frame with lineup_net rating the whole expected rotation (rung L1)."""
    rot = L.rotation_weights(b["pg"], b["team_of"], b["gm"])
    f = L.team_lineup_features(rot, every_rating(b, rot))[["game_id", "team_id", "lineup_net"]]
    home = b["sid"]["home_team_id"].astype(str)
    f["is_home"] = f.team_id.astype(str).to_numpy() == f.game_id.map(home).astype(str).to_numpy()
    h, a = f[f.is_home].set_index("game_id").lineup_net, f[~f.is_home].set_index("game_id").lineup_net
    h.index, a.index = h.index.astype(str), a.index.astype(str)
    G = F.copy()
    G["d_lineup_net"] = h.reindex(G.index) - a.reindex(G.index)
    G["s_lineup_net"] = h.reindex(G.index) + a.reindex(G.index)
    return G


def codes(sch):
    out = {}
    for side in ("home", "away"):
        for _, r in sch.drop_duplicates(f"{side}_team_id").iterrows():
            ab = str(r[f"{side}_team_abbreviation"])
            try:
                out[str(r[f"{side}_team_id"])] = NI.kalshi_code(CS.ESPN_TO_NBA_ABBR.get(ab, ab))
            except NI.UnknownTeam:
                pass
    return out


def history(b, names, season):
    """(team code, name, date, game_id, seconds) of every player-game of ``season``."""
    nm = names.drop_duplicates("person_id").set_index("person_id")["norm_name"]
    d = b["pg"].merge(b["team_of"], on=["game_id", "side"]).join(b["gm"][["season", "day"]], on="game_id")
    d = d[(d.season == season) & (d.sec > 0)].copy()
    d["name"] = d.person_id.map(nm)
    d["team"] = d.team_id.astype(str).map(codes(b["sch"]))
    return d.dropna(subset=["name", "team"])[["team", "name", "day", "game_id", "sec"]]


def make_prior(b, names, rates, season):
    """``who_plays`` prior for ``season``: last season's last-10 shares per team and every player's rating as of its start."""
    last = history(b, names, season - 1)
    rot = {}
    for team, d in last.groupby("team"):
        days = sorted(d.day.unique())[-WP.N_ROT:]
        rot[team] = {k: round(v, 6) for k, v in WP.shares([dict(zip(x["name"], x.sec)) for _, x in d[d.day.isin(days)].groupby("day")]).items()}
    pg, tg_t, gm = b["pg"], b["tg_t"], b["gm"]
    old = gm[gm.season < season]
    pg_o = pg[pg.game_id.isin(old.index)]
    pids = pg_o.person_id.unique()
    after = old.tip_latest.max() + pd.Timedelta(days=30)
    add = pd.DataFrame({"game_id": "PRIOR", "person_id": pids, "side": "home", **{c: 0.0 for c in pg.columns if c not in ("game_id", "person_id", "side")}})
    add_tg = pd.DataFrame([{"game_id": "PRIOR", "side": "home", **{c: 0.0 for c in tg_t.columns if c not in ("game_id", "side")}}])
    add_gm = pd.DataFrame([dict(season=season, tip_earliest=after, tip_latest=after + pd.Timedelta(hours=3), day=after.date())], index=["PRIOR"])
    rt = L.player_asof_ratings(pd.concat([pg_o, add[pg.columns]]), pd.concat([tg_t[tg_t.game_id.isin(old.index)], add_tg[tg_t.columns]]),
                               pd.concat([old, add_gm]))
    rel = rt[rt.game_id == "PRIOR"].set_index("person_id").rel_net
    d = pg_o.merge(b["team_of"], on=["game_id", "side"]).join(gm[["tip_latest"]], on="game_id")
    d = d[d.sec > 0].sort_values("tip_latest").drop_duplicates("person_id", keep="last")
    nm = names.drop_duplicates("person_id").set_index("person_id")["norm_name"]
    cd = codes(b["sch"])
    ratings = {nm[p]: [round(float(rel.get(p, 0.0)), 6), cd.get(str(t), "")] for p, t in zip(d.person_id, d.team_id) if p in nm.index}
    return {"season_start_year": season - 1, "rotation": rot, "ratings": ratings, "rates": {k: round(float(v), 5) for k, v in rates.items()}}


def port_frames(b, names, rates, inj, games, ratings_asof):
    """(rotation-only, ratings-only, both) factor frames for ``games`` (ids) built by ``who_plays``; no report -> no row (neutral)."""
    prior = make_prior(b, names, rates, T)
    h = history(b, names, T)
    rows = {}
    for team, name, day, sec in zip(h.team, h["name"], h.day, h.sec):
        rows.setdefault((team, name), []).append((day.isoformat(), {"min": sec / 60.0}))
    cd = codes(b["sch"])
    nm = names.drop_duplicates("person_id").set_index("person_id")["norm_name"]
    rot_s = L.rotation_weights(b["pg"], b["team_of"], b["gm"])
    rot_s = rot_s[rot_s.game_id.astype(str).isin(games)]
    study_w = {(str(g), str(t)): {nm.get(p, str(p)): w for p, w in zip(x.person_id, x.w)} for (g, t), x in rot_s.groupby(["game_id", "team_id"])}
    pid_of = dict(zip(nm.to_numpy(), nm.index))
    rt = ratings_asof.set_index(["game_id", "person_id"]).rel_net
    rt.index = rt.index.set_levels(rt.index.levels[0].astype(str), level=0)
    out = {k: {} for k in ("R1_rotation", "R2_ratings", "R3_port")}
    cover, rated, n_no = [], [], 0
    for gid in sorted(games):
        row = b["sid"].loc[gid]
        meta = b["gm"].loc[gid]
        slot, rep = A.last_report_before_tip(inj.get(meta.day, {}), meta.day, meta.tip_earliest.to_pydatetime(), 60.0)
        sides = {}
        for side in ("home", "away"):
            tid = str(row[f"{side}_team_id"])
            team = cd[tid]
            port, why = WP.side_factors(team, meta.day.isoformat(), rows, prior, rep if slot is not None else None, None, SEASON_START)
            sw = study_w.get((gid, tid))
            if port is None or sw is None:
                break
            probs_s = WP.probabilities(sw, rep, None, rates)
            # R1: the port's rotation with the study's as-of-game ratings; a player with none for this game takes the prior one.
            r1_r = {n: ([float(rt[(gid, pid_of[n])]), team] if n in pid_of and (gid, pid_of[n]) in rt.index else prior["ratings"].get(n))
                    for n in port["weights"]}
            r1 = WP.team_factors(team, port["weights"], port["probs"], {n: v for n, v in r1_r.items() if v is not None})
            r2 = WP.team_factors(team, sw, probs_s, prior["ratings"])
            sides[side] = {"R1_rotation": r1, "R2_ratings": r2, "R3_port": port}
            cover.append(port["cover"])
            rated.append(port["rated"])
        if len(sides) < 2:
            n_no += 1
            continue
        for k in out:
            out[k][gid] = WP.pair(sides["home"][k], sides["away"][k])
    cov = {"games": len(games), "games_without_factors": n_no, "report_cover_mean": float(np.mean(cover)),
           "rated_share_mean": float(np.mean(rated)), "rated_share_p10": float(np.percentile(rated, 10))}
    return {k: pd.DataFrame.from_dict(v, orient="index") for k, v in out.items()}, cov, prior


def fold(F, tg):
    """The study's 2025-26 fold, as ``study_v3.main`` builds it: (test games, training games, scoring frame)."""
    best = None
    for k in SA.KS:
        g = SV.R.game_inputs(SV.R.add_ratings(tg[tg.season <= T - 1], k=k))
        g = g[g.season == T - 1]
        mu_h, mu_a = SA.reg_means(g)
        mse = float(np.mean(((g["home_pts"] - g["away_pts"]) - (mu_h - mu_a)) ** 2) + np.mean(((g["home_pts"] + g["away_pts"]) - (mu_h + mu_a)) ** 2))
        if best is None or mse < best[1]:
            best = (k, mse, g)
    k, _, gcal = best
    cal = SA.calibrate(gcal)
    mu_h, mu_a = SA.reg_means(gcal)
    cal["sd_team"] = float(np.std(np.concatenate([(gcal["home_pts"] - mu_h).to_numpy(), (gcal["away_pts"] - mu_a).to_numpy()])))
    gall = SV.R.game_inputs(SV.R.add_ratings(tg[tg.season <= T], k=k))
    gall = gall[gall.index.astype(str).isin(F.index)]
    gt, gtr = gall[gall.season == T], gall[gall.season.between(T - 3, T - 1)]
    v1 = SA.score_season(gt, cal)
    v1["side"] = ""
    tt = v1.family == "team_total"
    v1.loc[tt, "side"] = np.where(v1[tt].groupby(["game_id", "family"]).cumcount() < len(SV.OFFS), "home", "away")
    return gt, gtr, v1


def price(v1, gt, p, cen, x_by_game):
    """P(yes) for every row of ``v1`` with per-game factor values ``x_by_game`` {game_id: {factor: value}} (absent = neutral)."""
    mt = {}
    for gid, r in gt.iterrows():
        x = x_by_game.get(str(gid), {})
        mt[str(gid)] = V3.game_means(p, cen, r["mu_poss"] * r["ppp_h"] / 100.0, r["mu_poss"] * r["ppp_a"] / 100.0, x)
    out = []
    for gid, f, side, n in zip(v1.game_id.astype(str), v1.family, v1.side, v1.strike):
        m, t = mt[gid]
        m = -m if side == "away" else m
        out.append(V.calibrated(p, f, V.raw_prob(p, f, m, t, n)))
    return np.asarray(out)


def as_x(frame, cols):
    return {str(g): {c: float(v) for c, v in zip(cols, vals) if np.isfinite(v)} for g, vals in zip(frame.index, frame[cols].to_numpy(float))}


def main(root: Path, cache: Path):
    cache = safe_out(cache)      # the fence: the cache lives inside 12_EXPLORATORY
    b = cached(cache / "build.pkl", lambda: BF.build(root, 60.0))
    F, rates, _rdf, names = cached(cache / "factors.pkl", lambda: BF.factor_frame(b, 60.0))
    F = F[F.season >= 2023].dropna(subset=SV.COLS)
    H = cached(cache / "honest.pkl", lambda: honest_frame(b, F))
    tg = SA.load(root / "raw")
    tg = tg[tg["season_type"] == "regular-season"]
    gt, gtr, v1 = fold(F, tg)
    names_all = SV.VARIANTS["v3_all"]
    plain, c_plain = SV.train_variant(gtr, F, SV.VARIANTS["v2_core"])
    full, c_full = SV.train_variant(gtr, F, names_all)
    games = set(gt.index.astype(str))
    print("fold ready", len(gt), len(gtr), flush=True)

    from run_w93_1 import load_inj
    ratings_asof = cached(cache / "ratings.pkl", lambda: L.player_asof_ratings(b["pg"], b["tg_t"], b["gm"]))
    ports, cov, prior = port_frames(b, names, rates, load_inj(), games, ratings_asof)
    safe_out(cache / "prior_test.json").write_text(json.dumps(prior, separators=(",", ":"), sort_keys=True))  # 2024-25, for this test only
    print("port ready", cov, flush=True)

    v1["plain"] = price(v1, gt, plain, c_plain, {})
    v1["R0_study"] = price(v1, gt, full, c_full, as_x(F, SV.COLS))
    for k, fr in ports.items():
        v1[k] = price(v1, gt, full, c_full, as_x(fr, SV.COLS))
    v1["L1_no_lookahead"] = price(v1, gt, full, c_full, as_x(H, SV.COLS))
    refit, c_refit = SV.train_variant(gtr, H, names_all)
    v1["L2_refit_honest"] = price(v1, gt, refit, c_refit, as_x(H, SV.COLS))

    # v4: the matchup shifts refit before 2025-26, on the engine's own training frame.
    rd = BF.W.rd
    sch, tb, esp = rd(root, "schedule"), rd(root, "team_box"), rd(root, "espn_schedule")
    tg4 = NF.team_game_table(sch, tb, P.tip_table(sch, esp))
    tg4 = tg4[tg4.season_type == "regular-season"] if "season_type" in tg4 else tg4
    fr4 = cached(cache / "v4frame.pkl", lambda: V4.training_frame(tg4))
    fr4.index = fr4.index.astype(str)
    p4, c4 = VP.v4_params(fr4[fr4.season <= T - 1])
    merged = lambda base, cen: (V.V2Params(**{**base.__dict__, "shift_margin": {**base.shift_margin, **p4.shift_margin},
                                              "shift_total": {**base.shift_total, **p4.shift_total}}), V3.Centers({**cen.mean, **c4.mean}))
    pm, cm = merged(full, c_full)
    x4 = as_x(fr4, list(V4.NAMES))
    x34 = lambda frame: {g: {**x4.get(g, {}), **as_x(frame, SV.COLS).get(g, {})} for g in games}
    v1["v4_today"] = price(v1, gt, pm, cm, x4)
    v1["v4_plus_port"] = price(v1, gt, pm, cm, x34(ports["R3_port"]))
    v1["v4_games_matched"] = v1.game_id.astype(str).isin(x4)

    cols = [c for c in v1.columns if c in ("plain", "v4_today", "v4_plus_port", "L1_no_lookahead", "L2_refit_honest") or c.startswith("R")]
    for c in cols:
        v1["b_" + c] = (v1[c] - v1.y) ** 2
    pairs = [(c, "plain") for c in cols if c != "plain"] + [("v4_plus_port", "v4_today")]
    out = {"n_games": len(gt), "n_train": len(gtr), "coverage": cov, "v4_games_matched": float(v1.v4_games_matched.mean()), "families": {}}
    for fam in FAMS:
        d = v1[v1.family == fam]
        s = {c: float(d["b_" + c].mean()) for c in cols}
        for a, z in pairs:
            m, lo, hi = S2.boot(d, "b_" + a, "b_" + z)
            s[f"{a}_minus_{z}"] = {"delta": float(m), "lo": float(lo), "hi": float(hi)}
        out["families"][fam] = s

    # overlap: do the player and matchup factors carry the same information on training seasons?
    j = F[F.season.between(T - 3, T - 1)][SV.COLS].join(fr4[list(V4.NAMES)], how="inner").dropna()
    corr = j.corr()
    out["overlap"] = {"n": len(j), "corr": {a: {m: round(float(corr.at[a, m]), 3) for m in V4.NAMES} for a in SV.COLS}}
    idx = gtr.index.astype(str)
    mu_h, mu_a = (gtr["mu_poss"] * gtr["ppp_h"] / 100.0).to_numpy(), (gtr["mu_poss"] * gtr["ppp_a"] / 100.0).to_numpy()
    for tag, y, pref in (("margin", (gtr.home_pts - gtr.away_pts).to_numpy() - (mu_h - mu_a), "d_"),
                         ("total", (gtr.home_pts + gtr.away_pts).to_numpy() - (mu_h + mu_a), "s_")):
        mine = [c for c in SV.COLS if c.startswith(pref)]
        theirs = [c for c in V4.NAMES if V4.FACTORS[c][0] == tag]
        X = pd.concat([F.reindex(idx)[mine], fr4.reindex(idx)[theirs]], axis=1).to_numpy(float)
        ok = np.isfinite(X).all(axis=1)
        for label, k in (("player_alone", len(mine)), ("with_matchup", X.shape[1])):
            beta = np.linalg.lstsq(np.column_stack([np.ones(ok.sum()), X[ok, :k]]), y[ok], rcond=None)[0]
            out["overlap"].setdefault(label, {}).update({c: round(float(v), 3) for c, v in zip(mine, beta[1:])})
    out["fold_shifts"] = {"margin": full.shift_margin, "total": full.shift_total}
    out["refit_honest_shifts"] = {"margin": refit.shift_margin, "total": refit.shift_total}
    out["v4_shifts_pre2026"] = {"margin": p4.shift_margin, "total": p4.shift_total}
    safe_out(HERE / "reproduce.json").write_text(json.dumps(out, indent=1, default=float))
    for fam in FAMS:
        print(fam, {k: (round(v, 6) if isinstance(v, float) else round(v["delta"], 5)) for k, v in out["families"][fam].items()}, flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
