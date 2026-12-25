# W178.2: what a team is playing for (SPEC)

## Expert sheet
1. Discipline: late-season incentives in a league with a draft lottery and a play-in (M2 sport modelling; M5 one hypothesis, few variants).
2. Terms: the states are about INCENTIVE plus BEHAVIOUR; "bad record" alone is not quitting; every input is dated before the game.
3. Chosen: rule-based states from standings and minutes, one shrunk points shift per state. Rejected: a fitted tanking score (25 to 60 cases cannot support one).
4. Evidence: the wave's pass rule (held-out season squared error, date-clustered bootstrap, 4,000 draws, seed 20261224), games after the 50th.
5. Reference class: the engine with no shift; the crude `bad` flag in `pilot.py`; Kalshi's margin is printed for 2025-26 only, "seen before".
6. Failure modes here: (a) standings or trades that use the game being priced or later; (b) counting an injury eng_margin already knows as quitting; (c) redefining states after seeing scores.
7. Data: have box minutes, results, deadline dates. Lack free dated draft-pick protections (left out, named gap). Proxy: roster moves seen only through who played.
8. Search (12-24): a U. Alberta working paper finds spreads already price tanking (https://sites.ualberta.ca/~econwps/2010/wp2010-13.pdf); Gong et al. 2022 model healthy resting. No better method for this sample size.
9. Regime change: from the 2027 draft the "3-2-1" lottery cuts a ball from the bottom three (https://pr.nba.com/nba-board-of-governors-approves-new-draft-lottery-system-to-address-tanking/). Effects fitted on 2023-2026 may overstate 2026-27.

## Declared version (written before any score)
Only results and box rows dated before the game. A team is judged only once it has played 50 games; before that it is PLAYING.
Conference standings; games back = ((W10 - W) + (L - L10)) / 2 against the current 10th. Games left = 82 - played.
- **best five**: the top five by minutes per game (last season + this season before the trade deadline, at least 15 games) among players whose latest pre-deadline game was for the team.
- **best-five share**: their share of team minutes over the last 10 games, divided by the same five's share over all games before the deadline.
- **SHUT DOWN**: after the deadline, out of it (mathematically out of the top ten, or at least max(4, 0.2 x games left) games back of tenth) AND best-five share ratio at most 0.75.
  Out of it with the five still playing is PLAYING: a bad team becomes a shut-down one by cutting its best players' floor time (sold, sat or cut back).
- **SAFE**: 10 or fewer games left, cannot finish below sixth, and the teams one seed above and one seed below are each out of reach or at least 0.5 x games left away.
- **DESPERATE**: 25 or fewer games left, not SHUT DOWN or SAFE, not mathematically out, and within 2 games of the sixth/seventh or tenth/eleventh line.
- **PLAYING**: everything else.

Shift: margin residual (`margin - eng_margin`) on home-minus-away state indicators, total residual on home-plus-away indicators (with an intercept that is
not applied). Ridge toward zero, k = 42 (prior sd 2 points, game sd 13). Weights from the other seasons of 2023-2025; 2025-26 from all three.
Deadlines: 2023-02-09, 2024-02-08, 2025-02-06, 2026-02-05, 2027-02-11 (NBA key dates, checked 12-24).

## Step 3, read before any score (12-24)
`entries.txt` lists every SHUT DOWN and SAFE entry. 2023-24 and 2024-25 read as an NBA fan would expect, so the definition is unchanged. Seen: Dallas 2022-23 (sat
players in the last two games while about one game out) is not caught; teams that sold at the deadline count as shut down through the trade itself ("sold, sat
or cut back"); several shut-downs are injury-driven, which `eng_margin` already knows.
