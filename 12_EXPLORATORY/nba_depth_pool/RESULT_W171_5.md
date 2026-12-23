# W171.5: does routing on PAM and rest beat routing without them? (NBA 2025-26, EXPLORATORY)

**Not on this sample.** Depth routing earned **0.57c per game less** than market-state routing, 95% interval **[-1.32, +0.21]c**
(294 games after 2026-03-17, game bootstrap; smallest difference detectable at 80% power: 1.10c). The interval does not clear zero, so
under SPEC.md's reading rule **H-DEPTH-NBAPOOL-1 is closed on this look (parked for R&D)**. PAM and rest stay factors in the tree and
in the engines. No forward pre-registration is drafted.

Source: `result_w171_5.json` (`python3 run.py score`); rules fixed in `SPEC.md` (commit d38d816) before any outcome join.

## Coverage
519 games priced, 225 to 03-17 (fit), 294 after (judge; moneyline 196 of them, ending 04-12). **Known-leaf share: 100%** on PAM side,
PAM total, rest side and rest total. All 10,380 rotation player slots mapped to a PAM id. Moneyline outcomes match the 397-game file
(0 mismatches). Judge rows: 4,394 (spread and total rungs included, playoffs too).

## The number (net per game after the taker fee, at the touch)
| router | net | 95% | share of rows bet |
|---|---|---|---|
| base (family, price tier) | +0.92c | [-0.01, +1.85] | 18% |
| depth (PAM + rest) | +0.34c | [-0.77, +1.44] | 44% |

Neither router's own net is above zero.

| depth minus base | difference | 95% | detectable | arms changed (of 182 cells) | to a real bet | to no bet |
|---|---|---|---|---|---|---|
| **PAM + rest (primary)** | **-0.57c** | [-1.32, +0.21] | 1.10c | 29 | 25 | 4 |
| PAM alone (secondary) | -0.52c | [-1.25, +0.23] | 1.06c | 24 | 20 | 4 |
| rest alone (secondary) | -0.11c | [-0.42, +0.18] | 0.42c | 10 | 10 | 0 |

A "cell" is a (family, tier, PAM leaf, rest leaf) combination present in the judge set. The 29 changes touch 1,514 judge rows and 275
games. Depth does change routes, mostly from no bet into a bet (16 to fade, 7 to ride), and those changes did not earn more. By family
(primary): moneyline -0.23c [-2.09, +1.92], spread -0.30c [-0.92, +0.29], total -0.83c [-2.20, +0.46]. Rest alone moved no moneyline arm.

## What it rules out, and what a forward test would cost
- Ruled out at 95% on this sample: a pooled gain above **+0.21c per game**.
- A pooled forward test for half of that (+0.10c) needs about **33,400 games** (about 27 regular seasons): not worth registering.
- For scale: a 0.55c difference (half of today's detectable) needs about 1,180 games, roughly one regular season. The interval above
  already excludes a gain that large here.

Both counts use this sample's per-game sd (6.7c) and this design; a different split or price moves them.

## Method
M2: every input is point-in-time (rotation = last 10 team games, each started at least 4 h before the quote time, start minus 60 min; PAM record
effective on the game date). M4: each leaf's per-game net shrunk toward its (family, tier) with `partial_pool`; leaf needs 10 fit games;
PAM and rest deviations add; one primary test. M5: both routers judged on the same rows; NO BET scores 0.

## Limits
- **EXPLORATORY:** the PAM records were written in November 2026 from seasons before 2025-26; `recorded_at` is ignored here.
- Not fresh data: W153.6 already read these judge games (shot zone), and earlier depth blocks used 2025-26.
- PAM and rest are not crossed, so an interaction between them is not tested. Shot zone is left out (SPEC).
- Theoretical fills: taker at the last 1-minute candle quote at start minus 60 min. No size or depth of book.
- ESPN refused this machine, so box scores are the sportsdataverse 2026 release file; it matches the store built from the other source on
  2,455 of 2,462 regular-season team-games, none missing.
- H-DEPTH-NBA-S6 (forward rest test) is untouched: it reads 2026-27 rows only.
