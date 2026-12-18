"""W161.4: NHL per-game inputs + realised box for the 2025-26 regular season (all before the 2026-11-06 floor), point in time.
Engine: model.fit on seasons < TEST (2022-24; 2021 burn-in), rates at each test game's feature row (features read only earlier games), one GameDraws per game
via board_draws_v1.emit_game_draws, period shares MEASURED on the training seasons, then player_layer_v1.add_player_layer with a lineup built from the team's last 10
games' box lines (expected lineup, not tonight's). League rates measured on seasons < TEST. Assumptions the store cannot settle are flagged in ``flags``:
  assist split (p0,p1,p2): events carry no assisters; p0 fixed at 0.10 and (p1, p2) solved from the league assists-per-goal ratio.
  pp_share: no PP time in box lines; heuristic = toi^2 weight among the top-TOI skaters (flagged)."""
from __future__ import annotations
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(REPO / "src")]
from prediction_market_bot.nhl_engine import inputs as I, model as M, board_draws_v1 as BD, player_layer_v1 as PL  # noqa: E402

SEASONS = [2021, 2022, 2023, 2024, 2025]
TEST, XG_FIRST, LAST = 2025, 2022, 10


def build_frame(root):
    root = Path(root)
    rd = lambda n: pd.concat([pd.read_parquet(root / f"{n}_{s}.parquet") for s in SEASONS], ignore_index=True)
    g, ev, bx = rd("games"), rd("events"), rd("box_players")
    g = g[g["game_type"].isin([2, 3]) & g["game_state"].isin(["OFF", "FINAL"])].copy()
    g["game_id"] = g["game_id"].astype("int64")
    ev = ev[ev["game_id"].isin(g["game_id"])]
    sx = I.xg_by_season(I.shots(ev), XG_FIRST)
    g = g[g["season"] >= XG_FIRST]
    sx = sx[sx["game_id"].isin(g["game_id"])]
    tg = I.team_game_table(g, sx, ev[ev["game_id"].isin(g["game_id"])])
    gs = I.previous_starter_gsax(g, bx, sx)
    fr = I.game_features(tg, gs)
    fr = fr.merge(g[["game_id", "game_type", "start_time_utc", "game_date_et", "home", "away", "home_score", "away_score", "last_period_type", "home_team_id", "away_team_id"]], on="game_id", how="left")
    reg = tg[["game_id", "is_home", "reg_goals"]].pivot(index="game_id", columns="is_home", values="reg_goals")
    reg = reg.set_axis(["reg_h" if c else "reg_a" for c in reg.columns], axis=1)
    fr = fr.merge(reg.reset_index(), on="game_id", how="left")
    goals = ev[(ev["type"] == "goal") & (ev["period"] <= 3)].groupby(["game_id", "owner_is_home", "period"]).size().unstack("period", fill_value=0)
    return fr, bx, ev, goals


def load(root, limit=None, n_draws=4000):
    fr, bx, ev, pgoals = build_frame(root)
    fr = fr[(fr.game_type == 2) & fr.reg_h.notna() & fr.home_score.notna()].sort_values(["start", "game_id"]).reset_index(drop=True)
    tr = fr[fr.season < TEST].reset_index(drop=True)
    test = fr[fr.season == TEST].reset_index(drop=True)
    assert pd.to_datetime(test.start_time_utc, utc=True).max() < pd.Timestamp("2026-11-06T01:03:00Z")
    m = M.fit(tr, tr.reg_h.to_numpy(), tr.reg_a.to_numpy(), (tr.home_score > tr.away_score).to_numpy())
    pg = pgoals.reindex(columns=[1, 2, 3], fill_value=0)
    byp = [pg.loc[(gid, ih)].to_numpy() for gid in tr.game_id for ih in (True, False) if (gid, ih) in pg.index]
    shares = BD.fit_period_shares(byp)
    # ---- league rates on training seasons only
    bt = bx[bx.season < TEST]
    sk, gl = bt[bt.group != "goalies"], bt[bt.group == "goalies"]
    gtot, atot = float(sk.goals.sum()), float(sk.assists.sum())
    mr = atot / gtot
    p0 = 0.10
    p2 = float(np.clip(mr - (1 - p0), 0.0, 1 - p0))
    p1 = 1 - p0 - p2
    lg = PL.LeagueRates(shooting_pct=gtot / float(sk.sog.sum()), shots_per_min=float(sk.sog.sum()) / (float(sk.toi_s.sum()) / 60), assists_per_min=atot / (float(sk.toi_s.sum()) / 60),
                        assist_split=(p0, p1, p2), save_pct=float(gl.saves.sum()) / float(gl.shots_against.sum()), p_unconfirmed_starts=0.8,
                        pp_goal_share=float(sk.pp_goals.sum()) / gtot)
    # ---- point-in-time player tables
    start = pd.concat([fr[["game_id", "start"]], tr[["game_id", "start"]]]).drop_duplicates("game_id").set_index("game_id").start
    bx = bx[bx.game_id.isin(start.index)].copy()
    bx["start"] = bx.game_id.map(start)
    bx = bx.sort_values(["start", "game_id"]).reset_index(drop=True)
    for c in ("goals", "sog", "assists", "toi_s", "saves", "shots_against"):
        bx[f"c_{c}"] = bx.groupby("player_id")[c].cumsum() - bx[c]
    bx["gid"] = bx.game_id.astype("int64")
    skat = bx[bx.group != "goalies"]
    gk = bx[bx.group == "goalies"]
    by_team_sk = {t: d for t, d in skat.groupby("team_id")}
    by_team_gk = {t: d for t, d in gk.groupby("team_id")}
    realised = {(r.gid, str(r.player_id)): (float(r.goals), float(r.assists)) for r in skat.itertuples()}
    sel = test if not limit else test.iloc[:: max(1, len(test) // limit)][:limit]
    games, skipped = [], defaultdict(int)
    for i, row in sel.iterrows():
        r1 = sel.loc[[i]]
        tip = pd.Timestamp(row.start_time_utc).tz_convert("UTC") if pd.Timestamp(row.start_time_utc).tzinfo else pd.Timestamp(row.start_time_utc, tz="UTC")
        as_of = (tip - pd.Timedelta(hours=1)).to_pydatetime()
        gid = int(row.game_id)
        d = BD.emit_game_draws(m, r1, game_id=str(gid), as_of=as_of, features_as_of=(tip - pd.Timedelta(hours=3)).to_pydatetime(), n=n_draws, seed=gid % 1_000_003,
                               period_shares=shares, period_shares_source="measured_train_2022_24", fit_id="fit_2022_24")
        sides, ok = {}, True
        for side, tid in (("home", int(row.home_team_id)), ("away", int(row.away_team_id))):
            td = by_team_sk[tid]
            prior = td[td.start < row.start]
            last = sorted(prior.game_id.unique(), key=lambda g: start[g])[-LAST:]
            pl = prior[prior.game_id.isin(last)]
            agg = pl.groupby("player_id").agg(n=("toi_s", "size"), toi=("toi_s", "mean"))
            agg = agg[agg.n >= 3].sort_values("toi", ascending=False).head(18)
            if len(agg) < 12:
                ok = False
                break
            lastrow = pl.sort_values("start").groupby("player_id").tail(1).set_index("player_id")
            top = agg.toi.rank(ascending=False) <= 12
            ppw = (agg.toi ** 2 * top)
            ppw = ppw / ppw.sum()
            evw = agg.toi / agg.toi.sum()
            skaters = []
            for pid in agg.index:
                lr = lastrow.loc[pid]
                skaters.append(PL.Skater(str(pid), float(evw[pid]), float(ppw[pid]), float(lr.c_goals + lr.goals), float(lr.c_sog + lr.sog), float(lr.c_assists + lr.assists), float((lr.c_toi_s + lr.toi_s) / 60)))
            gd = by_team_gk.get(tid)
            gprior = gd[gd.start < row.start] if gd is not None else None
            if gprior is None or gprior.empty:
                ok = False
                break
            glast = gprior.sort_values("start").tail(10)
            goalies = []
            for pid, gg in glast.groupby("player_id"):
                lr = gprior[gprior.player_id == pid].sort_values("start").iloc[-1]
                goalies.append(PL.Goalie(str(pid), "", float(lr.c_saves + lr.saves), float(lr.c_shots_against + lr.shots_against), float((gg.starter == True).sum())))
            sides[side] = (skaters, goalies)
        if not ok:
            skipped["lineup"] += 1
            continue
        try:
            pp = {"home": PL.pp_share_from_row(row, "h"), "away": PL.pp_share_from_row(row, "a")}
        except Exception:
            pp = None
        pgm = {s: pgoals.loc[(gid, s == "home")].reindex([1, 2, 3], fill_value=0).to_numpy() if (gid, s == "home") in pgoals.index else np.zeros(3) for s in ("home", "away")}
        rates = d.inputs_stamp["rates"]
        games.append(dict(gid=gid, d0=d, skaters={s: v[0] for s, v in sides.items()}, goalies={s: v[1] for s, v in sides.items()}, lam={"home": rates["lam_h"], "away": rates["lam_a"]},
                          pp=pp, real_sk={s: {sk.pid: realised[(gid, sk.pid)] for sk in sides[s][0] if (gid, sk.pid) in realised} for s in sides},
                          real_period=pgm, real_reg={"home": float(row.reg_h), "away": float(row.reg_a)}, split="test", tip=str(tip)))
    flags = dict(assist_split_p0_fixed=p0, assist_per_goal=mr, pp_share="toi^2 heuristic, top-12 by toi", period_shares=list(map(float, shares)), lineup="expected (last-10 box lines), DNP legs dropped")
    return dict(league=lg, games=games, skipped=dict(skipped), flags=flags, n_test_frame=len(test))
