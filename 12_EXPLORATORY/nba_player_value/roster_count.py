"""Rows the roster rule (PM_NBA_ROSTER_MOVED) would remove from the latest saved EXP-047 slate (GG-2181).

Usage: PYTHONPATH=src python3 roster_count.py <box.json> <rows.jsonl (recent EXP047 rows)> <out.json, under 12_EXPLORATORY/>
"""
import json
import os
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

from prediction_market_bot.nba_engine import who_plays as WP
from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F

games, pl = F.parse_box(json.load(open(sys.argv[1])))
rows = [json.loads(x) for x in open(sys.argv[2])]
slates = sorted({F.parse_market_ticker(r["market_ticker"])["game_date"] for r in rows})
out = {"box_through": max(g["date"] for g in games.values()), "slates": []}
os.environ.pop(WP.ROSTER_SWITCH, None)
plain = F.NBAEngineProps(games, pl, {})
os.environ[WP.ROSTER_SWITCH] = "on"
ruled = WP.roster_rule(F.NBAEngineProps(games, pl, {}))
for day in slates[-3:]:
    ticks = {}
    for r in rows:
        p = F.parse_market_ticker(r["market_ticker"])
        if p["game_date"] == day:
            ticks[r["market_ticker"]] = p

    def who(fc, p):
        return [n for _, n, _ in fc.roster(p["team"], day) if F._initial(n) == p["initial"] and F._norm_surname(n) == p["surname"]]
    listed = {t: who(plain, p) for t, p in ticks.items()}
    listed = {t: n[0] for t, n in listed.items() if len(n) == 1}
    gone = {t: n for t, n in listed.items() if not who(ruled, ticks[t])}
    teams = sorted({p["team"] for p in ticks.values()})
    dropped = {t: sorted({n for _, n, _ in plain.roster(t, day)} - {n for _, n, _ in ruled.roster(t, day)}) for t in teams}
    tips = {(day, frozenset((p["home"], p["away"]))): datetime(2027, 1, 1, tzinfo=timezone.utc) for p in ticks.values()}
    plain.tips = ruled.tips = tips
    deltas = []
    for t in listed:
        a, b = plain.forecast(t, datetime(2026, 1, 1, tzinfo=timezone.utc)), ruled.forecast(t, datetime(2026, 1, 1, tzinfo=timezone.utc))
        if a and b and a.p_yes != b.p_yes:
            deltas.append(abs(a.p_yes - b.p_yes))
    moved = {t: [n for n in v if WP.norm_name(n) in WP.moved_on(pl, t, day)] for t, v in dropped.items() if v}
    out["slates"].append({"probabilities_changed": len(deltas), "mean_abs_change": round(sum(deltas) / len(deltas), 4) if deltas else 0.0,
                          "max_abs_change": round(max(deltas), 4) if deltas else 0.0,
                          "dropped_because_moved": {k: v for k, v in moved.items() if v},
                          "game_date": day, "markets": len(ticks), "markets_priced_today": len(listed), "markets_removed": len(gone),
                          "removed_players": dict(Counter(gone.values()).most_common()),
                          "teams": len(teams), "teams_whose_roster_changes": sum(1 for v in dropped.values() if v),
                          "dropped_from_rosters": {k: v for k, v in dropped.items() if v}})
safe_out(sys.argv[3]).write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
