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

## Implementation (not yet built)
The exclusion goes into the H-EXEC-4 readers (`exec_fills.py` / `c5_execution/placement/join.py`) **after** Look 2 is read and
recorded, before Look 3: backlog B-196. `ab_read.py` already drops these orders (W148.1). Until B-196 merges, Look 3 must not run.
