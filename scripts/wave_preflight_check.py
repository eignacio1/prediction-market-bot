#!/usr/bin/env python3
"""Mechanical wave pre-flight (W104 / W105, operator 12-09 14:04 PT): every concrete reference in the queue's NOW section must exist.

It does not judge strategy or state; it removes the class of error where a block names a file, script, switch, test or gap that does not
exist, or names a hypothesis / experiment id the repo has never heard of. Run it before any audit and before sending a wave:

    python3 scripts/wave_preflight_check.py            # checks 04_EXECUTION/ACTIVE_QUEUE.md's NOW section against this checkout
    python3 scripts/wave_preflight_check.py --text F   # checks a draft file instead

Exit 1 when anything is unresolved; every finding names the reference and what was searched.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH_RE = re.compile(r"`([A-Za-z0-9_./-]+\.(?:py|md|toml|json|sh|yml|yaml|env|txt|jsonl))`|(?<![\w/])((?:scripts|src|tests|deploy|02_ARCHITECTURE_DESIGN|03_DECISIONS|04_EXECUTION|05_RESEARCH_EXPERIMENTS|12_EXPLORATORY)/[A-Za-z0-9_./-]+\.(?:py|md|toml|json|sh))")
BARE_PY_RE = re.compile(r"(?<![\w/.])([a-z][a-z0-9_]+\.py)\b")
SWITCH_RE = re.compile(r"\b(PM_[A-Z0-9_]+)\b")
ID_RE = re.compile(r"\b((?:GG|H|EXP|B)-[A-Z0-9][A-Z0-9-]*[0-9A-Z])\b")
TASK_RE = re.compile(r"\b([a-z0-9_]+_(?:read|install|stop|readback))\b")
NEW_HINT = re.compile(r"\bnew\b|DRAFT|draft|_W1\d\d|PREFLIGHT_W|COMMON_RULES_W", re.I)


def now_section(text: str) -> str:
    i = text.find("## ▶ NOW")
    j = text.find("## Needs your decision", i)
    return text[i:j] if i >= 0 else text


def git_files() -> list[str]:
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, check=True).stdout
    return out.splitlines()


def grep_repo(token: str, paths: list[str]) -> bool:
    r = subprocess.run(["git", "-C", str(ROOT), "grep", "-q", "-F", token, "--", *paths], capture_output=True)
    return r.returncode == 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", help="draft file to check instead of the queue's NOW section")
    a = ap.parse_args(argv)
    src = Path(a.text) if a.text else ROOT / "04_EXECUTION" / "ACTIVE_QUEUE.md"
    body = now_section(src.read_text())  # ledger-read-ok: the queue or a wave draft, a small markdown file
    files = git_files()
    basenames = {Path(f).name for f in files}
    findings: list[str] = []
    lines = body.splitlines()

    def line_of(tok: str) -> str:
        for ln in lines:
            if tok in ln:
                return ln.strip()[:140]
        return ""

    seen = set()
    for m in PATH_RE.finditer(body):
        p = m.group(1) or m.group(2)
        if p in seen:
            continue
        seen.add(p)
        ctx = line_of(p)
        if "/" in p:
            ok = p in files or any(f.startswith(p.rstrip("/")) for f in files)
        else:
            ok = Path(p).name in basenames
        if not ok and not NEW_HINT.search(ctx):
            findings.append(f"PATH not on this checkout: {p}  | {ctx}")
    for m in BARE_PY_RE.finditer(body):
        p = m.group(1)
        if p in seen:
            continue
        seen.add(p)
        if p not in basenames and not NEW_HINT.search(line_of(p)):
            findings.append(f"SCRIPT not found anywhere: {p}  | {line_of(p)}")
    for sw in sorted(set(SWITCH_RE.findall(body))):
        if not grep_repo(sw, ["src", "scripts", "deploy"]):
            findings.append(f"SWITCH not read anywhere in src/ scripts/ deploy/: {sw}  | {line_of(sw)}")
    for tid in sorted(set(ID_RE.findall(body))):
        where = ["03_DECISIONS", "02_ARCHITECTURE_DESIGN", "04_EXECUTION/ROLLING_BACKLOG.json", "05_RESEARCH_EXPERIMENTS", "12_EXPLORATORY"]
        if not grep_repo(tid, where):
            findings.append(f"ID unknown to the gap log / doctrine / backlog / experiments: {tid}  | {line_of(tid)}")
    tasks_src = (ROOT / "scripts" / "box_tasks.py").read_text()  # ledger-read-ok: source file, not a ledger
    for t in sorted(set(TASK_RE.findall(body))):
        if f'"{t}"' not in tasks_src and not NEW_HINT.search(line_of(t)):
            findings.append(f"BOX TASK not in the allowlist: {t}  | {line_of(t)}")

    print(f"wave_preflight_check: {src.name}, {len(seen)} paths, {len(set(SWITCH_RE.findall(body)))} switches, "
          f"{len(set(ID_RE.findall(body)))} ids, {len(set(TASK_RE.findall(body)))} task names checked")
    for f in findings:
        print("  - " + f)
    print("CLEAN" if not findings else f"{len(findings)} unresolved (fix, or mark the line 'new' / 'DRAFT' if it is created by the block)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
