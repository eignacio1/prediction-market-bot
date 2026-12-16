#!/usr/bin/env python3
"""W155.5 (GG-2060): stop and disable t4-mlb.service for the MLB off-season. Runs ON the box via scripts/box_tasks.py (`t4_mlb_stop`).

Operator-approved 2026-12-08 22:14 PT: the service held 133 MB at the evening's lowest memory hour with MLB idle, and memory is the gate in
front of the NFL ARITH cells, the NHL in-play install, props demo orders and the Muse logging keys. It writes nothing while MLB is idle.

Refuses unless RUNTIME_REGISTRY.toml says the service is `paused` (so the deploy, healthcheck and deploy_truth already treat it as stopped on
purpose, and nothing restarts it): the registry change must be deployed first. Touches only t4-mlb.service; the dead t4-mlb.timer, every cron
and the dashboard are untouched. Idempotent. Prints the unit's state afterwards. Restart before spring training is its own step (backlog line).
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UNIT = "t4-mlb.service"


def _sh(*a: str) -> str:
    r = subprocess.run(a, capture_output=True, text=True)
    return (r.stdout + r.stderr).strip()


def main(root: Path = ROOT, sh=_sh) -> int:
    sys.path.insert(0, str(root / "scripts"))
    try:
        from deploy_restart_policy import t4_mlb_pause
    finally:
        sys.path.pop(0)
    paused, why = t4_mlb_pause(root)
    if not paused:
        print("REFUSED: RUNTIME_REGISTRY.toml does not have systemd|t4-mlb.service as `paused` on this checkout. Deploy the registry change first, "
              "so no restart path brings it back.", file=sys.stderr)
        return 2
    print(f"registry: t4-mlb {why}")
    print("stop:", sh("systemctl", "stop", UNIT) or "ok")
    print("disable:", sh("systemctl", "disable", UNIT) or "ok")
    print(sh("systemctl", "show", UNIT, "-p", "ActiveState,SubState,UnitFileState"))
    print("is-active:", sh("systemctl", "is-active", UNIT), "| is-enabled:", sh("systemctl", "is-enabled", UNIT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
