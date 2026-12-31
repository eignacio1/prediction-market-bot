"""20 answered rows a sport, price by counting drawn games and lean by plain arithmetic, against what the row logged.
   python3 hand.py SPORT ROWS.jsonl DRAWS_ROOT"""
import dataclasses, json, sys
from prediction_market_bot.board_draws import legs as L, price as P, store
from prediction_market_bot.decision_trees.game_path import players as PL

PARTS = {"pra": ("points", "rebounds", "assists")}
sport, path, root = sys.argv[1], sys.argv[2], sys.argv[3]
fees = json.load(open("src/prediction_market_bot/quant/kalshi_fees.json"))["series"]
rows = [json.loads(x) for x in open(path)]
rows = [r for r in rows if (r.get("game_decision") or {}).get("part") == "players" and r["game_decision"].get("our_p") is not None]
rows.sort(key=lambda r: (r["ticker"], str(r.get("band"))))
# spread the 20 over every market type and band present, then fill at even steps
cells = {}
for r in rows:
    cells.setdefault((r["market_type"], r["band"]), []).append(r)
pick = [v[len(v) // 2] for _, v in sorted(cells.items())]
step = max(1, len(rows) // 20)
pick = (pick + [r for r in rows[step // 3::step] if r not in pick])[:20]
games, bad = {}, 0
print(f"{sport}: {len(pick)} rows of {len(rows)}")
for r in pick:
    g = r["game_decision"]
    leg = L.parse_ticker(r["ticker"])
    d = games.get(leg.game_key) or games.setdefault(leg.game_key, store.load(root, leg.game_key))
    w = PL._weights(d)[0]
    if leg.kind == "team_total":
        x = [float(v) for v in (d.home if leg.side == "home" else d.away)]
    else:                                                          # the man's own drawn line(s), added draw by draw
        parts = [[float(v) for v in P._player(d, dataclasses.replace(leg, stat=st))] for st in PARTS.get(leg.stat, (leg.stat,))]
        x = [sum(t) for t in zip(*parts)]
    hit = [1.0 if v >= leg.line else 0.0 for v in x]
    p = sum(hit) / len(hit) if w is None else sum(h * float(k) for h, k in zip(hit, w)) / sum(float(k) for k in w)
    p = round(p if leg.yes else 1 - p, 6)
    bid, ask = r.get("yes_bid"), r.get("yes_ask")
    m = fees.get(r["ticker"].split("-")[0], {}).get("m", 1)
    side, edge = None, None
    if bid is not None and ask is not None and 0 < bid <= ask < 1:
        yes = p - ask - m * 0.07 * ask * (1 - ask)
        no = bid - p - m * 0.07 * (1 - bid) * bid
        edge, side = (yes, "YES") if yes >= no else (no, "NO")
        if edge <= 0:
            side = None
    lean = g["lean"]
    ok = abs(p - g["our_p"]) <= 1e-6 and lean["side"] == side and (side is None or abs(round(edge, 4) - lean["edge"]) <= 1e-4)
    bad += not ok
    print(f"{'ok ' if ok else 'BAD'} {r['market_type']:<20} {r.get('band')} {r['ticker']:<48} n={len(hit)} hand p={p:.4f} row={g['our_p']:.4f} "
          f"bid={bid} ask={ask} hand lean={side} {'' if edge is None else round(edge, 4)} row={lean['side']} {lean.get('edge')}")
print(f"{sport}: {len(pick) - bad} of {len(pick)} match")
