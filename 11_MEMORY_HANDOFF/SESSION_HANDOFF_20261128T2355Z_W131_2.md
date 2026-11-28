<!-- session-meta
task_id: W131.2
tier: STANDARD
timestamp: 2026-11-28T23:55:00Z
commit: ab772a2
one_line_summary: W131.2: box memory fix shipped (PR #609, streamed whole-file loads); NOT verified on the box; 0 of 5 installs filed (memory not GREEN)
gg_touched: GG-2014 (corrected, still OPEN), GG-2015 (new)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: none moved (PLUMBING: box memory)
gap_measure: MemAvailable at NBA peak, OOM kills/24h, SURFACE BUDGET colour
gap_delta: none measured yet; 11-28 23:29Z read was 131 MB free, 39 OOM kills/24h, budget RED
pattern_sweep: whole-file read_text().splitlines() loads: fixed in ledger.py, demo_fill_policy.pending_cancels, arm_orders/ride_orders/props_arm_orders (order-log readers). Not swept: other scripts/ readers (not measured).
surface_delta: 0
-->
# Handoff W131.2 - memory fix merged, verification waits for the next NBA slate

**Before (box_memory_read 20261128T232900Z):** 131 MB free, 39 OOM kills in 24 h. Budget RED (health: only `mlb_board_arm_date`, which clears on the mlb_board install; combo RFQ silent).
**After:** not measured. The fix is merged (#609, ab772a2) but `deploy_truth_read` (pushed after merge) had no result when this handoff was written, so the box pulling it is NOT verified.

**Fixed:** streamed loads in `CellLedger._load`, `pending_cancels` (swept every 10 s), and the arm/ride/props order-log readers. Same semantics, no row or order change; 4 new tests plus 225 existing passed locally. `box_memory_read` now counts interpreters only and adds OOM timestamps and state-file sizes. Why it was big (hypothesis, sizes not measured): the pregame shadow and sweeper each held whole logs as text plus a line list on a 1 GB box. No cap or cron frequency changed, so no derivation was needed.
**Corrected:** GG-2014 text (wrappers are not copies; sweeper already had a flock).
**Merged past a red test:** CI `test` failed on two NBA seat/tension tests unrelated to the diff (GG-2015); merged on the operator's go-ahead.

**Combo arms (W126.4 shadow, W130.3 RFQ demo):** not diagnosed; RFQ silent since 11-26 18:18Z, OOM suspected, unverified.
**Installs:** props_arm_orders, nhl_inplay, data_offload, archive_dense, mlb_board: NOT filed (no result stems). Reason: step 4 is not GREEN. Approval of 11-25 20:42 PT stands. mlb_board_install must run by 2027-03-18.

**Next window:** (1) read the deploy_truth_read result; (2) after a full NBA slate re-run box_memory_read, budget_read, silent_arms_read; GREEN = MemAvailable >= 250 MB at peak, 0 OOM kills/24h, budget GREEN; (3) find why the combo RFQ is silent; (4) if GREEN, the five installs one at a time, then the registry-flip PR; if not, write numbers into GG-2014 (if still low, the streamed loads were not the main cause; look at `nba_engine.live` and the state-file sizes section).
**Not verified:** deploy of #609; any memory change; combo arm rows; state-file sizes on the box.
