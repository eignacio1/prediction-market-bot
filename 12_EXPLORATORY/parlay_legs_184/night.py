"""W184.5 step 6: one night of 2-leg NBA tickets, buy | sell | pass before (the simulated game's price) and after (market legs with links).
The night is fixed by rule: the first night from 2026-02-01 with tickets. The ticket price is modelled (sides.py). Writes night.json."""
from __future__ import annotations

import collections
import json
import sys

import numpy as np

import price as PR
import sides as S
import tickets as T
from _fence import safe_out
from prediction_market_bot.decision_trees import one_machine as OM


def main() -> int:
    _legs, _counts, _engine, groups = PR.build()
    g = groups["priceable", 2]
    first = min(n for n in set(g["night"]) if str(n) >= "2026-02-01")
    m = g["night"] == first
    price = np.clip(g["A"][m] + json.loads((T.HERE / "sides.json").read_text())["markup"]["2"], 0.01, 0.99)
    y = g["y"][m]
    picks = {"before": S.decide(g["C"][m], price), "after": S.decide(g["B"][m], price)}
    name = {1: "buy", -1: "sell", 0: "pass"}
    out = {"night": str(first), "tickets": int(m.sum())}
    for k, p in picks.items():
        got = np.where(p == 1, y - price - S.fee(price), np.where(p == -1, price - y - S.fee(price), 0.0))
        out[k] = {"kinds": dict(collections.Counter(name[int(x)] for x in p)), "net_cents_all_picks": round(float(got.sum()) * 100, 1),
                  "cell_choice": dict(collections.Counter((OM.choose(OM.load_choices("nba"), "NBA_SAME_GAME_COMBO", "T3", {"price": float(q)}) or {"pick": None})["pick"]
                                                          for q in (g["C"][m] if k == "before" else g["B"][m])))}
    out["changed"] = int((picks["before"] != picks["after"]).sum())
    i = int(np.flatnonzero(picks["before"] != picks["after"])[0])
    t = [x for x, keep in zip(g["tickets"], m) if keep][i]
    out["example"] = {"legs": [[l["ticker"], "yes" if l["yes"] else "no", round(l["mid"], 3)] for l in t["legs"]],
                      "price": round(float(price[i]), 4), "simulated_game": round(float(g["C"][m][i]), 4), "market_links": round(float(g["B"][m][i]), 4),
                      "before": name[int(picks["before"][i])], "after": name[int(picks["after"][i])], "hit": int(y[i])}
    json.dump(out, open(safe_out(T.HERE / "night.json"), "w"), indent=1)
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
