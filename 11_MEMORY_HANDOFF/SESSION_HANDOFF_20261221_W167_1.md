<!-- session-meta
task_id: W167.1
tier: STANDARD
timestamp: 2026-12-22T01:05:57Z
commit: see PR
one_line_summary: Engine-routed demo order stream (source engine_v1) built OFF; H-ENGINE-ORDERS-1 pre-registered; frozen populations excluded by log and book; no order placed, replay not yet run on box rows.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E1-E3 for a new engine_v1 stream
gap_delta: none yet (built off: 0 orders, 0 fills)
pattern_sweep: every reader of orders.jsonl / arm_orders paths in scripts, src, 12_EXPLORATORY, .claude, deploy names its path; none globs, so none picks up the engine log
surface_delta: 0 running (1 paused cron entry, 6 box keys)
-->
# W167.1 handoff: engine-routed demo order stream

**Built, OFF. Nothing installed, no order placed.**

## Replay counts per family x arm
**None yet: TO RUN.** The replay ran only on this Mac, which has no board challenger ledger (`ledger_present false`). The box's last
scratch challenger run (20261219T040943Z) wrote 0 rows, and the producer and challenger are paused in the registry, so the box
replay will likely read empty too (inferred, not verified).

## Exclusion proof per frozen test
PREREG section 5; fixtures in `tests/test_w167_1_engine_orders.py`.
- H-POOLED-1, LEAF-MAP-FWD, LEAF-MAP-V2-FWD / router-v2: read shadow ledgers only.
- H-EXEC-4, H-EXEC-5: read `logs/arm_orders/orders.jsonl`; the stream writes its own log and book.
- H-DEMO-BOOK-EXEC-1 (draft, not frozen): its reader skips the engine log, but its prose says "every order" priced off the demo book.
  **Window: add `source != engine_v1` when freezing it.**
- No family had to be left out.

## PREREG
`12_EXPLORATORY/engine_orders/PREREG.md` (committed before any order; not frozen). n_max 210 games with a fill per family x arm,
looks 53/105/158/210. NFL cannot pass look 1 this season. Look scorer: `scripts/engine_orders_score.py` (tested on fixtures only). It scores nothing until the PREREG's
"Population start (UTC)" line is filled in.

## TO RUN (window; keys exist on main only after merge; 04Z-16Z, one per push)
1. `engine_orders_replay_read` (counts only, no outcome field).
2. `engine_arm_orders_install` (approved by name, DECISION_LOG 2026-12-22; after the PREREG is frozen, memory green), then
   `engine_arm_orders_install_readback` and `engine_arm_orders_read`. Flip the registry entry to live with an alarm.
3. At freeze and switch-on: write the later of the two on the PREREG's "Population start (UTC)" line.
4. `engine_orders_score_read` (E1 per cell, stream-wide E3; E2 only at an opened look).
5. Families: set `PM_ENGINE_ORDER_FAMILIES` (series tickers or market types) from 167.4's route table, e.g. a line in
   `deploy/demo_fill.env`. Until then, and until the board challenger is scheduled, the installed line places nothing.

## Close-out
- Strategic decisions: none new (the W167.1 DECISION_LOG row stands).
- Merge: **MERGED: NO**, PR #839 is the window's to merge (Hard Rule 17). Pre-push CLEAN, 1190 passed.
- TODO_NEXT / MEMORY_BANK / PLAN not touched (not this block's files). G6 bet count not re-checked.
- Pending first: merge #839, run `engine_orders_replay_read`.
- Resume: `git checkout session/20261222T004355Z-w167-1-engine-orders`, read this file and the PREREG.

## Limits to know
- d6_read does not count engine orders (separate log). The Live Terminal on main already reads this log (`ORDER_STREAMS` in `scripts/web_dashboard.py`).
- The other-stream skip is one-way: the game-arm or props cron can still order a market after this stream did.

## Not verified
Box replay counts; the scorer against real demo fills; any order or fill against the demo host; the installer on the real crontab; self-cross behaviour on the demo book;
cron line runtime on the box.
