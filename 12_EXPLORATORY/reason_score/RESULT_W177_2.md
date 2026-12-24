# W177.2 — the tree acts on reasons. Result, 2026-12-24

**The score did not separate winners from losers on held-out games. It pointed the wrong way.** Hypothesis closed (W177.2, parked for
R&D). The reasons are built and can be written on rows; no route changes.

| Held out: 20,172 rows, 1,006 games, Dec 2025 - Jun 2026 | |
|---|---|
| Top third minus bottom third of score, result minus price | **-3.97c**, 90% [-7.67, -0.35] |
| Placebo (200 shuffles of who has which reasons) | p = 0.97; shuffle median -0.01c, 95th percentile +3.77c |
| Without the strongest reason (team rest) | -4.09c [-7.84, -0.53] |
| Money: one contract a game, top third by score (335 games, mean price 38c) | -7.66c a contract [-11.37, -3.86] |
| Same games, ride the favourite / fade the underdog | -3.00c / -3.94c |
| Draft rule replayed (T3): 271 of 1,006 games ordered, 217 of them underdogs | -7.94c a contract [-12.64, -3.44] (not in SPEC) |
| In sample | +4.70c: it fits the past it was weighted on and nothing after |

Every time band and market family is negative; so is every month except June (5 games). Sign checks: home absence, rest and line move
move with the home price as they should, and the engine file agrees with the winner mid (r = 0.88). Flipping the sign would be a rule
chosen after seeing the answer; it is not a signal.

## Weights (logit; times 25 = cents at a 50c price; 90% range over game resamples)

| reason | weight | range | share of score spread |
|---|---|---|---|
| rest_team | -0.050 | -0.149 to +0.053 | 0.26 |
| three_team | -0.056 | -0.147 to +0.035 | 0.20 |
| type_wing_big | +0.017 | -0.073 to +0.106 | 0.14 |
| engine_gap | +0.033 | -0.016 to +0.085 | 0.11 |
| book_width | -0.022 | -0.070 to +0.031 | 0.09 |
| type_wing_creator | -0.001 | -0.097 to +0.097 | 0.08 |
| line_move | +0.056 | **+0.017 to +0.093** | 0.04 |
| type_creator_big | -0.027 | -0.116 to +0.061 | 0.01 or less |
| absence_team | +0.013 | -0.069 to +0.096 | 0.03 |
| absence_points | -0.005 | -0.056 to +0.044 | 0.01 or less |
| rest_points | -0.060 | **-0.114 to -0.011** | 0.01 or less |
| pace_points | +0.031 | -0.034 to +0.093 | 0.02 |
| three_points | -0.015 | -0.078 to +0.048 | 0.01 or less |

- **Who is out** carries almost no weight: the price already has the injury report. "Who is playing" is not a reason to pay for here.
- **Rest runs backwards**, so a card can list "Golden State played last night" as a reason for Golden State. The words are honest about
  the input; the weight is not one to trust.
- Coverage of 24,108 rows: absence 9,109 (team) / 6,591 (points), rest 14,650 / 10,440, types 12,680, engine 4,056, move 17,090.

## What was built
- `decision_trees/reasons.py`: 13 reasons, one list, words for each; `decide()`; weights in `reason_weights.json`
  (`held_out_passes: false`).
- `router.py`: a layer after every split behind `PM_REASON_SCORE` (default OFF). With the shipped failed score, on adds a `reason` record
  to NBA game routes and changes no arm. SPEC's "NO_BET wins" veto applies only to a score that passed; vetoing on a failed one would be
  acting on it. Off: 2,000 saved rows route identically to main.
- `board_draws/challenger.py`: a `reason_score` field on every row. No live adapter feeds it facts yet.
- `research_desk/conviction.py`, `scripts/conviction_board.py --history`: ranks by score beside the gap. By score, ranks 1-3 of a night
  lost 6.3c [-9.7, -3.0] (450 bets, 34% won at 39c) against -2.2c for ranks 4-10. The top of the list is the worst of it.
- `slate.py 2026-03-10`: one saved night to a card (`card_2026-03-10.md`), with the 3 orders the draft rule would have sent. None sent.
- `PREREG_DRAFT_REASON_1.md`: not frozen; recommendation is not to.

## Limits and not verified
- March-June was looked at once before by W173.1.
- `facts.py` reads raw candles and the engine file through other worktrees' ignored files; a fresh clone cannot rebuild `facts` without
  them. `oof_scores.csv.gz` and `fold_weights.json` are committed so the card and history ranking run without the fit.
- No live facts feed, so the layer has never run on a live row. Nothing was run on the box.
- No playoff engine price; no announced-lineup timing beyond the report slot.
