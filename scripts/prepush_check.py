#!/usr/bin/env python3
"""Pre-push check: the CI failures a terminal can see in ~1-2 minutes locally, BEFORE pushing.

Operator 2026-12-18 09:16 PT: terminals must stop pushing and waiting on CI for checks they can run themselves.
Run this before EVERY push. It runs:
  1. every step of the Docs Guard workflow (.github/workflows/docs_guard.yml), read from the workflow so it never drifts;
  2. the repo-invariant tests that CI most often fails on (isolation, ledger reads, registries, host guard);
  3. the tests for what this branch changed (changed tests + tests that name a changed module).
Exit 0 = push. Exit 1 = fix first. Tests that cannot even be collected on this machine's Python
(missing optional deps) are listed as ENV-SKIP, not failures; CI on 3.11 covers them.
CI stays as the final record on the PR. NOBODY polls it: push once, write the handoff, end. The window merges on green.

Usage: python3 scripts/prepush_check.py [--base origin/main] [--max-tests 60]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUARD_WF = ROOT / ".github" / "workflows" / "docs_guard.yml"
INVARIANT_TESTS = [
    "tests/test_doctrine_label_words.py",
    "tests/test_nfl_game_rating.py", "tests/test_w186_1_qb_known.py",  # read the live ratings file; a data-only refresh broke main (12-30, W210)
    "tests/test_w142_2_nba_pam_inputs.py",  # reads the real deploy/demo_fill.env; a new switch line broke it in CI only (12-30)
    "tests/test_exploratory_isolation.py", "tests/test_no_param_ledger_reads.py", "tests/test_no_whole_file_ledger_reads.py",
    "tests/test_runtime_registry.py", "tests/test_asset_registry.py", "tests/test_asset_board.py", "tests/test_connection_map.py", "tests/test_push_test.py", "tests/test_review_is_kept.py", "tests/test_hypothesis_registry_check.py",
    "tests/test_doc_registry.py", "tests/test_kalshi_host_guard.py", "tests/test_data_sources.py", "tests/test_approval_path_invariants.py",
    "tests/test_market_type_registry.py",
    "tests/test_running_inventory.py",   # every new PM_* switch must be classified (missed 3x in Waves 163-165)
    "tests/test_w119_4_readers.py",   # every PRICE_ARCHIVE reader goes through io_jsonl (missed by W167.3 and W168.4)
    "tests/test_w165_5_prop_shapes.py",   # reads HYPOTHESIS_DOCTRINE; CI caught it on #855, prepush did not (Hard Rule 17)
    "tests/test_w144_5_ledger_rotation.py",   # a new reader of an audited ledger; CI caught it on #864, prepush did not
    "tests/test_no_always_true_asserts.py",
    "tests/test_w174_6_dead_switches.py",   # any new file naming a retired switch; CI caught it on #899, prepush did not
    "tests/test_w175_3_job_memory_fit.py",   # a new gated switch needs a memory answer; CI caught it on #946, prepush did not
    "tests/test_w170_2_proof_scoreboard.py",   # reads HYPOTHESIS_DOCTRINE; CI caught it on 71e36660, prepush did not (W123)
]


def sh(cmd: str, timeout: int = 600) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True, timeout=timeout,
                          env={**os.environ, "PYTHONPATH": "src:."})   # CI's path: a shell with tests/ on it hid a bad import (W181)


def guard_steps() -> list[str]:
    steps = []
    for line in GUARD_WF.read_text().splitlines():
        m = re.match(r"\s*run:\s*(python3? .+)$", line)
        if m:
            steps.append(m.group(1).strip())
    return steps


def changed_files(base: str) -> list[str]:
    sh(f"git fetch -q origin {base.split('/', 1)[-1]}")
    out = sh(f"git diff --name-only {base}...HEAD; git diff --name-only; git diff --name-only --cached; "
             f"git ls-files --others --exclude-standard").stdout.split()
    return sorted(set(f for f in out if (ROOT / f).exists()))


def tests_for(changed: list[str], cap: int) -> list[str]:
    tests = {f for f in changed if re.match(r"tests/test_.*\.py$", f)}
    stems = {Path(f).stem for f in changed if f.endswith(".py") and (f.startswith("src/") or f.startswith("scripts/"))}
    stems = {s for s in stems if s not in ("__init__", "__main__") and len(s) > 3}
    for s in sorted(stems):
        r = sh(f"grep -rlw --include='test_*.py' {s} tests")
        tests.update(r.stdout.split())
    readers: set[str] = set()
    # A changed data or doc file selects the tests that read it by name (CI caught ASSET_REGISTRY.toml on #878, W131).
    for name in sorted({Path(f).name for f in changed if Path(f).suffix in (".toml", ".json", ".md", ".html", ".csv")}):
        tests.update(sh(f"grep -rlF --include='test_*.py' -- {shlex.quote(name)} tests").stdout.split())
        # ... and the tests of any module that reads it (theses.toml is only named in theses.py; CI caught it on #886, W139).
        for mod in sh(f"grep -rlF --include='*.py' -- {shlex.quote(name)} src scripts").stdout.split():
            stem = Path(mod).stem
            if stem not in ("__init__", "__main__") and len(stem) > 3:
                readers.update(sh(f"grep -rlw --include='test_*.py' {stem} tests").stdout.split())
    tests.update(readers if len(readers) <= 40 else sorted(readers)[:40])
    if len(readers) > 40:   # the cut is never silent: it hid the ledger test when H-EXEC-4 was parked (W143)
        print(f"note: {len(readers) - 40} tests of modules that read a changed file were cut")
    if any(f.endswith("HYPOTHESIS_DOCTRINE.md") for f in changed):   # every reader of the hypothesis list must agree with it
        tests.update(t for t in ("tests/test_w171_1_forward_look_ledger.py", "tests/test_w170_2_proof_scoreboard.py") if (ROOT / t).exists())
    if len(tests) > cap:
        print(f"note: {len(tests) - cap} of {len(tests)} matching test files NOT run (--max-tests {cap}); first dropped: "
              f"{sorted(tests)[cap]}. CI runs them.")
    return sorted(tests)[:cap]


def parse_findings(names: list[str], read) -> list[str]:
    """A changed .toml / .json that does not parse, or a file with leftover merge markers. A hand merge broke theses.toml under a CLEAN (W143)."""
    try:
        import tomllib
    except ImportError:             # Python 3.9 / 3.10: json and markers only
        tomllib = None
    out = []
    for f in names:
        ext = Path(f).suffix
        if ext not in (".toml", ".json", ".md", ".py", ".env"):
            continue
        text = read(f)
        if re.search(r"^(<{7}|>{7}) ", text, re.M):
            out.append(f"{f}: leftover merge markers")
        try:
            if ext == ".json":
                json.loads(text)
            elif ext == ".toml" and tomllib:
                tomllib.loads(text)
        except ValueError as e:
            out.append(f"{f} does not parse: {str(e)[:120]}")
    return out


def expert_findings(names: list[str], read, first_commit) -> list[str]:
    """Operator 12-22 22:04 PT: no terminal builds before its expert is loaded. For one block's handoff (Wave 174 on): the branch
    adds an '## Expert sheet', committed no later than its first code file, and the handoff ends METHODS with a LIBRARY: line."""
    hand = [f for f in names if re.search(r"SESSION_HANDOFF_.*_W(\d+)_\d+", f)]
    if len(hand) != 1 or int(re.search(r"_W(\d+)_", hand[0]).group(1)) < 174:
        return []
    out = []
    if not re.search(r"\bLIBRARY:", read(hand[0])):
        out.append("handoff METHODS has no 'LIBRARY:' line")
    if int(re.search(r"_W(\d+)_", hand[0]).group(1)) >= 183 and not re.search(r"\btravelled:\W*\S.{15,}", read(hand[0])):
        out.append("handoff has no 'travelled:' line: which cells, trees and sports decide differently, and where else it should go (DOCTRINE 1c)")
    sheets = [f for f in names if f.endswith(".md") and f != hand[0] and "## Expert sheet" in read(f)
              and "METHODS_LIBRARY" not in f and "COMMON_RULES" not in f]
    if not sheets:
        return out + ["no '## Expert sheet' in this branch (COMMON_RULES 7)"]
    code = [first_commit(f) for f in names if f.endswith((".py", ".sh"))]
    if code and min(first_commit(f) for f in sheets) > min(code):
        out.append("the expert sheet was committed after the code")
    return out


def branch_first_commit(base: str):
    order = {h: i for i, h in enumerate(sh(f"git rev-list --reverse {base}..HEAD").stdout.split())}

    def first(f: str) -> int:
        hs = sh(f"git log --reverse --format=%H {base}..HEAD -- {shlex.quote(f)}").stdout.split()
        return order.get(hs[0], len(order)) if hs else len(order)
    return first


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--max-tests", type=int, default=150)
    a = ap.parse_args()
    t0 = time.time()
    bad = []
    for step in guard_steps():
        r = sh(step)
        ok = r.returncode == 0
        print(("ok    " if ok else "FAIL  ") + "guard: " + step)
        if not ok:
            bad.append(step)
            print("      " + (r.stdout + r.stderr).strip().splitlines()[-1][:200] if (r.stdout + r.stderr).strip() else "")
    changed = changed_files(a.base)
    for f in expert_findings(changed, lambda p: (ROOT / p).read_text(errors="replace"), branch_first_commit(a.base)):
        print("FAIL  expert: " + f)
        bad.append(f)
    for f in parse_findings(changed, lambda p: (ROOT / p).read_text(errors="replace")):
        print("FAIL  parse: " + f)
        bad.append(f)
    tests = sorted(set(t for t in INVARIANT_TESTS if (ROOT / t).exists()) | set(tests_for(changed, a.max_tests)))
    print(f"tests: {len(tests)} files ({len(changed)} changed files vs {a.base})")
    if tests:
        r = sh("python3 -m pytest -q -p no:cacheprovider --continue-on-collection-errors " + " ".join(tests), timeout=1200)
        tail = (r.stdout + r.stderr).strip().splitlines()
        env = [l for l in tail if l.startswith("ERROR ") and ("ModuleNotFoundError" in r.stdout or "ImportError" in r.stdout)]
        fails = [l for l in tail if l.startswith("FAILED ")]
        for l in env:
            print("ENV-SKIP " + l[6:] + "  (cannot collect on this Python; CI 3.11 covers it)")
        new_fails = fails
        if fails:   # a failure that also fails on the base is this machine's (missing optional deps), not this branch's
            ids = [l[7:].split(" - ")[0].strip() for l in fails]
            base_dir = Path("/tmp") / f"prepush_base_{abs(hash(str(ROOT))) % 10**8}"
            sh(f"git worktree remove --force {base_dir} 2>/dev/null; git worktree add -q --detach {base_dir} {a.base}")
            rb = subprocess.run("python3 -m pytest -q -p no:cacheprovider " + " ".join(f"'{i}'" for i in ids), shell=True,
                                cwd=base_dir, capture_output=True, text=True, timeout=900)
            sh(f"git worktree remove --force {base_dir}")
            base_failed = {l[7:].split(" - ")[0].strip() for l in (rb.stdout + rb.stderr).splitlines() if l.startswith("FAILED ")}
            base_failed |= {i for i in ids if f"ERROR {i}" in rb.stdout}
            new_fails = [l for l, i in zip(fails, ids) if i not in base_failed]
            for l, i in zip(fails, ids):
                if i in base_failed:
                    print("PRE-EXISTING " + i + "  (fails on " + a.base + " too: this machine, not this branch)")
        for l in new_fails:
            print("FAIL  " + l[7:])
        if new_fails:
            bad.append(f"{len(new_fails)} test(s)")
        print("      " + (tail[-1] if tail else "no pytest output"))
    print(f"prepush_check: {'CLEAN, push' if not bad else 'FIX FIRST: ' + '; '.join(bad)}  ({time.time() - t0:.0f}s)")
    marker = Path(sh("git rev-parse --git-dir").stdout.strip() or ".git")
    marker = marker if marker.is_absolute() else ROOT / marker
    head = sh("git rev-parse HEAD").stdout.strip()
    dirty = sh("git status --porcelain --untracked-files=no").stdout.strip()
    if not bad and head and not dirty:
        (marker / "prepush_clean").write_text(head)   # read by scripts/session_landed_check.sh (HANDED OFF state)
    elif not bad and dirty:
        print("note: uncommitted changes, so no CLEAN marker was written. Commit, then re-run, before the push.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
