"""W188.2: RESULT.json -> ``lessons/resting_nfl_w188_2.jsonl`` in 184.3's row format: every football kind and its price ranges, all
``passed: false`` (the pooled question did not pass, and no kind was judged alone). Baseball was not run, so it gets no row.
    python3 lessons_188.py > ../../src/prediction_market_bot/decision_trees/lessons/resting_nfl_w188_2.jsonl"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from prediction_market_bot.decision_trees.one_machine import check_lesson  # noqa: E402

Z90 = 1.2815515655
SOURCE = "nfl_quotes_2026_w188_2"
MARKETS = {"KXNFLREC": "NFL_PLAYER_RECEPTIONS", "KXNFLRECYDS": "NFL_PLAYER_REC_YDS", "KXNFLRSHYDS": "NFL_PLAYER_RUSH_YDS"}


def build_rows(res: dict) -> list:
    q, beside, out = res["questions"]["Q2_football"], res["beside_never_judged"], []
    cells = {**beside["each_kind_under"], **beside["ranges"]}
    for key, t in sorted(cells.items()):
        series, *rg = key.split(":")
        if t["games"] < 2:                 # no error to state
            continue
        out.append({"layer": "execution", "name": ":".join(["rest_worth", "under", *rg]), "sport": "NFL", "market": MARKETS[series],
                    "band": "T2", "value": t["mean"], "se": round((t["hi"] - t["lo"]) / (2 * Z90), 5), "games": t["games"],
                    "through": q["through"], "source": SOURCE, "passed": False, "verdict": q["verdict"], "fill": t["fill"],
                    "offer": res["rule"][0], "start": res["rule"][1], "cancel": res["rule"][2]})
    bad = [e for r in out for e in check_lesson(r)]
    if bad:
        raise ValueError(bad)
    return out


if __name__ == "__main__":
    made = build_rows(json.loads((HERE / "RESULT.json").read_text()))  # ledger-read-ok: one small result file
    sys.stdout.write("".join(json.dumps(r, sort_keys=True) + "\n" for r in made))
    print(len(made), "rows", file=sys.stderr)
