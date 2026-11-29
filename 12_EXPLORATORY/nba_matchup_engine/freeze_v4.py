"""W132.4: fit the v4 matchup shifts once (seasons <= 2025-26, K=10) and write the hashed frozen artifact.

Reads the NBA event store (<raw>/schedule|espn_schedule|team_box, store seasons <= 2026) and the frozen v3 artifact it extends.
Writes frozen/v4_matchup_frozen_2027.json, read by src/prediction_market_bot/nba_engine/live_v3.py when the v4 flag is on.
Run: PYTHONPATH=src python3 12_EXPLORATORY/nba_matchup_engine/freeze_v4.py <raw dir>
"""
from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nba_factors as F, nba_point_in_time as P  # noqa: E402
from prediction_market_bot.nba_engine import engine_v4 as E4, live_v3 as L3  # noqa: E402

OUT = HERE / "frozen" / "v4_matchup_frozen_2027.json"


def main(raw: str) -> dict:
    rd = lambda n: pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{raw}/{n}/*.parquet"))], ignore_index=True)
    sch, esp, tb = rd("schedule"), rd("espn_schedule"), rd("team_box")
    tg = F.team_game_table(sch, tb, P.tip_table(sch, esp))
    tg = tg[(tg["season_type"] == "regular-season") & (tg["season"] <= E4.TRAIN_MAX_SEASON)]
    art = E4.seal(E4.fit(E4.training_frame(tg), L3.load_frozen()))
    safe_out(OUT).write_text(json.dumps(art, sort_keys=True, indent=1))
    return art


if __name__ == "__main__":
    a = main(sys.argv[1])
    print(json.dumps({k: v for k, v in a.items() if k not in ("centers",)}, indent=1))
