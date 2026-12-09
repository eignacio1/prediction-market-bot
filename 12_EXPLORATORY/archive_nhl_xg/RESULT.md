# W152.3 RESULT: NHL game-level xG as a tree split, backward look-back (exploratory, H-DEPTH-NHL-XG-1)

Last reviewed: 2026-12-08. Spec `SPEC.md` (commit 835f15b) was committed before any outcome was joined to a feature. Backward look-back on the closed 2025-26 season; no 2026-27 NHL
row was read (the Kalshi store's 420 non-2025-26 markets are dropped at load, unread). Code `fetch_xg.py`, `score.py`, `filters/nhl_archive_xg.py`; every number in `RESULT_TABLE.md`.
**xG data: MoneyPuck.com (free for non-commercial use, credit MoneyPuck.com), reached through Muse's archive at SHA feab5346; research use only, nothing installed, nothing on the box.**

## Verdict: nothing earns. No leaf-arm clears zero after costs; BH q 0.10 rejects none (smallest q = 0.964 of 12). The split does not change what the tree would do.
Modal outcome stated in advance (about 70%: no leaf-arm above zero, pooled slopes span zero) held.

## What was tested (and what was not)
- `xg_luck@side` (finishing vs xG): per team, last 20 prior games, 5on5 ((GF - GA) - (xGF - xGA)) per game; game gap = market favourite minus underdog.
- `xg_trend@side` (xG momentum): per team, 5on5 xG share over the last 5 prior games minus the last 20; same gap.
- NOT tested: xG share itself. The NHL engine already carries 5v5 xG for / against rates from its own shot-location model (`nhl_engine/inputs.py` `f5` / `a5`, stage "applied"),
  and W112.4 already tested high-danger shot quality (`shot_quality@side`, `@total`, `nhl_factors_w112/RESULTS.md`). So the xG family's plain share duplicates two things the repo has;
  these two features are residual and change terms the engine does not carry.
- Point-in-time: a team's features use games dated strictly before the game's date; fewer than 10 prior games gives `unknown`, counted not scored. Proved by
  `tests/test_nhl_archive_xg.py` (poisoning same-day and later rows leaves leaves unchanged; on the real table the features equal those computed from the truncated table).

## Data and n
2025-26 regular season, Kalshi KXNHLGAME close (last hourly candle within 3 h before the Muse start time, spread <= 10c, H-EDGE-5's `close_row`), joined to Muse's closing table: **1,309 priced games**
(of 1,312; 3 without a usable close). 1,142 have both teams at >= 10 prior games (167 `unknown`: the first ~3 weeks). **Train 685 (through 2026-01-29), held out 457 (2026-01-29 to 2026-04-16).**
Integrity: all-situation goals in the xG table equal the Muse final score in 985 of 985 regulation games.

## Pooled first (net per contract after half spread and taker fee, 90% game-clustered interval, per-game sd 0.49)
| arm | all known (n 1,142) | held out (n 457) | MDE80 (all / held out) |
|---|---|---|---|
| RIDE the favourite | -0.0433 [-0.0674, -0.0193] | -0.0352 [-0.0729, +0.0026] | 0.037 / 0.057 |
| FADE the favourite | -0.0015 [-0.0256, +0.0226] | -0.0087 [-0.0465, +0.0290] | 0.037 / 0.057 |
RIDE at -0.043 reproduces H-EDGE-5's NHL moneyline favourite bucket (-0.0432 on 1,296 games): the pooled base is the same one. Pooled slope of RIDE net on the standardized gap (per 1 sd):
luck -0.0012 [-0.0252, +0.0228] (held out +0.0179 [-0.0199, +0.0556]); trend +0.0015 [-0.0226, +0.0255] (held out +0.0320 [-0.0053, +0.0694]). Slope MDE80 0.037 (all), 0.057 (held out). Both span zero.

## Per leaf per arm, held out (leaf cuts and arm picks fitted on the 685 train games)
| split | leaf | arm picked on train | RIDE held-out net [90%] | FADE held-out net [90%] | n | MDE80 |
|---|---|---|---|---|---|---|
| luck | fav_luckier | FADE | +0.0080 [-0.0525, +0.0684] | -0.0515 [-0.1120, +0.0089] | 172 | 0.092 |
| luck | even | FADE | -0.0585 [-0.1294, +0.0124] | +0.0149 [-0.0560, +0.0858] | 132 | 0.108 |
| luck | dog_luckier | NO BET | -0.0635 [-0.1293, +0.0023] | +0.0190 [-0.0469, +0.0848] | 153 | 0.100 |
| trend | fav_rising | FADE | +0.0119 [-0.0521, +0.0760] | -0.0559 [-0.1200, +0.0081] | 155 | 0.097 |
| trend | flat | FADE | -0.0780 [-0.1493, -0.0067] | +0.0340 [-0.0373, +0.1052] | 131 | 0.108 |
| trend | dog_rising | NO BET | -0.0450 [-0.1067, +0.0166] | +0.0013 [-0.0603, +0.0630] | 171 | 0.094 |
Routed (each leaf plays its train-picked arm), held out: luck -0.0151 [-0.0457, +0.0155]; trend -0.0092 [-0.0391, +0.0206]. Best single arm from train (FADE) held out: -0.0087 [-0.0465, +0.0290].
Routed minus single: luck -0.0063 [-0.0283, +0.0157]; trend -0.0005 [-0.0235, +0.0225]. **The routed result is not better than fade-everything, and fade-everything is flat.**
The only held-out interval that excludes zero is `trend / flat / RIDE` at -0.078 [-0.149, -0.007]: a loss, below its own MDE (0.108), one of 12, and it is the same ride-loses pattern as the pooled favourite.

## Power: what this n can and cannot say
Per leaf MDE80 is 0.09 to 0.11 per contract; pooled held out 0.057. Every point estimate above is inside those bands, so no leaf is resolved either way. To resolve a 2c net per leaf at sd 0.49 takes about
(2.5 x 0.49 / 0.02)^2 = 3,750 games per leaf, roughly 11,000 games for three leaves, about 8.6 seasons of 1,312 games. One season cannot settle a leaf; this look-back can only say "no large effect".

## Puck line, descriptive only (no Kalshi 2025-26 puck-line price exists: gross against the de-vigged book close, no costs, no net, no BH)
Eleven of twelve held-out leaf-arm cells span zero. The exception: `trend / flat`, FADE the puck-line favourite, +0.0899 [+0.0264, +0.1534], n 131, MDE80 0.097. It is the same 131-ish games where the moneyline
RIDE loses 0.078, so it is one pattern read twice, not two confirmations, and it is a gross read against a book close nobody can trade at on Kalshi. Not a lead, not routed. Totals were not scored: Kalshi has no 2025-26 total
price and no total feature was pre-registered (a total split would need a combined scoring-over-xG term; registered here as a follow-up, not built).

## Routing this implies (words, not a verdict)
Nothing is routed from this block. In these leaves the favourite ride loses after costs in 4 of 6 leaf cells held out (and pooled), fade is about flat, and the xG-luck and xG-trend splits add nothing over choosing one arm. That is "routed to ride / no bet in these leaves"
(the tree already sends ride-the-favourite to no bet here by the pooled H-EDGE-5 result), not "no edge": hypothesis closed (EXP-W152.3-NHLXG-1, parked for R&D). Reopen when one of these is true: a point-in-time xG (the bot's own out-of-time xG from `nhl_engine/inputs.py`) replaces MoneyPuck's
xG vintage; 2026-27 NHL rows exist for a forward look (not read here); or a total / puck-line price exists on Kalshi.

## Limits
One season, one split, 12 cells, per-leaf MDE ~0.1. MoneyPuck's xG model vintage is not point-in-time (COVERAGE.md). Rolling windows do not cross the season boundary. The Kalshi close is the last hourly candle, 0-60 minutes stale.
Momentum arm not scored (one close per game; momentum on the book path was closed in EXP-W117.2-MOM-moneyline).
Built OFF: `decision_trees/filters/nhl_archive_xg.py`, key `PM_NHL_ARCHIVE_XG` (default off); no router call; the table on the box is Earl's call (B-134).
