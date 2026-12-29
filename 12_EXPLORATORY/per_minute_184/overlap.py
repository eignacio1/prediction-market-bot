"""W184.4: does the new opponent term still help on 2023-24 once the price's own opponent term (xopp) is in? Writes OVERLAP.json.
PYTHONPATH=src python overlap.py <NBA_EVENTS raw> <rows180.pkl>"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import fit as F
from _fence import safe_out
import tonight as T
from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2

SV = F.SV


def main(raw: Path, rows_path: Path) -> None:
    fitted = json.loads((F.HERE / "FIT.json").read_text())
    consts = json.loads(Path(V2.PC.REFERENCE / "nba_props_v2_2025_26.json").read_text())
    d = T.terms(F.walk(F.box(raw, (2021,) + F.FIT)), raw)
    d["g"] = d.game_id.astype(str).str.lstrip("0")
    rows = pd.read_pickle(rows_path)
    rows = rows[rows.season == 2024].assign(g=lambda r: r.game.astype(str).str.lstrip("0"))
    x = d[d.season == 2024].merge(rows[["g", "player"] + [f"xopp_{s}" for s in SV.STATS]], left_on=["g", "person_id"],
                                  right_on=["g", "player"])
    out = {}
    for s in SV.STATS:
        k = fitted["form"][s]["k"]
        t = x[x[f"rate_{s}"].notna()]
        own = np.exp(consts["b_b"][s] * t[f"xopp_{s}"].to_numpy())
        y = t[F.COL[s]].to_numpy()
        base = np.maximum((t[f"rate_{s}"] * t["min"]).to_numpy(), 0.05)
        err = {}
        for name, extra in (("form", []), ("form_opp", ["opp"])):
            _e, _g, c = T.score(d, s, k, extra)
            err[name] = (y - base * own * np.clip(1 + T.design(t, s, k, extra) @ c, SV.LO, SV.HI)) ** 2
        out[s] = dict(F.clustered(err["form_opp"] - err["form"], t.game_id),
                      corr_with_own=round(float(np.corrcoef(t[f"opp_{s}"], t[f"xopp_{s}"])[0, 1]), 3))
    safe_out(F.HERE / "OVERLAP.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
