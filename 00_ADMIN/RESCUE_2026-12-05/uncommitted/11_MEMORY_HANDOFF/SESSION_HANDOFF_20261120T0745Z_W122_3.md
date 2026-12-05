# Handoff W122.3 - NFL layer 1 (stopped at Part A.1; premise does not hold)

Rules read: origin/main COMMON_RULES_W122.md ("# Wave 122 common rules"). Date 2026-11-20. No code written, nothing pushed.

## Part A.1 - the 17 NFL cells without a model p (from coverage.cell_rows, 29 NFL cells)
- 12 priced: NFL_MONEYLINE / SPREAD / GAME_TOTAL / TEAM_TOTAL x T1, T2, T3 (pre-game, nfl_model.p_yes_for; board_v2 already
  gives team totals from the same joint draws: Board.p_team_ge).
- 8 unpriced: the four families x T4 (IN_PLAY aggregate) and x T5 (LATE_GAME). Cause: in-play bands; the engine is a pre-game
  library + tilt (board_v2.py) with no score / clock / possession input.
- 8 unpriced: the four families x T4NFL-ARITH and T4NFL-FLOW. Cause: same, plus both bands are BLOCKED (requires_realtime).
- 1 unpriced: NFL_PLAYER_PASS_YDS T1. Cause: player prop on its own frozen model (models/passyds_strike_v1.json, passyds_model.py),
  not a board-engine family; registry says NOT_IMPLEMENTED until the first valid shadow row.
- So none of the 17 is "family not priced" by the board engine: 16 need live game state, 1 needs the passyds writer.

## Why stopped
1. Part A.2 ("each band at its own horizon") cannot be met from the existing simulation: T4 / T5 / ARITH / FLOW need a
   conditional-on-state price (score, time left, possession). c1_signal_ingestion has no NFL live feed (only ds02_nba_live for NBA).
2. Part C needs the 11-22 / 23 slate, which does not exist yet; COMMON RULES forbid waiting on future data.
3. Moving any of these from NOT_IMPLEMENTED to shadow is a registry change (kelly stays 0.0).

## Decision for the window
(a) Build an NFL live-state feed + remaining-game conditional pricer as its own block (new component; surface grows only on
green), or (b) re-scope 122.3 to NFL_PLAYER_PASS_YDS T1 (layer 1 12 -> 13) which can be done pre-game from the frozen model.

MEASURE MOVED: none. NFL layer-1 cells 12 -> 12; D6 NFL 0 -> 0.
directive_conflicts: none checked (OPERATOR_DIRECTIVES.md not read; no code touched).
surface_delta: 0
