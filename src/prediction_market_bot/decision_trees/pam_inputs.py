"""W138.2: the NHL provider for the PAM candidate split (H-DEPTH-PAM-8): ``pam_inputs(row) -> {"goalies": [home_id, away_id], "danger_mix": float}``.

Plugs into ``FilterSupply(pam_inputs=...)``; ``filter_supply.default_supply`` wires it. It returns None for every sport but NHL and for every
NHL series that has no PAM cell, so one callable serves NBA and NHL. It prices nothing, sizes nothing and reads no outcome.

Point in time, from the bot's own NHL event store (``games_<season>`` + ``box_players_<season>``; never a Muse file). For the game a row is
about, a team's *previous games* are those with ``game_date_et`` strictly before the game's date AND started at least ``FINISHED_AFTER_H``
hours before the row's own ``ts_utc`` (a game still in progress when the row was logged was not known then). From those:

  goalie   the most-played of the team's last 10 prior starters, by the SAME rule as ``nhl_depth.expected_goalie`` (that function is
           called, not copied), kept as the NHL player id because ``pam_splits`` keys by id. EXPECTED, not confirmed: it is the prior's
           modal starter, so a backup start or a late scratch shows up as a wrong leaf, never as unknown.
  mix      per team, the team's TOP-12 FORWARDS BY TOI IN ITS PREVIOUS GAME, their ``danger_share`` from the PIT archetype record as of the
           game date, weighted by the record's window volume (``extra.volume``, seconds of TOI in the fit window); game mix = mean of the
           two teams' mixes. EXPECTED (the previous game's lineup, not tonight's). A team needs ``MIN_FWD_COVERED`` of its 12 with a record.

A missing input is ``None`` (the goalie id, or the mix): ``PamSplits.goalie_danger_leaf`` then returns the explicit string ``unknown``,
a counted outcome and never a scored leaf. The store loads lazily on the first NHL row of a registered series, only the two newest
seasons and only the columns read here (box memory), and reloads when a store file changes. Flag: the provider is only reached when
``PM_PAM_SPLITS`` is on (``FilterSupply._with_pam``); called directly with the flag off it returns None without touching the store.
"""
from __future__ import annotations

import glob
import os
from datetime import timedelta
from typing import Optional

from prediction_market_bot.decision_trees import pam_splits as ps
from prediction_market_bot.decision_trees.filter_supply import nhl_game_id, nhl_store_dir, parse_ts
from prediction_market_bot.decision_trees.filters.nhl_depth import expected_goalie

TOP_FWD = 12            # PREREG: the team's top 12 forwards
MIN_FWD_COVERED = 6     # of the 12, how many need a PIT record with a danger share before a team mix exists (else unknown)
LAST_N = 10             # expected_goalie's window (applied inside expected_goalie)
FINISHED_AFTER_H = 4.0  # a game started less than this long before the row had not finished when the row was logged
_STATE: dict = {}


def _dict_of(v):
    return v if isinstance(v, dict) else {}


def _load(store: str):
    """{games, look, by_team, starters, fwds} from the two newest seasons' parquet files; None when the store is unusable."""
    import pandas as pd
    from prediction_market_bot.c1_signal_ingestion.nhl_event_store import store_seasons
    files = sorted(glob.glob(os.path.join(store, "*.parquet")))
    key = (os.path.abspath(store), max([os.path.getmtime(f) for f in files] or [0]))
    if _STATE.get("key") == key:
        return _STATE["v"]
    games, boxes = [], []
    for y in store_seasons():
        pg, pb = os.path.join(store, f"games_{y}.parquet"), os.path.join(store, f"box_players_{y}.parquet")
        if os.path.exists(pg) and os.path.exists(pb):
            games.append(pd.read_parquet(pg, columns=["game_id", "game_date_et", "start_time_utc", "home", "away", "home_team_id", "away_team_id"]))
            boxes.append(pd.read_parquet(pb, columns=["game_id", "team_id", "player_id", "group", "toi_s", "starter"]))
    v = None
    if games and boxes:
        g = pd.concat(games, ignore_index=True).drop_duplicates("game_id", keep="last")
        b = pd.concat(boxes, ignore_index=True)
        b = b[b["group"].isin(("goalies", "forwards"))].drop_duplicates(["game_id", "team_id", "player_id"], keep="last")
        b = b.assign(toi_s=pd.to_numeric(b["toi_s"], errors="coerce").fillna(0))
        played = set(b["game_id"].unique())            # the schedule also lists games not yet played: no box score, no history
        g = g[g["game_id"].isin(played)]
        starters, fwds = {}, {}
        gl = b[b["group"] == "goalies"].assign(_s=lambda d: (d["starter"] == True).astype(int))  # noqa: E712
        for (gid, tid), grp in gl.sort_values(["_s", "toi_s", "player_id"], ascending=[False, False, True]).groupby(["game_id", "team_id"], sort=False):
            starters[(int(gid), int(tid))] = str(int(grp.iloc[0]["player_id"]))   # flagged starter, else the most TOI (same as nhl_depth)
        fw = b[b["group"] == "forwards"].sort_values(["game_id", "team_id", "toi_s", "player_id"], ascending=[True, True, False, True])
        for (gid, tid), grp in fw.groupby(["game_id", "team_id"], sort=False):
            fwds[(int(gid), int(tid))] = [(str(int(p)), float(t)) for p, t in zip(grp["player_id"].head(TOP_FWD), grp["toi_s"].head(TOP_FWD))]
        by_team: dict = {}
        for r in g.sort_values(["start_time_utc", "game_id"]).itertuples():
            for tid in (r.home_team_id, r.away_team_id):
                by_team.setdefault(int(tid), []).append((str(r.game_date_et), parse_ts(r.start_time_utc), int(r.game_id)))
        allg = pd.concat(games, ignore_index=True).drop_duplicates("game_id", keep="last")   # includes games not yet played (the one being priced)
        v = {"look": {(str(r.game_date_et), r.away, r.home): int(r.game_id) for r in allg.itertuples()},
             "teams": {int(r.game_id): (int(r.home_team_id), int(r.away_team_id), str(r.game_date_et)) for r in allg.itertuples()},
             "by_team": by_team, "starters": starters, "fwds": fwds}
    _STATE.clear()
    _STATE.update(key=key, v=v)
    return v


def _prior_games(st: dict, team_id: int, day: str, row_ts):
    cutoff = row_ts - timedelta(hours=FINISHED_AFTER_H)
    return [(d, t, gid) for d, t, gid in st["by_team"].get(team_id, []) if d < day and t <= cutoff and (gid, team_id) in st["starters"]]


def team_goalie(st: dict, team_id: int, day: str, row_ts) -> Optional[str]:
    """Expected starter's NHL id (string): the modal goalie of the last 10 prior starters, ``nhl_depth.expected_goalie``'s rule."""
    prior = [st["starters"][(gid, team_id)] for _d, _t, gid in _prior_games(st, team_id, day, row_ts)]
    return expected_goalie(prior) or None


def team_danger(st: dict, engine, team_id: int, day: str, row_ts) -> Optional[float]:
    """Volume-weighted mean ``danger_share`` of the team's previous game's top-12 forwards (PIT records as of ``day``), or None."""
    prior = _prior_games(st, team_id, day, row_ts)
    if not prior or engine is None:
        return None
    from datetime import date
    as_of = date.fromisoformat(day)
    num = den = n = 0
    for pid, _toi in st["fwds"].get((prior[-1][2], team_id), ()):
        r = engine.record_as_of(pid, as_of)
        ex = _dict_of(getattr(r, "extra", None)) if r is not None else {}
        ds, vol = _dict_of(ex.get("profile")).get("danger_share"), ex.get("volume")
        if ds is None or not vol or float(vol) <= 0:
            continue
        num += float(ds) * float(vol)
        den += float(vol)
        n += 1
    return num / den if n >= MIN_FWD_COVERED and den > 0 else None


def pam_inputs(row: dict, store: Optional[str] = None, engine=None) -> Optional[dict]:
    """{"goalies": [home_id|None, away_id|None], "danger_mix": float|None} for an NHL row on a series with a PAM cell, else None.
    ``store`` / ``engine`` are injection points for tests (store directory; a ``PamSplits``)."""
    try:
        if str(row.get("sport", "")).upper() != "NHL":
            return None
        if str(row.get("event_ticker", "")).split("-")[0] not in ps.PAM_CELLS.get("NHL", {}):
            return None
        if engine is None and not ps.enabled():
            return None                                   # flag off: the store is never touched
        st = _load(store or nhl_store_dir())
        gid = nhl_game_id(str(row.get("event_ticker") or ""), st["look"]) if st else None
        none = {"goalies": [None, None], "danger_mix": None}
        if gid is None:
            return none
        home, away, day = st["teams"][gid]
        ts = parse_ts(row["ts_utc"])
        eng = engine if engine is not None else ps.load_pit_cached("nhl")
        mixes = [team_danger(st, eng, t, day, ts) for t in (home, away)]
        return {"goalies": [team_goalie(st, home, day, ts), team_goalie(st, away, day, ts)],
                "danger_mix": None if None in mixes else (mixes[0] + mixes[1]) / 2.0}
    except Exception:  # noqa: BLE001 - a provider never blocks a shadow row; no inputs = an explicit unknown leaf
        return None
