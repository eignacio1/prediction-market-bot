"""Window pilot for Wave 189: on Wave 183's own past game-line rows, how often does a 3-cent move of OUR price change (a) the frozen pick, (b) the lean? No outcome is read."""
import collections, csv, gzip, io, sys
from pathlib import Path
from prediction_market_bot.decision_trees.game_path import lean
from prediction_market_bot.pregame_shadow.fees import fee_k007
ROOT = Path(__file__).resolve().parents[2]
rows = list(csv.DictReader(io.TextIOWrapper(gzip.open(ROOT / "12_EXPLORATORY/line_choices_183/rows.csv.gz"), "utf-8")))
if "--cols" in sys.argv:
    print(len(rows), rows[0]); raise SystemExit
n, moved, lean_on = (collections.Counter() for _ in range(3))
for r in rows:
    try:
        mid = float(r["mid"]); p = float(r["our_p"]) if r.get("our_p") else mid + float(r["gap"]); h = float(r["spread"]) / 2 if r.get("spread") else 0.01
    except (KeyError, ValueError):
        continue
    s, bid, ask = r["sport"] + " " + r["market"].split("_", 1)[1], mid - h, mid + h
    fee = (float(fee_k007(ask)), float(fee_k007(1 - bid)))
    if not 0.05 < p < 0.95:
        continue
    a = lean(p, bid, ask, *fee)["side"]; n[s] += 1; lean_on[s] += a is not None
    moved[s] += any(lean(p + d, bid, ask, *fee)["side"] != a for d in (-0.03, 0.03))
for s in sorted(n):
    print(f"{s}: {n[s]} rows with a price of ours; the game leans to a side on {lean_on[s] / n[s]:.0%}; a 3-cent move of our price changes the lean on {moved[s] / n[s]:.0%}")
