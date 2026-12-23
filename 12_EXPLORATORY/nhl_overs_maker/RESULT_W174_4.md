# W174.4 — does a resting seller of live NHL overs keep the money?

EXPLORATORY, 2026-12-23. Spec: `SPEC.md` (committed before any pull). Code: `pull.py`, `score.py`. Data: `fills.parquet`, `games.csv`, `results.json`. Not execution evidence (GG-527).

## Answer first

**Not shown. Test closed (EXP-W174.4, parked for R&D). No forward demo quote is recommended from this.**

- The judge half meets the block's bar: **+6.1¢ a contract** at the worst place in line with a 60-second reaction, +$0.07 a game, +$0.42 a night at $5 of risk a game.
- It does not pass the SPEC's test (one-sided p = 0.42 on dollars per game).
- **The fit half is −15.7¢ a contract** (−$0.02 a game). Both halves together: −4.9¢ (90% −13.2 to +3.0).
- The halves differ mostly because two June 2026 playoff games, both in fit, lost $47 on 64 contracts before any cap. All 719 worst-place fills lose $35.
- A plain t-test on the judge dollars (t = 1.93) would have called it a pass. Judge holds no disaster game; its interval cannot see one.

Money is small either way: cents a night at $5 a game.

## Net, both queue bounds and both reactions

300 games (153 fit, 147 judge), seed 1744. Net per contract after the maker fee (zero), 90% interval resampling whole games. $ columns cap risk at $5 a game.

| set | line | react | fills | ¢/contract (90%) | $/game | $/night | p (betting) | without best 3 games, ¢ |
|---|---|---|---|---|---|---|---|---|
| judge | worst | 60 s | 356 | +6.1 (3.1 to 8.2) | +0.066 | +0.42 | 0.42 | +5.3 |
| judge | worst | 10 s | 332 | +5.7 (2.7 to 8.1) | +0.053 | +0.34 | 0.46 | +4.9 |
| judge | best | 60 s | 755 | +5.5 (3.2 to 7.1) | +0.049 | +0.31 | 0.57 | +4.9 |
| judge | best | 10 s | 733 | +5.5 (3.3 to 7.0) | +0.044 | +0.28 | 0.59 | +5.0 |
| fit | worst | 60 s | 363 | −15.7 (−29.5 to −0.9) | −0.019 | −0.12 | 0.95 | −21.2 |
| fit | worst | 10 s | 347 | −15.6 (−29.6 to −1.0) | −0.004 | −0.03 | 0.81 | −21.2 |
| fit | best | 60 s | 763 | −13.2 (−26.5 to +0.4) | +0.009 | +0.06 | 0.70 | −17.5 |
| fit | best | 10 s | 745 | −13.0 (−25.8 to +0.6) | +0.025 | +0.16 | 0.57 | −17.3 |
| both | worst | 60 s | 719 | −4.9 (−13.2 to +3.0) | +0.023 | +0.15 | 0.57 | −6.4 |
| both | best | 60 s | 1,518 | −3.9 (−12.1 to +3.3) | +0.029 | +0.18 | 0.55 | −5.1 |

- **Test used:** the Waudby-Smith–Ramdas betting test on dollars per game, bounded [−$5, +$1]. It assumes no shape for the payoff, so rare large losses do not flatter it. It has little power at this size; the fit/judge split is the plainer evidence.
- **$/night** = mean $ per game × games a night in the listed population (median 5).
- **Why ¢/contract and $/game disagree in sign:** the cap stops a game after about five contracts. In the two bad games the early fills won, and the cap was reached before most losers (+$0.44 and −$1.63 capped, against −$26.71 and −$20.51 uncapped).

## Where it comes from (both halves, worst place, 60 s)

| cut | fills | ¢/contract |
|---|---|---|
| period 1 / 2 / 3 | 142 / 167 / 410 | +2.9 / +0.9 / **−10.0** |
| score gap 0 / 1 / 2 / 3+ at the fill | 191 / 204 / 178 / 146 | −2.3 / −0.6 / −13.4 / −4.0 |
| price 2–5¢ / 6–10¢ / 11–15¢ | 163 / 313 / 243 | −8.3 / −2.2 / −6.1 |
| within 60 s after a goal | 187 (26%) | −2.5 |
| all other fills | 532 | −5.8 |

- **Fills just after a goal were not the problem.** On judge they made +6.3¢, the same as the rest.
- **Pulling the quote changed nothing measurable:** never pulling gives −4.9¢ worst (60 s pull: −4.9¢). Moving every goal 30 or 60 s later: −5.1¢, −5.2¢.
- The loss is games that keep scoring late, after the offer is taken at a fair-looking price. No reaction time fixes that.

## The bad night ($5 of risk a game, worst place, 60 s)

Nights are built by drawing sampled games at random, at the listed number of games a night. That ignores games on one night moving together.

| | judge | both halves |
|---|---|---|
| usual night (median) | +$0.46 | +$0.29 |
| worst 1 in 20 | −$1.50 | −$2.93 |
| mean of the worst 1% | −$4.34 | −$5.70 |
| worst single game seen | −$3.69 | −$4.33 |
| share of nights below zero | 13% | 20% |

**What stops it:** only the risk cap. A game can lose at most $5, a 16-game night at most $80. The pull after a goal does not stop it.

## How goal times were mapped, and the error

The store has game-clock times only. Goals were placed, in order, on the one-minute steps where the pulled strikes' mids rose most, keeping wall-clock gaps at least as long as game-clock gaps. **Only 497 of 1,864 goals (27%) are confirmed by a buy that jumped 2¢.** The other 73% are set at the end of their minute, so the replay pulls late. No true wall-clock time was available, so the error is not measured.

## Not verified

- Goal wall times (above). The after-goal cut and the two reaction times depend on them.
- **Regular season 2025-26 is barely tested.** Early markets had few strikes, sparse candles and thin prints. 440 of 719 worst-place fills are May and June 2026 playoffs; 149 are October 2026.
- Queue position: best and worst bounds only. One contract per strike per minute.
- Own-quote effect on takers; size beyond $5 a game.
- Period starts (+8, +62, +116 min) are assumed.
- 2 strike print pulls hit the page limit.
- Kalshi's strike suffix means "over N.5" in 2025-26 and "N or more" in October 2026. Settlement uses Kalshi's own result field, which agrees with final scores under that reading.

## Process

- Calls: 1,612 by `pull.py` (cap 3,600), about 220 of them in a first pass with wrong period starts that was discarded before any score (SPEC amended), plus under 20 probes.
- W172.1's games excluded: its file lists 241 across four NHL series (58 inside this window), not the 85 in the block.
- W172.1's +2.9¢ is what all makers earned together. A quote that rests at the best ask and cannot choose its taker does not reproduce it across both halves.
