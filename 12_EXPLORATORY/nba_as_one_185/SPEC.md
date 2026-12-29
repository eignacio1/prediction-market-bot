# W185.4 — one NBA price: 184.2's game and 184.4's players, run as one

Written 2026-12-28, before any code or score of this block.

## Expert sheet

1. Discipline: simulation release (integration testing of layers that each passed alone).
2. Terms: ablation (same rows, one layer added or removed), interaction (the joint gain is not the sum), reconciliation (players add up to their team), double counting.
3. Chosen: paired ablation on the same held-out player-games, one declared bundle, squared error, 95% interval resampled by game date. Rejected: adding the two published gains; fitting a blend weight or new follow exponent (that is a second version).
4. Evidence: "beats" = interval of the paired difference wholly below 0; "no worse" = interval not wholly above 0.
5. Reference class: champion/challenger release of stacked model changes. A short web search (2026-12-28) found team-total-then-player reconciliation as common practice and nothing specific on release ablation.
6. Failure modes: (a) pace counted twice (tries' opponent term and the pace follow); (b) minutes counted twice (tries moves minutes, then who-plays shares them again); (c) the historical rows are not the server's path (no injury report there), so a layer can win held out and never act live.
7. Have: team and player boxes, 184.2's and 184.4's fitted files (fit on 2021-22 to 2023-24). Lack: historical morning injury reports as the server sees them. Proxy: the held-out seasons for accuracy, one dry full run on today's inputs for the path.

## The switches, in the order the code applies them (`box_sources.NbaBoxSource`)

`PM_NBA_WHO_PLAYS` and `PM_NBA_SEASON_SHIFTS` are already on (`run_board_engines.step_env`). The second price adds four:

| order | switch | what it changes | game margin / total | players |
|---|---|---|---|---|
| 0 | WHO_PLAYS (on) | rosters and rotation weights; absences shared out in `compose` | yes | yes |
| 1 | `PM_NBA_TRIES` (new to the file) | each mean and the minutes, by v2 (recent tries) over C2 with nobody out; before `compose` | no | yes |
| 2 | `PM_NBA_NO_REPORT_PRICE` | with no report and no lineup, read the report as empty so there is a price | yes (there is a row) | yes |
| 3 | SEASON_SHIFTS (on) | season margin / total terms in the row | yes | no |
| 4 | `PM_NBA_TOTAL_V2` | total moved .659 toward the possessions total; saves the pace | total | through the follow |
| 5 | `PM_NBA_PACE_FOLLOW` | points and rebounds follow possessions and points per possession apart, in place of the points ratio | no | yes |

## The two places something could be counted twice

- **Pace.** The follow moves a player for TONIGHT's game pace against the team's usual. Tries' opponent term is the chances this opponent allows per minute, which carries the opponent's usual pace. PACE_FOLLOW replaces the points ratio (never stacks on it). Test: the paired comparison of all-on against each side alone; `follow_check.py` (184.4) already showed that centring the opponent term lost accuracy.
- **Minutes.** Tries moves a player's minutes toward v2's, then `compose` shares out absent players' minutes on top. Tries' ratio is taken with nobody ruled out, so the absence enters once. Test: players summed against their team's points, share of rows cut to fit.

## The declared bundle (one version judged)

WHO_PLAYS + SEASON_SHIFTS + NO_REPORT + TOTAL_V2 + PACE_FOLLOW + TRIES, each as built in 182, 183 and 184. No refit, no new weight.

## The bar

On 2024-25 and 2025-26, against 184.2's three (same minus TRIES):
- player points squared error: beats;
- at least one of rebounds, assists, threes: beats;
- margin, total and every stat: no worse;
- the full NBA path runs end to end on this Mac, both passes;
- a made-up 429 loses no series; a made-up outage raises the alarm.

Met: `PM_NBA_TRIES=on` goes into `deploy/board_switches_184.env`. Not met: it stays out and the clashing pair is named. TRIES does not touch the game, so margin and total are expected identical; this is checked, not assumed. Cut first if short of time: the "tries alone" run.
