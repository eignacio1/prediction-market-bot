"""W188.4 across line: does hockey's or football's draw share out a fixed total the way basketball's did? One team each.
usage: across.py <repo root holding exp_output/NFL/passyds_cache and models>"""
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from prediction_market_bot.nfl_engine import player_layer as PL, v3_players as VP  # noqa: E402
from prediction_market_bot.nfl_engine.draws_adapter import roster_asof  # noqa: E402
from prediction_market_bot.nhl_engine import player_layer_v1 as H  # noqa: E402

root = Path(sys.argv[1])
layer = PL.load_frozen(root / "models")
wk = PL.load_week_stats(root / "exp_output/NFL/passyds_cache", range(2018, 2027), columns=PL.RUNTIME_COLS)
roster = roster_asof(layer, wk, 2026, 17)
teams = sorted({t for t, _ in roster.by_key})
cut = {"rec": [], "rush": []}
for t in teams:
    el = VP.eligible(roster, t)
    if not el:
        continue
    for kind, stat in (("rec", "REC"), ("rush", "RSHATT")):
        k = VP.K_REC if kind == "rec" else VP.K_RUSH
        ids = {}
        for s, n in (("REC", VP.K_REC), ("RSHATT", VP.K_RUSH)):
            for x in sorted(el, key=lambda x: -x["rates"][s])[:n]:
                if x["rates"][s] > 0:
                    ids[x["pid"]] = x
        raw = sum(max(x["rates"][stat], 0.0) for x in ids.values()) / VP.TEAM_GAME_MEAN[stat]
        cut[kind].append((t, raw))
for kind, v in cut.items():
    over = [(t, r) for t, r in v if r > 0.97]
    print(f"NFL 2026 week 17, {kind}: {len(v)} teams, shares over 0.97 (every tracked man cut by the same factor): {len(over)}"
          + ("" if not over else f", worst {max(over, key=lambda x: x[1])[0]} {max(r for _, r in over):.3f}"))

# NHL: a made-up team of 18 skaters (no real skater store on this Mac): does the split add to the score, and can a star be cut?
lg = H.LeagueRates(shooting_pct=0.1, shots_per_min=0.1, assists_per_min=0.02, assist_split=(0.05, 0.2, 0.75), save_pct=0.9,
                   p_unconfirmed_starts=0.9, pp_goal_share=0.2)
rng = np.random.default_rng(188)
goals = rng.poisson(3.1, 200000)
for name, star in (("usual", 1.0), ("loaded", 2.0)):
    sk = [H.Skater(pid=str(i), ev_share=(0.09 if i < 3 else 0.045) * (star if i < 3 else 1.0), pp_share=0.2 if i < 5 else 0.0) for i in range(18)]
    a = H.allocate_side(goals, sk, lg, 0.2, np.random.default_rng(1))
    g = np.array([a[s.pid]["goals"].mean() for s in sk])
    print(f"NHL toy team, {name}: team goals drawn {goals.mean():.3f}, skaters add to {g.sum():.3f}, first man {g[0]:.3f}")
