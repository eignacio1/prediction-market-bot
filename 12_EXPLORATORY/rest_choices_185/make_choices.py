"""W185.2: the simple rule in the shared choices format (our price was not needed; RESULT_W185_2.md), with each stat's worth at the
server's own minute. ``python3.11 make_choices.py <raw dir> > src/prediction_market_bot/decision_trees/rest_choices/nba.json``"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from table import table
from steps import node_se
from prediction_market_bot.decision_trees.one_machine import ARMS, REST, check_choices

RESTS = ("points", "threes")                  # the kinds that passed 184.3's judge


def main(raw: Path) -> None:
    d = table(raw)
    none = {a: None for a in ARMS if a != "NO_BET"}
    cells = {}
    for stat in ("points", "rebounds", "assists", "threes"):
        t = d[d.order & (d.stat == stat)]
        worth = {"net": round(float(t.worth.mean()), 5), "se": round(node_se(t), 5), "games": int(t.game.nunique()), "side": "NO",
                 "offer": "inside1", "start": 240, "cancel": 30, "fill": round(float(t.filled.astype(float).mean()), 4)}
        arms = {**none, REST: worth}
        cells[f"NBA_PLAYER_{stat.upper()}|T2"] = {"asks": ["spread"], "leaves": [
            {"when": {"spread": [0.02, 1.0]}, "arms": arms, "pick": REST if stat in RESTS else "NO_BET"},
            {"when": {}, "arms": dict(none), "pick": "NO_BET"}]}
    out = {"schema": 1, "as_of": "2026-12-28T00:00:00Z", "source": "12_EXPLORATORY/rest_choices_185", "through": str(d.date.max())[:10], "cells": cells}
    assert check_choices(out) == [], check_choices(out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
