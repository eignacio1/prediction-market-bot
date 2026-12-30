"""W187.4 SPEC "The noise test": a line arm's noise by sport, and 185.5's planted arm with it. H is not tuned here.

    PYTHONPATH=src python3 12_EXPLORATORY/lines_learn_187/noise.py"""
from __future__ import annotations

import json
from datetime import date, timedelta

import numpy as np

import common as C
from _fence import safe_out
from common import F, L

KEY = ("X|T2", "p", "REST")
NIGHTS, FALL, RUNS = 300, 100, 100
EDGE = 0.02


def keyed(d):
    """(sport, arm) -> per (cell, leaf, night) game means; sealed cells out."""
    long = []
    for arm in L.ARMS:
        z = d[d[f"n_{arm}"].notna() & ~d.market.isin(C.SEALED)][["sport", "market", "band", "leaf", "date", "sport_game", f"n_{arm}"]].copy()
        z = z.rename(columns={f"n_{arm}": "net"})
        z["arm"] = arm
        long.append(z)
    import pandas as pd

    return pd.concat(long, ignore_index=True).groupby(["sport", "arm", "market", "band", "leaf", "date", "sport_game"]).net.mean().reset_index()


def planted(res, counts, u, g0, before, after, seed=187):
    """A key whose file says +2c. Games a night are drawn from the arm's own nights, payoffs from its own games (centred)."""
    rng = np.random.default_rng(seed)
    priors = {KEY: (EDGE, u / np.sqrt(g0), g0)}
    day = [(date(2026, 10, 21) + timedelta(days=i)).isoformat() for i in range(NIGHTS)]
    off, unbet, on_170, bet_170 = [], [], 0, 0
    for _ in range(RUNS):
        g = rng.choice(counts, NIGHTS)
        nights = {}
        for i in range(NIGHTS):
            truth = before if i < FALL else after
            nights[day[i]] = {KEY: (float(truth + rng.choice(res, g[i]).mean()), int(g[i]))}
        h = F.walk(priors, nights, pool=False)[KEY]["history"]
        off.append(next((i - FALL + 1 for i in range(FALL, NIGHTS) if not h[i][2]), NIGHTS))
        unbet.append(next((i - FALL + 1 for i in range(FALL, NIGHTS) if not h[i][2] or h[i][1] <= 0), NIGHTS))
        on_170 += all(on for _, _, on in h[:170])
        bet_170 += all(on and v > 0 for _, v, on in h[:170])
    return off, unbet, on_170, bet_170


def armed(res, counts, u, g0, truth, seed=188):
    """A key the file does not bet (worth 0): share of seasons (170 nights) on which it ever earns its way on."""
    rng = np.random.default_rng(seed)
    priors = {KEY: (-EDGE, u / np.sqrt(g0), g0)}
    day = [(date(2026, 10, 21) + timedelta(days=i)).isoformat() for i in range(170)]
    got = 0
    for _ in range(RUNS):
        g = rng.choice(counts, 170)
        h = F.walk(priors, {day[i]: {KEY: (float(truth + rng.choice(res, g[i]).mean()), int(g[i]))} for i in range(170)}, pool=False)[KEY]
        s = dict(h)
        hist, n = h["history"], 0
        ever = False
        for i, (_, v, on) in enumerate(hist):
            n += 1
            total_se = s["u"] / np.sqrt(s["g0"] + sum(g[:i + 1]))      # walk's own error, without the half-life
            ever = ever or F.pick_of("NO_BET", {"REST": {"on": on, "nights": n, "net": v, "se": total_se}}) != "NO_BET"
        got += ever
    return got / RUNS


def main():
    d = C.rows()
    k = keyed(d)
    choices = {s: json.loads((C.ROOT / "src/prediction_market_bot/decision_trees/choices" / f"{s.lower()}_lines.json").read_text()) for s in L.MARKETS}
    out = {}
    for (sport, arm), z in k.groupby(["sport", "arm"]):
        cell = z.groupby(["market", "band", "leaf"]).net
        res = (z.net - cell.transform("mean")).to_numpy()
        res = res - res.mean()
        counts = z.groupby(["market", "band", "leaf", "date"]).size().to_numpy()
        per_key = z.groupby(["market", "band", "leaf"]).date.nunique()
        files = [(a["se"] * a["games"] ** .5, a["games"]) for c, v in choices[sport]["cells"].items() if c.split("|")[0] not in C.SEALED
                 for leaf in v["leaves"] for n, a in leaf["arms"].items() if n == arm and a and a.get("games", 0) >= L.MIN_GAMES]
        if not files or len(counts) < 30:
            continue
        u_file, g0 = float(np.median([f[0] for f in files])), int(np.median([f[1] for f in files]))
        u_rows = float(res.std(ddof=1))
        u = F.UNIT_NOISE                       # A1
        row = {"noise_per_game": round(u_rows, 3), "noise_in_file": round(u_file, 3), "games_a_night_mean": round(float(counts.mean()), 2),
               "nights_a_leaf_busiest_tenth": int(per_key.quantile(.9)), "nights_a_leaf_median": int(per_key.median()), "slate_nights": int(z.date.nunique())}
        off, unbet, _, _ = planted(res, counts, u, g0, EDGE, -EDGE)
        row["loser_off_within_60"] = round(sum(n <= 60 for n in off) / RUNS, 3)
        row["loser_unbet_within_60"] = round(sum(n <= 60 for n in unbet) / RUNS, 3)
        row["loser_off_median"] = float(np.median(off))
        row["loser_unbet_median"] = float(np.median(unbet))
        _, _, on_170, bet_170 = planted(res, counts, u, g0, EDGE, EDGE, seed=189)
        row["winner_on_170"] = round(on_170 / RUNS, 3)
        row["winner_bet_170"] = round(bet_170 / RUNS, 3)
        row["unpicked_loser_ever_bet"] = round(armed(res, counts, u, g0, -EDGE), 3)
        row["unpicked_winner_ever_bet"] = round(armed(res, counts, u, g0, EDGE), 3)
        out[f"{sport}:{arm}"] = row
        print(sport, arm, json.dumps(row), flush=True)
    safe_out(C.HERE / "noise.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
