"""W171.2 (EXPLORATORY): score the locked set. Reads only the committed gz files. Night-clustered 90% bootstrap (seed 171).

  python3 12_EXPLORATORY/pot_of_gold/w171_2_score.py      # writes w171_2_result.json
  ... w171_2_score.py --no-scalar                         # the sample as W169.1 published it: w171_2_result_noscalar.json

The 8+ shared-game 'scalar' combos (w171_2_scalar.py) enter at weight w = 600 / shared population, the locked set's sampling rate.
No own-game 8+ combo settled scalar.

Pair lift = (both hit + K) / (expected + K), K=20 (shrunk to 1), leave-the-combo's-night-out, pair types with >= 50 distinct market pairs.
  price-based (primary): expected = sum of the two leg mids (controls for the line), from the priced combos' same-game pairs.
  results-only (sensitivity): all 13,877 combos' legs; expected = product of hit rates by (series, side, strike).
A same-game group is re-priced over DISJOINT pairs (most common type first); 'allpairs' multiplies every pair (capped at the smallest leg).
"""
import collections
import gzip
import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))
import combo_public_settle as cps  # noqa: E402
from prediction_market_bot.quant.money import fee_rate  # noqa: E402
from w171_2_pull import LEGS, LOCK, QUOTES, group, sample  # noqa: E402

K, MIN_TYPE, WIDE, MARGINS = 20.0, 50, 0.10, (0.0025, 0.005, 0.01)


def jl(path):
    with gzip.open(path, "rt") as fh:
        return [json.loads(x) for x in fh]


def ratio(rows, num, den=lambda r: 1.0):
    """[mean, lo, hi]: sum(num)/sum(den), nights resampled whole."""
    by = collections.defaultdict(lambda: [0.0, 0.0])
    for r in rows:
        by[r["night"]][0] += r.get("w", 1.0) * num(r)
        by[r["night"]][1] += r.get("w", 1.0) * den(r)
    if not by:
        return None
    a = np.array(list(by.values()))
    s = a[np.random.default_rng(171).integers(0, len(a), (4000, len(a)))].sum(1)
    s = s[s[:, 1] > 0]
    return [round(float(x), 5) for x in (a[:, 0].sum() / a[:, 1].sum(), *np.percentile(s[:, 0] / s[:, 1], [5, 95]))]


def cw(rows, f):
    return ratio(rows, lambda r: r["contracts"] * f(r), lambda r: r["contracts"])


def parse(t):
    p = t.split("-")
    series, matchup = p[0].removesuffix("PROT"), p[1][7:]
    code = p[2]
    team = next((code[:n] for n in (3, 2) if code[:n].isalpha() and (matchup.startswith(code[:n]) or matchup.endswith(code[:n]))), None)
    return {"series": series, "event": p[1][:7] + matchup, "team": team, "player": code if len(p) == 4 else None, "strike": p[-1]}


def pair_type(a, sa, b, sb):
    A, B = parse(a), parse(b)
    if A["player"] and A["player"] == B["player"]:
        rel = "same_player"
    elif A["team"] and B["team"]:
        rel = "same_team" if A["team"] == B["team"] else "opp_team"
    else:
        rel = "game"
    return (rel, *sorted([f"{A['series']}:{sa}", f"{B['series']}:{sb}"]))


def same_game_pairs(legs):
    by = collections.defaultdict(list)
    for t, s in legs:
        by[t.split("-")[1]].append((t, s))
    for g in by.values():
        yield from itertools.combinations(sorted(g), 2)


def lift_table(obs):
    """obs: {pair: (night, type, both, expected)} -> f(type, night) = shrunk leave-night-out lift."""
    tot, night, n = collections.defaultdict(lambda: [0.0, 0.0]), collections.defaultdict(lambda: [0.0, 0.0]), collections.Counter()
    for nt, ty, o, e in obs.values():
        for d in (tot[ty], night[ty, nt]):
            d[0] += o
            d[1] += e
        n[ty] += 1

    def f(ty, nt):
        if n[ty] < MIN_TYPE:
            return 1.0
        o, e = tot[ty]
        no, ne = night.get((ty, nt), (0.0, 0.0))
        return (o - no + K) / (e - ne + K)

    return f, n, tot


def joint(r, probs, lift, freq, all_pairs):
    p = float(np.prod(probs))
    used, mult = set(), 1.0
    pairs = [(pair_type(a, sa, b, sb), a, b) for (a, sa), (b, sb) in same_game_pairs(r["legs"])]
    for ty, a, b in sorted(pairs, key=lambda x: (-freq[x[0]], x[1], x[2])):
        if all_pairs or (a not in used and b not in used and freq[ty] >= MIN_TYPE):
            used |= {a, b}
            mult *= lift(ty, r["night"])
    return min(p * mult, min(probs))


def main(with_scalar=True):
    rows = sample()
    res = {x["ticker"]: x.get("result") for x in jl(LEGS)}
    quotes = {x["ticker"]: x["q"] for x in jl(QUOTES)}
    lk = json.loads(LOCK.read_text())
    want = {**{t: "own" for t in lk["own"]}, **{t: "shared" for t in lk["shared"]}}
    locked = sorted((r for r in rows if r["ticker"] in want), key=lambda r: (r["ts"], r["ticker"]))
    scal = [r for r in jl(HERE / "w171_2_scalar.jsonl.gz") if "q" in r] if with_scalar else []
    for r in scal:
        quotes[r["ticker"]] = r["q"]
        res.update({t: v for t, v in r["r"].items() if t not in res})
        want[r["ticker"]] = "shared"
    w = lk["shared"].__len__() / lk["shared_pop"]
    locked = sorted(locked + [{**r, "w": w} for r in scal], key=lambda r: (r["ts"], r["ticker"]))
    out = {"scalar_added": {"n": len(scal), "weight": round(w, 4), "contracts": round(sum(r["contracts"] for r in scal)),
                            "seller_paid_usd": round(sum(r["contracts"] * r["y"] for r in scal)), "premium_usd": round(sum(r["contracts"] * r["price"] for r in scal))},
           "n_locked": collections.Counter(want.values()), "drops": {}, "leg_result_missing": sum(v not in ("yes", "no") for v in res.values())}
    # combo result against its legs
    chk = [(r["y"], int(all(res.get(t) == s for t, s in r["legs"]))) for r in rows if all(res.get(t) in ("yes", "no") for t, _ in r["legs"])]
    out["combo_vs_legs"] = {"checked": len(chk), "disagree": sum(a != b for a, b in chk)}

    sets = {}
    for ver in ("strict", "carried"):
        kept, why = [], collections.defaultdict(list)
        for r in locked:
            probs, bad = [], None
            for t, s in r["legs"]:
                q = quotes[r["ticker"]].get(t)
                # strict: the newest candle must be later than the window's first minute boundary (the carried-forward slot)
                if q is None or (ver == "strict" and q[2] >= 540):
                    bad = "missing"
                    break
                if q[1] - q[0] > WIDE + 1e-9:
                    bad = "wide"
                    break
                m = (q[0] + q[1]) / 2
                probs.append(m if s == "yes" else 1 - m)
            x = {**r, "grp": want[r["ticker"]]}
            if bad:
                why[x["grp"], bad].append(x)
            else:
                kept.append({**x, "probs": probs, "P": float(np.prod(probs))})
        sets[ver] = kept
        out["drops"][ver] = {f"{g}:{b}": {"n": len(v), "price_minus_y_cw": cw(v, lambda r: r["price"] - r["y"])} for (g, b), v in sorted(why.items())}

    # pair lifts
    priced, hitrate, seen = {}, collections.defaultdict(lambda: [0, 0]), {}
    mk = {}
    for r in sorted(rows, key=lambda r: (r["ts"], r["ticker"])):
        for t, s in r["legs"]:
            if res.get(t) in ("yes", "no"):
                mk[t, s] = int(res[t] == s)
    for (t, s), y in mk.items():
        h = hitrate[parse(t)["series"], s, parse(t)["strike"]]
        h[0] += y
        h[1] += 1
    for r in rows:
        for a, b in same_game_pairs(r["legs"]):
            if (a, b) in seen or a not in mk or b not in mk:
                continue
            e = 1.0
            for t, s in (a, b):
                h = hitrate[parse(t)["series"], s, parse(t)["strike"]]
                e *= h[0] / h[1]
            seen[a, b] = (r["night"], pair_type(*a, *b), mk[a] * mk[b], e)
    for r in sets["carried"]:
        p = dict(zip(map(tuple, r["legs"]), r["probs"]))
        for a, b in same_game_pairs(r["legs"]):
            if (a, b) not in priced and a in mk and b in mk:
                priced[a, b] = (r["night"], pair_type(*a, *b), mk[a] * mk[b], p[a] * p[b])
    tables = {"price": lift_table(priced), "results": lift_table(seen)}
    out["lift_top"] = {}
    for name, (f, n, tot) in tables.items():
        out["lift_top"][name] = [{"type": " | ".join(ty), "pairs": c, "both": round(tot[ty][0]), "expected": round(tot[ty][1], 1), "lift": round(f(ty, None), 3)}
                                 for ty, c in n.most_common(15)]
    single = {}
    for r in sets["carried"]:
        for (t, s), q in zip(r["legs"], r["probs"]):
            single[t, s] = (q, mk.get((t, s)), r["night"])
    out["single_leg_hit_minus_mid"] = ratio([{"night": n, "q": q, "y": y} for q, y, n in single.values() if y is not None], lambda r: r["y"] - r["q"])

    for ver, kept in sets.items():
        for r in kept:
            for name, (f, n, _) in tables.items():
                r[f"J_{name}"] = joint(r, r["probs"], f, n, False) if r["grp"] == "shared" else r["P"]
            r["J_allpairs"] = joint(r, r["probs"], tables["price"][0], tables["price"][1], True) if r["grp"] == "shared" else r["P"]

        v = out[ver] = {"markup": {}, "corr": {}, "curse": {}, "night": {}}
        for g in ("own", "shared"):
            gr = [r for r in kept if r["grp"] == g]
            for b, lo, hi in (("all", 8, 999), ("8-9", 8, 9), ("10-11", 10, 11), ("12+", 12, 999)):
                s = [r for r in gr if lo <= r["n_legs"] <= hi]
                v["markup"][f"{g}:{b}"] = {"n": len(s), "median": round(float(np.median([r["price"] - r["P"] for r in s])), 5),
                                           "mean_cw": cw(s, lambda r: r["price"] - r["P"]), "mean_eq": ratio(s, lambda r: r["price"] - r["P"]),
                                           "price": cw(s, lambda r: r["price"]), "P": cw(s, lambda r: r["P"]), "hit": cw(s, lambda r: r["y"])}
            c = v["corr"][g] = {"n": len(gr), "yes": round(sum(r.get("w", 1.0) * r["y"] for r in gr), 2)}
            for w, fn in (("cw", cw), ("eq", ratio)):
                for k in ("P", "J_price", "J_results", "J_allpairs"):
                    c[f"{w}:{k}"] = {"level": fn(gr, lambda r: r[k])[0], "realised_minus": fn(gr, lambda r: r["y"] - r[k]),
                                     "price_minus": fn(gr, lambda r: r["price"] - r[k])}
                c[f"{w}:price_minus_realised"] = fn(gr, lambda r: r["price"] - r["y"])
            for m in MARGINS:
                for tk, sub in (("any", gr), ("taker_yes", [r for r in gr if r["taker"] == "yes"])):
                    for base in ("P", "J_price"):
                        def net(r, base=base, m=m):
                            a = r[base] + m
                            return a - r["y"] - fee_rate("KXMVE", a, side="maker")
                        won = [r for r in sub if r[base] + m <= r["price"]]
                        lost = [r for r in sub if r[base] + m > r["price"]]
                        d = {"won_n": len(won), "lost_n": len(lost)}
                        for w, fn in (("eq", ratio), ("cw", cw)):
                            d[f"{w}:won"], d[f"{w}:not_won"] = fn(won, net), fn(lost, net)
                            d[f"{w}:won_minus_not"] = None if not (won and lost) else round(d[f"{w}:won"][0] - d[f"{w}:not_won"][0], 5)
                            d[f"{w}:won_hit_minus_base"] = fn(won, lambda r: r["y"] - r[base])
                            d[f"{w}:not_won_hit_minus_base"] = fn(lost, lambda r: r["y"] - r[base])
                        d["eq:not_won_at_traded"] = ratio(lost, lambda r: r["price"] - r["y"] - fee_rate("KXMVE", r["price"], side="maker"))
                        v["curse"][f"{g}:{m * 100:g}c:{tk}:{base}"] = d
        for g in ("own", "shared", "both"):
            for base in ("P", "J_price"):
                won = [r for r in kept if (g == "both" or r["grp"] == g) and r[base] + 0.01 <= r["price"]]
                for r in won:
                    r["net"] = r[base] + 0.01 - r["y"] - fee_rate("KXMVE", r[base] + 0.01, side="maker")
                    r["coll"] = 1 - (r[base] + 0.01)
                nights = collections.defaultdict(list)
                for r in won:
                    nights[r["night"]].append(r)
                pnl = {n: sum(r.get("w", 1.0) * r["net"] for r in s) for n, s in nights.items()}
                worst = min(pnl, key=pnl.get)
                losers = [r for r in nights[worst] if r["net"] < 0]
                gross = sum(-r.get("w", 1.0) * r["net"] for r in losers)
                top = collections.Counter((t, s) for r in losers for t, s in r["legs"]).most_common(1)
                total = sum(pnl.values())
                d = {"won": len(won), "nights": len(pnl), "nights_lost": sum(x < 0 for x in pnl.values()), "total_net": round(total, 3),
                     "collateral": round(sum(r.get("w", 1.0) * r["coll"] for r in won), 1), "coll_per_dollar": round(sum(r.get("w", 1.0) * r["coll"] for r in won) / total, 1) if total > 0 else None,
                     "mean_night_coll": round(sum(r.get("w", 1.0) * r["coll"] for r in won) / len(pnl), 1), "worst_night": worst, "worst_pnl": round(pnl[worst], 3),
                     "worst_n": len(nights[worst]), "worst_losers": len(losers), "worst_gross_loss": round(gross, 3), "best_night": round(max(pnl.values()), 3)}
                if top:
                    leg = top[0][0]
                    hit = [r for r in losers if list(leg) in r["legs"]]
                    d.update(top_leg=" ".join(leg), top_leg_losers=len(hit), top_leg_share=round(sum(-r.get("w", 1.0) * r["net"] for r in hit) / gross, 2),
                             top_leg_in_n=sum(list(leg) in r["legs"] for r in nights[worst]))
                v["night"][f"{g}:{base}"] = d
    cps.safe_out(HERE / ("w171_2_result.json" if with_scalar else "w171_2_result_noscalar.json")).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, separators=(",", ":"))[:300])


if __name__ == "__main__":
    main("--no-scalar" not in sys.argv[1:])
