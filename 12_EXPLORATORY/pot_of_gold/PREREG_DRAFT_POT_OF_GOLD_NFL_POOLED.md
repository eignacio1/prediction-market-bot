# DRAFT for the window: pooled pot-of-gold COMBO test, NFL same-game + NFL multigame + NBA multigame — EXP-COMBOPOOL-001 / H-COMBO-POOLED-1 (W159.4)

**Status: DRAFT. NOT FROZEN.** A draft under Wave 159 common rule 4 (B-198, ruled 12-08 19:44 PT); the window approves it **by name** (`PREREG_DRAFT_POT_OF_GOLD_NFL_POOLED.md`) under the operator's 12-08 22:14 PT delegation,
then flips the three switches one per green evening (`switch_on_nfl/SWITCH_ON_PACKAGE.md`). Until then `PM_NFL_COMBO_SHADOW`, `PM_NFL_MULTIGAME_COMBO` and `PM_MULTIGAME_COMBO` stay OFF and nothing here is a pre-registration.
**Last reviewed:** 2026-12-15. Measures: BREADTH **B4** (+1 NFL same-game family logging, +1 NFL multigame, +1 NBA multigame) and PROOF **P3** (the next look and its modal outcome). Arm: pot of gold, retail-flow class
(DOCTRINE section 6; operator 10-16: "beating buddy off his phone placing parlays, that's the first step").

**Not edited by this file:** `nfl_combos/PREREG.md`, `PREREG_BANDS.md`, `PREREG_EXT_PLAYER_LEGS.md` (EXP-NFLCOMBO-001/-003/-002), `pot_of_gold/MULTIGAME_PREREG.md` (EXP-NBAMULTI-001), `COMBO_PREREG*.md`, every ledger, writer and MODEL_ID.
**Relation to PR #786's `PREREG_DRAFT_MULTIGAME_POOLED.md` (H-MULTIGAME-POOLED-1):** that draft pools NBA + NFL **multigame** only. This one is the superset: the same test and the same constants, plus the NFL **same-game** stratum, so the window
approves **one** of the two, not both. If this one is approved, H-MULTIGAME-POOLED-1 is marked "superseded by H-COMBO-POOLED-1, never frozen" in the same DECISION_LOG row. If the window prefers the narrower one, drop section 2's stratum S1; nothing else changes.

## 0. Modal outcome, stated first (before any row)
**Coverage only, no verdict, P ~ 0.9 for the pooled test; P ~ 0.97 that the two NFL strata together never reach look 1 (20 scored slate-days) this season.**
- The first read reports, per stratum: combos seen, share inside the window, share fully priced, share quoted, scored slate-days — and nothing about edge.
- **Where the n comes from, derived not measured:** the NFL strata add roughly **0 (same-game) and 3-7 (multigame)** scored slate-days by 01-10 (section 4); the pooled count reaches 20 only through the **NBA multigame** stratum, nightly to mid-April.
  So the NFL switch-ons buy **coverage numbers and a stratum that exists for the 2027 season**, not an NFL verdict this season. Said plainly because the block exists to make them switch-on-ready, and they are cheap to run, not because they decide anything now.
- "Does not beat the market" here is a routing result: the combo family routes to ride / no bet in these leaves and the hypothesis is closed as "H-COMBO-POOLED-1 closed (parked for R&D)". No cell, market or arm closes.

## 1. Hypothesis and unit
- **H-COMBO-POOLED-1:** across scored slate-days, Kalshi combos priced by the sport's own engine and routed to a non-ride arm (pot_of_gold, fade_yes, fade_no; the flat `pick_arm` rule: edge after ask + default fee >= 0.03) net **above zero per contract after the exact entry price
  and the default fee**, held to settlement. Pooled across strata and leaves: a **mechanism-level** test (B-198(a)), not a leaf-level one.
- **Unit: the slate-day, per stratum** = the UTC date of the combo's EARLIEST game's Kalshi event suffix. Combos on one slate-day share games, so a slate-day is one cluster. It **counts** only if it has at least one scored row.
- **Scored row** (the frozen filters of each stratum's own PREREG, unchanged): `engine_p` present, a quote to buy at (ask for the YES arms, bid for fade_no), `flags` empty (this drops every moneyline-leg row until the Kalshi tie rule is verified, `ml_tie_rule_unverified`),
  NBA only: `mc_se <= 0.01`; arm != ride / no_bet; settled. **One row per combo:** the combo's LAST row inside a band (smallest `minutes_to_tip` with a band tag), chosen on the row's own timestamp and tag, never on an outcome. NFL multigame and NBA multigame have at most one row a combo by construction.
- **Statistic:** per slate-day, the mean net per contract of its scored rows; the pooled value is the mean of slate-day means over all (stratum, slate-day) pairs, each weight 1. Each stratum's own mean and day count are reported beside it, **never as a separate verdict**.
- **Strata (the only three; each pooled only if its rule below holds):**
  | | writer | MODEL_ID | ledger | flag | window | pricing |
  |---|---|---|---|---|---|---|
  | S1 NFL same-game | `scripts/nfl_combo_shadow.py` | `nfl_combo_shadow_w142_1` | `NFL_SAME_GAME_COMBO.jsonl` | `PM_NFL_COMBO_SHADOW` (on the cron line) | 0-48 h, bands T1/T2/T3 | exact enumeration of the game's joint (margin, total) board; `mc_se` 0 |
  | S2 NFL multigame | `scripts/nfl_multigame_combo_shadow.py` (PR #786) | `nfl_multigame_combo_w156_4` | `NFL_MULTIGAME_COMBO.jsonl` | `PM_NFL_MULTIGAME_COMBO` (on the cron line) | earliest game 15-60 min (T3) | product over games of each game's board price; independence across games declared |
  | S3 NBA multigame | `scripts/nba_combo_shadow.py` multigame pass | `nba_multigame_combo_w144_4` | `NBA_MULTIGAME_COMBO.jsonl` | `PM_MULTIGAME_COMBO` (deploy/demo_fill.env) | earliest game 15-60 min (T3) | product over games of each game's joint draws; independence declared |
- **Pooling rules (inherited, restated):** S1 pools only rows with `line_source = "kalshi_ladder"` (what the box produces; PREREG_BANDS: schedule-anchored rows are a separate stratum, never pooled; none exist on the box). S3 rows whose `inputs_box_latest` is more than 2 days older than the game are a separate stratum, never pooled.
- **Never scored:** any row with `ts_utc` before **T0**, the UTC time the window flips that stratum's switch (written in DECISION_LOG and in the box readback). **No row of an existing ledger is scored** (Wave 156 rule 3); the NBA multigame ledger has none while its flag is OFF, and a row before T0 is excluded.
  The fills question is out of scope: nothing here places an order; this is the same shadow measurement as each stratum's own PREREG, pooled.

## 2. What this amends, for SCORING only, once approved
1. **EXP-NBAMULTI-001 (`MULTIGAME_PREREG.md`):** its "250 scored rows per leaf from >= 40 slate-days" is a leaf-level judged n (the B-198(a) conflict, flagged in the Wave 156 window decisions as the condition of `PM_MULTIGAME_COMBO`). The leaf table
   (games {2, 3+} x legs {2-3, 4-6, 7+} x team-market leg {yes, no}) stays as **description only**: counts and coverage per leaf, each reported in a band below the judged-n bar (operator D10, 12-04), never a verdict. The verdict is the pooled one here.
2. **EXP-NFLCOMBO-001 / -003:** the same replacement of the 8-leaf and per-band judged n (250 rows per leaf from >= 40 games), which cannot be reached this season (PREREG.md's own section "Can it be reached this season? No"). Frozen texts are not edited; this draft says what is scored instead.
3. Everything else in those PREREGs (population, window, price rule, fee multiplier unverified, ML tie flag, 5% hash sample of unquoted, caps) is unchanged and binding.

## 3. Sequential looks, test, power, decision date
- **Looks:** the first **Tuesday 10:00Z on or after** the pooled scored slate-day count reaches **20, 40, 60, 80**; one look per Tuesday at most. The count is computed from field presence and the settled flag only (`scripts/nfl_pot_of_gold_readback.py` prints `eligible`: priced AND quoted AND flags empty, an upper bound because the NBA `mc_se` gate is a value
  and is not read). Between looks no mean, interval, e-value or verdict is computed or printed (no peeking).
- **Test:** an anytime-valid bounded-payoff betting e-process (predictable plug-in bets; Waudby-Smith and Ramdas, JRSSB 2024; the family EXP-POTEVID-001 and #786's draft use) on the slate-day means, payoff in [-1, +1]. Reject H0 (mean <= 0) at **e >= 20**
  (one-sided 0.05, valid at every look, so the four looks cost no alpha beyond the threshold). No variance estimate enters the test.
- **sd, said plainly:** the **slate-day sd is unmeasured**: no combo slate-day has been scored. Committed per-contract numbers only: **0.40** (COMBO_PREREG.md, sqrt(p(1-p)) at p ~ 0.2, derived) and **0.26** (EXP-POTEVID-001, measured, one pot-of-gold contract, `pot_summary_20261203.json`).
  Two lower sds are labelled assumptions.
- **Smallest |net| per contract the n can detect at 80% power** (one-sided 0.05; the block convention 2.5 x sd / sqrt(n), STEPBACK_W150_1). **A floor on what the e-process can detect:** it needs at least this n and somewhat more (the price of validity at every look; the factor is unmeasured until simulated at the first look).

  | pooled scored slate-days n | sd 0.10 (assumed) | sd 0.20 (assumed) | sd 0.26 (measured) | sd 0.40 (derived) |
  |---|---|---|---|---|
  | 20 | 0.056 | 0.112 | 0.145 | 0.224 |
  | 40 | 0.040 | 0.079 | 0.103 | 0.158 |
  | 60 | 0.032 | 0.065 | 0.084 | 0.129 |
  | 80 | 0.028 | 0.056 | 0.073 | 0.112 |

  Read: at n = 80 a pooled net of 5c is detectable only if the slate-day sd is about 0.18 or lower; at the committed 0.26-0.40 the smallest detectable net is 7-11c. At n = 20 it is 14-22c. The test is built to learn whether the pot-of-gold route is large, not to find a small one.
- **Decision date this season:** the first Tuesday 10:00Z on or after **2027-04-13** (the NBA regular season is about over): whatever n exists then is read once, at its power, with its smallest detectable net printed beside it.
  **NFL coverage-only read** (S1 and S2, regardless of n): the first Tuesday 10:00Z on or after **2027-02-16** (after the Super Bowl): counts only.

## 4. Reachable n (derived from committed counts; not measured on the box)
Scored = priced AND quoted. The only quote evidence is each stratum's own committed count; the product of the two marginal shares assumes independence, which is **unmeasured** (quotes may sit on simpler combos, which would raise the product).
| stratum | quoted share (committed) | fully priced share (committed) | open combos per game-day (floor) | expected scored combos per game-day | game-days 12-20 .. 01-10 | expected scored slate-days |
|---|---|---|---|---|---|---|
| S1 NFL same-game | 5 of 4,024 = 0.12% (11-29) | 62 of 4,024 = 1.5% (11-29) | ~4,000 (whole slate) | ~0.07 | ~10 | **~0** |
| S2 NFL multigame | 11 of 4,397 = 0.25% (12-09) | 15.4% game-legs only (12-09) | 1,606 (12-13) - 2,760 (12-10) | ~0.6 - 1.1 | ~10 | **~3 - 7** (1 - e^-x per day) |
| S3 NBA multigame | 6.3% show an ask (12-04) | ~51% (300-combo sample, 12-04) | >= 29,414 over the open window | tens a night before the 590-row/day cap | nightly to mid-April | **reaches 20 about 3-4 weeks after T0 if most nights score; 80 around mid-March if all do** |
So the pooled count's first look (20) depends on S3 being on. **S1 is switch-on-ready for coverage and for the 2027 season, and is expected to score nothing in 2026.** Estimated, not measured; the first box day replaces every number in this table.

## 5. Cost, surface, and what this draft does not do
- Surface (Hard Rule 14): S1 +1 cron (already registered, paused; install = the named task `nfl_combo_shadow_install`); S2 +1 cron (registered paused by #786; install task prepared in `SWITCH_ON_PACKAGE.md`, not run); S3 +0 (the :41 cron is live; the flip is one line in `deploy/demo_fill.env`).
  Memory per runner on fixtures, the readback per runner and the prepared diffs: `switch_on_nfl/SWITCH_ON_PACKAGE.md`. All three stay OFF until an evening is green (>= 280 MB every hour 00Z-07Z) and the window flips them one per evening, rolled back on the first red.
- Not claimed: no fills, no edge, no verdict, no order path, no Kelly. The pricers do not price half / quarter markets, any leg they cannot parse, or (without the player layer) player props; an unpriced leg makes `engine_p` null and the row is never scored.
- **Approval line the window pastes into DECISION_LOG:** "Approved by name: PREREG_DRAFT_POT_OF_GOLD_NFL_POOLED.md (H-COMBO-POOLED-1), draft -> frozen as PREREG_POT_OF_GOLD_NFL_POOLED.md at T0 of the first stratum switched on; H-MULTIGAME-POOLED-1 superseded, never frozen."
