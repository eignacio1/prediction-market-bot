"""SPEC "Replay": NBA prop resting orders of 2026, frozen worth against the moving one; planted arms; one fortnight.
    python3.11 12_EXPLORATORY/learn_nightly_185/replay.py <raw dir of nba_props_tree_182/pull.py>"""
from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(HERE.parent / "resting_184"), str(HERE.parent)]

import resting as R  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.decision_trees.arm_costs import fresh as F  # noqa: E402

CUT = "2026-01-01"
STATS = ("points", "rebounds", "assists", "threes")


def key_of(stat: str, side: str) -> tuple:
    return (f"NBA_PLAYER_{stat.upper()}|T2", side, "REST")


def answer(state, prior_net: float) -> bool:
    """Send or not, from what was known before the night."""
    if state is None:
        return prior_net > 0
    if prior_net > 0:
        return bool(state["on"] and state["net"] > 0)
    return bool(state["on"] and state["nights"] >= F.ON_NIGHTS and state["net"] - F.Z_ON * state["se"] > 0)


def boot(d, frozen, moving, b=2000, seed=185) -> list:
    """90% interval of (mean net per order sent, moving) - (frozen), resampling whole games."""
    g = d.assign(fs=frozen * d.w_worst, fn=frozen * 1.0, ms=moving * d.w_worst, mn=moving * 1.0).groupby("game")[["fs", "fn", "ms", "mn"]].sum().to_numpy()
    i = np.random.default_rng(seed).integers(0, len(g), size=(b, len(g)))
    s = g[i].sum(1)
    return [round(float(q), 5) for q in np.quantile(s[:, 2] / s[:, 3] - s[:, 0] / s[:, 1], [.05, .95])]


def replay(raw: Path) -> dict:
    d, digest = R.load(raw)
    d = d[(d.offer == "inside1") & (d.start == 240) & (d.wait == 210)].copy()
    d["date"] = d.date.astype(str).str[:10]
    priors = {}
    for (stat, side), t in d[d.date < CUT].groupby(["stat", "side"]):
        priors[key_of(stat, side)] = (float(t.w_worst.mean()), R.se_clustered(t, "w_worst"), int(t.game.nunique()))
    later = d[d.date >= CUT].copy()
    nights, rows = {}, {}
    for (day, stat, side), t in later.groupby(["date", "stat", "side"]):
        games = t.groupby("game").w_worst.mean()
        k = key_of(stat, side)
        nights.setdefault(day, {})[k] = (float(games.mean()), len(games))
        rows[(day, k)] = sorted(t.ticker)
    sent, seen = {}, {}
    for day in sorted(nights):
        st = F.walk(priors, seen)
        for k, p in priors.items():
            sent[(day, k)] = (answer(st.get(k), p[0]), st.get(k) and (st[k]["net"], st[k]["on"]))
        seen[day] = nights[day]
    later["frozen"] = [priors[key_of(s, x)][0] > 0 for s, x in zip(later.stat, later.side)]
    later["moving"] = [sent[(day, key_of(s, x))][0] for day, s, x in zip(later.date, later.stat, later.side)]

    def score(col):
        t = later[later[col]]
        return {"orders": len(t), "games": int(t.game.nunique()), "per_order": round(float(t.w_worst.mean()), 5), "total": round(float(t.w_worst.sum()), 2),
                "fills": int(t.worst.sum())}

    arms = {}
    for k, p in priors.items():
        stat, side = k[0].split("|")[0].split("_")[-1].lower(), k[1]
        t = later[(later.stat == stat) & (later.side == side)]
        final = F.walk(priors, nights)[k]
        arms[f"{stat}:{side}"] = {"prior": round(p[0], 5), "prior_se": round(p[1], 5), "prior_games": p[2], "after": round(float(t.w_worst.mean()), 5),
                                  "orders_after": len(t), "moving_end": round(final["net"], 5), "on_end": final["on"],
                                  "nights_sent": sum(sent[(n, k)][0] for n in nights), "nights": len(nights)}
    out = {"inputs_sha256": digest, "prior_before": CUT, "nights": len(nights), "first": min(nights), "last": max(nights),
           "frozen": score("frozen"), "moving": score("moving"), "arms": arms}
    out["moving_minus_frozen_per_order"] = round(out["moving"]["per_order"] - out["frozen"]["per_order"], 5)
    out["interval_90"] = boot(later, later.frozen.to_numpy(), later.moving.to_numpy())
    out["fortnight"] = fortnight(priors, nights, sent, rows)
    return out, later, priors, nights


def fortnight(priors, nights, sent, rows) -> dict:
    """The 14 days with most changed answers. A change is an arm sent on one night and not the night before, or the reverse."""
    days = sorted(nights)
    changes = [(b, k, sent[(a, k)][0], sent[(b, k)][0]) for a, b in zip(days, days[1:]) for k in priors if sent[(a, k)][0] != sent[(b, k)][0]]
    end = lambda s: (date.fromisoformat(s) + timedelta(days=14)).isoformat()  # noqa: E731
    start = max(days, key=lambda s: (sum(s <= c[0] < end(s) for c in changes), s <= "2026-02-01"))
    out = []
    for day, k, was, now in changes:
        if not start <= day < end(start):
            continue
        before = [n for n in days if n < day and k in nights[n]][-3:]
        out.append({"morning": day, "arm": f"{k[0]} {k[1]}", "was": was, "now": now, "worth": round(sent[(day, k)][1][0], 5),
                    "on": sent[(day, k)][1][1], "prior": round(priors[k][0], 5),
                    "last_nights": [{"night": n, "mean": round(nights[n][k][0], 4), "games": nights[n][k][1], "tickers": len(rows[(n, k)]),
                                     "first_tickers": rows[(n, k)][:3]} for n in before]})
    return {"from": start, "changes_all_season": len(changes), "changes": out}


def planted(runs: int = 100, seed: int = 186) -> dict:
    """One arm, prior +2c, 7.4c of noise a night, 6 games. Dies on night 100 (about 1 February), 200 more nights watched."""
    u = .074 * 6 ** .5
    priors = {("X|T2", "p", "REST"): (.02, u / 30, 900)}
    k = next(iter(priors))
    day = [(date(2026, 10, 21) + timedelta(days=i)).isoformat() for i in range(300)]
    out, rng = {}, np.random.default_rng(seed)

    def path(means):
        x = rng.normal(means, .074)
        return F.walk(priors, {day[i]: {k: (float(v), 6)} for i, v in enumerate(x)}, pool=False)[k]["history"]

    for name, after in (("falls_to_-2c", -.02), ("falls_to_0c", 0.0)):
        off, unsent, early = [], [], 0
        for _ in range(runs):
            h = path(np.r_[np.full(100, .02), np.full(200, after)])
            early += not h[99][2]
            off.append(next((i - 99 for i in range(100, 300) if not h[i][2]), 201))
            unsent.append(next((i - 99 for i in range(100, 300) if not h[i][2] or h[i][1] <= 0), 201))
        out[name] = {"off_within_30": sum(n <= 30 for n in off), "off_median": float(np.median(off)), "off_90th": float(np.quantile(off, .9)),
                     "never_in_200": sum(n > 200 for n in off), "not_sent_within_30": sum(n <= 30 for n in unsent),
                     "not_sent_median": float(np.median(unsent)), "already_off_before": early, "runs": runs}
    paths = [path(np.full(170, .02)) for _ in range(runs)]
    out["unlucky_+2c_170_nights"] = {"never_off": sum(all(on for _, _, on in h) for h in paths),
                                     "never_unsent": sum(all(on and v > 0 for _, v, on in h) for h in paths), "runs": runs}
    return out


if __name__ == "__main__":
    result, *_ = replay(Path(sys.argv[1]))
    result["planted"] = planted()
    safe_out(HERE / "RESULT.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "fortnight"}, indent=1))
    print(json.dumps(result["fortnight"], indent=1)[:5000])
