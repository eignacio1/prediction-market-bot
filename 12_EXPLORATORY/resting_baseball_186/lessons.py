"""W186.4 step 5: RESULT.json -> ``lessons/resting_mlb.jsonl`` and ``lessons/resting_nfl_new.jsonl`` in 184.3's row format (every judged
kind and its price ranges, failed and short ones marked ``passed: false``). Football's unjudged sides get no row.
Prints one sport's rows (this folder's scripts do not write outside 12_EXPLORATORY):
    python3 lessons.py baseball > ../../src/prediction_market_bot/decision_trees/lessons/resting_mlb.jsonl
    python3 lessons.py football > ../../src/prediction_market_bot/decision_trees/lessons/resting_nfl_new.jsonl"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from prediction_market_bot.decision_trees.one_machine import check_lesson  # noqa: E402
import score  # noqa: E402

Z90 = 1.2815515655
SOURCE = {"baseball": "mlb_quotes_2026_w186_4", "football": "nfl_quotes_2026_w186_4"}


def build_rows(res: dict, part: str) -> list:
    res, out = res[part], []
    ranges = {k: v for k, v in res["ranges"].items() if k.rsplit(":", 1)[0] in res["kinds"]}
    for key, t in sorted({**res["kinds"], **ranges}.items()):
        series, side, *rg = key.split(":")
        sport, market = score.KINDS[series]
        kind, w = res["kinds"][f"{series}:{side}"], t["worth_worst"]
        if w["games"] < 2:                 # no error to state
            continue
        out.append({"layer": "execution", "name": ":".join(["rest_worth", side, *rg]), "sport": sport, "market": market, "band": "T2",
                    "value": w["mean"], "se": round((w["hi"] - w["lo"]) / (2 * Z90), 5), "games": w["games"], "through": kind["through"],
                    "source": SOURCE[part], "passed": bool(kind["pass"]), "verdict": kind["verdict"], "fill": t["fill_worst"],
                    "offer": "inside1", "start": score.PLACE, "cancel": score.CANCEL})
    bad = [e for r in out for e in check_lesson(r)]
    if bad:
        raise ValueError(bad)
    return out


if __name__ == "__main__":
    made = build_rows(json.loads((HERE / "RESULT.json").read_text()), sys.argv[1])  # ledger-read-ok: one small result file
    sys.stdout.write("".join(json.dumps(r, sort_keys=True) + "\n" for r in made))
    print(len(made), "rows", file=sys.stderr)
