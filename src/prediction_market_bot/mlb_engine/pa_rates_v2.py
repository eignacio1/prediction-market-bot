"""W181.8 plate-appearance rates, version 2, and the scenario simulator. Challenger code: imports the engine, edits none of it.

Three rate changes to `pa_model` (12_EXPLORATORY/mlb_181/SPEC.md):
  (a) times through the order: a factor per outcome class for the starter's 1st, 2nd and 3rd-plus time;
  (b) the league level of the last 30 days (earlier days only) in place of the fit seasons' level;
  (c) shrinkage constants per outcome class, batter and pitcher.
The starter's expected batters faced also weights the last three starts (`RateHistory.matchups`).
Every count, hand and level is read from days STRICTLY before the date asked.

`simulate_scenarios` is `player_trips.simulate_players` with two more axes: a scenario (one drawn lineup and starter per side) and
a rate layer per time through the order. With one scenario and equal starter layers it returns the same numbers draw for draw."""
from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from prediction_market_bot.mlb_engine import pa_model as pm
from prediction_market_bot.mlb_engine.lineup_aware import BF_START0, K_START, asof_prior
from prediction_market_bot.mlb_engine.player_trips import margin_bucket
from prediction_market_bot.mlb_engine.sim import BF_MAX, BF_MIN, BF_SD, MAX_INNINGS
from prediction_market_bot.mlb_engine.team_form_mlb import END, MAXR

NC = pm.NC
_TB = np.array([0, 0, 1, 2, 3, 4, 0])
LG_DAYS = 30
LG_PRIOR = 5000.0
GRID = (50.0, 100.0, 150.0, 250.0, 400.0, 700.0, 1200.0)


class RateHistory:
    """Everything a matchup needs, built once; each lookup reads days before its own date only."""

    def __init__(self, pa: pd.DataFrame, games: pd.DataFrame):
        d = pm.prep(pa)
        self.counts = pm.PAHistory(pa, games)        # only its cumulative count tables are read (bat, pit, pen, start)
        start = self.counts.start
        back = start.groupby("pitcher")[["bf", "starts"]].shift(3).fillna(0.0)
        self.start = start.assign(bf3=start.bf - back.bf, n3=start.starts - back.starts)     # the last three starts
        sides = pd.concat([d.assign(k=d.batter.astype("int64") * 3 + d.th), d.assign(k=d.batter.astype("int64") * 3 + 2)])
        g = sides.groupby(["k", "game_date"]).agg(n=("sh", "size"), right=("sh", "sum")).reset_index().sort_values(["k", "game_date"])
        g[["n", "right"]] = g.groupby("k")[["n", "right"]].cumsum()
        self.sides = g
        first = pa.assign(r=(pa.p_throws == "R").astype(int)).sort_values(["pitcher", "game_date"]).groupby("pitcher").first()
        self.first_throw = {int(k): (dt, int(r)) for k, dt, r in zip(first.index, first.game_date, first.r)}
        daily = d.groupby(["game_date", "cls"]).size().unstack(fill_value=0).reindex(columns=range(NC), fill_value=0).sort_index()
        self.days = daily.index.to_numpy()
        self.cum_days = np.vstack([np.zeros(NC), daily.to_numpy().cumsum(0)])

    def level(self, dates: np.ndarray, base: np.ndarray) -> np.ndarray:
        """(n, class) league class rates of the LG_DAYS before each date, shrunk toward `base` by LG_PRIOR PA."""
        dates = np.asarray(dates, dtype="datetime64[ns]")
        hi = np.searchsorted(self.days, dates)
        lo = np.searchsorted(self.days, dates - np.timedelta64(LG_DAYS, "D"))
        c = self.cum_days[hi] - self.cum_days[lo]
        return (c + LG_PRIOR * base) / (c.sum(1, keepdims=True) + LG_PRIOR)

    def throws(self, pitchers, dates) -> np.ndarray:
        out = np.ones(len(pitchers), dtype=np.int64)
        for i, (p, dt) in enumerate(zip(pitchers, dates)):
            hit = self.first_throw.get(int(p))
            if hit is not None and hit[0] < dt:
                out[i] = hit[1]
        return out

    def stands(self, batters: np.ndarray, th: np.ndarray, dates: np.ndarray) -> np.ndarray:
        """1 = bats right against that hand: his side on earlier days against it, else against anyone, else right."""
        out = None
        for hand in (th, np.full(len(th), 2)):
            left = pd.DataFrame({"k": batters * 3 + hand, "game_date": dates})
            m = asof_prior(left, self.sides, "k")
            share = (m["right"] / m["n"]).to_numpy()
            out = share if out is None else np.where(np.isnan(out), share, out)
        return np.where(np.isnan(out), 1, out >= 0.5).astype(np.int64)

    def matchups(self, batters, pitchers, fields, dates) -> dict:
        """Counts for each (batter, opposing starter, fielding team, date): the raw material of both rate layers."""
        batters = np.asarray(batters, dtype=np.int64)
        pitchers = np.asarray(pitchers, dtype=np.int64)
        dates = np.asarray(dates, dtype="datetime64[ns]")
        th = self.throws(pitchers, pd.DatetimeIndex(dates))
        sh = self.stands(batters, th, dates)
        r = pd.DataFrame({"game_date": dates, "fld": np.asarray(fields, dtype=object), "kh_bat": batters * 2 + th,
                          "kh_batL": batters * 2, "kh_batR": batters * 2 + 1, "kh_pit": pitchers * 2 + sh})
        get = lambda cum, key, lkey: pm._counts(r, cum, key, lkey)        # noqa: E731
        sc = asof_prior(pd.DataFrame({"pitcher": pitchers, "game_date": dates}), self.start, "pitcher")
        eng = (sc["bf"].fillna(0.0) + K_START * BF_START0) / (sc["starts"].fillna(0.0) + K_START)     # pa_model's length
        return {"sh": sh, "th": th, "dates": dates, "bf_engine": eng.to_numpy(),
                "b": get(self.counts.bat, "kh", "kh_bat"),
                "b_pen": pm.PEN_R_SHARE * get(self.counts.bat, "kh", "kh_batR")
                + (1 - pm.PEN_R_SHARE) * get(self.counts.bat, "kh", "kh_batL"),
                "p": get(self.counts.pit, "kh", "kh_pit"),
                "pen": get(self.counts.pen, "fld", "fld"),
                # length of start: the last three starts shrunk toward the engine's figure (lower error on 2025)
                "bf_mean": ((sc["bf3"].fillna(0.0) + K_START * eng) / (sc["n3"].fillna(0.0) + K_START)).to_numpy()}


def league_now(hist: RateHistory, m: dict, league: np.ndarray, base: np.ndarray, recent: bool = True):
    """(starter league, bullpen league) rows for each matchup; `recent` False keeps the fit seasons' level."""
    st = league[m["sh"], m["th"]]
    pen = pm.PEN_R_SHARE * league[m["sh"], 1] + (1 - pm.PEN_R_SHARE) * league[m["sh"], 0]
    if recent:
        ratio = hist.level(m["dates"], base) / base
        st, pen = st * ratio, pen * ratio
        st, pen = st / st.sum(1, keepdims=True), pen / pen.sum(1, keepdims=True)
    return st, pen


def starter_rates(hist: RateHistory, m: dict, params: dict) -> np.ndarray:
    lg, _ = league_now(hist, m, np.asarray(params["league"]), np.asarray(params["base"]), params.get("recent", True))
    return pm.combine(m["b"], m["p"], lg, k_b=np.asarray(params["k_bat"]), k_p=np.asarray(params["k_pit"]))


def rate_layers(hist: RateHistory, m: dict, params: dict) -> np.ndarray:
    """(n, 4, class): the starter's 1st, 2nd and 3rd-plus time through, then the bullpen."""
    _, lg_pen = league_now(hist, m, np.asarray(params["league"]), np.asarray(params["base"]), params.get("recent", True))
    pen = pm.combine(m["b_pen"], m["pen"], lg_pen, k_b=np.asarray(params["k_bat"]), k_p=pm.K_PEN)
    st = starter_rates(hist, m, params)[:, None, :] * np.asarray(params["tto"])[None, :, :]
    out = np.concatenate([st, pen[:, None, :]], axis=1)
    return out / out.sum(-1, keepdims=True)


def log_loss(P: np.ndarray, cls: np.ndarray) -> np.ndarray:
    return -np.log(np.clip(P[np.arange(len(cls)), cls], 1e-9, None))


def fit_constants(m: dict, cls: np.ndarray, lg: np.ndarray, passes: int = 3):
    """Per-class batter and pitcher constants from GRID, one at a time (both start at the engine's), lowest mean log loss."""
    k = {"b": np.full(NC, pm.K_B), "p": np.full(NC, pm.K_P)}
    score = lambda: float(log_loss(pm.combine(m["b"], m["p"], lg, k_b=k["b"], k_p=k["p"]), cls).mean())  # noqa: E731
    best = score()
    for _ in range(passes):
        for side in ("p", "b"):
            for c in range(NC):
                keep = k[side][c]
                for v in GRID:
                    k[side][c] = v
                    s = score()
                    if s < best - 1e-9:
                        best, keep = s, v
                k[side][c] = keep
    return k["b"], k["p"], best


def times_through(pa_prepped: pd.DataFrame, games: pd.DataFrame):
    """(prepped PA thrown by a starter, layer 0..2 for each) from the batters he had already faced that game."""
    st = pd.concat([games[["game_pk", "home_starter"]].rename(columns={"home_starter": "pitcher"}),
                    games[["game_pk", "away_starter"]].rename(columns={"away_starter": "pitcher"})])
    d = pa_prepped.merge(st, on=["game_pk", "pitcher"]).sort_values(["game_pk", "pitcher", "at_bat_number"])
    return d, np.minimum(d.groupby(["game_pk", "pitcher"]).cumcount().to_numpy() // 9, 2)


def fit_tto(expected: np.ndarray, cls: np.ndarray, layer: np.ndarray) -> np.ndarray:
    """(3, class): observed over expected class counts by time through, scaled to average one over the starter PA."""
    f = np.array([np.bincount(cls[layer == t], minlength=NC) / expected[layer == t].sum(0) for t in range(3)])
    share = np.bincount(layer, minlength=3) / len(layer)
    return f / (share @ f)[None, :]


def simulate_scenarios(P: np.ndarray, bf_mean: np.ndarray, cum_t: np.ndarray, n: int, seed: int = 0,
                       removal: Optional[np.ndarray] = None, scn: Optional[np.ndarray] = None) -> dict:
    """P[scenario, bat_side, layer, slot, class] (layers: three times through, then bullpen), bf_mean[scenario, bat_side],
    scn[n] the scenario of each draw (all 0 if None). Outputs as `simulate_players`; batter arrays are by batting spot."""
    rng = np.random.default_rng(seed)
    rng_rm = np.random.default_rng(seed + 7_000_000_000)
    scn = np.zeros(n, np.int64) if scn is None else scn
    cum = np.cumsum(P, axis=-1)
    cum[..., -1] = 1.0
    bf_lim = np.clip(np.rint(rng.normal(bf_mean[scn], BF_SD, size=(n, 2))), BF_MIN, BF_MAX)
    ptr, pas = np.zeros((n, 2), np.int64), np.zeros((n, 2), np.int64)
    runs, f5 = np.zeros((n, 2), np.int64), np.zeros((n, 2), np.int64)
    done, innings = np.zeros(n, bool), np.zeros(n, np.int64)
    inside = np.ones((n, 2, 9), bool)
    stat = {k: np.zeros((n, 2, 9), np.int16) for k in ("pa", "pa_all", "hits", "tb", "hrs", "ks")}
    for inn in range(1, MAX_INNINGS + 1):
        for s in (0, 1):
            if s == 1 and inn >= 9:
                done |= ~done & (runs[:, 1] > runs[:, 0])
            idx = np.flatnonzero(~done)
            if not idx.size:
                continue
            innings[idx] = inn
            state = np.full(idx.size, 2 * 3 if inn >= 10 else 0)
            while idx.size:
                slot = ptr[idx, s]
                layer = np.where(pas[idx, s] >= bf_lim[idx, s], 3, np.minimum(pas[idx, s] // 9, 2))
                if removal is not None:
                    trip = stat["pa_all"][idx, s, slot] + 1
                    later = trip >= 2
                    q = removal[np.clip(trip, 2, 6) - 2, slot, s, margin_bucket(runs[idx, s] - runs[idx, 1 - s])]
                    gone = later & inside[idx, s, slot] & (rng_rm.random(idx.size) < q)
                    inside[idx[gone], s, slot[gone]] = False
                cls = np.minimum((rng.random(idx.size)[:, None] > cum[scn[idx], s, layer, slot]).sum(1), 6)
                out = (rng.random(idx.size)[:, None] > cum_t[state, cls]).sum(1)
                state, scored = out // MAXR, out % MAXR
                runs[idx, s] += scored
                mine = inside[idx, s, slot]
                stat["pa_all"][idx, s, slot] += 1
                stat["pa"][idx, s, slot] += mine
                stat["hits"][idx, s, slot] += mine & (cls >= 2) & (cls <= 5)
                stat["tb"][idx, s, slot] += (_TB[cls] * mine).astype(np.int16)
                stat["hrs"][idx, s, slot] += mine & (cls == 5)
                stat["ks"][idx, s, slot] += mine & (cls == 0)
                ptr[idx, s] = (slot + 1) % 9
                pas[idx, s] += 1
                on = state != END
                if s == 1 and inn >= 9:
                    on &= runs[idx, 1] <= runs[idx, 0]
                idx, state = idx[on], state[on]
        if inn == 5:
            f5 = runs.copy()
        if inn >= 9:
            done |= runs[:, 0] != runs[:, 1]
    tie, flip = runs[:, 0] == runs[:, 1], rng.random(n) < 0.5
    runs[tie & flip, 1] += 1
    runs[tie & ~flip, 0] += 1
    return {"away_runs": runs[:, 0], "home_runs": runs[:, 1], "runs_f5": f5, "innings": innings, **stat}


def price_scenarios(hist: RateHistory, params: dict, ids: np.ndarray, opp: np.ndarray, home, away, dates):
    """(P[g, scn, side, layer, slot, class], bf_mean[g, scn, side]) for ids[g, scn, side, 9] and opp[g, scn, side].
    Side 0 bats against the home team's pitchers.
    params["length"] == "engine" uses version 1's length of start in place of the last-three-starts figure. An id or starter of -1 (nobody known) prices at the league."""
    G, S = ids.shape[:2]
    fld = np.stack([home, away], axis=1)
    frame = pd.DataFrame({"b": ids.reshape(-1), "p": np.repeat(opp[..., None], 9, axis=3).reshape(-1),
                          "f": np.repeat(np.repeat(fld[:, None, :], S, axis=1)[..., None], 9, axis=3).reshape(-1),
                          "d": np.repeat(np.asarray(dates, "datetime64[ns]"), S * 18)})
    code = frame.groupby(["b", "p", "f", "d"], sort=False).ngroup().to_numpy()
    u = frame.drop_duplicates()
    m = hist.matchups(u.b, u.p, u.f, u.d)
    R = rate_layers(hist, m, params)[code].reshape(G, S, 2, 9, 4, NC).transpose(0, 1, 2, 4, 3, 5)
    bf = m["bf_engine" if params.get("length") == "engine" else "bf_mean"][code].reshape(G, S, 2, 9)[..., 0]
    return R, np.where(opp < 0, float(BF_START0), bf)


HITTER_LINES = (("h1", "hits", 1), ("h2", "hits", 2), ("tb2", "tb", 2), ("hr1", "hrs", 1), ("k1", "ks", 1))


def given_he_starts(d: dict, drawn_ids: np.ndarray, side: int, player: int):
    """(share of draws with the player in the lineup, {line: chance over those draws only}) from `simulate_scenarios`
    output and drawn_ids[draw, side, 9]. The chances are None when no draw has them."""
    where = drawn_ids[:, side] == player                            # [draw, spot]
    share = float(where.any(1).mean())
    return share, {k: (float((d[stat][:, side][where] >= at).mean()) if share else None) for k, stat, at in HITTER_LINES}


def season_params(hist: RateHistory, past: pd.DataFrame, games: pd.DataFrame, k_bat, k_pit) -> dict:
    """The fitted part of version 2 from the PA of earlier seasons (`past`), with the constants already chosen."""
    d = pm.prep(past).reset_index(drop=True)
    d["row"] = np.arange(len(d))
    params = {"league": pm.fit_league(d).tolist(), "base": (np.bincount(d.cls, minlength=NC) / len(d)).tolist(),
              "k_bat": np.asarray(k_bat, float).tolist(), "k_pit": np.asarray(k_pit, float).tolist(), "recent": True,
              "tto": np.ones((3, NC)).tolist()}
    st, layer = times_through(d, games)
    m = hist.matchups(st.batter, st.pitcher, st.fld, st.game_date)
    params["tto"] = fit_tto(starter_rates(hist, m, params), st.cls.to_numpy(), layer).tolist()
    return params
