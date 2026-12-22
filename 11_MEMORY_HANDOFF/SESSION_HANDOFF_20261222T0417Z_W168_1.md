<!-- session-meta
task_id: W168.1
tier: STANDARD
timestamp: 2026-12-22T04:17:00Z
commit: see PR
one_line_summary: one daily runner for the NFL/NBA/NHL draws producer + board challenger, install path built and NOT installed; GG-2164/2165 fixed locally; NBA producer fails on the box (GG-2166).
gg_touched: GG-2164, GG-2165 (RESOLVED, local), GG-2166 (new, OPEN HIGH)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: D6 cells wired; board rows per slate per sport
gap_delta: none on the box yet (not installed); local run 638 rows (NFL 192, NBA 6, NHL 440)
pattern_sweep: tip_utc stamped on the shared finalize path for every sport; NFL player keys fixed in the NFL producer (NBA/NHL draws already priced their players); older registry text "never scheduled" updated in both entries
surface_delta: +1 paused registry component, +3 box keys, 0 running
-->
# W168.1 handoff: board engine runner

## Built (switches nothing on)
- `scripts/run_board_engines.py`: per sport, quotes pass, producer (next slate), challenger on that slate. Each step is its own process
  under big_lock, a 250 MB memory-room wait and its own MemoryMax (quotes 150, produce 300, challenge 200). A failed quote pass is
  counted and the sport goes on; a failed producer or challenger ends that sport. No retries. Log: `exp_output/BOARD_ENGINES/RUNS.jsonl`.
- `deploy/cron.board_engines`, `scripts/board_engines_install.py` (install / uninstall / readback), registry entry `paused`,
  box keys `board_engines_install`, `board_engines_install_readback`, `board_engines_read`. No uninstall box key.
- GG-2164: NFL draws keyed by Kalshi code. GG-2165: `tip_utc` stamped for every sport.
- NFL roster is built in 16 chunks (same output as the whole-frame build): producer peak went from about 434 MB to 226 MB.

## Measured on the Mac (2026-12-22 about 04:14Z, next slate of each sport, all ok, 106 s in total)
| sport | step | peak MB | seconds | result |
|---|---|---|---|---|
| NFL | quotes | 47 | 16.0 | |
| NFL | produce | 226 | 22.4 | 1 game (26DEC24HOUPHI; 3 no_tip) |
| NFL | challenge | 83 | 10.8 | 192 rows, 140 engine priced, 140 anchored |
| NBA | quotes | 40 | 9.4 | |
| NBA | produce | 207 | 4.8 | 3 games (17 no_tip) |
| NBA | challenge | 81 | 10.1 | 6 rows, 6 priced, 6 anchored |
| NHL | quotes | 34 | 5.1 | |
| NHL | produce | 162 | 11.4 | 11 games |
| NHL | challenge | 87 | 16.2 | 440 rows, all priced and anchored |

The quotes steps ran through a keyless public-read shim in a scratch copy, not the real archiver with the venue key.
An earlier pass the same evening gave NFL 276 rows (209 priced); row counts move with what is quoted at the time.

## Schedule: 0 11 * * * (11:00Z)
- Outside 16Z-04Z and the 00Z-07Z gate hours, so it takes no memory from the hours the gate (>=280 MB free) reads.
- Band arithmetic from an 11:00Z run: a tip at 23:00Z or later is 12 h or more out (T1); 15:00-19:00Z tips are T2; 11:15-12:00Z are T3.
  NHL and NBA evening slates and NFL night games get T1; NFL Sunday 18:00Z gets T2.
- **Not met for every tip:** tips before 15:00Z and between 19:00Z and 23:00Z (NFL Sunday 21:05 / 21:25Z, weekend NBA / NHL
  afternoons) get rows but no band. One daily run cannot cover the gaps between bands; a second run would.
- Memory: steps run one at a time, so the peak is the largest step (226 MB here) under a 300 MB cap. The 11Z-hour minima on the box
  over 12-04..12-18 were 268-325 MB, traced to `demo_fill_forward_report.py` from about 11:25Z (`20261219T041441Z_mem_sample_read`).
  The run took under 2 min here, well before that. `run_mlb_paper_trading` is also scheduled at 11:00; its memory was not measured.
- Player props are not archived before 17Z and NBA / NHL not at all at 11Z, hence the runner's own quote pass for all three sports.

## Box keys TO RUN (in this order, after merge)
1. `board_engines_install` (operator approved by name 12-21 18:36 PT; DECISION_LOG)
2. `board_engines_install_readback`
3. `board_engines_read` (empty until the first 11:00Z run)

The approval asks for measured peak memory and time (above), the schedule (above) and memory green. Memory green was not checked here.
NBA will log a failed step each day until GG-2166 is fixed.

## Box evidence that exists
- `20261222T040826Z_board_draws_nhl_dry` / `040930Z` scratch run: NHL 11 of 11 games, peak about 166-170 MB.
- `20261222T040659Z_board_draws_scratch_run`: NBA 0 of 3 (GG-2166).

## Not verified
- Anything of the runner on the box: Linux memory and time, the systemd wrapping, the real archiver with its key.
- NFL producer and challenger on the box with these fixes (an earlier box NFL dry run had `no_ladder`).
- Why NBA gives only 6 board rows this far out.
- Disk growth: about 1.7-1.9 MB of board ledger per run; I did not confirm that any retention job covers it.

## Strategic Decisions This Session
| decision | status |
|---|---|
| Own quote pass; one 11:00Z run; band gaps accepted | window judgment, DECISION_LOG W168.1 |

## Close-out
- Paper bet count: not re-checked.
- Merge: **not merged**. The wave's common rules leave landing to the window; CI `test` was still running at close-out.
- Unlanded on origin at 04:34Z besides this branch: 19 (wave 167/168 branches, w160-3, w165-4, w166-2/3/4, w166-5, w150-1, w152-3, w153-5, data/nba-injury-reports). Some may have landed under other SHAs; not checked. None merged here.
- CLAUDE.md "Right now" reads RED (33 days old); not regenerated (window's wave-close line).
- **One thing pending:** land #846, then `board_engines_install`.
- **Resume:** `gh pr checks 846`, then read this file.
