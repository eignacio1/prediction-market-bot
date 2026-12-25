# SPEC W180.5 — NHL player price: role tonight, who with, opponent

Written 2026-12-25, before any code or score of this block. PURPOSE: DEPTH D4 (NHL players). BET TEST: none. Ships OFF / logging only.

## Expert sheet

- **Discipline:** hockey player-projection for a sportsbook (scoring allocation inside a team-goal simulation).
- **Terms:** role = share of team ice time at even strength and on the power play; unit = who was on the power play together last game; on-ice share = how often
  two skaters are on together; finishing = goals per shot; playmaking = assists per minute; lean = our probability minus Kalshi's.
- **Method:** minutes first, then rates, shrunk (M2); goals and assists allocated inside each simulated game so linemates share points (M6, M1). Assisters are
  drawn given the scorer, weighted by how much they play with that scorer. **Rejected:** a separate per-player points regression (does not add to the team
  goals and breaks the joint; W179.6 showed the draws can lose a table's gain, so the draws are what gets judged).
- **Evidence standard:** log loss of 1+ goal, 1+ assist, 1+ point, 2+ points against today's layer on seasons that set nothing, clustered by game, Holm over
  the four. Kalshi distance reported beside it, never an input.
- **Reference class:** W175.2 (lineup rule was the largest cause; real ice time did not close points), W179.6 (role recipe cut football error about a tenth).
- **Likely failures:** look-ahead in role or on-ice shares; a unit read from the game being priced; small-sample shooting percentage; counting an absence twice;
  fitting weights on table rows that the simulation then dilutes; 2025-26 already seen by W175.2's one aggregate check.
- **Have:** shifts, play-by-play with assist ids, box, 2021-2026; Kalshi goals and points ladders for 451 games. **Lack:** tonight's lines and units, assist
  quotes, shot quality by passer. **Proxy:** last games' units; on-ice share from shifts.
- **Best-practice search (10 min):** no published quantitative standard found. Agreed points only: shooting percentage regresses hard, linemates move assists,
  power-play use is projected separately. https://core.ac.uk/download/232288756.pdf ,
  https://www.nhl.com/news/nhl-fantasy-hockey-projections-forward-point-stats , https://www.si.com/nhl/2016/11/07/analytics-predicting-future-performance

## Fixed before looking

- **Point in time:** only games that started at least 4 h before the game priced. Listed skaters = the rule that ships today (W175.2).
- **Today's layer ("base"):** `box_player_layer` with the switch on, unchanged.
- **Declared version u1** (the only one judged):
  1. even-strength and power-play shares from recent games with a decay (half-life chosen on fit seasons); power-play ice read from shifts, not ice time squared;
     an absent skater's share goes to the others in proportion;
  2. goals split power play / even strength with scorer weights from the matching share;
  3. assisters drawn given the scorer, weight = share x playmaking x (on-ice share with the scorer) ^ g, g chosen on fit seasons;
  4. shrink sizes for shooting, shot volume and assists chosen on fit seasons;
  5. assists-per-goal split (0 / 1 / 2) measured from earlier seasons instead of the assumed 10% unassisted.
- **Also reported, not judged:** role alone (1, 2, 4, 5), who-with alone (3 on base), and every half-life / g tried, in the result.
- **Team goals:** identical team-goal draws for every arm of a game (same seed), so the comparison is paired. Players sum to the team.
- **Fit:** 2022-23, 2023-24, 2024-25. **Judge:** 2025-26 and 2026-10 (games before 2026-11-01). Scored on skaters who dressed (a market on a scratch voids).
- **Pass:** u1 below base on at least 3 of the 4 log losses, Holm-adjusted one-sided p < 0.05, in the simulated output.
- **Ruler:** mean |ours - Kalshi mid| and mean (ours - mid), goals and points, base and u1, on the 451 games. Outcomes joined only before 2026-11-01.
- **Not here:** two legs of one game (GG-2155), saves, shots markets.

## Amendment 1 (2026-12-25 ~11:30Z, before any judge run)

The yardstick on 2022-23 to 2024-25 shows the layer expects 0.142 goals a game from a defenceman against 0.075 scored, and 0.189 from a forward
against 0.225: every skater's rates are shrunk toward one league mean. The declared version u1 gains (6): shooting, shot volume and assist rates are
shrunk toward the forwards' or the defence's mean, measured on earlier seasons. "Position alone" is added to the reported, not-judged versions.
Seen before this line: the yardstick also printed season rows for 2025-26 and October 2026 and role rows pooled over all seasons; the gap above is
from the fit seasons only. No candidate version has been scored on a judged season.

## Amendment 2 (2026-12-25, after the judge run)

- **Linemates are left out of what ships** (the block's own fallback). Against position + role + split, adding who-with changed assist log loss by
  +0.082x1000 [-0.225, +0.420] and point by -0.331 [-0.563, -0.073], Holm p 0.073; in October 2026 assists were worse (+1.221). The shipped version is
  therefore not u1: it is u1 without item 3 and its g. It was listed above as reported, not judged, so choosing it is a choice made after seeing the judge.
- The unit rule is not literally "last game's unit": it is recent games' power-play time with a half-life of 4 games (chosen on fit seasons).
- The opponent split between power play and even strength was tried on the fit seasons only and left out (sum of four log losses x1000: league split
  1795.75, opponent 1796.00 to 1796.17).
- The judge's team-goal model is a simple point-in-time team rate (goals for and against, last 40 games, shrunk 10 games toward 3.05, home 1.04,
  x0.975), identical for both arms. The ruler uses the real producer.
