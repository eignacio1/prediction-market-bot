"""W182.4 ADD-ON 2 step 3: what the endgame does not explain. Fit seasons only (2022-23..2024-25). python diagnose.py   (env NHL_EVENTS_DIR)"""
import json

import numpy as np
import pandas as pd

import totals as T

SEASONS = (2022, 2023, 2024)


def frame():
    m, _, games, ev = T.load()
    games = [g for g in games if g["season"] in SEASONS]
    z = pd.DataFrame([{k: g[k] for k in ("gid", "season", "lh", "la", "rh", "ra", "fh", "fa")} for g in games])
    e = ev[(ev["type"] == "goal") & (ev.period <= 3) & ev.game_id.isin(z.gid)].sort_values(["game_id", "period", "time_in_period_s", "sort_order"]).copy()
    e["t"] = (e.period - 1) * 1200 + e.time_in_period_s
    return m, z, e


def main():
    m, z, e = frame()
    out = {}
    home = e.owner_is_home.astype(bool)
    first = e.t <= 3300
    c = pd.DataFrame({"gid": e.game_id, "h55": home & first, "a55": ~home & first}).groupby("gid")[["h55", "a55"]].sum()
    z = z.join(c, on="gid").fillna({"h55": 0, "a55": 0})
    print("goals a game, real against the engine's rate (regulation)")
    for s, d in z.groupby("season"):
        r = dict(n=len(d), real_h=d.rh.mean(), mod_h=d.lh.mean(), real_a=d.ra.mean(), mod_a=d.la.mean(), share55=(d.h55 + d.a55).mean() / (d.rh + d.ra).mean())
        out[f"level {s}"] = r
        print(s, {k: round(float(v), 4) for k, v in r.items()})
    # spread in the first 55 minutes, each season's level divided out (1.00 = independent Poisson)
    print("\nfirst 55 minutes: variance over Poisson's, season level removed")
    mu_h, mu_a = z.lh.copy(), z.la.copy()
    for s, d in z.groupby("season"):
        mu_h[d.index] = d.lh * d.h55.sum() / d.lh.sum()
        mu_a[d.index] = d.la * d.a55.sum() / d.la.sum()
    rh, ra, mu = z.h55 - mu_h, z.a55 - mu_a, mu_h + mu_a
    rng = np.random.default_rng(7)
    idx = rng.integers(0, len(z), (3000, len(z)))
    for name, num, den in (("home side", rh ** 2, mu_h), ("away side", ra ** 2, mu_a), ("total", (rh + ra) ** 2, mu), ("margin", (rh - ra) ** 2, mu),
                           ("home x away covariance", rh * ra, np.sqrt(mu_h * mu_a))):
        n_, d_ = num.to_numpy(), den.to_numpy()
        v = n_[idx].sum(1) / d_[idx].sum(1)
        out[name] = [float(n_.sum() / d_.sum()), float(np.quantile(v, .05)), float(np.quantile(v, .95))]
        print(f"  {name:<24}{out[name][0]:.3f}  [{out[name][1]:.3f}, {out[name][2]:.3f}]")
    # rates by score state: goals per second of exposure in that state, over the side's expected rate
    print("\ngoals by the side's score state, over its expected goals for the time spent there")
    by = {g: d for g, d in e.groupby("game_id")}
    bins = ((0, 1200), (1200, 2400), (2400, 3300), (3300, 3480), (3480, 3600))
    num, den = np.zeros((len(bins), 7)), np.zeros((len(bins), 7))
    for r in z.itertuples():
        d = by.get(r.gid)
        times = d.t.to_numpy() if d is not None else np.zeros(0)
        hs = d.owner_is_home.to_numpy(bool) if d is not None else np.zeros(0, bool)
        for b, (lo, hi) in enumerate(bins):
            marks = [lo] + [t for t in times if lo < t <= hi] + [hi]
            diff = int(hs[times <= lo].sum() - (~hs[times <= lo]).sum())
            inside = [h for t, h in zip(times, hs) if lo < t <= hi]
            for seg in range(len(marks) - 1):
                sec = marks[seg + 1] - marks[seg]
                for sign, lam in ((1, r.lh), (-1, r.la)):
                    st = int(np.clip(sign * diff, -3, 3)) + 3
                    den[b, st] += lam * sec / 3600
                    if seg < len(inside) and (inside[seg] == (sign == 1)):
                        num[b, st] += 1
                if seg < len(inside):
                    diff += 1 if inside[seg] else -1
    print("  window(s)      down3+  down2  down1  level    up1    up2   up3+")
    for b, (lo, hi) in enumerate(bins):
        v = num[b] / np.maximum(den[b], 1e-9)
        out[f"state {lo}-{hi}"] = dict(ratio=v.round(4).tolist(), goals=num[b].tolist())
        print(f"  {lo:4}-{hi:<6}  " + "  ".join(f"{x:5.2f}" for x in v))
    T.safe_out(T.HERE / "diagnose.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
