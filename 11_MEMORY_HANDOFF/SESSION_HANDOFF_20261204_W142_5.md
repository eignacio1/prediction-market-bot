# W142.5 handoff — D6 layer 5 counts measured net, not games (PROOF / honest D6)

**Rule (coverage.layer5_net, d6_layers):** layer 5 is present when the cell has at least one non-NO_BET leaf with MIN_HELD_GAMES (10) or more held-out
games whose held-out `test_mean` (net per contract after the exact taker fee, point estimate) is > 0; `best_lo` (90% game-clustered lower
bound) is carried beside it. Three counts per cell and per sport: `games_logged` (the old rule, reported, never passes), `scored`, `profitable`.
Basis label `theoretical` (frozen leaf map, held-out shadow rows). Fills basis: none, no per-leaf fill net is published before H-EXEC-4 Look 2 (12-08).
LEAF-MAP-FWD forward rows are NOT counted anywhere (its PREREG forbids a read before 15 forward games per leaf; no leaf has been judged).

**Before / after (frozen leaf map, this checkout):** layer-5 cells 23 (games) -> 17 (profitable point estimate); scored 23.
By sport (games / scored / profitable): NBA 7/7/5 · NFL 9/9/5 · NHL 7/7/7 · MLB 0. Best lower bounds are mostly below 0 (intervals span 0).
Profitable cells: NBA game total T2/T3, spread T2/T3, team total T3; NFL game total T2, spread T2/T3, team total T2/T3; NHL game total T2/T3,
moneyline T2/T3, puck line T1/T2/T3.
**Expected box count:** wired can only fall or stay. Of the NBA cells wired on the box, only those in the five NBA cells above keep layer 5.
I could not compute the exact box number (no box logs here); the window reads `d6_read.py` after deploy. New output fields: `d6.layer5_cells`,
`d6.layer5_basis`, `layer5_rule`, `layer5_by_cell`, and per-sport `l5_games / l5_scored / l5_profitable`.

**Discrepancy to check:** the brief says "23 -> 0 by net" (W140.3 / W141.2). On the frozen map by point estimate I get 17, not 0. 0 is what you get
if the bar is a lower bound > 0. I followed the block's rule (point estimate > 0, lower bound shown). If the operator means lower bound > 0, it is
a one-line change in `layer5_net` (`test_lo > 0`).

**Distance table D6 row** now shows wired count, layer-5 basis, profitable/scored/games counts and the leaf-map date.

**Text for CLAUDE.md pillar table (window's job), D6 cell:** "D6 layer 5 counts measured held-out net per arm after costs (point estimate > 0), basis
THEORETICAL from shadow rows until fills replace it (H-EXEC-4 Look 2, 12-08); games logged never passes. Changed 2026-12-04 (W142.5, operator 12-04 08:39 PT)."

**Not verified / not done:** the W140.3 and W141.2 handoffs are not in this checkout (could not read their what-ifs); `parse_box_d6` does not exist in
this repo (grep), so older-result parsing was not touched (the new fields are additive); DOCTRINE §7's new line is not in this checkout's file;
`d6_read.py` was not run against box logs; `d6_trace_read.py` and `web_dashboard.py` call d6_layers and inherit the new rule (their tests pass) but
their displayed text was not edited; not merged: branch `w120-2-candidate-arms` carries other sessions' work, so merge is the window's call.
Whether `test_mean` costs are complete (fee only, no spread beyond the logged quote) is retro_route's definition; I did not re-audit it.
pattern_sweep: coverage.py, d6_read.py, distance_to_optimum.py, tests; d6_trace_read / web_dashboard consume cells and are unaffected.
surface_delta: none. vision_pillar: PROOF / D6 (honest count).
