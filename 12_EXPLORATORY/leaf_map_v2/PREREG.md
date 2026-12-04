# Leaf map challenger (LEAF-MAP-V2-FWD): pre-registration (W141.2 / B-152)

**Written:** 2026-12-04 (W141.2), committed before the challenger file exists and before any forward row carries its arm.
**Last reviewed:** 2026-12-04. **Status:** PRE-REGISTERED, rule only. The frozen artifact's sha256 is appended in the "Freeze record" at the
bottom by the commit that adds the file, and that commit lands before the router logs a single challenger arm (it is logged only once the
code is deployed to the box). After the freeze record this file is never edited; a change starts a new pre-registration.
**Serves:** DEPTH D6 layers 4-5, PROOF P1/P3. Operator SW-10 D2 (2026-12-03 16:33 PT): v1 stays frozen until LEAF-MAP-FWD reaches its judged n;
v2 is built alongside as a pre-registered shadow challenger and routes nothing until it earns it. Brief: `12_EXPLORATORY/leaf_map_export/V2_BRIEF.md`.

## What the challenger is
`decision_trees/leaf_maps/leaf_map_challenger_w141.json`, map key `challenger_w141`, logged as candidate `leaf_challenger_w141` in
`router_candidates` on every row of every sport, beside v1. It is built by `12_EXPLORATORY/leaf_map_v2/build.py` from the W110.5 corpus
(the same rows and the same 70/30 game split that fit v1) and the router v2 map:
- **Keys:** router v2's 900 leaves (v1's 365 plus 535 v1 never saw), so a live row finds its leaf (GG-2010).
- **Arm:** router v2's arm for the leaf (pooled P(net>0) >= 0.9 AND e-process >= 1/alpha, W115.1). At freeze every arm is NO_BET (0 of 900 armed).
- **Shape:** v1's record (`arm, thin, fit, fit_rows, fit_games, test, bh`), so `coverage.d6_layers` and `stump_root` read it.
- **Fit for thin leaves:** per-arm mean net on the FIT window for every seen leaf, thin or not. Fit fields only; they never choose the arm
  (the arm is v2's), they let a cell's stump root decide from a pooled family posterior (`stump_root`, 30 pooled fit rows).
- **Held-out count:** `test: {"test_n_games": n}` from the same split, exactly as `held_out()` does. Descriptive; never read by the arm choice.
- v1 (`leaf_map.json`, sha256 `14cb271e...73ec`) and `leaf_maps/leaf_map_v2.json` (sha256 `79f46cb4...ad5`) are not edited. `PM_LEAF_MAP_VERSION`
  is not set and the router default stays v1: **orders follow v1 only.**

## Population
Forward shadow rows (`PREGAME_SHADOW` ledgers and `data/shadow/nhl`) for NBA, NHL and NFL game cells whose router block carries a
`leaf_challenger_w141` entry with the frozen `map_sha256` and whose `start_time_utc` is after the box deploy time recorded in the W141.2
handoff (a game whose first snapshot predates the deploy is not forward). Deduped as `quant/retro_route.dedupe`, settled. MLB is idle until 2027
and is out of scope here. No orders, no stakes, no `kelly_fraction` change. Paper rows, not fills (GG-527).

## What is scored, per leaf
Net per contract after the exact Kalshi taker fee at the taker price, held to settlement (`retro_route.side_net`); a NO_BET contributes 0.
Mean pooled over rows, 90% game-clustered bootstrap (2000 resamples, seed 141), one-sided.
1. **Arm table (descriptive, all 900 leaves):** each of RIDE, FADE, MODEL_FADE, MOMENTUM, the forward net per leaf. This is the held-out net per
   arm that D6 layer 5 names; it is what a later re-fit would learn from. It is reported, not a verdict.
2. **T-A, challenger vs v1 (paired):** on rows where the two arms differ, d = net(challenger arm) - net(v1 arm). At freeze the challenger is NO_BET
   everywhere, so T-A is defined only on leaves where v1 routes an arm (the 113, the same data LEAF-MAP-FWD scores): it asks whether taking no
   bet there beats v1's arm. Leaves where both are NO_BET are identical by construction and are not tested.
3. **T-E, earning:** a leaf-arm pair earns when, at the judged n, its one-sided lower bound on mean net is above 0 and it is BH-rejected
   (q = 0.10 across all leaf-arm tests that reach n). A pair that earns is a candidate arm for the leaf in the *next* map. It switches nothing.

## Judged n
Per leaf 15 forward games with at least one row in the leaf (the same as LEAF-MAP-FWD, for comparability); pooled 60 forward games per sport.
Scored once per test when its n is reached; no peeking at an interval before then. A later look needs a new pre-registration.

## Layer 5 rule for the challenger
D6 layer 5 stays as `coverage.d6_layers` defines it: a leaf with `test_n_games >= 10` (a game count). The challenger carries the held-out counts
the export used to drop, so it credits more cells than v1 does; the W141.2 handoff reports the count and the net-based reading beside it.
**A forward game counts toward a leaf's judged n only if the leaf's arm table is scored on it (a NO_BET leaf's games count for the arm table, since
the table scores all four arms, and not toward T-A).** This file does not change the D6 definition.

## Who decides a switch
Only the operator. The challenger routes nothing until (a) LEAF-MAP-FWD has read out (v1's judged n), (b) T-E has an earned leaf-arm pair,
and (c) the operator approves, in a dated DECISION_LOG line, a map built from the earned pairs under its own pre-registration. Nothing in this
file or the router changes an order, a size or the default map version.

## Pre-registered expectation (stated before data)
The challenger is NO_BET on every leaf and logs that on every row. Modal outcome at the first looks: most of the 900 leaves never reach 15 forward
games before NFL ends (January) and the NBA/NHL seasons thin them; T-A shows nothing separable from LEAF-MAP-FWD; T-E earns no pair; moneyline
cells reach layer 4 as stumps (NO_BET), not as earned arms. Router v2's power calendar dates the first earned arm to 2027. Stated before the data.

## Reading the result
A leaf-arm that does not earn is "routed to ride / no bet in this leaf", not a verdict on a market; the hypothesis "this leaf has an arm that clears
zero after costs at this n" is closed for that look only and parked for R&D (DOCTRINE §1b). No cell, market or arm closes.

## Out of scope
Orders, sizing, `PM_LEAF_MAP_VERSION`, factor filters as splits, model changes, MLB, the D6 definition, props (covered by `nba_props`).

## Freeze record (appended 2026-12-04, W141.2; nothing above is edited after this)
- **Artifact:** `decision_trees/leaf_maps/leaf_map_challenger_w141.json` == `12_EXPLORATORY/leaf_map_v2/leaf_map_challenger_w141.json`, sha256
  `c9817e45262dd7467c8c025e464429283c2150bcff620c91ee9bf829aff0134b`. 900 leaves, 0 armed. Pinned by `tests/test_w141_2_leaf_challenger.py`.
- **Provenance caveat (the rule above is unchanged by it):** the 365 seen leaves keep `results.json`'s fit / fit_rows / fit_games / thin / test exactly
  as v1 exports them. The local scratch corpus (`PM-scratch/w111_3`, 108,439 deduped rows, 380 fit / 163 held-out games) is NOT the frozen corpus
  (106,430 rows, 375 / 161): no start-time or ts cutoff reproduces `results.json` (181 of 365 leaves differ at the 11-11 cut, 105 at the best cut tried).
  The per-arm fit of the 189 thin leaves therefore comes from the scratch corpus's own 70/30 split, tagged `fit_src` in each record. Those
  means are fit-window only, never choose an arm (arms are router v2's), and feed only `stump_root`'s pooled sign. Rebuilding on the exact W110.5
  corpus needs the box-pulled rows from that run; that is not on this machine.
- **Memory (measured, Python heap, `_cand_ev` load):** +0.85 MB heap (peak 1.07 MB), +1.7 MB max RSS delta, per process that loads candidates.
- **Box deploy time** (forward starts after it) is recorded in the W141.2 handoff.

## Erratum 1 (appended 2026-12-04, W141.2; the rule and the artifact are unchanged)
Box `candidate_arms_read` 20261204T1507Z: NBA 406 rows all NO_BET; **NHL 194 rows, 9 logged `RIDE`**. A row with no `band` skips the leaf map
(`router.route` falls to the legacy ride / fade / pot tables) and the candidate logger recorded that tree as the arm. `router_v2` / `nhl_v2` carry the
same artifact (894 NHL RIDE of 4287); not changed here. For this challenger the arm is the MAP's arm only. Fix (this PR): a row the map did not
decide logs `arm: NO_BET`, `leaf_id: null`, `reason: map_not_applied_no_band:...`. **Scoring rule:** a row counts toward any leaf or arm-table test only if its
`leaf_challenger_w141.leaf_id` is non-null; rows logged before the fix deploys (identified by `arm: RIDE` with `leaf_id: null`) are excluded.
NFL had no challenger rows in that 72-hour window (its rows predate the deploy or none ran); not yet seen.
