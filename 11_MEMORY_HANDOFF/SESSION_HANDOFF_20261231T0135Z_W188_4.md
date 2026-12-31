# Session Handoff — 2026-12-31T01:35:13Z

<!-- session-meta
task_id: W188.4
tier: STANDARD
timestamp: 2026-12-31T01:35:13Z
commit: f7042e5c
one_line_summary: W188.4 NBA stars: average fixed where the team has room (OFF); 25+ tail bar failed, 29.4% drawn v 36.5% happened
gg_touched: GG-2221, GG-2222
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4
gap_delta: stars' points squared miss 60.044 to 59.636 with the switch on, 2026-27 to 12-27 (nba_stars_188/JUDGE_2027.txt); nothing running changed
pattern_sweep: fixed-team-total split checked in hockey (adds up by construction, made-up team) and football (16 of 32 teams scaled for carries, upper bound; not fixed) - nba_stars_188/ACROSS.txt
surface_delta: 0
travelled: NBA points, PRA, threes rows and two-man pairs in games with room; 12-28 slate 111 engine prices move 0.1c+, 0 choices; next, team minutes adding to 240
-->

PR #993 (branch session/20261230T230445Z-w188-4-nba-stars). Full record: 12_EXPLORATORY/nba_stars_188/RESULT_W188_4.md.

## RESULT
- Cause confirmed on 2024-25 (CAUSE.txt): stars drawn minus priced -0.22 at load up to 0.90, -1.06 at 0.97-1.05, -3.12 above 1.05.
- 2026-27 to 12-27, second look (JUDGE_2027.txt): points squared miss, all 34.107 to 34.056 [-0.072, -0.029]; stars 60.044 to 59.636 [-0.548, -0.268]; rebounds, assists, threes unchanged.
- Stars' 25+: happened 36.5, drawn 29.0 to 29.4. **Bar failed.** Average within 0.3 with room, no stat worse, memory: passed.
- Slate 12-28 (SLATE.txt): 1,556 rows, 111 engine prices move 0.1c+; pairs 14 of 36 move 0.1c+, 3 by 1c+, max 1.72c; 0 arm, side or route changes. 6 of 8 teams full.
- Peak memory, 12 games: 216.8 MB off, 217.2 on.

## METHODS
One weight per man solved so his drawn mean is his price (M2); rebounds, assists and random stream taken from an unsolved twin draw so they match off. Wider spread tried and removed: it does not move 25+ (WIDTH.txt). Judge by game, 90% interval (M10).
LIBRARY: M2 - widening a skewed count draw at a fixed mean does not move the 25+ rate; fix the mean. Before judging a split of a team total, check the roster's expected minutes add to 240.

## TO RUN
None. No box key, no install.

## OPEN FOR THE WINDOW
- Turning on: PM_NBA_SOLVE_POINTS=on in deploy/board_switches_184.env (needs PM_NBA_TRIM_CENTRE for the stamp).
- GG-2221 is the next fix. GG-2200 stays open.
- The session scan shows MAC STORAGE RED (18 copies); disk 28 GB free at this close.

## NOT VERIFIED
No game after 12-27. Box memory. Slate used the 12-21 team table. Judge uses stand-in team draws and the men who played. 120 tests of modules reading a changed file were cut by prepush. Two tests fail on origin/main too (GG-2222).
I pushed and opened the PR before writing this handoff, so this block has two pushes, not one.
