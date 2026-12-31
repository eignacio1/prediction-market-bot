# Push the bottom of a sport: what moves

One made-up game a sport is changed underneath the price (team scoring, pace, a player's use). A cell **moves** if its pick or lean changes.
This shows a cell is connected to the game. It does not show it moves the right way, or that the lean is any good.

Two readings, 2026-12-30:

- **This branch** (what `PUSH_RESULT.json` and the map say): 1 of 91 moves (the NBA same-game combo, T3). 90 have no part.
- **Preview**, with the unfinished, uncommitted parts of W189.1, 189.2 and 189.3 copied in: 69 move, 0 stand still, 22 have no part. It must be re-run on the landed code.
- **Running on the server: not read.** No row has been seen, and no deploy file sets `PM_GAME_PATH`.

| Sport | Cells | Preview: move | Preview: no part | What stands still | The one missing link |
|---|---|---|---|---|---|
| NBA | 26 | 26 | 0 | nothing in the preview | the saved game has to learn of real news (who plays); the push here is made by hand |
| NFL | 33 | 27 | 6 | the six game-total cells | our own total: the saved football game keeps Kalshi's |
| NHL | 16 | 16 | 0 | nothing in the preview | the goalie: this push does not change the goalie, so nothing here shows a goalie change reaches a cell |
| MLB | 16 | 0 | 16 | everything | no part and no saved game |

## Every cell (preview)

"moved" unless marked.

| Sport | Market | Cells | Part | Status |
|---|---|---|---|---|
| NBA | moneyline, spread, game_total, team_total | T1 T2 T3 each (12) | lines | moved |
| NBA | player_points, rebounds, assists, threes | T1 T2 T3 each (12) | players | moved |
| NBA | player_pra | T1 (1) | players | moved |
| NBA | same_game_combo | T3 (1) | combos | moved (also on this branch) |
| NFL | moneyline, spread, team_total | T1 T2 T3 each (9) | lines | moved |
| NFL | moneyline, spread, team_total | T4NFL-ARITH, T4NFL-FLOW, T5 each (9) | inplay | moved |
| NFL | player_anytime_td | T1 T2 (2) | players | moved |
| NFL | player_pass_yds | T1 (1) | players | moved |
| NFL | player_rec_yds, receptions, rush_yds | T1 T2 each (6) | players | moved |
| NFL | game_total | T1 T2 T3 T4NFL-ARITH T4NFL-FLOW T5 (6) | none | no part |
| NHL | moneyline, puck_line, game_total | T1 T2 T3 each (9) | lines | moved |
| NHL | moneyline, puck_line, game_total | T4NHL-ARITH, T5 each (6) | inplay | moved |
| NHL | team_total | T1 (1) | players | moved |
| MLB | moneyline, run_line, game_total, team_total | T1 T2 T3 each (12) | none | no part |
| MLB | player_prop_hits | T1 T2 T3 T4M-PROJ (4) | none | no part |
