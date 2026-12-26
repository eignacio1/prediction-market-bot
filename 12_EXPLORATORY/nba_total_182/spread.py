"""W182.7 step 4: how wide the total is, and the chance of over at every half point 200-250.

Usage: spread.py <NBA_EVENTS>. Fitted on 2018-22 (each season's residual from coefficients fitted on the others), read on the judged
seasons' predictions already in pred.csv.gz. Choosing nothing on the judged seasons. Writes SPREAD.json."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm

import model as M
from data import load, safe_out
from lineup import Effects, deltas
from minutes import oracle, players
from walk import run

HERE = Path(__file__).resolve().parent
LINES = np.arange(200, 250.25, 0.5)
OT_EXTRA_VAR = 60.0


def fit(pred, y, pa, ot):
    """Two components: regulation at pred + off, overtime at pred + off + shift and wider. Width linear in predicted possessions."""
    res, went = y - pred, ot > 0
    p_ot, off = float(went.mean()), float(res[~went].mean())
    shift, pa0 = float(res[went].mean()) - off, float(pa.mean())
    e = res - off - shift * went

    def loss(c):
        var = np.maximum(c[0] + c[1] * (pa - pa0) + OT_EXTRA_VAR * went, 50.0)
        return float(np.mean(np.log(var) + e ** 2 / var))
    c = minimize(loss, [float(e[~went].var()), 0.0], method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-6, fatol=1e-10)).x
    return dict(p_ot=p_ot, off=off, shift=shift, var=float(c[0]), var_per_poss=float(c[1]), poss0=pa0, ot_extra_var=OT_EXTRA_VAR)


def p_over(c, pred, pa, line):
    """P(total > line) for an integer total."""
    var = np.maximum(c["var"] + c["var_per_poss"] * (pa - c["poss0"]), 50.0)
    cut = np.floor(line) + 0.5
    return ((1 - c["p_ot"]) * norm.sf(cut, pred + c["off"], np.sqrt(var))
            + c["p_ot"] * norm.sf(cut, pred + c["off"] + c["shift"], np.sqrt(var + c["ot_extra_var"])))


def table(x, col, pa, c):
    days = x.date.astype(str).values
    rows = []
    for line in LINES:
        p = p_over(c, x[col].values, pa, line)
        hit = (x.y.values > line).astype(float)
        by = pd.DataFrame(dict(d=days, e=hit - p)).groupby("d").e.agg(["sum", "size"])
        n, mean = len(x), float((hit - p).mean())
        se = float(np.sqrt((((by["sum"] - mean * by["size"]) ** 2).sum()) * len(by) / (len(by) - 1)) / n)
        rows.append((float(line), float(p.mean()), float(hit.mean()), mean, se))
    t = pd.DataFrame(rows, columns=["line", "predicted", "observed", "gap", "se"])
    z = (t.gap / t.se).abs()
    return dict(lines=len(t), outside_95=int((z > 1.96).sum()), worst_gap=round(float(t.gap[t.gap.abs().idxmax()]), 4),
                worst_line=float(t.line[t.gap.abs().idxmax()]), mean_abs_gap=round(float(t.gap.abs().mean()), 4),
                every_10={int(r.line): [round(r.predicted, 3), round(r.observed, 3), round(r.se, 3)]
                          for r in t.itertuples() if r.line % 10 == 0})


def main(root):
    g = load(root)
    played = players(root)
    share, _ = oracle(g, played)
    md = M.features(g, deltas(g, Effects(root, g), share, played))
    base = run(g, M.DEV, **M.BASE)
    parts = []
    for z in M.DEV:
        coef = M.fit(base, md, md.season.isin([s for s in M.DEV if s != z]).values)
        t = M.predict(g, M.adjust(base, md, {s: coef for s in range(2017, 2027)}, ("who",)))
        t = t[["game_id", "season", "y", "ot", "pa", "T"]]
        parts.append(t[t.season == z])
    d = pd.concat(parts)
    c = fit(d["T"].values, d.y.values, d.pa.values, d.ot.values)
    x = pd.read_csv(HERE / "pred.csv.gz", dtype={"game_id": str})
    out = dict(fitted_on_2018_22=c, n_fit=len(d))
    for lab, q in (("judged_2023_25", x[x.season.isin([2023, 2024, 2025])]), ("beside_2025_26", x[x.season == 2026])):
        for col in ("full", "full_blend"):
            out[f"{lab} {col}"] = dict(n=len(q), **table(q, col, q.pa_.values, c))
    safe_out(HERE / "SPREAD.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main(sys.argv[1])
