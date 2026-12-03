#!/usr/bin/env python3
"""W59.3: READ-ONLY check run on/after 2026-10-21 -- may the NBA cells flip NOT_IMPLEMENTED -> SHADOW?

A cell qualifies when exp_output/PREGAME_SHADOW/NBA_<MarketType>_<BAND>.jsonl (e.g. NBA_NBA_MONEYLINE_T1) holds >=1 valid row: model_sha256 equals
the frozen model's, 0<p_yes<1, a quote present, start_time_source set. Preseason rows live in a different directory
and never count. Prints the exact registry lines to add (promote_cell_status ... superseding_reference="EXP-038");
it does NOT edit the registry, and flips nothing. Exit 0 = all qualifying cells listed, 1 = no cell qualifies.
Usage: python3 scripts/w59_3_nba_flip_check.py [--ledger-dir DIR]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.io_jsonl import iter_lines  # noqa: E402  W138.5: stream the cell ledgers (50-90 MB each), do not read them whole
MT = {"MONEYLINE": "NBA_MONEYLINE", "SPREAD": "NBA_SPREAD", "GAME_TOTAL": "NBA_GAME_TOTAL", "TEAM_TOTAL": "NBA_TEAM_TOTAL"}
BAND = {"T1": "T1_MULTI_DAY", "T2": "T2_SAME_DAY", "T3": "T3_PRE_TIP"}


def frozen_model_sha() -> str:
    """The identity rows carry: the artifact's own canonical sha256 field (what NBAPregameModel.sha256 returns and the
    runner writes as model_sha256) -- NOT the sha256 of the file bytes. W78.3/GG-890: hashing the file made every row
    invalid, so no cell could ever flip."""
    return json.loads((ROOT / "models" / "nba_pregame_v1.json").read_text())["sha256"]


def valid(r: dict, sha: str) -> bool:
    return (r.get("model_sha256") == sha and isinstance(r.get("p_yes"), (int, float)) and 0 < r["p_yes"] < 1
            and r.get("mid") is not None and bool(r.get("start_time_source")) and not r.get("excluded_from_judged_n"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger-dir", default=str(ROOT / "exp_output" / "PREGAME_SHADOW"))
    a = ap.parse_args(argv)
    sha = frozen_model_sha()
    ok = 0
    for m, mt in MT.items():
        for b, bd in BAND.items():
            p = Path(a.ledger_dir) / f"NBA_{mt}_{b}.jsonl"
            n = total = 0
            if p.exists():
                for l in iter_lines(p):
                    if l.strip():
                        total += 1
                        n += bool(valid(json.loads(l), sha))
            if n:
                ok += 1
                print(f"FLIP-OK  {mt}/{bd}: {n}/{total} valid rows -> "
                      f'promote_cell_status(MarketType.{mt}, ExecutionBand.{bd}, CellStatus.SHADOW, superseding_reference="EXP-038")')
            else:
                print(f"NO-ROWS  {mt}/{bd}: {total} rows, 0 valid -> leave NOT_IMPLEMENTED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
