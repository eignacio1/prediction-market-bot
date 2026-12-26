"""Window's pilot for hockey (2026-12-25): the end of the game played out by score, on today's rates. Reuses nhl_engine/late_game.py (Wave 98, never wired).

Shipped: one Poisson pair for 60 minutes with ties re-weighted. Here: 55 minutes at the game's rates, then 55-58 and 58-60 where each side's rate depends on whether it
is down two or more, down one, level, up one, up two or more (the empty net). Expected goals held. Late rates, the 55-minute scale and the tie weight are fitted on the other
three seasons. Exact sums, no simulation. Usage: PYTHONPATH=src python pilot.py <NHL_EVENTS root>"""
import json
import sys
from math import lgamma
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "nhl_who_plays"))
from _fence import safe_out  # noqa: E402
from yardstick import N, joint  # noqa: E402
from prediction_market_bot.nhl_engine import late_game as L  # noqa: E402

LG = np.array([lgamma(i + 1) for i in range(N)])
D = np.arange(N)[:, None] - np.arange(N)[None, :]
ST = L._state(D)


def pois(m, n=N):
    return np.exp(-m + np.arange(n) * np.log(max(m, 1e-12)) - LG[:n])


def endgame(lh, la, base, bar, scale, tie):
    p = np.outer(pois(lh * scale * 55 / 60), pois(la * scale * 55 / 60))
    for w in (0, 1):
        q = np.zeros_like(p)
        for s in range(5):
            m = p * (ST == s)
            ph, pa = pois(base[w][s] * L.WIN_MIN[w] * lh / bar, 6), pois(base[w][4 - s] * L.WIN_MIN[w] * la / bar, 6)
            for i in range(6):
                for j in range(6):
                    q[i:, j:] += m[:N - i, :N - j] * ph[i] * pa[j]
        p = q
    p = p * np.where(D == 0, tie, 1.0)
    return p / p.sum()


H, A = np.arange(N)[:, None], np.arange(N)[None, :]


def lines(p, p_ot):
    """Prices as Kalshi settles them: a tied game adds one goal to the winner."""
    t = np.trace(p)
    out = {"home wins": p[D > 0].sum() + p_ot * t}
    for k in (1.5, 2.5):
        out[f"home by {k}+"], out[f"away by {k}+"] = p[D > k].sum(), p[-D > k].sum()
    tot = H + A + (D == 0)
    for k in (4.5, 5.5, 6.5, 7.5):
        out[f"over {k}"] = p[tot > k].sum()
    return out


def truth(r):
    d, t = r.final_h - r.final_a, r.final_h + r.final_a
    out = {"home wins": d > 0}
    for k in (1.5, 2.5):
        out[f"home by {k}+"], out[f"away by {k}+"] = d > k, -d > k
    for k in (4.5, 5.5, 6.5, 7.5):
        out[f"over {k}"] = t > k
    return out


def main(root):
    y = pd.read_csv(HERE.parent / "nhl_who_plays" / "yardstick.csv.gz")
    ev = pd.concat([pd.read_parquet(f"{root}/events_{s}.parquet") for s in (2022, 2023, 2024, 2025)], ignore_index=True)
    tab = L.late_table(ev[ev.game_id.isin(y.game_id)])
    z = y.merge(tab, on="game_id", how="left").fillna({c: 0 for c in tab.columns if c != "game_id"})
    print("truth: regulation goals from events against the results file, games that differ:", int(((z.h_all != z.reg_h) | (z.a_all != z.reg_a)).sum()), "of", len(z))
    rows = []
    for s in (2022, 2023, 2024, 2025):
        tr, te = z[z.season != s], z[z.season == s]
        base = L.fit_late(tr, tr.lam_h.to_numpy(), tr.lam_a.to_numpy())
        bar, scale = float(np.mean(np.r_[tr.lam_h, tr.lam_a])), L.early_scale(tr)
        smp = tr.sample(400, random_state=1)
        lo, hi = .7, 2.2
        for _ in range(12):                                         # tie weight: as many ties as the fitting seasons had
            t = (lo + hi) / 2
            got = np.mean([np.trace(endgame(r.lam_h, r.lam_a, base, bar, scale, t)) for r in smp.itertuples()])
            lo, hi = (t, hi) if got < (tr.reg_h == tr.reg_a).mean() else (lo, t)
        print(s, "goals a minute, last two minutes: down 2+ %.4f, down 1 %.4f, level %.4f, up 1 %.4f, up 2+ %.4f" % tuple(base[1]), "tie weight", round(t, 3))
        for r in te.itertuples():
            a, b, u = lines(joint(r.lam_h, r.lam_a, r.k, r.tie_odds), r.p_ot), lines(endgame(r.lam_h, r.lam_a, base, bar, scale, t), r.p_ot), truth(r)
            rows += [(r.game_id, r.date, s, k, a[k], b[k], float(u[k])) for k in a]
    d = pd.DataFrame(rows, columns=["game", "date", "season", "line", "old", "new", "y"])
    ll = lambda p, v: -(v * np.log(p) + (1 - v) * np.log(1 - p))  # noqa: E731
    d["dif"] = ll(d.new, d.y) - ll(d.old, d.y)
    d["family"] = d.line.str.extract(r"(wins|by|over)")[0].map({"wins": "winner", "by": "goal spread", "over": "total"})
    rng, res = np.random.default_rng(7), {}

    def ci(q):
        k = q.groupby("date").dif.agg(["sum", "size"]).to_numpy()
        i = rng.integers(0, len(k), (3000, len(k)))
        v = k[i, 0].sum(1) / k[i, 1].sum(1)
        return [round(float(x), 5) for x in (q.dif.mean(), *np.quantile(v, [.025, .975]))]
    for f, q in d.groupby("family"):
        res[f] = ci(q)
        print(f"{f:12} log loss, new minus shipped {res[f]}   seasons better: {sum(x.dif.mean() < 0 for _, x in q.groupby('season'))} of 4")
    c = d.groupby("line").agg(real=("y", "mean"), shipped=("old", "mean"), endgame=("new", "mean")).mul(100).round(2)
    print(c.to_string())
    safe_out(HERE / "pilot.json").write_text(json.dumps({"families": res, "lines": c.to_dict("index")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
