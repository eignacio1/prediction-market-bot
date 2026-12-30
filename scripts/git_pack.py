#!/usr/bin/env python3
"""Pack the main folder's git store without losing a single object (GG-2198). Run by hand, on the operator's yes, with no other terminal open.

    python3 scripts/git_pack.py --repo DIR            what it would do; changes nothing
    python3 scripts/git_pack.py --repo DIR --pack     write down every object, pack, read every object's name again, compare, check

Only ``git repack -d`` without -a: named work (branches, tags, stashes, every copy's own log) goes into one new pack, and loose files that are now in a pack
go. An object nothing names is not packed and not removed. Never gc, prune or maintenance, and .git/objects/maintenance.lock stays: without it git would
tidy up by itself and could drop unnamed commits after two weeks.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

SAFE = ["-c", "gc.auto=0", "-c", "maintenance.auto=false", "-c", "pack.threads=2", "-c", "pack.windowMemory=256m"]


def git(repo: Path, *a, check=True) -> str:
    r = subprocess.run(["git", *SAFE, *a], cwd=repo, capture_output=True, text=True, errors="replace")
    if check and r.returncode:
        raise SystemExit(f"STOP: git {a[0]}: {r.stderr.strip()[-400:]}")
    return r.stdout


def objects(repo: Path) -> set:
    return set(git(repo, "cat-file", "--batch-all-objects", "--batch-check=%(objectname) %(objecttype)").splitlines())


def store_mb(store: Path) -> tuple:
    loose = packed = n = 0
    for d in os.scandir(store / "objects"):
        if d.is_dir():
            for f in os.scandir(d.path):
                s = f.stat().st_blocks * 512
                if len(d.name) == 2:
                    loose, n = loose + s, n + 1
                elif d.name == "pack":
                    packed += s
    return n, round(loose / 1e6), round(packed / 1e6)


def busy(store: Path) -> str:
    locks = [str(p.relative_to(store)) for p in [store / "index.lock", store / "packed-refs.lock", store / "gc.pid", *store.glob("worktrees/*/index.lock")] if p.exists()]
    if locks:
        return "git is at work: " + ", ".join(locks[:3])
    r = subprocess.run(["ps", "-axo", "pid=,command="], capture_output=True, text=True).stdout.splitlines()
    g = [x.strip()[:80] for x in r if len(x.split()) > 1 and os.path.basename(x.split()[1]) == "git"]
    return f"a git command is running: {g[0]}" if g else ""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--pack", action="store_true")
    a = ap.parse_args(argv)
    store = Path(git(a.repo, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())
    n, loose, packed = store_mb(store)
    print(f"before: {n} loose files {loose} MB, packs {packed} MB")
    why = busy(store)
    if why:
        print("STOP:", why)
        return 1
    free = shutil.disk_usage(store).free / 1e6
    if free < loose / 2 + 2000:
        print(f"STOP: {free / 1000:.1f} GB free is too little")
        return 1
    if not a.pack:
        print("nothing changed; add --pack to do it")
        return 0
    t, before, refs = time.time(), objects(a.repo), git(a.repo, "for-each-ref")
    note = store / f"objects_before_pack_{time.strftime('%Y%m%dT%H%M%S')}.txt"
    note.write_text("\n".join(sorted(before)) + "\n")
    print(f"{len(before)} objects written down in {note.name}")
    git(a.repo, "repack", "-d", "-q")
    after = objects(a.repo)
    lost = before - after
    n, loose, packed = store_mb(store)
    print(f"after:  {n} loose files {loose} MB, packs {packed} MB, {time.time() - t:.0f} s")
    if lost or git(a.repo, "for-each-ref") != refs:
        print(f"PROBLEM: {len(lost)} objects missing, first {sorted(lost)[:3]}" if lost else "PROBLEM: a branch or tag moved during the run")
        return 2
    r = subprocess.run(["git", "fsck", "--connectivity-only", "--no-dangling"], cwd=a.repo, capture_output=True, text=True)
    bad = [x for x in (r.stdout + r.stderr).splitlines() if "missing" in x or "broken" in x or x.startswith("error")]
    print(f"every one of the {len(before)} objects is still there; connections: " + ("OK" if not bad else f"{len(bad)} warnings, first: {bad[0]}"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
