"""W185.3: one football and one hockey game, before and after the resting arm (in-sample, illustration only). The game is the latest
one in the sample with the most markets.
    python3.11 12_EXPLORATORY/resting_everywhere_185/slate.py <raw>"""
from __future__ import annotations

import gzip
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "src"), str(HERE.parent), str(HERE.parent / "resting_184")]

import resting as R  # noqa: E402
import score  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.decision_trees.arm_costs.resting import rest_answer  # noqa: E402


def main(raw: Path) -> None:
    os.environ["PM_RESTING_ARM"] = "on"
    out = {}
    for sport in ("NFL", "NHL"):
        games = [json.loads(gzip.decompress(f.read_bytes())) for f in sorted((raw / sport).glob("*.json.gz"))]
        g = max(games, key=lambda g: (g["game"]["date"], len(g["rows"]), g["game"]["gid"]))
        rows = []
        for m in g["rows"]:
            c = m["candles"]
            q = R.quote(c, [x[0] for x in c], g["game"]["start"] - 60 * score.PLACE)
            if q:
                rows.append({"ticker": m["ticker"], "bid": q[0], "ask": q[1],
                             "rest": rest_answer(sport, score.KINDS[m["series"]][1], "T2", *q)})
        out[sport] = {"game": g["game"], "quoted": len(rows), "would_rest": sum(r["rest"] is not None for r in rows), "markets": rows}
        print(sport, g["game"]["gid"], g["game"]["date"], "quoted", len(rows), "would rest", out[sport]["would_rest"])
    safe_out(HERE / "slate.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
