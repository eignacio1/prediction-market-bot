"""W181.6 step 5: what a parlay buyer pays over our joint price and over the product of the legs. Description, not a bet; no result is read.

    PYTHONPATH=src python3 12_EXPLORATORY/parlay_181/overpay.py
"""
from __future__ import annotations

import gzip
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pot_of_gold")]
import fit as F  # noqa: E402
import pull  # noqa: E402

from prediction_market_bot.board_draws import pairs as P  # noqa: E402
from prediction_market_bot.quant.money import fee_rate  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

WIDEST = 0.10


def mids(q: dict) -> dict:
    return {t: (v[0] + v[1]) / 2 for t, v in q.items() if v and v[0] > 0 and v[1] < 1 and 0 <= v[1] - v[0] <= WIDEST}


def block(rows: list, against: str) -> dict:
    """rows: dicts with price, fee, game and ``against`` -> the gap in cents (90% by game), the markup on the fair price and the median ratio."""
    use = [r for r in rows if r[against] is not None]
    if not use:
        return {"n": 0}
    gap = np.array([r["price"] - r[against] for r in use])
    mean, lo, hi, games = F.ratio_ci(gap, np.ones(len(use)), np.array([r["game"] for r in use]))
    return {"n": len(use), "games": games, "price_c": round(100 * float(np.mean([r["price"] for r in use])), 2),
            "fair_c": round(100 * float(np.mean([r[against] for r in use])), 2), "gap_c": round(100 * mean, 2),
            "lo_c": round(100 * lo, 2), "hi_c": round(100 * hi, 2), "fee_c": round(100 * float(np.mean([r["fee"] for r in use])), 2),
            "median_price_over_fair": round(statistics.median(r["price"] / r[against] for r in use), 3)}


def main() -> None:
    with gzip.open(pull.QUOTES, "rt") as fh:
        quotes = {x["ticker"]: x["q"] for x in map(json.loads, fh)}
    rows, drop, why, games = [], Counter(), Counter(), {}
    for r in pull.the_set():
        if r["taker"] != "yes":
            drop["taker_sold_the_parlay"] += 1
            continue
        m = mids(quotes.get(r["ticker"], {}))
        out = P.price(r["legs"], m)
        if out["product"] is None:
            drop[out["reason"]] += 1
            continue
        parsed = [P.parse(t, s) for t, s in r["legs"]]
        why[out["status"] if out["status"] == "priced" else out["reason"]] += 1
        rows.append({"price": r["price"], "fee": fee_rate(r["ticker"].split("-")[0], r["price"]), "product": out["product"], "ours": out["ours"],
                     "game": games.setdefault(parsed[0][0].game_key, len(games)), "sport": parsed[0][0].sport,
                     "prot": "prot" if out["approx"] else "plain", "legs": str(len(parsed)),
                     "type": "+".join(sorted(P.leg_type(l) for l, _ in parsed))})
    res = {"parlays": len(rows), "dropped": dict(drop), "status": dict(why), "tables": {}}
    for prot in ("plain", "prot"):
        sub = [r for r in rows if r["prot"] == prot]
        groups = defaultdict(list)
        for r in sub:
            for g in (("all", "all"), ("sport", r["sport"]), ("legs", f"{r['sport']} {r['legs']}"), ("type", f"{r['sport']} {r['type']}")):
                groups[g].append(r)
        table = {}
        for (kind, name), g in sorted(groups.items()):
            if kind == "type" and len(g) < 20:
                continue
            table[f"{kind}: {name}"] = {"vs_product": block(g, "product"), "vs_ours": block(g, "ours"),
                                        "product_on_priced": block([r for r in g if r["ours"] is not None], "product")}
        res["tables"][prot] = table
    safe_out(HERE / "overpay.json").write_text(json.dumps(res, indent=1) + "\n")
    print(res["parlays"], res["dropped"], res["status"])
    for prot, table in res["tables"].items():
        print("==", prot)
        for name, v in table.items():
            line = [name]
            for k in ("vs_product", "vs_ours", "product_on_priced"):
                b = v[k]
                line.append(f"{k} n={b['n']}" + (f" paid={b['price_c']} fair={b['fair_c']} gap={b['gap_c']} [{b['lo_c']},{b['hi_c']}] fee={b['fee_c']} med={b['median_price_over_fair']}" if b["n"] else ""))
            print(" | ".join(line))


if __name__ == "__main__":
    main()
