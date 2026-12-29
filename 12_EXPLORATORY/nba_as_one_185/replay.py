#!/usr/bin/env python3
"""W185.4: replay a past NBA slate on the server's runner, dry, from saved pre-game quotes; then price it once per switch step.
usage: replay.py MARKETS.json QUOTE_DIR OUT_DIR AS_OF GAMES   (writes only under OUT_DIR; no order, no key)."""
import json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
import run_board_engines as R

markets, quotes, out, as_of, games = sys.argv[1:6]
out = Path(out)
out.mkdir(parents=True, exist_ok=True)


def runner(cmd, **kw):                              # the runner's own commands, pinned to the replay moment
    i = cmd.index("--child")
    step, extra = cmd[i + 1], []
    if step.startswith("produce"):
        extra = ["--as-of", as_of, "--games", games]
    elif step.startswith("challenge"):
        extra = ["--now", as_of, "--markets", markets]
    return subprocess.run(cmd + extra, **kw)


# 1. the runner, both passes (quotes step left out: it needs the venue key; saved pre-game quotes are used instead)
R.QUOTE_SERIES.pop("nba", None)
os.environ["PM_BOARD_SECOND_PRICE"] = "on"
R.main(["--sports", "nba", "--draws-root", str(out / "draws"), "--quote-root", quotes, "--ledger", str(out / "first.jsonl"),
        "--second-root", str(out / "draws2"), "--second-ledger", str(out / "second.jsonl"), "--log", str(out / "RUNS.jsonl"),
        "--state-root", str(out / "state")], runner=runner)

# 2. one step at a time: the same slate with one more switch each time
STEPS = [("1_no_report", "PM_NBA_NO_REPORT_PRICE"), ("2_total_v2", "PM_NBA_TOTAL_V2"),
         ("3_pace_follow", "PM_NBA_PACE_FOLLOW"), ("4_tries", "PM_NBA_TRIES")]
env = R.step_env({k: v for k, v in os.environ.items() if k != "PM_BOARD_SECOND_PRICE"})
env["PM_BOARD_LOW_MEM"] = "on"
for name, key in STEPS:
    env[key] = "on"
    d = out / "steps" / name
    for step, args in (("produce", ["--sport", "nba", "--next-slate", "--part-slate", "--root", str(d / "draws"), "--archive-dir", quotes,
                                    "--as-of", as_of, "--games", games, "--switches", name]),
                       ("challenge", ["--board", "--sport", "nba", "--draws-root", str(d / "draws"), "--quote-root", quotes,
                                      "--out", str(d / "rows.jsonl"), "--now", as_of, "--markets", markets])):
        script = "board_draws_produce.py" if step == "produce" else "run_board_challenger.py"
        rec = R.run_step("nba", step, str(ROOT / "scripts" / script), args, env)
        print(json.dumps({"variant": name, "step": step, "status": rec["status"], "peak_mb": rec["peak_mb"], "seconds": rec["seconds"],
                          "err": rec.get("stderr_tail")}), flush=True)
