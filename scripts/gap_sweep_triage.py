#!/usr/bin/env python3
"""W169.7: do the paths / symbols each OPEN non-HIGH gap names still exist? Read-only on the gap log; writes only triage.csv."""
import csv, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "03_DECISIONS/GOVERNANCE_GAP_LOG.md"
OUT = ROOT / "12_EXPLORATORY/gap_sweep/triage.csv"
MAX_ID, SKIP = 2166, {2166}
CODE = ["src/", "scripts/", "tests/"]


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def entries():
    for block in re.split(r"(?m)^### (?=GG-\d+)", LOG.read_text())[1:]:
        m = re.match(r"GG-(\d+) — (.*)", block)
        s = re.search(r"(?m)^\*\*Status:\*\* OPEN\b.*?\*\*Severity:\*\* *(.*)$", block)
        if m and s:
            yield int(m[1]), m[2].strip(), s[1].strip(), block


def main():
    tracked = git("ls-files").splitlines()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    w = csv.writer(OUT.open("w", newline=""))
    w.writerow(["id", "severity", "paths_missing", "symbols_missing", "present", "title"])
    for gid, title, sev, block in entries():
        if sev.startswith(("HIGH", "CRITICAL")) or gid > MAX_ID or gid in SKIP:
            continue
        paths, symbols = set(), set(re.findall(r"\bPM_[A-Z0-9_]{3,}\b", block))
        for t in re.findall(r"`([^`\n]{3,120})`", block):
            t = re.sub(r":[\d\-,~ ]+$", "", t.strip())
            if re.fullmatch(r"[\w./\-]+\.(py|md|toml|yml|yaml|sh|json|conf|env|csv)", t):
                paths.add(t)
            else:
                m = re.fullmatch(r"(?:\w+\.)*([A-Za-z_]\w{5,})(\(.*\))?", t)
                if m and ("_" in m[1] or re.search(r"[a-z][A-Z]", m[1])):
                    symbols.add(m[1])
        gone_p = [p for p in sorted(paths) if not any(f == p or f.endswith("/" + p) for f in tracked)]
        gone_s = [s for s in sorted(symbols) if not git("grep", "-l", "-w", "-F", s, "--", *CODE)]
        present = len(paths) + len(symbols) - len(gone_p) - len(gone_s)
        w.writerow([gid, sev, " ".join(gone_p), " ".join(gone_s), present, title])


if __name__ == "__main__":
    sys.exit(main())
