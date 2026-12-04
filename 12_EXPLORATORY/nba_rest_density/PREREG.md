# PREREG — NBA rest and schedule density as a tree split (W141.3, EXP-NBADEPTH-002)

**Last reviewed:** 2026-12-04. **Frozen before any scored row.** To write this I read the vendored 2026-27 schedule (dates, teams, tip times) and nothing
else: no price, no outcome, no net figure, no shadow row. Changing anything below after the first scored row is a new pre-registration, not an edit.

Binds to: DOCTRINE (a factor is applied when it is a tested split in the tree, scored per leaf, net after costs, held out, per arm); ADR-0075, ADR-0077.
"Does not beat the market" is a routing result, never a stop. Companion to `12_EXPLORATORY/nba_depth_splits/PREREG.md` (EXP-NBADEPTH-001, S1–S5).

## 1. Why this class (D5(b) NBA, step 2)

Of the NBA classes not applied as a tree split, rest / schedule density has the best permitted point-in-time data. It comes from a file committed to git
(`data/reference/nba_schedule_2026_27.json`, 1,226 regular-season games, MIT, W139.1), fixed before the season and amended only with a stamped `known_at`
(W140.2). It needs no box score (usage / lineup wait on GG-2036), no snapshot that starts mid-season (S3 / S5 started 11-10), and no paid source.
Rest and back-to-back already feed the engine's game means (`nba_pregame_features.py`), so the engine's probability already carries them; what has
never been done is to test them as a split that decides the arm per leaf. That is this block's whole claim.

## 2. The split — two filters, one input

Population: NBA game cells, series `SPREAD`, `MONEYLINE`, `GAME_TOTAL`, `TEAM_TOTAL`, bands T1–T3 (same cells as EXP-NBADEPTH-001).

**S6a `rest@side`** (cells SPREAD, MONEYLINE). `rest_days(T)` = Eastern-date gap from T's previous scheduled game to this game, minus 1 (0 = back-to-back).
Leaves: `both_b2b`, `home_b2b_only`, `away_b2b_only`, `neither_b2b`; `unknown` when either team has no earlier game (season opener) or the game is not found.

**S6b `density@total`** (cells GAME_TOTAL, TEAM_TOTAL). A team is *dense* if it played at least 2 games on the 3 Eastern days before this game (this
game is its 3rd in 4 nights or worse). Leaves: `both_dense`, `home_dense`, `away_dense`, `normal_density`.

Arms the split may change per leaf: RIDE / FADE / MODEL_FADE / MOMENTUM / NO_BET, chosen by the fit window, scored on the held-out window (section 4).
Game lookup: the row's game is the earliest scheduled meeting of that ordered (home, away) pair whose tip is not more than 4 h before the row's `ts_utc`.
Tags are computed by `decision_trees/filters/nba_depth.py` (`rest_leaves`), logged in each row's `depth_leaves`. They are in no `nba_depth_v2.json` entry, so
`DepthSplits.lookup` ignores them: **they cannot change an arm** (proved by test). No `filter_splits.json` entry is written; the leaves are logged, and
nothing in this block is `kept`.

Leaf shares on the vendored schedule (`leaf_shares.json`, schedule only): `away_b2b_only` 14.7%, `home_b2b_only` 11.8%, `both_b2b` 4.2%, `neither` 67.9%,
`unknown` 1.3% (16 openers); `away_dense` 17.4%, `home_dense` 16.0%, `both_dense` 9.1%, `normal_density` 57.5%.

## 3. Point in time

The schedule used is the league's pre-season published schedule; the file's `snapshot_utc` (12-04) is only when we downloaded it, so the base file is treated as
known throughout and every amendment (reschedule, Cup knockout slot, play-in) applies only from its own `known_at`. Rest uses only games with a tip strictly
before this game's tip (a violation raises). Nothing reads a score or a box line.

## 4. Test (frozen)

**Forward only.** The judged rows are 2026-27 rows that were logged WITH `rest@side` / `density@total` in `depth_leaves`, i.e. tagged at logging time after this
commit reaches the box. Rows logged earlier are not re-tagged and are not read for this split (they have known outcomes). **No look-back test is named: no
2025-26 retro look is run** (the vendored schedule is 2026-27 only, and re-deriving 2025-26 would add a second source).
Harness: the one EXP-NBADEPTH-001 uses (`quant.retro_route`, 70/30 split by game, same costs, arms, `MIN_FIT_ROWS=60`, `MIN_FIT_GAMES=20`,
`MIN_TEST_GAMES=10`, `DRAFT_TEST_GAMES=15`, game-clustered bootstrap CI, Benjamini–Hochberg q=0.10 across all S6 tests). Kept and draft-strength rules unchanged.
Router v2 earns an arm in a leaf on its own rule (P(net>0) >= 0.90 and path e-value >= 10). `score_depth.py` is NOT edited here: adding S6 to its `FAMS`
would score pre-freeze rows. The scorer extension is a later block and must filter on rows that carry the S6 tags.

## 5. Judged n and calendar

`calendar_out.txt` (W137.1's `unpooled` / `pooled`, 8.24 games/week, sd 0.495, real leaf shares). Judged alone, no leaf earns within 104 weeks at a true net of
+0.05 per contract; at +0.10 only `away_dense` does (104 weeks, 2028-12). Pooled to the parent: +0.10 earns at 23 weeks (2027-05-14, after the regular season
ends, so it slips to 2027-28); +0.05 at 98–99 weeks. Held-out bar: a leaf needs about 33 games (20 fit + 10 held out) at 1.2–1.4 games a week for the largest
leaves, so none is kept before about 2027-05/06. Reading: how long if the effect is real and this size, not whether it is.

## 6. Modal outcome, recorded now

Through the 2026-27 regular season **no S6 leaf reaches the held-out bar**; every leaf routes to the v1 arm / NO BET, status COLLECTING. A look at 2027-01-15
reports leaf counts only (games per leaf), no net. A split with no kept leaf after the 2026-27 season is logged as "hypothesis closed (EXP-NBADEPTH-002-S6a /
S6b, parked for R&D)": that closes the test, not the cell, the market or the arm.

## 7. Known limits (stated, not hidden)
- A game postponed after the schedule file was cut, and not yet an amendment, would give a wrong previous game for the next one. Rare; the amendment refresh runs every 6 h.
- Cup knockout and play-in games count only once they are amendments; before that a team that played one looks more rested than it was.
- Travel (miles, time zones, altitude; seat B12) is NOT in S6: it needs the hand-built city table and tested null in the engine (W110.2). A later, separate pre-registration.
- Rest is calendar-day based, not hours between tips; a late tip followed by an early tip is not distinguished.
