# H-DEPTH-ARCH-1 — Muse defense-dashboard tiers as candidate router splits on NBA game and prop cells (pre-registration)

**Last reviewed:** 2026-12-01 (W136.1). **Status:** pre-registered, committed before any 2026-27 settlement is joined to any leaf. Code behind
`PM_ARCHIVE_SPLITS`, default OFF. Doctrine: DOCTRINE.md §1 (ADR-0077). **Measure moved:** DEPTH D5(b) NBA (a qualitative / scraped archive factor goes from
*vendored nowhere* to *one tested-split candidate in the router's filter supply*, unjudged) and D6 layer 3. Not "applied" until judged. Not a money claim.

## 1. What is tested
Whether the **net return of each arm** (RIDE / FADE / NO BET) differs by defender tier, per cell. The tier is never an input to `model_p`.
Source: NBA.com player defense dashboard 2025-26 as scraped by Muse, vendored at archive SHA `eb2b3e69e4783c51c09b10c93f86ba73ae91c0fe`
(`qualitative_data/archive_vendor/`, MANIFEST.json; 3,467 player-category rows, 0.95 MB, **compact projection**, values verbatim, upstream sha256 recorded).
Every upstream row is `verification: REPORTED`: not recomputed by the bot, so this stays shadow / candidate.
Player statistic = DIFF% (defended FG% minus shooters' normal FG%; negative = good defense) shrunk by defended-shot volume,
`diff * n/(n+300)`, `n = gp * dfga`, minimum 15 games. Tiers cut at the **frozen 2025-26 terciles** (`archive_splits.CUTS`: overall -0.465 / 1.203, rim -0.21 / 1.392):
below low cut = `tough`, above high = `soft`, else `mid`. Lineup value = minutes-weighted mean over covered players, `unknown` under 60% minute coverage.

| Filter | Cells (series) | Leaf |
|---|---|---|
| `arch_def_overall@side`, `arch_def_rim@side` | KXNBASPREAD, KXNBAGAME | `<home defense tier>><away defense tier>` (9 scored leaves) |
| `arch_def_overall@total`, `arch_def_rim@total` | KXNBATOTAL, KXNBATEAMTOTAL | tier of both lineups pooled (3) |
| `arch_def_overall@player`, `arch_def_rim@player` | KXNBAPTS, KXNBAREB, KXNBAAST | tier of the opposing lineup (3) |

`rim` = the "Less Than 6 Ft" category. Lineups come from an injected, point-in-time roster provider (names, minutes). **No box-side provider exists yet**:
until one is wired, every leaf is `unknown` and nothing is judged. `unknown` is a reported count, never a scored leaf.

Point in time: a game on day D sees a snapshot only if `asof < D` and `source_date <= D`, and only the latest qualifying one. The 2025-26 file (asof 2026-06-30,
scraped 2026-10-28/29) is therefore **invisible to games before 2026-10-29**. Known caveats: the table is keyed by player name; each player's team is as of 2025-26;
the values are frozen at last season's totals all of 2026-27 (a rookie, trade or injury return is `unknown` or stale).

## 2. Seasons already read
The 2025-26 table was read for shape and distribution only (counts, quantiles to set the frozen cuts); **no outcome, price or settlement was joined to it**.
Every NBA season through 2025-26 has been read in other tests (see H-DEPTH-PAM-5 §2). **Judged data = forward 2026-27 rows only**, no back-fill, no re-cut on forward rows.

## 3. Arms, metric, multiplicity
As H-DEPTH-PAM-7 §3: RIDE = market-favoured side, FADE = the other, NO BET. Net = payoff - ask - taker fee (`quant.costs`). Never model_p vs market.
Cluster = game (props: player-game). Clustered per-leaf mean (`quant.variance.clustered_mean`), `partial_pool`, BH q = 0.10 over leaves x 2 arms x 2 filters per cell family, one-sided (net > 0).
A leaf enters `filter_splits.json` only through the existing kept rule after its judged n; until then it is `untested`, logged, and cannot change an arm.

## 4. Judged n (variance-derived, prices only: `12_EXPLORATORY/archive_intake/judged_n.py`, run 2026-12-01)
Row-net sd ceiling 0.5, alpha 0.05, power 0.80, one-sided, `quant.variance.games_needed`. Rows per game and ICC are **assumed grids**, re-derived from measured values at the first descriptive look.

| Cell family | rows/game, ICC, leaves | units per leaf at 2c / **3c** / 5c | units, all leaves, at 3c | regular seasons at 3c (if spread evenly) |
|---|---|---|---|---|
| side | 1, 0.0, 9 | 3,864 / **1,717** / 618 | 15,456 games | 12.6 |
| total, team total | 4, 0.5, 3 | 2,415 / **1,073** / 386 | 3,220 games | 2.6 |
| props | 6, 0.3, 3 | 1,610 / **716** / 258 | 2,147 player-games | 0.2 (assumes ~10 priced player-games per game) |

Primary effect 3c. **Judged n is not reachable in 2026-27 for sides and totals; props could reach it in a season only if the roster provider exists and tiers fill evenly.**
Any earlier look is **NOT YET JUDGED** and descriptive (counts per leaf, mean net, no routing). n is not shrunk and leaves are not merged after the fact: a coarser split is a new pre-registration.

## 5. Verdict words
SUPPORTED (a leaf-arm clears BH q 0.10 net after costs at its judged n: that leaf gets that arm through the kept rule) / NOT SUPPORTED ("hypothesis closed (H-DEPTH-ARCH-1, parked for R&D)"; leaf stays RIDE / NO BET; nothing closes) / NOT YET JUDGED.

## 6. Modal outcome (pre-registered)
**NOT YET JUDGED through 2026-27**, and for most of it mostly `unknown` leaves until a roster provider lands. A positive result is a surprise and is read as one.

## 7. Overlap and guardrails
Overlaps H-DEPTH-PAM-7 (same cells, different factor: both flags may be on, filter names are disjoint) and EXP-NBADEPTH-001. Adds no cron, order or stake; `kelly_fraction` 0.
With `PM_ARCHIVE_SPLITS` off the supply is byte-identical to before (`tests/test_archive_splits.py::test_flag_off_is_identical_to_the_pre_change_filters`). No scored entry is written to `filter_splits.json`.


---

## Dated note 2026-12-02 (W137.1) — power calendar under router v2 pooling. No parameter changed.

When this split enters router v2 as a child of its parent node (flag `PM_SPLIT_POOLING`, default off), the NBA game-cell calendar at today's evidence rate (8.24 games/week, power_ledger H-EXEC-2; per-game sd 0.495; routing rule P(net>0) >= 0.90 and path e-value >= 10; no season end applied) is, for a leaf holding 1/2, 1/4 or 1/8 of the parent's games:

| true net per contract | judged alone (1/2, 1/4, 1/8) | pooled to the parent (1/2, 1/4, 1/8) |
|---|---|---|
| +0.02, +0.03 | none within 104 weeks | none within 104 weeks |
| +0.05 | none within 104 weeks | 94 / 97 / 98 weeks (2028-09 to 2028-10) |
| +0.10 | 36 weeks (2027-08-11) / 72 weeks / none | 22 / 23 / 23 weeks (2027-05-05 to 2027-05-12) |

Reading: it answers "how long if the effect is real and this size", not "will it happen"; it assumes the leaf shares the parent's effect (pooling's best case, an upper bound on its help) and ignores the offseason, so any date past the NBA season slips to 2027-28. Pooling does not make a small effect earnable this season; it makes a large one earnable at about the family's pace instead of a thin leaf's. Source: `scripts/w137_1_split_calendar.py`.
