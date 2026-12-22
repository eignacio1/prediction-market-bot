<!-- session-meta
task_id: W168.2
tier: STANDARD
timestamp: 2026-12-22T02:50:00Z
commit: see PR
one_line_summary: W168.2: board challenger rows can now be settled and scored forward; no rows settled or scored yet (ledger is box-only)
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P1
gap_delta: none yet (tooling only; the first counts and table come from the three box keys)
pattern_sweep: the settled copy covers the board challenger ledger (single and combo rows); the sport shadow ledgers already have their own settle steps and were not changed
surface_delta: +1 script, +1 report-only scorer, +3 box keys; 0 cron / service
-->

# W168.2 handoff — ledger v2 settlement and first forward score — 2026-12-21

**Built:** `scripts/board_ledger_settle.py` appends a settled copy (logged fields unchanged, plus `outcome`, `settled_at`, `settled_at_basis`,
`settlement_source`) to `exp_output/BOARD_CHALLENGER/settled/`. Idempotent. No result yet (open, void, unreachable, over the call cap) means no copy.
`12_EXPLORATORY/board_forward/forward_score.py` scores engine vs generic vs mid; `RESULT_W168_2.md` there fixes the population and method.

**Source:** the Kalshi market result through `pregame_shadow/kalshi_results.py`. The shadow ledgers do not share one source: NHL uses this, NBA uses
game finals with this as fallback, NFL and MLB join on scores. This is the only ticker-keyed one that covers every board family.

**Counts:** settled 0 / unsettled unknown. No ledger exists locally. **Forward table:** none yet, n = 0 in every family.
**Against 167.4:** not comparable until rows exist. The known differences are written in the result file (moneyline is not held out on logged rows;
horizon is whenever the runner ran).

**Keys TO RUN (after merge and box pull, outside 16Z-04Z, one per push):** `board_ledger_settle_run`, then `board_ledger_settle_read`, then
`board_forward_score_read`. The block asked for the read key only; the other two were added because a read key settles nothing and the score has to
run where the ledger is.

**Seals:** H-POOLED-1 spread and puck line games from 2026-12-14 are never requested and are dropped from the score (tested); period spreads too.
No arm or money figure is computed, so the router-v2 / leaf-map populations are not read.

**Delivery:** `prepush_check.py` CLEAN (1213 passed). The branch is stacked on PR #842 (`w167-land-all`, open), which holds the 167.4 files this
needs; merge #842 first or merge this and it lands too.

**Not verified:** nothing run against a real ledger or a live Kalshi response; box memory and run time under the key caps; whether any rows are on
the box (the runner is registered as never scheduled; 168.1 builds the engine runner). Markets old enough to be served only by Kalshi's
`/historical` route would stay unsettled.

**Window:** merge, then run the three keys.
**Your money:** no change, zero real money at risk.

**Your decision:** none needed.

**Worth knowing:** until the challenger runs on a schedule, there will be few or no rows to score.
