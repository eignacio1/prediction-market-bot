"""GG-2191: 181.2's margin once with the listed starters and once with the corrected ones; 181.2's code unchanged, outputs kept here.
  PYTHONPATH=src python 12_EXPLORATORY/nfl_182/starters_rerun.py <data_dir> <off|on> [corrections.csv]"""
from __future__ import annotations

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(HERE.parent / "nfl_passer_181"))   # its common.py, not this folder's
import rating_study as RS  # noqa: E402
from common import B  # noqa: E402
from prediction_market_bot.nfl_engine import passer as PQ  # noqa: E402

data_dir, mode = Path(sys.argv[1]), sys.argv[2]
os.environ[PQ.STARTER_SWITCH] = "1" if mode == "on" else "0"
if len(sys.argv) > 3:
    PQ.CORRECTIONS = Path(sys.argv[3]).resolve()
OUT = HERE / "_cache" / f"rating_{mode}"
OUT.mkdir(parents=True, exist_ok=True)
B.PREP = HERE / "_cache" / "prep.pkl"
if not B.PREP.exists() and (data_dir / "prep.pkl").exists():
    safe_out(B.PREP).write_bytes((data_dir / "prep.pkl").read_bytes())
load = RS.load


def corrected_load(d):
    data, prm, coef, p_q = load(d)
    data.games = PQ.corrected_starters(data.games, B.SS.code)
    data.starts = {}
    for r in data.games.dropna(subset=["home_score"]).sort_values("day").itertuples():
        for team, q in ((r.home_team, r.home_qb_id), (r.away_team, r.away_qb_id)):
            if isinstance(q, str):
                data.starts.setdefault(team, []).append((r.day, r.season, q))
    return data, prm, coef, p_q


RS.load, RS.safe_out = corrected_load, lambda p: OUT / Path(p).name
RS.main(data_dir)
