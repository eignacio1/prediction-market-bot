<!-- session-meta
task_id: W169.1
tier: STANDARD
timestamp: 2026-12-22T06:00:00Z
commit: daf463a
one_line_summary: Combo fade not built; demo quote is a stub and public combo prices are near calibrated except a post-hoc 8+ leg lead.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2 (verdicts issued)
gap_delta: +1 descriptive routing result (H-COMBO-FADE-1 parked), from 15 settled RFQ quotes and 13,877 public combos, 2026-12-21
pattern_sweep: ts() trimmed-fraction parse fixed in the new script only; other fromisoformat callers on Kalshi timestamps not swept
surface_delta: 0 running (2 read-only box keys)
-->

# W169.1 handoff (PR #852)

## RESULT
Routing result: H-COMBO-FADE-1 hypothesis closed, parked for R&D. Fade path, `PM_COMBO_FADE` and PREREG not built. Source: `12_EXPLORATORY/pot_of_gold/RESULT_W169_1.md`.
- RFQ (partial local table): 29 answered, 15 settled, 4 nights, every quote the 0.45 stub. Hit .467, engine mean .273. Brier quote/engine .249/.252.
- Public: 13,877 combos, 45 nights. Price .1056, hit .1015, gap -.0041 [-.0157, +.0092].
- 8+ legs (n=6367): price .0334, hit .0242, gap -.0092 [-.0148, -.0030]. Post-hoc lead only.

## METHODS
Descriptive settlement of quotes and public prices against results, game-clustered intervals. Ledgers read-only; public GETs. METHODS_LIBRARY failure modes: not checked.

## TO RUN (after merge, outside 16Z-04Z)
1. `combo_rfq_settle_read`: re-settles every answered quote from box ledgers.
2. `combo_public_engine_read`: engine price on the public combos.

No install. Each re-request grows n.

## OPEN FOR THE WINDOW
- Scheduling a nightly re-settle would be an install needing approval by name.
- w166_2_nfl_a is not wired into any pricer, so no NFL same-game correction was applied.

## NOT VERIFIED
- Engine price on the public sample and the full RFQ set.
- Neither box key has run.
- Kalshi trimmed-timestamp parsing was fixed in the new script only; other callers not swept.
