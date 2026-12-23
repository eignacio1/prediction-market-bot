# W174.4 SPEC — does a resting seller of live NHL overs keep anything after the goals? (fixed before any pull)

EXPLORATORY look-back. No capital, Kelly 0, no order. Nothing here is execution evidence (GG-527).

## Expert sheet
1. Discipline: live-sports market making. Terms: adverse selection, pickoff, queue bounds (best = first in line, worst = traded through), reaction time, tail loss.
2. Chosen: print-by-print replay of one fixed quote; bar read on $ per game at a $5 risk cap with a betting-based bounded-mean test (Waudby-Smith and Ramdas), exact for many small wins and rare large losses because it uses the known bounds, not an estimated variance. Rejected: game-clustered t-test (flatters this shape).
3. Evidence standard: net > 0 on judge at WORST queue and 60 s reaction; test and bootstrap interval beside it. Reference class: W172.2 (queue bounds), W172.1 NHL over pool.
4. Web search (12-23): no published in-play exchange markout study found (Whelan, karlwhelan.com/Papers/Betfair.pdf, is not in-play); skew guidance (jmasm.com/index.php/jmasm/article/view/461) says no interval method is reliable for skewed, outlier-heavy means.
5. Likely failures here: (a) pulling before the seller could have seen the goal; (b) a stale quote refreshed by hindsight; (c) one night carrying or erasing the average.
6. Have: trade prints, 1-minute quotes, game-clock goal times. Lack: wall-clock goal times (proxy: the market's own jump, below), queue position (bounds).

## Population
- KXNHLTOTAL games dated 2025-10 to 2026-06 (2025-26) and 2026-10, matched to `exp_output/NHL_EVENTS`. September 2026 preseason and November-December 2026 are out.
- Excluded: every NHL game in W172.1's `games.parquet` (85 per series; 241 games across its four NHL series, 58 of them inside this window; all are excluded). Count corrected 12-23 during the pull, before any score.
- Sample (seed 1744): 300 games, spread evenly over the months (a short month gives all it has); within a month, shuffled, alternately fit and judge. Pulled in an order that keeps months and halves level, so a stop at the call cap leaves a balanced sample. Cap 3,600 calls at 1 a second.

## Clock
- Live from scheduled start + 8 min to market close. Period starts for strike choice: scheduled + 8, + 62, + 116 min (assumed, not observed). Amended 12-23 before any score: the first text said +47 and +85, which leaves out the intermissions; the 40 games pulled under it were discarded and pulled again.
- Strikes: at each period start, the two over strikes whose mid is nearest 5c and 12c (never by volume). They are quoted for that period.
- Goal wall time (proxy): the K goals of the store (shootout excluded) are placed, in order, on the K one-minute steps with the largest summed upward mid moves across the pulled strikes, subject to wall gap >= game-clock gap, the intermissions, and a window of predicted time -10 / +35 min. Inside that minute the onset is the first YES-taker print at least 2c above the previous minute's ask; if none, the END of the minute. Error cannot be measured against a true clock. It is reported as: share of goals with a jump print, and the result with every onset moved 30 s and 60 s later.

## The quote (one rule, not tuned)
- Rest a sale of YES at the best ask of the last completed minute, only while that ask is 2c to 15c. One contract per strike per minute: at most one fill, then re-quote next minute.
- Fill: a YES-taker print at or above our price (best place in line) or strictly above it (worst place).
- After a goal: between onset and onset + R the order stays at its pre-goal price and can be filled. It is pulled from onset + R for 60 s. R = 10 s and 60 s.
- Hold to settlement. Fee: `quant/money.fee_rate(series, price, "maker", "live")`.

## Measures
- Net per contract (cents), and $ per game at $5 risk: fills taken in time order until the risk (1 - price per contract) reaches $5. $ per night = games on that date in the listed population x mean per game.
- Bar (judge, worst, R = 60 s): net per contract > 0 and $ per game > 0. "Pass" also needs the betting test on $ per game, one-sided 0.05. Above zero only at best place = a lead for a forward demo quote; the window decides.
- Test: capital process on per-game $ scaled to [0, 1] from the fixed bounds [-5, +1.0]; fixed bet grid, averaged; reported p = 1 / peak capital. Games are the unit, in date order. Also: `quant/inference.cluster_bootstrap` 90% interval by game and by night, and the result without the best three games.
- Breakdown: period, score gap at the fill, price; share of fills in the 60 s after an onset and their net; the same quote with no pull.
- Bad night at $5 a game: median night, 1-in-20, mean of the worst 1%, worst seen, and what bounds it.
- Fit half is reported first; judge is read once. No parameter changes after either.
