#!/usr/bin/env python3
"""W141.6 / B-149: READ-ONLY size of the non-ledger state files that recurring readers load whole (allowlisted task `state_sizes_read`).

Why: tests/ledger_read_param_baseline.txt marks 55 enforced reads `recurring`, and BURN_DOWN.md says "size unmeasured on the box" for
almost all of them, so "biggest first" was a guess. `disk_read` reports directories, not the one JSON / parquet / CSV a reader opens.

Prints (changes nothing, stdlib only, bounded by a wall-clock cap):
  1. the TOP_FILES largest files that are NOT append-only ledgers (.json .parquet .csv .md .toml .txt; .jsonl and .gz excluded) at or above
     MIN_BYTES, as: size, age since last write, repo-relative path;
  2. every directory that holds at least MANY_FILES such files (per-game / per-day stores: one reader opens them all in a loop), as
     count, total size, largest, path.
Directories skipped: .git, venv, node_modules, __pycache__, .claude.

  python3 scripts/state_sizes_read.py [--root DIR] [--top N] [--min-bytes N]
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE_SUFFIXES = (".json", ".parquet", ".csv", ".md", ".toml", ".txt")
SKIP_DIRS = {".git", "venv", ".venv", "node_modules", "__pycache__", ".claude"}
TOP_FILES = 60
MIN_BYTES = 100 * 1024
MANY_FILES = 200
WALL_CAP_S = 120.0


def human(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if abs(n) < 1024 or unit == "GB":
            return ("%d %s" % (n, unit)) if unit == "B" else ("%.1f %s" % (n, unit))
        n /= 1024.0
    return "%d B" % n


def age(seconds: float) -> str:
    if seconds < 3600:
        return "%dm" % (seconds // 60)
    if seconds < 172800:
        return "%.1fh" % (seconds / 3600)
    return "%.1fd" % (seconds / 86400)


def scan(root: Path, min_bytes: int = MIN_BYTES, wall_cap_s: float = WALL_CAP_S, now: float | None = None):
    """-> (big files [(size, age_s, rel)], dirs [(count, total, largest, rel)], truncated)."""
    now = time.time() if now is None else now
    t0 = time.monotonic()
    big: list[tuple[int, float, str]] = []
    per_dir: dict[str, list[int]] = {}
    truncated = False
    for dirpath, dirnames, filenames in os.walk(root):
        if time.monotonic() - t0 > wall_cap_s:
            truncated = True
            break
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fn in filenames:
            if not fn.endswith(STATE_SUFFIXES):
                continue
            p = os.path.join(dirpath, fn)
            try:
                st = os.stat(p)
            except OSError:
                continue
            rel = os.path.relpath(p, root)
            per_dir.setdefault(os.path.relpath(dirpath, root), []).append(st.st_size)
            if st.st_size >= min_bytes:
                big.append((st.st_size, max(0.0, now - st.st_mtime), rel))
    dirs = [(len(v), sum(v), max(v), d) for d, v in per_dir.items() if len(v) >= MANY_FILES]
    return big, dirs, truncated


def render(big, dirs, truncated, top: int = TOP_FILES) -> str:
    out = ["STATE FILES (non-ledger, not .jsonl/.gz) at or above the size floor, largest first:"]
    for size, age_s, rel in sorted(big, reverse=True)[:top]:
        out.append("  %10s  %6s old  %s" % (human(size), age(age_s), rel))
    if not big:
        out.append("  (none)")
    out.append("")
    out.append("DIRECTORIES HOLDING >= %d state files (one reader may open them all):" % MANY_FILES)
    for n, total, largest, d in sorted(dirs, key=lambda t: -t[1]):
        out.append("  %6d files  %10s total  %10s largest  %s" % (n, human(total), human(largest), d))
    if not dirs:
        out.append("  (none)")
    if truncated:
        out.append("")
        out.append("TRUNCATED: wall-clock cap reached; the lists above are a lower bound.")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--top", type=int, default=TOP_FILES)
    ap.add_argument("--min-bytes", type=int, default=MIN_BYTES)
    a = ap.parse_args(argv)
    big, dirs, truncated = scan(Path(a.root), a.min_bytes)
    print(render(big, dirs, truncated, a.top))
    return 0


if __name__ == "__main__":
    sys.exit(main())
