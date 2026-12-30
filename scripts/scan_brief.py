#!/usr/bin/env python3
"""The governance scan in at most 25 lines: only what is red, broken or silent (SW-12, 2026-12-24). Reads the full scan on stdin or from a path.

The full scan is about 43 KB and opens with 90 bare status lines, so the alarms were never seen. Nothing is dropped from the full file; this says where it is."""
from __future__ import annotations

import re
import sys

LIMIT = 25
ALARM = re.compile(r"^\s*(RED\b|SILENT\b|DUPLICATE|MISMATCH|VIOLATION|FAIL|BLIND\b|\*\*\*|⚠|❌)|\bBLIND\b|: RED\b|RED since|[1-9]\d* (stub\(s\) found|RED \()|[1-9]\d* total violations")
HEAD = re.compile(r"^(?!RED\b)[A-Z][A-Z0-9 .'/()-]{6,}")
COUNT = re.compile(r"^\s*\d+ open / \d+ total")


def brief(text: str) -> list:
    out, head, blind = [], "", {}
    for line in text.splitlines():
        if HEAD.match(line):
            head = line.split("(")[0].split(":")[0].strip()[:40]
        if COUNT.match(line):
            out.append("gaps: " + line.strip())
        elif (ALARM.search(line) or ("***" in line and re.search(r"ALARM|ALERT|REFUSED", line))) and "GG-199-CLASS" not in line and not (HEAD.match(line) and not re.search(r"[1-9]\d* RED|: RED|violations", line)):
            s = line.strip()
            out.append(s[:200] if HEAD.match(line) else f"[{head}] {s[:180]}")
        if re.search(r"UNREACHABLE|SOURCE_UNAVAILABLE|UNAVAILABLE --", line):
            blind[head] = blind.get(head, 0) + 1
    out = list(dict.fromkeys(out))
    if blind:        # GG-2196: a check that could not run read the same as a check that passed
        out.insert(0, "NOT CHECKED FROM THIS MACHINE (no answer is not a pass): " + ", ".join(blind))
    return out[:LIMIT] + ([f"... {len(out) - LIMIT} more alarm lines in the full scan"] if len(out) > LIMIT else [])


if __name__ == "__main__":
    rows = brief(open(sys.argv[1], encoding="utf-8", errors="replace").read() if len(sys.argv) > 1 else sys.stdin.read())  # ledger-read-ok: a repo text file on a developer machine, never on the server
    print("\n".join(rows) if rows else "nothing red")
