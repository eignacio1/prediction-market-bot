# W178.6 SPEC: what each NFL team is playing for, and how much its starters play

Written and committed before any code, pull or score.

## Expert sheet
Role: the NFL trader who prices Week 18. I reject one rule for every locked team, and a motivation story with no snap counts behind it.
- Terms: **usual share** = a starter's mean offensive snap share in the games he played before the last two weeks; **sits** = 0 offensive snaps; **ratio if he plays** = share / usual share.
- Method (M2): the chance a starter sits and his ratio when he plays, by (week, state, position), shrunk toward the state's all-position value. Rejected: a per-team or per-coach effect (one last week a season, too few).
- Evidence: leave-one-season-out, 2016 to 2025, intervals bootstrapped over games. Reference class: the usual share (today's price), and a position-only late-season discount with no state (does the STATE add anything?).
- States (M12, known before kickoff): from results of games before the week, with the NFL tiebreakers through strength of schedule. Beyond that the state is UNKNOWN. Search 12-24: nflseedR (https://github.com/nflverse/nflseedR) simulates with these tiebreakers, but it is R and has no clinch flag; no published snap-share model for Week 18 found (https://nbcsports.com/fantasy/football/news/nfl-week-18-team-motivation is coverage, not a method).
- Failure modes here: look-ahead (the week's own results, or a usual share that includes the rest weeks); injured players read as rested (drop injury Out / Doubtful, and require a recent appearance); a locked seed 1 pooled with a locked seed 6.
- Data: nflverse snaps, schedules with closing lines, injuries. Lack: opening lines (proxy: a rating fitted to earlier closing lines), coach intent.

## States (per team, before a week's games)
| State | Rule |
|---|---|
| OUT | misses the playoffs in every outcome |
| LOCKED_BYE | the same seed in every outcome, and that seed has a bye (1; 1 or 2 before 2020) |
| LOCKED | the same playoff seed in every outcome, no bye |
| BYE | not locked, and a bye seed is still possible ("playing for the bye") |
| ALIVE | everything else (a place or a seed still depends) |
| UNKNOWN | a tiebreak past strength of schedule decides it in some outcome |

Outcomes are win/loss for every unplayed regular-season game (no new ties). All of them when 12 or fewer games are open, otherwise 4,000 coin-flip samples (seed 20261224): a rare path can be missed, and the history print is the check.

## Who is a starter (one version, declared)
Games of that season before the last two weeks. Usual share: QB >= .80, RB >= .45, WR >= .60, TE >= .60; played in at least 2 of the last 4 of those weeks; not listed Out or Doubtful for an injury in the target week. One QB per team (most snaps).

## The pass rule (fixed now)
Rows: starters in the last two weeks, 2016 to 2025, UNKNOWN states dropped. Prediction = usual share x (1 - p_sit) x ratio, fitted on the other nine seasons. Score = squared error of the snap share. Pass needs BOTH, 95% interval over games wholly below zero (4,000 draws, seed 20261224):
1. ours minus usual share;
2. ours minus the position-only late-season discount.
The last week and the week before it are also reported apart. Pseudo-count 20. No other version is judged; any tried is listed.

## The line (descriptive only)
Ridge team ratings on earlier closing spreads and totals of the season give what the market would have said before this week's news. Report closing minus that, and result minus closing, by state.
