# EXP-EXECPLACE-001 addendum: the concurrent A/B for the placement branch (W144.3, B-142)

**Last reviewed:** 2026-12-04. **Status:** PRE-REGISTERED, committed before any A/B row exists (the switch is OFF; no order carries `ab_arm`).
Separate file: `PREREG.md` (W133.2), `PREREG_W135_3_EXTENSION.md` and H-EXEC-4's `PREREG.md` are frozen and are not edited. Demo only,
Kelly 0, no real capital (Hard Rule 2). Context: `12_EXPLORATORY/placement_decision/BRIEF.md` (W141.5).

## 1. What is built (code, all OFF)
- **Assignment by game, hash parity** (H-EXEC-5 `PREREG.md` s3). `placement_branch.ab_arm(event_ticker)`: sha256(`placement-ab-v1|<game>`), first 8
  bytes, even = `branch`, odd = `control`. Game = the part of the event ticker after the series, so spread, total and moneyline of one game share
  an arm. The salt is fixed now and is never edited after a switch (editing it re-draws every game).
- **`branch` games** follow `placement_branch.branch()`. **`control` games** are placed exactly as today (own-side touch, 60 s,
  `DEMO_FILL_CANCEL_AFTER_S`); the branch is still computed and logged as `placement_branch_counterfactual`, never used.
- **Lifetime fix.** A `rest` order from the branch now carries `lifetime_s = None` (= today's 60 s at the touch). Only a `cross` order takes 20 s.
  (Before: `rest` also returned 20 s, which would have cut RIDE and MOMENTUM orders, 167 of 299 H-EXEC-4 forward fills, to 20 s.)
- **Every A/B order carries** `placement` (`branch_cross` / `branch_rest` in branch games; today's value in control games), `ab_arm`
  (`branch` / `control` / `pre_switch`), `T_switch`, `ab_game`.
- **Arming needs all of:** `PM_PLACEMENT_BRANCH` exactly `on`, the H-EXEC-4 first look recorded, and a valid ISO-8601 `PM_PLACEMENT_T_SWITCH`
  (written by the switch request). On with no valid `T_switch`: orders are placed as today and carry `ab_blocked`. Off: byte-identical orders
  (proved on a 32-row replay against a golden recorded under the pre-change code).

## 2. Population and what is compared
- **A/B population:** orders placed at or after `T_switch` (book `ARM_ORDERS`, mode `on`), by `ab_arm`. `pre_switch` orders are never in it.
- Only FADE and MODEL_FADE can cross, so `branch` and `control` differ **only on those two arms**. RIDE / MOMENTUM / POT_OF_GOLD orders are identical
  in both halves by construction and are reported as an invariance check (their fill rate and net per fill should match across halves), never as evidence.
  The comparison is therefore FADE + MODEL_FADE, per sport, per arm x family x side, game-clustered.
- **Primary 1 (fill rate) and Primary 2 (net per filled contract after the fee actually charged), pass rule, delta = 0.02, BH q = 0.10:** exactly
  H-EXEC-5 `PREREG.md` s3-s4, unchanged.
- **Judged n:** fill rate 2,108 orders per arm; net non-inferiority 15,462 filled contracts per arm (H-EXEC-5 s4, unchanged). No score is read below
  those n. Net is an interval at every look and "unjudged" until n; stopping early for harm only on the OBF boundary of H-EXEC-4 s5.
- **Time to n (ESTIMATE, from the brief's window, not measured forward):** edge-arm orders ran about 190 a day (NBA 2,332 + NHL 247 in 13.4 days), about 96 a day
  per half, so 2,108 per arm is about 22 days after `T_switch`. 15,462 fills per arm is not reached inside a season.

## 3. H-EXEC-4 is kept clean
H-EXEC-4's population stays "orders placed before `T_switch`". **Look 3 onward excludes every order placed at or after `T_switch`, both halves, with no re-cut
of fills already read at Looks 1-2.** The rule is `placement_branch.placed_before_switch(order_ts, T_switch)` (tested); the Look 3 runner applies it to the
join records' `ts`. A/B orders are a separate H-EXEC-5 population and are never pooled into H-EXEC-4. Look 2 (2026-12-08 10:00Z) reads before any switch.

## 4. Modal outcome (stated before any row)
Most likely: **fill rate rises sharply in `branch` games on the edge arms** (the brief counted 992 extra fills on 1,804 rule-flagged NBA orders; NBA fills per week about 148 to 665), **and net per filled contract falls below `control` by more than delta**, centred near the brief's -8.6c per added fill
(90% interval -13.7c to -3.5c, 62 games, counterfactual). Expected verdict at n: Primary 1 passes, Primary 2 fails, so H-EXEC-5 reads "hypothesis closed
(EXP-EXECPLACE-001 cross-on-edge as built, parked for R&D)": that test only, no cell, arm or market. The surprise this A/B exists to catch is the other direction.

## 5. One named candidate (not a finding)
**NBA MODEL_FADE, 2-6 h to start, crossed:** +0.127 per contract (90% [+0.009, +0.245]) over 53 orders in **7 games**, one of about 25 cells with no multiplicity
correction (brief). Registered as one pre-named test, no BH. Judged only at 310 filled contracts in the `branch` half of that cell (H-EXEC-4 s6 row 1 derivation:
effect +0.10, 80% power, one-sided 0.05, sd 0.5, x2 clustering) and at least 30 games. ESTIMATE: 53 crossable orders per 1.92 weeks, half to `branch`, all assumed to
fill, is about 22 weeks after `T_switch`. Until then it is descriptive.

## 6. Not claimed
No fill-rate or P&L improvement is claimed. Nothing is switched by W144.3; the switch is the operator's after Look 2 (B-142), by name, with `T_switch` written into the request.
