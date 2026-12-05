#!/usr/bin/env python3
"""W145.3 descriptive look-back for H-DEPTH-PAM-WR-1 (PREREG section 6). Counts only: how many team-sides land in each leaf, and how many are unknown.

No outcome, price or net is read or joined, so nothing here can be a verdict. For every regular-season game of 2025 and 2026 in the nflverse schedule it
computes the leaf of BOTH team offences as of 24 h before the game day's 12:00 UTC (the T1 horizon), from the state's depth snapshots that existed then,
the PAM records effective then, and the defence games played before that date. A 2025 game reads the 2024-season records.
Usage: PAM_WR_STATE_DIR=<dir with state.json> python3 12_EXPLORATORY/nfl_pam_wr_splits/lookback.py [--games games.parquet] [--out lookback_results.json]
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "12_EXPLORATORY"))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.decision_trees import nfl_pam_wr_splits as npw  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--games", default=str(ROOT / "exp_output" / "NFL" / "passyds_cache" / "games.parquet"))
    ap.add_argument("--out", default=str(Path(__file__).with_name("lookback_results.json")))
    a = ap.parse_args(argv)
    import pandas as pd
    st = npw.load_state()
    if st is None:
        print("no state file (PAM_WR_STATE_DIR / exp_output/NFL/pam_wr_state/state.json)")
        return 1
    g = pd.read_parquet(a.games, columns=["season", "game_type", "gameday", "home_team", "away_team"])
    g = g[(g["game_type"] == "REG") & (g["season"].isin([2025, 2026]))]
    out: dict = {}
    for r in g.itertuples():
        day = datetime.fromisoformat(str(r.gameday)[:10]).replace(hour=12, tzinfo=timezone.utc)
        ts = day - timedelta(days=1)
        if ts > datetime.now(timezone.utc):
            continue                                                       # a game not yet played has no look-back
        for team, opp in ((r.home_team, r.away_team), (r.away_team, r.home_team)):
            out.setdefault(int(r.season), collections.Counter())[st.leaf(team, opp, ts)] += 1
    res = {"state_built_utc": st.built_utc, "note": "counts of team-sides per leaf at game day 12:00Z minus 24h; no outcome read",
           "seasons": {s: {"team_sides": sum(c.values()), "unknown": c.get("unknown", 0), "norec": sum(v for k, v in c.items() if k.startswith("norec|")),
                           "leaves": {l: c.get(l, 0) for l in npw.ALL_LEAVES}} for s, c in sorted(out.items())}}
    safe_out(a.out).write_text(json.dumps(res, indent=1) + "\n")
    for s, d in res["seasons"].items():
        print(s, "team-sides", d["team_sides"], "unknown", d["unknown"], "norec", d["norec"])
        print("  ", {k: v for k, v in d["leaves"].items() if v})
    return 0


if __name__ == "__main__":
    sys.exit(main())
