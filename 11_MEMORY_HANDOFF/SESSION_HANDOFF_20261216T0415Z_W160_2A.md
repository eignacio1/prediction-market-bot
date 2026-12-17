# SESSION HANDOFF — W160.2-A (NBA end-state means + every NBA family from one GameDraws) — 2026-12-16

vision_pillar: DEPTH D4 (NBA whole board from one engine, end-state means v4_pam) and D6 input; BREADTH B4 unchanged (no runner; 160.1's). 
gap_measure: GG-2083 opened (engine_v2.simulate tie leak). gap_delta: +1 open. surface_delta: 0 (library module + exploratory script; nothing runs, no cron/service). 
pattern_sweep: `grep -rn "simulate(" src scripts` for the tie-leak consumers was NOT run to completion (GG-2083 asks the window to count them).

## Built (all new files; nothing existing edited except the shared append-only logs)
- `src/prediction_market_bot/nba_engine/board_draws_nba.py`: `MeansModel`, `MeansInput`, `GameInputs`, `build_game_draws`, `BoardDrawsCache`, `coverage`. Emits 160.1's `board_draws.contract.GameDraws` via its `adapters.from_nba` (no parallel type). `tests/test_w160_2a_nba_board_draws.py` (12 tests).
- `12_EXPLORATORY/nba_board_draws/`: `calibrate_w160_2a.py`, `result_w160_2a.json`, `RESULT_W160_2A.md`, `PREREG_DRAFT_NBA_BOARD_1.md` (DRAFT for Earl).
- Shared logs: GG-2083, HYPOTHESIS_DOCTRINE row H-BOARD-NBA-1.
- **Dependency:** this PR imports `board_draws/` (contract, legs, price, adapters), which is 160.1's and was NOT on main when I pushed. I copied it uncommitted to develop and did not commit it. The PR cannot go green before 160.1 merges; rebase then.

## 1 Means: v4_pam, fallback v4 per game
`team_means`: v4_pam when both teams have a PAM mix; otherwise v4 for THAT game, `inputs_stamp["means"] = "v4 (fallback, pam_missing: rotation_unavailable:<team> | classified_below_min:<team>)"`. If the v4 matchup inputs are missing it raises `MissingInput` (no third engine, no guess). v3's availability layer is NOT in v4_pam (W151.5: its factor parquet is not rebuildable), so there is no injury-report shift: roster = expected rotation, not tonight's lineup. On the 428 admissible games: 428 v4_pam, 0 fallback (PAM records exist from 2025-11-01; games before that would fall back).
Missing input for past-game v4_pam: none for 2025-26 from 2026-02-11. Not run for earlier games (the PAM shifts are fitted from 508 games Dec-Feb).
Memory (B-141): per slate the draws cost 0.70 MB/game (4,000 draws, int16 players): 12 games 8.4 MB held / 12.4 MB peak; 20,000 draws ~5x. Box-shaped inputs the per-game path reads (current + previous season): team-game table 2.1 MB, rotation store 1.0 MB, PAM records 3.1 MB file (pickle/file sizes, a lower bound). The OFFLINE replay peaked at 1.35 GB RSS (full-history frame + 428 cached games): that is this script, not the box path. A box-shaped RSS was NOT measured; v4's `training_frame` is not needed per game (frozen params), and `profile_asof` per team is.

## 2 Families from the same draws
Priced (tested against the draw set by `coverage()`): moneyline, spread, game total, team total; player points, rebounds, assists, threes; pra, pr, pa, ra (derived from the same draws); same-game combos via `board_draws.price.price_joint`. Unpriced, with the missing stat: steals, blocks, stocks (steals + blocks), free throws made (`player_not_in_draws`: `joint.py` has 4 stats); 1H / quarter spreads and totals (`period_not_in_draws`: engine_v2 has no within-game period split). Not priced by design (legs.py UNMODELLED): double / triple double, first basket, special markets.

## 3 Calibration (admissible rows only; report only)
`12_EXPLORATORY/nba_board_draws/RESULT_W160_2A.md` has the table (n, Brier, log loss, per family). Short: ML +0.016, spread +0.024, team total +0.008 Brier worse than EXP-038 (intervals exclude 0); total, rebounds, assists, threes indistinguishable from serving; points has no serving replay. ML draws 0.1941 vs EXP-038 0.1778 vs market 0.1529 (397). Same-player pts x 3pm corr: realised 0.539, draws 0.627. No verdict, no net per arm.
Admissibility: games 2026-02-11 .. 2026-04-12 (< 2026-11-06T01:03Z). I did not sweep every forward test for NBA start dates (GG-2079 says no such sweep exists), so the floor is the earliest I know, not proven.
Serving replay caveat: EXP-038 is the frozen artifact; EXP-047 is its pricing code on MY roster rule (production EXP-047 reads the box's current-season store; my first replay fed it three seasons of history and put traded / injured players in the rotation: 71% of top-3 slots were DNP; fixed, rerun).

## 4 Tests
Point in time: no stamp after as_of; as_of must be before tip; equal allowed (`test_point_in_time_nothing_stamped_after_the_row`). Same-player covariance (W110.4): board points x threes corr > 0.45 and > the old `props.py` layer + 0.3; lift > 1.3 on points x threes. Also: means == `VP.means`; fallback names the missing input; draws vs closed form <= 0.012; ties broken (ML sides sum to 1); player layer == `joint.simulate_team`; cache; coverage; slate memory.

## Found
- GG-2083: `engine_v2.simulate` leaves 1.5% of draws tied (400k draws, symmetric game): home ML 0.4990, away 0.4861. Board breaks ties itself.
- My first W160.2 draft (commit 973891e on `w120-2-candidate-arms`, local only, never pushed) built a parallel `BoardGameDraws` on v3 because my checkout was 1,649 commits behind main and lacked `engine_v4*` and COMMON_RULES_W160. Superseded by this block; do not merge it.

## TO RUN
(none: nothing here needs the box.)

## not verified
- Any run with a live roster feed / real minutes / the usage tilt; `inputs_stamp` PAM timestamp is DAY resolution (`recorded_at <= ET date`), so a record written later the same day could be read.
- Points serving price; combos vs any market (none open); steals / blocks / FT / periods.
- Box RSS of the per-game path; the effect of GG-2083 on other consumers.
- That 160.1's contract stays as copied (commit 04c825d): if it changes, `from_nba` usage here changes.
- Full test suite / CI (ran the NBA test files and the new tests only).
