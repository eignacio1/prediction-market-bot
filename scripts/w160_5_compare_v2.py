#!/usr/bin/env python3
"""W160.5 known-answer comparison: the v3 player layer (player stat arrays on board_v3's draws) vs board_v2's frozen v1 layer
(analytic NegBin on the game's points), same roster, same market line, 2025 week-15 games (a COMPLETED season: no 2026 forward row is read).

For each tracked player: mean stat under v3 (mean of the draw array) vs under v2 (mean over the SAME anchored draws of the v1 layer's
NegBin mean mu(rate, own pts, opp pts)). This compares the two models with each other; it does NOT score either against what happened
(16 games, below any judged n). Output: 12_EXPLORATORY/nfl_player_v3/COMPARE_V2.md

    PYTHONPATH=src python3 scripts/w160_5_compare_v2.py --cache exp_output/NFL/passyds_cache [--n 10000] [--week 15]
"""
import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from prediction_market_bot.nfl_engine import board_v3 as B3  # noqa: E402
from prediction_market_bot.nfl_engine import draws_adapter as DA  # noqa: E402
from prediction_market_bot.nfl_engine import player_layer as PL  # noqa: E402
from prediction_market_bot.nfl_engine import v3_players as VP  # noqa: E402
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
STATS = ("PASSATT", "PASSCOMP", "PASSYDS", "PASSTDS", "REC", "RECYDS", "RSHATT", "RSHYDS", "RRYDS", "TD")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--models", default=str(ROOT / "models"))
    ap.add_argument("--n", type=int, default=10000)
    ap.add_argument("--week", type=int, default=15)
    ap.add_argument("--season", type=int, default=2025)
    ap.add_argument("--out", default=str(ROOT / "12_EXPLORATORY/nfl_player_v3/COMPARE_V2.md"))
    a = ap.parse_args()
    if a.season >= 2026:
        sys.exit("refusing: 2026 rows are inside frozen forward tests (COMMON_RULES_W160 rule 3)")
    layer = PL.load_frozen(Path(a.models))
    ws = PL.load_week_stats(Path(a.cache), range(2018, a.season + 1), PL.RUNTIME_COLS)
    ro = DA.roster_asof(layer, ws, a.season, a.week)
    g = pd.read_parquet(Path(a.cache) / "games.parquet")  # ledger-read-ok: offline schedule cache (games.parquet, ~1 MB, one row per game), not a ledger; script runs on a laptop only
    g = g[(g.season == a.season) & (g.week == a.week) & (g.game_type == "REG")]
    by_pid = {x['pid']: x for recs in ro.by_key.values() for x in recs}
    rows = []
    for r in g.itertuples():
        if not np.isfinite(r.spread_line) or not np.isfinite(r.total_line):
            continue
        cond = B3.GameConditions(WeatherContext(source="none"))
        d = DA.nfl_game_draws(cond, float(r.spread_line), float(r.total_line), r.home_team, r.away_team, ro, r.game_id,
                              datetime(2025, 12, 14, tzinfo=timezone.utc), n=a.n, contract_cls=lambda **kw: SimpleNamespace(**kw))
        own = {"home": d.home.astype(float), "away": d.away.astype(float)}
        opp = {"home": own["away"], "away": own["home"]}
        for (side, pid, st), arr in d.players.items():
            if st not in STATS or not layer.stats.get(st):
                continue
            team = r.home_team if side == "home" else r.away_team
            rec = by_pid[pid]
            sm = layer.stats[st]
            mu2 = float(sm.mu(rec["rates"][st], own[side], opp[side]).mean())
            rows.append(dict(game=r.game_id, side=side, pid=pid, stat=st, v3=float(arr.mean()), v2=mu2, v1_gate=bool(sm.enabled),
                             p3=float((arr >= max(1, round(mu2))).mean()),
                             p2=float(PL.nb_sf(max(1, round(mu2)), sm.mu(rec["rates"][st], own[side], opp[side]), sm.alpha).mean())))
    df = pd.DataFrame(rows)
    lines = [f"# W160.5 v3 player layer vs board_v2 layer, {a.season} week {a.week} ({df.game.nunique()} games, n={a.n} draws, anchored to the closing line)", "",
             "Model against model, same roster (point in time: games before the week), neutral weather / matchup. NOT scored against outcomes.", "",
             "| stat | v1 gate | players | mean v3 | mean v2 | v3/v2 | corr(v3, v2) across players | mean |P(v3) - P(v2)| at k = round(v2 mean) |", "|---|---|---|---|---|---|---|---|"]
    for st in STATS:
        x = df[df.stat == st]
        if x.empty:
            continue
        lines.append(f"| {st} | {'pass' if x.v1_gate.iloc[0] else 'FAILED (v1 disabled)'} | {len(x)} | {x.v3.mean():.2f} | {x.v2.mean():.2f} | "
                     f"{x.v3.mean() / x.v2.mean():.2f} | {np.corrcoef(x.v3, x.v2)[0, 1]:.2f} | {(x.p3 - x.p2).abs().mean():.3f} |")
    lines += ["", "Read: a ratio near 1 and a high correlation mean the two models agree on who gets how much; a gap in the ratio is a level difference to",
              "be scored against actuals by a PREREG (PREREG_DRAFT_NFL_PROPS_FASTLANE_1), not a verdict here."]
    Path(a.out).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
