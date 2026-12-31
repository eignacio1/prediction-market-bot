"""W189.4 step 3: the rule, learned on 2021-22 to 2024-25 only. python fit.py -> RULE.json, FIT.txt. The arms and the scorer are
judge.py's too, so what is judged is who_plays.hold_240."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE), str(HERE.parent.parent / "src")]
from _fence import safe_out  # noqa: E402
from cause import load  # noqa: E402
from prediction_market_bot.nba_engine import who_plays as WP  # noqa: E402

FIT = (2022, 2023, 2024, 2025)
S = ("points", "rebounds", "assists", "threes")
ROLES = ("starter", "rotation", "bench")


def arm(d: pd.DataFrame, name: str) -> pd.DataFrame:
    """m0 / mu0_*: what the board holds before the rule. main: men who did not play removed through apply_absences. listed: nobody
    removed. tries: main, at the second price's minutes (player_credit min_if)."""
    if name == "listed":
        x = d.copy()
        x["m0"] = x.m_base
        for s in S:
            x[f"mu0_{s}"] = x[f"mu_{s}"]
        return x.reset_index(drop=True)
    x = d[d.played].copy()
    k = 1.0
    if name == "tries":
        x = x[x.groupby("tg").m_tries.transform("count") > 0].copy()
        k = (x.m_tries / x.m_base).fillna(1.0).to_numpy()
    x["m0"] = (x.m_abs * k).clip(upper=WP.MIN_CAP)
    for s in S:
        x[f"mu0_{s}"] = x[f"abs_{s}"] * k
    return x.reset_index(drop=True)


def learn(x: pd.DataFrame, idle_out: bool = False) -> dict:
    """named: 240 less the mean minutes of the men not counted (off the list; with idle_out also listed men who sat the team's last
    games), by how many are counted. give: how much each role's minutes moved, as a share of its expected minutes, in team-games
    where a rotation man was out or came back."""
    idle = (x.l5 == 0) if idle_out else pd.Series(False, index=x.index)
    z = x[~idle]
    g = z.groupby("tg")
    out_min = x.groupby("tg").unlisted.first() + x.m_real.where(idle, 0.0).groupby(x.tg).sum()
    t = pd.DataFrame({"n": g.size(), "sum": g.m0.sum(), "event": g.event.first()})
    t["unlisted"] = out_min.reindex(t.index)
    named = {int(n): round(240 - float(v), 1) for n, v in t[t.n >= 4].groupby("n").unlisted.mean().items()}
    y = z.merge(t[["sum"]].assign(counted=t.n), left_on="tg", right_index=True)
    y["up"] = y.counted.map(named).fillna(named[min(named)]) > y["sum"]
    y["role"] = y.m0.map(WP._role)
    give = {}
    for role in ROLES:
        row = []
        for up in (True, False):
            q = y[y.event.astype(bool) & (y.role == role) & (y.up == up)]
            r = float((q.m_real - q.m0).sum() / q.m0.sum())
            row.append(round(max(r if up else -r, 0.01), 4))
        give[role] = row
    return {"named": named, "give": give, "idle_out": idle_out}


def apply(x: pd.DataFrame, rule: dict, base_rate: bool = False) -> pd.DataFrame:
    """min1 / p_<stat>: hold_240 per team-game. base_rate: the mean at his rate before apply_absences moved it."""
    mins = np.empty(len(x))
    cols = {s: np.empty(len(x)) for s in S}
    m0 = x.m0.to_numpy()
    mu0 = {s: x[f"mu0_{s}"].to_numpy() for s in S}
    if base_rate:
        r = (x.m0 / x.m_base).to_numpy()
        mu0 = {s: x[f"mu_{s}"].to_numpy() * r for s in S}
    l5 = x.l5.astype(int).to_numpy()
    for i in x.groupby("tg").indices.values():
        new, mu, _ = WP.hold_240(m0[i].tolist(), {s: mu0[s][i].tolist() for s in S}, rule, l5[i].tolist())
        mins[i] = new
        for s in S:
            cols[s][i] = mu[s]
    out = x.copy()
    out["min1"] = mins
    for s in S:
        out[f"p_{s}"] = cols[s]
    return out


def errors(x: pd.DataFrame, after: bool) -> dict:
    """Squared error per man who played, minutes and the four stats."""
    y = x[x.played]
    e = {"minutes": ((y.min1 if after else y.m0) - y.m_real) ** 2}
    for s in S:
        e[s] = (y[f"p_{s}" if after else f"mu0_{s}"] - y[f"y_{s}"]) ** 2
    return {k: v.to_numpy() for k, v in e.items()}


def by_game(d: np.ndarray, gid: np.ndarray, b: int = 2000, seed: int = 20261002, alpha: float = 0.1) -> tuple:
    """quant/inference.cluster_bootstrap's method (mean of rows, whole games resampled, percentile interval) in numpy, for speed."""
    code = pd.factorize(gid)[0]
    s, n = np.bincount(code, weights=d), np.bincount(code)
    rng = np.random.default_rng(seed)
    means = np.array([s[i].sum() / n[i].sum() for i in (rng.integers(0, len(n), len(n)) for _ in range(b))])
    return float(d.mean()), float(np.quantile(means, alpha / 2)), float(np.quantile(means, 1 - alpha / 2))


def compare(x: pd.DataFrame, a: dict, b: dict, mask: np.ndarray, label: str, out: list) -> None:
    """b - a mean squared error, 90% interval by game."""
    gid = x[x.played].gid.astype(str).to_numpy()[mask]
    line = f"  {label:34}{int(mask.sum()):>7}"
    for k in a:
        d = (b[k] - a[k])[mask]
        mu, lo, hi = by_game(d, gid)
        line += f"  {float(a[k][mask].mean()):8.3f} {mu:+7.3f} [{lo:+.3f},{hi:+.3f}]"
    out.append(line)


def scores(d: pd.DataFrame, rules: dict, title: str, out: list, variants, arms=("main", "listed", "tries")) -> None:
    """variants: (label, key into rules, give by role). The last lines are each later version minus the first."""
    for name in arms:
        x = arm(d, name)
        if not len(x):
            continue
        out.append(f"\n== {title}, arm {name}: squared error per man who played; before, then change [90% by game]"
                   f"\n  {'':34}{'n':>7}  " + "".join(f"{k:>34}" for k in ("minutes",) + S))
        before = errors(x, False)
        star = x[x.played].star.astype(bool).to_numpy()
        got = {}
        for label, key, give in variants:
            y = apply(x, rules[key] if give else {**rules[key], "give": None}, True)
            got[label] = errors(y, True)
            for who, m in (("all", np.ones(len(star), bool)), ("stars", star)):
                compare(y, before, got[label], m, f"{label}, {who}", out)
        for label, *_ in variants[1:]:
            compare(y, got[variants[0][0]], got[label], np.ones(len(star), bool), f"{label} minus {variants[0][0]}, all", out)


VARIANTS = (("B", "plain", True), ("A idle out", "idle", False), ("B idle out", "idle", True))


if __name__ == "__main__":
    d = load(FIT)
    rules = {"plain": learn(arm(d, "main")), "idle": learn(arm(d, "main"), True)}
    safe_out(HERE / "RULE.json").write_text(json.dumps(rules["idle"], indent=1) + "\n")
    out = [f"{k}: named {r['named']}\n{k}: give [adding, removing] {r['give']}" for k, r in rules.items()]
    scores(d, rules, "fit seasons", out, VARIANTS, ("main", "listed"))
    safe_out(HERE / "FIT.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))
