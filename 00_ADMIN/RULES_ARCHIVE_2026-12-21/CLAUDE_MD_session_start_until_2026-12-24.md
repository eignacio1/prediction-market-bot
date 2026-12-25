# CLAUDE.md § Session-start protocol, verbatim until 2026-12-24 (replaced by the role-based version)

## Session-start protocol (mandatory, every session)

The session hook prints a cached **governance scan** on every prompt (`.claude/hooks/governance_scan.sh`; live:
`bash .claude/hooks/governance_scan_full.sh`). It runs Steps 1–3, the health signals and Q1 / Q7 for you. Read it; do not assert clean
without its output in front of you.

**Step 0 — Isolate and claim (GG-082, GG-101).** Launch in your own worktree by default (`scripts/new_session_worktree.sh "<slug>"`), run
`bash .claude/hooks/session_guard.sh --session-start` (refuses a checkout >200 commits behind origin/main, GG-2054), then claim atomically: `scripts/claim_session.sh "<focus + PURPOSE: measure it moves>" "<ids or
TBD>"` (`/session-start` wires this). Check the last 24h of `04_EXECUTION/SESSION_CLAIMS.md` for other live sessions. In a shared tree:
path-scoped commits only — **never** `git add -A`, `commit -a`, unscoped `stash`, `reset --hard`, `checkout -- <foreign>`, `clean -fd`.
Re-read any shared nav file fresh before writing to it (Hard Rule 10).

**Step 1 — Documentation debt.** Scan line `Decisions logged: false` (02_ARCHITECTURE_DESIGN, 08_MODEL_RISK_GOVERNANCE, 01_SPEC).

**Step 2 — Stub scan (paste it).** The scan's STUB SCAN block (`# stub|# placeholder|# TBD|# todo` in `src/`). "No known stubs" is not an
answer; the output is. GG-001 (`# 10 concurrent open (stub)`) survived four gate clearances because this scan did not exist.

**Step 3 — Open governance gaps.** `grep -nE "^\*\*Status:\*\* OPEN\b" 03_DECISIONS/GOVERNANCE_GAP_LOG.md` (anchored — GG-144); headers
must equal status lines; ids must be unique (`scripts/lib/gg_id_uniqueness_check.py`, GG-199). Every OPEN entry is addressed or deferred
with a task before implementation work. Never cite an OPEN count from a document — only the live output.

**Step 4 — Is it running?** Read the scan's DEPLOY TRUTH, RUNTIME / SURFACE BUDGET, SILENT ARMS (a silent arm while its sport had games is
a Q6 concern) and CLAUDE.md RIGHT NOW blocks. In MLB season also run `04_EXECUTION/HEALTH_PROBES.md`. A service reporting `active` proves
nothing about whether it writes rows (GG-163, GG-118).

**Are we compromised? — find something wrong.** If you surface zero concerns you have failed the check.
- **Q1 Hard limits:** `risk.py` `_HARD_LIMITS` (`max_single_event_exposure_usd` 500, `max_drawdown_pct` 0.20 permanent kill switch,
  `max_portfolio_deployment_pct`), `MAX_DAILY_LOSS_PCT` 0.15, and `execution_bands.py` `kelly_fraction`. Were they calibrated to the system
  in the Right-now block? Never cite a bankroll figure from a document. All hard limits need a formal ADR revision at G6 (open since
  2026-05-29). Any positive Kelly needs the ADR-0048 ruin check (`scripts/mc_empirical_bootstrap.py`). Every cap on a DEMO or shadow path
  must cite its own derivation, never a real-money constant (GG-1935: a $150 "daily breaker" borrowed from `MAX_DAILY_LOSS_PCT` and a $50
  day cap starved the arm-order test of ~8,000 orders), and every skip reason is a reported number, not a log line.
- **Q2 Stubs:** assess any live hit fresh. Watch `venue_adapter.py`'s hard-coded Polymarket `"tag": "nba"` (KI-019) if venues ever change.
- **Q3 Architecture:** for each limit, what is the assumption and does today's system still satisfy it? Verify, don't assume.
- **Q4 Interfaces:** `grep -rn "def evaluate_forecast\|def open_position\|def exit_position\|def submit_order" src/` — has a risk-gate or
  execution entrypoint changed under limits calibrated to the old one?
- **Q5 Traceability:** every threshold traces to a DECISION_LOG derivation; "confirmed at G4" is not one.
- **Q6 What are you actually worried about** that isn't in any document? Sixty seconds with Earl — what do you tell him?
- **Q7 Field integrity:** the scan's LEDGER FIELD INTEGRITY block (`scripts/assert_ledger_invariants.py`, alarm-only). Violations
  concentrated in the current epoch are a live regression (GG-166 corrupted ~44% of a cohort's outcomes before a second data path caught it).

Any unresolved concern is registered in `GOVERNANCE_GAP_LOG.md` before proceeding. Then: `scripts/session_delta.sh "$(cat
04_EXECUTION/.last_session_checkpoint)"` for what changed since the last checkpoint, and do what was asked.

**Incident rule (GG-072):** a patched shared contract is not RESOLVED until every consumer is enumerated (`grep -rn <Contract> src/`) and
re-verified against that day's logs — skipping it once lost a betting day irrecoverably.

---

