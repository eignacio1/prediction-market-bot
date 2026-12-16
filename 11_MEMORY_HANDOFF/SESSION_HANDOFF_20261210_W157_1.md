# Session Handoff — 2026-12-10 (W157.1)

<!-- session-meta
task_id: W157.1
tier: STANDARD
timestamp: 2026-12-10T02:30:00Z
commit: 61297da
one_line_summary: W157.1: the 29 LEAF-MAP-FWD first looks cut from the 12-05 print (27 NHL leaves + POOLED|NBA, POOLED|NHL) recorded from the 08:49Z JSON tail at 4 dp, never re-scored; 112 recorded; golden test; POOLED|NHL headline and 27 NHL readings with power in HYPOTHESIS_DOCTRINE II.8.1; 16 live leaf assignments contradicted listed for the post-Look-3 review; LOOK_DAY.md lists 13 engine-cell second looks (12-15 .. 12-27).
gg_touched: none
adr_touched: none
vision_pillar: PROOF
gap_measure: P1 / P2 (first looks recorded: 83 -> 112 of 112 reached tests); P3 (next looks dated in LOOK_DAY.md)
gap_delta: LEAF-MAP-FWD recorded looks 83 -> 112; pending 29 -> 0
pattern_sweep: consumers of LEAF_MAP_FORWARD_LOOKS.json grepped in src/ scripts/ tests/ 12_EXPLORATORY/ (earned_leaf, profit_bands.forward_earned, distance_to_optimum, look_power_note, stepback_w150_1, earned_leaf_read): all handle the 2 pooled entries (bh null) and the new count; one pinned test updated (test_stepback_w150_1: 83 -> 112)
surface_delta: 0 (nothing runs; one offline script, one doc)
-->

## What changed
- **112 recorded.** `LEAF_MAP_FORWARD_LOOKS.json` now holds all 112 tests that reached n (3 family, 107 leaf, 2 pooled). The 29 added: 27 NHL leaves and `POOLED|NBA`, `POOLED|NHL`, transcribed from the JSON tail of `20261205T0849Z_leaf_map_forward_read.md` (after the "[... 30396 bytes cut ...]" marker), rounded to 4 dp, `scored_at` 2026-12-05T08:50Z, pooled `bh` null, `source` says "transcribed W157.1". The existing 83 are untouched. Only the file's `note` was rewritten (it said the rest would be scored by the next run).
- **Cross-checks, all 0 diffs:** the 34 tail entries that were already recorded match them at 4 dp on every field; the 27 leaves match the 09:52Z run's printed lines at 4 dp (arm, games, with position, rows, mean, interval, p).
- **Parser:** `12_EXPLORATORY/retro_route/transcribe_cut_tail.py` (aborts if the tail disagrees with a recorded entry; never changes one). **Golden test** `tests/test_w157_1_leaf_map_looks.py`: fixture of the tail (`tests_fixture/leaf_map_forward_tail_0849Z.md`, with the entry the cut sliced through), all 112 reached tests recorded, the 29 equal both result files, and a dry run of `leaf_map_forward.look()` over all 112 finds 0 new looks and a BH pool of 110.
- **BH, one line for the PR:** the BH pool is 110 = 112 minus the 2 pooled tests, one BH pass at q 0.10. **It is not "none rejected":** it rejected one leaf, `NFL_SPREAD T3/4/down` RIDE (+0.0750, 90% [+0.0448, +0.1041], p 0.0005), which was already among the first 83. None of the 29 is rejected, and none of the 27 NHL leaves has an interval above 0.
- **HYPOTHESIS_DOCTRINE:** the LEAF-MAP-FWD row now says 112 recorded and leads with **POOLED|NHL: -0.0265 per contract, 90% [-0.0446, -0.0090], 167 games with a position, detectable about 0.027** (the NHL routed map loses after costs going forward). `POOLED|NBA` -0.0114 [-0.0254, +0.0020] spans 0. New II.8.1: the 27 NHL leaf readings grouped by family (game total 11, moneyline 6, puck line 10) with n, sd, detectable beside each (from `scripts/look_power_note.py`, regenerated; 4 of the 27 intervals are entirely below 0, 23 span 0; all read "routed away; hypothesis closed (LEAF-MAP-FWD, parked for R&D)").
- **Contradiction list (no router change):** II.8.1 lists 16 leaves whose live arm in `decision_trees/leaf_map.json` has a forward 90% interval entirely below 0 (5 NBA, 6 NFL, 5 NHL), plus POOLED|NHL. Caveat in the doc: intervals are uncorrected on the negative side, and 16 of 107 against about 5 expected by chance means "assigned arm did not hold", not 16 confirmed losers. For the post-Look-3 review.
- **LOOK_DAY.md** (`04_EXECUTION/`): the 13 engine-cell second looks on the calendar through 12-30 (NFL ML/SPREAD/TEAM_TOTAL T1-T2 about 12-15; ML T3 12-16; SPREAD T3 12-17; GAME_TOTAL T3 and TEAM_TOTAL T3 12-20; NFLQB ML T1 12-27; NBA GAME_TOTAL T1 12-16, TEAM_TOTAL T1 12-17), the engine look that reads each, the box task (`first_look_verdicts_read`), the line the window reads, and each outcome as a routing result per arm. Nothing built.

## Found, not fixed
- **A recorded entry has a truncated reading.** `L|NHL|NHL_GAME_TOTAL|T2|2|flat` (one of the first 83) has `reading: "arm"`: the printed line was cut mid-reading and copied that way. Its numbers match the tail exactly; the full reading would be the same "arm routed away ... hypothesis closed (LEAF-MAP-FWD, parked for R&D)" string. Outside this block's 29, so left; the parser warns on it. Window call: one-line fix to the reading text.
- **Doc conflict.** The frozen EXP-037 / EXP-038 routing addenda (11-12) say a RULED_OUT look "closes the FADE arm for that cell only (provisional)". The engine's `routing_for()` and DOCTRINE say no arm closes, only the hypothesis. Flagged in LOOK_DAY.md; frozen files not edited.
- **Stale text, other owners:** `STEPBACK_W150_1.md` / `stepback_w150_1.py` still say "83 looks recorded, 29 pending" (the script now computes on 112; its test pin was updated, the committed .md was not regenerated). `PREFLIGHT_W157.md` row 5 is superseded by this PR.

## Strategic decisions this session
| Decision | Note |
|---|---|
| None | transcription and documentation only; no PREREG, router, registry or Kelly change |

- **TO RUN:** on each look day, `first_look_verdicts_read` (light), then log the label as printed. Refresh dates first with `proof_calendar_read` + `scripts/proof_calendar.py --input` (the calendar behind LOOK_DAY.md is the 12-05 22:20Z read).
- **Not verified:** the calendar's look dates against today's box state; that the daily calibration cron ran on each day since 12-05; which `PM_LEAF_MAP_VERSION` the box actually runs (the contradiction list uses the v1 frozen map); the full suite locally (CI full suite passed on PR #789, merged 12-10 as 61297da after one fix: the parser's write now goes through the exploratory fence; local runs were the files that touch the looks file, the power note, earned leaf, profit bands, closing line, placement v2, stepback, box tasks guard not run).
- **Resume:** nothing pending; PR #789 merged.
