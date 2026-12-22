<!-- session-meta
task_id: W167.6
tier: STANDARD
timestamp: 2026-12-22T01:40:00Z
commit: see PR
one_line_summary: Program DESK harness built (thesis registry, paired replay, EXPLORE runner, field audit); the DESK-HOW round has NOT run on real rows (box key desk_explore_how_read, TO RUN after merge).
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P1
gap_delta: none yet (tool built; no scored look until the box round runs)
pattern_sweep: n/a (new build, no defect fixed)
surface_delta: 0 running (one read-only box key; no cron, service or workflow)
-->
# W167.6 handoff: Program DESK replay harness (2026-12-21)

## Built
- `src/prediction_market_bot/research_desk/theses.py` + `12_EXPLORATORY/research_desk/theses.toml`: registry.
- `src/prediction_market_bot/research_desk/replay.py`: paired replay, frozen (SEALS) rows dropped, game-clustered 95% interval, BH q=0.10.
- `scripts/desk_explore.py <thesis-id>`: EXPLORE runner; every line labelled EXPLORATORY.
- `tests/test_w167_6_desk.py`.
- HYPOTHESIS_DOCTRINE II.10 DESK-HOW evidence column updated (status stays STATED).

## Field audit (full table: `12_EXPLORATORY/research_desk/FIELD_AUDIT.md`)
| Axis | State |
|---|---|
| How (placement) | partly: price yes, fills from trade prints (short window), book depth missing |
| When | partly: time to start / line move missing in ledger v2, present in backfill |
| What | partly: combos missing |
| How much | missing |
| With what | missing |
| Exit | partly |

Ledger v2 rows carry no settlement and there is no local ledger, so the first round reads settled shadow rows routed by router v1,
not ledger v2 as II.10 describes. That is a departure from the doctrine text.

## Registry entries (all zone EXPLORE, status STATED)
DESK-HOW, DESK-WHEN, DESK-WHAT, DESK-WITH, DESK-EXIT, DESK-SIZE. Only DESK-HOW has a runnable round: baseline taker at the touch;
candidates rest_touch_20 / 60 / 300, rest_inside_60, cross_if_edge.

## TO RUN (after merge, 04Z-16Z)
Box key `desk_explore_how_read` (read-only, MemoryMax 300M, prints to stdout). No table exists yet.

## Not verified
- No real round. Only a synthetic smoke run (156 invented opportunities), which says nothing about any market.
- Whether 300M is enough on the box (the backfill net read needed 400M; this one drops sealed rows before loading).
- The expected real window is small: sealing limits it to games starting before 2026-11-12T00:25Z, and trade prints start 11-10.
- Box output is cut at 55,000 characters; a long per-cell table may be truncated.
- "One tick inside" is implemented literally; the live placement policy's `rest_inside` works from the mid.
- The "maybe" resting-fill reading is not an upper bound. A 300 s rest running past game start is not checked.
- Ledger v2 rows on the box were not opened. The DESK board artifact was not used.

## Strategic decisions
No operator decision. One window-visible judgment call: the first round uses router v1 shadow rows (DECISION_LOG, 12-21).

## State at close
PR #838 open, not merged: the window merges on green (Hard Rule 17). CI result not seen. Nav files (TODO_NEXT, MEMORY_BANK, PLAN) and
the checkpoint pointer deliberately not touched: outside this block's files.
One thing pending: merge #838, then run `desk_explore_how_read` (04Z-16Z).
Resume: read this file, then `results/` for that key.
