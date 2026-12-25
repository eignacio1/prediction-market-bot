# W180.3 SPEC - NFL simulated game: the ending, and the players through it (written 2026-12-25, before any score)

## Expert sheet
Role: the builder of a sportsbook's play-by-play football simulator. I reject a final margin patched by hand while the last four minutes have no clock strategy.
- Terms: **key number** = an exact winning margin (3, 6, 7, 10, 14). **Lead state** = the offence's score minus the defence's, with seconds left. **D** = mean of (outcome - mean)^2 / variance.
- Method (M1, M6, M10): state-dependent play choice, pace, kick-or-go and overtime, fitted from play-by-play, inside the one joint game. Rejected: a fitted correction on final margins alone (kept only as the fallback) - it prices margins and leaves totals, team totals, players and legs from a different game.
- Search 12-25: state-dependent scoring processes fit NFL finals better than stationary ones (INFORMS WSC 2024, https://informs-sim.org/wsc24papers/con253.pdf); nflsimulatoR samples historical plays per state (https://cran.r-project.org/web/packages/NFLSimulatoR/readme/README.html); key numbers move with rules (https://www.covers.com/nfl/key-numbers). Nothing better for end-game clock play.
- Evidence: each season graded by pieces fitted without it; one declared version judged; every other version listed with its number. Results are the ruler; the market price is reported, never an input.
- Reference class: today's `board_v3` draws, same games, same seed; `board_v2` beside on margins.
- Failure modes here: (1) rules changed inside the window (extra point, two-point, kickoff, overtime 2025) - pooled rates hide it; (2) tuning play rules until 3 comes right, which is the hand patch in disguise; (3) thin late-game cells fitted as if dense.
- Data: nflverse play-by-play 2016 to 2026-10-31, games file (closing spread and total). Lack: timeouts as choices (proxied by seconds per play in the lead state), coach tendencies.
- Note: the 2016-2020 files were downloaded minutes before this sheet was committed; nothing had been read from them.

## Seals
No result of a game on or after 2026-11-01 fits, chooses or judges anything. `live_v3.py`, `v3_params.json`, `leaf_map.json` and EXP-NFLINPLAY-004 are not touched. `board_v3` with the switch off is byte-identical.

## Step 2 - why not 3 (diagnosis, no fitting)
P(margin = m) = sum over lead states s at 5:00 of P(s) x P(m | s). The gap splits exactly into "who gets to 5:00 how" and "what the last five minutes do with it", real against today's sim. Then each late behaviour is measured in life and in the sim (field goals to tie or lead, kneel-downs, fourth downs, two-point tries, safeties, overtime), and each cause is ranked by what it moves margin 3 when switched on alone in the simulator.

## Step 3 - the ending
Top three causes, added in order of size. Numbers in `v4_params.json`, fitted on plays of earlier-or-other seasons (leave one season out for the judge; all seasons to 2026-10-31 for the shipped file). Cells with under 200 plays are pooled toward the coarser cell. Only then, for what is still outside sampling error, a fitted multiplicative correction on final absolute margins (leave one season out). If the play rules miss the bar inside their time, the correction ships alone.

## Step 4 - players
Find where the catch gain goes (table -0.31, game -0.09): team throws, catch rate, the eight-player cap. Fix, and measure quarterback-receiver yardage correlation within simulated games (life .36, draws .03). Existing correction ids are never changed; new ones may be added. The quarterback rebuild is listed, not built.

## Step 5 - judge once
- Games: 2016 to 2026-10-31, both lines and a final score. Each board tilted to the closing spread and total, as `draws_adapter` does.
- Reported: chance of each absolute margin 1-14 against seen; RPS and D of margin and total; team-total RPS; low-total (<40) D with `shape_v4` on and off.
- **Bar (margins):** for each of 3, 6 and 10, |expected - seen| <= 1.96 x its sampling error; AND total RPS not clearly worse than v3 (game-level bootstrap, 95%).
- **Bar (players):** `sim_grade.py`'s four stats, 2025 and 2026 before November: receptions clearly better in the game (95% interval below 0), no other stat clearly worse.
- A missed bar is reported as missed.
