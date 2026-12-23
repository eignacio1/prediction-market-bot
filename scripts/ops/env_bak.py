#!/usr/bin/env python3
"""Compare the leftover .env.bak_w153_5 on the box with the live .env, and delete it only when every setting in it is in .env with the same value.

  check    names and counts only. Never a value, a length or a hash of one.
  remove   check, then delete that one file. Operator approval 2026-12-23 12:00 PT ("proceed as recommended"). Any difference: refuses.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAME = ".env.bak_w153_5"          # this file only, by name: never a pattern


def settings(path: Path) -> dict:
    out = {}
    for line in path.read_text().splitlines():  # ledger-read-ok: a small settings file, not a ledger
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def compare(root: Path) -> dict:
    old, live = settings(root / NAME), settings(root / ".env")
    return {"old": len(old), "live": len(live), "missing": sorted(k for k in old if k not in live),
            "different": sorted(k for k in old if k in live and live[k] != old[k]), "only_live": sorted(k for k in live if k not in old)}


def main(argv=None, root: Path = ROOT) -> int:
    mode = (argv if argv is not None else sys.argv[1:] or ["check"])[0]
    bak = root / NAME
    if bak.is_symlink() or not bak.is_file():
        print("NOTHING TO DO: %s is not there" % NAME)
        return 0
    r = compare(root)
    print("old copy: %(old)d settings; live file: %(live)d. Missing from live: %(missing)s. Different in live: %(different)s. Only in live: %(only_live)s" % r)
    if r["missing"] or r["different"] or not r["old"]:
        print("REFUSED: the old copy is not fully contained in the live file; nothing deleted")
        return 0 if mode == "check" else 1
    print("MATCH: every setting in the old copy is in the live file with the same value")
    if mode == "remove":
        bak.unlink()
        print("DELETED %s" % NAME if not bak.exists() else "ERROR: still there")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
