# Session Handoff — 2026-12-04T18:15Z (W142.6 close)

<!-- session-meta
task_id: W142.6
tier: STANDARD
timestamp: 2026-12-04T18:15:00Z
commit: a08922e
one_line_summary: W142.6: NFL T5 in-play on API-Sports scoreboard merged (#701), flag-gated, 56/100 calls Sunday; T4 no fit; no rows yet
gg_touched: GG-2037 (updated, stays OPEN)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B1, B3 (NFL T5)
gap_delta: none — the four T5 cells stay NOT_IMPLEMENTED until the window flips PM_NFL_INPLAY_SOURCE and PM_NFL_INPLAY_TIMER (no row can exist yet)
pattern_sweep: Budget/Client caps and host made class attributes in nba_apisports.py; grep SOFT_CAP/HARD_CAP/Budget( across src scripts tests: only nba_apisports and nfl_apisports consume them. Whole-file-read guard and DATA_SOURCES host guard each caught the new code; both fixed.
surface_delta: 0 (no new cron; nfl_inplay cron calls the new path only when PM_NFL_INPLAY_SOURCE=apisports; DATA_SOURCES.toml +1 host)
-->

**Detail (fit numbers, cadence, go-live steps, what was NOT verified):** `11_MEMORY_HANDOFF/SESSION_HANDOFF_20261204_W142_6.md`.

## Strategic Decisions This Session
| Decision | Rationale | Reference | Owner |
|---|---|---|---|
| T5 only; drive term off; nflverse line; no price until timer unit declared; cells not flipped | Payload has no possession; unit unseen live | DECISION_LOG W142.6, EXP-NFLINPLAY-002 | Window |

## What changed
- New `nfl_apisports.py`, flag path in `run_nfl_inplay_shadow.py`, pre-reg + hypothesis row, registry/DATA_SOURCES entries. Merged #701 (CI green); box has it (checked 18:13Z). Nothing switched on.

## One thing pending
Sunday 12-06 before 13:00 ET: set PM_NFL_INPLAY_SOURCE=apisports on the nfl_inplay cron (timer unset), read the capture after the first Q4, then set PM_NFL_INPLAY_TIMER and promote the four T5 cells together.

## Resume
`scripts/session_end_timer.sh` n/a. Read the detail handoff above, then `ssh prediction-market-vps 'tail data/shadow/nfl_inplay/apisports_capture.jsonl'` after 12-06 games.
