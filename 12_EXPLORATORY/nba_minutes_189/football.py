"""W189.4 TRAVELS: football's carries through basketball's cause split. One table; nothing is fitted or changed.
python football.py <repo root holding exp_output/NFL/passyds_cache and models> -> FOOTBALL.txt
Tracked men and their shares are across.py's (nba_stars_188). "played" = has a row in that week's stats. Per team-game:
tracked shares - 1 = men who did not play + (given - really taken, for those who did) - carries taken by men not tracked."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent.parent / "src")]
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nfl_engine import player_layer as PL, v3_players as VP  # noqa: E402
from prediction_market_bot.nfl_engine.draws_adapter import roster_asof  # noqa: E402

root = Path(sys.argv[1])
layer = PL.load_frozen(root / "models")
wk = PL.load_week_stats(root / "exp_output/NFL/passyds_cache", range(2018, 2027), columns=PL.RUNTIME_COLS)
rows = []
for season in range(2021, 2026):
    for week in range(1, 19):
        now = wk[(wk.season == season) & (wk.week == week)]
        if now.empty:
            continue
        roster = roster_asof(layer, wk, season, week)
        for team, g in now.groupby("team"):
            el = VP.eligible(roster, team)
            total = float(g.carries.fillna(0).sum())
            if not el or total <= 0:
                continue
            ids = {}
            for stat, n in (("REC", VP.K_REC), ("RSHATT", VP.K_RUSH)):
                for x in sorted(el, key=lambda x: -x["rates"][stat])[:n]:
                    if x["rates"][stat] > 0:
                        ids[x["pid"]] = x
            real = dict(zip(g.player_id, g.carries.fillna(0) / total))
            given = {p: max(x["rates"]["RSHATT"], 0.0) / VP.TEAM_GAME_MEAN["RSHATT"] for p, x in ids.items()}
            raw = sum(given.values())
            extra = sum(v for p, v in given.items() if p not in real)
            wrong = sum(v - real[p] for p, v in given.items() if p in real)
            unlisted = sum(v for p, v in real.items() if p not in ids)
            assert abs(raw - 1 - (extra + wrong - unlisted)) < 1e-6
            rows.append((raw, extra, wrong, unlisted))
a = np.array(rows)
out = [f"NFL carries, 2021 to 2025 regular season, {len(a)} team-games. Shares of the team's carries, percent. No injury list used.",
       "  group                 team-games  tracked add to  =100 + did not play + wrong share - not tracked"]
for label, m in (("all", a[:, 0] > 0), ("over 97 (all cut)", a[:, 0] > 0.97), ("97 or under", a[:, 0] <= 0.97)):
    r = a[m].mean(axis=0) * 100
    out.append(f"  {label:22}{int(m.sum()):6} {100 * m.mean():3.0f}%   {r[0]:6.1f}            {r[1]:+6.1f}        {r[2]:+6.1f}       {-r[3]:+6.1f}")
safe_out(HERE / "FOOTBALL.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
