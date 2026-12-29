"""W184.5 step 3: why tickets people bought show teammates' points hitting together 7c more than our link, and last season does not.
Tests 1-5 are the SPEC's; test 6 (leg error) was added after 1 was read and is labelled so. The public tickets are read, never fitted on."""
from __future__ import annotations

import collections
import itertools
import json
import sys

import numpy as np

import price as PR
import tickets as T
from _fence import safe_out
from score import by_night
from prediction_market_bot.board_draws import pairs as P

sys.path.insert(0, str(T.EXP / "player_choices_183"))
import parlay_gap as G  # noqa: E402

KEY = ("nba", "points", "points", "mates")


def season(legs: dict) -> list:
    out = []
    for game, pool in sorted(legs.items()):
        for i, x in enumerate(pool):
            for z in pool[:i]:
                if not T.clash(x, z) and P.pair_key(x["leg"], z["leg"]) == KEY:
                    out.append({"night": x["date"], "a": x, "b": z, "y": x["y"] * z["y"]})
    return out


def gap(rows: list, link: float, at: str = "mid") -> dict:
    night = [r["night"] for r in rows]
    y, a, b = (np.array(v, float) for v in ([r["y"] for r in rows], [r["a"][at] for r in rows], [r["b"][at] for r in rows]))
    return {"n": len(rows), "nights": len(set(night)), "both_minus_product": by_night(y - a * b, night),
            "both_minus_linked": by_night(y - T.both(a, b, link), night)}


def public() -> tuple:
    """Every accepted-link same-game pair on the public tickets, each (market, side) pair once; and every leg once."""
    pairs, legs = {}, {}
    for r in G.tickets():
        leg = {tuple(x): (p, h) for x, p, h in zip(r["legs"], r["probs"], r["hits"])}
        for x, (p, h) in leg.items():
            parsed = P.parse(*x)[0]
            legs[x] = {"night": r["night"], "p": p, "y": h, "series": x[0].split("-")[0].removesuffix("PROT"), "side": x[1]}
        for a, b in itertools.combinations(sorted(leg), 2):
            la, lb = P.parse(*a)[0], P.parse(*b)[0]
            key = P.pair_key(la, lb)
            rho, status, _ = P.LINKS.get(key, (0.0, "untested", 0.0))
            if status != "accepted" or (a, b) in pairs:
                continue
            sign = (1 if la.yes else -1) * (1 if lb.yes else -1)
            pairs[a, b] = {"night": r["night"], "key": key, "rho": rho * sign, "sides": "|".join(sorted((a[1], b[1]))),
                           "a": {"mid": leg[a][0], "y": leg[a][1], "s": (a[0].split("-")[0].removesuffix("PROT"), a[1])},
                           "b": {"mid": leg[b][0], "y": leg[b][1], "s": (b[0].split("-")[0].removesuffix("PROT"), b[1])},
                           "y": leg[a][1] * leg[b][1], "game": la.game_key,
                           "who": tuple(sorted((f"{la.team} {la.player}", f"{lb.team} {lb.player}")))}
    return list(pairs.values()), list(legs.values())


def public_gap(rows: list) -> dict:
    night = [r["night"] for r in rows]
    y, a, b, rho = (np.array(v, float) for v in ([r["y"] for r in rows], [r["a"]["mid"] for r in rows], [r["b"]["mid"] for r in rows], [r["rho"] for r in rows]))
    return {"n": len(rows), "nights": len(set(night)), "both_minus_linked": by_night(y - T.both(a, b, rho), night)}


def one_per(rows: list, key) -> dict:
    """The mean gap with every group counted once."""
    groups = collections.defaultdict(list)
    for r in rows:
        y, a, b = r["y"], r["a"]["mid"], r["b"]["mid"]
        groups[key(r)].append((r["night"], y - float(T.both(a, b, r["rho"]))))
    night = [v[0][0] for v in groups.values()]
    mean = np.array([np.mean([x for _, x in v]) for v in groups.values()])
    return {"n": len(groups), "both_minus_linked": by_night(mean, night)}


def leg_error(rows: list, legs: list) -> dict:
    """Test 6 (added after test 1): the gap left once each leg's own price is corrected by the public legs' mean miss of its series and side."""
    miss = collections.defaultdict(list)
    for leg in legs:
        miss[leg["series"], leg["side"]].append(leg["y"] - leg["p"])
    shift = {k: float(np.mean(v)) for k, v in miss.items()}
    night = [r["night"] for r in rows]
    y, a, b, rho = (np.array(v, float) for v in ([r["y"] for r in rows], [r["a"]["mid"] for r in rows], [r["b"]["mid"] for r in rows], [r["rho"] for r in rows]))
    ca = np.clip(a + [shift[r["a"]["s"]] for r in rows], 0.01, 0.99)
    cb = np.clip(b + [shift[r["b"]["s"]] for r in rows], 0.01, 0.99)
    return {"gap_from_legs": by_night(T.both(ca, cb, rho) - T.both(a, b, rho), night), "gap_left": by_night(y - T.both(ca, cb, rho), night),
            "leg_a_hit_minus_mid": by_night(np.array([r["a"]["y"] for r in rows]) - a, night),
            "leg_b_hit_minus_mid": by_night(np.array([r["b"]["y"] for r in rows]) - b, night)}


def main() -> int:
    legs, _ = T.legs()
    link = P.LINKS[KEY][0]
    rows = season(legs)
    early = [r for r in rows if r["a"]["early"] is not None and r["b"]["early"] is not None]
    out = {"table_link": link, "1_season_60min": gap(rows, link), "2_same_pairs_4h": {"at_4h": gap(early, link, "early"), "at_60min": gap(early, link)}}
    half = lambda r: "both_50_up" if min(r["a"]["mid"], r["b"]["mid"]) >= 0.5 else "both_under_50" if max(r["a"]["mid"], r["b"]["mid"]) < 0.5 else "one_each"
    out["3_by_price"] = {k: gap([r for r in rows if half(r) == k], link) for k in ("both_50_up", "one_each", "both_under_50")}
    out["3_by_stars_out"] = {k: gap([r for r in rows if (r["a"]["stars_out"] > 0 or r["b"]["stars_out"] > 0) == v], link)
                             for k, v in (("a_star_out", True), ("none_out", False))}
    everything, public_legs = public()
    pm = [r for r in everything if r["key"] == KEY]
    by = collections.defaultdict(list)
    for r in pm:
        by[r["sides"]].append(r)
    out["4_public_by_side"] = {"all": public_gap(pm), **{k: public_gap(v) for k, v in sorted(by.items())}}
    out["5_public_once_per"] = {"player_pair": one_per(pm, lambda r: r["who"]), "game": one_per(pm, lambda r: r["game"])}
    out["6_leg_error_added_after_1"] = {"teammate_points": leg_error(pm, public_legs), "all_accepted": leg_error(everything, public_legs),
                                       "all_accepted_gap": public_gap(everything)}
    refit = out["1_season_60min"]["both_minus_linked"]
    out["refit"] = bool(refit[1] > 0 or refit[2] < 0)
    json.dump(out, open(safe_out(T.HERE / "links.json"), "w"), indent=1)
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
