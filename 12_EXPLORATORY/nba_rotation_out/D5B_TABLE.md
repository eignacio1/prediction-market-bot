# W143.4 — D5(b) NBA table before / after, switch-path proof, what was NOT verified

**Measure:** DEPTH D5(b) NBA, personnel / availability. **Seat count did NOT move** (`scripts/distance_to_optimum.py`, run before and after: NBA 2 aggregated / 3 interpreted / 11 applied of 17, identical). Seat "applied" = engine feature; DOCTRINE "applied" = tested split. I did not edit `SEATS/nba.toml`.

| Class | Seat stage | As a tree split, before | As a tree split, after |
|---|---|---|---|
| Personnel / availability (who is out, rotation vs last 10) | B5 / B6 interpreted, B7 / B10 applied | S3 logged only, closed 11-18 (thin); usage waited on box scores (GG-2036) | **S7 `rotation_out@side` / `@total` pre-registered (EXP-NBADEPTH-003), logged in `depth_leaves`, kept:false, 0 scored rows; known leaves only once `PM_PAM_SPLITS` / `PM_ARCHIVE_SPLITS` is on** |
| Rest / b2b / density | B2 applied | S6 pre-registered 12-04 | unchanged |
| Matchup, refs, home/road | as before | S1/S2/S4 splits; S5 closed | unchanged |

## Switch path (PM_NBA_BOX_SOURCE) — proof
`tests/test_w143_4_nba_rotation_out.py`: `test_switch_path_off_unchanged_on_appends` runs the real `nba_player_box_backfill.main()` with ESPN and API-NBA both stubbed and an env file in place: line commented -> only ESPN called; line uncommented -> only `AP.run_sync` called (no ESPN). `test_box_source_is_a_logging_key_and_is_loaded_only_when_uncommented`: commented = espn, on = apisports, explicit environment wins, no `ARM_*` key enters. The props runner already called the loader before `refresh()`; its comment now says four keys. Shipped `deploy/demo_fill.env` carries `#PM_NBA_BOX_SOURCE=apisports` commented (OFF).
Window: flip it only with `scripts/nba_apisports_equality_proof.py` EQUAL (or a DECISION_LOG line accepting the off-by-one W141.7 found: 4 of 1,000 values), after checking the Look 2 population.

## NOT verified
- Nothing ran on the box. No live row carries a known S7 leaf: both split switches are OFF, so every S7 value is `unknown` until the window flips them (that also needs the memory gate from W142.2).
- The injury cache path `data/raw/nba_injury` is read by name from the code; I did not check it is populated on the box or that the routing process can read it.
- Leaf shares and the known share of real boards: not measured (no store / cache on this machine). Name-match misses (a spelling mismatch hides an Out player) are not measured.
- The real vendored schedule's game lookup was not re-exercised for S7 (tests patch `_schedule_index`); S6 tests cover it.
- Tests: 590 passed over the 48 files that reference the supply / depth / switches / registry plus the new file (python 3.9; `test_silent_arms_coverage.py` fails at collection on `tomllib`, pre-existing, skipped). Not the full suite; no CI run yet.
- I did not run `distance_to_optimum.py` after merge on the box; the before/after is local code.
