# H-DEPTH-NFL-V3-1 — NFL engine v3's weather and matchup inputs (and its priced shift) as candidate router splits (pre-registration)

**Last reviewed:** 2026-12-05 (W148.3). **Status:** pre-registered, committed before any row carries an `nfl_v3` field. Code
`decision_trees/nfl_v3_splits.py` behind `PM_NFL_V3_SPLITS`, default OFF (pre-committed key in `logging_switches.WAVE148_KEYS`; `deploy/demo_fill.env`
line commented; the window turns it on, memory-gated). Doctrine: DOCTRINE §1 (ADR-0077). **Measure moved:** DEPTH D1 NFL (credit, done: see §9) and, when
rows log and are judged, D6 layer 3 for the NFL game cells. **Not a D5(b) move today (§8). Not "applied" until judged; not a money claim; no model_p input.**
Companion: EXP-NFLD1-001 (does v3's *price* beat the market / its own neutral; section 8 there) — this file does not test that and does not touch it.

## 1. What is tested
Whether the **net return of each arm** (RIDE / FADE / MOMENTUM, net after the exact taker fee) differs by leaf, per cell family, where the leaf is read off
what NFL engine v3 consumed for that game. Four splits, thirteen leaves. Leaves are fixed here, before any row; thresholds are NOT set from any v3 row
already logged (v3 has been on since SW-10 D9, 2026-12-04; none of its rows were read to write this file).

| Filter | Series (cells) | Leaves | Definition |
|---|---|---|---|
| `nflv3_wx@total` | KXNFLTOTAL, KXNFLTEAMTOTAL | indoor / calm / windy / cold / wet | `nfl_engine.filters.weather_leaf` applied to the forecast weather block v3 recorded for the game (roof, temp, wind, precip; lead gate bypassed, the row's timestamp is the point-in-time bound, as in v3). **Same thresholds and same Open-Meteo forecast as seat N22's `weather` filter** (wind >= 15 mph, temp < 35 F, precip > 0, dome / closed roof). Overlap stated, not hidden: what is new is the carry-forward and the per-leaf scoring joined to v3's own recorded read. |
| `nflv3_xpass@total` | KXNFLTOTAL, KXNFLTEAMTOTAL | xpass_low / xpass_mid / xpass_high | home offence `xp` + away offence `xp` (pass EPA per play, excess over league, `MatchupBook` v3 crosses as v3 consumed them). low if <= **-0.03399**, high if >= **+0.05025**, else mid. |
| `nflv3_xside@side` | KXNFLSPREAD, KXNFLGAME | home_edge / even / away_edge | (home `xp` + `xr`) - (away `xp` + `xr`) (pass EPA + rush success excess). home_edge if >= **+0.07084**, away_edge if <= **-0.07084**, else even. Symmetric: swapping home and away swaps the edge leaves. |
| `nflv3_shift@total`, `nflv3_shift@side` | all four series | v3_down / v3_flat / v3_up | v3's **combined** shift for that market's YES probability, `p_yes - p_yes_v3_neutral` (weather and matchup are zeroed together in the neutral run, so only the *sum* of the two classes is a price). up if >= **+0.01**, down if <= **-0.01** (one Kalshi tick), else flat. |

**Cut points.** The two matchup cuts are the 1/3 and 2/3 quantiles (and the symmetric 2/3 quantile of the side difference) of the **historical** matchup book
`matchup_book_v3@32c4c2a29848`: 544 games of the 2024 and 2025 seasons, crosses point in time at each game's week. Script `12_EXPLORATORY/nfl_v3_splits/cuts.py`, output
`cuts.json`; a test pins the constants in the code to that file. No logged v3 row is read by either. The shift tick and the two carry limits below are round constants fixed a priori.

**Unknown is a counted outcome, never a scored leaf:** v3 did not use a forecast for the game (`no_forecast`, refused, error); matchup book more than 1 completed week behind the game's
week (`weeks_missing` > 1); no carried v3 entry for the game (`unknown:no_carry`, the game's first T1 run); entry older than 72 h at the row (`unknown:stale`); entry stamped after the row
(`unknown:pit_not_yet_held`, never used); the market's shift not from the same stage as the game entry (shift unknown only).

## 2. The connector (rule 25)
v3 runs at **T1 only**, after the frozen run's rows are written, into its own ledger (`PREGAME_SHADOW_NFLV3`). With the key on, the same stage also appends, per game, the recorded weather
block and the two offences' crosses, and per market the shift, to `<v3 ledger dir>/_carry.json` (last 3 entries each, games older than 21 days pruned, atomic replace; the v3 ledger rows are
byte-identical with the key on or off — test). A router row at `ts_utc` for an NFL game market reads **the latest carried entry whose own timestamp is <= its `ts_utc`**; the entry's age is stamped
(`age_h`). So a T1 row sees the previous T1 stage's read, and T2 / T3 rows see the last T1 read (a point-in-time carry-forward, age <= 72 h), not a re-read. The field lands on the router row as
`nfl_v3` = {prereg, key, status, v3_ts_utc, age_h, leaves, inputs}. It is **not** put in `filters`, so `filters_n`, `filters_fired`, `split_*`, the arm and every order are unchanged
(byte-identical router row with the key on and off apart from the one added key, and identical arm-order result: tests `test_router_row_is_byte_identical…`, `test_the_order_the_venue_receives…`).
It cannot become a split until a separate, logged promotion under the kept rule after its judged n.

**If a memory gate switches `PM_NFL_ENGINE_V3` off, this connector has no inputs.** The stage does not run, the carry file is not written, every row says `unknown:stale` (then `unknown:no_carry`),
and the population stops growing. That is a stated stall, not a leaf result. The same applies to `PM_NFL_V3_SPLITS` itself, which the window turns on only after a memory read.

## 3. Population
Router rows on NFL game markets (`NFL_GAME_TOTAL`, `NFL_TEAM_TOTAL`, `NFL_SPREAD`, `NFL_MONEYLINE`, bands T1-T3) **from the commit that carries this file, with `PM_NFL_V3_SPLITS` on.** Nothing before it is judged.
Two rows per game that share a stage are not independent: cluster = game.

## 4. Arms, metric, multiplicity
RIDE / FADE / MOMENTUM as `quant.retro_route.arm_nets`; net = payoff - ask - taker fee. Never model_p vs market. Per-leaf mean net with a game-clustered bootstrap; BH q = 0.10 over leaves x arms within a
cell family, one-sided (net > 0). Banding per SW-10 D10 and `evidence/profit_bands.py` (W145.1) (loose: held-out mean > 0 on >= 10 games; middle: + pooled P(net>0) >= 0.90; strict: >= 15 games, lower bound > 0, BH q 0.10) is *reported*; only the strict
band at judged n can promote a leaf through the kept rule. A leaf enters `filter_splits.json` only by that rule (not thin, arm != NO_BET, held-out games >= 10, held-out net > 0). Until then it is logged and cannot change an arm.

## 5. Judged n (derived from variance; the same assumed grids as H-DEPTH-NFL-COV-1 §4, re-derived at the first look from measured rows per game and ICC)
Row-net sd ceiling 0.5, alpha 0.05, power 0.80, one-sided, `quant.variance.games_needed` (ceiling of the float). Per leaf:

| Lift | Ladder families (total, team total; 4 rows / game, ICC 0.5) | Side families (spread, moneyline; 1 row / game) |
|---|---|---|
| 3c net | **1,074 games per leaf** | **1,718 games per leaf** |
| 5c net | **387 games per leaf** | **619 games per leaf** |

(H-DEPTH-NFL-COV-1 prints 1,073 / 1,717 / 386 / 618: it truncated the same quantity. Same function, same inputs.)

## 6. Earliest date the NFL slate reaches it (PROOF_CALENDAR line)
About 272 regular-season games a year; a tercile leaf (xpass, xside, shift if it fills evenly: **its share is unknown until rows exist and is not assumed from any v3 row**) holds about **91 games a season**.
The 2026 regular season has about 5 weeks left after this file (about 25 games per tercile leaf; later if the window turns the key on later, and every date below shifts with it). Cumulative games per tercile leaf: 2026 about 25; then +91 per full season.

| Judged n per leaf | Reached | Calendar |
|---|---|---|
| 387 (ladder, 5c) | after 4 more full seasons | end of the **2030** regular season (Jan 2031) |
| 619 (side, 5c) | after 7 | end of the **2033** season |
| 1,074 (ladder, 3c) | after 12 | end of the **2038** season |
| 1,718 (side, 3c) | after 19 | end of the **2045** season |

The weather leaves are uneven: on the 454 stored 2024-26 outdoor forecast games (`nfl_weather_backfill.csv`, historical, not v3 rows; roof is not stored there, so every game was read as outdoor) calm 80.6%, cold 8.4%, windy 5.7%, wet 5.3%.
If about a quarter of games are indoor (an assumption, not measured here), windy / cold / wet hold roughly 11-17 games a season each: **they do not reach 387 inside any horizon worth dating**; those three leaves are logged and described, never
judged on their own. The pooled path (router v2, `PM_SPLIT_POOLING`) carries its own power calendar (the window's line: it arms no leaf today and dates its first earned arm to 2027); it does not read `nfl_v3` today (§7).
**No look before judged n is a verdict:** counts per leaf, mean net, no routing, no merging of leaves after the fact. The first *descriptive* look (counts and unadjusted intervals, labelled so) is the end of the 2026 regular season (early January 2027).

## 7. What is not wired, stated
`decision_trees/evidence/weekly.split_leaves_of` reads `router.filter_leaves` / `router.depth_leaves` only; **it does not read `router.nfl_v3.leaves`**, so router v2's pooling does not see these leaves. Adding them is a
separate step with its own PREREG line (it changes which candidates pooling tests). A scorer for this hypothesis (leaf x arm nets from settled rows) is likewise a first-look task, not built here.

## 8. D5(b) NFL: what it needs, and what this file does not do
Seats N22 (weather) and N23 (matchup crosses) are already `applied` in `SEATS/nfl.toml` on the v1 inputs (W110.1: 0 / 82 leaves earned an arm; null). So **D5(b) NFL "applied" does not move from this block** (18 applied of 27 before and after).
These splits are new candidate splits *of the same two classes*, fed by the engine's own recorded inputs. They would count as additional applied factors only if given their own seat rows, and a seat row reads `applied` only after a
per-leaf scored test exists. The earliest *judged* date is in §6 (2031 on the optimistic 5c ladder leaves); an earlier *descriptive* per-leaf scoring (the W110.1 bar) is possible after the first look in January 2027.
No seat row is added by this block (it would raise the denominator of 27 at stage `interpreted` before any evidence); that is a window decision, not made here.

## 9. D1 credit (done, separate from the splits)
`models/nfl_board_v3_meta.json` (built from the code by `scripts/nfl_v3_meta_build.py`, pinned by a test) and the `nfl_board_v3` entry in `scripts/distance_to_optimum_d1_manifest.json`: D1 NFL classes
`{personnel, team}` -> `{matchup, personnel, team, weather}`. Caveat that goes with the credit: v3 runs at T1 only, ships shadow, and a memory gate can turn it off; D1 counts what a *live* pre-game model conditions on.

## 10. Verdict words
SUPPORTED (a leaf-arm clears BH q 0.10 net after costs at its judged n: that leaf gets that arm through the kept rule) / NOT SUPPORTED ("hypothesis closed (H-DEPTH-NFL-V3-1, parked for R&D)"; the leaf stays RIDE / no bet;
no cell, market or arm closes) / NOT YET JUDGED (any look below n).

## 11. Modal outcome (pre-registered)
**NOT YET JUDGED through 2026-27 on every split; the three weather-extreme leaves never judged alone.** If judged later, the modal result is no leaf-arm earned: the same forecast and the same crosses already returned 0 / 82
leaves at W110.1 (engine dBrier +0.00005 and +0.00008 vs market, both intervals spanning 0; seats N22, N23). A positive result is a surprise and is read as one.

## 12. Guardrails
No cron, order, stake or cell; `kelly_fraction` 0. Router row, arm, side, split path and arm-order result byte-identical with the key on and off but the added `nfl_v3` key; v3 ledger rows byte-identical with the key on and off;
the carry file is ~0.3 MB at most (a 16-game slate, 3 entries per market) and is read once per mtime. Memory read at the window's gate before the key is turned on.
