<!-- session-meta
task_id: W132.3
tier: STANDARD
timestamp: 2026-11-29T00:20:00Z
commit: see PR #615
one_line_summary: W132.3: PAM5 point-in-time archetypes ship to the box, classified/unclassified counted per run, frozen H-DEPTH-PAM-5 scorer built (synthetic tests only). Box rows: not yet read.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b) NBA (scorer exists, archetypes on the box once merged); P3 (look at judged n 1,100, end of 2026-27)
gap_delta: scorer 0 -> built, tested on synthetic rows; archetype records on box 0 -> 2,413 (after deploy)
pattern_sweep: n/a (no defect fixed); .gitignore *.jsonl swept: the only other tracked-by-exception data is tests/fixtures
surface_delta: 0 (no cron, no service, no new box task; one existing arm gained a run line)
-->
# Handoff W132.3: PAM5 end to end (not money, not "PAM built")
**Branch:** session/20261129T000221Z-w132-3-pam5 · PR #615 · Sonnet 5.5

## Shipped
- **Records:** `qualitative_data/pam_pit/nba/records.jsonl`, 3,109,123 bytes, 2,413 mass-tier records, sha256 `8d04467e...c128bb`. Narrow exception `.gitignore` `!qualitative_data/pam_pit/nba/*.jsonl`. Public-stat check: records hold our own model's archetype weights and a profile of box-score rates from the free sportsdataverse store; `notes` empty, no paid or licensed feed (FACTOR_TAXONOMY.md: nothing purchased). A 1 MB sibling (`qualitative_data/pam/nba/mass_tier_pit_2026.csv`) was already tracked.
- **Coverage limit (real):** snapshots are 2025-11-01 .. 2026-05-01 (2025-26 only). The last one has no end date, so every 2026-27 game reads the 2026-05-01 classification. Valid point in time (nothing later is read) but stale; rookies and new signings are unclassified until a builder run adds 2026-27 snapshots. No cron added (block rule); `scripts/pam_pit_archetype_build.py` has the 2026 snapshot dates hard-coded, so that is the next step.
- **Point in time:** `make_pit_lookup` in `nba_engine_props_archetype_forecaster.py` reads `PamStore.as_of(..., known_at=game_date)`. Test: a later snapshot is invisible before its date, an open-ended one stays in force, before any record = unclassified.
- **Counted unclassified:** per run the arm prints `PAM5 archetype: records_loaded= rows_classified= rows_unclassified= classified_share= lookups={classified, unclassified_no_name, unclassified_no_record}`. `rows_*` count evaluated forecasts, not ledger rows (a forecast the runner skips is still counted). `lookups` includes the opponent roster calls.
- **Scorer:** `scripts/pam5_score.py`, tests `tests/test_pam5_score.py` (synthetic rows only; 15 tests). sha256 checked at load, factor fallback cell -> archetype -> 1.0, D = LL(S) - LL(cross), 90% game-clustered bootstrap (2,000, seed 20261125), rule per PREREG s5, per-stat D + BH q 0.10, by-cell, rebounds alone, Brier, `n_games_needed` when UNDERPOWERED. **Refuses a verdict below 1,100 games.** Never run on 2026-27 rows.
- `cross_p_yes` on the archetype forecaster prices the challenger (S's draws and strike code, player mean x factor). Used only at judging.
- HYPOTHESIS_DOCTRINE row for H-DEPTH-PAM-5 updated in the same PR. PREREG untouched.

## Box result (step 4)
Not done at the time of writing: PR #615 not yet merged / box not yet pulled. No `nba_engine_props_shadow_readback` filed. PAM5 rows written and classified share: **not read**. Do not call the arm broken if no NBA game window has opened since deploy.

## NOT verified
- That the box has the file after its pull (read `deploy_truth_read` HEAD, then one `nba_engine_props_shadow_readback`, then look for the `PAM5 archetype:` line).
- `cross_p_yes` against the real engine: no unit test (needs the event store). First use will be the judging script. Check it returns S's own p_yes when factor = 1.0 before trusting it.
- CI on PR #615 code commit: guard pass, test pass (6m49s), no GG-2015 or index-guard reds needed naming. The handoff commit re-runs CI.
- Local suite: Python 3.9 here has no `tomllib`, so tests that import it cannot be collected locally; CI is the check.
- The scorer needs a judging script that joins ledger rows to outcomes (not built, not in this block).

directive_conflicts: none
## Strategic Decisions This Session
| Decision | Note |
|---|---|
| None | Implementation-only. |

## One thing pending
Read the box: after merge and deploy, one `nba_engine_props_shadow_readback`, report PAM5 rows and classified share; then add 2026-27 archetype snapshots.
