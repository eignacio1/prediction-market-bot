# W152.3 SPEC: NHL game-level xG as a tree split (H-DEPTH-NHL-XG-1), backward look-back

Last reviewed: 2026-12-08. Written and committed BEFORE any 2025-26 outcome was joined to a feature (only the xG rows were being downloaded when this was
committed; no feature code was run and no price, score or result had been joined to a leaf).
Exploratory look-back on a closed season, not a forward PREREG (COMMON_RULES_W152 rule 4). No 2026-27 NHL row is read (rule 3).

## What is tested
Two layer-3 splits built from MoneyPuck game-by-game team rows (via Muse's archive, see COVERAGE.md), 5on5 situation, each team's PRIOR
games of the same season only (gameDate strictly before the game's date), minimum 10 prior games per team else leaf `unknown` (counted,
never scored):

- **`xg_luck@side`** (finishing vs xG): per team, over its last 20 prior games, goal differential minus MoneyPuck xG differential per game,
  `((GF - GA) - (xGF - xGA)) / games`. Positive = results have run ahead of process. Game feature = favourite's value minus underdog's.
  Mechanism: the Kalshi close prices recent results partly; a team whose goals outrun its xG is priced above its process, so the
  favourite whose luck is much higher than the underdog's should be a fade leaf and the reverse a ride leaf.
- **`xg_trend@side`** (xG momentum): per team, 5on5 xG share (`xGF / (xGF + xGA)`) over the last 5 prior games minus the last 20.
  Game feature = favourite's trend minus underdog's. Mechanism: the price lags a recent change in process.

NOT tested, by design: season-to-date or rolling xG share itself. The NHL engine already carries 5v5 xG for / against per 60 (own shot-location
xG, `nhl_engine/inputs.py` `f5` / `a5`, stage "applied") and W112.4 already tested high-danger shot quality as a split
(`shot_quality@side`, `@total`). An xG-share split would duplicate both. Luck and trend are changes or residuals the engine does not carry
(its only goals-vs-xG term is the previous goalie's saved-above-expected).

## Population and prices
2025-26 regular season. Kalshi KXNHLGAME (moneyline) from the w84-3 store (`exp_output/KALSHI_HISTORY_NHL`, hourly bid / ask candles,
public endpoint, $0), joined to Muse's NHL closing-lines table (`archive_intake/closing_lines.py`, hash-verified) by Eastern date and
team pair for start time, final score and the book close. Close = the last candle within 3 h before the Muse start time, spread <= 10c,
two-sided, mid in [0.02, 0.98] (H-EDGE-5 `close_row` rules). One row per game. Favourite = the side with mid >= 0.5. Puck line and
total have no Kalshi 2025-26 price (nhl_consensus RESULT B2), so they are scored only as a descriptive read against the de-vigged book close, gross, never
as net.

## Arms (moneyline, per contract, net after the Kalshi taker fee plus half spread, `quant.costs.taker_entry_cost`)
RIDE = buy the favourite at the ask. FADE = buy the underdog at the ask. NO BET = 0. MOMENTUM is not scored: one close per game, and
momentum on the book path was already closed (EXP-W117.2-MOM-moneyline, parked for R&D).

## Procedure
1. Pooled first: RIDE and FADE net over all games and over the held-out part; per feature, a pooled slope of RIDE net on the standardized
   gap (game-level, one row per game, HC1 SE, 90% interval).
2. Time split by start time: the first 60% of scored games fit the tercile cuts (33rd and 67th percentile of the gap) and pick each leaf's arm
   (highest train net of RIDE, FADE, NO BET; ties and a train net <= 0 for both go to NO BET). The last 40% is held out. Everything reported
   per leaf is on held-out games.
3. Per leaf per arm: n, net, 90% game-clustered interval (`quant.variance.clustered_mean`), per-game sd, and the smallest |net| the n can
   detect at 80% power (one-sided 0.05: 2.5 x sd / sqrt(n)). Routed result = each leaf played with its train-picked arm, held out.
4. Multiplicity: BH q 0.10 over the 12 held-out leaf-arm cells (2 splits x 3 leaves x RIDE / FADE), one-sided for net > 0.
5. Verdict vocabulary: a leaf-arm is a LEAD if its interval is above 0 and it is not BH-rejected; SUPPORTED needs BH. Below the stated MDE a
   leaf is UNDERPOWERED whatever its point estimate. A losing look closes only this test (hypothesis closed, EXP id, parked for R&D).

## Modal outcome stated in advance
About 70%: no leaf-arm has a held-out interval above zero after costs; the pooled slopes span zero. About 25%: one nominal lead that does not
survive BH. About 5%: a BH survivor. In any case nothing is routed from this block: the table stays off the box (B-134) and the key is OFF.

## Known limits (stated now)
- One season, ~520 held-out games, ~170 per leaf: per-leaf MDE near 0.09-0.10 per contract, far above any plausible effect.
- MoneyPuck xG is a model fitted on a span that includes later seasons; the game rows are fixed numbers published after each game, so the
  features use only earlier rows, but the xG model vintage is not point-in-time. Said, not corrected.
- Rolling windows do not cross the season boundary (2024-25 rows are not used), so the first ~3 weeks of each team's season are `unknown`.
- MoneyPuck terms: free for non-commercial use, credit MoneyPuck.com. Research use only here; credited in RESULT.md and the PR.
