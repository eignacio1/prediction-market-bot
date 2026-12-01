<!-- session-meta
task_id: W136.4
tier: STANDARD
timestamp: 2026-12-01T06:00:00Z
commit: TBD
one_line_summary: W136.4: distance_to_optimum E1/E2/E3 now read the box fill_join_read result per sport and per book; D6 and E rows print STALE after 7 days
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION / PROOF
gap_measure: E1, E2, E3 source (MLB paper sidecars 10-29 -> demo fill join 11-28); D6 staleness visible
gap_delta: E rows stop being hand-patched; values change from t4_mlb/t1_mlb paper to ALL 258/3715 filled (6.9%), E2 +$0.085/+$0.075 after fees, E3 fills 54.5% vs non-fills 47.9% (source 20261128T235303Z_fill_join_read)
pattern_sweep: swept scripts/ tests/ .claude/ for BOOKS, _load_book, dto.execution, the ledger allowlist. Fixed: tests/ledger_read_allowlist.txt (stale _load_book entry), mlb_season_lookback.py docstring. Consumers of execution() (mlb_season_lookback, generate_project_state, governance_scan_full) take the same measure dicts
surface_delta: none (no cron, service or workflow; read-only script change)
-->
# W136.4 handoff — E1/E2/E3 from the fill join, D6 STALE

## Rows changed
- **E1, E2, E3** (`scripts/distance_to_optimum.py::execution`): were MLB paper sidecars (t4_mlb / t1_mlb, ledger-priced, source 10-29). Now the newest successful box `fill_join_read` result: ALL plus per sport on the headline, per book (sport/family/arm/side) beneath (top 10 printed, every listed book in `--json` under `books`). Each value carries n, the result stem as source, and the box ran time as as-of. Warnings go in the value: INCOMPLETE JOIN, orders older than the venue's fill horizon.
- **D6**: same definition as before (newest box `d6_read` result, no second definition); only change is the STALE prefix and a `now` parameter.
- Removed: `BOOKS`, `_load_book`, the duplicate `BOX_D6_DIR` / `_RAN_RE` / `_EXIT_RE`.

## Before / after (local, real committed result as fixture)
| | Before (`20261129T0549Z_distance_read`) | After |
|---|---|---|
| E1 | t4_mlb 177/4316 = 4.1% · t1_mlb 85/485 = 17.5% | ALL 258/3715 = 6.9% · NBA 239/2998 = 8.0% · NFL 16/63 = 25.4% · NHL 3/654 = 0.5% |
| E2 | t4_mlb $-0.21 · t1_mlb $-1.50 (ledger-priced) | ALL $+0.085 before / $+0.075 after fees per filled contract (n=706 contracts, 253 settled orders); NHL $-0.223 / $-0.239 (n=6) |
| E3 | t4_mlb fills 25.4% vs non-fills 48.3% | ALL fills 54.5% (n=253) vs non-fills 47.9% (n=3362) |
| D6 | 19 / 129 cells wired (box d6_read 2026-12-01T01:35Z) | same number; prefixed `STALE (source ran ..., N d old > 7 d) - ` when older than 7 d |

## STALE rule
Source box "ran" time more than 7 days before now puts `STALE (source ran <ran>, N d old > 7 d) - ` at the front of the value (E1, E2, E3, D6); the row also gets `stale: true` in `--json`. Exactly 7 d is not stale.

## Tests
`tests/test_distance_to_optimum.py` (42 -> new fill-join tests: parse, rejects failed/truncated/foreign, newest-by-ran not by name, per-book lines, STALE boundary, INCOMPLETE JOIN, unavailable, render, D6 STALE, and one test that parses the real committed result). With `test_w131_3_fill_join`, `test_w134_3_d6_join_layer7`, `test_no_whole_file_ledger_reads`, `test_mlb_season_lookback*`: all pass locally.

## NOT verified
- The new `distance_read` was not run on the box; confirm after deploy that results exist in the box checkout.
- `fill_join_read` prints only the top 10 books, so the per-book view is a top-10, not all 51. Raising `--top` needs a box_tasks allowlist change and a deploy; not done.
- The reader parses the render text. If `fill_join_read.py` changes its line format, the real-result test fails; that is the guard.
- The E rows now include NBA/NFL/NHL demo books, not MLB paper rows; MLB has no 2026-27 orders until its season.
