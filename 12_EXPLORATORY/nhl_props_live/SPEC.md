# W175.2 SPEC — NHL player points / goals / assists: price, combo guard, cells

## Expert sheet
- **Discipline:** hockey player-prop modelling: allocate a team goal simulation to skaters.
- **Terms:** *gap* = our P(count >= N) minus the bid/ask mid. *OT goal* = sudden-death goal, counts for player props; *shootout* goals never do. *Share* = a skater's weight when a goal is assigned.
- **Method:** keep the goal draws; assign regulation goals as now, plus the OT goal (only in draws whose tie-break is OT, not SO) from OT-specific weights fitted on earlier seasons. **Rejected:** a constant added to each price (hides the cause; fitted on the quotes it is judged on).
- **Evidence standard:** parameters set on outcomes of seasons before 2026-27 only; gap judged on October 2026 ladders, which set nothing; 90% interval clustered by game (`quant/inference.py cluster_bootstrap`).
- **Reference class:** anytime-scorer and points ladders; a sub-1.5c level error is normal for a lineup-share model, 3.5c on points says a structural piece is missing.
- **Likely failures:** (1) OT explains only a small part (OT goals are about 3% of goals); (2) heavy shrinkage flattens stars, who are the listed players; (3) late scratch still priced.
- **Have:** box scores, rosters, goal events with scorer and period, raw play-by-play with assists. **Lack:** announced lines, injury reports. **Proxy:** last 10 games' ice time.
- **Best practice search (2026-12-23):** simulate games and assign by projected ice time and role ([Dimers](https://www.dimers.com/nhl/props)); nothing better found for 3-on-3 allocation.

## Settlement (`NHLPLAYERSTAT.pdf`, read by W174.5)
YES iff the player's officially credited stat in that game is at least N. Overtime goals and assists count. Shootout attempts and goals do not. A player who never enters resolves at the last fair price (so a price is read as "given he plays").

## Questions, fixed before any code
1. **Gap by cause** on finished games before 2026-11-01 (Oct 15-31 ladders, one quote per ticker at the decision time): (a) OT missing = price with OT minus price without; (b) who dresses = actual dressed skaters minus expected lineup; (c) ice time = actual TOI share minus expected; (d) league / team rate = our team goals against the goals actually scored and against the market total. (b) and (c) are diagnostics that use the game itself; they never enter a price.
2. **Held-out calibration on outcomes** (season 2025-26, parameters from 2023-24 and 2024-25): expected against realised goals and points per dressed listed-type skater (top 9 by ice time and the rest), before and after.
3. **Changes allowed:** the OT allocation; and any one further change that question 1 or 2 names, with its parameter set on seasons before 2025-26. Nothing is tuned on a mid.
4. **Bar:** mean gap on October under 1.5c for goals and for points (points "too small to tell" if the 90% interval is wider than the bar), else the remaining cause and its size. Rows are then logged at the market's level and marked.
5. **Late scratches:** share of listed (expected-lineup) players who did not dress.

## Combo guard
`price_joint` / `price_combo` return no joint price, with reason `nhl_player_combo_gg2155`, for two or more legs of one NHL game when any of them is a player leg. Single legs, NHL team-only joints, NBA and NFL are unchanged.

## Cells
`nhl_player_points`, `nhl_player_goals`, `nhl_player_assists` x T1, T2, T3, NOT_IMPLEMENTED; promotion to SHADOW is a patch the window applies. Assists has no measured prop shape: logged as unmeasured.

## Not done here
No capital, no box change, no switch turned on. `rows.csv` measures calibration only. Saves stay independent of drawn goals.
