# W141.7 PARKED (2026-12-04) — NBA box scores from API-NBA

State: code built, tested, pushed, PR #685 open. NOTHING deployed, NOTHING touched on the box, key NOT installed, PM_NBA_BOX_SOURCE still `espn` (default).

Done: `c1_signal_ingestion/nba_apisports.py` (budget soft 60 / hard 90, append-only, source + retrieved_utc, explicit game/player id maps), hooks in `run_nba_engine_props_shadow.refresh` and `nba_player_box_backfill.py` behind the switch, `scripts/nba_apisports_equality_proof.py`, `scripts/apisports_key_install.py` (hidden prompt), `tests/test_nba_apisports.py` (17 mocked tests; related subset 734 passed; tests/test_silent_arms_coverage.py not run locally, Python 3.9 has no tomllib).

Terms: NOT read. api-sports.io and api-football.com return 403 to automated readers (fetch tool and plain curl), Chrome extension was not connected. Operator 12-04: terms not wanted; D5 stands on his 12-03 decision and the signup acceptance. No clause cited.

Not verified: API-NBA field names (from memory of the v2 docs), box reachability of v2.nba.api-sports.io, free plan serving 2026-27.

Resume: (1) CI green on #685 -> merge -> deploy; (2) operator runs `! python3 scripts/apisports_key_install.py` (hidden prompt; prints plan + calls used only); (3) run `scripts/nba_apisports_equality_proof.py` on the box (>=10 games, report by field); (4) if EQUAL, backfill the 13 missed games with PM_NBA_BOX_SOURCE=apisports for one run, then deploy_truth_read; (5) window flips the switch.
Window line: API-Sports american-football / hockey / baseball (100/day each) are candidates for GG-2037 (NFL scoreboard) and GG-2039 (MLB).
