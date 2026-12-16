# DRAFT for Earl: pooled MULTI-GAME combo test, NBA + NFL (+ NHL when it has a pricer) — EXP-MULTIGAME-POOLED-001 / H-MULTIGAME-POOLED-1 (W156.4)

**Status: DRAFT. NOT FROZEN.** Not frozen under the 10-08 standing authority either: the Wave 156 rules (common rule 4) and the window's follow-up make every new forward test a draft until the
window approves it **by name**. Until then `PM_NFL_MULTIGAME_COMBO` and `PM_MULTIGAME_COMBO` stay OFF and nothing in this file is a pre-registration. **Last reviewed:** 2026-12-09.
Measures: BREADTH **B4** (a retail parlay family per sport) and PROOF **P3** (the next look and its modal outcome). Arm: pot of gold, retail-flow class (DOCTRINE section 6; operator 10-16).
Supersedes, for SCORING only and only once approved: the leaf-level judged-n paragraph of `MULTIGAME_PREREG.md` (250 scored rows per leaf from >= 40 slate-days: a leaf-level n, against B-198(a)).
`MULTIGAME_PREREG.md`, `COMBO_PREREG*.md` and every existing ledger are **not edited**; the writers, ledgers and MODEL_IDs are unchanged by this file.

## 1. What was measured first (Kalshi public API, 2026-12-09 22:23Z; `multigame_nfl_nhl/count_open_combos.py`, output `count_20261209.json`)
One paged fetch of `mve_filter=only`, stopped at the 400-page cap: **100,000 open combos seen, not the whole list, so every number is a floor.**

| | NFL-only, 2+ games | NHL-only, 2+ games |
|---|---|---|
| open multigame combos (all legs one sport, 2+ game events) | **4,397** | **3,950** |
| same-game combos of that sport (the existing same-game ledger's population) | 3,966 | 687 |
| by first-game date | 12-10: 2,760 · 12-13: 1,606 · 12-14: 8 · 12-17..20: 23 | 12-09: 3,885 · 12-10: 64 · 12-12: 1 |
| games per combo | 2: 468 · 3: 470 · 4: 520 · 5: 443 · 6+: 2,496 (max 28) | 2: 1,067 · 3: 2,412 · 4+: 471 (22 games: 33) |
| legs per combo (min / median / max) | 2 / 9 / 50 | 2 / 6 / 72 |
| showing an ask / a bid | **10 / 1 (0.2%)** | **37 / 38 (0.9%)** |
| collection | `KXMVECROSSCATEGORY-R` 4,381 · `-1MISS-R` 16 | `-R` 3,899 · `-1MISS-R` 51 |
| share the engine can price | combos with every leg a game market: **15.4%**; every leg priceable with the player layer: **47.4%**; legs: 65.1% | **no pricer exists.** Leg mix: player goals 41%, player points 19%, totals 15%, moneyline 13%, assists 6%, spreads 4%, first goal 1%. Team-level legs (moneyline / total / spread) are at most **32% of legs**; the share of COMBOS with every leg team-level is **unmeasured** (not computed) |

Per-day: the NFL slate-days with a combo are the game days (about 3-4 a week: Thu, Sun, Mon, Sat late-season); the table's dates are only those the first 100,000 reached. NHL is a nightly sport.
**The binding fact is the quote share:** a net after costs needs a price to buy at, and at least 99.7% (NFL: 10 asks + 1 bid of 4,397) / 98.1% (NHL: 37 asks + 38 bids of 3,950, overlap unknown) of these combos show neither side. Rows without a quote are logged (coverage)
and never scored. The scored unit is therefore far smaller than the combo count.

## 2. Pricer (shared rule; the pooling condition)
NFL (`scripts/nfl_multigame_combo_shadow.py`, MODEL_ID `nfl_multigame_combo_w156_4`, ledger `NFL_MULTIGAME_COMBO.jsonl`, new files only): split the combo by game; price each game's legs on that game's exact
joint (margin, total) board (`nfl_engine.combo_price.price_combo`, the same board and player layer as the same-game writer); the combo price is the **product over games**; **independence across games is declared**.
Any unpriced leg: `engine_p` None, status "unpriced", never promoted. Window: the EARLIEST game 15 <= minutes < 60 out (T3). Same arm rule (`pick_arm`: edge after ask + default fee >= 0.03), same
default fee multiplier (`fee_multiplier_verified=false`), same hash-sample share (5%, own salt), caps 250,000 B/run and 1,000,000 B/day.
**NBA (W144.4) uses the same rule on its own draws, so the NBA and NFL strata pool.** **NHL does not pool yet:** the NHL engine has a goal simulator and `price_board`, but no leg parser, no per-game draws
exposed to a combo pricer, and 68% of the combo legs are player props it does not price. NHL is a **declared third stratum, inactive**: it joins this test only after a pricer with the same rule is built,
tested and its own writer pre-approved; until then it adds zero days to any count below. (Registered as a gap, W156.4.)

## 3. Hypothesis, unit, statistic
- **H-MULTIGAME-POOLED-1:** across scored slate-days, multi-game combos routed to a non-ride arm (pot_of_gold, fade_yes, fade_no) net **above zero per contract after the exact entry price and the default fee**, held to settlement.
- **Unit: the slate-day, per sport** (UTC date of the combo's earliest game's Kalshi event suffix). Combos in one slate-day share games, so rows inside a slate-day are one cluster.
  A slate-day counts only if it has **at least one scored row**: `engine_p` present, a quote to buy at (ask for YES arms, bid for the NO arm), `mc_se`/flags clean, arm != ride / no_bet.
- **Statistic:** per slate-day, the mean net per contract of its scored rows (one number a day). The pooled test is the mean of slate-day means over all sport-days (each day weight 1); each sport's own mean and
  day count are reported beside it, never as a separate verdict.
- **Never scored:** any row with `ts_utc` before **T0** (the UTC time the window flips the sport's flag; written in DECISION_LOG and the box readback). **No row of an existing ledger is scored** (Wave 156 rule 3),
  NBA multigame included: with the flag OFF it has none; if a row exists before T0 it is excluded. Settlement is read from the Kalshi market result only after a look is due.

## 4. Sequential looks, power, decision date
- **Looks:** the first **Tuesday 10:00Z on or after** the pooled scored slate-day count reaches **20, 40, 60, 80**. One look per Tuesday at most. Between looks no mean, interval or verdict is computed or printed (no peeking).
- **Test:** an anytime-valid bounded-payoff betting e-process (predictable plug-in bets; Waudby-Smith and Ramdas, JRSSB 2024, the same family EXP-POTEVID-001 uses) on the slate-day means, payoff in [-1, +1].
  Reject H0 (mean <= 0) at **e >= 20** (one-sided 0.05, valid at every look, so the four looks cost no alpha beyond the threshold). No variance estimate is used in the test.
- **sd, said plainly:** the **slate-day sd is unmeasured.** No combo slate-day has been scored. Committed per-contract numbers only: **0.40** (COMBO_PREREG.md, sqrt(p(1-p)) at p ~ 0.2, derived not measured) and
  **0.26** (EXP-POTEVID-001, measured, one pot-of-gold contract, `pot_summary_20261203.json`). A day-mean of correlated rows can sit anywhere up to the per-contract sd, so the table uses both and two lower sds as labelled assumptions.
- **Smallest |net| per contract the n can detect at 80% power** (one-sided 0.05, the block's convention 2.5 x sd / sqrt(n), STEPBACK_W150_1). **This is a floor on what the e-process can detect:** the e-process needs at least this n and
  somewhat more (the price of validity at every look); the factor is **unmeasured** until simulated at the first look.

| scored slate-days n | sd 0.10 (assumed) | sd 0.20 (assumed) | sd 0.26 (committed, measured) | sd 0.40 (committed, derived) |
|---|---|---|---|---|
| 20 | 0.056 | 0.112 | 0.145 | 0.224 |
| 40 | 0.040 | 0.079 | 0.103 | 0.158 |
| 60 | 0.032 | 0.065 | 0.084 | 0.129 |
| 80 | 0.028 | 0.056 | 0.073 | 0.112 |

  Read: at n = 80 a pooled net of 5c per contract is detectable only if the slate-day sd is about 0.18 or lower; at the committed 0.26-0.40 the smallest detectable net is 7-11c.
- **Reachable n (derived, not measured):** the scored-day count is quoted share x priced share x days. NFL: about 17 regular-season slate-days from 12-10 to 01-10 and about 6 in the playoffs, so **at most ~23 NFL slate-days
  this season before any quote filter, and the 0.2% quote share makes most of them empty.** NBA and NHL are nightly (about 4 months left each) but the NBA quote share measured 6.3% (W144.4). So the pooled count reaches 20 only
  if the NBA stratum is on; NFL alone will not reach a look.
- **Decision date this season:** the first Tuesday 10:00Z on or after **2027-04-13** (the NBA regular season is about over): whatever n exists then is read once, at its power. NFL has its own coverage-only read at
  the first Tuesday 10:00Z on or after **2027-02-16** (after the Super Bowl) regardless of n.

## 5. Modal outcome (stated before any row)
**Coverage only, no verdict, P ~ 0.85 for the pooled test and ~ 0.95 for NFL alone.** The first look reports, per sport: combos seen, share inside the window, share fully priced, share quoted, scored slate-days,
and nothing about edge. A pooled verdict at n = 20 requires about 22c of net per contract at the 0.40 sd and is not expected. "Does not beat the market" here is a routing result: the combo family routes to ride / no bet
in these leaves and the hypothesis is closed as "H-MULTIGAME-POOLED-1 closed (parked for R&D)". No cell, market or arm closes.

## 6. Cost, surface, and what this draft does not do
- Surface: one paused registry entry (`cron|41 0,17,20 * * 0,1,2,5,6|scripts/nfl_multigame_combo_shadow.py`), **not installed** (no install task). Memory on a fixture of 200,000 streamed combos (22k kept in window,
  harsher than any real slate): Python peak 75 MB, process RSS 238 MB with numpy/pandas and no schedule/player layer; with the schedule and player layer expect the same-game writer's footprint (~363 MB, W142.1). **That is above the
  box's 12-09 04Z low of 252 MB, so it stays off until an evening is green (>= 280 MB every hour).**
- Not claimed: no fills, no edge, no verdict, no order path, no Kelly. The pricer does not price the NHL, half or quarter markets, or any leg it cannot parse.
- Approval is the window's by name; the window then flips the flags per the switch-on order and records T0.
