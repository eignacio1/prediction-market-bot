# W168.3 — DESK-WHEN and DESK-WHAT exploration rounds

vision_pillar: EXECUTION
gap_measure: E2 (paired deployment reads; theoretical replay, not fills)
gap_delta: DESK-WHEN and DESK-WHAT STATED -> EXPLORED. No change to E2 measured on fills.
surface_delta: +2 hand-run box keys (desk_explore_when_read, desk_explore_what_read); no cron or service.
pattern_sweep: none needed (no defect fixed).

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
- Box keys TO RUN. WHAT took 270 s locally and WHEN 147 s, about 150 MB peak.
- prepush_check: 9 failures in tests/test_run_t4_mlb_live.py in the batch run (before the final origin/main merge); the file passes on
  origin/main and on this branch run alone (218). Cause (batch order or environment) not found. prepush not re-run after the final merge.
