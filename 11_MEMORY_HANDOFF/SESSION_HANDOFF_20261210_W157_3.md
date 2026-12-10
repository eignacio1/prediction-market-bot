# SESSION HANDOFF W157.3 (2026-12-10) - E1 restated from demo records; earned-leaf taker question
<!-- session-meta
task_id: W157.3
tier: MICRO
timestamp: 2026-12-10T02:20:00Z
commit: 170bd6a
one_line_summary: W157.3: e1_restated_read built and fixture-tested (E1 per book x day from demo orders+fills; earned-leaf taker book read); NOT run, TO RUN after 04Z; PR 787 draft
gg_touched: GG-2073 (one line appended; stays OPEN)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E1, E3
gap_delta: none (instrument built, not run)
pattern_sweep: grepped demo order/fill readers for unauthenticated getters (W155.1 list stands); new reader authenticated for every demo call, test pins it; ledger-read guard hit once, fixed
surface_delta: 0 (allowlisted read-only box task, no cron/service)
-->


vision_pillar: EXECUTION (E1 / E3)
gap_measure: GG-2073 (demo fill stall): the instrument for E1 per book x day is built; the cause stays open
gap_delta: 0 closed, 0 opened (GG-2073 gets a W157.3 line)
surface_delta: +1 read-only box task `e1_restated_read` (RUNTIME_REGISTRY not needed: allowlisted task, not a cron/service), +1 script, +1 test file; memory cap 90M, streams
pattern_sweep: grepped every reader of demo orders/fills for unauthenticated getters (W155.1's list stands); the new reader uses the authenticated getter for every demo call and the unauthenticated one only for the labelled production quote; a test asserts every demo call is authenticated.

## Done (PR #787, draft, tests green locally: 38 passed incl. box_tasks and order_attribution)
- `scripts/e1_restated_read.py`: per book x UTC day since 11-06: placed / filled / cancelled / resting from `/portfolio/orders`; fill rows, taker rows, contracts, taker share from `/portfolio/fills`; each pull prints the venue's oldest row (unmeasured days named); LOCAL placed beside it. Earned leaf: local tally, its taker orders with venue status and fills, demo book NOW vs the PRODUCTION taker price on its tickers and on every open NFL spread market. One `E1_JSON:` line for the Thursday readback; `--from-result FILE` prints it offline.
- `12_EXPLORATORY/e1_restated/E1_RESTATED.md`: table of every published E1 number with source and instrument, and the dated note for Earl's qualification DRAFT.
- Fixture tests `tests/test_w157_3_e1_restated.py` (6): counts, taker share, authenticated-only demo calls, no-size -> "cannot fill now", size-through-limit, geometry, JSON round trip.

## NOT done: the answers
Nothing was run. This session has no demo credentials; the box does. So **E1 restated per book per day and the earned-leaf "can it fill" answer do not exist yet.** The only claims in the files are published numbers (labelled with source) and a labelled expectation: demo fills were 0 or 1 a day 12-04..12-08 across all books, so the leaf is expected to accrue few or no fills, which is not a measurement of the leaf.

## TO RUN
- `TO RUN: e1_restated_read` after 04Z, outside 16Z-04Z, one job alone, before the 12-10 18:30 PT readback. Then `python3 scripts/e1_restated_read.py --from-result 04_EXECUTION/BOX_TASKS/results/<ts>_e1_restated_read.md` for the JSON the readback prints, and fill the PENDING cells in E1_RESTATED.md and the qualification note.
- Run it twice a day apart before the draft says "placement B accrues zero fills".

## Not verified
- Orders endpoint horizon on demo (it drops old orders, W115.2): if it stops after 11-06, early days are unmeasured on that endpoint; the output says so. Not known until run.
- `/portfolio/orders` accepts `min_ts` and returns `taker_fill_count` / `fill_count_fp` as assumed (fields parsed tolerantly; fixture only). `/markets/{t}/orderbook` shape reused from demo_liquidity_read.
- The leaf's order price is the production far touch; whether the production touch is a good proxy for what the order path actually sent is read from the order row's `price_yes`, not re-derived.
- Peak RSS and the 700 s wall-clock budget on the box. Demo book NOW, not at submit (never recorded).
- PR #787 is NOT merged. CI run 1 failed only on the ledger whole-file-read guard (`from_result`); fixed in 170bd6a, guard test passes locally, CI re-run pending. Window: confirm green, merge, then run the box task. The generated nav lines / claim closure row were not written (generator refuses until the PR lands).
