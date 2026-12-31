#!/usr/bin/env python3
"""Is main's own test run green? (W207: it was red for five hours on 12-30 and nothing said so.) Reads GitHub through gh; prints one line.
  python3 scripts/main_ci.py"""
from __future__ import annotations

import json
import subprocess

REPO = "eignacio1/prediction-market-bot"


def verdict(runs: list) -> str:
    """``runs`` newest first. The newest FINISHED run of each workflow decides; a cancelled one says nothing."""
    newest: dict = {}
    for r in runs:
        if r.get("status") == "completed" and r.get("conclusion") in ("success", "failure", "timed_out"):
            newest.setdefault(r["name"], r)
    bad = [r for r in newest.values() if r["conclusion"] != "success"]
    if bad:
        return "RED MAIN TESTS: " + "; ".join(f"{r['name']} {r['conclusion']} at {r['head_sha'][:8]} ({r['created_at']})" for r in bad) + ". Fix before anything else lands."
    return "main tests green" if newest else "NOT CHECKED: no finished run on main found"


def main() -> int:
    try:
        out = subprocess.run(["gh", "api", f"repos/{REPO}/actions/runs?branch=main&event=push&per_page=60"], capture_output=True, text=True, timeout=30, check=True).stdout
        runs = [r for r in json.loads(out)["workflow_runs"] if r["name"] in ("Test Suite", "Docs Guard")]
    except Exception as e:  # noqa: BLE001
        print(f"main tests: SOURCE_UNAVAILABLE ({type(e).__name__})")
        return 0
    print(verdict(runs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
