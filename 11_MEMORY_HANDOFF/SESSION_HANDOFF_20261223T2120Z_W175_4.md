# Session Handoff — 2026-12-23T21:20Z

<!-- session-meta
task_id: W175.4
tier: STANDARD
timestamp: 2026-12-23T21:20:00Z
commit: 29e38c3
one_line_summary: W175.4: cheap-scorer resting bid built (OFF); replay worst-place net -0.5c, share 12.9%, not answered
gg_touched: none
adr_touched: ADR-0072 (addendum drafted, not accepted)
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E1, E2, E3
gap_delta: none on E1-E3 (no order sent; replay evidence only, 12_EXPLORATORY/scorer_rest/results.json)
pattern_sweep: n/a (no defect on main fixed; the two prepush failures were in this block's own files)
surface_delta: +1 paused cron (deploy/cron.scorer_rest, registered), +1 switch PM_SCORER_REST (OFF); 0 running
-->

## RESULT
Replay of the fixed rule, 720 bids on 136 games (`12_EXPLORATORY/scorer_rest/RESULT_W175_4.md`, `results.json`), net per filled
contract, 90% game-cluster interval:
- Worst place (primary): 93 filled, share 12.9%, **-0.5c [-5.3, +4.4]**; unfilled +4.3c. Markouts at 1/5/30 min below zero.
- Best place: 185 filled, share 25.7%, **+2.4c [-1.2, +6.0]**; unfilled +4.1c.
- Not answered. **Recommendation: install (demo), to measure.** Expect about zero.
- Answered, if installed by 12-31: about late March 2027 (262 worst-place fills, 5c detectable); latest 2027-04-15, else undecided.
- Dry run: one decision logged for each of 618 saved open NFL contracts.

## METHODS
Same rule replayed on public quotes and trades (queue bounded best / worst, M3), one frozen primary (M4), game-cluster bootstrap,
without-best-3 reread and 16-game worst night (M8: 1-in-100 -$12.8). Checked: counting posted bids as filled (every-bid +3.7c is
not earned), adverse selection (filled minus unfilled -4.8c worst). The filled-minus-unfilled interval, without-best-3 and DNP
reread were added after scoring.

LIBRARY: M3 - score a resting bid on filled and unfilled rows side by side; here the whole all-bids gain sat in the unfilled ones.

## TO RUN
1. `scorer_rest_install` (installs the cron, switch stays OFF; needs the operator's approval by name).
2. `scorer_rest_readback`, then turn `PM_SCORER_REST=on` (`deploy/demo_fill.env`), then `scorer_rest_read` after the first starts.

## OPEN FOR THE WINDOW
- Rule on `03_DECISIONS/ADR-0072_ADDENDUM_DRAFT_2026-12-23_resting-scorer-orders.md`. In it: a kill-switch halt stops new posts but
  does not cancel resting orders (NFR-03), and orders have no venue-side expiry if the cron dies.
- Freeze or amend `PREREG_DRAFT_SCORER_REST_1.md` (H-SCORER-REST-1) before the switch goes on.
- Approval needed: `scorer_rest_install`.

## NOT VERIFIED
- No live order, cancel, order list or demo book call was made; fakes only.
- No open NHL goal market at dry-run time; NHL path ran in tests and replay only.
- Replay uses the lead's games and probed 10 players a game.
- prepush PRE-EXISTING (fail on origin/main too): test_generate_project_state project route; test_prepush_selects_data_tests leftover
  marker. ENV-SKIP on this Python: test_silent_arms_coverage, test_w143_5_disk_rate.
