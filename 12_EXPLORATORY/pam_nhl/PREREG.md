# H-DEPTH-PAM-8 — NHL goalie archetype x shot-danger mix split on KXNHLTOTAL (pre-registration)

**Last reviewed:** 2026-11-30 (W136.2). **Status:** pre-registered, committed before any 2026-27 KXNHLTOTAL settlement is joined to any leaf. Docs +
data commit, no router change. Doctrine: DOCTRINE.md §1 (ADR-0077). **Measure moved:** DEPTH D5(b) NHL (PAM, a factor class, goes from
absent to *applied-pending*: archetypes built and logged, one split pre-registered, unjudged). It is not "applied" until judged. Not a money claim.

## 1. What is tested
ONE split at layer 3 on the NHL game-total ladder (`KXNHLTOTAL`, NHL_GAME_TOTAL cell, existing shadow arms untouched). The question: does the
**net return of each arm** (RIDE / FADE / NO BET) differ by leaf, where **leaf = goalie-pair class x game shot-danger tercile.** The archetype never
changes `model_p` and is not an input to any probability.
- Goalie archetype: `qualitative_data/pam_pit/nhl/records.jsonl` (`pam_as_of('nhl', nhl_player_id, game_date)`, point-in-time). Each confirmed starter's
  PRIMARY archetype = its highest-weight id. STOP = PIT-NHL-G-HD or PIT-NHL-G-CTRL; LEAK = PIT-NHL-G-LEAK; everything else NEUTRAL.
  Pair score = #STOP - #LEAK over the two confirmed starters. **Goalie-pair class:** STRONG (score >= 1), NEUTRAL (0), WEAK (<= -1).
- Starter source: the W128.1 `goalie@game` confirmed-starter path (`decision_trees/filters/nhl_depth.py`, Muse goalie snapshots). A game whose
  starter is not confirmed at the entry slot, or whose goalie has no record (under 400 shots against in the window), is a **reported count and never a leaf.**
  Name -> NHL id goes through the roster table; an unmatched name is the same reported count. This mapping is untested at scale (gap below).
- Shot-danger mix: team mix = TOI-weighted mean `danger_share` (unblocked attempts within 25 ft of the attacked net / all unblocked attempts) of the
  team's top 12 forwards by window TOI, from the point-in-time profile at the game date. **Game mix = mean of the two teams' mixes.** Terciles are
  cut on 2025-26 only (profile 2026-06-01, mean of the two teams over all 496 team pairs; `danger_cuts.json`, built by `danger_cuts.py`):
  LOW <= 0.4946, HIGH >= 0.5110. Frozen with this commit. Leaves: `mix_low`, `mix_mid`, `mix_high`. 3 x 3 = **9 leaves**.
- Archetype features, fit (2025-26 only, hard-guarded at 2026-06-30, test-enforced), snapshots and the registered gaps are in
  `pam/nhl_pit_archetype.py`. Not available: rush / cycle, defensive-zone starts, PP / PK time on ice, expected goals, 2015-2024 seasons.

## 2. Markets, prices, arms
- Market: KXNHLTOTAL strikes, YES = total goals strictly above floor_strike. Prices = the shadow writer's own order-book rows (`yes_ask`, `no_ask`, `mid`, `spread`).
- Entry slot: the last pre-game snapshot at or after the starters are confirmed. Rows: two-sided books with 0.10 <= mid <= 0.90; one snapshot per strike.
- **Arms per leaf:** RIDE = buy the side priced >= 0.50; FADE = buy the other side; NO BET. Net = payoff - ask - taker fee (`quant.costs`, KXNHLTOTAL). Never model_p vs market.

## 3. Fit / judge / pooling / multiplicity
- Judged on **forward 2026-27 rows only**, entry slot after this commit. No back-fill, no 2025-26 rows (they are the fit set).
- Cluster = game. Per-leaf mean net with clustered SE (`quant.variance.clustered_mean`); partial pooling across leaves (`partial_pool`); BH q = 0.10 over 9 leaves x 2 arms = 18 tests, one-sided (net > 0).
- **Judged n (derived from variance, prices only; `12_EXPLORATORY/pam_nhl/judged_n.py`, output `judged_n.json`):** net sd ceiling 0.5, 4.0 rows per game, within-game ICC 0.5 (grid, not fitted;
  the NHL total ladder), alpha 0.05, power 0.80, one-sided. Required **games per leaf: 2,415 at a 2c net lift, 1,073 at 3c (pre-registered primary effect), 386 at 5c.** At 3c over 9 leaves that is **9,660 games**
  (7.4 regular seasons if games spread evenly; about 1,312 games a season).
- **Judged n is not reachable in 2026-27.** There is no first look in 2026-27 and no earlier look is a verdict. The first *descriptive* checkpoint (counts per leaf, mean net, no verdict word, no routing) is the end of the 2026-27 regular season; the first
  look that can issue a verdict is when every leaf reaches its judged n. ICC and rows per game are replaced by measured values at that checkpoint and n is re-derived; n is not shrunk, the leaf count is not shrunk after the fact, and a coarser split is a **new
  pre-registration** with its own n, made only by the operator.

## 4. Verdict words
SUPPORTED (a leaf-arm clears BH q 0.10 net after costs at its judged n -> that leaf gets that arm, router candidate next) / NOT SUPPORTED (no leaf-arm earned at judged n -> "hypothesis closed (H-DEPTH-PAM-8, parked for R&D)":
the leaf stays RIDE / NO BET; nothing closes) / NOT YET JUDGED (any look below judged n). Only the third is possible before every leaf reaches n.

## 5. Overlap and modal outcome
- Overlap: same rows as the NHL total-ladder shadow arms and EXP-NHLDEPTH-001's goalie@game split and EXP-W118.3-GOALIE (those ask whether a confirmed backup moves a price or an arm; this one asks whether the goalie's archetype and the
  game's shot mix change which arm earns). No cron, no order, no stake, `kelly_fraction` 0, router not wired.
- **Modal outcome (pre-registered): NOT YET JUDGED for years, then no leaf-arm earned.** A positive result would be a surprise and is treated as one (no single-leaf headline).

## 6. Wiring contract (later, not in this PR)
The records are readable by `decision_trees/pam_splits.load_pit('nhl')` (W135.2 adapter) with no new code. A router candidate needs: an NHL entry in `PAM_CELLS` / `FAMILIES_BY_SPORT`, which is a registry edit in its own pre-registered PR.

## 7. Operational definitions
point-in-time = a record is visible for `effective_from <= as_of < effective_until`; the profile window = regular-season games in the prior and current season with `game_date_et` strictly before the snapshot date, and a snapshot is effective the day AFTER the
games it uses. Records are change-only (new record when the id set changes, any weight moves >= 0.10, or confidence moves >= 0.10); a record stays valid until that player's next one.
