# H-EXEC-4 — dated amendment, 2026-12-06: earned-leaf taker orders are outside the judged population

**Authority:** operator, 2026-12-06 13:29 PT: "I accept both recommendations" (SW-10 D14, DECISION_LOG). The recommendation accepted:
"exclude them, as a dated amendment (they test a different placement)."
**Frozen text unchanged:** `PREREG.md` is not edited. This file amends §1 (Population) from Look 3 (2026-12-15 10:00Z) onward.

## §1 amended
- **Excluded from the judged population and from every look's descriptive tables:** arm orders tagged
  `placement = "earned_leaf_taker"` (W148.1, `decision_trees/earned_leaf_taker.py`; switch `PM_EARNED_LEAF_TAKER`). They are taker
  orders on one leaf (L|NFL|NFL_SPREAD|T3|4|down) placed under the earned-leaf qualification PREREG
  (`12_EXPLORATORY/earned_leaf/PREREG_QUALIFICATION_DRAFT_W146_1.md`, accepted SW-10 D12) and are judged there, not here.
- Their count per look is reported (excluded, by reason), never pooled.
- Look 2 (2026-12-08 10:00Z) is unaffected: no such order can exist before 2026-12-08T10:00Z (the taker refuses before it in code).

## Implementation (W150.3, B-196: built; proved)
**The judged population is cut in `scripts/look_3_cut.py` -> `ab_read.look_3_cut`** (W145.2 / W148.1), which drops earned-leaf taker orders
before the export rows are built and counts them in the header (`look_3_cut.dropped_earned_leaf_taker`, `..._filled`). `exec_fills.py`,
`join.py` and `exec_fills_export.py` are not edited: the exporter's columns carry no `placement`, so they never see the tag. Look 3 runs
`look_3_cut`, not the plain export. Proof: `tests/test_w150_3_d14_proof.py` (6 taker orders in, 6 counted, exported rows string-identical) and
`B196_W150_3.md`. B-196 closes on that proof. (Replaces the earlier text, which planned the exclusion inside `exec_fills.py` / `join.py`.)
