"""W177.2: weigh the reasons and judge the one score, exactly as SPEC.md has it.

  PYTHONPATH=src python3 fit.py      writes result.json and reason_weights.json here

A research script writes only inside 12_EXPLORATORY/, so the router's copy (decision_trees/reason_weights.json) is updated by
copying this folder's file over it, in a reviewed commit. A test fails if the two differ.
"""
from __future__ import annotations

import json
from collections import defaultdict

import numpy as np

import facts as F
from _fence import safe_out
from prediction_market_bot.decision_trees import reasons as R
from prediction_market_bot.quant.money import fee_rate

PRIOR_SD = 0.15
TEST = ("2025-12", "2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06")
SEED = 20261224
BOOK = [R.NAMES.index("line_move"), R.NAMES.index("book_width")]


def vector(facts: dict) -> list:
    return [r.value if r.known else 0.0 for r in R.reasons(facts)]


def fit(X, off, y, sw, sd=PRIOR_SD) -> np.ndarray:
    """Ridge logistic with a fixed offset, no intercept (Newton)."""
    w = np.zeros(X.shape[1])
    for _ in range(25):
        p = 1 / (1 + np.exp(-(off + X @ w)))
        g = X.T @ (sw * (y - p)) - w / sd**2
        H = (X * (sw * p * (1 - p))[:, None]).T @ X + np.eye(len(w)) / sd**2
        step = np.linalg.solve(H, g)
        w += step
        if np.abs(step).max() < 1e-9:
            break
    return w


def out_of_fold(X, off, y, sw, month):
    score = np.full(len(y), np.nan)
    for m in TEST:
        tr, te = month < m, month == m
        if te.any():
            score[te] = X[te] @ fit(X[tr], off[tr], y[tr], sw[tr])
    return score


def thirds(score, sw):
    o = np.argsort(score, kind="stable")
    c = np.cumsum(sw[o]) / sw.sum()
    lo, hi = score[o][np.searchsorted(c, 1 / 3)], score[o][np.searchsorted(c, 2 / 3)]
    return score <= lo, score >= hi


def primary(score, resid, sw, game, n_games, boot=0, rng=None):
    """Game-weighted (result - mid): top third of score minus bottom third; optional 90% interval over games."""
    bot, top = thirds(score, sw)
    parts = [np.bincount(game, weights=sw * k * v, minlength=n_games) for k, v in
             ((top, resid), (top, 1), (bot, resid), (bot, 1))]
    tn, td, bn, bd = (p.sum() for p in parts)
    out = dict(diff_c=100 * (tn / td - bn / bd), top_c=100 * tn / td, bottom_c=100 * bn / bd)
    if boot:
        present = np.flatnonzero(np.bincount(game, minlength=n_games))
        draws = []
        for _ in range(boot):
            i = rng.choice(present, len(present))
            a, b, c, d = (p[i].sum() for p in parts)
            draws.append(100 * (a / b - c / d))
        out["lo90"], out["hi90"] = (float(x) for x in np.quantile(draws, [0.05, 0.95]))
    return {k: round(float(v), 3) for k, v in out.items()}


def money(score, sub, names, game, rng):
    """One contract per game on the row with the largest |score|; top third of games by |score|. Every arm on the same rows."""
    best = {}
    for i in np.argsort(-np.abs(score), kind="stable"):
        best.setdefault(game[i], i)
    picks = sorted(best.values(), key=lambda i: -abs(score[i]))[: len(best) // 3]
    arms = defaultdict(list)
    cols = sub[["bid", "ask", "y", "series"]].to_numpy()
    for i in picks:
        bid, ask, y, series = cols[i]
        mid = (bid + ask) / 2
        for arm, yes in (("score_side", score[i] > 0), ("ride_favourite", mid >= 0.5), ("fade_underdog", mid < 0.5)):
            price = ask if yes else 1 - bid
            arms[arm].append((y if yes else 1 - y) - price - fee_rate(series, float(price)))
    out = {}
    for arm, v in arms.items():
        v = np.array(v)
        draws = v[rng.integers(0, len(v), (2000, len(v)))].mean(axis=1)
        out[arm] = dict(n=len(v), net_c=round(100 * v.mean(), 2), lo90=round(100 * np.quantile(draws, 0.05), 2),
                        hi90=round(100 * np.quantile(draws, 0.95), 2))
    out["mean_price"] = round(float(np.mean([cols[i][1] if score[i] > 0 else 1 - cols[i][0] for i in picks])), 3)
    return out


def main():
    rng = np.random.default_rng(SEED)
    slate = F.Slate()
    d = slate.rows()
    X = np.array([vector(f) for f in d.facts])
    mid = ((d.bid + d.ask) / 2).to_numpy()
    off = np.log(mid / (1 - mid))
    y = d.y.to_numpy(float)
    game, names = d.game.factorize()
    n_games = len(names)
    sw = 1 / np.bincount(game)[game]
    month = d.date.str[:7].to_numpy()
    score = out_of_fold(X, off, y, sw, month)
    oof = ~np.isnan(score)
    resid = y - mid
    cut = lambda k: (score[k], resid[k], sw[k], game[k], n_games)

    res = dict(rows=len(d), games=n_games, oof_rows=int(oof.sum()), oof_games=len(set(game[oof])))
    res["primary"] = primary(*cut(oof), boot=2000, rng=rng)
    p = 1 / (1 + np.exp(-(off[oof] + score[oof])))
    res["score_abs_c"] = {q: round(float(100 * np.quantile(np.abs(p - mid[oof]), q / 100)), 2) for q in (50, 90, 99)}

    # placebo: every game is handed another game's reasons (home stays home); move and width shuffled within family and time
    g_games = list(names)
    rows = list(zip(d.game, d.band, d.family, d.yes, d.facts))
    cache, shuffles = {}, []
    groups = list(d.groupby(["family", "band"]).indices.values())
    for _ in range(200):
        donor = dict(zip(g_games, rng.permutation(g_games)))
        Z = np.empty_like(X)
        for i, (g, band, family, yes, own) in enumerate(rows):
            dg = donor[g]
            home = None if family == "total" else yes == own["home"]
            key = (dg, band, family, home)
            if key not in cache:
                base = slate.game(dg, band)
                whm = None
                if band == "T3":
                    k = d[(d.game == dg) & (d.family == "winner") & (d.band == "T3")]
                    if len(k):
                        m = (k.bid.iloc[0] + k.ask.iloc[0]) / 2
                        whm = m if k.yes.iloc[0] == slate.games[dg]["home"] else 1 - m
                cache[key] = vector({**base, "family": family, "winner_home_mid": whm,
                                     "yes": None if home is None else base["home" if home else "away"],
                                     "bid": None, "ask": None, "move": None})
            Z[i] = cache[key]
        for idx in groups:
            Z[np.ix_(idx, BOOK)] = X[np.ix_(rng.permutation(idx), BOOK)]
        s = out_of_fold(Z, off, y, sw, month)
        shuffles.append(primary(s[oof], resid[oof], sw[oof], game[oof], n_games)["diff_c"])
    real = res["primary"]["diff_c"]
    res["placebo"] = dict(n=len(shuffles), p=round((1 + sum(x >= real for x in shuffles)) / (1 + len(shuffles)), 4),
                          q50=round(float(np.median(shuffles)), 3), q95=round(float(np.quantile(shuffles, 0.95)), 3))
    res["passes"] = bool(res["primary"]["lo90"] > 0 and res["placebo"]["p"] <= 0.05)

    # weights on all games, with their range over game resamples
    w = fit(X, off, y, sw)
    draws = np.array([fit(X, off, y, sw * np.bincount(rng.integers(0, n_games, n_games), minlength=n_games)[game])
                      for _ in range(2000)])
    known = np.array([[r.known for r in R.reasons(f)] for f in d.facts])
    res["weights"] = {n: dict(w=round(float(w[j]), 4), lo90=round(float(np.quantile(draws[:, j], 0.05)), 4),
                              hi90=round(float(np.quantile(draws[:, j], 0.95)), 4), rows_known=int(known[:, j].sum()),
                              c_at_50=round(float(25 * w[j]), 2)) for j, n in enumerate(R.NAMES)}

    # how much of the score's spread each reason carries, and the primary without the biggest
    fold_part = np.zeros_like(X)
    for m in TEST:
        tr, te = month < m, month == m
        if te.any():
            fold_part[te] = X[te] * fit(X[tr], off[tr], y[tr], sw[tr])
    spread = fold_part[oof].var(axis=0)
    top = int(np.argmax(spread))
    res["spread_share"] = {n: round(float(v / spread.sum()), 3) for n, v in zip(R.NAMES, spread)}
    X2 = X.copy()
    X2[:, top] = 0
    s2 = out_of_fold(X2, off, y, sw, month)
    res["without_strongest"] = dict(reason=R.NAMES[top], **primary(s2[oof], resid[oof], sw[oof], game[oof], n_games, 2000, rng))

    for col in ("band", "family"):
        res[f"by_{col}"] = {}
        for v in sorted(d[col].unique()):
            k = oof & (d[col] == v).to_numpy()
            res[f"by_{col}"][v] = dict(games=len(set(game[k])), **primary(*cut(k), boot=2000, rng=rng))
    res["money"] = money(score[oof], d[oof].reset_index(drop=True), names, game[oof], rng)

    safe_out(F.HERE / "result.json").write_text(json.dumps(res, indent=1) + "\n")
    safe_out(F.HERE / "reason_weights.json").write_text(json.dumps(
        dict(source="12_EXPLORATORY/reason_score/fit.py", fit_on=f"{n_games} NBA games, {d.date.min()}..{d.date.max()}",
             held_out_passes=res["passes"], weights={n: round(float(v), 4) for n, v in zip(R.NAMES, w)}), indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
