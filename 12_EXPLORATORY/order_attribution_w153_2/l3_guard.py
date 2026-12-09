"""Look 3 guard: same synthetic arm-order log + fake venue through load_placed -> fj.run -> look_3_cut.cut_rows, tree given as argv[1]."""
import json, sys, tempfile, random
from datetime import datetime, timezone
from pathlib import Path
tree = Path(sys.argv[1]); with_taker = sys.argv[2] == "taker"
sys.path[:0] = [str(tree / "src"), str(tree / "scripts")]
import look_3_cut as l3
from prediction_market_bot.c5_execution.placement import fill_join as fj, ab_read as ar
random.seed(7)
rows, fills, setts = [], [], []
for i in range(120):
    sport = random.choice(["NBA", "NHL"]); fam = random.choice(["KXNBASPREAD", "KXNBATOTAL", "KXNHLGAME", "KXNBATEAMTOTAL"])
    tk = f"{fam}-26DEC0{i%7+1}G{i%23}-X{i%5}"; oid = f"O{i}"
    ts = f"2026-12-0{i%6+1}T{(i*7)%24:02d}:{(i*13)%60:02d}:00+00:00"
    r = {"event": "arm_order", "ok": True, "order_id": oid, "ts": ts, "arm": random.choice(["RIDE","FADE","MOMENTUM","MODEL_FADE"]),
         "sport": sport, "leaf_id": f"L{i%9}", "ticker": tk, "side": random.choice(["yes","no"]), "entry_price": 0.4,
         "price_yes": round(random.uniform(.2,.8),2), "stake_usd": 5.0, "placement": random.choice(["rest_touch","rest_mid","cross"]),
         "hours_to_start": round(random.uniform(0.2,30),1)}
    if r["placement"] == "cross": r["placement_branch"] = {"lifetime_s": 20}
    rows.append(r)
    if random.random() < .35:
        fills.append({"order_id": oid, "created_time": ts.replace("+00:00","Z"), "yes_price_dollars": "0.40", "no_price_dollars": "0.60",
                      "count_fp": "3.00", "is_taker": False, "fee_cost_dollars": "0.02", "ticker": tk})
    setts.append({"ticker": tk, "market_result": random.choice(["yes","no"]), "settled_time": "2026-12-08T03:00:00Z"})
if with_taker:
    for j in range(8):
        tk = f"KXNFLSPREAD-26DEC07G{j}-X"; oid = f"T{j}"
        rows.append({"event":"arm_order","ok":True,"order_id":oid,"ts":"2026-12-08T15:00:00+00:00","arm":"RIDE","sport":"NFL","leaf_id":"LF",
                     "ticker":tk,"side":"yes","entry_price":.5,"price_yes":.5,"stake_usd":5.0,"placement":"earned_leaf_taker","taker_lifetime_s":20})
        fills.append({"order_id":oid,"created_time":"2026-12-08T15:00:05Z","yes_price_dollars":"0.52","count_fp":"9.00","is_taker":True,"fee_cost_dollars":"0.1","ticker":tk})
        setts.append({"ticker":tk,"market_result":"yes","settled_time":"2026-12-08T22:00:00Z"})
d = Path(tempfile.mkdtemp()); log = d/"orders.jsonl"; log.write_text("\n".join(json.dumps(r) for r in rows)+"\n")
def get(path, params=None, authenticated=False):
    if path == "/portfolio/fills": return True, {"fills": fills, "cursor": None}
    if path == "/portfolio/settlements": return True, {"settlements": setts, "cursor": None}
    return True, {"market": {"result": "no", "status": "settled"}}
orders, _ = fj.load_placed(log)
res = fj.run(orders, get, now=datetime(2026,12,15,tzinfo=timezone.utc))
ab = ar.load_ab_fields(log)
head, out, cut = l3.cut_rows(res, ab, None)
lines = [l3.row_line(r) for r in out]
print(json.dumps(l3.compose_header(head, res, cut, lines), default=str, sort_keys=True))
print("\n".join(lines))
