<!-- session-meta
task_id: W164.5
tier: STANDARD
timestamp: 2026-12-18T23:20:00Z
commit: see PR
one_line_summary: W164.5: execution backfill built and tested (taker exact, resting as a range); both box keys written, NOT run (no box access); sealed-population rule built from HYPOTHESIS_DOCTRINE and verified
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION (E1-E3 backfilled, labelled) / PROOF
gap_measure: E1-E3 evidence n: demo ~35 fills/week -> backfill every routed decision (numbers arrive when the keys run)
gap_delta: none yet (no key run)
pattern_sweep: path fragments the EXPLORATORY fence forbids (SHADOW, writes outside the folder): grep tests/test_exploratory_isolation.py FORBIDDEN_PATH_FRAGMENTS; the sealed write and the ledger-dir env moved to scripts/exec_backfill_net_read.py
surface_delta: 0 (two read-only allowlisted box keys; no cron, no service)
-->

# W164.5 handoff: execution backfill (PR #821)

**Calibration answer: NOT YET KNOWN.** Code and 22 fixture tests are done; the data is on the box and the two keys were not run. RESULT_W164_5.md holds no measured number.

**Strategic decisions:** LEAF-MAP-FWD starts 2026-11-12T00:25Z, not 11-06 (verified in code); the v1 replay therefore seals all routed decisions from then (DECISION_LOG 12-18).

**Window, after merge, outside 16Z-04Z, one job alone:**
1. `exec_backfill_calibrate_read`: paste its table into RESULT section 2 (watch: over-fill share on resting orders; coverage block = the depth stretch).
2. `exec_backfill_net_read`: paste unsealed tables into section 3; record the printed SEALED sha256 here: ____. Open the sealed file only at each test's look. MLB memory peak unmeasured.

**Known gaps:** no tape for spreads, totals, NHL, NFL props (resting = unknown_tape); props arm-order log not read; PREREG draft for Earl unfrozen.

**One thing pending:** run the two keys. **Resume:** `git checkout session/20261218T230110Z-w164-5-exec-backfill`, read RESULT_W164_5.md.
