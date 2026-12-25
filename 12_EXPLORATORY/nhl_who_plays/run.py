"""W178.5 judged pass: who is out by value, one coefficient fitted on the other three seasons, log loss against today's engine.

``python3 run.py <store>`` reads yardstick.csv.gz, values.csv.gz and the box scores; writes RUN.md."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize, minimize_scalar

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nhl_engine import who_plays_nhl as W
from prediction_market_bot.quant.inference import cluster_bootstrap

sys.path.insert(0, str(Path(__file__).resolve().parent))
from yardstick import price  # noqa: E402

HERE = Path(__file__).resolve().parent
SEASONS = [2022, 2023, 2024, 2025]
SEED, BOOT = 20261224, 4000


def absences(store, y):
    rows, sets = {}, []
    for s in SEASONS:
        bx = pd.read_parquet(Path(store) / f"box_players_{s}.parquet", columns=["game_id", "is_home", "player_id", "group", "toi_s"])
        bx = bx[(bx["group"] != "goalies") & (bx["toi_s"] > 0)]
        by = {k: dict(zip(d["player_id"].astype(int), d["toi_s"])) for k, d in bx.groupby(["game_id", "is_home"])}
        games = [(r.game_id, code, by[(r.game_id, h)]) for r in y[y.season == s].sort_values(["date", "game_id"]).itertuples()
                 for h, code in ((True, r.home), (False, r.away))]
        r, _, _ = W.walk(games, W.load_values(s, HERE / "values.csv.gz"))
        rows.update(r)
    h = [rows[(r.game_id, r.home)] for r in y.itertuples()]
    a = [rows[(r.game_id, r.away)] for r in y.itertuples()]
    return h, a


def cols(h, a, raw=False):
    k = ("miss_off", "miss_def") if raw else ("x_off", "x_def")
    return tuple(np.array([r[c] for r in side]) for side in (h, a) for c in k)


def shifted(y, x, bo, bd):
    xoh, xdh, xoa, xda = x
    dh = np.clip(-bo * xoh + bd * xda, -W.CAP, W.CAP)
    da = np.clip(-bo * xoa + bd * xdh, -W.CAP, W.CAP)
    lh, la = y.lam_h.to_numpy(), y.lam_a.to_numpy()
    return np.maximum(lh + dh, np.minimum(lh, W.FLOOR)), np.maximum(la + da, np.minimum(la, W.FLOOR))


def nll(y, x, bo, bd):
    lh, la = shifted(y, x, bo, bd)
    return float(np.sum(lh - y.reg_h * np.log(lh)) + np.sum(la - y.reg_a * np.log(la)))


def fit_b(y, x, m):
    sub = tuple(v[m] for v in x)
    return float(minimize_scalar(lambda b: nll(y[m], sub, b, b), bounds=(0, 5), method="bounded").x)


def losses(y, lh, la):
    w, t, p = [], [], []
    for r, x, z in zip(y.itertuples(), lh, la):
        ph, tot, _ = price(x, z, r.k, r.p_ot, r.tie_odds)
        w.append(-np.log(ph if r.final_h > r.final_a else 1 - ph))
        t.append(-np.log(tot[r.final_h + r.final_a]))
        p.append(ph)
    return np.array(w), np.array(t), np.array(p)


def ci(y, d, m):
    by = {}
    for date, v in zip(y.date[m], d[m]):
        by.setdefault(date, []).append(float(v))
    return cluster_bootstrap(by, b=BOOT, seed=SEED)


def fmt(c):
    return f"{c[0]:+.5f} [{c[1]:+.5f}, {c[2]:+.5f}]"


def main(store):
    y = pd.read_csv(HERE / "yardstick.csv.gz")
    h, a = absences(store, y)
    x, raw = cols(h, a), cols(h, a, raw=True)
    base_w, base_t, base_p = losses(y, y.lam_h.to_numpy(), y.lam_a.to_numpy())
    allm = np.ones(len(y), bool)
    out = ["# W178.5 run", ""]
    say = out.append

    n_out = np.array([len(r["out"]) for r in h + a])
    miss = np.array([r["miss_off"] + r["miss_def"] for r in h + a])
    say(f"Games {len(y)}; team-games with a positive-value skater out (clean set): {float((n_out > 0).mean()):.0%}; mean skaters {n_out.mean():.2f}; "
        f"mean missing value {miss.mean():.3f} goals (90th pct {np.quantile(miss, .9):.3f}, max {miss.max():.3f}).")

    variants = {"judged (netted, one b)": (x, False), "listed: raw missing value": (raw, False), "listed: separate off/def b": (x, True)}
    for name, (xx, two) in variants.items():
        lh, la = y.lam_h.to_numpy().copy(), y.lam_a.to_numpy().copy()
        bs = []
        for s in SEASONS:
            tr, te = (y.season != s).to_numpy(), (y.season == s).to_numpy()
            if two:
                sub = tuple(v[tr] for v in xx)
                bo, bd = minimize(lambda p: nll(y[tr], sub, p[0], p[1]), [0.5, 0.5], bounds=[(0, 5), (0, 5)]).x
                bs.append(f"{bo:.2f}/{bd:.2f}")
            else:
                bo = bd = fit_b(y, xx, tr)
                bs.append(f"{bo:.2f}")
            l1, l2 = shifted(y, xx, bo, bd)
            lh[te], la[te] = l1[te], l2[te]
        w, t, p = losses(y, lh, la)
        say("")
        say(f"## {name}: b by held-out season {', '.join(bs)}")
        say(f"rms move in win probability {np.sqrt(np.mean((p - base_p) ** 2)):.4f}; rms goals shift per side {np.sqrt(np.mean(np.r_[lh - y.lam_h, la - y.lam_a] ** 2)):.3f}; "
            f"largest {np.max(np.abs(np.r_[lh - y.lam_h, la - y.lam_a])):.3f}")
        say("| slice | games | winner log loss change [95% by date] | total log loss change [95% by date] |")
        say("|---|---|---|---|")
        for label, m in [("2022-26", allm)] + [(f"{s}-{(s + 1) % 100}" + (" (latest, apart)" if s == 2025 else ""), (y.season == s).to_numpy()) for s in SEASONS]:
            say(f"| {label} | {int(m.sum())} | {fmt(ci(y, w - base_w, m))} | {fmt(ci(y, t - base_t, m))} |")
        if name.startswith("judged"):
            cw, ct = ci(y, w - base_w, allm), ci(y, t - base_t, allm)
            below = sum((w - base_w)[(y.season == s).to_numpy()].mean() < 0 for s in SEASONS)
            ok = cw[0] < 0 and cw[2] < 0 and below >= 3 and ct[0] < 0
            say("")
            say(f"**PASS RULE: {'PASS' if ok else 'FAIL'}**: winner {fmt(cw)}; seasons below zero {below}/4; pooled total {ct[0]:+.5f}.")
            sd = float(np.std(w - base_w))
            say(f"Smallest winner log-loss gain these {len(y)} games could show at this model's spread (80% power, one-sided 2.5%): {2.8 * sd / np.sqrt(len(y)):.5f}.")

    b = fit_b(y, x, allm)
    e = 1e-3
    up, dn = np.r_[shifted(y, x, b + e, b + e)], np.r_[shifted(y, x, b - e, b - e)]
    lam = np.r_[shifted(y, x, b, b)]
    info = float(np.sum(((up - dn) / (2 * e)) ** 2 / lam))   # Fisher information (a second difference of the capped likelihood reads kinks)
    se = 1 / np.sqrt(info)
    say("")
    say(f"## Second reading (does not change the pass rule): goals likelihood, all four seasons\nb = {b:.3f}, se {se:.3f} (ignores clustering), "
        f"95% {b - 1.96 * se:.2f} to {b + 1.96 * se:.2f}. b = 1 means a missing goal of value costs a goal.")

    # l25 (NBA pilot form), copied: team's last 25 margin residuals summed / (n + 25), home minus away, read before each date; not fitted
    mar = np.array([price(r.lam_h, r.lam_a, r.k, r.p_ot, r.tie_odds)[2] for r in y.itertuples()])
    res = (y.final_h - y.final_a).to_numpy() - mar
    l25 = np.zeros(len(y))
    y2 = y.reset_index(drop=True)
    for s in SEASONS:
        hist = {}
        for _, day in y2[y2.season == s].groupby("date", sort=True):
            f = lambda t: sum(hist.get(t, [])[-25:]) / (len(hist.get(t, [])[-25:]) + 25)  # noqa: E731
            for i, r in day.iterrows():
                l25[i] = f(r.home) - f(r.away)
            for i, r in day.iterrows():
                hist.setdefault(r.home, []).append(res[i])
                hist.setdefault(r.away, []).append(-res[i])
    slope = float((l25 * res).sum() / (l25 ** 2).sum())
    by = {}
    for d, v in zip(y2.date, range(len(y2))):
        by.setdefault(d, []).append(v)
    rng = np.random.default_rng(SEED)
    keys = list(by.values())
    num = np.array([(l25[k] * res[k]).sum() for k in keys])
    den = np.array([(l25[k] ** 2).sum() for k in keys])
    idx = rng.integers(0, len(keys), (BOOT, len(keys)))
    bsl = num[idx].sum(1) / den[idx].sum(1)
    say("")
    say(f"## l25 (form, reported only)\nMargin miss per unit of l25: {slope:+.2f} [{np.quantile(bsl, .025):+.2f}, {np.quantile(bsl, .975):+.2f}]; "
        f"correlation {np.corrcoef(l25, res)[0, 1]:+.4f}; l25 sd {l25.std():.3f} goals.")
    safe_out(HERE / "RUN.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
