"""W174.4 replay: rest a sale of YES on live NHL overs, both queue bounds, two reaction times. SPEC.md fixes every rule.
usage: python3 score.py <dir of NHL_EVENTS>    reads cache/pull.jsonl, writes fills.parquet, games.csv, results.json"""
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "src")]
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402
from prediction_market_bot.quant.money import fee_rate  # noqa: E402
from pull import PERIOD_OFF, quote_at  # noqa: E402
from _fence import safe_out  # noqa: E402

EPS, SEED, RISK, PULL = 1e-9, 1744, 5.0, 60
# variant -> (reaction seconds or None = never pulls, seconds every onset is moved later)
VARIANTS = {"r10": (10, 0), "r60": (60, 0), "r60_late30": (60, 30), "r60_late60": (60, 60), "nopull": (None, 0)}


def mid(candles, t):
    q = quote_at(candles, t)
    return None if q is None or q[1] - q[0] > 0.30 else (q[0] + q[1]) / 2


def onsets(game, goals):
    """[(wall onset, jump print found, period, owner is home)] for the game's goals, in order."""
    sched, close = game["sched"], game["close"]
    minutes = list(range((sched + PERIOD_OFF[0]) // 60 * 60 + 60, close // 60 * 60 + 61, 60))
    score = []
    for m in minutes:
        s = 0.0
        for c in game["candles"].values():
            a, b = mid(c, m - 60), mid(c, m)
            if a is not None and b is not None:
                s += max(0.0, b - a)
        score.append(s)
    clock = [(g[0] - 1) * 1200 + g[1] for g in goals]
    pred = [sched + PERIOD_OFF[0] + (g[0] - 1) * 54 * 60 + g[1] * 1.85 for g in goals]
    best, back = [], []
    for k, goal in enumerate(goals):
        cur, ptr = [-math.inf] * len(minutes), [None] * len(minutes)
        for j, m in enumerate(minutes):
            if not pred[k] - 600 <= m <= pred[k] + 2100:
                continue
            # a small pull towards the predicted time decides only between equal (flat) minutes
            here = score[j] - 1e-7 * abs(m - pred[k])
            if k == 0:
                cur[j] = here
                continue
            gap = clock[k] - clock[k - 1] + (goal[0] - goals[k - 1][0]) * 900
            for i in range(j):
                if minutes[i] + max(60, gap - 60) <= m and best[k - 1][i] + here > cur[j]:
                    cur[j], ptr[j] = best[k - 1][i] + here, i
        best.append(cur)
        back.append(ptr)
    picked = [None] * len(goals)
    if goals and minutes:
        j = max(range(len(minutes)), key=lambda x: best[-1][x])
        if best[-1][j] > -math.inf:
            for k in range(len(goals) - 1, -1, -1):
                picked[k] = minutes[j]
                j = back[k][j]
    out = []
    for k, (period, t, home) in enumerate(goals):
        m = picked[k]
        if m is None:  # no feasible alignment (market closed early or too many goals for the window)
            out.append((pred[k] + 2100, False, period, home))
            continue
        first = []
        for n, prints in game["prints"].items():
            q = quote_at(game["candles"][n], m - 60)
            if q:
                first += [u for u, p, _, who in prints if m - 60 < u <= m and who == "yes" and p >= q[1] + 0.02 - EPS]
        out.append((min(first) if first else m, bool(first), period, home))
    return out


def fills(game, ons, reaction, late):
    """[fill dicts] under both bounds. `bound` is best (at our price or above) or worst (strictly above)."""
    sched = game["sched"]
    edges = [sched + PERIOD_OFF[0], sched + PERIOD_OFF[1], sched + PERIOD_OFF[2], game["close"] + 1]
    times = [o[0] + late for o in ons]
    out = []
    for period in range(3):
        for n in game["picks"][period]:
            n = str(n)
            taken = {"best": set(), "worst": set()}
            y = 1.0 if game["result"][n] == "yes" else 0.0
            for u, price, _, who in game["prints"].get(n, []):
                if who != "yes" or not edges[period] <= u < edges[period + 1]:
                    continue
                qt = u
                if reaction is not None:
                    if any(g + reaction <= u < g + reaction + PULL for g in times):
                        continue
                    stale = [g for g in times if g <= u < g + reaction]
                    if stale:
                        qt = min(stale)  # the order still sits at its pre-goal price
                q = quote_at(game["candles"][n], int(qt) // 60 * 60)
                if q is None or not 0.02 - EPS <= q[1] <= 0.15 + EPS:
                    continue
                ask, minute = q[1], int(u) // 60
                for bound, need in (("best", ask - EPS), ("worst", ask + 0.01 - EPS)):
                    if price < need or minute in taken[bound]:
                        continue
                    taken[bound].add(minute)
                    after = [u - g for g in times if 0 <= u - g < 60]
                    before = [g - u for g in times if 0 < g - u <= 60]
                    seen = [o for o, g in zip(ons, times) if g <= u]
                    out.append({"bound": bound, "t": u, "strike": int(n), "period": period + 1, "price": ask,
                                "net": ask - y - fee_rate("KXNHLTOTAL", ask, "maker", "live"),
                                "after60": bool(after), "before60": bool(before),
                                "gap": abs(sum(1 if o[3] else -1 for o in seen))})
    return sorted(out, key=lambda f: f["t"])


def capped(rows):
    """Fills taken in time order until risk reaches $5."""
    used, got = 0.0, []
    for f in rows:
        if used + (1 - f["price"]) <= RISK + EPS:
            used += 1 - f["price"]
            got.append(f)
    return got


def betting_p(pnl, lo=-RISK, hi=1.0):
    """One-sided p for mean <= 0 of values bounded in [lo, hi] (Waudby-Smith & Ramdas capital process, fixed bet grid)."""
    x = (np.asarray(pnl, float) - lo) / (hi - lo)
    assert x.min() >= -EPS and x.max() <= 1 + EPS, "value outside the stated bounds"
    m0 = -lo / (hi - lo)
    bets = np.linspace(0.02, 0.9, 45) / m0
    capital = np.cumprod(1 + bets[None, :] * (x - m0)[:, None], axis=0).mean(axis=1)
    return float(min(1.0, 1 / capital.max()))


def cell(rows, games):
    """rows: every fill (uncapped) of one variant x bound x split; games: the split's games in date order."""
    out = {"games": len(games), "fills": len(rows)}
    by_game = defaultdict(list)
    for f in rows:
        by_game[f["event"]].append(f)
    pnl = [sum(f["net"] for f in capped(by_game[g["event"]])) for g in games]
    out["usd_per_game"] = float(np.mean(pnl))
    out["p_betting"] = betting_p(pnl)
    for key, groups in (("game", "event"), ("night", "day")):
        v = defaultdict(list)
        for f in rows:
            v[f[groups]].append(f["net"])
        mean, lo, hi = cluster_bootstrap(v, b=4000, seed=SEED, alpha=0.10)
        out[f"cents_by_{key}"] = [round(100 * mean, 3), round(100 * lo, 3), round(100 * hi, 3)] if rows else None
    out["games_with_fills"] = len({f["event"] for f in rows})
    if len(by_game) > 3:  # by_game now also holds the empty games; their sum is 0
        top = sorted(by_game, key=lambda g: sum(f["net"] for f in by_game[g]))[-3:]
        rest = [f["net"] for f in rows if f["event"] not in top]
        out["cents_without_best3"] = round(100 * float(np.mean(rest)), 3)
        out["usd_per_game_without_best3"] = float(np.mean([p for p, g in zip(pnl, games) if g["event"] not in top]))
    out["losing_contracts"] = sum(f["net"] < 0 for f in rows)
    return out, pnl


def slice_of(rows, key):
    d = defaultdict(list)
    for f in rows:
        d[key(f)].append(f["net"])
    return {str(k): [len(v), round(100 * float(np.mean(v)), 3), round(float(sum(v)), 2)] for k, v in sorted(d.items())}


def bad_night(pnl, night_sizes, draws=200_000):
    """Full-slate nights built by resampling sampled games: the sample holds only one or two games of most nights."""
    rng = np.random.default_rng(SEED)
    sizes = rng.choice(np.asarray(night_sizes), draws)
    flat = rng.choice(np.asarray(pnl), int(sizes.sum()))
    nights = np.add.reduceat(flat, np.concatenate([[0], np.cumsum(sizes)[:-1]]))
    s = np.sort(nights)
    return {"games_per_night_median": float(np.median(night_sizes)), "median": float(np.median(s)),
            "mean": float(s.mean()), "p05": float(np.quantile(s, 0.05)), "p01": float(np.quantile(s, 0.01)),
            "mean_worst_1pct": float(s[: max(1, draws // 100)].mean()),
            "share_nights_below_zero": float((s < 0).mean()),
            "worst_game_seen": float(min(pnl)), "share_games_below_zero": float(np.mean(np.asarray(pnl) < 0)),
            "hard_bound_largest_night": -RISK * max(night_sizes)}


def self_check():
    g = {"sched": 0, "close": 12000, "picks": [[9], [], []], "result": {"9": "yes"},
         "candles": {"9": [[480, 0.04, 0.06], [1020, 0.04, 0.06], [1080, 0.18, 0.20]]},
         "prints": {"9": [[600, 0.06, 1, "yes"], [1030, 0.12, 1, "yes"], [1085, 0.06, 1, "yes"], [1100, 0.21, 1, "yes"]]}}
    ons = onsets(g, [(1, 260, True)])
    assert ons[0][:2] == (1030, True), ons
    best = [f for f in fills(g, ons, 10, 0) if f["bound"] == "best"]
    worst = [f for f in fills(g, ons, 10, 0) if f["bound"] == "worst"]
    assert [f["t"] for f in best] == [600, 1030] and best[1]["price"] == 0.06 and best[1]["net"] < 0  # run over
    assert [f["t"] for f in worst] == [1030]
    assert betting_p([0.1] * 3000) < 0.05 and betting_p([-0.1] * 100) == 1.0


def main(store):
    self_check()
    store = Path(store)
    ev = {s: pd.read_parquet(store / f"events_{s}.parquet",
                             columns=["game_id", "sort_order", "period", "period_type", "time_in_period_s", "type",
                                      "owner_is_home"]) for s in (2025, 2026)}
    goals = {}
    for s, e in ev.items():
        e = e[(e["type"] == "goal") & (e.period_type != "SO")].sort_values(["game_id", "sort_order"])
        for gid, d in e.groupby("game_id"):
            goals[int(gid)] = [(int(p), float(t), bool(h)) for p, t, h in
                               zip(d.period, d.time_in_period_s, d.owner_is_home)]
    games = [json.loads(x) for x in (HERE / "cache" / "pull.jsonl").open()]
    games.sort(key=lambda g: (g["day"], g["event"]))
    frame = json.loads((HERE / "cache" / "frame.json").read_text())
    all_fills, jumps, ngoals = [], 0, 0
    for g in games:
        ons = onsets(g, goals.get(g["game_id"], []))
        jumps += sum(o[1] for o in ons)
        ngoals += len(ons)
        for name, (reaction, late) in VARIANTS.items():
            for f in fills(g, ons, reaction, late):
                all_fills.append({**f, "variant": name, "event": g["event"], "day": g["day"], "split": g["split"]})
    res = {"games": len(games), "by_split": {s: sum(g["split"] == s for g in games) for s in ("fit", "judge")},
           "goals": ngoals, "goals_with_jump_print": jumps,
           "truncated_print_pulls": sum(not v for g in games for v in g["complete"].values()), "cells": {}}
    nights = list(frame["nights"].values())
    pnls = []
    for split in ("fit", "judge", "both"):
        part = [g for g in games if split in (g["split"], "both")]
        for name in VARIANTS:
            for bound in ("best", "worst"):
                rows = [f for f in all_fills if f["variant"] == name and f["bound"] == bound
                        and split in (f["split"], "both")]
                c, pnl = cell(rows, part)
                c["usd_per_night"] = c["usd_per_game"] * float(np.mean(nights))
                if name in ("r10", "r60"):
                    c["period"] = slice_of(rows, lambda f: f["period"])
                    c["score_gap"] = slice_of(rows, lambda f: min(f["gap"], 3))
                    c["price"] = slice_of(rows, lambda f: "02-05c" if f["price"] < 0.055 else
                                          "06-10c" if f["price"] < 0.105 else "11-15c")
                    c["after_goal_60s"] = slice_of(rows, lambda f: "yes" if f["after60"] else "no")
                    c["before_onset_60s"] = slice_of(rows, lambda f: "yes" if f["before60"] else "no")
                    c["season"] = slice_of(rows, lambda f: f["day"][:7])
                    c["night"] = bad_night(pnl, nights)
                res["cells"][f"{split}|{name}|{bound}"] = c
                if split == "both":
                    pnls += [{"event": g["event"], "variant": name, "bound": bound, "split": g["split"], "day": g["day"],
                              "usd": round(v, 4)} for g, v in zip(part, pnl)]
    pd.DataFrame(all_fills).to_parquet(safe_out(HERE / "fills.parquet"), compression="zstd", index=False)
    pd.DataFrame(pnls).to_csv(safe_out(HERE / "games.csv"), index=False)
    safe_out(HERE / "results.json").write_text(json.dumps(res, indent=1))
    print({k: res[k] for k in res if k != "cells"})
    for k, c in res["cells"].items():
        print(f"{k:28s} fills {c['fills']:5d} c/contract {c['cents_by_game']} $/game {c['usd_per_game']:+.4f} "
              f"$/night {c['usd_per_night']:+.3f} p {c['p_betting']:.3f} wo3 {c.get('cents_without_best3')}")


if __name__ == "__main__":
    main(sys.argv[1])
