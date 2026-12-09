<!-- session-meta
task_id: W154.4
tier: STANDARD
timestamp: 2026-12-09T17:00:00Z
commit: PR #775 (draft; see below)
one_line_summary: W154.4: drafted H-POOLED-1 (MODEL_FADE pooled across NFL spread / NBA spread / NHL puck line; 587 games for +0.03, decision 2027-01-22), a power table, and a family x arm CLV reader on pre-11-12 rows (built, not run); closing_line_read pinned byte-identical.
gg_touched: GG-2075 (opened)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF (P3)
gap_measure: P3 (next look and its pre-registered modal outcome): a pooled test with a stated effect and date now exists as a draft; open GG count +1
gap_delta: +1 GG (GG-2075); P3 not moved until Earl approves the draft
pattern_sweep: grep scripts/ src/ for is_forward callers (closing_line_read, earned_leaf_read, leaf_map_forward_read keep forward rows by design; only clv_family_read inverts it, via the new cl.is_pre_freeze). The "pool by family x arm, never per leaf" rule is in the reader only.
surface_delta: 0 live components (one allowlisted read-only box task clv_family_read, NOT filed; no cron, service or switch; built OFF in the sense that nothing runs it)
-->
# Handoff W154.4 (PROOF, P3), 2026-12-09

**State:** PR #775 (draft). The PREREG is a **DRAFT for Earl, not frozen**; no forward row was read or logged. The CLV reader is **built, not run**.

## Chosen mechanism and its power table
**H-POOLED-1: MODEL_FADE pooled across leaves on the handicap-line families** (NFL spread, NBA spread, NHL puck line). Powered for +0.03 net per contract after costs, one-sided 0.05, 80%, 5 looks, Lan-DeMets OBF-type spending. sd 0.287 per game (three committed held-out tables); 111.5 pooled games a week (box read 12-05).

| look | games | expected date | boundary z | smallest net seen at 80% |
|---|---|---|---|---|
| 1 | 118 | 12-22 | 4.23 | 0.135 |
| 2 | 235 | 12-29 | 2.89 | 0.070 |
| 3 | 353 | 01-06 | 2.29 | 0.048 |
| 4 | 470 | 01-13 | 1.96 | 0.037 |
| 5 | 587 | **2027-01-22** | 1.74 | 0.030 |

Detectable at the ~1,741 games the three seasons reach: +0.017. P(cross by the decision date) at a true net of 0 / +0.01 / +0.023 / +0.03: 5% / 20% / 61% / 80%.
**Why not the others:** B (RIDE after a down-move) has an unmeasured sd (0.15 to 0.37, so a decision anywhere from 12-25 to 02-19) and no backward support (fit table: -0.010 vs flat -0.004); C (no bet on a ticker's first row) is a wide opening spread, a cost, not a route; the v1 map's routed arms pooled by sport already live in LEAF-MAP-FWD. **Counts against A:** its three families were picked from W110.5 held-out leads (a selection), and NHL puck line (+0.088) carries the backward +0.023; at +0.01 the test crosses 20% of the time. Modal outcome stated in the draft: no crossing (about 6 in 10; the prior over the true net is my judgement).
Files: `12_EXPLORATORY/pooled_forward_1/` (`PREREG_DRAFT_POOLED_1.md`, `POWER_TABLE.md`, `power_table.json`, `power_table.py`). Row added to HYPOTHESIS_DOCTRINE (H-POOLED-1).

## The draft's decision date
**2027-01-22** (look 5), latest 2027-04-12; UNDECIDED printed with its power if 587 games are not reached. The dates assume F = 2026-12-14; every day Earl's approval slips moves them by a day. The all-star breaks make the later dates optimistic by about a week.

## CLV reader: coverage on fixtures
`scripts/clv_family_read.py`: every family x arm (RIDE, FADE, MODEL_FADE, MOMENTUM, POT_OF_GOLD, MOMENTUM_OPEN), pooled per family, rows with `start_time_utc` before 2026-11-12T00:25Z only (inverse of `is_forward`, via `cl.is_pre_freeze`; forward and unparseable rows counted and never scored), each row labelled in_sample / held_out to the v1 map's 70/30 split (recomputed from the corpus's game starts, with the map's 375 / 161 printed beside it and a `reconciles_with_leaf_map` flag). Coverage first, below 50% no CLV; below 10 games no mean; every mean has games, sd, and the smallest |CLV| it can detect at 80% power; the H-MEAS-1 licence per family is read from `meas_close/results.json` (none of the three families is licensed; MLB F3 only, out of season).
Fixture results (16 tests, `tests/test_w154_4_clv_family.py`): a 45-game NFL spread world scores 100% coverage in both labels (RIDE +0.07, FADE -0.09 on the planted close); a forward NFL row and an NBA row are counted and dropped; NBA scores only when `--sports` names it; a 112k-row ledger stays inside the 60 MB bound (asserted on macOS `ru_maxrss`, baseline ~23 MB). The streaming store equals `retro_route.dedupe` + `add_moves` (pinned; it caught a bug of mine), arm sides equal `arm_nets` / `extra_nets` nets for all six arms, and the bootstrap equals `rr.boot_ci`.
**closing_line_read is byte-identical:** untouched; its output on a deterministic fixture equals a golden captured from the unmodified code (`tests/fixtures/closing_line_read_golden_w154_4.json`, `as_of_utc` and RSS excluded).

## Pushback / Surface / Dependencies
- **Pushback:** rule 3 and this block disagree (GG-2075): every NBA / NHL row is 2026-27, so "every family, rows before 11-12" breaks rule 3 for those two sports. I defaulted to the safe reading: NFL and MLB scored, NBA / NHL game start times read only to set the 70/30 split. The window needs to rule before NBA / NHL are added (`--sports NFL,MLB,NBA,NHL`).
- **Surface:** one allowlisted read-only box task line (`clv_family_read`, systemd-run MemoryMax 120M), not filed. Nothing else.
- **Dependencies:** Earl's approval by name (and F, and +0.03 vs +0.02) freezes the draft; the forward scorer for the looks is not built (a later block, default-OFF).

## TO RUN (window, outside 16Z-04Z)
- `TO RUN: clv_family_read` - archive closing-line value per family x arm for NFL and MLB, pre-11-12 rows. It streams the settled ledgers once and every price-archive day from the first row day to the last kickoff day; not light, one at a time. Read `split.reconciles_with_leaf_map` first: if false, the in-sample / held-out labels are not the v1 map's and must not be quoted as such.

## Not verified
- The reader has not run on the box: no ledger or archive is on this machine. Real coverage, the archive's cadence effect on the close, and whether `split.reconciles_with_leaf_map` is true (W110.5's inventory sums to 535 games, its map says 375 + 161 = 536) are unknown.
- Peak RSS is asserted on macOS; the box's Linux VmHWM was not measured. The box task adds `MemoryMax=120M` as a backstop.
- The sds come from 90% bootstrap intervals (se x sqrt(games)), an approximation to the per-game sd; games per week are the 12-05 constants; the all-star break and playoffs are not modelled; boundaries are Monte Carlo (+-0.01).
- Whether every shadow row of the three families carries `p_yes` (1,578 of 2,091 NFL spread rows carry a MODEL_FADE position in the W110.5 table; NBA / NHL not checked row by row).
- Whether any rule-3 forward test's rows start before 11-12 in NBA / NHL (the question GG-2075 hands the window).
- CI on PR #775 had not finished when this was written; the PR is a draft and was not merged by this handoff.

## Update at close (16:35Z)
CI on PR #775 failed once (two repo guards: power_table.py wrote outside the exploratory write fence; two small json.load calls lacked the ledger-read annotation). Fixed in 3966b9b, re-run pending at this write. **PR #775 is still an open draft, not merged.** Next: when `test` is green, mark ready and merge, then `scripts/close_session_claim.sh`. Stray-branch sweep: this session's branch `w154-4-pooled-prereg` is the only one of mine.
