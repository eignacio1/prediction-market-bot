# Session Handoff — 2026-12-23T06:09:28Z (W173.4)

<!-- session-meta
task_id: W173.4
tier: MICRO
timestamp: 2026-12-23T06:09:28Z
commit: 5feee33
one_line_summary: W173.4 entry schedule: post-then-take beats take-at-6h in 5 of 8 cells, pooled +0.50c worst bound (exploratory)
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E2
gap_delta: none
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT
906 router intents, 527 games, judge half, cents a contract against taking at 6 h, 90% game-clustered
(`12_EXPLORATORY/entry_policy/RESULT_W173_4.md`, `results.json`). Best / worst queue bound:

| Policy, pooled | best | worst |
|---|---|---|
| take 2 h or last minute | 0.21 | 0.21 |
| first spread 2c or less | 0.15 | 0.15 |
| post 6 h | 1.52 | 0.49 |
| post 2 h | 1.56 | 0.50 |

By sport, post 2 h / post 6 h worst: NBA 0.74 / 0.66, NFL 0.47 / 0.45, NHL 0.15 / 0.26.

Schedule (worst-bound winners): NBA team total post 6 h +0.69; NBA total wait for spread 2c or less +0.38; NFL team total post 6 h +0.59;
NFL total post 2 h +0.49; NHL puck line post 6 h +0.33. NBA spread, NFL spread, NHL total: no winner, take at 6 h.

Route changes, re-run at 2 h: 75-87% same side. At the last minute: 30-43% same, 39-59% no bet, 6-18% flipped.

Calls used: 2,400 of 2,400.

## METHODS
M3 (price against 6 h mid, markouts, queue bounds), M5 (paired policies), M4 (choose
first half, judge once, BH). Checked: game clustering; no volume selection; sealed rows out; no outcome read.

LIBRARY: M3 - give post-then-take a take-at-fallback-time control; saving here was about 0.5c worst, 1.5c best; re-run the route before taking.

## TO RUN
Nothing on the box.

## OPEN FOR THE WINDOW
- DRAFT forward test: post-then-take against take-at-6h on the five cells, demo orders, router re-run before the fallback.
- Pre-12-23, H-DESK-LATE-1 cells saved +0.25c, +0.65c, -0.18c, far below W172.4's about 4c. Exploratory; prereg unchanged.
- Add-in: the expert sheet is in SPEC.md, committed after scoring; nothing was rescored.

## NOT VERIFIED
 Expert's first rejection: no take-at-fallback-time control, so post saving mixes resting and waiting.
No orders; candle quotes carry no size; queue place unknown; leaf map fit dates may overlap these games; engine probability not supplied;
target was 1,200 intents, got 906; arms unbalanced; why the saving is smaller than W172.4's was not checked.
