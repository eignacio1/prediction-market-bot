# SESSION HANDOFF — W138.3 PROOF: router v2 pot-of-gold arm (B-143)

**Written:** 2026-12-03. **Branch:** `session/20261203T033202Z-w138-3-pot-of-gold`. **Pre-registration:** `12_EXPLORATORY/pot_of_gold_evidence/PREREG.md`
(EXP-POTEVID-001), committed `2de40b4` BEFORE any code that scores a pot-of-gold row. HYPOTHESIS_DOCTRINE row: II.5.
vision_pillar: PROOF (P1/P2: the pot-of-gold arm becomes judgeable) · gap_measure: DEPTH D3 +1 pre-registered challenger · gap_delta: arm count in
router v2 4 -> 5 behind a flag (OFF), 0 arms earned (modal outcome) · surface_delta: 0 (no cron, service, registry entry; the weekly cron
line is untouched, so the flag stays OFF until someone sets it) · pattern_sweep: consumers of `evidence.pipeline` enumerated by grep over src/
scripts/tests/deploy/.claude = `weekly.py` (cron + box task `evidence_weekly_run`) and tests only; `calendar.py` / `sequential.py` untouched.

## 1. Why POT_OF_GOLD was not in router v2, and what excluded longshots (from code)
- `pipeline.ARMS = (RIDE, FADE, MODEL_FADE, MOMENTUM)`. W111.3 Part B scored POT_OF_GOLD per leaf in `retro_route.extra_leaf_table` as an extra arm "NOT used
  to pick the leaf's routed arm"; `weekly.series_of` reads `rr.arm_nets` only, so the weekly look never saw it.
- **Nothing in code excludes longshots.** `model.py`'s "payoffs so skewed ... (deep longshots, few games)" is a docstring caveat; no line acts on it (grep of
  `evidence/` and `retro_route.py`). Longshot rows already sit in the top favourite-price bin (>= .80) leaves, scored as FADE/RIDE by the Gaussian e-process.
- **Identity:** on pot-bucket rows (YES mid <= .15 or >= .85) POT_OF_GOLD's net IS FADE's net (both buy the underdog side). The arm = "FADE restricted to the
  pot buckets, judged by the right evidence process". Combos are a second class, registered and NOT wired (no settlement joined to any combo row).
- **Logged payoff (box, read-only, 2026-12-03, 178,830 deduped settled rows):** 58,970 pot rows, 886 games: mean net -0.026, sd 0.26, **skew +3.09, 92.6% losers**,
  mean cost 0.094. Every family with >= 30 games has a negative mean (-0.007 .. -0.054); NFL moneyline +0.040 on 6 games (not judged).
  `pot_summary_20261203.json`; reproduce: `scripts/w138_3_pot_summary.py` over ssh (streams, memory-light). NBA same-game combos: 11,530 over 41 games, 2,244 quoted,
  180 with ask <= .15 AND an engine price over 35 games (mean ask 0.069); no settlements.

## 2. How the arm is judged (flag `PM_POT_OF_GOLD_ARM`, default OFF)
Betting-martingale e-process (`evidence/betting.py`): per node and game, `X = s_g / B_g` (net over stake at risk, >= -1); wealth `prod (1 + lam X)`, `lam in [0, 0.5]`
set from EARLIER looks (`max(S1,0)/max(S2,SQ)`, SQ the net-0 second moment). Valid for any bounded payoff: Ville gives P(ever e >= 10) <= 0.10. Cited: Shafer & Vovk
2001/2019; Waudby-Smith & Ramdas, JRSSB 2024. **Rule unchanged** (P(net>0) >= .90 and path-mean e >= 10; ties to FADE). Forward-only: `pot_first_look` = the cut at
which the arm is first added; earlier games are description-only because the moments above were read first. Report adds `node_games`, `node_wins`,
`below_judged_n` (30 games and 5 winners) for POT leaders.
Synthetic check (`validity_sim_out.txt`; cost .09, 26 looks): Type I 0.9-1.5% (betting) vs 0.0-0.1% (Gaussian), bound 10%. Power at true net +0.02, 39 games/look:
**41% vs 4%**; +0.04: 93% vs 54%. **Finding that corrects the block's premise:** the Gaussian process is NOT anti-conservative on a skewed null; it is valid and near-powerless.

## 3. Power calendar (`CALENDAR.md`; design numbers at an assumed true net, 12-15 cut to end of regular season)
NBA game total / spread / team total, NHL game total: 42-60% by season end at true net +0.02, 94-96% at +0.03, 100% at +0.05 (median week 4-12). NHL puck line 50/69/99%.
NFL families (14 games/wk, 4 weeks): 0-2% at +0.03, 12% at +0.05. MLB idle. Combos (stylised, 40 games/wk): 26/62/97% at +0.02/+0.03/+0.05. **Modal outcome: 0 arms earned.**

## 4. Flag-off proof
`tests/test_w138_3_pot_of_gold.py::test_flag_off_is_byte_identical_to_pre_wave`: sha256 of `state.json` and both report pairs written by `weekly.run` at two cuts on the
fixed fixture `tests/w138_3_fixture.py` (6 mids incl. pot buckets, v1 + candidate arms incl. POT_OF_GOLD) equal the hashes produced by the code at `1a11bb5`, before any edit.
Also asserts no `bet` / `pot_first_look` key in a flag-off state and no POT net on flag-off series. Flag ON leaves the four existing arms' state exactly equal (test).

## 5. What I did NOT verify
- **The flag has never been ON against the box's real rows.** The calendar is a bootstrap of logged payoffs; no real weekly look ran with the arm.
- Peak memory / runtime of the weekly job with a 5th arm on the box (it was 736 MB RSS before W137.4; the arm adds one per-node dict). Not measured; measure before switching on.
- The node-level independence assumption (games independent of each other) and the "null holds given the game's row set" estimand: argued in the PREREG, not tested on real data.
- The Gaussian P(net>0) key on skewed leaves (Q2): I did not measure how anti-conservative it is at few games; the alpha guarantee does not depend on it.
- Pot summary dedupe skips the MONEYLINE keep-higher-mid rule (0.2% of pot rows). `retro_route.dedupe` order of ties not replicated.
- Combo rows: no settlement join exists, so no combo net, skew or zero share was computed; the combo calendar is stylised (one contract per game at mean ask).
- A peeking-bet mutant fails the Type-I test only narrowly (11.3% vs the 10% assertion at 400 sims); the test has teeth but not many.
- `arm_orders.py`, `shadow_route.py`, `retro_route.py` were read, not modified. No order path reads router v2.

## 6. Needs your decision (operator), written up not made
Q1 should routing wait for judged n at the node (30 games, 5 winners)? Q2 replace the Gaussian P(net>0) key for this arm with a distribution-free one? Q3 switch the flag on
(add `PM_POT_OF_GOLD_ARM=1` to the cron line; forward-only from the next Tuesday cut)? Recommend: Q3 yes after a memory measurement, Q1 yes (cheap, conservative), Q2 later.

---
## W138.3b follow-up (2026-12-03, operator: "Proceed with recommendations in full")
- **Q1 done:** POT routes only when the source node has >= 30 games and >= 5 winning contracts (`Config.pot_min_games/pot_min_wins`; PREREG Addendum 1, written before any POT row scored). POT only; the other four arms untouched. Test shows a strong 24-game run holds an e-process claim but is not routed.
- **Q2 deferred** (per recommendation); revisit once forward rows exist.
- **Box memory measured** (read-only; temp copy of the code under /tmp, scratch out-dir, removed after; MemAvailable 467-641 MB before each run): weekly look, peak RSS **flag off 416 MB / 120 s; flag on, activation run 400 MB / 128 s; flag on, worst case (arm scores the entire history) 424 MB / 92 s**. +2% worst case. The same full-history replay put no POT leader in the top 10 (consistent with the modal outcome). Not measured: steady state after months of forward rows (state grows by one arm's node stats; negligible next to the row load).
- **Q3 prepared, NOT live:** `deploy/cron.evidence_weekly` now carries `PM_POT_OF_GOLD_ARM=1`. The box's crontab is unchanged. It takes effect only via `evidence_weekly_uninstall` then `evidence_weekly_install`, each needing the operator's approval BY NAME (CLAUDE.md). The first cut after install fixes `pot_first_look`.
