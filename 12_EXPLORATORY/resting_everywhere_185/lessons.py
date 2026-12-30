"""W185.3 step 6: RESULT.json -> ``lessons/resting_other.jsonl`` in 184.3's row format (every judged kind and its price ranges, failed and
short ones marked). No borrowed "*" row: 184.3's stays the only one.
Prints the rows (this folder's scripts do not write outside 12_EXPLORATORY):
    python3.11 12_EXPLORATORY/resting_everywhere_185/lessons.py > src/prediction_market_bot/decision_trees/lessons/resting_other.jsonl"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from prediction_market_bot.decision_trees.one_machine import check_lesson  # noqa: E402
import score  # noqa: E402

Z90 = 1.2815515655


def build_rows(res: dict) -> list:
    out = []
    for key, t in sorted({**res["kinds"], **res["ranges"]}.items()):
        series, side, *rg = key.split(":")
        sport, market = score.KINDS[series]
        kind, w = res["kinds"][f"{series}:{side}"], t["worth_worst"]
        if w["games"] < 2:                 # no error to state
            continue
        out.append({"layer": "execution", "name": ":".join(["rest_worth", side, *rg]), "sport": sport, "market": market, "band": "T2",
                    "value": w["mean"], "se": round((w["hi"] - w["lo"]) / (2 * Z90), 5), "games": w["games"], "through": kind["through"],
                    "source": f"{sport.lower()}_quotes_2025_26_w185_3", "passed": bool(kind["pass"]), "verdict": kind["verdict"],
                    "fill": t["fill_worst"], "offer": "inside1", "start": score.PLACE, "cancel": score.CANCEL})
    bad = [e for r in out for e in check_lesson(r)]
    if bad:
        raise ValueError(bad)
    return out


if __name__ == "__main__":
    made = build_rows(json.loads((HERE / "RESULT.json").read_text()))  # ledger-read-ok: one small result file
    sys.stdout.write("".join(json.dumps(r, sort_keys=True) + "\n" for r in made))
    print(len(made), "rows", file=sys.stderr)
