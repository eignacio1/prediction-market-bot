# NHL routing v2 — DRAFT (W159.2, 2026-12-16)

**Status: DRAFT for Earl. Not wired, not switched, router untouched.** Approval is after Look 3 (a router change alters H-EXEC-4's order stream).
Evidence is recorded looks and committed backward tables only (COMMON_RULES_W159 rule 3); no forward row was read or scored; every number is
transcribed from a committed file. Files here: this note, `leaf_table.md` (generated), `nhl_routing_v2_draft_map.json` (the v1 map with the NHL
leaves re-routed; every non-NHL leaf byte-identical), `build_draft.py` (rebuilds both from the committed inputs; `--check`), and
`scripts/nhl_order_stream_by_leaf.py` (read-only per-leaf order counts; box task `nhl_order_stream_by_leaf`, for the window to run).

## 1. The proposal in five lines

1. **NHL has 30 leaves with a live arm in the v1 map** (of 94 NHL keys; the other 64 are already NO_BET). Nothing recorded supports an arm in any of them:
   none of the 30 has a forward interval entirely above 0, none is BH-rejected, and the whole NHL map loses going forward (**POOLED|NHL −0.0265 per contract,
   90% [−0.0446, −0.0090], 167 games with a position, sd 0.140, detectable about 0.027** — the n can see an effect this size).
2. **Draft: 20 leaves go to NO_BET** (all 14 game-total and all 6 moneyline leaves). 5 of them (code N1) have a forward interval entirely below 0; 15 (code N2) span 0
   and are NO_BET because nothing supports an arm there, not because they were shown to lose (detectable 0.041 to 0.297, median 0.11).
3. **10 puck-line leaves keep their arm** (code H), per the block's hold for H-POOLED-1's population. The column "If Earl releases the hold" shows what the same rule gives: NO_BET on all 10.
4. **H-POOLED-1's sample does not move under any version of this draft** (§4): it scores shadow rows, not router orders. The hold does not protect it. Earl may want to rule on that.
5. **Orders stop only if one more thing is true** (§6): 20 kept NHL filter splits can re-arm a NO_BET leaf in the router today. The map change alone is an upper bound on the order reduction.

## 2. The rule (written once, after the 12-05 looks were recorded: a draft, not a test)

| Code | Applies to | Result |
|---|---|---|
| H | NHL_PUCK_LINE leaf with a live arm | keeps its live arm (the block's instruction) |
| N1 | any other leaf whose live arm's recorded forward 90% interval lies entirely below 0 | NO_BET |
| N2 | any other leaf | NO_BET: the interval spans 0, no BH rejection, and no recorded look or committed backward table gives the family a routable arm with a lower bound above 0 that also held forward |

"NO_BET" here is a routing result for that leaf (ADR-0077): it says the arm did not clear zero after costs at the n reached. It closes no cell, market or arm; the
hypothesis is closed for these leaves under LEAF-MAP-FWD (parked for R&D), shadow rows keep logging, and a later map can re-arm a leaf the day a test earns it.
RIDE is not proposed anywhere: it was the live arm in 10 of the 30 leaves and all 10 forward means are negative (it pays the spread; "ride the market" is a trade, not a no-bet).

## 3. Leaf by leaf

Forward = LEAF-MAP-FWD first look, 2026-12-05 08:50Z, `12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_LOOKS.json` (net per contract after costs, game-clustered, n = games with a position).
sd and detectable from the committed power note (`power_ledger/look_notes/retro_route__LEAF_MAP_FORWARD_LOOKS_power.md`: detectable = 2.486 × sd / √n, 80% power, one-sided 0.05).
Backward held-out = the v1 map's `test` field for the live arm (W110.5, the latest 30% of games; "none" = the leaf reported no held-out games).

<!-- LEAF_TABLE -->

**NHL_GAME_TOTAL (14 live leaves)**

| Leaf (tier/bin/move) | Live arm | Forward n | Forward mean net | 90% interval | sd | Detectable | Backward held-out (live arm) | Proposed | Code | If Earl releases the hold |
|---|---|---|---|---|---|---|---|---|---|---|
| T1/4/na | MODEL_FADE | 116 | -0.0336 | [-0.0845, +0.0186] | 0.338 | 0.078 | none | **NO_BET** | N2 | n/a |
| T2/2/down | MOMENTUM | 90 | -0.0282 | [-0.1144, +0.0594] | 0.501 | 0.131 | -0.086 [-0.223, +0.057], 39 g | **NO_BET** | N2 | n/a |
| T2/2/flat | RIDE | 122 | -0.0524 | [-0.0893, -0.0154] | 0.248 | 0.056 | -0.063 [-0.115, -0.010], 62 g | **NO_BET** | N1 | n/a |
| T2/2/up | MOMENTUM | 77 | +0.0763 | [-0.0184, +0.1663] | 0.493 | 0.140 | -0.051 [-0.167, +0.068], 57 g | **NO_BET** | N2 | n/a |
| T2/3/flat | FADE | 121 | -0.0064 | [-0.0619, +0.0480] | 0.367 | 0.083 | -0.004 [-0.069, +0.061], 62 g | **NO_BET** | N2 | n/a |
| T2/3/up | RIDE | 89 | -0.0578 | [-0.1253, +0.0038] | 0.370 | 0.098 | +0.012 [-0.068, +0.085], 58 g | **NO_BET** | N2 | n/a |
| T2/4/down | RIDE | 109 | -0.0273 | [-0.0684, +0.0104] | 0.250 | 0.060 | -0.006 [-0.059, +0.042], 62 g | **NO_BET** | N2 | n/a |
| T2/4/flat | RIDE | 125 | -0.0235 | [-0.0551, +0.0061] | 0.208 | 0.046 | +0.010 [-0.014, +0.034], 62 g | **NO_BET** | N2 | n/a |
| T2/4/up | RIDE | 127 | -0.0381 | [-0.0800, -0.0019] | 0.268 | 0.059 | +0.002 [-0.033, +0.035], 62 g | **NO_BET** | N1 | n/a |
| T3/3/down | FADE | 66 | -0.0225 | [-0.1009, +0.0620] | 0.402 | 0.123 | -0.160 [-0.237, -0.078], 27 g | **NO_BET** | N2 | n/a |
| T3/3/up | MOMENTUM | 76 | -0.0145 | [-0.1011, +0.0734] | 0.462 | 0.132 | +0.032 [-0.091, +0.153], 42 g | **NO_BET** | N2 | n/a |
| T3/4/down | RIDE | 102 | -0.0295 | [-0.0813, +0.0190] | 0.308 | 0.076 | +0.015 [-0.028, +0.052], 47 g | **NO_BET** | N2 | n/a |
| T3/4/flat | RIDE | 148 | -0.0206 | [-0.0492, +0.0055] | 0.202 | 0.041 | +0.021 [-0.004, +0.041], 64 g | **NO_BET** | N2 | n/a |
| T3/4/up | MODEL_FADE | 105 | -0.0503 | [-0.0909, -0.0102] | 0.251 | 0.061 | +0.056 [-0.017, +0.142], 54 g | **NO_BET** | N1 | n/a |

**NHL_MONEYLINE (6 live leaves)**

| Leaf (tier/bin/move) | Live arm | Forward n | Forward mean net | 90% interval | sd | Detectable | Backward held-out (live arm) | Proposed | Code | If Earl releases the hold |
|---|---|---|---|---|---|---|---|---|---|---|
| T2/2/down | MODEL_FADE | 49 | -0.1269 | [-0.2418, +0.0034] | 0.522 | 0.185 | -0.061 [-0.291, +0.217], 17 g | **NO_BET** | N2 | n/a |
| T2/2/flat | RIDE | 115 | -0.0255 | [-0.1073, +0.0553] | 0.530 | 0.123 | -0.048 [-0.164, +0.072], 50 g | **NO_BET** | N2 | n/a |
| T2/2/up | MODEL_FADE | 53 | -0.2231 | [-0.3253, -0.1104] | 0.476 | 0.162 | +0.172 [-0.018, +0.341], 15 g | **NO_BET** | N1 | n/a |
| T2/3/flat | RIDE | 25 | -0.1636 | [-0.3533, +0.0272] | 0.578 | 0.288 | +0.268 [+0.246, +0.289], 11 g | **NO_BET** | N2 | n/a |
| T3/2/flat | MODEL_FADE | 94 | -0.1015 | [-0.1860, -0.0138] | 0.507 | 0.130 | +0.046 [-0.093, +0.189], 35 g | **NO_BET** | N1 | n/a |
| T3/3/flat | MODEL_FADE | 19 | -0.0691 | [-0.2737, +0.1187] | 0.520 | 0.297 | +0.050 [-0.126, +0.193], 10 g | **NO_BET** | N2 | n/a |

**NHL_PUCK_LINE (10 live leaves)**

| Leaf (tier/bin/move) | Live arm | Forward n | Forward mean net | 90% interval | sd | Detectable | Backward held-out (live arm) | Proposed | Code | If Earl releases the hold |
|---|---|---|---|---|---|---|---|---|---|---|
| T1/4/na | MODEL_FADE | 94 | +0.0051 | [-0.0507, +0.0598] | 0.326 | 0.084 | +0.010 [-0.066, +0.074], 45 g | **MODEL_FADE** (keeps arm) | H | NO_BET (N2) |
| T2/2/down | FADE | 36 | -0.0965 | [-0.2017, +0.0242] | 0.412 | 0.171 | -0.095 [-0.242, +0.069], 21 g | **FADE** (keeps arm) | H | NO_BET (N2) |
| T2/2/flat | FADE | 61 | +0.0346 | [-0.0610, +0.1303] | 0.454 | 0.145 | +0.058 [-0.057, +0.182], 35 g | **FADE** (keeps arm) | H | NO_BET (N2) |
| T2/3/down | RIDE | 98 | -0.0412 | [-0.1122, +0.0289] | 0.425 | 0.107 | +0.076 [-0.006, +0.143], 47 g | **RIDE** (keeps arm) | H | NO_BET (N2) |
| T2/3/up | MOMENTUM | 100 | -0.0060 | [-0.0742, +0.0682] | 0.433 | 0.108 | -0.050 [-0.136, +0.056], 43 g | **MOMENTUM** (keeps arm) | H | NO_BET (N2) |
| T2/4/down | MODEL_FADE | 78 | +0.0016 | [-0.0644, +0.0595] | 0.333 | 0.094 | +0.028 [-0.046, +0.093], 42 g | **MODEL_FADE** (keeps arm) | H | NO_BET (N2) |
| T3/2/flat | FADE | 67 | +0.0131 | [-0.0706, +0.1010] | 0.427 | 0.130 | -0.013 [-0.133, +0.117], 33 g | **FADE** (keeps arm) | H | NO_BET (N2) |
| T3/3/up | MOMENTUM | 81 | -0.0241 | [-0.1002, +0.0564] | 0.428 | 0.118 | -0.182 [-0.269, -0.078], 28 g | **MOMENTUM** (keeps arm) | H | NO_BET (N2) |
| T3/4/down | FADE | 35 | -0.0138 | [-0.1057, +0.0911] | 0.354 | 0.149 | -0.060 [-0.147, +0.058], 17 g | **FADE** (keeps arm) | H | NO_BET (N2) |
| T3/4/flat | MODEL_FADE | 123 | -0.0014 | [-0.0506, +0.0478] | 0.332 | 0.074 | +0.002 [-0.073, +0.068], 56 g | **MODEL_FADE** (keeps arm) | H | NO_BET (N2) |

<!-- /LEAF_TABLE -->

**Family-level backward tables** (`retro_route/results.json`, `results_extra.json`: all held-out rows, unrouted, 66 games; net, 90% interval) behind the N2 default:
- *Game total*: RIDE −0.023 [−0.045, +0.001], FADE −0.059 [−0.084, −0.037], MODEL_FADE −0.023 [−0.080, +0.036], MOMENTUM −0.015 [−0.044, +0.012], POT_OF_GOLD −0.046 [−0.062, −0.027]. No arm above 0.
- *Moneyline* (49 to 66 games): MOMENTUM **+0.074 [+0.015, +0.133]**, MODEL_FADE +0.062 [−0.059, +0.170], RIDE +0.010 [−0.081, +0.106], FADE −0.053. MOMENTUM was scored forward as the family lead (FAM|NHL|NHL_MONEYLINE, 12-05): **+0.0032 [−0.0429, +0.0528], 159 games, detectable about 0.072. It did not hold**; hypothesis closed (LEAF-MAP-FWD, parked for R&D). (MOMENTUM_OPEN +0.130 is not a router arm.)
- *Puck line* (held): MODEL_FADE **+0.088 [+0.037, +0.136]**, 66 games, is the backward lead behind H-POOLED-1; scored forward at family level: −0.0353 [−0.0778, +0.0057], 169 games (disclosed in the H-POOLED-1 row).

## 4. H-POOLED-1: does it come from the router's orders? No

`scripts/pooled_1_look.py` (`Pool.add`, `position_net`) reads `start_time_utc`, `sport`, `market_type`, `ts_utc`, the quote, `y` and `p_yes` from each **settled shadow row** and scores the
MODEL_FADE position from `p_yes` itself ("paper rows at the touch, not fills", PREREG §2). It never reads `router`, `leaf_id` or `arm`. Its population is every NHL_PUCK_LINE
shadow row from 2026-12-14, whatever arm any leaf holds and whether or not an order was placed.

| Change | Effect on H-POOLED-1's games / positions |
|---|---|
| Any of the 20 NO_BET changes in this draft | **none** (those are game-total and moneyline leaves, outside the test's three families) |
| Releasing the hold (all 10 puck-line leaves to NO_BET) | **none** (shadow rows keep logging; only the demo orders on those leaves stop) |

So the hold is not needed to protect H-POOLED-1. What it does protect is the puck-line order stream (§5). **Ruling asked of Earl:** is the hold (a) all 10 puck-line live leaves
(drafted: the strict reading of "every leaf in H-POOLED-1's population") or (b) only the 3 leaves whose live arm is MODEL_FADE (T1/4/na, T2/4/down, T3/4/flat), in which case the other
7 go to NO_BET under N2? Either reading leaves H-POOLED-1 untouched.

## 5. H-EXEC-4: what the draft changes in its stream

Source: `12_EXPLORATORY/edge_location/exec_fills/LOOK_2.md` / `look_2_result.json` (12-08, 301 fills / 77 games). H-EXEC-4's PREREG §7 lists NHL as "not tested here (few fills)".

| NHL cell (arm × series × hours) | Look 2 fills / games | Draft |
|---|---|---|
| RIDE × KXNHLGAME × 6-24h (**the only judged NHL cell**: net −0.100, [−0.584, +0.408], continue) | 10 / 9 | stops growing (moneyline RIDE leaves → NO_BET) |
| MODEL_FADE × KXNHLGAME × 6-24h | 1 / 1 | stops |
| RIDE × KXNHLTOTAL × 6-24h | 2 / 1 | stops |
| MOMENTUM × KXNHLSPREAD × 0-2h, 2-6h, 6-24h | 1 / 1, 1 / 1, 3 / 2 | unchanged (held) |

Moneyline and total cells (13 of the 18 NHL fills, 4% of the 301) freeze at their Look 2 counts plus whatever fills land before the switch day. The one judged NHL cell sits at 10 fills,
the minimum to be judged, with an interval about ±0.5: it would not have reached a verdict this season at today's fill rate (Look 2: about 1 fill a day across everything). **Look 3 is unaffected
(nothing is wired); after a switch, the change is a dated addendum to H-EXEC-4 written before the result it could alter (PREREG §7), and the A/B placement stream (PREREG_W144_3_AB) loses its NHL moneyline and total share too.**

## 6. The change in the NHL order stream, per arm (counts only, from logged decision rows)

Source: the committed box read `04_EXECUTION/BOX_TASKS/results/20261208T103537Z_arm_funnel_read.md` (`arm_funnel_read` over `logs/arm_orders/orders.jsonl`, window 2026-11-06T01:03Z to 12-08 10:35Z; "sent" = orders placed, "filled" = filled orders, as printed). Family level only; the arm is the one on the order record.

| Arm | Sent (all NHL) | Filled | After the draft, sent | After, filled | Where it stays |
|---|---|---|---|---|---|
| RIDE | 1,034 (game total 821, moneyline 196, puck line 17) | 13 | 17 | 0 | puck line |
| FADE | 163 (game total 112, puck line 51) | 0 | 51 | 0 | puck line |
| MODEL_FADE | 303 (game total 121, moneyline 95, puck line 87) | 3 | 87 | 0 | puck line |
| MOMENTUM | 140 (game total 33, puck line 107) | 5 | 107 | 5 | puck line |
| **All** | **1,640** | **21** | **262 (−84%)** | **5** | |

Read it as an **upper bound on the reduction**, three ways: (1) every live arm in game total and moneyline sits on a leaf the draft changes, so the whole family-arm line stops *if* nothing else re-arms the leaf;
(2) **the router applies a kept filter split to any known, non-thin leaf, including a NO_BET one** (`router.py` `_route_leaf`: `split["arm"] and not d.thin and d.known and split["arm"] != d.arm`), and 20 NHL splits are kept
(`filter_splits.json`: KXNHLGAME 10, KXNHLTOTAL 2, KXNHLSPREAD 8; fed by the NHL event store since 11-18), so some game-total and moneyline orders could still be placed on NO_BET leaves; whether
that happens today is a count, not a guess: `nhl_order_stream_by_leaf` prints orders whose arm differs from the leaf's v1 arm ("split_arm"); (3) the window ends 12-08 10:35Z, a week old, and counts are by family and arm, not by leaf.
**I did not change the router.** If the window wants the NO_BET to hold against splits, that is a separate router change with its own PR and tests.

**TO RUN (window, light, counts only, one at a time, outside 16Z-04Z; not filed by this block):** box task `nhl_order_stream_by_leaf` (`scripts/nhl_order_stream_by_leaf.py`, added to `scripts/box_tasks.py` under a 120 MB memory cap; streams `orders.jsonl`, writes nothing, prints counts per leaf × arm × event with the v1 arm, the draft arm and whether the arm came from the map or a split). Run it once now (the per-leaf "before") and with `--until <switch day>` or again the day after a switch.

## 7. What the box runs (`PM_LEAF_MAP_VERSION`)

- Nothing in `deploy/` sets it: `deploy/demo_fill.env` (the repo mirror of the service environment) has no `PM_LEAF_MAP_VERSION` line (the only map line is the commented, unset `PM_LEAF_MAP_NEXT`), and no `deploy/cron*` line sets it (`grep -rn LEAF_MAP deploy`).
- The code default is `v1` (`leaf_map.py` `map_path`); DECISION_LOG 2026-11-18 (B-094 / W116.1) records "frozen behind PM_LEAF_MAP_VERSION, default v1"; ACTIVE_QUEUE lists "PM_LEAF_MAP_VERSION is yours" as long-carried and no flip is recorded anywhere I searched.
- **So the repo says the box runs v1, the map this draft starts from. Not verified on the box:** a service or crontab environment that is not mirrored in `deploy/` could still set it. A light read of the router's environment would settle it (TO RUN: `deploy_truth_read` does not print it; a one-line env read is needed).
- The 12-05 forward looks and the 16-leaf contradiction list were scored against v1, so they describe the live map only if v1 is what runs.

## 8. What this draft does not claim

- **The rule was written after the looks were recorded.** It is a draft; nothing here is a pre-registered test, and the 20 NO_BET leaves are not "shown to lose".
- **N1 is uncorrected on the negative side.** 5 of 20 below 0 against about 1 expected by chance at one-sided 5%. N2 (15 leaves) is the default at low power, not evidence of loss: 19 of 20 means are negative and only T2/2/up game total (MOMENTUM, +0.0763 [−0.0184, +0.1663], 77 games, detectable 0.140) is positive.
- **Backward leads did not hold forward:** moneyline T2/3/flat RIDE, the one leaf that survived BH in W110.5 (backward +0.268 over 11 games), went −0.1636 [−0.3533, +0.0272] over 25 games forward (detectable 0.288); moneyline T2/2/up MODEL_FADE went from +0.172 to −0.2231 (interval below 0).
- **Router v2 (`leaf_maps/nhl_v2.json`) is not used as evidence.** It arms no NHL leaf (180 keys, all NO_BET), which agrees with this draft, but it was fit on 2026-27 NHL shadow rows that may overlap the forward period (rule 3).
- **The unrouted arms are not proposed.** The looks scored only each leaf's live arm; no recorded forward number exists for another arm on any leaf, and the backward family tables above put none above 0 that held forward.
- **The backward tables are transcribed, not re-scored, and their admissibility is an open gap.** The W110.5 corpus (NHL 2026-10-03 to 11-11) is the only committed backward table; whether it is admissible beside the forward looks (the 11-12 LEAF-MAP-FWD cut, the 11-06 arm-order epoch) is GG-2075 / GG-2077, unruled. Nothing here depends on it for a NO_BET: N1 rests on the forward look alone, and N2 is the default when nothing supports an arm.
- **No aggregate for the proposed map is computed** (a pooled number for "puck line only" would be a new score from forward looks; it waits for a new pre-registration).

## 9. To switch it on (the window's, after Earl approves; none of this is done)

1. Earl's rulings: (R1) approve the 20 → NO_BET; (R2) hold scope (a) or (b) in §4; (R3) whether splits may re-arm a NO_BET NHL leaf (router change, own PR).
2. Copy `nhl_routing_v2_draft_map.json` to `decision_trees/leaf_maps/`, add one `MAP_VERSIONS` key, set `PM_LEAF_MAP_VERSION` (it applies to every sport, but the draft is byte-identical to v1 outside the 20 NHL keys; `build_draft.py` prints that check). Dated DECISION_LOG row; H-EXEC-4 addendum (§5).
3. Consumers that group NHL rows by the router arm will see the 20 leaves read NO_BET after the switch (grepped, not each read: `d6_read.py`, `d6_trace_read.py`, `evidence/weekly.py`, `candidate_arms_read.py`, `web_dashboard.py`, `visual_tree_data.py`, `arm_sizing_replay.py`, `slate_gap_read.py`, `placement_brief_read.py`).
