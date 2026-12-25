"""W179.5: measured base-running and point-in-time team form for the MLB game model (new layer; engine files untouched).

Applies: (1) a (bases, outs, PA outcome) -> (bases, outs, runs) table measured from pitch data, from one PA start to the
next, so steals, wild pitches, errors and extra bases are inside it; (2) a draw loop that plays the engine's PA odds through
that table; (3) moving offence / defence ratings on expected wOBA (luck on balls in play removed), relief-arm availability,
starter recent change and missing regulars. Every rating row uses games on dates STRICTLY before its own.
Does not apply: weather, injuries, the posted lineup (the callers hand in the as-played nine), runner speed (the table is a
league average), pinch hitters.
"""
from __future__ import annotations

from typing import Dict

import numpy as np
import pandas as pd

from prediction_market_bot.mlb_engine.pa_model import classify
from prediction_market_bot.mlb_engine.sim import BF_MAX, BF_MIN, BF_SD, MAX_INNINGS

END = 24               # state = bases (1b=1, 2b=2, 3b=4) * 3 + outs; 24 = half inning over
MAXR = 5               # runs on one transition: 0..4
HALF_LIFE = 30.0       # team games; set before any score
K_TEAM = 20.0          # games of shrinkage of a team rating toward the prior-season league
HALF = ["game_pk", "inning", "inning_topbot"]


def pa_transitions(p: pd.DataFrame) -> pd.DataFrame:
    """One row per completed PA: state at its start, outcome class, state at the next PA start, runs in between."""
    p = p.sort_values(["game_pk", "at_bat_number", "pitch_number"])
    key = ["game_pk", "at_bat_number"]
    bat_top = (p.inning_topbot == "Top").to_numpy()
    p = p.assign(pre=np.where(bat_top, p.away_score, p.home_score), post=np.where(bat_top, p.post_away_score, p.post_home_score))
    first = p.drop_duplicates(key, keep="first").set_index(key)
    last = p.drop_duplicates(key, keep="last").set_index(key)
    d = first[["game_date", "inning", "inning_topbot", "pre"]].astype({"inning": int, "pre": int})
    d["state"] = ((first.on_1b.astype(int) + 2 * first.on_2b.astype(int) + 4 * first.on_3b.astype(int)) * 3
                  + first.outs_when_up.astype(int))
    d["cls"] = classify(last.events.where(last.events.notna(), "truncated_pa"))
    d["end_score"] = last.post.astype(int)
    d["home_ahead_end"] = last.post_home_score.astype(int) > last.post_away_score.astype(int)
    half_end = d.groupby(["game_pk", "inning", "inning_topbot"]).agg(h_end=("end_score", "max"), ahead=("home_ahead_end", "last"))
    d = d[d.cls.notna()].reset_index()
    g = d.groupby(HALF, sort=False)
    d["next_state"], d["next_pre"] = g.state.shift(-1), g.pre.shift(-1)
    d = d.join(half_end, on=HALF)
    d["runs"] = (d.next_pre.fillna(d.h_end) - d.pre).clip(0, MAXR - 1).astype(int)
    walk_off = d.next_state.isna() & (d.inning >= 9) & (d.inning_topbot == "Bot") & d.ahead
    d = d[~walk_off]          # a walk-off cuts the half short; it says nothing about where the runners would have gone
    d["next_state"] = d.next_state.fillna(END).astype(int)
    d["cls"] = d.cls.astype(int)
    return d[["game_pk", "game_date", "state", "cls", "next_state", "runs"]]


def transition_cum(t: pd.DataFrame) -> np.ndarray:
    """cum[state, cls, next_state * MAXR + runs]. A cell never seen falls back to the same outs' empty-base row."""
    n = np.zeros((24, 7, (END + 1) * MAXR))
    np.add.at(n, (t.state.to_numpy(), t.cls.to_numpy(), t.next_state.to_numpy() * MAXR + t.runs.to_numpy()), 1.0)
    for s in range(24):
        for c in range(7):
            if not n[s, c].sum():
                n[s, c] = n[s % 3, c]
    cum = np.cumsum(n, axis=-1) / n.sum(-1, keepdims=True)
    cum[..., -1] = 1.0
    return cum


def simulate_chain(P: np.ndarray, bf_mean: np.ndarray, cum_t: np.ndarray, n: int, seed: int = 0) -> Dict[str, np.ndarray]:
    """Same rules as `sim.simulate` (lineups, starter limit, extras, walk-off); runners move by the measured table."""
    rng = np.random.default_rng(seed)
    cum = np.cumsum(P, axis=-1)
    cum[..., -1] = 1.0
    bf_lim = np.clip(np.rint(rng.normal(bf_mean[None, :], BF_SD, size=(n, 2))), BF_MIN, BF_MAX)
    ptr, pas = np.zeros((n, 2), np.int64), np.zeros((n, 2), np.int64)
    runs, f5 = np.zeros((n, 2), np.int64), np.zeros((n, 2), np.int64)
    done = np.zeros(n, bool)
    innings = np.zeros(n, np.int64)
    for inn in range(1, MAX_INNINGS + 1):
        for s in (0, 1):
            if s == 1 and inn >= 9:
                done |= ~done & (runs[:, 1] > runs[:, 0])
            idx = np.flatnonzero(~done)
            if not idx.size:
                continue
            innings[idx] = inn
            state = np.full(idx.size, 2 * 3 if inn >= 10 else 0)     # extras: runner on second, nobody out
            while idx.size:
                slot = ptr[idx, s]
                ptype = (pas[idx, s] >= bf_lim[idx, s]).astype(np.int64)
                cls = np.minimum((rng.random(idx.size)[:, None] > cum[s][ptype, slot]).sum(1), 6)
                out = (rng.random(idx.size)[:, None] > cum_t[state, cls]).sum(1)
                state, scored = out // MAXR, out % MAXR
                runs[idx, s] += scored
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
    return {"away_runs": runs[:, 0], "home_runs": runs[:, 1], "runs_f5": f5, "innings": innings}


# ---------------------------------------------------------------- team form

def team_games(pa: pd.DataFrame) -> pd.DataFrame:
    """One row per (game, team): expected wOBA made and allowed (batted-ball quality in place of the hit result)."""
    d = pa[pa.events != "truncated_pa"].copy()
    den = pd.to_numeric(d.woba_denom, errors="coerce").fillna(0.0)
    x = pd.to_numeric(d.estimated_woba_using_speedangle, errors="coerce")
    d["xw"] = x.where(d.bb_type.notna() & x.notna(), pd.to_numeric(d.woba_value, errors="coerce")).fillna(0.0) * den
    d["den"] = den
    top = d.inning_topbot == "Top"
    d["off"], d["dfn"] = np.where(top, d.away_team, d.home_team), np.where(top, d.home_team, d.away_team)
    out = []
    for side, name in (("off", "off"), ("dfn", "def")):
        g = d.groupby([side, "game_date", "game_pk"])[["xw", "den"]].sum().reset_index().rename(columns={side: "team"})
        g[name] = g.xw / g.den.clip(lower=1)
        out.append(g[["team", "game_date", "game_pk", name]])
    return out[0].merge(out[1], on=["team", "game_date", "game_pk"])


def moving_rating(tg: pd.DataFrame, half_life: float = HALF_LIFE, k: float = K_TEAM) -> pd.DataFrame:
    """Rating BEFORE each game: decayed mean of earlier dates' (xwOBA - prior-season league), shrunk toward zero.
    A new season keeps last year's games at their decayed weight. The first season is centred on itself (warm-up)."""
    lg = tg.groupby(tg.game_date.dt.year).off.mean()
    lam = 0.5 ** (1.0 / half_life)
    rows = []
    for team, g in tg.sort_values(["team", "game_date", "game_pk"]).groupby("team", sort=False):
        num, w = np.zeros(2), 0.0
        for date, day in g.groupby("game_date", sort=False):
            r = num / (w + k)
            ref = lg.get(date.year - 1, lg.iloc[0])
            for pk in day.game_pk:
                rows.append((pk, team, r[0], r[1]))
            for made, allowed in day[["off", "def"]].to_numpy():
                num = lam * num + np.array([made - ref, allowed - ref])
                w = lam * w + 1.0
    return pd.DataFrame(rows, columns=["game_pk", "team", "r_off", "r_def"])


def pitcher_games(p: pd.DataFrame, games: pd.DataFrame) -> pd.DataFrame:
    """One row per (game, pitcher): team, started, pitches, batters faced, strikeouts, fastball speed sum and count."""
    fb = pd.to_numeric(p.release_speed, errors="coerce").where(p.is_fastball)
    q = p.assign(fbv=fb.fillna(0.0), fbn=fb.notna().astype(int),
                 team=np.where(p.inning_topbot == "Top", p.home_team, p.away_team),
                 bf=p.events.notna() & (p.events != "truncated_pa"),
                 k=p.events.isin(["strikeout", "strikeout_double_play"]))
    d = q.groupby(["game_pk", "game_date", "team", "pitcher"], as_index=False).agg(
        pitches=("bf", "size"), bf=("bf", "sum"), k=("k", "sum"), fbv=("fbv", "sum"), fbn=("fbn", "sum"))
    st = pd.concat([games[["game_pk", c]].rename(columns={c: "pitcher"}) for c in ("home_starter", "away_starter")])
    st["started"] = True
    d = d.merge(st, on=["game_pk", "pitcher"], how="left")
    d["started"] = d.started.eq(True)
    return d


def starter_change(pg: pd.DataFrame, recent: int = 3, k_bf: float = 100.0) -> pd.DataFrame:
    """Before each start: strikeout rate and fastball speed over the last `recent` starts minus everything before them."""
    rows = []
    for pid, g in pg[pg.started].sort_values(["pitcher", "game_date", "game_pk"]).groupby("pitcher", sort=False):
        a = g[["k", "bf", "fbv", "fbn"]].to_numpy(float)
        for i, pk in enumerate(g.game_pk.to_numpy()):
            old, new = a[:max(i - recent, 0)].sum(0), a[max(i - recent, 0):i].sum(0)
            if old[1] > 0 and new[1] > 0 and old[3] > 0 and new[3] > 0:
                dk = (new[0] / new[1] - old[0] / old[1]) * new[1] / (new[1] + k_bf)
                rows.append((pk, pid, dk, new[2] / new[3] - old[2] / old[3]))
            else:
                rows.append((pk, pid, 0.0, 0.0))
    return pd.DataFrame(rows, columns=["game_pk", "pitcher", "d_k", "d_velo"])


def bullpen_state(pg: pd.DataFrame, window: int = 30) -> pd.DataFrame:
    """Before each (game, team): relief pitches in the last 1 and 3 days, and how many of the four most-used relievers of
    the last `window` days are likely unavailable (threw both of the last two days, or 25+ pitches yesterday)."""
    rows = []
    for team, g in pg.groupby("team", sort=False):
        rel = g[~g.started]
        day, pid, n = rel.game_date.to_numpy(), rel.pitcher.to_numpy(), rel.pitches.to_numpy()
        for pk, date in g[["game_pk", "game_date"]].drop_duplicates().itertuples(index=False):
            ago = (np.datetime64(date) - day) / np.timedelta64(1, "D")
            m = (ago >= 1) & (ago <= window)
            top = pd.Series(pid[m]).value_counts().head(4).index
            y1, y2 = ago == 1, ago == 2
            out = sum(1 for r in top if n[y1 & (pid == r)].sum() >= 25 or ((y1 & (pid == r)).any() and (y2 & (pid == r)).any()))
            rows.append((pk, team, float(n[y1].sum()), float(n[(ago >= 1) & (ago <= 3)].sum()), float(out)))
    return pd.DataFrame(rows, columns=["game_pk", "team", "pen_1d", "pen_3d", "arms_out"])


def regulars_missing(lineups: pd.DataFrame, games: pd.DataFrame, window: int = 15) -> pd.DataFrame:
    """Before each (game, team): batters who started 60%+ of the previous `window` games and are not in today's nine."""
    sides = pd.concat([games[["game_pk", "game_date", f"{s}_team"]].rename(columns={f"{s}_team": "team"}).assign(team_side=s)
                       for s in ("home", "away")])
    nine = lineups.groupby(["game_pk", "team_side"]).batter.agg(set)
    rows = []
    for team, g in sides.sort_values(["team", "game_date", "game_pk"]).groupby("team", sort=False):
        past: list = []
        for row in g.itertuples():
            today = nine.get((row.game_pk, row.team_side), set())
            last = past[-window:]
            count: Dict[int, int] = {}
            for s in last:
                for b in s:
                    count[b] = count.get(b, 0) + 1
            reg = {b for b, c in count.items() if len(last) >= 10 and c >= 0.6 * len(last)}
            rows.append((row.game_pk, team, float(len(reg - today))))
            past.append(today)
    return pd.DataFrame(rows, columns=["game_pk", "team", "regulars_out"])
