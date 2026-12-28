# W184.4 SPEC: what a player does per minute

**Last reviewed:** 2026-12-28. Written before any code, pull or score of this block. Measure: DEPTH D1 (NBA).

## Expert sheet
- Discipline: basketball player projection (minutes first, then per-minute opportunity, then conversion). Terms: tries = FGA + 0.44 FTA (3PA for threes); rebound chances = missed shots by either side while he is on the floor; assist chances = team-mates' field-goal attempts while he is on the floor; conversion = points per try, rebounds per chance, assists per chance.
- Method (M2): props_v2's shrunk rate times expected minutes is the base. Recent form enters as a multiplier built from opportunity only: the last-5 and last-10 rate per minute against his season's, each pulled toward season by its own minutes; weights by least squares on 2021-22 to 2023-24. Rejected: recent makes (luck); a fitted model per player (no sample); potential assists and tracked rebound chances (no point-in-time history here).
- Evidence: squared miss per player-game on 2024-25 and 2025-26, change with a standard error clustered by game, 95% interval.
- Reference class: the window's pilot (-0.27 of 34.6 on real minutes, -0.17 with se 0.14 against our rate); 182.1 found recent tries on threes not clear; DFS practice weights the last five games about 20-25% ([inputs](https://rotogrinders.com/lessons/key-inputs-in-an-nba-projections-system-1144825)). Expect a gain under 1% of squared miss from form.
- Likely failures (M2): look-ahead in trailing windows or in who was out; the same absence in both minutes and rate; opponent counted in both the price's term and follow_game; unshrunk windows; equal-share redistribution. Also: fitting on real minutes and reading a gain that dies with expected minutes.
- Have: player box and possessions with the five on the floor 2021-22 to 2025-26, 180.1's scored rows (2023-24 to 2025-26) with expected minutes, the shared game's mean and ours, 182.1's quotes. Lack: tracking history (potential assists, contested rebound chances), pre-tip reports before 2023.

Web search 12-28 (standard mode, three queries): nothing found that measures whether tries stabilise faster than makes in NBA players, and nothing better than the method above.

## The one version judged (per stat)
mean = [props_v2 rate x expected minutes x opponent term + star increment] x (1 + a*d5 + b*d10 + any step-3 term kept)
- d_w = (M_w / (M_w + K)) x (o_w / o_season - 1), o = opportunity per minute (table above), M_w = minutes in the window. K from {50, 100, 200, 400} and a, b fitted on 2021-22 to 2023-24 with real minutes, weighted by the base mean.
- Step-3 terms (opponent tries allowed to his role; non-star team-mates' vacated tries; PAM family; rest) are each tried on the fit seasons only, on top of the form factor, and kept if they lower the squared miss on 2023-24 when fitted on 2021-22 and 2022-23. Every one tried is listed.
- The multiplier is clipped to [0.85, 1.15].

## Read once
- Rows: 180.1's scored player-games, 2024-25 and 2025-26.
- A. Form against props_v2's own rate, expected minutes and real minutes.
- B. THE BAR: the judged mean against the shared game's own mean (180.1's C2 arm: season per-game average with its absence rule). Pass: points interval wholly below zero, and rebounds or assists too; no stat worse. Threes reported.
- 2025-26 is not fresh to the program, and 2024-25 fitted props_v2's width and its opponent term: both are said again in the result.
- Ceiling: each stat's squared miss split into minutes, opportunity per minute and conversion, on the fit seasons.
- Kalshi distance on 182.1's quotes: reported, not the verdict.

## Fences
Nothing fitted on or after 2026-11-01. New switch PM_NBA_TRIES, default OFF, off is byte-identical. No box, no server, no Muse clone.
