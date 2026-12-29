"""W184.5 step 3, the declared refit (test 1's interval excluded the table's teammate points link): the accepted NBA pair types, one link each
by likelihood on market mids, games to 2026-01-31, pooled within a family as W181.6 does, judged on 2026-02-01 on. Writes refit.json.
``leg_corrected`` is a labelled diagnostic, not the version: the same fit with each leg's mid moved by its stat's mean miss on the fit games."""
from __future__ import annotations

import collections
import json
import sys

import numpy as np
from scipy.optimize import minimize_scalar

import price as PR
import tickets as T
from _fence import safe_out
from score import by_night, pair_rows
from prediction_market_bot.board_draws import pairs as P
from prediction_market_bot.quant.variance import partial_pool

CUT = "2026-02-01"
TYPES = [k for k, v in P.LINKS.items() if k[0] == "nba" and v[1] == "accepted"]
FAMILY = lambda k: ("same" if k[3] == "same" else "mates" if k[3] == "mates" else "opps")


def nll(r, a, b, ya, yb):
    p11 = T.both(a, b, r)
    p = np.where(ya == 1, np.where(yb == 1, p11, a - p11), np.where(yb == 1, b - p11, 1 - a - b + p11))
    return -np.log(np.clip(p, 1e-9, 1))


def fit(a, b, ya, yb, game) -> tuple:
    """(link, se clustered by game)."""
    r = float(minimize_scalar(lambda r: nll(r, a, b, ya, yb).sum(), bounds=(-0.9, 0.95), method="bounded").x)
    h = 1e-3
    up, mid, down = (nll(r + d, a, b, ya, yb) for d in (h, 0.0, -h))
    score = (up - down) / (2 * h)
    hess = float((up - 2 * mid + down).sum() / h ** 2)
    _, at = np.unique(game, return_inverse=True)
    return r, float(np.sqrt((np.bincount(at, score) ** 2).sum()) / hess)


def rows_of(legs: dict) -> dict:
    """{type: arrays} over every pair of one game's legs, both on the YES side."""
    out = collections.defaultdict(list)
    for game, pool in sorted(legs.items()):
        for i, x in enumerate(pool):
            for z in pool[:i]:
                if T.clash(x, z):
                    continue
                key = P.pair_key(x["leg"], z["leg"])
                if key in TYPES:
                    u, v = (x, z) if (x["leg"].stat, x["leg"].team) <= (z["leg"].stat, z["leg"].team) else (z, x)
                    out[key].append((x["date"], game, u["mid"], v["mid"], u["y"], v["y"], u["leg"].stat, v["leg"].stat))
    cols = ("night", "game", "a", "b", "ya", "yb", "sa", "sb")
    return {k: {c: np.array([r[i] for r in v]) for i, c in enumerate(cols)} for k, v in out.items()}


def leg_miss(legs: dict) -> dict:
    """{stat: mean of hit minus mid} over prop legs of the fit games."""
    miss = collections.defaultdict(list)
    for pool in legs.values():
        for x in pool:
            if x["leg"].kind == "player" and x["date"] < CUT:
                miss[x["leg"].stat].append(x["y"] - x["mid"])
    return {k: float(np.mean(v)) for k, v in miss.items()}


def fitted(data: dict, shift: dict) -> dict:
    raw = {}
    for k, d in data.items():
        m = d["night"] < CUT
        a = np.clip(d["a"][m] + np.array([shift.get(s, 0.0) for s in d["sa"][m]]), 0.005, 0.995)
        b = np.clip(d["b"][m] + np.array([shift.get(s, 0.0) for s in d["sb"][m]]), 0.005, 0.995)
        r, se = fit(a, b, d["ya"][m], d["yb"][m], d["game"][m])
        raw[k] = {"raw": r, "se": se, "n": int(m.sum()), "games": len(set(d["game"][m]))}
    fams = collections.defaultdict(dict)
    for k, v in raw.items():
        fams[FAMILY(k)][k] = (v["raw"], v["se"])
    for members in fams.values():
        pooled = {c["cell"]: c["shrunk"] for c in partial_pool(members, 0.95)["cells"]} if len(members) > 1 else {k: v[0] for k, v in members.items()}
        for k, v in pooled.items():
            raw[k]["link"] = round(float(v), 4)
    return raw


def pair_judge(data: dict, new: dict) -> dict:
    out = {}
    for k, d in data.items():
        m = d["night"] >= CUT
        a, b, ya, yb = d["a"][m], d["b"][m], d["ya"][m], d["yb"][m]
        out["|".join(k)] = {"n": int(m.sum()), "new_minus_table": by_night(nll(new[k], a, b, ya, yb) - nll(P.LINKS[k][0], a, b, ya, yb), d["night"][m]),
                            "both_minus_table": by_night(ya * yb - T.both(a, b, P.LINKS[k][0]), d["night"][m]),
                            "both_minus_new": by_night(ya * yb - T.both(a, b, new[k]), d["night"][m])}
    return out


def ticket_judge(groups: dict, new: dict) -> dict:
    """Log loss of new links minus the table's on the SPEC's tickets of 2026-02-01 on (accepted pairs only move)."""
    out = {}
    for (name, size), g in sorted(groups.items()):
        keep = g["night"] >= CUT
        order = [(i, j) for i in range(1, size) for j in range(i)]
        r = g["rho_market"].copy()
        for n, t in enumerate(g["tickets"]):
            for c, (i, j) in enumerate(order):
                a, b = t["legs"][i], t["legs"][j]
                key = P.pair_key(a["leg"], b["leg"]) if a["game"] == b["game"] else None
                if key in new:
                    r[n, c] = (1 if a["yes"] else -1) * (1 if b["yes"] else -1) * new[key]
        q = np.clip(PR.joint(g["mid"][keep], r[keep]), 1e-4, 1 - 1e-4)
        y, night = g["y"][keep], g["night"][keep]
        out[f"{name}|{size}"] = {"tickets": int(keep.sum()), "nights": len(set(night)),
                                 "new_minus_table": by_night(PR.loss(q, y) - PR.loss(g["B"][keep], y), night),
                                 "new_minus_multiplied": by_night(PR.loss(q, y) - PR.loss(g["A"][keep], y), night),
                                 "mean_move_cents": round(float(np.abs(q - g["B"][keep]).mean() * 100), 3)}
    return out


def main() -> int:
    legs, _counts, _engine, groups = PR.build()
    data, shift = rows_of(legs), leg_miss(legs)
    plain, corrected = fitted(data, {}), fitted(data, shift)
    new = {k: v["link"] for k, v in plain.items()}
    out = {"cut": CUT, "links": {"|".join(k): {"table": P.LINKS[k][0], **plain[k], "leg_corrected": corrected[k]["link"], "leg_corrected_se": corrected[k]["se"]} for k in data},
           "leg_miss_by_stat_fit_games": shift, "pairs_judged": pair_judge(data, new), "tickets_judged": ticket_judge(groups, new)}
    main_set = out["tickets_judged"]["priceable|2"]["new_minus_table"]
    out["accepted"] = bool(main_set[2] < 0)
    json.dump(out, open(safe_out(T.HERE / "refit.json"), "w"), indent=1)
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
