# Profit bands: regression-backed, banded profit acceptance (W145.1 / B-179, EXP-PROFITBANDS-001)

**Last reviewed:** 2026-12-05. **Frozen:** committed before the module (`decision_trees/evidence/profit_bands.py`) has been run on any data.
**Serves:** PROOF, D6 layer 5 (honest profit), operator SW-10 D8 / D10 (12-04 15:35 / 15:39 PT). Doctrine: DOCTRINE.md section 7.
**Not a verdict on a market.** A leaf in no band is "routed to no bet in this leaf yet"; nothing closes.

## 1. What is claimed, and on what basis
"This leaf's arm earns net per contract > 0 after the exact taker fee" is a claim about a **bet's mechanics**: sport > family > band >
price bin (router v2's pooled tree, `evidence/model.py`), the arm, the spread paid at decision and the hours to start. Basis is a factor
carried on every number: `theoretical` (shadow rows, 1 contract at the taker touch, `retro_route.side_net`) or `realised` (fills).
Only `theoretical` is banded today. Realised is shown beside it from scheduled look outputs and never mixed in.

## 2. Data, no peeking
- **Corpus:** deduped settled shadow rows with `start_time_utc` before **2026-11-12T00:25:00Z** (the LEAF-MAP-FWD freeze; v1's corpus).
  Split by game with `retro_route.split_games` (earliest 70% fit, latest 30% held out), the split the frozen map used.
- **Forward shadow rows are not read.** A forward leaf enters only through a LEAF-MAP-FWD judged-leaf file; none exists today (the forward
  scorer is W145.4), so that path is empty and the strict band rests on the held-out rule alone.
- **Realised net** comes only from H-EXEC-4 look outputs (`look_1_result.json`: Look 1, cut 2026-11-20T20:00Z; Look 2 after 12-08).
  Nothing here computes an interval on a post-cut fill outside a scheduled look. Pre-cut fills (placed 11-06 .. before 11-20T20:00Z) are
  used only to fit the size / placement mechanics, labelled DESCRIPTIVE.

## 3. The model
1. **Arm per leaf** is chosen on the fit window only: the arm with the highest pooled-posterior mean (`model.fit_tree` over the fit
   leaves, root N(0, 0.10^2), tau floor 0.005, as router v2's `Config`), if that mean is > 0; else NO_BET (not banded).
2. **Held-out evidence** for that arm in that leaf: game-clustered mean net, 90% game-clustered bootstrap interval
   (`retro_route.boot_ci`, 2000 draws, seed 110), one-sided p, and the pooled posterior fit on the held-out window alone (so P(net > 0) is
   independent of the arm choice).
3. **Mechanics regression** (per arm, fit rows, leaf fixed effects, game-clustered sandwich SE): net ~ spread at decision (cents) +
   log(1 + hours to start) + price offset inside the bin. Reported with its coefficients. Its held-out check: the leaf's fit mean plus the
   mechanics adjustment vs the leaf's fit mean alone, scored by held-out squared error (skill = 1 - MSE_adj / MSE_base). The regression
   moves no band; it says whether the mechanics explain net beyond the leaf. If skill <= 0 it is reported as such.
4. **Size and placement** (maker / taker, contracts) are fitted on the fill subset only: pre-cut arm-order fills joined from
   `logs/arm_orders` by `order_id` (spread from `book_at_submit.spread`), settled net per contract ~ spread + log(contracts) + maker flag +
   hours to start, game-clustered. DESCRIPTIVE, box-only, never banded.

## 4. The bands (every constant already pre-registered elsewhere; no edge set by hand)
| Band | Rule | Constant, where it is already fixed |
|---|---|---|
| **loose** | held-out mean net > 0 on at least 10 held-out games | `MIN_HELD_GAMES` = 10, `coverage.py` (W142.5), today's rule |
| **middle** | pooled posterior P(net > 0) >= 0.90 (held-out window) and mean > 0, at least 10 held-out games | `Config.bar` = 0.90, `pipeline.py` router v2 |
| **strict** | BH q = 0.10 across the leaves tested, interval lower bound > 0, at least 15 held-out games; or a LEAF-MAP-FWD judged leaf | `BH_Q` 0.10, `DRAFT_TEST_GAMES` 15, `retro_route.py`; LEAF-MAP-FWD PREREG judged n |
A leaf is reported in the **highest** band it reaches; a cell (market type x band) in the highest band any of its leaves reaches.
D6 reports the range strict .. middle .. loose as counts, the old W142.5 point-estimate count beside it for one wave.

## 5. Derivations stated, not tuned
- **Cost of a wrong accept:** N/A until G6. Kelly is 0 on every band; no order, arm or switch reads these bands (ADR-0076).
- **Power at the current n:** per leaf, `mde80 = 2.49 * se` (one-sided alpha 0.05, 80% power; se = the cluster-robust se of the held-out mean).
  Reported per leaf, so a "no band" leaf can be read as "no power yet" or "no profit".
- **Multiplicity:** BH over every leaf with an arm and >= 10 held-out games, as v1 did. Loose and middle carry none and say so.

## 6. Pre-registered expectation (stated before any run)
Loose is the W142.5 point-estimate rule on the same corpus: modal outcome 12 to 16 cells in the loose band (the interim count was 14).
Middle fewer than loose, 3 to 8. Strict 0 to 2 (the interim lower-bound count was 1). The mechanics regression shows a negative spread
coefficient (a wider spread costs net, mechanically) and a held-out skill near 0 (the leaf mean already carries most of it). If loose
and strict sit far apart, the honest reading is "profit evidence reaches only the loose end", not a pick between them.

## 7. Out of scope
Orders, sizing, switches, arms; the LEAF-MAP-FWD forward scorer (W145.4); the H-EXEC-4 looks themselves; any change to
`filter_splits.json`, `leaf_map.json` or `fill_join.py`.

## 8. Addendum 2026-12-05 (written while building, before any run on data)
- A leaf with **no fit row for any arm** has nothing to pool at the leaf (the posterior would be its parent's): it is NO_BET and never banded.
  Section 3.1's "arms with fit rows in that leaf" reads this way.
- Game ids and the dedupe are `retro_route`'s; the corpus is read through `weekly.load_rows` (same dedupe, same `move`), then cut by start time.
- Middle needs 10 held-out games as well (it is loose plus the posterior bar), so every band is at least `MIN_HELD_GAMES`.
- The realised block publishes loose only: a look output carries no per-cell posterior and no BH list, so middle / strict there are null.
