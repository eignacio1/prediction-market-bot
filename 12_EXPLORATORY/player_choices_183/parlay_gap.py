"""W183.3 step 2: is the parlay price low because of the legs or because of the links? Read-only, committed files only, evaluation only
(tickets are Nov-Dec 2026: nothing is fitted on them). Writes parlay_gap.json.

  PYTHONPATH=src python3 12_EXPLORATORY/player_choices_183/parlay_gap.py
"""
import collections
import itertools
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pot_of_gold"))
sys.path.insert(0, str(HERE.parents[1] / "src"))
from w171_2_score import WIDE, jl, ratio  # noqa: E402
from w171_2_pull import LEGS, LOCK, QUOTES, sample  # noqa: E402
from prediction_market_bot.board_draws import pairs as P  # noqa: E402

SETTLE = HERE.parents[1] / "04_EXECUTION/BOX_TASKS/results/20261223T071354Z_combo_rfq_settle_read.md"
BANDS = (0.15, 0.35, 0.65, 0.85, 1.01)


def band(p):
    return next(f"<{hi}" for hi in BANDS if p < hi)


def safe_out(path):   # local copy of 12_EXPLORATORY/_fence.safe_out; writes only inside this folder
    p = Path(path).resolve()
    if not p.is_relative_to(Path(__file__).resolve().parent):
        raise ValueError(f"write outside this folder: {p}")
    return p


def linked(legs, ps, z):
    """All legs hit under pairs.LINKS for same-game pairs (accepted only; others 0). Any number of legs."""
    ll = [P.parse(t, s)[0] for t, s in legs]
    rho = []
    for i in range(1, len(ll)):
        for j in range(i):
            a, b = ll[i], ll[j]
            key = P.pair_key(a, b)
            r, status, _ = P.LINKS.get(key, (0.0, "untested", 0.0))
            rho.append(r * (1 if a.yes else -1) * (1 if b.yes else -1) if status == "accepted" else 0.0)
    if not any(rho):
        return float(np.prod(ps))
    zz = z[:, :len(ps)] @ np.linalg.cholesky(P.matrix(len(ps), rho)).T
    cut = np.array([P._N.inv_cdf(min(max(p, 1e-9), 1 - 1e-9)) for p in ps])
    return float(np.mean(np.all(zz < cut, axis=1)))


def tickets():
    res = {x["ticker"]: x.get("result") for x in jl(LEGS)}
    quotes = {x["ticker"]: x["q"] for x in jl(QUOTES)}
    lk = json.loads(LOCK.read_text())
    want = {**{t: "own_game_only" for t in lk["own"]}, **{t: "shared_games" for t in lk["shared"]}}
    for r in sorted((r for r in sample() if r["ticker"] in want), key=lambda r: (r["ts"], r["ticker"])):
        ps, hits = [], []
        for t, s in r["legs"]:
            q = quotes[r["ticker"]].get(t)
            if q is None or q[1] - q[0] > WIDE + 1e-9 or res.get(t) not in ("yes", "no"):
                break
            m = (q[0] + q[1]) / 2
            ps.append(m if s == "yes" else 1 - m)
            hits.append(int(res[t] == s))
        else:
            yield {**r, "grp": want[r["ticker"]], "probs": ps, "hits": hits, "all": int(all(hits))}


def settled_125():
    rows = []
    for line in SETTLE.read_text().splitlines():
        m = re.match(r"(\d{4}-\d\d-\d\d) (\S+) (\d+) ([\d.]+) ([\d.]+) (yes|no) (\S+)$", line)
        if m:
            rows.append({"night": m[1], "n": int(m[3]), "quote": float(m[4]), "engine_p": float(m[5]), "y": int(m[6] == "yes")})
    return rows


def main():
    z = np.random.default_rng(1833).standard_normal((40_000, 40))
    rows = list(tickets())
    out = {"tickets": len(rows), "nights": len({r["night"] for r in rows})}

    # legs: each market-side once
    single = {}
    for r in rows:
        for (t, s), p, h in zip(r["legs"], r["probs"], r["hits"]):
            single[t, s] = {"night": r["night"], "p": p, "y": h, "series": t.split("-")[0].removesuffix("PROT"), "side": s}
    s = list(single.values())
    miss = lambda g: [len(g), round(float(np.mean([r["p"] for r in g])), 4), ratio(g, lambda r: r["y"] - r["p"])]
    out["leg_error"] = {"all": miss(s)}
    for name, key in (("by_price", lambda r: band(r["p"])), ("by_series", lambda r: r["series"]), ("by_side", lambda r: r["side"])):
        by = collections.defaultdict(list)
        for r in s:
            by[key(r)].append(r)
        out["leg_error"][name] = {k: miss(v) for k, v in sorted(by.items()) if len(v) >= 100}

    # tickets: hit - product (legs and links together), and hit - linked price
    for r in rows:
        r["P"] = float(np.prod(r["probs"]))
        r["J"] = linked(r["legs"], r["probs"], z) if len(r["legs"]) <= 40 else r["P"]
    t = lambda g: {"n": len(g), "hit": round(float(np.mean([r["all"] for r in g])), 4), "product": round(float(np.mean([r["P"] for r in g])), 4),
                   "linked": round(float(np.mean([r["J"] for r in g])), 4), "traded_price": round(float(np.mean([r["price"] for r in g])), 4),
                   "hit_minus_product": ratio(g, lambda r: r["all"] - r["P"]), "hit_minus_linked": ratio(g, lambda r: r["all"] - r["J"]),
                   "legs_hit_minus_mid_per_leg": ratio(g, lambda r: sum(r["hits"]) - sum(r["probs"]), lambda r: len(r["probs"]))}
    out["ticket"] = {"all": t(rows)}
    for name, key in (("by_group", lambda r: r["grp"]), ("by_legs", lambda r: "8-9" if r["n_legs"] < 10 else "10-13" if r["n_legs"] < 14 else "14+"),
                      ("by_kind", lambda r: "with_props" if any(P.parse(a, b)[0].kind == "player" for a, b in r["legs"]) else "game_lines_only")):
        by = collections.defaultdict(list)
        for r in rows:
            by[key(r)].append(r)
        out["ticket"][name] = {k: t(v) for k, v in sorted(by.items())}

    # same-game pairs, each once: both hit against product and against the linked price
    seen = {}
    for r in rows:
        leg = {tuple(x): (p, h) for x, p, h in zip(r["legs"], r["probs"], r["hits"])}
        for a, b in itertools.combinations(sorted(leg), 2):
            key = P.pair_key(P.parse(*a)[0], P.parse(*b)[0])
            if key and (a, b) not in seen:
                ps = [leg[a][0], leg[b][0]]
                seen[a, b] = {"night": r["night"], "key": "|".join(key), "status": P.LINKS.get(key, (0, "untested", 0))[1],
                              "both": leg[a][1] * leg[b][1], "P": ps[0] * ps[1], "J": linked([a, b], ps, z),
                              "legs": leg[a][1] + leg[b][1] - ps[0] - ps[1]}
    pr = list(seen.values())
    pt = lambda g: {"n": len(g), "both_minus_product": ratio(g, lambda r: r["both"] - r["P"]), "both_minus_linked": ratio(g, lambda r: r["both"] - r["J"])}
    out["pairs"] = {"all": pt(pr), "accepted_link": pt([r for r in pr if r["status"] == "accepted"]),
                    "no_link": pt([r for r in pr if r["status"] != "accepted"])}
    by = collections.defaultdict(list)
    for r in pr:
        if r["status"] == "accepted":
            by[r["key"]].append(r)
    out["pairs"]["by_accepted"] = {k: pt(v) for k, v in sorted(by.items()) if len(v) >= 30}

    # the 125 settled parlay quotes: our engine price, no leg list
    q = settled_125()
    g = lambda v: {"n": len(v), "nights": len({r["night"] for r in v}), "engine_p": round(float(np.mean([r["engine_p"] for r in v])), 4),
                   "hit": round(float(np.mean([r["y"] for r in v])), 4), "hit_minus_engine": ratio(v, lambda r: r["y"] - r["engine_p"])}
    out["quotes_125"] = {"all": g(q), "by_legs": {k: g([r for r in q if lo <= r["n"] <= hi]) for k, lo, hi in (("2", 2, 2), ("3-4", 3, 4), ("5-7", 5, 7), ("8+", 8, 99))}}

    safe_out(HERE / "parlay_gap.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
