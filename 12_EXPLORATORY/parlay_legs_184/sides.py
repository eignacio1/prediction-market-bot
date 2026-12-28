"""W184.5 step 4: buy, sell the other side, or pass, on the SPEC's rule; what each returned after fees. Writes sides.json.
2-3 legs: the price is MODELLED (the market legs multiplied plus the mean markup real 2 and 3 leg NBA tickets paid, ``parlay_181/overpay.json``; that
file holds no results). 8+ legs: the 125-ticket-era public tickets 183.3 already read, at their traded prices, read a second time here."""
from __future__ import annotations

import collections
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

EDGE, LONGSHOT = 0.01, 0.10
fee = lambda p: 0.07 * p * (1 - p)


def decide(ours: np.ndarray, price: np.ndarray) -> np.ndarray:
    """1 buy, -1 sell the other side, 0 pass."""
    return np.where(ours - price - fee(price) >= EDGE, 1, np.where(price - ours - fee(price) >= EDGE, -1, 0))


def returns(ours, price, y, night) -> dict:
    """Cents a ticket after fees, by night: of the rule's buys and sells, and of buying or selling every ticket of the kind."""
    pick = decide(ours, price)
    buy, sell = y - price - fee(price), price - y - fee(price)
    out = {"tickets": len(y), "nights": len(set(night)), "price": round(float(price.mean()), 4), "ours": round(float(ours.mean()), 4), "hit": round(float(y.mean()), 4),
           "pass": int((pick == 0).sum())}
    for name, sign, got in (("buy", 1, buy), ("sell", -1, sell)):
        m = pick == sign
        out[name] = {"n": int(m.sum()), "nights": len(set(night[m])), "return": by_night(got[m], night[m]) if len(set(night[m])) > 1 else None}
        out[f"{name}_every"] = by_night(got, night)
    return out


def main() -> int:
    markup = json.loads((T.EXP / "parlay_181/overpay.json").read_text())["tables"]["plain"]
    mark = {n: markup[f"legs: nba {n}"]["vs_product"]["gap_c"] / 100 for n in (2, 3)}
    _legs, _counts, _engine, groups = PR.build()
    out = {"markup": mark, "modelled_price": {}, "by_pair": {}}
    for (name, size), g in sorted(groups.items()):
        price = np.clip(g["A"] + mark[size], 0.01, 0.99)
        out["modelled_price"][f"{name}|{size}"] = returns(g["B"], price, g["y"], g["night"])
    g = groups["priceable", 2]
    price = g["A"] + mark[2]
    kind = np.array(["{}|{}|{}|{}".format(*P.pair_key(t["legs"][0]["leg"], t["legs"][1]["leg"])[1:], "+".join(sorted("yes" if l["yes"] else "no" for l in t["legs"])))
                     for t in g["tickets"]])
    for k in sorted(set(kind)):
        m = kind == k
        out["by_pair"][k] = returns(g["B"][m], price[m], g["y"][m], g["night"][m])
    z = np.random.default_rng(1833).standard_normal((40_000, 40))             # parlay_gap's own draws
    rows = list(G.tickets())
    ours = np.array([G.linked(r["legs"], r["probs"], z) if len(r["legs"]) <= 40 else float(np.prod(r["probs"])) for r in rows])
    product = np.array([float(np.prod(r["probs"])) for r in rows])
    price, y, night = np.array([r["price"] for r in rows]), np.array([r["all"] for r in rows], float), np.array([r["night"] for r in rows])
    out["traded_8_plus"] = {"all": returns(ours, price, y, night), "multiplied_instead": returns(product, price, y, night)}
    for name, m in (("longshot_under_10c", price < LONGSHOT), ("10c_up", price >= LONGSHOT)):
        out["traded_8_plus"][name] = returns(ours[m], price[m], y[m], night[m])
    json.dump(out, open(safe_out(T.HERE / "sides.json"), "w"), indent=1)
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
