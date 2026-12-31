# W189.4 SPEC: a team's expected minutes add to 240 before anything is priced (declared 2026-12-30, before any code or score)

## Expert sheet
- Discipline: basketball rotation analysis (availability, minutes as a constrained total). Terms: expected minutes (before tip), team load (sum / 240), named man, unlisted man (plays, not on the list), rate a minute.
- Method: share the team's gap to its total by a give/take weight by minutes tier, learned on past seasons. Rejected as the sole rule: one scale factor (a star does not lose what the tenth man loses); it is version A and the fallback.
- Best practice (web, 12-30): [Who Fills the Gap?](https://arxiv.org/pdf/2611.34688) shares vacated minutes by each man's headroom; [FiveThirtyEight](https://fivethirtyeight.com/features/how-were-improving-our-nba-forecast-for-2022-23) blends recent actual minutes x availability with a depth chart. Headroom is inside version B's weights.
- Evidence: held-out squared error per man-game, 90% interval clustered by game (`quant/inference.py`). Reference class: team-games on production's own list construction.
- Failure modes: (1) scaling up listed men for minutes unlisted men really play; (2) counting an absence twice with `apply_absences`; (3) look-ahead: a list or a minute built from the game being judged.
- Have: player boxes 2021-22 to 12-27-2026, `team_means` for any past date. Lack: a full past who-is-out list on production's feed. Proxy: men who did not play, labelled hindsight.

## Versions (one ships)
- A, one scale factor: every named man's minutes x (target / sum), capped at 42, the capped excess re-shared.
- B, bench first, star last: gap = target - sum, shared in proportion to minutes x g(tier, direction), g learned from team-games where a rotation man was out or came back (mean of actual minus expected by tier). Capped at 42, floored at 0.
- In both, a man's means move with his minutes at his rate a minute. Applied once, after `apply_absences`, on both live paths.
- Target: named + unlisted = 240. The unlisted minutes are what men outside the list really play, learned by list size on the fit seasons, and are written on the row. If the cause table shows they are about 0, the target is 240.

## Judge
- Fit 2021-22 to 2024-25. Choose on 2025-26, opened once. 2026-27 to 12-27 is a check only (judged three times already). No Kalshi price or settlement.
- List: production's `team_means` as of each past date. Main arm: men who did not play removed through `apply_absences`. Second arm: no one removed (no-report path).
- Scores: minutes, points, rebounds, assists, threes (squared error), all named men who played and stars (8+ games, usage 24+, 24+ minutes); stars 20+/25+/30+ said against happened.
- Bar: points all men no worse and stars better with the interval below zero; no stat worse. If B does not beat A on points (interval), A ships.
- Then the four combinations of `PM_NBA_SOLVE_POINTS` x `PM_NBA_TRIM_CENTRE` once, on the shipped version, through the draw.
- Every other version tried is listed in the result.

## Amendment 1 (2026-12-30, fit seasons only; 2025-26 not yet opened)

Versions tried on 2021-22 to 2024-25, all listed (scores: `FIT_first.txt`, `FIT_chance.txt`, `FIT.txt`):
- A (one scale factor) and B (bench first), each with the mean taken at his rate after `apply_absences` and at his rate before it.
  After-absences made every stat worse (the bump counted twice), so the rate before it is used.
- A and B with each man counted at his chance of playing (games of the team's last 5 played). Every stat worse. Dropped.
- A and B "idle out": a man who sat all of the team's last 5 keeps his own numbers and is not counted. 

**Version to judge: B, idle out.** It costs 0.06 squared points against plain B when the list is exactly who plays, saves 1.9 when
nobody has been removed, and beats A idle out. The scorer's bootstrap is now the same method written in numpy (2000 resamples).

**The no-report list.** With nobody removed, every version is still worse than leaving the list alone (B idle out, points +0.74).
The rule is wired on the no-report paths as the block says, and `RULE.json` carries `blind`: true only if on 2025-26 the
nobody-removed arm's points miss for all men is not worse (90% interval not above zero); otherwise false, and a list that names
nobody out is left alone.

## Amendment 2 (2026-12-30, fit season 2024-25 through the draw; 2025-26 not yet opened)

The smoke run of `judge.py` on 2024-25 showed that through the draw, with neither switch, the minutes rule is worse than today on
points (43.35 against 42.88): a comparison only among the four combinations would hide that. So each combination is drawn twice,
with the rule and without it (8 arms, 2000 draws), and the base is **today** (no rule, neither switch: what `deploy/` sets).

**How the pick is made (written before 2025-26 is opened).** Among the four with the rule, the one with the lowest points miss for
all men ships if (1) its interval against today is below zero, (2) its interval against the same switches without the rule is not
above zero, and (3) its stars' points interval against today is below zero. Otherwise none is declared and the switches are left.
