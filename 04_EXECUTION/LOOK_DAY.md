# LOOK DAY: engine-cell second looks due in the next three weeks (W157.1, 2026-12-10)

*Last reviewed: 2026-12-10. Beside `PROOF_CALENDAR.md` (generated from the box read of 2026-12-05T22:20Z; its dates are when to LOOK, not a forecast of a result, and move with each regeneration: re-run `proof_calendar_read` + `scripts/proof_calendar.py --input` before relying on a date). Nothing here is built: the calibration engine already does every step below. No score is read, quoted or implied before a cell's judged n.*

## The 13 looks (12-09 to 12-30, from the calendar as it lists them)

> **2026-12-22: all 13 looks below have been read** (`04_EXECUTION/LOOKS_READ.json`; result `20261222T215033Z_first_look_verdicts_read` in `BOX_TASKS/results/`). The table is history, kept as written; do not queue these again. Manifests are box-written under `exp_output/CALIBRATION/release_manifests/`. The next look for each cell is what `scripts/forward_look_ledger.py` prints.

| Date (projected) | Cell | Policy | Rows / judged at 12-05 | Look at judged n | 80% window | Frozen manifest the engine writes |
|---|---|---|---|---|---|---|
| 2026-12-15 | `NFL_NFL_MONEYLINE_T1` | NFL, EXP-037 | 1540 rows / 131 judged | 150 (19 left) | 2026-12-13 to 2026-12-17 | `release_manifests/NFL_NFL_MONEYLINE_T1.look150.json` |
| 2026-12-15 | `NFL_NFL_MONEYLINE_T2` | NFL, EXP-037 | 1046 rows / 131 judged | 150 (19 left) | 2026-12-13 to 2026-12-17 | `release_manifests/NFL_NFL_MONEYLINE_T2.look150.json` |
| 2026-12-15 | `NFL_NFL_SPREAD_T1` | NFL, EXP-037 | 19233 rows / 131 judged | 150 (19 left) | 2026-12-13 to 2026-12-17 | `release_manifests/NFL_NFL_SPREAD_T1.look150.json` |
| 2026-12-15 | `NFL_NFL_SPREAD_T2` | NFL, EXP-037 | 13329 rows / 131 judged | 150 (19 left) | 2026-12-13 to 2026-12-17 | `release_manifests/NFL_NFL_SPREAD_T2.look150.json` |
| 2026-12-15 | `NFL_NFL_TEAM_TOTAL_T1` | NFL, EXP-037 | 19116 rows / 131 judged | 150 (19 left) | 2026-12-13 to 2026-12-17 | `release_manifests/NFL_NFL_TEAM_TOTAL_T1.look150.json` |
| 2026-12-15 | `NFL_NFL_TEAM_TOTAL_T2` | NFL, EXP-037 | 13650 rows / 131 judged | 150 (19 left) | 2026-12-13 to 2026-12-17 | `release_manifests/NFL_NFL_TEAM_TOTAL_T2.look150.json` |
| 2026-12-16 | `NBA_NBA_GAME_TOTAL_T1` | NBA, EXP-038 | 24792 rows / 323 judged | 400 (77 left) | 2026-12-15 to 2026-12-18 | `release_manifests/NBA_NBA_GAME_TOTAL_T1.look400.json` |
| 2026-12-16 | `NFL_NFL_MONEYLINE_T3` | NFL, EXP-037 | 1088 rows / 129 judged | 150 (21 left) | 2026-12-14 to 2026-12-19 | `release_manifests/NFL_NFL_MONEYLINE_T3.look150.json` |
| 2026-12-17 | `NBA_NBA_TEAM_TOTAL_T1` | NBA, EXP-038 | 30328 rows / 322 judged | 400 (78 left) | 2026-12-15 to 2026-12-18 | `release_manifests/NBA_NBA_TEAM_TOTAL_T1.look400.json` |
| 2026-12-17 | `NFL_NFL_SPREAD_T3` | NFL, EXP-037 | 13259 rows / 127 judged | 150 (23 left) | 2026-12-15 to 2026-12-20 | `release_manifests/NFL_NFL_SPREAD_T3.look150.json` |
| 2026-12-20 | `NFL_NFL_GAME_TOTAL_T3` | NFL, EXP-037 | 9462 rows / 120 judged | 150 (30 left) | 2026-12-17 to 2026-12-25 | `release_manifests/NFL_NFL_GAME_TOTAL_T3.look150.json` |
| 2026-12-20 | `NFL_NFL_TEAM_TOTAL_T3` | NFL, EXP-037 | 12869 rows / 120 judged | 150 (30 left) | 2026-12-17 to 2026-12-25 | `release_manifests/NFL_NFL_TEAM_TOTAL_T3.look150.json` |
| 2026-12-27 | `NFLQB_NFL_MONEYLINE_T1` | NFLQB C2 vs mid, EXP-037 rule | 1340 rows / 106 judged | 150 (44 left) | 2026-12-22 to 2027-01-01 | `release_manifests/NFLQB_NFL_MONEYLINE_T1.look150.json` |

Not on this list, on purpose: NFL GAME_TOTAL T1/T2 (hypothesis closed at the first look, EXP-037), NBA game cells T2/T3 and every NBA moneyline / spread cell (closed at their first look), NBA player points (no accrual in the trailing 14 days; 800 player-games), NHL (2,500 games; not reachable on the published schedule), MLB (judged games begin 2027-03-01). NFL regular season ends 2027-01-10 (EXP-041 s.4), so a cell whose window runs past 12-25 can slip past the calendar's date on a bye week.

## How each look is read (same for all 13)

- **What reads it:** `src/prediction_market_bot/pregame_shadow/calibration_engine.py` (`PREREG` policy table: NFL and NFLQB looks (60, 150); NBA looks (150, 400)). Its daily cron (`49 13 * * *`, `scripts/calibration_engine.py`) writes the write-once manifest `exp_output/CALIBRATION/release_manifests/<cell>.look<n>.json` the day the cell's judged n reaches the look, then `engine_<UTC>.json`. A look scores exactly the games named in its manifest, forever (late-settling games never change it).
- **Box task the window runs:** `first_look_verdicts_read` (read-only; prints the released verdicts from the latest `engine_*.json`; never re-scores, never reads a ledger). A light read of one saved JSON.
- **The line the window reads:** the cell's row `<cell> | <n> | <d-Brier vs market [95% CI]> | <d-Brier vs climatology [95% CI]> | <verdict> | <next look>` with **n = 150 (NFL, NFLQB) or 400 (NBA)**, and its detail line `- <cell>: rule: ...; look 150|400, digest ..., frozen=...`. If the row says `look 60` (NFL, NFLQB) or `look 150` (NBA), it is still the first look: the second look has not been released yet. Before logging a verdict, check the manifest digest, that the manifest names exactly 150 (or 400) games, and that cells below their n are still sealed (`04_EXECUTION/NFL_FIRST_LOOK_RUNBOOK.md`). Log the label in DECISION_LOG as the engine printed it; do not recompute.
- **What the label tests:** the model's probability against the market's (delta Brier vs the Kalshi mid, game-clustered 95% interval, plus E_net under both fee candidates). In the tree that is the **entry rule of the model-disagreement fade** (`model_p > market + vig`), nothing more. It is not the verdict on a market, and it does not choose between arms: the router picks the arm per leaf from held-out net after costs (LEAF-MAP-FWD, router v2).

## Each outcome as a routing result, per arm

Engine rules: NFL and NFLQB use the EXP-037 rule (RULED_OUT if the interval's upper bound is below 0; CANDIDATE-PENDING-CAPACITY if the lower bound is above 0 and E_net > 0 under both fees; otherwise SHADOW). NBA uses EXP-038: the same, plus UNRESOLVED when the interval still spans 0 after the second look (400), "never decided by judgement". Routing reading is the engine's own `routing_for()`.

| Label at the second look | Model-disagreement fade (the hypothesis tested) | RIDE / FADE (market) / MOMENTUM / POT_OF_GOLD / NO_BET | Cell |
|---|---|---|---|
| RULED_OUT | hypothesis closed (EXP-037 or EXP-038, parked for R&D): in this cell the model's probability does not enter as the fade's entry rule | every arm stays open; the per-leaf routing is untouched | stays SHADOW, keeps logging |
| CANDIDATE-PENDING-CAPACITY | label only; opens nothing by itself. Capacity and the operator decide. The leaf-level question (does a tested split on the model's disagreement net above zero per leaf, held out) stays with the tree | unchanged | stays SHADOW |
| SHADOW (interval spans 0, or it excludes 0 but E_net <= 0 under a fee candidate) | no hypothesis closed; the cell has no further look pre-registered after 150 (NFL, NFLQB), so the question stays open at the n reached, not answered | unchanged | stays SHADOW, keeps logging |
| UNRESOLVED (NBA only, at 400) | no hypothesis closed and none opened; never decided by judgement. Any further test is a new pre-registration, pooled across leaves (B-198) | unchanged | stays SHADOW |

A losing look closes that test only (operator 11-11 16:51 PT); no cell, market or arm closes. The words "no edge" and "beats the market" are not used for any of these outcomes.

**Flag for the window (not resolved here).** The frozen routing addenda (`EXP037_NFL_..._ADDENDUM_W111_1_ROUTING_2026-11-12.md`, and its NBA twin) say a RULED_OUT look "closes the FADE arm for that cell only (provisional)". The engine's `routing_for()` (`closed_arms: []`) and DOCTRINE say no arm closes, only the hypothesis. They disagree in words; the code and DOCTRINE agree, and DOCTRINE wins. The frozen addenda are not edited. If a second look comes back RULED_OUT, read it by the engine's wording and surface the addendum's line to Earl as a documentation conflict, not a decision.

## Not verified

- The calendar dates are projections from the 12-05 read (judged-n accrual over the trailing 14 days, real season windows); the true day is when the cron's judged n first reaches 150 or 400. Not re-read on the box this session.
- That the cron has run on every one of these days (staleness is a Surface Budget alarm at 30 h): not read this session.
