# Session Handoff — 2026-12-23T17:52Z

<!-- session-meta
task_id: W174.4
tier: MICRO
timestamp: 2026-12-23T17:52:00Z
commit: 0d14fca
one_line_summary: W174.4 resting seller of live NHL overs: judge +6.1c p 0.42, fit -15.7c; test closed, parked for R&D
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2 (verdicts issued)
gap_delta: one verdict issued, not passed (12_EXPLORATORY/nhl_overs_maker/RESULT_W174_4.md)
pattern_sweep: n/a (no defect on main fixed)
surface_delta: 0
-->

## RESULT
Source: `12_EXPLORATORY/nhl_overs_maker/RESULT_W174_4.md`, `results.json`. Worst / best place in line, ¢ a contract:

| set | 10 s | 60 s |
|---|---|---|
| judge | +5.7 / +5.5 | **+6.1** / +5.5 |
| fit | −15.6 / −13.0 | −15.7 / −13.2 |
| both | −5.2 / −3.8 | −4.9 / −3.9 |

- Dollars a night at $5 a game (worst, 60 s): judge +$0.42, fit −$0.12, both +$0.15.
- The block's bar (judge, worst, 60 s above zero) is met. The SPEC's test is not (p 0.42). Test closed (EXP-W174.4, parked for R&D).
- Bad night (both halves): median +$0.29, 1-in-20 −$2.93, worst 1% −$5.70. Only the $5 cap bounds it.
- Fills within 60 s after a goal: 187 of 719 (26%), −2.5¢ against −5.8¢ for the rest.
- Two June playoff games (fit) lose $47 uncapped on 64 contracts.
- Calls: 1,612 of 3,600.

## METHODS
Fixed quote rule, best and worst queue bounds, fit/judge by seed 1744, whole-game cluster bootstrap, betting test on capped dollars (rare large losses flatter a t-test: judge t = 1.93), pull moved +30/+60 s and removed.

LIBRARY: M8 - a half with no disaster game gives a tight, positive interval; report uncapped loss concentration and the other half beside it.

## TO RUN
Nothing. No demo quote is recommended.

## OPEN FOR THE WINDOW
- Whether to quote forward in demo anyway: the block leaves that to the window.
- I ran `pkill -f "pull.py <NHL_EVENTS path>"` to restart my pull; it also killed the W174.2 pull (same arguments). That session restarted it from cache within about 75 s; its cache files read cleanly. Stop processes by PID.

## NOT VERIFIED
- Goal wall times: only 27% have a jump print; no true clock source.
- Regular season 2025-26: about 69 worst-place fills before April.
- Real queue position; execution (GG-527).
- 2 truncated print pulls.
