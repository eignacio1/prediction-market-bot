"""W181.5 step 5: what the challenger's memory is, and whether a one-game quote file changes a row. Run after ``w181_5_near_start_replay.py`` (it reuses its
draws folder for the game list). Real archived quotes, synthetic draws with a realistic count of player arrays.

    python3 scripts/w181_5_near_start_measure.py --archive <PRICE_ARCHIVE> --out <scratch dir>
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

import w181_5_near_start_replay as R  # noqa: E402
import run_board_near_start as N  # noqa: E402
from prediction_market_bot.board_draws import store  # noqa: E402
from prediction_market_bot.board_draws.contract import GameDraws  # noqa: E402

NOW = "2026-12-23T19:00:00Z"
STATS = ("points", "rebounds", "assists", "threes", "steals", "blocks", "turnovers", "pra")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    shutil.rmtree(out, ignore_errors=True)
    (out / "day").mkdir(parents=True)
    os.symlink(Path(a.archive).resolve() / f"prices_{R.DAY}.jsonl", out / "day" / f"prices_{R.DAY}.jsonl")
    tips = R.games(a.archive)
    event = "26DEC23CHIMIA"
    r = np.random.default_rng(1)
    z = r.standard_normal(20000)
    players = {(side, f"P{i}", s): np.rint(np.clip(10 + 4 * r.standard_normal(20000), 0, None)) for side in ("home", "away") for i in range(13) for s in STATS}
    store.save(str(out / "draws"), GameDraws(np.rint(114 + 11 * z + 9 * r.standard_normal(20000)), np.rint(112 + 11 * z + 9 * r.standard_normal(20000)),
                                             players, None, 1, "replay_synthetic", "nba", event, f"{R.DAY}T14:40:00Z", {"tip_utc": tips[event]}))
    markets = N.slate_quotes(str(out / "day"), {event}, out / "game")[event]
    (out / "markets.json").write_text(json.dumps(markets))
    env = dict(os.environ, PM_BOARD_CHALLENGER="on", PM_BOARD_PROP_SHAPES="on", PYTHONPATH=f"{ROOT / 'src'}{os.pathsep}{ROOT}")
    got = {}
    for name, root in (("whole_day_quotes", "day"), ("one_game_quotes", "game")):
        p = subprocess.run([sys.executable, str(ROOT / "scripts" / "run_board_challenger.py"), "--board", "--sport", "nba", "--draws-root", str(out / "draws"),
                            "--quote-root", str(out / root), "--markets", str(out / "markets.json"), "--out", str(out / f"{name}.jsonl"), "--now", NOW],
                           capture_output=True, text=True, env=env, cwd=ROOT, check=True)
        s = json.loads(p.stdout.strip().splitlines()[-1])
        got[name] = (out / f"{name}.jsonl").read_bytes()  # ledger-read-ok: one game's rows, this run's own output
        print(name, "quote_file_mb", round(sum(f.stat().st_size for f in (out / root).iterdir()) / 1e6, 1), "rows", s["rows"], "anchored", s["anchored"],
              "peak_rss_mb", s["peak_rss_mb"])
    print("rows byte-identical:", got["whole_day_quotes"] == got["one_game_quotes"])
    parent = f"import sys; sys.path[:0]=['scripts','src']; import run_board_near_start as N; " \
             f"N.look('nba', {str(out / 'draws')!r}, {str(out / 's')!r}, N.parse_ts('{NOW}')); print(N.E._peak_mb())"
    print("parent_peak_mb", subprocess.run([sys.executable, "-c", parent], capture_output=True, text=True, cwd=ROOT).stdout.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
