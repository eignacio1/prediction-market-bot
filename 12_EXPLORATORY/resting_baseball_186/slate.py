"""W186.4: one baseball and one football game, before and after the new lessons rows (in-sample, illustration only). The game is the
latest one in the sample with the most markets.
    python3 slate.py"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "src"), str(HERE.parent), str(HERE.parent / "resting_184")]

import pull as P  # noqa: E402
import resting as R  # noqa: E402
import score  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.decision_trees.arm_costs.resting import rest_answer  # noqa: E402
from prediction_market_bot.decision_trees.one_machine import load_lessons  # noqa: E402


def main() -> None:
    os.environ["PM_RESTING_ARM"] = "on"
    after = load_lessons()
    new = {"mlb_quotes_2026_w186_4", "nfl_quotes_2026_w186_4"}
    before = [r for r in after if r.get("source") not in new]
    out = {}
    for sport in ("MLB", "NFL"):
        games = [P.load(f) for f in score.files(P.RAW, sport)]
        g = max(games, key=lambda g: (g["game"]["date"], len(g["rows"]), g["game"]["gid"]))
        rows = []
        for m in g["rows"]:
            c = m["candles"]
            q = R.quote(c, [x[0] for x in c], g["game"]["start"] - 60 * score.PLACE)
            if q:
                kind = score.KINDS[m["series"]][1]
                rows.append({"ticker": m["ticker"], "bid": q[0], "ask": q[1],
                             "before": rest_answer(sport, kind, "T2", *q, rows=before),
                             "after": rest_answer(sport, kind, "T2", *q, rows=after)})
        out[sport] = {"game": g["game"], "quoted": len(rows), "would_rest_before": sum(r["before"] is not None for r in rows),
                      "would_rest_after": sum(r["after"] is not None for r in rows), "markets": rows}
        print(sport, g["game"]["gid"], g["game"]["date"], "quoted", len(rows), "would rest before", out[sport]["would_rest_before"],
              "after", out[sport]["would_rest_after"])
    safe_out(HERE / "slate.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
