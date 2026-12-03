# EXP-POTEVID-001 — the pot-of-gold arm in router v2, judged by a skew-robust e-process (W138.3, B-143)

**Last reviewed:** 2026-12-03. **Committed before any POT_OF_GOLD row is scored by router v2's weekly look** (the flag below is OFF and
nothing reads it yet). Measures: **PROOF P1/P2** (the arm DOCTRINE §6 calls "an arm of the same tree now" becomes judgeable per leaf) and
**DEPTH D3** (+1 pre-registered challenger). Binds with `12_EXPLORATORY/evidence_design/ROUTER_V2_PREREGISTRATION_2026-11-17.md`
(router v2 unchanged for the four arms it has) and `12_EXPLORATORY/pot_of_gold/` (the 11-05 pre-registration, its 11-20 addendum, the
17 cells: all untouched by this one).

## What was read BEFORE this was written (disclosure, 2026-12-03)
Block step 1 asked for the shape of the payoff, so descriptive moments of the logged net were read from the box's settled shadow rows
(`scripts/w138_3_pot_summary.py`, output `pot_summary_20261203.json`): n, mean, sd, skew, share of winners, per-game stake. **No leaf was
scored, no arm was routed, no e-process was run on those rows.** Because the moments were seen, **every game that started before the
activation cut below is description-only** for this test; judgment uses forward rows only.

| What the 58,970 logged pot-bucket rows (886 games, NBA / NHL / NFL / MLB, through 12-02) look like | |
|---|---|
| mean net per contract after the exact fee, entry at the quote | −0.026 |
| sd of one contract's net | 0.26 |
| skew (a normal is 0; a Bernoulli at p = 0.07 is +3.4) | **+3.09** |
| share of contracts that lose their whole stake | **92.6%** |
| mean all-in cost per contract | 0.094 |
| per family mean net (n ≥ 30 games) | −0.007 … −0.054, every one negative; NFL moneyline +0.040 on 6 games (not judged) |

## What the arm is
`quant/retro_route.extra_nets` already computes it: buy the lottery-ticket side (`longshot_bias.BUY_LONGSHOT`) when the listed YES mid is
in a pot bucket (1–15c or 85–99c), at the taker price, held to settlement, net of the exact fee. **Identity worth knowing:** that side is
the side FADE already buys, so on pot-bucket rows POT_OF_GOLD's net equals FADE's net. They differ in the leaf: router v2's leaves bin the
favourite price at (.35, .5, .65, .8), so the top bin mixes 80–85c favourites (FADE only) with 85–99c (both). The arm therefore means
"FADE restricted to the pot buckets, judged by an evidence process that is right for a lottery payoff". Combos are the second class of the
arm (below); both share the name and the process.

## Why the old process cannot judge it (reported from code, `evidence/`)
`pipeline.ARMS` is `RIDE, FADE, MODEL_FADE, MOMENTUM`: `POT_OF_GOLD` was scored per leaf by `retro_route.extra_leaf_table` (W111.3 Part B,
"scored but NOT used to pick the routed arm") and never entered the weekly look (`weekly.series_of` reads `rr.arm_nets` only). Nothing in
code excludes longshots: `model.py`'s "payoffs so skewed that a game-clustered mean is not near normal (deep longshots, few games)" is a
docstring caveat that no line acts on (grep: no reference to it in `pipeline.py`, `weekly.py`, `retro_route.py`). Longshot rows already
sit in the top-bin FADE leaves and are judged by the Gaussian mixture e-process. That process is valid but nearly powerless on this payoff
(synthetic, `validity_sim_out.txt`: cost 0.09, true net +0.02, 39 games a look, 26 looks: crosses e ≥ 10 in **4%** of runs vs **41%** for the
betting process; at true net 0 both stay under the 10% bound: 0.1% vs 0.9%).

## The evidence process (`evidence/betting.py`)
A betting martingale, valid for any bounded payoff. For game g at a node: `s_g` = sum of row nets, `B_g` = sum of all-in costs (the stake
at risk), `X_g = s_g / B_g ≥ −1`. Wealth `K = ∏ (1 + λ X_g)`, `λ ∈ [0, 0.5]` fixed from games of EARLIER looks: `λ = clip(max(S1,0) /
max(S2, SQ), 0, 0.5)` with `S1 = ΣX`, `S2 = ΣX²` and `SQ` the same sum under net = 0 (rows of a game fully correlated, the pipeline's
null floor). If a game's expected net given its row set is ≤ 0, `K` is a non-negative supermartingale from 1, so **P(K ever ≥ 10) ≤ 0.10
at any number of looks** (Ville). Citations: Shafer & Vovk, *Game-Theoretic Probability* (2001/2019); Waudby-Smith & Ramdas, "Estimating
means of bounded random variables by betting", JRSSB 2024 (predictable plug-in bets). No variance estimate, so no `min_inc_games` carry:
a look's games are scored the week they settle. Per node, per leaf path, averaged over the path nodes at family depth or deeper, exactly as
router v2 does for the other arms. **Assumptions that can fail:** games are independent of each other (as in router v2); the null holds
conditional on the game's row set (the estimand is "total net of the rows a game contributes", not "net per row of an average game"); a
stake mis-read by more than 2× could push `1 + λX` below 0 (the cost is read off the settled net; for a contract at 1–99c this cannot happen).

## The rule (UNCHANGED from router v2)
A leaf takes POT_OF_GOLD when **P(net > 0) ≥ 0.90 AND the path-mean e-process ≥ 10** (α 0.10); among arms that pass, the highest posterior
mean; ties go to the arm earlier in `ARMS` (FADE), as today. **Known soft spot, not changed here:** P(net > 0) comes from the Gaussian
partial-pooling posterior (`model.py`), a normal approximation that can be too confident at few games on a skewed payoff. It only ever
removes arms (both keys are required), so the α guarantee rests on the e-process alone; whether to replace it is the operator's call (Q2).

## Flag, window, looks
`PM_POT_OF_GOLD_ARM` (default OFF). On: `weekly.series_of` adds the POT net to every series; `pipeline.Config.arms` gains `POT_OF_GOLD`;
the state file gains the arm and `pot_first_look` = the look index of the cut at which the arm is first added. **Games whose look is
before `pot_first_look` are never scored for this arm.** Off: nothing changes, byte for byte (proof: `tests/test_w138_3_pot_of_gold.py`,
golden hashes of `state.json` and both report files from the pre-wave code on a fixed fixture). Looks are the weekly Tuesday 10:00 UTC
cuts; a missed look is reported, never filled. Switching the flag on is the operator's.

## Judged n (reported, not a second gate)
Following the 11-05 pot-of-gold pre-registration: a node's claim is read as a result only at **≥ 30 games and ≥ 5 winning contracts**
("5 outcomes of the rarer kind": a sample with no winners has no variance and proves nothing). The weekly report lists POT leaders with
their game count; below judged n they are "UNDERPOWERED-ARM". Whether routing itself should also wait for judged n is the operator's call (Q1).

## Power calendar (`CALENDAR.md`, `scripts/w138_3_pot_calendar.py`; design numbers, not forecasts)
Bootstrapped from the logged per-game payoffs, shifted to an assumed true net, at the family's last-4-looks games per week (NBA ~39, NHL
~40 / 26, NFL ~14), from the 12-15 cut, to the end of the regular season (NFL 4 weeks, NBA / NHL 17). Share of simulated seasons in which
the family earns the arm (both keys), true net +0.02 / +0.03 / +0.05: NBA game total 60 / 94 / 100%, NBA spread 53 / 94 / 100%, NBA team
total 43 / 96 / 100%, NHL game total 42 / 95 / 100%, NHL puck line 50 / 69 / 99%, NFL families 0–2 / 1–2 / 12%; MLB idle until 2027. The
observed nets are all negative, so these say how fast a real effect of that size would be found, not that one exists. Combos (stylised, below):
26 / 62 / 97%.

## Combos
The same-game combo class (`KXMVE*`): NBA shadow `exp_output/COMBO_SHADOW/NBA_SAME_GAME_COMBO.jsonl` (11,530 combos over 41 games since
11-27; 2,244 quoted; 449 of 1,097 asks ≤ 0.15; 180 combos over 35 games with an ask ≤ 0.15 AND an engine price, median 3 per game, mean ask
0.069). **No combo row has a settlement joined, so no net exists to score and the combo class is registered, not wired** (NFL combo writer
`EXP-NFLCOMBO-001` is not installed). Its entry rule is the combo pre-registrations' own (`engine_p ≥ ask + fee + 0.03`, `COMBO_PREREG.md`,
`nfl_combos/PREREG.md`), a model-conditional rule unlike the price-bucket rule above; this test adds only the evidence process they lack.
Wiring needs a settlement join and a decision on the unit (a game's basket of combos is one observation).

## Modal outcome (stated in advance)
**No family earns POT_OF_GOLD in 2026-27.** Every family with n ≥ 30 games has a negative observed net (−0.7c to −5.4c per contract), so
the e-process drifts down and `λ` stays 0; the weekly look reports "no bet in these leaves" for the arm. Probability of at least one
false arm over ~11 families at α 0.10 is bounded per leaf path, not across the tree (multiplicity is handled by the shrinkage, as for the
other arms); expect 0, accept 1 as chance. An earned leaf is a lead for a demo arm order proposal, never real capital (G6, ADR-0076).

## Words and consequence
A leaf without the arm: "routed to no bet in this leaf yet". A losing arm closes only this test: "hypothesis closed (EXP-POTEVID-001,
parked for R&D)"; no cell, market or arm closes. SUPPORTED at a leaf = router v2 names POT_OF_GOLD there and the strategic window may
propose a demo arm order for it. **No order path reads router v2 today; this changes only the weekly look and its report.**

## Operator's calls (written up, NOT made)
- **Q1** Should routing wait for judged n (30 games, 5 winners) at the node, in addition to the two keys?
- **Q2** Replace the Gaussian P(net > 0) key for this arm with a distribution-free one (a betting posterior or a game bootstrap), or keep it?
- **Q3** Switch `PM_POT_OF_GOLD_ARM` on (forward-only from the next Tuesday cut)?

---
## ADDENDUM 1 (2026-12-03, written BEFORE any pot-of-gold row is scored; the flag was OFF and no look has run with the arm)
**Operator decision, Q1 (2026-12-03, "Proceed with recommendations in full"):** routing for POT_OF_GOLD waits for judged n. A leaf takes the arm
only if the node that earned the e-process claim has **>= 30 games and >= 5 winning contracts** (`Config.pot_min_games`, `pot_min_wins`), in
addition to P(net > 0) >= 0.90 and path-mean e >= 10. Applies to this arm only; the four existing arms' rule is untouched. The weekly report
still lists POT leaders below judged n, flagged `below_judged_n`. This can only remove arms, so the Ville bound is unchanged.
**Q2 (distribution-free P(net>0) key):** deferred by the operator's acceptance of the recommendation; revisit once forward rows exist.
**Q3 (switch the flag on):** approved subject to a box memory measurement; see the W138.3b handoff.
