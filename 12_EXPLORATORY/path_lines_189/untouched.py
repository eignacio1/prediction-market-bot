"""Today's fields with the part on: the saved nights' rows through the live router, in one process per switch setting.

    PYTHONPATH=src:. python3 12_EXPLORATORY/path_lines_189/untouched.py <price archive dir> off|lines     (run both; the sha256 must match)"""
import hashlib
import json
import os
import resource
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def child(archive):
    sys.path.insert(0, str(HERE))
    import run
    from prediction_market_bot.decision_trees import line_answers as LA
    from prediction_market_bot.decision_trees.shadow_route import router_fields

    LA.DRAWS = run.RAW / "draws"
    digest, n, extra, errors = hashlib.sha256(), 0, 0, 0
    for sport in ("nba", "nfl", "nhl"):
        qs = run.quotes(sport, archive)
        for _, row in run.rows(sport, qs, LA.DRAWS):
            out = router_fields(row, row["market_ticker"].split("-")[0], ledger_path=str(HERE / "_raw" / "no_ledger.jsonl"))
            extra += "game_decision" in out
            errors += out["router"]["branch"] == "ERROR" or bool(out.get("game_decision", {}).get("error"))
            out.pop("game_decision", None)
            digest.update((json.dumps(row, sort_keys=True) + json.dumps(out, sort_keys=True, default=str)).encode())
            n += 1
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps({"rows": n, "with_game_decision": extra, "errors": errors, "today_sha256": digest.hexdigest(),
                      "peak_rss_mb": round(peak / (1 << 20 if sys.platform == "darwin" else 1 << 10), 1)}))


if __name__ == "__main__":
    os.environ.update({"PM_GAME_PATH": "lines" if sys.argv[2] == "lines" else "", "PM_ONE_MACHINE": ""})
    child(sys.argv[1])
