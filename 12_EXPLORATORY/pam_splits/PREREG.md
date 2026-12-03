# H-DEPTH-PAM-7 — PAM archetypes as candidate router splits on NBA game and prop cells (pre-registration)

**Last reviewed:** 2026-12-01 (W135.2). **Status:** pre-registered, committed before any 2026-27 settlement is joined to any leaf. Code behind
`PM_PAM_SPLITS`, default OFF. Doctrine: DOCTRINE.md §1 (ADR-0077). **Measure moved:** DEPTH D5(b) NBA (PAM goes from *three side consumers* to
*one tested-split candidate in the router's filter supply*, unjudged) and D6 layer 3 (factor filters as splits). Not "applied" until judged. Not a money claim.

## 1. What is tested
Whether the **net return of each arm** (RIDE / FADE / NO BET) differs by PAM leaf, per cell. The archetype is never an input to `model_p`.
Leaves come from `decision_trees/pam_splits.py` over `qualitative_data/pam_pit/nba/records.jsonl` (PIT mass archetypes, fit 2022-2025 only).
Four role families (`NBA_FAMILIES`): creator (PRF-1/2/3), wing (4/5/11/13/14), big (6/7/8/9/12), role (10/15). A player is "mixed" below top weight 0.40;
a lineup is "mixed" below leading-family share 0.30 and "unknown" under 3 classified players. Unknown is a reported count, never a leaf that is scored.

| Filter | Cells (series) | Leaf |
|---|---|---|
| `pam_lineup_mix@side` | KXNBASPREAD, KXNBAGAME | `<home family>><away family>` (lineup = minutes-weighted mix of the expected rotation) |
| `pam_lineup_mix@total` | KXNBATOTAL, KXNBATEAMTOTAL | leading family of both lineups pooled |
| `pam_player_x_opp@player` | KXNBAPTS, KXNBAREB, KXNBAAST | `<player family>|<opposing lineup family>` |

Point in time: a row dated D sees a record only if `effective_from <= D < effective_until` and `recorded_at <= D`. Rotation / minutes come from an injected provider
that must itself be point in time (strictly prior games); with none, every leaf is `unknown`.

## 2. Seasons already read
Every NBA season through 2025-26 has been read (PAM-3, PAM-5, EXP-047-S, C1, C2; see H-DEPTH-PAM-5 §2). **Judged data = forward 2026-27 rows only** (ts_utc on or after the first
2026-27 regular-season game). No back-fill, no 2025-26 rows, no re-fit on forward rows.

## 3. Arms, metric, multiplicity
Arms per leaf as in EXP-NBADEPTH-001 / H-DEPTH-PAM-6: RIDE = the market-favoured side, FADE = the other, NO BET. Net = payoff - ask - taker fee (`quant.costs`). Never model_p vs market.
Cluster = game (props: player-game). Per-leaf mean net with clustered SE (`quant.variance.clustered_mean`), partial pooling (`partial_pool`), BH q = 0.10 over leaves x 2 arms per cell family, one-sided (net > 0).
A leaf enters `filter_splits.json` only through the existing kept rule (not thin, arm != NO_BET, held-out games >= 10, held-out net > 0) after its judged n; until then a lookup is `untested`, logged, and cannot change an arm.

## 4. Judged n (variance-derived, prices only: `12_EXPLORATORY/pam_splits/judged_n.py`, run 2026-12-01)
Row-net sd ceiling 0.5 (payoff variance p(1-p) <= 0.25 in the 0.30-0.70 band), alpha 0.05, power 0.80, one-sided, via `quant.variance.games_needed`. Rows per game and ICC are **assumed grids**, not measured
(no 2026-27 row of these cells exists); they are re-derived from measured values at the first descriptive look and the re-derivation is logged.

| Cell family | rows/game, ICC, leaves | units per leaf at 2c / **3c** / 5c net lift | units, all leaves, at 3c | regular seasons at 3c (if spread evenly) |
|---|---|---|---|---|
| side (game cells) | 1, 0.0, 16 | 3,864 / **1,717** / 618 | 27,478 games | 22.3 |
| total, team total (ladders) | 4, 0.5, 5 | 2,415 / **1,073** / 386 | 5,367 games | 4.4 |
| props | 6, 0.3, 16 | 1,610 / **716** / 258 | 11,449 player-games | 0.9 (assumes ~10 priced player-games per game) |

Primary effect: 3c. **Judged n is not reachable in 2026-27 for the side and total families, and is about one season for props.** There is no verdict before every leaf in a family reaches its n; any earlier look is **NOT YET JUDGED**
and descriptive only (counts per leaf, mean net, no routing). n is not shrunk and leaves are not merged after the fact: a coarser split is a **new pre-registration** made by the operator.

## 5. Verdict words
SUPPORTED (a leaf-arm clears BH q 0.10 net after costs at its judged n: that leaf gets that arm through the kept rule) / NOT SUPPORTED (no leaf-arm earned at judged n: "hypothesis closed (H-DEPTH-PAM-7, parked for R&D)"; the leaf stays RIDE / NO BET; nothing closes) / NOT YET JUDGED (any look below judged n).

## 6. Modal outcome (pre-registered)
**NOT YET JUDGED through 2026-27 for sides and totals; props may reach a first judgement at the end of 2026-27 and the modal result there is no leaf-arm earned.** A positive result is a surprise and is read as one (no single-leaf headline).

## 7. Overlap and guardrails
Overlaps EXP-NBADEPTH-001 (S1/S2/S4 splits on the same cells) and H-DEPTH-PAM-5 (props, expected-stat factor): this hypothesis changes neither, adds no cron, order or stake, `kelly_fraction` 0.
With `PM_PAM_SPLITS` off the filter supply's output is byte-identical to before (test `tests/test_pam_splits.py::test_flag_off_is_identical_to_nba_adapter`).
No scored entry is written to `filter_splits.json`: that file holds fit/held-out statistics and none exist.


---

## Dated note 2026-12-02 (W137.1) — power calendar under router v2 pooling. No parameter changed.

When this split enters router v2 as a child of its parent node (flag `PM_SPLIT_POOLING`, default off), the NBA game-cell calendar at today's evidence rate (8.24 games/week, power_ledger H-EXEC-2; per-game sd 0.495; routing rule P(net>0) >= 0.90 and path e-value >= 10; no season end applied) is, for a leaf holding 1/2, 1/4 or 1/8 of the parent's games:

| true net per contract | judged alone (1/2, 1/4, 1/8) | pooled to the parent (1/2, 1/4, 1/8) |
|---|---|---|
| +0.02, +0.03 | none within 104 weeks | none within 104 weeks |
| +0.05 | none within 104 weeks | 94 / 97 / 98 weeks (2028-09 to 2028-10) |
| +0.10 | 36 weeks (2027-08-11) / 72 weeks / none | 22 / 23 / 23 weeks (2027-05-05 to 2027-05-12) |

Reading: it answers "how long if the effect is real and this size", not "will it happen"; it assumes the leaf shares the parent's effect (pooling's best case, an upper bound on its help) and ignores the offseason, so any date past the NBA season slips to 2027-28. Pooling does not make a small effect earnable this season; it makes a large one earnable at about the family's pace instead of a thin leaf's. Source: `scripts/w137_1_split_calendar.py`.
