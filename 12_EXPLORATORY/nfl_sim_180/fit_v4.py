"""W180.3 step 3: fit the ending tables from play-by-play (SPEC.md).
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_sim_180/fit_v4.py <pbp.pkl>      writes v4_params.json here; copy it to src/.../nfl_engine/ by hand
``tables(plays, exclude=season)`` is the leave-one-season-out fit the judge uses."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import common as C
from common import safe_out
from prediction_market_bot.nfl_engine import board_v3 as B3

NQ = 40                       # quantile points of the seconds-per-play banks
MINN = 200                    # a clock cell under this many plays is pooled toward (time, trailing / tied / leading)
K4 = 20                       # fourth-down, kick-now and two-point cells: weight n / (n + K4) on the cell
KINDS = 5                     # complete, incomplete, run, sack, kneel


def prepare(p: pd.DataFrame) -> pd.DataFrame:
    s = p[p.posteam.notna() & p.down.notna() & p.play_type.isin(["pass", "run", "qb_kneel", "qb_spike", "field_goal", "punt"])
          & p.score_differential.notna() & p.yardline_100.notna() & p.half_seconds_remaining.notna()]
    s = s.sort_values(["game_id", "play_id"]).copy()
    s["period"] = np.where(s.qtr <= 2, 0, np.where(s.qtr <= 4, 1, 2))
    nxt = s.groupby(["game_id", "period"]).half_seconds_remaining.shift(-1)
    s["dt"] = (s.half_seconds_remaining - nxt.fillna(0)).clip(0, 60)
    s["clock"], s["diff"] = s.half_seconds_remaining, s.score_differential
    s["db"] = np.searchsorted(B3.D_EDGES, s["diff"])
    s["dg"] = np.searchsorted(B3.D4_EDGES, s["diff"])
    s["tb"] = np.searchsorted(B3.TB_EDGES, s.clock.clip(upper=B3.LATE_S))
    s["ylb"] = np.searchsorted(B3.YL_EDGES, s.yardline_100)
    s["tg"] = np.searchsorted(B3.TOGO_EDGES, s.ydstogo)
    s["kind"] = np.select([s.play_type == "qb_kneel", s.sack == 1, s.complete_pass == 1,
                           s.play_type.isin(["pass", "qb_spike"])], [4, 3, 0, 1], default=2)
    return s


def _wq(cell: np.ndarray, parent: np.ndarray) -> np.ndarray:
    """NQ quantile points of the cell, padded with its parent up to MINN plays' weight."""
    if len(cell) >= MINN or not len(parent):
        v, w = cell, np.ones(len(cell))
    else:
        v = np.concatenate([cell, parent])
        w = np.concatenate([np.ones(len(cell)), np.full(len(parent), (MINN - len(cell)) / len(parent))])
    o = np.argsort(v)
    c = np.cumsum(w[o]) / w.sum()
    return v[o][np.minimum(np.searchsorted(c, (np.arange(NQ) + 0.5) / NQ), len(v) - 1)]


def clock_tables(s: pd.DataFrame) -> dict:
    q = s[(s.period == 1) & (s.clock <= B3.LATE_S) & s.play_type.isin(["pass", "run", "qb_kneel", "qb_spike"])].copy()
    q["side"] = np.sign(q["diff"]).astype(int) + 1
    side_of = [0] * 8 + [1] + [2] * 8
    kneel, passp, dtq = np.zeros((4, 17)), np.zeros((4, 17)), np.zeros((4, 17, KINDS, NQ))
    for tb in range(4):
        t = q[q.tb == tb]
        for db in range(17):
            cell, par = t[t.db == db], t[t.side == side_of[db]]
            n = len(cell)
            w = min(n / MINN, 1.0)
            kn = lambda f: float((f.kind == 4).mean()) if len(f) else 0.0
            pr = lambda f: float(f[f.kind != 4].kind.isin([0, 1, 3]).mean()) if (f.kind != 4).any() else 0.5
            kneel[tb, db] = w * kn(cell) + (1 - w) * kn(par)
            passp[tb, db] = w * pr(cell) + (1 - w) * pr(par)
            for k in range(KINDS):
                c, pk = cell[cell.kind == k].dt.to_numpy(), par[par.kind == k].dt.to_numpy()
                if not len(c) and not len(pk):
                    pk = q[q.kind == k].dt.to_numpy()
                dtq[tb, db, k] = _wq(c, pk)
    return {"kneel": kneel.round(4).tolist(), "passp": passp.round(4).tolist(), "dtq": dtq.round(1).tolist()}


def _shrunk(n: np.ndarray, x: np.ndarray, parent: np.ndarray) -> np.ndarray:
    return (x + K4 * parent) / (n + K4)


def fourth_tables(s: pd.DataFrame) -> dict:
    f = s[(s.down == 4) & s.play_type.isin(["pass", "run", "field_goal", "punt"])]
    late = ((f.period == 1) & (f.clock <= B3.LATE_S)) | ((f.period == 2) & (f["diff"] < 0))
    sit = np.where(late, 1 + f.tb * 7 + f.dg, 0)
    n, x = np.zeros((29, 7, 5)), np.zeros((29, 7, 5, 2))
    go = f.play_type.isin(["pass", "run"]).to_numpy()
    fg = (f.play_type == "field_goal").to_numpy()
    np.add.at(n, (sit, f.ylb, f.tg), 1)
    np.add.at(x[..., 0], (sit, f.ylb, f.tg), go)
    np.add.at(x[..., 1], (sit, f.ylb, f.tg), fg)
    base = x.sum(0) / np.maximum(n.sum(0), 1)[..., None]                                  # (ylb, togo): every situation
    by_sit = _shrunk(n.sum(2)[..., None], x.sum(2), (x.sum((0, 2)) / np.maximum(n.sum((0, 2)), 1)[:, None])[None])
    all_yl = x.sum((0, 2)) / np.maximum(n.sum((0, 2)), 1)[:, None]                        # (ylb)
    # the parent of a cell: the all-situation (ylb, togo) rate moved by how this situation differs at this spot
    par = np.clip(base[None] + (by_sit - all_yl[None])[:, :, None, :], 0, 1)
    par /= np.maximum(par.sum(-1, keepdims=True), 1.0)
    act = _shrunk(n[..., None], x, par)

    e = s[(s.period <= 1) & (s.down < 4) & (s.clock <= B3.EC_EDGES[-1]) & (s.yardline_100 <= 45)]
    en, ex = np.zeros((2, 3, 7)), np.zeros((2, 3, 7))
    ix = (e.period, np.searchsorted(B3.EC_EDGES, e.clock).clip(max=2), e.dg)
    np.add.at(en, ix, 1)
    np.add.at(ex, ix, (e.play_type == "field_goal").to_numpy())
    # half 1: the score hardly matters (pool it); half 2: kicking makes sense only tied or within three
    h1 = ex[0].sum(1, keepdims=True) / np.maximum(en[0].sum(1, keepdims=True), 1)
    endfg = np.zeros((2, 3, 7))
    endfg[0] = _shrunk(en[0], ex[0], h1)
    endfg[1] = np.where(en[1] > 0, ex[1] / np.maximum(en[1], 1), 0.0)
    return {"act": act.round(4).tolist(), "endfg": endfg.round(4).tolist()}


def two_tables(p: pd.DataFrame) -> dict:
    t = p[((p.two_point_attempt == 1) | p.extra_point_result.notna()) & p.score_differential.notna()]
    late = ((t.qtr == 4) & (t.quarter_seconds_remaining <= 900)) | (t.qtr >= 5)
    lead = t.score_differential.clip(-17, 17).astype(int) + 17                           # the lead after the six, before the try
    n, x = np.zeros((2, 35)), np.zeros((2, 35))
    np.add.at(n, (late.astype(int), lead), 1)
    np.add.at(x, (late.astype(int), lead), (t.two_point_attempt == 1).to_numpy())
    par = x.sum(1, keepdims=True) / n.sum(1, keepdims=True)
    went = p[p.two_point_attempt == 1]
    return {"two": _shrunk(n, x, par).round(4).tolist(),
            "p_two": round(float((went.two_point_conv_result == "success").mean()), 4),
            "p_xp": round(float((p.extra_point_result.dropna() == "good").mean()), 4)}


def tables(p: pd.DataFrame, exclude: int | None = None) -> dict:
    if exclude is not None:
        p = p[p.season != exclude]
    s = prepare(p)
    return {**clock_tables(s), **fourth_tables(s), **two_tables(p)}


def main(path: str) -> None:
    p = pd.read_pickle(path)
    T = tables(p)
    T["fit"] = {"seasons": sorted(int(x) for x in p.season.unique()), "last_game": str(p.game_date.max()), "plays": int(len(p)),
                "source": "nflverse-data play_by_play", "sha_game_ids": hashlib.sha256("".join(sorted(p.game_id.unique())).encode()).hexdigest()[:16]}
    out = safe_out(C.research_params())
    out.write_text(json.dumps(T, separators=(",", ":")) + "\n")
    print(out, out.stat().st_size, T["fit"])


if __name__ == "__main__":
    main(sys.argv[1])
