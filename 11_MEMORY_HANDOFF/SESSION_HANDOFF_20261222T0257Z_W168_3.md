# W168.3 — DESK-WHEN and DESK-WHAT exploration rounds

<!-- session-meta
task_id: W168.3
tier: STANDARD
timestamp: 2026-12-22T04:15:00Z
commit: 934ba24
one_line_summary: W168.3 DESK-WHEN and DESK-WHAT explored (EXPLORATORY); PR #843 open, two box keys still to run.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E2 (paired deployment reads; theoretical replay, not fills)
gap_delta: none on fills; DESK-WHEN and DESK-WHAT STATED -> EXPLORED (HYPOTHESIS_DOCTRINE II.10)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 running components; +2 hand-run box keys (desk_explore_when_read, desk_explore_what_read)
-->

## Shortlists (EXPLORATORY, ranked at the top of each file)
- 12_EXPLORATORY/research_desk/rounds/20261222_DESK-WHEN.md: 7 of 115 cells survive BH. Waiting to under 2 h: MLB team total ride,
  NBA team total fade and ride, NFL team total ride, MLB run line ride. Waiting to 6-24 h: NFL game total ride, NFL team total ride
  (both still net negative). Move-triggered entry: none.
- .../20261222_DESK-WHAT.md: 0 of 32 cells survive.

## Missing fields
News windows; props (no settled prop rows outside the seal); combos; book-depth liquidity tier.

## Not verified
- Baseline net is in-sample for the frozen leaf map; read paired differences only.
- WHEN drops markets with no later quote in the bucket (unknown), so it is conditional on the market still being quoted. MLB cells have 19 games.
- Replay at the touch, no fills. Rows copied read-only from the box 12-22 ~02:40Z and run locally.
- Box keys TO RUN (about 150 MB peak).
- prepush_check: guards ok; 9 failures in tests/test_run_t4_mlb_live.py are PRE-EXISTING: running tests/test_golden_replay.py first
  reproduces them on origin/main (97c803f). Leak not traced, no GG number. prepush not re-run after the final merge;

## Strategic decisions
None — implementation-only session.

## One thing pending
Merge PR #843, then run the two box keys.

## Resume
`gh pr view 843`

Close-out incomplete: PR #843 not merged; generator and closure row skipped (the landed gate needs a clean prepush; 9 pre-existing failures block it).
