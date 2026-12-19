#!/usr/bin/env python3
"""W164.5 box key `exec_backfill_net_read`: the entry for 12_EXPLORATORY/exec_backfill/net_read.py. READ-ONLY apart from ONE sealed file.

Why it lives in scripts/: the EXPLORATORY fence (CHARTER rule 3, tests/test_exploratory_isolation.py) forbids a 12_EXPLORATORY module from writing outside its
folder and from naming the shadow ledger paths. This wrapper supplies the paths and the one sanctioned write: the frozen tests' own populations (sealed.SEALS)
go to exp_output/sealed/exec_backfill_net_<UTC>.json (mode 0600, gitignored); stdout gets that path and the file's sha256 and NOTHING else about it
(operator addendum 12-18 15:01 PT). The window opens the file at each test's scheduled look.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "12_EXPLORATORY" / "exec_backfill"))

import net_read as nr  # noqa: E402

SHADOW = REPO / "exp_output" / "PREGAME_SHADOW"
NHL = REPO / "data" / "shadow" / "nhl"
TAPE = REPO / "exp_output" / "TRADE_PRINTS"
SEALED_DIR = REPO / "exp_output" / "sealed"


def sealed_writer(out_dir: Path, now: datetime):
    """A writer for net_read.run: the sealed rows and their per-test tables to one 0600 file; returns only {path, sha256}."""
    def write(recs: list):
        sealed = [r for r in recs if r[5]]
        if not sealed:
            return None
        doc = {"schema": nr.SCHEMA + "/sealed", "written": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "tests": {}}
        for name in sorted({r[5] for r in sealed}):
            part = [r for r in sealed if r[5] == name]
            doc["tests"][name] = {"rows": part, "tables": nr.summarise(part)}
        body = json.dumps(doc, sort_keys=True, default=str).encode()
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / ("exec_backfill_net_%s.json" % now.strftime("%Y%m%dT%H%M%SZ"))
        fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as fh:
            fh.write(body)
        return {"path": str(path), "sha256": hashlib.sha256(body).hexdigest()}
    return write


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shadow-dir", type=Path, default=SHADOW)
    ap.add_argument("--nhl-dir", type=Path, default=NHL)
    ap.add_argument("--tape", type=Path, default=TAPE)
    ap.add_argument("--sealed-dir", type=Path, default=SEALED_DIR)
    a = ap.parse_args(argv)
    os.environ["PM_SHADOW_DIR"] = tempfile.mkdtemp(prefix="ebn_noledger_")   # router v1's previous-mid ledger read finds nothing; the replay's own memory serves
    res = nr.run(a.shadow_dir, a.nhl_dir, a.tape, sealed_writer(a.sealed_dir, datetime.now(timezone.utc)))
    print(nr.render(res))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
