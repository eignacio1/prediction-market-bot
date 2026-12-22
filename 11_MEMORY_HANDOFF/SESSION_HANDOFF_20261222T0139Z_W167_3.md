# W167.3 handoff — DEPTH, NFL availability (2026-12-22 01:39Z)

<!-- session-meta
task_id: W167.3
tier: STANDARD
timestamp: 2026-12-22T01:39:00Z
commit: 6194628
one_line_summary: W167.3: NFL inactives enter player layer (PIT, unwired); teammate log loss worse, not a test. PR #840 open
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D1 (factor classes a pre-game model conditions on)
gap_delta: NFL player layer can now condition on personnel/availability (inactives, point-in-time). Player props only; no live run reads it yet, so D6 is unchanged.
pattern_sweep: searched for "NO reader" / inactives notes. `snapshots.py` updated. `02_ARCHITECTURE_DESIGN/MUSE_CONSUMERS.toml` (nfl inactives, "No consumer planned") is now out of date and is not this block's file; it also says Muse stopped these files 11-23, but 12-17 and 12-20 files exist.
surface_delta: none (no new cron, service, box key or PM_* switch)
-->


## Built
- `nfl_engine/player_layer.py`: versioned input `nfl_availability_w167_3` (`inactives_as_of`, `apply_inactives`). Frozen artifact unchanged.
- `archive_intake/snapshots.py`: NBA lineup rows with status confirmed / projected / out plus `game_id` pass intake; the old shape still reads. NBA engine not touched.
- `nfl:practice` NOT added: `MUSE_MONDAY_2026-12-21.md` states no fields.

## PIT rule
Only a snapshot stamped strictly before the price time, at most 3 days old; latest wins; a null list is "not published".

## The number (descriptive, not a test)
- 27 covered games (11-12 to 11-23), all 27 with a prop input changed. 13 sealed games excluded.
- Spread, total, ML, team total: price delta 0.0 (the game engine takes no availability input).
- Props: 2,805 of 4,151 priced quotes moved. Teammates mean abs delta 0.045 (all up); listed-out 0.211 (all down).
- Teammates, tight quotes, log loss: 0.4549 without, 0.4602 with, market 0.4202 (n=2,617 markets, 27 games; 11 better, 16 worse). The redistribution rule overshoots.
- Full table: `12_EXPLORATORY/availability_pit/RESULT.md`.

## Not verified / next
- The redistribution rule is not fitted or held out and may double count an absence already in a teammate's recent rate. It should not be wired into a live run as it stands.
- DNP settlement on Kalshi not checked.
- No real Muse file in the new NBA lineup format has been seen.
- Wiring into `board_draws` / `box_sources` is another block's file.
- TO RUN: nothing.

## Strategic decisions
| Decision | Rationale | Reference | Owner |
|---|---|---|---|
| Redistribution stays unwired | Teammate log loss worse descriptively; rule not fitted | RESULT.md | window |
| No `nfl:practice` family | Muse doc states no fields | MUSE_MONDAY_2026-12-21 | window |

Paper bets vs G6: not re-checked (no betting path touched). Full test suite not run; prepush_check CLEAN (761 passed, 3 skipped).
**One thing pending:** merge PR #840 (not merged: the block ends at PR, without waiting on CI).
**Resume:** `gh pr view 840`.
