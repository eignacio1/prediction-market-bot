# W164.2 — player-rung anchoring in the board's pricing core (REPORT ONLY on the replay; the code is challenger-only, default OFF)

Code: `src/prediction_market_bot/board_draws/anchor.py` (`anchor(..., player_rungs=False)`), `challenger.py` (`anchor_fn_from`), `tests/test_w164_2_player_rungs.py`.
Replay: `replay_nfl.py` → `result_w164_2_replay.json`. Population = W163.2's held-out set (2025 weeks 15–17, 30 games, 10,000 draws), pre-floor only; no outcome read.

## Interface
`anchor(g, quotes, *, decision_ts, ess_floor, max_age_s, player_rungs=False)`. False = today's output, byte for byte (the 161.2 anchor and board-producer suites pass untouched; a test pins weights, status, anchored_on and residuals equal with and without a player quote in the list).
True adds one smooth statistic per quoted player stat to the SAME dual: the player's stat through a normal CDF at `line − ½` of the ladder's **main rung** (tightest two-sided band; ties by depth, then mid nearest ½, then ticker). The constraint is on the true leg with the same fixed-point correction. Bandwidth `PLAYER_BW` = 0.05: player stats are integers, so the surrogate equals the step `1[stat ≥ line]` to ~1e-20 — which is why the solution for one quoted rung is exactly the two-bucket rescale W163.2 scored. Unquoted players, and players the draws do not carry, are untouched. A rung with no draws on one side is skipped (`residuals["skip_player:<ticker>"]`), never `infeasible`. Status, ESS floor, fallback and residuals as before. `price.py` needed no change: `price_joint` / `price_combo` already take the weights and read player legs through `leg_array`.
`challenger.anchor_fn_from(quotes_for, *, player_rungs=None, ...)` builds the `anchor_fn` `run` takes; `player_rungs=None` reads `PM_BOARD_PLAYER_RUNGS` (default OFF). Ledger v2 fields unchanged (`anchor_on` lists the player rungs). One weight vector prices every row of a game, so game lines, prop ladders and parlay legs agree.

## 1. Replay: does the core equal what 163.2 measured? Yes.
One quoted rung per ladder (bid = ask = the clipped mid of 163.2's own main rung — the mid-nearest-½ pick, not the core's tightest-band pick), then `price_leg` at every other rung, against `ppl.engine_rung_p` on the same draws:
| stat | rungs | max \|Δp\| | mean \|Δp\| | rungs > 1e-6 |
|---|---|---|---|---|
| RECYDS | 1,178 | 9.1e-9 | 2.3e-10 | 0 |
| REC | 821 | 7.7e-9 | 2.1e-10 | 0 |
| RSHYDS | 486 | 1.0e-8 | 2.5e-10 | 0 |
| PASSYDS | 371 | 6.4e-9 | 9.6e-11 | 0 |
623 of 623 ladders solved `ok`; 163.2 returned no `None`. Agreement is to 1e-8 (the dual's tolerance), inside the block's 1e-6.
Same ladders with the quote's REAL bid / ask band instead of a point: the tilt stops at the band's inner edge, so it differs from `engine_rung` by design (mean |Δp| .030 RECYDS, .033 REC; max .32 / .36). That is the production behaviour; 163.2's score is of the point version.

## 2. What the player tilt costs (ESS share = ESS / 10,000)
| case | p5 | p25 | median | p75 |
|---|---|---|---|---|
| one ladder, point band (the replay) | .43 | .77 | .91 | .98 |
| one ladder, real band | .66 | .87 | .96 | 1.00 |
| ALL of a game's quoted ladders in one solve, real bands (14–25 ladders), the games that stay ok (17 of 30) | .12 | .15 | .22 | .26 |
Joint solve at the default floor (10% = 1,000 draws): **13 of 30 games fall back to the raw engine** (`fallback_raw`); their attempted ESS share was .04–.12, median across all 30 = .12. Every game stayed feasible; the cost is entirely ESS.
**Read:** one player is nearly free; a whole board of players on 10,000 draws is not. At the 10% floor the joint anchor is unusable on 43% of NFL games, and a fallback also drops the game lines' anchor for that game. Not tested here: more draws (20,000+), a lower floor, or dropping the lowest-information ladders until ESS clears. That choice is the next block's, not made here.

## Not verified / limits
- Replay is NFL, 30 games, one season's weeks 15–17, neutral weather / matchup (163.2's engine). The match proves the core equals the measured column; it does not re-score it.
- The core's main-rung pick (tightest band) differs from 163.2's (mid nearest ½); the replay feeds 163.2's rung so they compare. Which rung to anchor is untested.
- `quotes_for` in production needs the player tickers of the slate (the board rows carry them); `scripts/run_board_challenger.py`'s own `make_anchor_fn` is not edited here (not this block's file) and still anchors game lines only.
- NFL draws key players by nflverse id (`players[(side, "00-0034855", stat)]`); the core and `legs.py` key them by Kalshi code. The replay re-keys through `inputs_stamp["player_codes"]`; the adapter itself is unchanged and is a wiring gap for the board.
