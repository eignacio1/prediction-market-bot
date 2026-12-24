"""W176.4 step 6: the context hook over one saved open slate (every KXNBA points / rebounds / assists / threes market of one date in
a PRICE_ARCHIVE file, at its last quote before tip). usage: PYTHONPATH=src python3 proof.py ARCHIVE.jsonl 26DEC23 ROOT"""
import collections
import datetime as dt
import json
import resource
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.decision_trees import props_context_data as D

archive, day, root = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
tips = json.loads((root / "data" / "raw" / "nba_props" / "tips.json").read_text())
last = {}
series = tuple(f"KXNBA{s}-{day}" for s in ("PTS", "REB", "AST", "3PT"))
with archive.open() as fh:  # ledger-read-ok: local research file, read line by line
    for line in fh:
        if day not in line:
            continue
        m = json.loads(line)
        if m["ticker"].startswith(series) and m.get("status") == "active":
            last.setdefault(m["ticker"], []).append(m["run_ts"])

fn = D.context_fn(root, force=True)
rows = collections.Counter()
leaves = collections.defaultdict(collections.Counter)
no_quote_before_tip = 0
for ticker, stamps in sorted(last.items()):
    from prediction_market_bot.board_draws import legs as L
    leg = L.parse_ticker(ticker)
    date = D.L_date(leg.game_key)
    tip = next((dt.datetime.fromisoformat(v.replace("Z", "+00:00")) for k, v in tips.items()
                if k.startswith(date.isoformat()) and leg.team in k.split("|")[1:]), None)
    before = [s for s in stamps if tip and dt.datetime.fromisoformat(s.replace("Z", "+00:00")) < tip]
    if not before:
        no_quote_before_tip += 1
        continue
    rows[leg.stat] += 1
    got = fn(ticker, max(before)) or {"error": "none"}
    if "error" in got:
        leaves["error"][got["error"]] += 1
        continue
    for k in ("player_type", "role", "opp_defence", "fav", "mate_out", "usage_trend", "minutes_role"):
        v = got.get(k)
        known = v not in (None, "unknown")
        leaves[k]["known" if known else "unknown: " + str(got.get("why", {}).get(k, "no_value"))] += 1
    leaves["out_list"]["known" if got.get("out") is not None else "unknown"] += 1
    leaves["star_out"][str(got.get("star_out"))] += 1
    leaves["arm"][got.get("arm", "none (no star or key teammate out)")] += 1
    leaves["usg_basis"][str(got.get("usg_basis"))] += 1

peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
out = {"slate": day, "archive": archive.name, "rows_by_stat": dict(rows), "rows": sum(rows.values()),
       "no_quote_before_tip": no_quote_before_tip, "leaves": {k: dict(v) for k, v in leaves.items()},
       "peak_rss_mb": round(peak / (1 if sys.platform != "darwin" else 1024) / 1024, 1)}
safe_out(Path(__file__).resolve().parent / "proof.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
