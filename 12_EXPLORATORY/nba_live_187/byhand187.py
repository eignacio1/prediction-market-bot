"""W187.1 step 6, Jokic by hand and two-leg same-game pairs, from slate187.py's two draws stores (12-28). Prints no market price."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "src")]
from prediction_market_bot.board_draws import legs as L, price as P, store  # noqa: E402

rows = {arm: {r["ticker"]: r for r in map(json.loads, open(HERE / "_raw" / "replay" / arm / "rows.jsonl"))}  # ledger-read-ok: this replay's own file
        for arm in ("today", "new")}
draws = {arm: {} for arm in rows}
for arm in rows:
    for gk in sorted({L.parse_ticker(t).game_key for t in rows[arm]}):
        draws[arm][gk] = store.load(str(HERE / "_raw" / "replay" / arm / "draws"), gk)

print("Jokic, 26DEC28MINDEN, mean drawn (today -> new)")
for arm in rows:
    g = draws[arm]["nba:26DEC28MINDEN"]
    print(f"  {arm:5} " + "  ".join(f"{k[-1]} {v.mean():.2f}" for k, v in g.players.items() if k[1] == "NJOKIC"))

# every two-leg pair: a player rung with its own game's winner market, and Jokic with each teammate's points rung
moved, n, show = [], 0, []
jokic20 = next(t for t in rows["new"] if t.startswith("KXNBAPTS-") and "NJOKIC" in t and t.endswith("-20"))
for t, r in rows["new"].items():
    leg = L.parse_ticker(t)
    if leg.kind != "player" or r.get("engine_p") is None:
        continue
    partners = [u for u in rows["new"] if u.startswith("KXNBAGAME-") and L.parse_ticker(u).game_key == leg.game_key][:1]
    if t.startswith("KXNBAPTS-") and leg.game_key == "nba:26DEC28MINDEN" and leg.side == L.parse_ticker(jokic20).side and "NJOKIC" not in t:
        partners.append(jokic20)
    for u in partners:
        p = {arm: P.price_joint(draws[arm][leg.game_key], [leg, L.parse_ticker(u)])["p_all"] for arm in rows}
        if None in p.values():
            continue
        n += 1
        moved.append(abs(p["new"] - p["today"]))
        if "NJOKIC" in t and t.endswith(("-20", "-25")) or (u == jokic20 and t.endswith("-20")):
            show.append(f"  {t.split('-', 2)[2]:28} + {u.split('-', 2)[2]:22} {p['today']:.3f} -> {p['new']:.3f}")
m = np.array(moved)
print(f"pairs priced {n}; moved 0.1c or more {int((m >= .001).sum())}; mean move {100 * m.mean():.2f}c; largest {100 * m.max():.1f}c")
print("\n".join(show))
for arm in rows:
    g = draws[arm]["nba:26DEC28MINDEN"]
    print(f"team points {arm}: home {g.home.mean():.3f} away {g.away.mean():.3f}")
