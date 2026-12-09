EXPLORATORY, backward look-back, not a PREREG (COMMON_RULES_W153 rule 4). No forward row of any frozen test is read. No 2026-27 NBA row is requested (rule 3).

# SPEC W153.6: re-score the W151.4 Muse shot-zone split (H-DEPTH-ARCH-2) on held-out 2025-26 NBA spreads and totals

Written and committed **before any price is fetched**. Anything below that the data later disagrees with is reported, not edited. The only edits after the first fetch are dated `AMENDMENT` lines at the bottom.

## 1. What is fixed (from W151.4, `result.json`, not re-cut)
- **Factor:** `d` = home points-per-shot minus away points-per-shot, where pps(offence, defence) = sum over the five zones of (offence's own FGA share) x (defence's opponent-allowed FG%) x zone points (2,2,2,3,3). Profiles are **2024-25** (prior season), 30 of 30 teams, archive `eignacio1/sports-intel-archive` pinned SHA `8d8d615275c5e10f3c43501388aab66cb54f39ba`, chunks C-5830..C-5859, read through the contents API file by file (rule 10). Code is `score.py`'s, imported or copied line for line.
- **Leaves:** cuts from W151.4's training tercile fit, **fixed constants**: `lo = -0.01591052000000004`, `hi = 0.009643353333333613`. `d < lo` = away_edge, `d > hi` = home_edge, else neutral. Nothing is re-fit. First check of the run: rebuilding the 2024-25 table and re-fitting the terciles on W151.4's first 198 games must reproduce these two constants to 1e-9; if it does not, the run stops and says so.
- **Arm per leaf (picked by W151.4 on its 198 training games):** away_edge = RIDE, neutral = NO_BET, home_edge = RIDE. "Routed" means exactly this map, on every market type.
- **Training set (W151.4):** the first 198 of the 397 priced games ordered by (date, game_id); the last of them is game 22500995 on **2026-03-17**.

## 2. The held-out set
**Games dated strictly after 2026-03-17** (2026-03-18 onward). 2026-03-17 itself is excluded for every market type: W151.4's split falls inside that day (8 games, 5 train, 3 test), and "after the last training game" is only unambiguous by date. Everything on or before 2026-03-17 is in-sample or ambiguous and is **not scored**. Upper cut: 2026-07-01 (no 2026-27 row). Regular season, play-in and playoffs all count; the leaf rule uses prior-season profiles only, so a playoff game needs nothing the regular season lacks. Moneyline FADE needs the W109.1 tree's `p_t3`, which exists only for the 397 games (2026-02-11 .. 2026-04-12), so **moneyline is scored on its rows dated 2026-03-18 .. 2026-04-12** (a subset of W151.4's own 199 held-out games: the same games, minus the 3 played on 03-17), and the spread and total sets also run to the end of the playoffs. A like-for-like view (spreads and totals restricted to <= 2026-04-12) is reported next to the full one.

Honest overlap: the moneyline games in the held-out set are games W151.4 already scored. The spread and total **markets** are new, but they are the same games, so their outcomes are correlated with the moneyline's. Pooled numbers are clustered by game for this reason, and the new-information content of the moneyline row is zero. The like-for-like spread / total rows on those same games are therefore not independent evidence of the moneyline's lead; the post-04-12 games (playoffs) are the part nobody has scored in any form.

## 3. Data and the quote
- Kalshi public history only, no auth, $0, cached under `12_EXPLORATORY/archive_nba_split/w153_6_data/` (git-ignored). Series `KXNBASPREAD` and `KXNBATOTAL` (and `KXNBAGAME` only to cross-check the home / away order of tickers against the 397 rows). Game start times from Kalshi milestones, copied from the H-EDGE-5 cache that W152.2 used; a market whose event has no start time is dropped and counted.
- **Snapshot (T3):** the last 1-minute candle at or before `start - 60 min`, bid and ask forward-filled from the candles in the window `[start - 24 h, start - 55 min]`. 60 minutes matches W151.4's moneyline quote ("last hourly candle ending <= start - 1h"). A row needs a two-sided uncrossed quote (0 < bid < ask < 1, ask - bid <= 0.10). Sensitivity, declared now: T3 = start - 55 min.
- **Rows:** every settled market (`result` yes or no) of the game with a T3 quote whose **mid is in [0.25, 0.75]**. Wings (a 3c long shot) have no ride / fade decision worth the name and drown the per-game mean; the band was chosen before seeing any spread or total price. One game contributes several rows (several strikes); they are averaged within the game first.
- **Home / away order:** read from the ticker and checked against the 397 rows' (date, home, away). A ticker whose (date, teams) does not match a known game in the schedule built from KXNBAGAME is dropped and counted. A team code with no 2024-25 profile is dropped and counted.

## 4. Arms (no model probability exists for a spread or a total, so the arms are market-state arms)
For one market with YES ask `a`, YES bid `b`, mid `m = (a + b) / 2`, outcome `y`; taker fee `0.07 q (1 - q)` at the price paid `q`:
- **RIDE** = buy the side the market prices above 50c at its ask. `m >= 0.5`: buy YES at `a`, net = `y - a - fee(a)`. `m < 0.5`: buy NO at `1 - b`, net = `(1 - y) - (1 - b) - fee(1 - b)`. On a moneyline this is exactly W151.4's RIDE (favourite at the ask).
- **FADE** = buy the other side at its ask (the complement of RIDE). **This is not W151.4's FADE.** W151.4's FADE was "the side the W109.1 tree prefers when its net edge > 0", a model arm; a spread and a total have no engine behind them, so FADE here means "fade the market's lean". Moneyline is reported with **both**: W151.4's FADE (`fade_tree`, from its `p_t3`) and the complement FADE (`fade_comp`), so the two can be compared on the same games.
- **NO_BET** = 0.
- **Spread:** "RIDE" is the side with mid above 50c at that strike, i.e. the market's favoured outcome of "team X wins by more than N.5" (the favourite covering a long line is mid < 0.5 on the cover, so RIDE is the NO side there; that is the point of defining it by price). **Total:** there is no favourite; RIDE = buy the over if the over is priced above 50c, the under otherwise (the market's lean), FADE = the other one. MOMENTUM: not scored, no prior price in this look.

## 5. What is scored
Per game-level value: the mean over the game's rows (in the 0.25-0.75 band) of the arm's net per contract. Estimate = mean over games of those values (each game equal weight). Interval = 95% bootstrap over **games** (4000 resamples, seed 7). Power next to every number: games G, per-game sd, and the smallest |net| detectable at 80% power one-sided 0.05 = 2.5 x sd / sqrt(G) (the W150.1 / W152.2 convention).
Tables, each for **moneyline, spread, total, then pooled** (the pooled game value = the mean of the market types present for that game, equal weight per type; clustered by game):
1. pooled over leaves: RIDE, FADE, NO_BET;
2. per leaf x arm;
3. **routed** (the fixed arm map) and **the gain** = routed minus single-arm RIDE, with a paired game bootstrap interval (the gain is 100% from the neutral leaf, where routing swaps RIDE for 0);
4. the T3 = start - 55 min sensitivity of table 3.
Also reported: the funnel (events listed, with start, with a quote, in the band, mapped, in the held-out set), games per leaf, rows per game, win rate of RIDE rows against the price paid.

## 6. How the result is read (declared now)
- **Holds on this look** only if, on spreads and totals pooled, the routed arm's net is above zero with the 95% interval excluding zero **and** the gain over single-arm RIDE is above zero with its interval excluding zero. Anything less is "not confirmed at this n", with the detectable net beside it: if the interval includes zero and the detectable net is above the W151.4 pooled lead (+4.1c), the data could not have confirmed it, and the sentence says that, not "no edge".
- A leaf routing is read only from the leaf's table with its own detectable net beside it; a leaf with fewer than 30 games is listed and not read.
- No hypothesis closes a cell, market or arm. If it fails, the row reads "hypothesis closed on this look (H-DEPTH-ARCH-2, parked for R&D)" and the routing is stated in words: ride / no bet in these leaves.
- If it holds, a pooled forward test is written as a **PROPOSAL** for Earl's B-198 decision, not a PREREG (rule 4).
