"""W179.3 step 3: does a team's recent miss on the margin price its next game? ``python3 form.py <store>`` writes FORM.md (SPEC.md, step 3)."""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from common import SEASONS, HERE, ci, fmt, kalshi_margin, losses, market, ruler, safe_out, yardstick
from prediction_market_bot.nhl_engine import frozen as F, inputs as I
from prediction_market_bot.quant.variance import mde_clustered

W_GRID = (0.0, 0.25, 0.5, 0.75, 1.0)
LAST, SHRINK = 25, 25


def luck_by_game(store):
    """Regulation (goals - xG) on shots at a goalie, home minus away, per game."""
    cache = Path(os.environ.get("W179_CACHE", "")) / "luck.pkl"
    if os.environ.get("W179_CACHE") and cache.exists():
        return pd.read_pickle(cache)  # ledger-read-ok: this script's own scratch copy
    _, ev, _ = F.read_tables(store, [2021] + SEASONS)
    sx = I.xg_by_season(I.shots(ev), F.XG_FIRST)
    sx = sx[sx.period_type == "REG"]
    v = (sx.goal - sx.xg) * np.where(sx.owner_is_home.astype(bool), 1.0, -1.0)
    out = v.groupby(sx.game_id.astype("int64")).sum()
    if os.environ.get("W179_CACHE"):
        out.to_pickle(cache)
    return out


def last_form(y, value):
    """Home minus away of sum(team's last 25 values) / (n + 25); the season's earlier dates only."""
    out = np.zeros(len(y))
    v = np.asarray(value, float)
    for s in SEASONS:
        hist = {}
        for _, day in y[y.season == s].groupby("date", sort=True):
            for i, h, a in zip(day.index, day.home, day.away):
                f = [sum(hist.get(t, [])[-LAST:]) / (len(hist.get(t, [])[-LAST:]) + SHRINK) for t in (h, a)]
                out[i] = f[0] - f[1]
            for i, h, a in zip(day.index, day.home, day.away):
                hist.setdefault(h, []).append(v[i])
                hist.setdefault(a, []).append(-v[i])
    return out


def loso(y, res, feats):
    """``feats`` = {w: n-by-p matrix}. Weights (and w) from the other three seasons' results. Returns (shift, picks)."""
    shift = np.zeros(len(y))
    picks = []
    for s in SEASONS:
        tr, te = (y.season != s).to_numpy(), (y.season == s).to_numpy()
        fits = {}
        for w, X in feats.items():
            b = np.linalg.lstsq(X[tr], res[tr], rcond=None)[0]
            fits[w] = (float(np.sum((res[tr] - X[tr] @ b) ** 2)), b)
        w = min(fits, key=lambda g: fits[g][0])
        shift[te] = feats[w][te] @ fits[w][1]
        picks.append((s, w, fits[w][1]))
    return shift, picks


def judge(y, d):
    """The pass rule: pooled 95% interval below zero and at least 3 of 4 seasons below zero."""
    pooled = ci(y.date, d)
    per = [(s, ci(y.date[y.season == s], d[(y.season == s).to_numpy()])) for s in SEASONS]
    return pooled, per, pooled[2] < 0 and sum(c[0] < 0 for _, c in per) >= 3


def base_frame(store):
    y = yardstick().reset_index(drop=True)
    y["mar"] = losses(y)[3]
    res = (y.final_h - y.final_a - y.mar).to_numpy()
    luck = luck_by_game(store).reindex(y.game_id).to_numpy()
    assert not np.isnan(luck).any()
    return y, res, luck


def form_features(y, res, luck):
    return {w: last_form(y, res - (1 - w) * luck)[:, None] for w in W_GRID}


def main(store):
    y, res, luck = base_frame(store)
    feats = form_features(y, res, luck)
    k = market(y)
    k["km"] = kalshi_margin(k)
    where = pd.Series(np.arange(len(y)), index=y.game_id).loc[k.game_id].to_numpy()

    out = ["# W179.3 step 3: form on the margin (SPEC.md)", "",
           f"Games {len(y)}. Change = margin squared error with form minus without (goals^2, negative is better); leave one season out; 95% by date.", ""]
    say = out.append
    say("| version | pooled change | 2022-23 | 2023-24 | 2024-25 | 2025-26 | rule | weight by held-out season |")
    say("|---|---|---|---|---|---|---|---|")
    kz = []
    for name, fs in (("v1 raw residual (listed)", {1.0: feats[1.0]}), ("v2 luck trusted less (judged)", feats)):
        shift, picks = loso(y, res, fs)
        d = (res - shift) ** 2 - res ** 2
        pooled, per, ok = judge(y, d)
        say(f"| {name} | {fmt(pooled, 4)} | " + " | ".join(f"{c[0]:+.4f}" for _, c in per) +
            f" | {('PASS' if ok else 'FAIL') if 'judged' in name else 'n/a'} | " +
            ", ".join(f"w={w:g} b={b[0]:+.2f}" for _, w, b in picks) + " |")
        kz.append((name, ruler(k, k.mar.to_numpy(), shift[where]), float(np.std(shift)), float(np.std(d))))
    say("")
    say("## The second ruler: distance to Kalshi, 2025-26, goals of margin (weights from 2022-23..2024-25 results; Kalshi never fits anything)")
    say("| version | games | sd of the shift | rms gap before | after | slope of gap on shift | t (by date) | smallest change the pass rule could see |")
    say("|---|---|---|---|---|---|---|---|")
    for name, r, sd, sdd in kz:
        say(f"| {name} | {r['games']} | {sd:.3f} | {r['rms_before']:.4f} | {r['rms_after']:.4f} | {r['slope']:+.2f} | {r['t']:+.1f} | {mde_clustered(sdd, len(y), 1, 0.0):.4f} |")
    safe_out(HERE / "FORM.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
