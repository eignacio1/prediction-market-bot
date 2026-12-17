# Session handoff W160.4 (NHL engine -> GameDraws), 2026-12-16 ~03:45Z

<!-- session-meta
task_id: W160.4
tier: STANDARD
timestamp: 2026-12-16T03:45:00Z
commit: feaa7b6
one_line_summary: W160.4/4-A: NHL engine emits GameDraws + skater/goalie layer; two PREREG drafts; default OFF, no runner; PR 795.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH, BREADTH
gap_measure: D4, D6, B4
gap_delta: none measured (no box read; fixtures and 31 local tests only)
pattern_sweep: n/a (no defect fixed); grepped src/ tests/ for another draw type: none added, stand-in GameDraws pinned by test_contract_fields.
surface_delta: 0
-->

**Strategic Decisions This Session:** two PREREG drafts (H-ENGINE-NHL-1, H-FAST-NHL-1), not frozen, for Earl; tie-break goal not credited to any player; stand-in GameDraws until 160.1 lands. Logged in DECISION_LOG.

**Last reviewed:** 2026-12-16. PR #795 (draft, branch `session/20261216T032005Z-w160-4-nhl-board-draws`). This handoff rides that PR; it is on main when the PR merges.

vision_pillar: DEPTH D4 / D6 (NHL engine now emits the one draw type), BREADTH B4 (fast-lane list named, nothing logging yet)
gap_measure: none moved (no gap opened or closed); gap_delta: 0
surface_delta: 0 (pure function; no runner, switch, cron, registry entry, file written)
pattern_sweep: GameDraws is imported from `board_draws.contract` with a stand-in only until 160.1 lands; swept `src/ tests/` for another draw type: none added.

## Done
- `nhl_engine/board_draws_v1.py`: `emit_game_draws` (one game, one-row `game_features` frame) -> `GameDraws`; `price_draws`; `starter_from_snapshot` (rows after `as_of` counted and dropped); `fit_period_shares`. Same seed = same draws; game draws are byte-identical to `goals.simulate`.
- 19 tests (`tests/test_w160_4_nhl_board_draws.py`): periods + OT credit sum to final exactly, ties get exactly one credited goal (total = 2h+1), independent-Poisson known answer, PIT raises, playoff raises, snapshot excluded/absent/named flags, goalie GSAx moves the rate the right way.
- Fixtures vs EXP-036 at the same rates (both shown, no verdict): `12_EXPLORATORY/nhl_board_draws/fixture_compare.py`, table in the PREREG draft §5.
- `PREREG_DRAFT_NHL_BOARD_1.md` (H-ENGINE-NHL-1, H-FAST-NHL-1) and two HYPOTHESIS_DOCTRINE rows. Drafts for Earl, not frozen.

## Families the engine can price
Now, no measured input missing: ML / puck line / total (existing cells, challenger only), **KXNHLTEAMTOTAL** (493 events listed, no serving price), **KXNHLOT** (493, no serving price).
After period shares are measured: 1P/2P/3P total, spread, winner (KXNHL1PTOTAL, 2PTOTAL, 3PTOTAL, 1P, 2P, 1PSPREAD, 2PSPREAD, 3PSPREAD). Not priceable: first goal, saves, points (empty player layer). Zero markets listed: KXNHL3P, 1P/2P/3PBTTS, KXNHLOVERTIME, KXNHL2OT, KXNHLF10G.
**Fast-lane list, in order:** team total, overtime, periods. Counts are one public series listing + `/markets` paging on 12-15 (lower bounds where a page returned 1,000 / 500).

## 160.4-A (added after the first push): skater / goalie layer
- `nhl_engine/player_layer_v1.py` + `tests/test_w160_4a_nhl_player_layer.py` (12 tests): scorer + up to two assisters per regulation goal from PIT TOI / PP-unit / shooting% shrunk to the league; goalie start from the snapshot (confirmed 1, unconfirmed league prob, none named roster weights) and saves; team goals unchanged (tested); known-answer scorer shares, PP unit, assist split, shrinkage, saves mean.
- Player families listed (public API, counted once 12-15): KXNHLGOAL 30,953 markets, KXNHLPTS 23,033, KXNHLAST 17,665, KXNHLSAVE 977; KXNHLFIRSTGOAL 17,754 NOT priceable (no goal order). Lane order and blockers in the PREREG draft §7. No sd or date drafted (would be invented).
- Blocked: PIT per-player input table (not built), `LeagueRates` (not measured; required args, no defaults), ticker-to-player join, Kalshi rules for DNP / OT-shootout goals (not read). The tie-break goal is not credited to any player.
- Not verified: saves independent of goals given rates (no shared-factor correlation), no pulled goalie, no line-mate structure; memory ~25 MB/game is arithmetic, not measured.

## Memory per slate
~3 MB transient per game at n = 20,000, freed on return; a one-game-at-a-time runner peaks ~3 MB. Nothing runs on the box from this block.

## TO RUN (window, outside 16Z-04Z, one at a time)
- TO RUN: period goal counts by period for REG goals, seasons before 2026-27 only, from the NHL event store - to feed `fit_period_shares` (lane 3). Streams the goals table; not filed by me.

## Dependencies the window must resolve
1. 160.1's `board_draws/contract.py` and dual-p routing record (neither on main at 12-16 03:20Z; the stand-in's field list is pinned by `test_contract_fields`). When it lands: delete the stand-in, rerun the tests. `inputs_stamp` entries are `{source, timestamp}` dicts: confirm 160.1's contract accepts that shape.
2. A `NHL_TEAM_TOTAL` MarketType + shadow cell (registry, outside my files). Its comment (T-495, GG-217) says no live series; the listing shows one.

## Not verified
- Period shares are uniform and flagged `uniform_unmeasured`; period prices are a shape, not a measured price. The thinning has no score effects or empty-net intensity.
- Kalshi's rule for a tied period (NO / void / push) was not read; period-winner pricing depends on it.
- The snapshot's named starter moves no rate until a name -> GSAx table exists (not built); the draw says which with `rate_source`.
- The engine's real fitted `k` / `tie_odds` are not in the repo: fixtures use k = 40, tie 1.0. EXP-036's Platt calibration is not in the fixtures.
- The paired sd of router(engine p) minus router(serving p) is unmeasured; power uses NHL sd 0.244 x sqrt(q). Team-total sd 0.30 is a proxy; there is no history for the series.
- CI on the PR not yet read; tests run locally only (nhl engine, isolation, asset / runtime / hypothesis registries, label words).
- No forward row of any rule-3 test was read; only listed market counts.
