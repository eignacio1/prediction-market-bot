# W172.8 hygiene sweep (2026-12-22)

*PLUMBING. Scripts first, then reading; four read-only helpers, one writer. No pull from any site, no box read, no frozen test or scoring change, nothing
deleted or moved. "Box" claims below are repo claims only. Rows marked (helper) were reported by a helper and not re-run by the writer.*

## 1. Fixed in this PR

| What | Evidence | Why it matters / cost if left |
|---|---|---|
| 8 pre-registration files had no registry row | `hypothesis_registry_check.py`: 8 before, 0 after (126 files) | A test nobody lists can collect or come due unseen |
| EXP-NHLINPLAY-002 had been collecting since 12-05 with no registry, ledger or scoreboard entry | added to `HYPOTHESIS_DOCTRINE.md`, `forward_look_ledger.py`, `proof_scoreboard.py` | The one untracked live test. No look came due while untracked (helper) |
| EXP-NFLINPLAY-003 addendum unregistered: code ready, no rows | ledger now prints NO-RECORDER until `PM_NFL_INPLAY_ARITH_SOURCE=apisports` | NFL games pass with nothing logged |
| Stale statuses: H-INPLAY-NHL-1 ("awaits approval"), H-INPLAY-NFL-1 (blind since 12-04, GG-2037) | registry rows | A reader thinks a dead recorder is collecting |
| "Closes the FADE arm" wording in EXP-038 row, NFL tensions, a script comment | `HYPOTHESIS_DOCTRINE.md`, `TENSIONS/`, `distance_to_optimum.py` | DOCTRINE: a look closes the test only |
| Stale doctrine-stack files: each read, corrected, re-dated (ADR-0077 excluded) | `doctrine_freshness.py`: 4 ok / 10 RED before, 13 / 1 after | The block said 11; the script flagged 10 |
| Dead references: 24 archived handoff links (PLAN, TODO_NEXT); runbook, run-instruction and TODO_NEXT paths | targets checked to exist | History unfindable from the index |
| `LOOK_DAY.md` listed 13 looks as upcoming; all 13 are read | `LOOKS_READ.json` | A window could queue them again |
| Comments still citing the ~1,000 evals/game target | `risk.py`, `t4_execution_engine.py` (comments only) | Retired idea steering readers of the sizing code |
| New guard `tests/test_w172_8_hygiene_guards.py` | dead refs in live docs; new `assert ... or True` | Both classes found 3+ times |
| `tests/conftest.py` restores `BOT_*` env vars after every test | 20 tests in three `test_run_t1_*` / `test_run_t4_mlb_live.py` files failed only in a combined run, also on origin/main; bisected to `test_golden_replay.py` popping `BOT_C4_ACTIVE`; after fix 1154 passed, 16 skipped | A combined run reported C4 failures that were not real |

## 2. For the window, ranked by what it costs us

### Top tier (ten)

| # | What | Evidence | Why it matters / cost if left |
|---|---|---|---|
| 1 | Engines, PAM and depth factors mostly do not reach a bet (partly known: W171.3) | `Evidence.delta_splits` set only at `board_draws/challenger.py` (chain not installed, `SWITCH_ORDER_W171_3.md`); PAM / filter logging commented out in `deploy/demo_fill.env`; `edge_map.json` read only by the dashboard builder; most Muse groups have no consumer (helper) | DOCTRINE layer 2 is largely written, not running. We pay build cost and route on market state |
| 2 | Correlated exposure is not merged in row sizing | `decision_trees/row_sizing.py:29` `DRAWS_PROVIDER = None`, no setter | Moneyline and spread of one game size as independent. Zero cost at Kelly 0; a G6 blocker |
| 3 | Frozen text contradicts DOCTRINE on losing looks. DOCTRINE: no arm closes. ADR-0078 item 2: "`RULED_OUT`) closes the FADE arm only". Four `*_ADDENDUM_W111_1_ROUTING_*` (EXP036, 037 MLB, 037 NFL, 038): "The look closes the **FADE** arm" | code closes none (`market_type_registry.py:648` comment) | Next reader applies the addendum. Needs a superseding ADR and addendum |
| 4 | Horizon doctrine is only written. ADR-0068 is still `Status: PROPOSED` but treated as binding | same tree shape in every band; `leaf_map.json` 365 leaves: T1 61, T2 157, T3 147, T4 none | Depth is not matched to horizon; accept, amend or restate |
| 5 | Pot of gold barely routable | `leaf_map.json` arms: NO_BET 252, RIDE 43, FADE 27, MOMENTUM 23, MODEL_FADE 20, POT_OF_GOLD 0 | A north-star arm has a logged candidate only |
| 6 | Markout collector retired 12-08; nothing now accrues the ADR-0072 "judged forward" fill criterion (helper) | `RUNTIME_REGISTRY.toml:1168-1172` | EXECUTION pillar E3 stops being measured |
| 7 | NHL player props cannot be priced in season | `nhl_engine/board_draws_v1.py:191` `players={}`; `player_layer_v1.py` named by no runner | BREADTH B4 gap that looks built |
| 8 | Two switches have no reader: `PM_LEAF_MAP_NEXT`, `PM_SLATE_COVERAGE`; `SWITCH_ORDER_W171_3.md` lists the first as real | only `logging_switches.py`, `demo_fill.env`, `running_inventory.py` name them | Flipping it does nothing; both inflate "built OFF" |
| 9 | Four assertions that cannot fail hide real checks | `tests/test_nba_lineups.py:132-133` (away possessions never checked), `test_w161_2_anchor.py:66`, `test_w154_4_clv_family.py:284`, `test_execution_cost_surface.py:100` | A wrong possession count would pass CI into NBA lineup features. Fix the test, lower the guard baseline |
| 10 | The suite does not run on this Mac (helper): numpy / pyarrow mismatch, broken `.venv` | 13 collection errors under python3.11 | Prepush CLEAN may cover less than CI; CI-only failures land on the window |

### Lower tier

- ADR-0077 is RED (18 d); ADRs not edited here.
- DOCTRINE "Doctrine stack" table has its own "Last reviewed" column that disagrees with the files. Drop the column.
- DOCTRINE says the throughput target was removed from code comments "the same turn"; three were still there (now fixed).
- `REQUIREMENTS.md` cites TC-FR-01..09; none exists. `ROADMAP_MILESTONES.md` Phase6.md and `DATA_SNAPSHOTS_INDEX.md` `verify_snapshot_integrity.py` are also absent. Matters at G6.
- `/pregame`, `/retrain`, `/hygiene` are NBA-era: they load `models/prod_model*`, not in git. `/pregame` still checks `POLYMARKET_API_KEY`.
- Polymarket still in live docs: SYSTEM_CONTEXT, INTERFACES_CONTRACTS, VENUE_REGISTRY, BAND_ASSIGNMENT_FRAMEWORK, EXECUTION_BANDS.
- `GOVERNANCE_GAP_LOG_ARCHIVE.md` closed NBA travel as "built and applied"; `nba_engine/factors_applied.py` is imported only by tests and studies (live_v3 route not checked).
- `execution_bands_orchestrator.py` and `t4_live_runner.py` read as current; only tests import them.
- `doc_registry.py check` lists documents stale past 180 days (at least 7).
- `runtime_registry.py --help` raises `KeyError`.
- Gap burner text in the queue / commands cites an older OPEN count and `COMMON_RULES_W*.md`.
- H-INPLAY-NFL-1 is past its look date and short of n; the ledger shows it RED-PAST (already in the queue).
- 27 modules and scripts named by nothing (helper), including `run_exp004.py`, `run_exp019a/b/c*`, `train_nba_pregame.py`, one-off `t4xx_` / `gg` scripts, `gap_sweep_triage.py`. Retire in one pass or label as records.
- Dead-module counts did not reproduce the window's 20 / 101: matching rules give anywhere from 9 / 55 to 57 / 122 (helper). 32 of the unnamed modules are imported by studies.
- `prepush_check.py` rechecks only the failing test ids on origin/main, so an order-dependent failure is reported as new rather than PRE-EXISTING.

## 3. Looked at and clean

- `check_register_parity.py` CLEAN (101 docs); `runtime_registry.py check` 125 mirrored, 129 entries, 0 unreviewed.
- CLAUDE.md RIGHT NOW matches the code (171 cells; 88 open gaps).
- Generator checks pass (helper): rolling backlog, gap arm index, data sources, deploy restart policy, running inventory, NFL v3 meta, asset registry (3 orphan / stale assets noted).
- Box tasks, runtime registry and cron name no missing code path; no syntax errors or missing imports (helper).
- Stub scan: one hit, a comment (`quant/inplay_nhl.py:37`).
- "Beat the market" / "no edge": no live verdict use found; descriptive comments only.

## Not done or not verified

No box read (row counts, installs, model files). Full test suite and skip list not completed. No systematic sweep of prose counts beyond the rows above.
`gap_sweep_triage.py` not run. TODO_NEXT.md was not reviewed for content (its header says it is not the live list).
