# LEAF-MAP-V2-FWD addendum: POT_OF_GOLD in the arm table (W146.2 / B-188, GG-2051)

**Written:** 2026-12-05 (W146.2), committed and pushed before 2026-12-05T18:00:00Z, the cut below. **Last reviewed:** 2026-12-05.
**Status:** PRE-REGISTERED, rule only. The frozen `PREREG.md` (four-arm list, T-A, T-E, judged n, Erratum 1) is **not edited**; this file adds
one arm to the arm table and nothing else. After the commit that adds this file it is never edited; a change starts a new pre-registration.
**Serves:** DEPTH D6 layers 4-5 (every arm reachable from a leaf), PROOF P1/P3. DOCTRINE §6: the pot of gold is an arm of the same tree.

## What is added
`POT_OF_GOLD` as a fifth arm in the per-leaf arm table of LEAF-MAP-V2-FWD, scored on the same challenger leaves and the same forward rows as the
four frozen arms. The arm is `longshot_bias.route_side(BUY_LONGSHOT, mid)`, exactly as `retro_route.extra_nets` and now `LeafMap.decide`
(GG-2051): buy YES at the ask when the YES mid is in 1-15c, buy NO at 1 minus the bid when it is in 85-99c; **no position** at 15-85c, below 1c or at
99c and above. Net per contract after the exact taker fee at that price, held to settlement (`retro_route.side_net`). No orders, no stakes,
no `kelly_fraction` change; paper rows, not fills (GG-527).

## Population (its own commit, not the challenger's deploy)
Rows of games whose `start_time_utc` is **after 2026-12-05T18:00:00Z**, which is later than the commit that adds this file, otherwise the
LEAF-MAP-V2-FWD population (settled, deduped as `retro_route.dedupe`, frozen challenger sha, non-null `leaf_id` per Erratum 1, NBA / NHL / NFL).
Games before the cut score the four frozen arms and not this one. `POT_START` in `quant/leaf_map_v2_forward.py` carries the instant.

## Judged n, scoring, multiplicity
- **Judged n:** per leaf 15 forward games with at least one row in the leaf **after the cut**. Counts only below it; scored once at n; no peeking.
- **Score:** the PREREG's: mean net pooled over the rows on which the arm takes a position, 90% game-clustered bootstrap (2000, seed 141), one-sided.
- **Multiplicity:** POT_OF_GOLD pairs are their own Benjamini-Hochberg family **EP** (q 0.10 over the pot pairs that reach n). They are **not** added to the
  frozen family E (the four arms), so adding this arm changes no frozen test's multiplicity. A pair earns when its lower bound is above 0 and it is
  BH-rejected within EP.
- **What an earned pot pair does:** nothing by itself. It is a candidate arm for that leaf in the *next* map, under the PREREG's "Who decides a
  switch" (LEAF-MAP-FWD read out, an earned pair, the operator's approval in a dated DECISION_LOG line, a new pre-registration for the map).

## Pre-registered expectation (stated before data)
Most leaves have no pot-bucket quote at all (the pot arm takes no position at 15-85c), so most leaves reach n with "arm took no position" and the pot
pairs that can be scored are the 1-15c / 85-99c price bins. Modal outcome at the first looks: no EP pair earns. Router v2's power calendar dates a first
earned arm to 2027. The longshot-bias work (W89.2, W122.2) is the prior for the pot buckets, not a result for these leaves. Stated before the data.

## Reading the result
A pot pair that does not earn is "routed to ride / no bet in this leaf"; the hypothesis "buying the lottery-ticket side clears zero after costs in this
leaf at this n" is closed for that look only and parked for R&D (DOCTRINE §1b). No cell, market or arm closes.

## Out of scope
Orders, sizing, `PM_LEAF_MAP_VERSION`, any change to the frozen challenger artifact, the four frozen arms' tests, MLB.
