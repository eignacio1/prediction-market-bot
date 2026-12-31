"""W188.2 step 6: the wait arm's choice on one football slate, before and after the new lessons rows (in sample, illustration only).
The slate is the sample date with the most games, a tie taking the latest.
    python3.11 slate.py"""
from __future__ import annotations

import collections
import json
import os

import judge as J  # noqa: E402  (sets the import paths)
import resting as R
from _fence import safe_out
from prediction_market_bot.decision_trees.arm_costs.resting import rest_answer
from prediction_market_bot.decision_trees.one_machine import load_lessons
from lessons_188 import MARKETS, SOURCE


def main() -> None:
    os.environ["PM_RESTING_ARM"] = "on"
    after = load_lessons()
    before = [r for r in after if r.get("source") != SOURCE]
    days = collections.defaultdict(list)
    for game, rows in J.games("NFL"):
        days[game["date"]].append((game, rows))
    day = max(days, key=lambda d: (len(days[d]), d))
    markets = []
    for game, rows in days[day]:
        for m in rows:
            c = m["candles"]
            q = R.quote(c, [x[0] for x in c], game["start"] - 60 * J.S.PLACE) if c else None
            if q:
                kind = MARKETS[m["series"]]
                markets.append({"ticker": m["ticker"], "kind": kind, "bid": q[0], "ask": q[1],
                                "before": rest_answer("NFL", kind, "T2", *q, rows=before),
                                "after": rest_answer("NFL", kind, "T2", *q, rows=after)})
    out = {"date": day, "games": len(days[day]), "quoted": len(markets),
           "would_rest_before": sum(m["before"] is not None for m in markets),
           "would_rest_after": sum(m["after"] is not None for m in markets), "markets": markets}
    print({k: v for k, v in out.items() if k != "markets"})
    safe_out(J.HERE / "slate.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
