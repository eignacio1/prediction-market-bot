"""W152.1: run the real NHL runner entry point on a fixture directory and report which heavy modules it loaded. Not a test (pytest does not
collect it). Run under ``python -X importtime`` to get the import list:

    python -X importtime tests/w152_1_import_probe.py <fixture dir>        # stdout: one JSON line; stderr: the import times

Same replacements as tests/w151_1_replay_harness.py (clock, git sha, open markets, capturing on_row); the model, router hook and filter supply are real.
"""
from __future__ import annotations

import json
import os
import resource
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "src", ROOT / "scripts", ROOT / "tests" / "fixtures" / "mem_w151_1"):
    sys.path.insert(0, str(p))
from build_fixture import NOW  # noqa: E402

fx = Path(sys.argv[1]).resolve()
os.chdir(fx)
os.environ["NHL_EVENT_STORE"] = str(fx / "exp_output" / "NHL_EVENTS")
os.environ["NHL_MUSE_DIR"] = str(fx / "exp_output" / "NHL_MUSE")
os.environ["NHL_STAKED_LOCK"] = str(fx / "runner.lock")
os.environ["NHL_STAKED_SKIP_LOG"] = str(fx / "skips.jsonl")
os.environ.pop("PM_PAM_SPLITS", None)
import run_nhl_shadow_staked as rn  # noqa: E402

ev = rn.ev


class Clock(datetime):
    @classmethod
    def now(cls, tz=None):
        return NOW


ev.datetime = Clock
ev.git_sha = lambda: "fixedsha"
markets = json.loads((fx / "markets.json").read_text())
ev.fetch_open_markets = lambda series, th, opener=None: markets[series]
calls = []
rn.make_on_row = lambda adapter: (lambda row: calls.append(row))
rn.make_adapter = lambda: None
rc = rn.main(["--root", str(fx / "out"), "--run-id", "PROBE"])
from prediction_market_bot.decision_trees import filter_supply as fs  # noqa: E402
print(json.dumps({"rc": rc, "on_row_n": len(calls), "pandas": "pandas" in sys.modules, "pyarrow": "pyarrow" in sys.modules,
                  "precompute_counts": fs.NHL_PRECOMPUTE_COUNTS, "fallback_reasons": fs.NHL_PRECOMPUTE_REASONS,
                  "peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e6 if sys.platform == "darwin" else 1e3), 1)}))
