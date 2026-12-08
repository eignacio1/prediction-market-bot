"""W151.1 (B-149): box-sized order replay + peak-RSS-per-phase harness for run_nhl_shadow_staked. Not a test (pytest does not collect it).

    python tests/fixtures/mem_w151_1/build_fixture.py <fx> box
    python tests/w151_1_replay_harness.py <fx> [--tracemalloc]      # run under the code BEFORE a change, then AFTER; digests must match
Runs the real entry point (run_nhl_shadow_staked.main -> nhl_shadow_eval.main) with the real model, real router hook, real filter
supply; only the network (open markets), the clock, the git sha and make_on_row (capturing, never orders) are replaced.
Prints one JSON line: sha256 of every file written, sha256 of every row handed to on_row (the order feed), peak RSS per phase.
"""
from __future__ import annotations

import hashlib
import json
import os
import resource
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "src", ROOT / "scripts"):
    sys.path.insert(0, str(p))
sys.path.insert(0, str(ROOT / "tests" / "fixtures" / "mem_w151_1"))
from build_fixture import NOW  # noqa: E402


def _peak() -> float:
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(r / (1e6 if sys.platform == "darwin" else 1e3), 1)


def main(fx: Path, trace: bool) -> dict:
    os.chdir(fx)
    os.environ["NHL_EVENT_STORE"] = str(fx / "exp_output" / "NHL_EVENTS")
    os.environ["NHL_MUSE_DIR"] = str(fx / "exp_output" / "NHL_MUSE")
    os.environ.pop("PM_PAM_SPLITS", None)
    phases = {"start": _peak()}
    if trace:
        import tracemalloc
        tracemalloc.start()
    import run_nhl_shadow_staked as rn
    ev = rn.ev
    phases["import"] = _peak()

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
    marks = {}

    def wrap(obj, name, label):
        f = getattr(obj, name)

        def g(*a, **k):
            r = f(*a, **k)
            phases[label] = _peak()
            if trace:
                marks[label] = round(__import__("tracemalloc").get_traced_memory()[1] / 1e6, 1)
            return r
        setattr(obj, name, g)
    wrap(ev, "build_real_forecaster", "load")
    wrap(ev, "evaluate", "evaluate")
    wrap(ev, "append_rows", "write")
    root = fx / "out"
    rc = rn.main(["--root", str(root), "--run-id", "REPLAY-1"])
    phases["end"] = _peak()
    files = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob("*")) if p.is_file()}
    rows = sum(1 for p in root.glob("*_T?.jsonl") for _ in p.open())
    def dec(r):  # discrete decisions only: environment-independent (no float formatting), what the orders actually key on
        ro = r.get("router") or {}
        return [r["market_ticker"], r["band"], ro.get("branch"), ro.get("side"), ro.get("arm"), ro.get("leaf_id"), ro.get("filters_n"),
                ro.get("filters_fired"), ro.get("split_path"), ro.get("filters_note"), r.get("e_net_yes_k007", 0) > 0, r.get("e_net_no_k007", 0) > 0]
    decisions = hashlib.sha256(json.dumps([dec(r) for r in calls], sort_keys=True, default=str).encode()).hexdigest()
    return {"decision_sha": decisions, "rc": rc, "rows": rows, "files": files, "on_row_n": len(calls),
            "on_row_sha": hashlib.sha256(json.dumps(calls, sort_keys=True, default=str).encode()).hexdigest(),
            "peak_rss_mb": phases, "tracemalloc_peak_mb": marks or None}


if __name__ == "__main__":
    fx = Path(sys.argv[1]).resolve()
    import shutil
    shutil.rmtree(fx / "out", ignore_errors=True)
    print(json.dumps(main(fx, "--tracemalloc" in sys.argv)))
