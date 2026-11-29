# H-DEPTH-PAM-6 — NFL QB archetype x opposing pass-defense split on KXNFLPASSYDS (pre-registration)

**Last reviewed:** 2026-11-29 (W133.3). **Status:** pre-registered, committed before any 2026 KXNFLPASSYDS settlement is joined to any leaf. Docs +
logging commit. Doctrine: DOCTRINE.md §1 (ADR-0077). **Measure moved:** DEPTH D5(b) NFL (PAM, a factor class, goes from not-built-at-this-grain
to *applied-pending*: one tested split pre-registered, logging, unjudged). It is not "applied" until judged. Not a money claim.

## 1. What is tested
ONE split at layer 3, on the existing frozen NFL player prop shadow (`passyds_strike_v1`, untouched; THIN-MARKET PREREG pricing hypothesis untouched).
The split asks whether the **net return of each arm** (RIDE / FADE / NO BET) on a QB's passing-yards ladder differs by leaf, where
**leaf = QB primary PIT archetype x opposing pass-defense tercile.** The archetype never changes `model_p` and is not an input to any probability.
- QB archetype: `qualitative_data/pam_pit/nfl/records.jsonl`, `pam_as_of('nfl', gsis_id, kickoff_date)` (point-in-time, effective_from <= date < effective_until).
  Primary = highest-weight archetype among PIT-QB-DEEP / QUICK / MOBILE / HOLD; a QB whose top weight is PIT-QB-BAL (none so far) is assigned its
  highest-weight non-BAL archetype. Unclassified QBs (no record; under 150 dropbacks in the window) are a reported count and are never a leaf.
- Opposing pass-defense tercile: `opp_dev` from the frozen model's own `factor_inputs`, cut points fixed on seasons 2020-2025 only (`12_EXPLORATORY/pam_nfl/opp_dev_cuts.json`, built by `opp_dev_cuts.py` from past games only:
  soft >= +1.22, stiff <= -12.66 passing yards vs the league prior, n = 3,221 defense-games; frozen with this commit). Leaves: `opp_soft`, `opp_mid`, `opp_stiff`. 4 x 3 = **12 leaves**.
- Archetype features, fit (seasons 2020-2025 only, hard-guarded at 2026-06-30), snapshots (one per 2026 game week) and unbuilt signals
  (true pressure, coverage faced, snap share, formation / motion) are documented in `pam/nfl_pit_archetype.py`. Pressure is proxied by (QB hit or sack) per
  dropback because nflverse participation `was_pressure` has no 2026 rows: registered gap, never read as true pressure.

## 2. Markets, prices, arms
- Market: KXNFLPASSYDS strikes, each strike a YES = passing yards strictly above floor_strike. Prices = the shadow writer's own order book rows (`yes_ask`, `no_ask`, `mid`, `spread`).
- Entry slot: **pre2h** (primary; not in the T1 band, not credited to the T1 cell). pre24h is a secondary read when it exists; pre30 is not scored.
- Rows used: two-sided books with 0.10 <= mid <= 0.90. One snapshot per strike per slot (the last before kickoff).
- **Arms per leaf:** RIDE = buy the side priced >= 0.50; FADE = buy the other side; NO BET. Net = payoff - ask - taker fee (`quant.costs`, KXNFLPASSYDS, prelive). Never model_p vs market.

## 3. Fit / judge / pooling / multiplicity
- Judged on **forward 2026 rows only** (rows with `ts_utc` >= the first row of the writer's 2026 season: 2026-11-17 for pre30/pre2h). No back-fill, no 2025 rows.
- Cluster = QB-game (one QB in one game). Per-leaf mean net with clustered SE (`quant.variance.clustered_mean`); partial pooling across leaves (`partial_pool`); BH q = 0.10 over 12 leaves x 2 arms = 24 tests, one-sided (net > 0).
- **Judged n (derived from variance, prices only; `12_EXPLORATORY/pam_nfl/judged_n.py`, run 2026-11-29 on 112 QB-games of ladders):** row net sd 0.427, rows per QB-game 7.25,
  within-QB-game ICC 0.042 (simulated from each game's own price ladder), alpha 0.05, power 0.80, one-sided.
  Required **QB-games per leaf**: 492 at a 2c net lift, **219 at 3c** (pre-registered primary effect), 79 at 5c. At 3c over 12 leaves that is **2,626 QB-games**.
- **Judged n is not reachable in 2026.** The writer logs about 10 priced QB-games a week (112 through week 11); a full season (regular + playoffs) is about 190, about 16 per leaf.
  At that rate 219 per leaf takes about 14 seasons. **There is no first look in 2026 and no earlier look is a verdict.** The first *descriptive* checkpoint (counts per leaf, mean net, no verdict word, no routing) is the end of the 2027 regular season; the
  first look that can issue a verdict is whenever every leaf reaches its judged n. n is not shrunk, the leaf count is not shrunk after the fact, and a coarser split (for example 4 archetype leaves, or HOLD vs rest) is a **new
  pre-registration** with its own n, made only by the operator.

## 4. Verdict words
SUPPORTED (a leaf-arm clears BH q 0.10 net after costs at its judged n -> that leaf gets that arm, class 4 interpreted, router challenger next) / NOT SUPPORTED (no leaf-arm earned at judged n -> "hypothesis closed (H-DEPTH-PAM-6, parked for R&D)": the leaf stays RIDE / NO BET; nothing closes) /
NOT YET JUDGED (any look below judged n). Only the third is possible before every leaf reaches n.

## 5. Overlap and modal outcome
- Overlap: same rows as THIN-MARKET and the frozen `passyds_strike_v1` arm; this hypothesis reads prices and the logged archetype only, adds no cron, no order, no stake, `kelly_fraction` 0.
- **Modal outcome (pre-registered): NOT YET JUDGED for years, then no leaf-arm earned.** A positive result would be a surprise and is treated as one (no multiplicity-free read, no single-leaf headline).

## 6. Part B contract (logging)
`PM_PAM_NFL_LOG=1` adds a `pam_nfl` object to each PASSYDS shadow row (status ok / unclassified / error, gsis id, record id, weights, top, confidence). Default OFF. `model_p`, `model_id`, `model_sha256` are unchanged by construction (test `test_pam_nfl_pit.py`).
The run line must report classified / unclassified QB counts; an unclassified rate above 25% of QB-games is a Q6 concern, not a number to bury.

## 7. Operational definitions
point-in-time = a record is visible only for `effective_from <= as_of < effective_until`; profile window = regular-season plays in the prior and current season strictly before the snapshot date; positions come from the nflverse roster of the snapshot season
(small leakage: a player's listed position is the season roster's, known at the time except for mid-season position changes; reported, not corrected).
