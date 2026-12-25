# Session Handoff — 2026-12-25T06:00Z

<!-- session-meta
task_id: W179.3
tier: STANDARD
timestamp: 2026-12-25T06:00:00Z
commit: 9b21f3e
one_line_summary: W179.3: NHL price faded as teams evened out; form plus absences passes, gap to Kalshi 0.388 to 0.354 goals (off)
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NHL engine stage)
gap_delta: NHL distance to Kalshi 0.388 -> 0.354 goals of margin, 2025-26 (12_EXPLORATORY/nhl_price_179/AS_PRICED.md); switch OFF, nothing running changed
pattern_sweep: exploratory write fence: two .to_pickle caches (form.py, slide.py), both removed; test_exploratory_isolation passes over the tree
surface_delta: 0 running (new read-only box task and an OFF switch; no cron or service)
-->

PR: https://github.com/eignacio1/prediction-market-bot/pull/926

## RESULT
Source: `12_EXPLORATORY/nhl_price_179/RESULT_W179_3.md`.
- **Why it faded:** hockey teams got more even from 2022-23 to 2025-26, so even a team-strength model fitted to each season had far less to find; our coefficients and inputs did not get worse.
- Slide +.0239. League evenness +.0314; aging coefficients -.0033; inputs -.0042; market comparison unanswerable (one season).
- Judged version: margin squared error -.0807 [-.1215,-.0403], total log loss -.0017 [-.0033,-.0002], 4/4 seasons. PASS.
- **Distance to Kalshi before and after: 0.388 to 0.354 goals.**
- **The five biggest things our price still misses, in order, with sizes** (goals per sd, share of gap, t): same team missed again +.201, .33, 25.8; tonight's starter minus previous +.132, .14, 15.5; last season's goal margin +.127, .13, 12.6; who is out, left over -.102, .08, -11.7; our margin late in season -.088, .06, -8.7.
- Starter-swap build: failed on results (+.0011 [-.0057,+.0075]); hypothesis closed (W179.3 starter swap, parked for R&D).

## METHODS
Leave-one-season-out, dates resampled together (4,000 draws, seed 20261224), results beside the Kalshi ruler; Kalshi never an input. Weakness: the "best model of each season" knows team results only, and our engine beats it in the last two seasons.
LIBRARY: Toolbox - a flat-guess yardstick moves with league evenness; check against a per-season ceiling before blaming a model.

## TO RUN
1. `nhl_team_form_box_check` (after merge, outside 16Z-04Z): proves the box holds what the switch reads. No install.

## OPEN FOR THE WINDOW
- Turning on PM_NHL_TEAM_FORM is the operator's call.
- Next hockey work: totals and the starter change; totals and puck line have no Kalshi price yet.
- I pushed before writing this handoff, so the branch took a second push.

## NOT VERIFIED
- The box has not run it.
- No past injury reports: live "out" is Muse-listed, the study's was missed last game and this one. Muse injury names and status words unseen.
- The form lead was first seen on these same seasons.
- prepush cut 64 tests of modules that read a changed file.
