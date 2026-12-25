# Session Handoff — 2026-12-25T00:58Z

<!-- session-meta
task_id: W178.6
tier: STANDARD
timestamp: 2026-12-25T00:58:00Z
commit: eed2870
one_line_summary: W178.6 NFL Week 17/18 stakes states and snap share: rule passed (Week 18); built OFF, hook and Monday rerun needed
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b)
gap_delta: NFL late-season usage has a tested scaffold, not applied (12_EXPLORATORY/nfl_season_stakes/score.json)
pattern_sweep: exploratory writes not using safe_out: fixed in my 4 scripts; isolation test passes repo-wide (491). tomllib-dependent assert: fixed in the one failing test
surface_delta: 0 (one default-OFF switch, PM_NFL_SEASON_STAKES; no cron, service or workflow)
-->

## RESULT
Squared error of starters' snap share, last two weeks 2016-2025, held out by season: usual .0992, position only .0843, ours .0805 (3,008 rows, 319 games; `score.json`). Week 18: ours minus position-only -.0072 [-.0132, -.0017]. Week 17: -.0005, no gain. On mean absolute error the usual share is best (.196 vs .210).

**Week 17 props: none mispriced** (all starters 0.93+). **Week 18**, share if he plays, as of Dec 21: McCaffrey .79, Kittle .80, Purdy .81, D.J. Moore / Cook / Shakir / K. Coleman .80, Knox .82, Allen .83, Hubbard .85, B. Young .88, Gibbs .88; full list in `RESULT_W178_6.md`.

## METHODS
Shrunk cell rates by state and position (M2), states from results before kickoff (M12), few variants (M5). Checked: state leakage, contradictions with real playoff fields (0), position-only baseline, game-clustered intervals. The applied "if plays" number was checked after the score, so it is descriptive.

LIBRARY: M12 - squared error and absolute error rank usage forecasts differently; name which the price needs before scoring.

## TO RUN
No box keys. Each Monday: refresh store, `tables.py --results-before <Tue>`, commit. **Without the Dec 28 rerun the hook does nothing on Dec 31** (table older than 8 days).

## OPEN FOR THE WINDOW
- Apply the hook (not my files). `board_draws/box_sources.py`, after `roster, avail = nfl_availability(...)`:
  `from prediction_market_bot.nfl_engine.season_stakes_nfl import apply_weekly`
  `roster, season = apply_weekly(roster, as_of, key[2], key[1]); avail = {**avail, **season}`
- `board_draws/producers.py` `produce_nfl`, after `g = A.nfl_game_draws(...)`, before `_key_by_code`:
  `from prediction_market_bot.nfl_engine.season_stakes_nfl import scale_passing`
  `g = scale_passing(g)`
- Switch on, and who owns the Monday rerun.
- I added one row each to `running_inventory.py` and `HYPOTHESIS_DOCTRINE.md`, and fixed one assert in `test_prepush_selects_data_tests.py` (failed on Python 3.9).

## NOT VERIFIED
Nothing ran on the box; hook not run in place; no market price compared; IR players can count as "sat"; open-seed teams that rest are labelled ALIVE; Kalshi settlement of an active zero-snap player; prepush cut 101 related tests.
