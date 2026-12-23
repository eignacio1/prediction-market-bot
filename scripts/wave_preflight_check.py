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


# Wave structure (rules cleanup 2026-12-21, operator 12-18 22:46 PT: "the more the rules list grows -- the higher likelihood you guys just
# don't apply any of them"). Every rule a script can check lives here, not in prose. Applies only when the text has "### W<n>.<k>" blocks.
BLOCK_RE = re.compile(r"^### W?(\d+)\.(\d+)\b.*$", re.M)
PURPOSE_RE = re.compile(r"^PURPOSE:\s*(.*)$", re.M)
KIND_RE = re.compile(r"(BREADTH|DEPTH|EXECUTION|PROOF|PLUMBING)\b")
NEGATED_RE = re.compile(r"\b(never|not|no|don't|do not|without)\b", re.I)
CI_WAIT_RE = re.compile(r"done when merged|wait (?:for|on) CI|until CI (?:is )?green|gh pr checks --watch|gh run watch", re.I)
TIME_DEP_RE = re.compile(r"\b(?:wait until|paste (?:it |this )?after|(?:do not|don't) start until)\b", re.I)
MODEL_RE = re.compile(r"\b(Opus|Fable)\b")
# W171.1: every block lists what it reads; a pull states its cost (calls and rate, or minutes) before a terminal starts it.
PULL_RE = re.compile(r"\bpull(?:s|ed|ing)?\b(?![ -]requests?\b)", re.I)
NO_PULL_RE = re.compile(r"\b(?:no|not|never|without)\b[^.;:]{0,20}$", re.I)
MINUTES_RE = re.compile(r"\d\s*(?:min|mins|minutes?)\b", re.I)
CALLS_RE = re.compile(r"\d[\d,]*k?\s+(?:\w+\s+)?(?:calls?|requests?)\b", re.I)
RATE_RE = re.compile(r"(?:req|reqs|requests?|calls?)\s*(?:/\s*|per\s+)(?:s|sec|second|min|minute)\b|\d\s*/\s*s\b", re.I)


def input_entries(blk: str) -> list[str] | None:
    """The bullet entries under a block's 'Inputs:' line, wrapped lines joined; None when there is no such line."""
    lines = blk.splitlines()
    i = next((n for n, ln in enumerate(lines) if ln.startswith("Inputs:")), None)
    if i is None:
        return None
    out: list[str] = []
    for ln in lines[i + 1:]:
        if ln.startswith("- "):
            out.append(ln[2:].strip())
        elif out and ln.startswith((" ", "\t")) and ln.strip():
            out[-1] += " " + ln.strip()
        else:
            break
    return out


def unpriced_pull(entry: str) -> bool:
    if not any(not NO_PULL_RE.search(entry[: m.start()]) for m in PULL_RE.finditer(entry)):
        return False
    return not (MINUTES_RE.search(entry) or (CALLS_RE.search(entry) and RATE_RE.search(entry)))


def structure_findings(body: str) -> list[str]:
    """WINDOW_RULES 3 / 5 / 6, Hard Rules 12 and 17, D-34. Empty list when the text has no blocks."""
    heads = list(BLOCK_RE.finditer(body))
    if not heads:
        return []
    out: list[str] = []
    header = body[: heads[0].start()]
    if not re.search(r"^\W*Dependencies:", header, re.M | re.I):
        out.append("WAVE has no Dependencies line in its header (WINDOW_RULES 5)")
    if "Hard Rule 17" not in header and "COMMON_RULES.md" not in header:
        out.append("WAVE header cites neither Hard Rule 17 nor COMMON_RULES.md for delivery (WINDOW_RULES 6)")
    m = MODEL_RE.search(header)
    if m and not NEGATED_RE.search(header[max(0, m.start() - 40): m.end() + 10]):
        out.append(f"WAVE names {m.group(1)} for terminals; Sonnet is the ceiling unless the operator says otherwise (D-34)")
    fix_blocks = []
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
        blk = body[h.start(): end]
        name = f"W{h.group(1)}.{h.group(2)}"
        pm = PURPOSE_RE.search(blk)
        if not pm:
            out.append(f"BLOCK {name} has no 'PURPOSE:' line (Hard Rule 12)")
        else:
            km = KIND_RE.match(pm.group(1).strip())
            if not km:
                out.append(f"BLOCK {name} PURPOSE does not open with its kind: BREADTH / DEPTH / EXECUTION / PROOF / PLUMBING (WINDOW_RULES 3)")
            elif km.group(1) == "PLUMBING" and "OPERATOR-REQUESTED" not in pm.group(1):
                fix_blocks.append(name)   # a block the operator asked for by name is his call, not window padding
        if not re.search(r"^METHODS:.*\bM[1-9]\b", blk, re.M):
            out.append(f"BLOCK {name} has no 'METHODS:' line naming a METHODS_LIBRARY section (M1-M9; operator 12-21 21:50 PT)")
        entries = input_entries(blk)
        if not entries:
            out.append(f"BLOCK {name} has no 'Inputs:' line followed by at least one '- ' entry (W171.1)")
        for e in entries or []:
            if unpriced_pull(e):
                out.append(f"BLOCK {name} Inputs entry mentions a pull without calls and rate, or minutes: {e[:120]}")
        if "END OF BLOCK" not in blk:
            out.append(f"BLOCK {name} has no 'END OF BLOCK' line")
    if len(fix_blocks) > 1:
        out.append(f"WAVE has {len(fix_blocks)} PLUMBING blocks (fixes, landings, infrastructure) ({', '.join(fix_blocks)}); at most one (WINDOW_RULES 3, W114)")
    for ln in body.splitlines():
        for rx, label in ((CI_WAIT_RE, "waits on CI (Hard Rule 17)"), (TIME_DEP_RE, "waits on future time (WINDOW_RULES 5)")):
            if rx.search(ln) and not NEGATED_RE.search(ln):
                out.append(f"LINE {label}: {ln.strip()[:140]}")
    return out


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
        if not grep_repo(sw, ["src", "scripts", "deploy"]) and not NEW_HINT.search(line_of(sw)):
            findings.append(f"SWITCH not read anywhere in src/ scripts/ deploy/: {sw}  | {line_of(sw)}")
    for tid in sorted(set(ID_RE.findall(body))):
        where = ["03_DECISIONS", "02_ARCHITECTURE_DESIGN", "04_EXECUTION/ROLLING_BACKLOG.json", "05_RESEARCH_EXPERIMENTS", "12_EXPLORATORY"]
        if not grep_repo(tid, where) and not NEW_HINT.search(line_of(tid)):
            findings.append(f"ID unknown to the gap log / doctrine / backlog / experiments: {tid}  | {line_of(tid)}")
    tasks_src = (ROOT / "scripts" / "box_tasks.py").read_text()  # ledger-read-ok: source file, not a ledger
    for t in sorted(set(TASK_RE.findall(body))):
        if f'"{t}"' not in tasks_src and not NEW_HINT.search(line_of(t)):
            findings.append(f"BOX TASK not in the allowlist: {t}  | {line_of(t)}")

    findings.extend(structure_findings(body))

    print(f"wave_preflight_check: {src.name}, {len(seen)} paths, {len(set(SWITCH_RE.findall(body)))} switches, "
          f"{len(set(ID_RE.findall(body)))} ids, {len(set(TASK_RE.findall(body)))} task names checked")
    for f in findings:
        print("  - " + f)
    print("CLEAN" if not findings else f"{len(findings)} unresolved (fix, or mark the line 'new' / 'DRAFT' if it is created by the block)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
