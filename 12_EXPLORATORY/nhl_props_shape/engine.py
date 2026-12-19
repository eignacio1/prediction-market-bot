"""W164.4 engine columns for NHL player ladders: the W163.5 inputs (frozen fit ``models/nhl_engine_board_v1.json``, ``UpcomingRows.row_for`` at each game's
as_of = tip - 1 h) + the W160.4 skater layer (``player_layer_v1``), reweighted by the game's own main ML / spread / total quotes (``board_draws.anchor``).

POINT IN TIME. Features: ``row_for`` reads only games finished (start + 4 h) by as_of. Lineup: the team's last 10 box lines before as_of (expected lineup, the
161.4 recipe: >= 3 games in them, top 18 by mean TOI, EV share = TOI share, PP share = TOI^2 over the top 12), cumulative skater counts through earlier games.
League rates: seasons 2021-2024 only. GOALIE: the previous-starter proxy for EVERY game here: the vendored Muse goalie snapshots start 2026-11-10, after
every game in this sample, so no game has a named starter (``inputs_stamp['goalie']['snapshot_at_utc']`` is None for all; counted in the result).
FIT LEAKAGE: the frozen fit's window is 2022-2025 (store seasons <= 2025 = through 2025-26), so for 2025-26 games the 20 GLM coefficients saw the game
they price; for 2026-27 games (store season 2026) the fit is clean. The result tables carry the 2026-27 subset on its own.
STORE FRESHNESS: the local store ends 2026-11-02; a game whose as_of is later than that + 24 h gets no engine column (``store_stale``)."""
import os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ppl  # noqa: E402,F401
from prediction_market_bot.board_draws import anchor as A, quotes as Q  # noqa: E402
from prediction_market_bot.nhl_engine import board_draws_v1 as BD, player_layer_v1 as PL  # noqa: E402
from prediction_market_bot.nhl_engine import frozen as FZ  # noqa: E402

REPO = Path(HERE).parents[1]
STORE = os.environ.get("NHL_STORE", "/Users/earlignacio/Documents/Claude/Projects/Prediction Markets/exp_output/NHL_EVENTS")
LAST, N_DRAWS = 10, 10000
MUSE = os.environ.get("NHL_MUSE_DIR", str(REPO / "qualitative_data" / "archive_vendor" / "snapshots" / "live" / "nhl"))
INV = {v: k for k, v in FZ.KALSHI_TO_STORE.items()}


class Engine:
    def __init__(self, root=STORE, n=N_DRAWS):
        self.n = n
        self.fz = FZ.load_frozen(REPO / "models" / "nhl_engine_board_v1.json")
        self.up = FZ.UpcomingRows(root, self.fz, seasons=[2025, 2026])
        g = pd.concat([pd.read_parquet(f"{root}/games_{s}.parquet", columns=["game_id", "start_time_utc", "game_state"]) for s in range(2021, 2027)])
        g["game_id"] = g.game_id.astype("int64")
        start = pd.to_datetime(g.set_index("game_id").start_time_utc, utc=True)
        self.through = pd.to_datetime(g[g.game_state == "OFF"].start_time_utc, utc=True).max().to_pydatetime()
        bx = pd.concat([pd.read_parquet(f"{root}/box_players_{s}.parquet") for s in range(2021, 2027)], ignore_index=True)
        bx["start"] = bx.game_id.astype("int64").map(start)
        bt = bx[bx.season < 2025]
        sk, gl = bt[bt.group != "goalies"], bt[bt.group == "goalies"]
        gt, at = float(sk.goals.sum()), float(sk.assists.sum()); p0 = 0.10
        p2 = float(np.clip(at / gt - (1 - p0), 0.0, 1 - p0))
        self.league = PL.LeagueRates(shooting_pct=gt / float(sk.sog.sum()), shots_per_min=float(sk.sog.sum()) / (float(sk.toi_s.sum()) / 60), assists_per_min=at / (float(sk.toi_s.sum()) / 60),
                                     assist_split=(p0, 1 - p0 - p2, p2), save_pct=float(gl.saves.sum()) / float(gl.shots_against.sum()), p_unconfirmed_starts=0.8,
                                     pp_goal_share=float(sk.pp_goals.sum()) / gt)
        bx = bx.sort_values(["start", "game_id"]).reset_index(drop=True)
        for c in ("goals", "sog", "assists", "toi_s", "saves", "shots_against"):
            bx[f"c_{c}"] = bx.groupby("player_id")[c].cumsum() - bx[c]
        self.sk = {t: d for t, d in bx[bx.group != "goalies"].groupby("team_id")}
        self.gk = {t: d for t, d in bx[bx.group == "goalies"].groupby("team_id")}
        self.start = start
        self.ros = {s: pd.read_parquet(f"{root}/rosters_{s}.parquet") for s in (2025, 2026)}
        self.shares = tuple(self.fz.period_shares)

    def _muse(self, date):
        """The vendored Muse goalie snapshot rows of one day (``starter_from_snapshot`` drops any row stamped after as_of). [] when the day has no file."""
        import json
        p = Path(MUSE) / f"goalies-{date}.jsonl"
        return [json.loads(x) for x in open(p) if x.strip()] if p.exists() else []

    def _lineup(self, tid, cut):
        td = self.sk.get(tid)
        prior = td[td.start + pd.Timedelta(hours=4) <= pd.Timestamp(cut)]
        last = sorted(prior.game_id.unique(), key=lambda g: self.start[g])[-LAST:]
        pl = prior[prior.game_id.isin(last)]
        agg = pl.groupby("player_id").agg(n=("toi_s", "size"), toi=("toi_s", "mean"))
        agg = agg[agg.n >= 3].sort_values("toi", ascending=False).head(18)
        if len(agg) < 12:
            return None
        lastrow = pl.sort_values("start").groupby("player_id").tail(1).set_index("player_id")
        ppw = agg.toi ** 2 * (agg.toi.rank(ascending=False) <= 12)
        ppw, evw = ppw / ppw.sum(), agg.toi / agg.toi.sum()
        sks = []
        for pid in agg.index:
            lr = lastrow.loc[pid]
            sks.append(PL.Skater(str(pid), float(evw[pid]), float(ppw[pid]), float(lr.c_goals + lr.goals), float(lr.c_sog + lr.sog), float(lr.c_assists + lr.assists), float((lr.c_toi_s + lr.toi_s) / 60)))
        gd = self.gk.get(tid)
        gp = gd[gd.start + pd.Timedelta(hours=4) <= pd.Timestamp(cut)] if gd is not None else None
        if gp is None or gp.empty:
            return None
        gls = []
        for pid, gg in gp.sort_values("start").tail(LAST).groupby("player_id"):
            lr = gp[gp.player_id == pid].sort_values("start").iloc[-1]
            gls.append(PL.Goalie(str(pid), "", float(lr.c_saves + lr.saves), float(lr.c_shots_against + lr.shots_against), float((gg.starter == True).sum())))  # noqa: E712
        return sks, gls

    def draws(self, rec):
        """(GameDraws with players, anchor result, info) or (None, None, reason)."""
        tip = datetime.strptime(rec["tip"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        as_of = tip - timedelta(hours=1)
        if as_of > self.through + timedelta(hours=24):
            return None, None, "store_stale"
        suf = rec["suffix"]
        gm = self.up.schedule
        m = gm[gm.game_id.astype("int64") == int(rec["gid"])]
        if not len(m):
            return None, None, "not_in_store"
        game = m.iloc[0]
        try:
            row, feat_asof = self.up.row_for(game, as_of, tip)
        except LookupError as e:
            return None, None, f"row:{e}"
        sides = {}
        for side in ("home", "away"):
            lu = self._lineup(int(game[f"{side}_team_id"]), as_of)
            if lu is None:
                return None, None, "lineup"
            sides[side] = lu
        gid = int(rec["gid"])
        date = datetime.strptime(suf[:7], "%y%b%d").strftime("%Y-%m-%d")
        snap_rows = self._muse(date)
        d = BD.emit_game_draws(self.fz.fit, row, game_id=f"nhl:{suf}", as_of=as_of, features_as_of=feat_asof, n=self.n, seed=gid % 1_000_003,
                               snapshot_rows=snap_rows, snapshot_key=f"{game['home']}-{game['away']}-{date}",
                               gsax_by_goalie=self.up.goalie_gsax(as_of) if snap_rows else None,
                               period_shares=self.shares, period_shares_source="frozen_artifact", fit_id=self.fz.fit_id)
        pp = {"home": PL.pp_share_from_row(row.iloc[0], "h"), "away": PL.pp_share_from_row(row.iloc[0], "a")}
        r = d.inputs_stamp["rates"]
        d = PL.add_player_layer(d, skaters={s: v[0] for s, v in sides.items()}, goalies={s: v[1] for s, v in sides.items()}, league=self.league,
                                lam={"home": r["lam_h"], "away": r["lam_a"]}, pp_goal_share=pp, seed=gid % 1_000_003)
        mq = [Q.Quote(x["ticker"], x["bid"], x["ask"], x["ts"], None, "kalshi_candles") for x in rec["main"]]
        sm = A.select_main(mq, d)
        res = A.anchor(d, sm["ml"] + sm["spread"] + sm["total"], decision_ts=rec["decision"], ess_floor=A.default_ess_floor(d.n), max_age_s=Q.DEFAULT_MAX_AGE_S)
        ros = self.ros[int(game["season"])]
        ros = ros[ros.game_id.astype("int64") == gid]
        pid_of = {}
        for x in ros.itertuples():
            pid_of[("home" if x.is_home else "away", int(x.sweater))] = (str(x.player_id), str(x.last))
        return d, res, dict(pid_of=pid_of, snapshot_at_utc=d.inputs_stamp["goalie"]["snapshot_at_utc"], goalie_rate_source=d.inputs_stamp["goalie"]["rate_source"], snapshot_day_file=bool(snap_rows), features_as_of=d.inputs_stamp["game_features"]["timestamp"],
                            lam_h=r["lam_h"], lam_a=r["lam_a"], anchor_status=res.status, ess=float(res.ess))

    @staticmethod
    def player_x(d, info, side, jersey, stat, kalshi_name):
        if jersey is None or not str(jersey).isdigit():
            return None, "no_jersey"
        v = info["pid_of"].get((side, int(jersey)))
        if v is None:
            return None, "jersey_not_on_roster"
        pid, last = v
        norm = "".join(ch for ch in last.upper() if ch.isalpha())
        if kalshi_name[1:] and not norm.startswith(kalshi_name[1:6]) and not kalshi_name[1:].startswith(norm[:5]):
            return None, "name_mismatch"
        x = d.players.get((side, pid, stat))
        return (x, "ok") if x is not None else (None, "player_not_in_draws")
