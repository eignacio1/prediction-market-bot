# H-POOLED-2: result of the candidate search (W156.2, 2026-12-09): STOP, no draft

**Last reviewed:** 2026-12-09. Table: `CANDIDATE_TABLE.md` (generated). No forward row of any rule-3 test was read; no ledger was read.

## Admissible rows (GG-2075 ruling: a game counts only if it started, and every row was written, before the earliest forward start of any test reading any family of that sport)
| sport | cut I applied | binding test | status |
|---|---|---|---|
| NBA, NHL | 2026-11-12T00:25Z | LEAF-MAP-FWD freeze | the W110.5 held-out games end 11-10 / 11-11, so they sit inside it |
| NFL | 2026-10-28 | L01 (KXNFLTOTAL forward from 10-28; the ruling is per sport) | **the committed NFL held-out games (28, last 30% by start) probably start after 10-28: NFL cells are admissible only on the looser reading**, not splittable from the committed table |
Not verified: the sweep of every registry row for an earlier forward start; **the ADR-0072 demo arm-order epoch (2026-11-06T01:03Z) reads NBA / NHL families from 11-06** and the ruling does not say whether it binds (H-EXEC-4 judges only from 11-20, earlier fills are descriptive). If it binds, part of the NBA / NHL held-out set (the latest games) is not admissible. Registered as GG-2077. The exact admissible table needs a box read with the cut as a parameter (TO RUN, handoff).

## Result
- **Totals (game and team): every arm, every pool, backward net below zero** (best: MODEL_FADE -0.033 / -0.036, interval touching 0). Nothing to test in the direction of a positive effect.
- **Moneylines: three arms pass the mechanical test** (positive backward net at least as large as the smallest net the pooled games to season end could see): RIDE +0.045, MOMENTUM +0.021, MOMENTUM_OPEN +0.061. All three 90% intervals include 0 except MOMENTUM_OPEN (+0.003 low). Their decision dates are 2027-02-10 to 03-31, the tail of the season, and none has a measured equal-weight sd.
- **Each of those three rests on a lead already scored forward on its own rows and closed** (12-05, LEAF-MAP-FWD: NFL ML RIDE and NHL ML MOMENTUM span 0, hypotheses closed, parked for R&D; HYPOTHESIS_DOCTRINE). Without the closed lead's sport, none is visible: RIDE ex-NFL +0.027 (needs 0.027), MOMENTUM ex-NHL -0.017, MOMENTUM_OPEN ex-NHL +0.015 (needs 0.038). **That ex-lead check was added after I saw the table; it is not a pre-stated rule.** A reader who rejects it is left with three marginal moneyline candidates whose backward effect is the closed leads.
- **Independent backward evidence points the other way:** H-EDGE-5 (2025-26 history, wholly before any forward start, CLOSED 11-24) has RIDE the favourite in mid-price moneyline buckets negative (NHL [.50,.75) -0.043, n 1,296; NBA -0.028), and H-MEAS-1 licenses CLV for none of these families.
- **Verdict: no candidate has a measured sd and a backward effect the test could see.** Written as a table and stopped (block step 3). The window may overrule the ex-lead step; if so, the moneyline RIDE pool is the one to draft, at alpha 0.025 (n about 1,500+, decision date after 03-27, power thin).

## Overlap with closed or live hypotheses
H-POOLED-1 (spreads; same games, different market, correlated outcomes), H-EDGE-5 (closed), LEAF-MAP-FWD NFL ML RIDE / NHL ML MOMENTUM (closed), LEAF-MAP-FWD, LEAF-MAP-V2-FWD, LEAF-KEY-FAV-FWD leaf reads (live, per leaf). Per candidate in the table JSON.

## Alpha
H-POOLED-1's alpha is frozen at 0.05 one-sided, so any family-wise level across the two binds H-POOLED-2 only: 0.05 (pair <= 0.10) or 0.025 (pair <= 0.075). Visible-effect results are the same at the ex-lead step under both.
