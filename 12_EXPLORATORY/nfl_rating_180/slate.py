import json, sys
from datetime import datetime, timezone
import pandas as pd
sys.path.insert(0, "src")
sys.path.insert(0, "12_EXPLORATORY")
from _fence import safe_out
from prediction_market_bot.nfl_engine import game_rating as GR
d = sys.argv[1]
doc = GR.load(); wk = doc["weeks"][-1]
g = pd.read_csv(d + "/games.csv", low_memory=False); g = g[(g.season == 2026) & (g.week == 16)].set_index(["home_team", "away_team"])
rows = []
for gm in wk["games"]:
    r = g.loc[(gm["home"], gm["away"])]; o = GR.rate(wk["state"], gm)
    why = [f"{n.replace('_', ' ')} {o['terms'][n]['margin']:+.1f}" for n in ("teams", "quarterback", "starters_out", "stakes") if abs(o["terms"][n]["margin"]) >= 0.8]
    why += [f"{n.replace('_', ' ')} on total {o['terms'][n]['total']:+.1f}" for n in ("wind", "quarterback", "starters_out") if abs(o["terms"][n]["total"]) >= 2.0]
    listed = [f"file lists {r[c]}, we expect {gm[s+'_qb_name']}" for s, c in (("home", "home_qb_name"), ("away", "away_qb_name")) if isinstance(r[c], str) and r[c] != gm[s+"_qb_name"]]
    rows.append(dict(day=gm["gameday"][5:], game=f"{gm['away']} @ {gm['home']}", ours=o["margin"], mkt=r.spread_line, gap=o["margin"] - r.spread_line,
                     t=o["total"], mt=r.total_line, why="; ".join(why) or "home edge", note="; ".join(listed) or "-", qb=f"{gm['away_qb_name']} / {gm['home_qb_name']}", done=gm["gameday"] <= "2026-12-24"))
head = f"""# Week 16 slate, 2026 (margins are home minus away; + means the home team)

Built {doc['built_utc']}. Market = the spread and total in nflverse's games file as downloaded 2026-12-25, not a live Kalshi price.
Sunday injury reports were not final when this was built: rebuild after Friday's report. Logged only; no bet.

| date | game | our margin | market | gap | our total | market total | passers (away / home) | why (margin terms) | passer check |
|---|---|---|---|---|---|---|---|---|---|
"""
body = "".join(f"| {x['day']} | {x['game']}{' (already played)' if x['done'] else ''} | {x['ours']:+.1f} | {x['mkt']:+.1f} | {x['gap']:+.1f} | {x['t']:.1f} | {x['mt']:.1f} | {x['qb']} | {x['why']} | {x['note']} |\n" for x in rows)
top = sorted([x for x in rows if not x["done"]], key=lambda x: -abs(x["gap"]))[:5]
tail = "\n## Five biggest margin differences (games not yet played)\n\n" + "".join(f"{i}. {x['game']}: ours {x['ours']:+.1f}, market {x['mkt']:+.1f} ({x['why']}; {x['note']})\n" for i, x in enumerate(top, 1))
open(safe_out("12_EXPLORATORY/nfl_rating_180/slate_week16.md"), "w").write(head + body + tail)
print(head + body + tail)
