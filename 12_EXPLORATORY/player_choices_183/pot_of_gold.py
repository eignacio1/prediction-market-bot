"""W183.3 step 4: the 15c-and-under side, bought and sold, pooled by family. Props: the pooled leaves built here. Game lines: the W122 table's
rows as they are. Parlays: W171.2 public tickets at their traded price (evaluation only, post-November). Read-only; writes pot_of_gold.json."""
import json
import tomllib
from pathlib import Path

import numpy as np

from prediction_market_bot.quant.money import fee
from parlay_gap import ratio, tickets

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
def safe_out(path):   # local copy of 12_EXPLORATORY/_fence.safe_out; writes only inside this folder
    p = Path(path).resolve()
    if not p.is_relative_to(Path(__file__).resolve().parent):
        raise ValueError(f"write outside this folder: {p}")
    return p


out = {}
out["nba_props"] = {b: {k: v[f"p00-15|{k}"] for k in ("POT_OF_GOLD", "RIDE") if f"p00-15|{k}" in v} for b, v in json.load(open(HERE / "build_choices.json"))["pooled"].items()}   # ledger-read-ok: this block's own output
cells = tomllib.loads((ROOT / "src/prediction_market_bot/decision_trees/longshot_cells_w122.toml").read_text())["cell"]
for route in ("BUY_LONGSHOT", "FADE_LONGSHOT"):
    fam = {}
    for c in cells:
        if c["route"] == route and c["family"].endswith(("GAME", "SPREAD", "TOTAL")) and c["book"] == "all":
            fam.setdefault(c["sport"], []).append((c["n"], c["net_mean"]))
    out[f"game_lines_{route}"] = {s: {"cells": len(v), "n": sum(n for n, _ in v), "net": round(sum(n * m for n, m in v) / sum(n for n, _ in v), 4),
                                      "cells_above_zero": sum(m > 0 for _, m in v)} for s, v in sorted(fam.items())}
rows = [t for t in tickets() if 0 < t["price"] <= 0.15]
for name, sign in (("buy", 1), ("sell", -1)):
    nets = [sign * (t["all"] - t["price"]) - fee("KXMVECROSSCATEGORY", t["price"] if sign == 1 else 1 - t["price"], 100) / 100 for t in rows]
    nights = sorted({t["night"] for t in rows})
    by = {n: [x for x, t in zip(nets, rows) if t["night"] == n] for n in nights}
    rng = np.random.default_rng(1833)
    boot = []
    for _ in range(2000):
        pick = rng.integers(0, len(nights), len(nights))
        boot.append(sum(sum(by[nights[i]]) for i in pick) / sum(len(by[nights[i]]) for i in pick))
    out[f"parlays_{name}"] = {"tickets": len(rows), "nights": len(nights), "net": round(float(np.mean(nets)), 4),
                              "ci90": [round(float(np.quantile(boot, q)), 4) for q in (0.05, 0.95)]}
safe_out(HERE / "pot_of_gold.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
