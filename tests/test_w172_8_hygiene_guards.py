"""W172.8 guards for two error classes each found three or more times.

1. A live doc names a repo file that is not there (handoffs archived, files moved).
2. A test assertion ending in ``or True``, which cannot fail.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Docs a reader is expected to follow today. ACTIVE_QUEUE.md is left out on purpose: it names files a wave has not written yet.
LIVE_DOCS = (
    "CLAUDE.md", "00_ADMIN/README.md", "04_EXECUTION/PLAN.md", "04_EXECUTION/TODO_NEXT.md",
    "06_CODE_EXECUTION_REPRODUCIBILITY/RUN_INSTRUCTIONS.md",
    "02_ARCHITECTURE_DESIGN/*.md", "10_INFRA_OPERATIONS/RUNBOOKS/*.md",
)
REF = re.compile(
    r"(?<![\w./-])((?:11_MEMORY_HANDOFF|08_MODEL_RISK_GOVERNANCE|07_TEST_VALIDATION_EVIDENCE|"
    r"09_SECURITY_PRIVACY_COMPLIANCE|src|scripts)/[\w./-]+\.(?:md|py|sh))(?![\w])"
)
# Named in prose that says the file was removed, never created or never split out.
KNOWN_ABSENT = frozenset({
    "scripts/lib/nfl_capture_gap_check.py",  # TODO_NEXT: removed, replaced by capture_coverage_gap_check.py
    "src/prediction_market_bot/c5_execution/arb_opportunity_log.py",  # ARB_FRAMEWORK: arb is reference only (ADR-0002)
})
# The assertions that could not fail on 2026-12-22 (HYGIENE_W172_8.md). Lower a number when one is fixed; never raise one.
VACUOUS_BASELINE = {"tests/test_nba_lineups.py": 2, "tests/test_w161_2_anchor.py": 1, "tests/test_w154_4_clv_family.py": 1,
                    "tests/test_execution_cost_surface.py": 1}
VACUOUS = re.compile(r"\bor True$")


def test_live_docs_name_only_files_that_exist():
    dead = []
    for pattern in LIVE_DOCS:
        for doc in sorted(ROOT.glob(pattern)):
            for n, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
                for ref in REF.findall(line):
                    if ref not in KNOWN_ABSENT and not (ROOT / ref).exists():
                        dead.append(f"{doc.relative_to(ROOT)}:{n} {ref}")
    assert not dead, "dead file references:\n" + "\n".join(dead)


def test_no_new_assertion_that_cannot_fail():
    files = subprocess.run(["git", "ls-files", "tests/*.py"], cwd=ROOT, capture_output=True, text=True, check=True)
    found = {}
    for rel in files.stdout.split():
        if rel == "tests/test_w172_8_hygiene_guards.py":
            continue
        n = sum(1 for line in (ROOT / rel).read_text(encoding="utf-8").splitlines() if VACUOUS.match(line.split("#")[0].rstrip()))
        if n > VACUOUS_BASELINE.get(rel, 0):
            found[rel] = n
    assert not found, f"new 'or True' assertions: {found}"
