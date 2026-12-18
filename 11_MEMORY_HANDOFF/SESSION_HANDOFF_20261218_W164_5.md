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

# W164.5 handoff: execution backfill

## The answer the block asked for, and what is missing
**Calibration answer: NOT YET KNOWN.** The data (archive, tape, demo fills, shadow rows) is on the box and this session could not reach it. Everything is built and tested on fixtures; the two keys are the measurement.
Nothing in RESULT_W164_5.md is a measured number; its tables are the empty shape, and its modal outcome for the calibration is written before any row.

## Window actions (after merge, outside 16Z-04Z, one job alone)
1. `exec_backfill_calibrate_read` (MemoryMax 150M, ~13 min budget, counts and prices only). Paste its table into RESULT section 2: per arm x placement agreement, **over-fill share** (does the backfill over-fill resting orders?), price gap, and the per-family depth / book / tape coverage (the STRETCH).
2. `exec_backfill_net_read` (MemoryMax 300M). Paste the unsealed tables into RESULT section 3. It writes ONE file, `exp_output/sealed/exec_backfill_net_<UTC>.json` (0600, gitignored) and prints its path and **sha256, which the window records here: SEALED sha256 = (fill at run time)**. Open that file only at each test's look.
   Memory risk: MLB's corpus is ~60% of the shadow rows; the key streams sport by sport but its peak is unmeasured; if the box OOMs, raise MemoryMax or run MLB alone.

## Decisions I made that you may want to overrule
- **LEAF-MAP-FWD starts 2026-11-12T00:25Z, not 11-06** (`quant/leaf_map_forward.py` FREEZE; its PREREG calls earlier rows "fit or held-out data, never forward"). The queue's list said 11-06. Games 11-06 .. 11-12T00:25 are therefore open.
- **That rule seals every v1-routed decision from 11-12 on**, because the replay is v1's router and the test scores exactly those (leaf, arm) pairs. Open: everything before it, and unrouted decisions. If Earl wants post-11-12 open for a different arm table, that is a new replay, not a smaller seal.
- H-EXEC-4 (demo fills from 11-20) is not in the net key's population at all (shadow rows, no demo fills); the calibration key reads demo fills with no outcome field.
- Resting is structurally blind for spreads, totals, NHL and NFL props: the tape captures only PRINT_SERIES (NBA props, NBAGAME, NBATEAMTOTAL, NFLGAME) from 11-10. Widening it (disk) or a candle proxy is the open follow-up; not built.
- Props arm-order log not read by the calibration key (a gap, said in its output).
- N = 300 s for the archived book and depth sample (dense cadence); a 1-contract decision needs no depth (a quote proves one contract). Both parameters, justified in `backfill.py`.

## For Earl (plain)
PREREG draft `12_EXPLORATORY/exec_backfill/PREREG_DRAFT_EXEC_BACKFILL_POOLED_1.md`: a pooled execution test on backfilled costs, calibrated monthly against demo. Not frozen; yours to approve.

## Verification
22 new tests (fixtures: hand-built books and tapes, loaders on gz files, calibration counting, seal rules, sealed-file mode 0600 and hash, render never printing a sealed value). Smoke run of the net key end to end on a synthetic shadow dir with the real router. prepush_check was run once: its only failure was the EXPLORATORY fence on net_read.py, fixed by the wrapper; re-run before push.
