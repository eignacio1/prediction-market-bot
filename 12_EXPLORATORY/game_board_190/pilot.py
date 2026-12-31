"""The window's pilot for Wave 190: open every string of three saved nights (189.1's rows) and count. No result is read."""
import collections, json, time
from pathlib import Path
from prediction_market_bot.decision_trees import game_board as B
D = Path(__file__).resolve().parents[1] / "path_lines_189"
for sport in ("nba", "nfl", "nhl"):
    games = collections.defaultdict(list)
    for x in (D / f"night_{sport}.jsonl").read_text().splitlines():
        r = json.loads(x); m, b = r["cell"].split("|")
        games[r["ticker"].split("-")[1]].append(({"market_ticker": r["ticker"], "market_type": m, "band": b, "yes_bid": r["bid"], "yes_ask": r["ask"], "ts_utc": None}, r))
    t = time.perf_counter(); S = [s for g in games.values() for s in B.build(g, env={"PM_GAME_BOARD": "arms"})["strings"]]; ms = (time.perf_counter() - t) * 1000
    one = [x for x in S if x["band"] == "T1" and x["can"]]      # the saved night uses the same quotes for three bands; a line is in one band at a time
    rows = sum(map(len, games.values())); can = [s for s in S if s["can"]]
    lines = collections.defaultdict(set)
    for s in can: lines[(s["ticker"], s["band"])].add((s["side"], s["entry"]))
    print(sport, "games", len(games), "rows", rows, "strings", len(S), "can act", len(can), "a game at one moment", round(len(one) / len(games)),
          "| own prices a line", round(sum(map(len, lines.values())) / max(len(lines), 1), 2), "| ms a row", round(ms / rows, 3),
          "| why not", dict(collections.Counter(s["why_not"] for s in S if not s["can"])))
