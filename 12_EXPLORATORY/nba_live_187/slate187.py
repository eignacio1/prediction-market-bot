"""W187.1 step 6: 185.4's 12-28 slate, the second price as it stands against the same plus this block's three switches. Dry: no order, no key.
python slate187.py <185.4 worktree> <185.4 replay folder (markets.json, quotes/)>.  Rows under _raw/replay; prints no market price."""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_spec = importlib.util.spec_from_file_location("slate186", HERE.parent / "nba_form_186" / "slate.py")
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)
NEW = ("PM_NBA_TRIM_CENTRE", "PM_NBA_THREE_FLOOR", "PM_PROP_TIE_TOL")
S.ARMS = ("today", "new")


def run(src: Path, replay: Path, out: Path) -> None:
    os.environ.pop("PM_BOARD_SECOND_PRICE", None)
    env = S.R.step_env(dict(os.environ))
    env.update(PM_BOARD_LOW_MEM="on", PM_NBA_NO_REPORT_PRICE="on", PM_NBA_TOTAL_V2="on", PM_NBA_PACE_FOLLOW="on", PM_NBA_TRIES="on",
               PYTHONHASHSEED="0")
    for arm in S.ARMS:
        for k in NEW:
            env[k] = "on" if arm == "new" else ""
        d = out / arm
        for step, script, args in (
                ("produce", "board_draws_produce.py",
                 ["--sport", "nba", "--next-slate", "--part-slate", "--root", str(d / "draws"), "--archive-dir", str(replay / "quotes"),
                  "--as-of", S.AS_OF, "--games", S.GAMES, "--switches", arm, "--nba-raw", str(src / "exp_output" / "NBA_EVENTS" / "raw"),
                  "--props-raw", str(src / "data" / "raw" / "nba_props")]),
                ("challenge", "run_board_challenger.py",
                 ["--board", "--sport", "nba", "--draws-root", str(d / "draws"), "--quote-root", str(replay / "quotes"),
                  "--out", str(d / "rows.jsonl"), "--now", S.AS_OF, "--markets", str(replay / "markets.json")])):
            rec = S.R.run_step("nba", step, str(ROOT / "scripts" / script), args, env)
            print(json.dumps({"arm": arm, "step": step, "status": rec["status"], "peak_mb": rec["peak_mb"], "seconds": rec["seconds"],
                              "err": rec.get("stderr_tail")}), flush=True)


def minutes(out: Path) -> None:
    for arm in S.ARMS:
        rows = S.load(out / arm / "rows.jsonl")
        for t, r in rows.items():
            if t.startswith("KXNBAPTS-") and "NJOKIC" in t and t.endswith("-20"):
                print(f"Jokic 20+ ({arm}): routed {r.get('prop_shape_p')}, engine {r.get('engine_p')}, "
                      f"minutes priced/drawn {(r.get('draws') or {}).get('minutes_priced_drawn')}")


if __name__ == "__main__":
    out = S.safe_out(HERE / "_raw" / "replay")
    if len(sys.argv) > 2:
        run(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), out)
    S.read(out)
    minutes(out)
