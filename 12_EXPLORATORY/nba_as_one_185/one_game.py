#!/usr/bin/env python3
"""W185.4: one game out of a scripts/nba_board_replay.py run: every market, the price after each switch, which switch moved it, the choice.
usage: one_game.py REPLAY_OUT GAME OUT.csv"""
import csv, json, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

B, game, dest = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
STEPS = [("today", "first.jsonl"), ("no_report", "steps/1_no_report/rows.jsonl"), ("total_v2", "steps/2_total_v2/rows.jsonl"),
         ("pace_follow", "steps/3_pace_follow/rows.jsonl"), ("tries", "steps/4_tries/rows.jsonl")]


def load(p):
    with open(B / p) as f:  # ledger-read-ok: a replay's own bounded output
        return {r["ticker"]: r for r in map(json.loads, f) if game in r["ticker"]}


V = {n: load(p) for n, p in STEPS}
side = lambda r: ((r.get("candidate_arms") or {}).get("model") or {}).get("side")  # noqa: E731
num = lambda x: "" if x is None else round(x, 4)  # noqa: E731
moved, flips = Counter(), Counter()
with open(safe_out(Path(dest).resolve()), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ticker", "yes_bid", "yes_ask"] + [f"p_{n}" for n, _ in STEPS] + ["moved_by", "model_side_before", "model_side_after",
                                                                                   "choice_before", "choice_after", "unpriced_reason"])
    for t in sorted(V["today"]):
        rs = [V[n][t] for n, _ in STEPS]
        p = [r.get("engine_p") for r in rs]
        by = [STEPS[i][0] for i in range(1, 5) if p[i] is not None and p[i - 1] is not None and abs(p[i] - p[i - 1]) >= 0.001]
        moved.update(by or ["none"])
        if side(rs[0]) != side(rs[-1]):
            flips[t.split("-")[0]] += 1
        w.writerow([t, rs[-1].get("yes_bid"), rs[-1].get("yes_ask")] + [num(x) for x in p]
                   + [";".join(by), side(rs[0]), side(rs[-1]), rs[0].get("arm"), rs[-1].get("arm"), rs[-1].get("engine_unpriced_reason") or ""])
print(json.dumps({"game": game, "markets": len(V["today"]), "moved_0.1c_or_more": moved, "model_side_flips": flips}))
