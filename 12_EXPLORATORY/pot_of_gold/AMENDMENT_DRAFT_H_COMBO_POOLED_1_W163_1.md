# DRAFT amendment to H-COMBO-POOLED-1 (W163.1) — for the window, NOT frozen, no frozen file edited

Why a draft: `PREREG_DRAFT_POT_OF_GOLD_NFL_POOLED.md` (H-COMBO-POOLED-1) defines its population as the three existing writers' rows (NFL same-game, NFL multigame, NBA multigame), each under its own filters, price = the writer's `engine_p`, arm = the flat `pick_arm`. `scripts/run_pot_of_gold.py` changes that population in five ways. If the window approves the new runner, these need a decision by name; if it keeps the three writers running, nothing here applies.

| Change | Old population | New runner | Effect on the test |
|---|---|---|---|
| Price | raw engine `engine_p` | `routed_p` = anchored joint of the chosen shape (raw is also logged: `engine.p_all`) | the arm and the edge move with the anchor; **the pooled test must name which p it scores: pre-registering `anchored_engine` is the proposal, with `engine.p_all` as a reported sensitivity** |
| Shape | engine only | engine or standin (`--shape`) | rows of different shapes must not pool; the draft proposes the shape be fixed per slate-day and logged (it is on every row) |
| Strata | NFL same-game, NFL multigame, NBA multigame | adds **NBA same-game** (a population the pooled test does not contain) | NBA same-game rows are *excluded* from H-COMBO-POOLED-1 unless the window adds a stratum; they are scored under EXP-NBACOMBO-002 as today |
| Window / sample | per stratum (T1 12-48 h, T3 15-60 min, ...) and a 5% hash sample of unquoted combos | one window (30 min - 30 h), every combo with draws, quoted first, cap 4,000 | the "scored row" definition changes; rows must be re-bucketed by `band` (logged) to match the strata, and unquoted rows are never scorable (no ask) so the sample change does not alter scored rows, only coverage counts |
| T0 | each writer's flip date | the new runner's first row | no row of the old ledgers carries over; **the new runner starts its own T0**, and an overlap evening's rows are never scored (Wave 156 rule 3) |

Constants, fee multiplier, `EDGE_MARGIN`, `POT_OF_GOLD_ASK`, e-process looks and the decision date are unchanged. "Does not beat the market" remains a routing result; this closes nothing.
Approval line the window would paste: "Approved by name: AMENDMENT_DRAFT_H_COMBO_POOLED_1_W163_1.md (price = anchored_engine, shape fixed per slate-day, NBA same-game excluded, new T0 at the runner's first row)."
