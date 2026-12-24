"""SW-12, Wave 177 joined run: one saved night (2026-03-10, an hour before tip) through every layer, one row a game."""
import pickle
import sys
from pathlib import Path

import pandas as pd

from prediction_market_bot.c4_risk_engine import paper_stake as ps
from prediction_market_bot.decision_trees import exit_rules as ex, reasons as R

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

night = sys.argv[1] if len(sys.argv) > 1 else "2026-03-10"
g = pickle.loads((HERE / "_games.pkl").read_bytes())
d = pd.read_pickle(HERE / "_rows.pkl")
d = d[(d.date == night) & (d.band == "T3")]
L = [f"# One night through every layer: {night}, an hour before tip", "",
     "Home team's chance to win: engine today, engine knowing who plays, Kalshi. Then the strongest pick the reason score found, what the",
     "tree does with it, paper stake, exit, and what happened. A replay; nothing was ordered.", "",
     "| Game | today | who plays | Kalshi | strongest pick (all lines) | arm | paper stake | exit | final |", "|---|---|---|---|---|---|---|---|---|"]
for ev, e in d.groupby("game"):
    q = g[ev]
    w = e[e.family == "winner"].iloc[0]
    f = (lambda p: p) if w.yes == q["home"] else (lambda p: 1 - p)
    t = e.iloc[e.score.abs().argmax()]
    side = "yes" if t.score > 0 else "no"
    cost = t.ask if side == "yes" else 1 - t.bid
    arm = "bet" if R.armed() else "NO BET"
    s = ps.size(R.armed(), None, float(cost), side)
    won = (t.y == 1) == (side == "yes")
    L.append(f"| {q['away']} at {q['home']} | {f(w.p_today):.2f} | {f(w.p_who):.2f} | {f(w.mid):.2f} | {t.ticker.split('-', 1)[0][5:].lower()} {t.ticker.rsplit('-', 1)[1]} {side} at {100 * cost:.0f}c "
             f"({'won' if won else 'lost'}) | {arm} | ${getattr(s, 'stake_usd', getattr(s, 'usd', 0)):.0f} | hold | {q['aws']:.0f}-{q['hs']:.0f} |")
safe_out(HERE / "ONE_NIGHT.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
