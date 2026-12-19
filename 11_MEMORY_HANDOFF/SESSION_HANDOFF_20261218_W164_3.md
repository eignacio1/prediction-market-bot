<!-- session-meta
task_id: W164.3
tier: STANDARD
timestamp: 2026-12-18T23:30:00Z
commit: e526a90
one_line_summary: W164.3: batch-candle defect fixed at source, overnight resumable props collector + score as two box keys; nothing collected or re-scored yet
gg_touched: GG-2156 (opened)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF (P1: sample size behind 163.2's props result)
gap_measure: PROOF - scoring games behind the NFL props shape result (30 today); the keys are built, the number moves after the box run
gap_delta: none yet (30 -> expected ~300 scoring games after the run, unverified)
pattern_sweep: "batch candles empty for pre-cutoff" -> grep fetch_candles / batch_candles / candlesticks over src scripts tests 12_EXPLORATORY: src has no caller of fetch_candles (tests only); 12_EXPLORATORY/props_parlays/ppl.py batch_candles still has the defect (GG-2156)
surface_delta: 2 allowlisted keys + 1 on-demand transient systemd unit (not a cron, not installed); 0 registry entries
-->

# W164.3 handoff: props collection moves to the box (PR #822, open, not merged)

**Built and unit-tested; NOT run on the box. No full-sample number exists.** Operator addendum 12-18 15:01 PT: no floor on props (2025 REG + all finished 2026 games; selection 2025 weeks 1-9, score the rest).

## Strategic decisions
| Decision | Where |
|---|---|
| No floor on props; collector starts 07Z-16Z only (evening memory gate) | DECISION_LOG 2026-12-18 W164.3 |

## What changed
- `quant/props_candles.py`: empty batch answer for a pre-cutoff market falls back to /historical (`fetch_candles`, `fill_historical`, `historical_cutoff`). Live: 0 of 18 -> 17 of 18 quoted on `25DEC01NYGNE`. No `src/` caller of `fetch_candles`; `props_parlays/ppl.py` still defective -> **GG-2156**.
- `12_EXPLORATORY/props_collect/` (collector, score, universe file); `scripts/props_collect_launch.py`; keys `props_collect_nfl_2025`, `props_score_nfl`, stretch `props_collect_nba_2025_26` (unverified, collect only).
- Est. ~7 h of collection (one night, maybe two); unmeasured.

## Window run order
1. After 07Z: request `props_collect_nfl_2025` (starts a 250M detached unit; re-run to read status). 2. When status says `done`: `props_score_nfl` once. 3. Paste `recount_162_2_population` into GG-2156.

## Risks
Never run on the box (systemd-run unit, venv packages, engine columns need the nflverse cache there). 250M cap unmeasured.

One thing pending: land PR #822, then run the keys. Resume: `git fetch; gh pr view 822`.
