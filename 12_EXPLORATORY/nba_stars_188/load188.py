"""W188.4: how full the production rosters of the 12-28 slate are, from the stores night188.sh 4 wrote (all men, not only those with a market).
usage: python load188.py  -> LOAD.txt"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(HERE.parents[1] / "src"))
from prediction_market_bot.board_draws import store  # noqa: E402

root = HERE / "_raw" / "night4" / "on" / "draws"
out = ["team              men  expected minutes  players' points  drawn team  load  solved"]
for f in sorted(root.rglob("*.npz")):
    g = store.load(str(root), "nba:" + f.stem) or store.load(str(root), f.stem)
    stamp = json.loads(g.inputs_stamp["minutes_priced_drawn"])
    for side in ("home", "away"):
        v = [x for k, x in stamp.items() if k.startswith(side + ":")]
        total = float(np.mean(getattr(g, side)))
        pts = sum(x[2] for x in v)
        out.append(f"{f.stem[-18:]:14}{side:5} {len(v):3} {sum(x[0] for x in v):17.1f} {pts:16.1f} {total:11.1f} {pts / total:5.2f}  {int(v[0][4])}")
text = "\n".join(out) + "\n"
safe_out(HERE / "LOAD.txt").write_text(text)
print(text)
