<!-- session-meta
task_id: W169.1
tier: STANDARD
timestamp: 2026-12-22T06:00:00Z
commit: see PR
one_line_summary: Combo fade not built; demo quote is a stub and public combo prices are near calibrated except a post-hoc 8+ leg lead.
gg_touched: none
adr_touched: none
plan_deliverable_moved: yes
vision_pillar: PROOF
gap_measure: P2 (verdicts issued)
gap_delta: +1 descriptive routing result (H-COMBO-FADE-1 parked), from 15 settled RFQ quotes and 13,877 public combos, 2026-12-21
pattern_sweep: ts() trimmed-fraction parse fixed in the new script only; other fromisoformat callers on Kalshi timestamps not swept
surface_delta: 0 running (2 read-only box keys)
-->
# W169.1 handoff

**Verdict:** routed away, not built. Settled table, public tables, limits: `12_EXPLORATORY/pot_of_gold/RESULT_W169_1.md`.
**PREREG:** none, since the path was not built.

## Keys TO RUN (after merge, outside 16Z-04Z)
- `combo_rfq_settle_read`: re-settles every answered quote from the box ledgers.
- `combo_public_engine_read`: engine price on the 13,877 public combos (the add-on's engine column).

**Nightly:** nothing was scheduled. The RFQ key caches final answers and grows n each time it is requested; a timer would be an
install needing approval by name.

## Not verified
Neither box key has run on the box. See the result doc's "Not verified" list.

## Seen, not touched
CLAUDE.md Right-now block RED (generated 11-19); stale doctrine files; open governance gaps; stub at `quant/inplay_nhl.py:37`.
