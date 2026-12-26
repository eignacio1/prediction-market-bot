"""W182.4 ADD-ON 2: the game in three pieces, fit and chosen on 2022-23..2024-25, judged once on 2025-26.

    python endgame.py fit       # late rates, then the arms on the fit seasons only; declares one; writes endgame_fit.json
    python endgame.py judge     # 2025-26 once: winner, goal spreads, totals, team totals, periods
Env NHL_EVENTS_DIR."""
import json
import sys
from math import erf, lgamma

import numpy as np
import pandas as pd

import diagnose as D
import totals as T
from prediction_market_bot.nhl_engine import late_game as L
from prediction_market_bot.quant.inference import cluster_bootstrap
from prediction_market_bot.quant.multiplicity import holm

FAMILIES = ("goal spread", "total", "team total")
SPREADS = (1.5, 2.5, 3.5)


def rates(z, e, clip=3):
    """(2, 2*clip+1): goals in a late piece by the side's score state, over its expected goals for the time actually spent in that state."""
    num, den = np.zeros((2, 2 * clip + 1)), np.zeros((2, 2 * clip + 1))
    by = {g: d for g, d in e.groupby("game_id")}
    for r in z.itertuples():
        d = by.get(r.gid)
        times = d.t.to_numpy() if d is not None else np.zeros(0)
        hs = d.owner_is_home.to_numpy(bool) if d is not None else np.zeros(0, bool)
        for w, (lo, hi) in enumerate(((3300, 3480), (3480, 3600))):
            diff = int(hs[times <= lo].sum() - (~hs[times <= lo]).sum())
            at = lo
            for t, h in [(t, h) for t, h in zip(times, hs) if lo < t <= hi] + [(hi, None)]:
                for sign, lam in ((1, r.lh), (-1, r.la)):
                    st = int(np.clip(sign * diff, -clip, clip)) + clip
                    den[w, st] += lam * (t - at) / 3600
                    if h is not None and h == (sign == 1):
                        num[w, st] += 1
                at = t
                if h is not None:
                    diff += 1 if h else -1
    return num / np.maximum(den, 1e-9)


def arrays(z):
    y = dict(spread=np.stack([z.fh - z.fa > x for x in SPREADS] + [z.fa - z.fh > x for x in SPREADS], axis=1).astype(float),
             total=np.stack([z.fh + z.fa > x for x in T.LINES], axis=1).astype(float),
             team=np.stack([z.fh > x for x in T.TEAM_LINES] + [z.fa > x for x in T.TEAM_LINES], axis=1).astype(float))
    return {"goal spread": y["spread"], "total": y["total"], "team total": y["team"]}


def prices(t, p_ot):
    tot, h, a = T.probs(t, p_ot)
    margin = T.I - T.J
    spread = np.stack([t[:, margin > x].sum(1) for x in SPREADS] + [t[:, -margin > x].sum(1) for x in SPREADS], axis=1)
    return {"goal spread": spread, "total": tot, "team total": np.hstack([h, a]), "winner": T.mean_and_win(t, p_ot)[1]}


def shipped(m, z):
    return T.base_tables(z.lh.to_numpy(), z.la.to_numpy(), m.k, m.tie_odds)


def chain(m, z, params):
    """Three pieces, per game: the expected regulation goals and the winner price are the shipped ones."""
    win = T.mean_and_win(shipped(m, z), m.p_home_ot)[1]
    return L.endgame_tables(z.lh.to_numpy(), z.la.to_numpy(), win, m.p_home_ot, params)


def fit_tie(m, z, params, real_tie):
    lo, hi = 0.7, 2.2
    smp = z.sample(500, random_state=1)
    for _ in range(12):
        mid = (lo + hi) / 2
        t = chain(m, smp, dict(params, tie=mid))
        lo, hi = (mid, hi) if np.einsum("gii->g", t).mean() < real_tie else (lo, mid)
    return float(mid)


def family_loss(p, y):
    return {f: T.loss(p[f], y[f]) for f in FAMILIES}


def calib(p, y):
    cols = [f"home by {x}+" for x in SPREADS] + [f"away by {x}+" for x in SPREADS]
    out = {c: (float(y["goal spread"][:, i].mean()), float(p["goal spread"][:, i].mean())) for i, c in enumerate(cols)}
    out |= {f"over {x}": (float(y["total"][:, i].mean()), float(p["total"][:, i].mean())) for i, x in enumerate(T.LINES)}
    return out


def fit():
    m, z, e = D.frame()
    base = rates(z, e)
    share = float((e.t <= 3300).sum() / (z.rh + z.ra).sum())
    real_tie = float((z.rh == z.ra).mean())
    y = arrays(z)
    print("share of regulation goals before 55:00", round(share, 4), "\nlate rates (down3+ .. up3+)\n", base.round(2), flush=True)
    out = dict(rates=base.round(4).tolist(), share55=round(share, 4), arms={}, params={})
    p0 = prices(shipped(m, z), m.p_home_ot)
    runs = {"S0 shipped": p0}
    s2 = T.held(z.lh.to_numpy(), z.la.to_numpy(), m, lambda t: T.widen(T.link_tables(t, T.LINK), 0.006), np.column_stack(T.mean_and_win(shipped(m, z), m.p_home_ot)))
    runs["S2 widen (comparator)"] = prices(s2, m.p_home_ot)
    for n in (0, 80, 50, 35, 28, 22):
        name = "three pieces, Poisson" if n == 0 else f"three pieces, N={n}"
        params = dict(rates=base.tolist(), share55=share, n=n, tie=1.0)
        params["tie"] = fit_tie(m, z, params, real_tie)
        out["params"][name] = params
        runs[name] = prices(chain(m, z, params), m.p_home_ot)
        print(name, "tie", round(params["tie"], 3), flush=True)
    for name, p in runs.items():
        fl = family_loss(p, y)
        out["arms"][name] = {f: float(v.mean()) for f, v in fl.items()} | {"winner": float(T.loss(p["winner"], (z.fh > z.fa).to_numpy()).mean())}
        print(f"{name:<26}" + "  ".join(f"{k} {v:.6f}" for k, v in out["arms"][name].items()))
    out["declared"] = min(out["params"], key=lambda n: sum(out["arms"][n][f] for f in FAMILIES))
    c = {n: calib(runs[n], y) for n in ("S0 shipped", out["declared"])}
    print("declared", out["declared"], "\nline            real  shipped  new")
    for k, (real, a) in c["S0 shipped"].items():
        print(f"{k:<14}{100 * real:6.1f}{100 * a:8.1f}{100 * c[out['declared']][k][1]:7.1f}")
    out["calibration_fit"] = c
    T.safe_out(T.HERE / "endgame_fit.json").write_text(json.dumps(out, indent=1))


def period_prices(t, shares):
    """(games, lines): P(period total over 0.5/1.5/2.5) and each side's P(period goals over 0.5/1.5), all three periods, by thinning the regulation score."""
    n = np.arange(2 * T.K)
    lf = np.array([lgamma(x + 1) for x in n])
    total = np.zeros((len(t), 2 * T.K))
    for i in range(T.K):
        total[:, i:i + T.K] += t[:, i, :]
    home, away = t.sum(axis=2), t.sum(axis=1)

    def thin(dist, s, kmax):
        m = dist.shape[1]
        k = n[:m]
        out = []
        for x in range(kmax):
            w = np.where(k >= x, np.exp(lf[:m] - lf[x] - lf[np.maximum(k - x, 0)] + x * np.log(s) + np.maximum(k - x, 0) * np.log1p(-s)), 0.0)
            out.append(dist @ w)
        return 1 - np.cumsum(np.stack(out, axis=1), axis=1)

    cols = []
    for s in shares:
        cols += [thin(total, s, 3), thin(home, s, 2), thin(away, s, 2)]
    return np.hstack(cols)


def period_outcomes(games):
    cols = []
    for p in range(3):
        h, a = np.array([g["ph"][p] for g in games]), np.array([g["pa"][p] for g in games])
        cols += [h + a > x for x in (0.5, 1.5, 2.5)] + [h > x for x in (0.5, 1.5)] + [a > x for x in (0.5, 1.5)]
    return np.stack(cols, axis=1).astype(float)


def judge():
    """2025-26, once. The declared arm against shipped and against the score-table correction (S2), per family, 90% by game."""
    f = json.loads((T.HERE / "endgame_fit.json").read_text())
    m, shares, games, _ = T.load()
    games = [g for g in games if g["season"] == T.NI.TEST]
    z = pd.DataFrame([{k: g[k] for k in ("gid", "lh", "la", "rh", "ra", "fh", "fa")} for g in games])
    y = arrays(z) | {"periods": period_outcomes(games), "winner": (z.fh > z.fa).to_numpy(float)[:, None]}
    t0 = shipped(m, z)
    target = np.column_stack(T.mean_and_win(t0, m.p_home_ot))
    s2 = T.held(z.lh.to_numpy(), z.la.to_numpy(), m, lambda t: T.widen(T.link_tables(t, T.LINK), 0.006), target)
    tabs = {"shipped": t0, "S2": s2, "endgame": chain(m, z, f["params"][f["declared"]])}
    res = dict(n_games=len(games), declared=f["declared"], params=f["params"][f["declared"]], loss={}, contrasts={}, links={})
    per = {}
    for name, t in tabs.items():
        p = prices(t, m.p_home_ot)
        p["winner"] = p["winner"][:, None]
        p["periods"] = period_prices(t, shares)
        per[name] = {k: T.loss(p[k], y[k]) for k in y}
        res["loss"][name] = {k: float(v.mean()) for k, v in per[name].items()}
    for base in ("shipped", "S2"):
        for fam in y:
            diff = (per["endgame"][fam] - per[base][fam]).mean(axis=1)
            mean, lo, hi = cluster_bootstrap({g["gid"]: [float(x)] for g, x in zip(games, diff)}, alpha=0.10)
            se = float(diff.std(ddof=1) / np.sqrt(len(diff)))
            res["contrasts"][f"endgame - {base}: {fam}"] = dict(diff=mean, lo90=lo, hi90=hi, p_one=0.5 * (1 + erf(mean / max(se, 1e-12) / 2 ** 0.5)))
    res["holm_vs_shipped"] = dict(zip(FAMILIES, holm([res["contrasts"][f"endgame - shipped: {k}"]["p_one"] for k in FAMILIES])))
    res["calibration"] = {n: calib(prices(t, m.p_home_ot), y) for n, t in tabs.items()}
    res["regulation_tie"] = dict(real=float((z.rh == z.ra).mean()), **{n: float(np.einsum("gii->g", t).mean()) for n, t in tabs.items()})
    for label, name, tilt in (("shipped", "shipped", None), ("endgame, plain split", "endgame", None),
                              ("endgame, 181.3 period tilt", "endgame", T.SH.BD.SHAPE_PERIOD_TILT)):
        units = []
        for i, g in enumerate(games):
            seed = g["gid"] % 1_000_000
            rng = np.random.default_rng(seed)
            h, a = np.divmod(rng.choice(T.K * T.K, size=4000, p=tabs[name][i].ravel() / tabs[name][i].sum()), T.K)
            rl = lambda x: max(1, int(round(float(x.mean()))))
            out = [T.SH.A.make_unit("home_away", g["gid"], h, a, g["rh"], g["ra"], h >= rl(h), a >= rl(a), rng)]
            for side, reg, real in (("h", h, g["ph"]), ("a", a, g["pa"])):
                v = rng.multinomial(reg, shares) if tilt is None else T.SH.goals.split_periods_linked(reg, shares, tilt, seed + (side == "a") + 11)
                for nm, j, k in (("p12", 0, 1), ("p13", 0, 2), ("p23", 1, 2)):
                    out.append(T.SH.A.make_unit(nm, g["gid"], v[:, j], v[:, k], real[j], real[k], v[:, j] >= 1, v[:, k] >= 1, rng, key=side))
            units += [u for u in out if u]
        res["links"][label] = {k: {x: v[x] for x in ("rho_real", "rho_real_lo90", "rho_real_hi90", "rho_draws")}
                               for k, v in T.SH.A.summarize(units, 1000).items()}
    print(json.dumps(res, indent=1, default=float))
    T.safe_out(T.HERE / "endgame_judge.json").write_text(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    {"fit": fit, "judge": judge}[sys.argv[1]]()
