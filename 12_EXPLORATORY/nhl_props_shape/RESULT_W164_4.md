# W164.4 — NHL player props (anytime goal, points): which shape earns? REPORT ONLY, no verdict

Code: `collect.py` (resumable, newest first, 163.2's historical fallback), `shape.py` (generic count families), `engine.py` (163.5 inputs + skater layer + game anchor), `score.py`. Numbers: `result_w164_4.json`; the collected quotes are `out/collected_nhl_props.jsonl.gz` (`gunzip` into `out/nhl_props_all.jsonl` to rerun score.py). No src edit; no order; Kelly 0.
Scoring is 163.2's: log loss, probabilities clipped [0.005, 0.995], Δ = first − second (negative = first better), paired, game-clustered 90% intervals. Brier is in the json and agrees in sign.

## Read this first — what was and was not run
| Piece | Status |
|---|---|
| Series inventory (before collecting) | Done. KXNHLGOAL (1+/2+/3+ goals; 1+ = anytime goal), KXNHLPTS (points), KXNHLAST (assists), KXNHLSAVE (goalie saves), KXNHLFIRSTGOAL (first scorer, no ladder). **There is no shots-on-goal series on Kalshi (KXNHLSOG / SHOTS: no markets live or historical): SOG is not scored.** Listed events: 1,133 historical (to 2026-10-20) + 483 live; first event 2025-12-01. |
| Collection | **451 of 1,465 store games that have a goal event**, capped at 60 min. Newest first, so the sample is **all 2026-27: 2026-10-15 → 2026-12-18**. **No 2025-26 game was reached** (1,014 games TO RUN). Series collected: KXNHLGOAL, KXNHLPTS. KXNHLAST and KXNHLSAVE not collected (TO RUN). 73 store games after 2025-11-23 have no listed goal event (Nov 23–30 predates Kalshi's first listing; a few are April 2026 games; not investigated). |
| Addendum (no pre-floor limit) | Applied: games after 2026-11-06 included. The sample straddles the floor (selection half is mostly before it, scoring half all after). |
| Split | By date at the median tip, fixed in the code: **selection 224 games, 2026-10-15 → 2026-11-18; scoring 227 games, 2026-11-18 → 2026-12-18.** Generic parameters chosen on selection only (base rate; zero mass / dispersion grid); the engine has no tunable. |
| Engine inputs | 163.5's frozen fit (`models/nhl_engine_board_v1.json`, fit window store seasons ≤ 2025, so **clean for every 2026-27 game scored**), `UpcomingRows.row_for` at each game's as_of = tip − 1 h (features from finished games only), W160.4 skater layer, lineup = team's last 10 box lines before as_of (161.4 recipe), league rates from seasons 2021–2024, reweighted by the game's own ML / spread / total quotes (`board_draws.anchor`, ESS floor, status `ok` in 227 / 227). |
| **Goalie snapshot (Muse)** | Vendored goalie files exist for **2026-11-10 → 11-24, 12-01, 12-08 only**. Of 227 scoring games: **85 used a snapshot row** (as_of-stamped, none after as_of read; 56 home / 46 away goalies confirmed, 29 / 39 expected-unconfirmed), **142 used the previous-starter proxy**. Before 2026-11-10 no game could have one. The snapshot date of each game is in `inputs_stamp["goalie"]["snapshot_at_utc"]` (not saved per game in the json; counts are in `engine_status`). |
| Store freshness | The checked-in local store ends 2026-11-02; I rebuilt 2026 from the free NHL API into a scratch copy (through 2026-12-18 18:00Z). 198 of its shift-chart fetches came back empty; the engine does not read shifts. The local store itself was not touched. |
| Stretch (skater points × team goals) | **Not run.** |

## 1. Coverage (451 games, all with a quoted ladder at tip − 1 h)
| series | games with event | markets | two-sided at tip − 1 h | scoring-half rows: 1+ rung / held-out rungs |
|---|---|---|---|---|
| KXNHLGOAL | 451 | 29,073 | 21,444 | 7,521 / 3,611 |
| KXNHLPTS | 451 | 21,546 | 19,873 | 4,176 / 5,374 |
Engine rows lost (of 20,682 scoring-half rows): player not in the draws (not among the lineup's top 18 by TOI) 986, name mismatch 349, jersey not on the game roster 308, no jersey 53. **Engine tables use only rows with an engine value; every engine comparison is on those rows**, which over-represent regular players (about 13% of anytime-goal rows dropped).

## 2. Columns
Two tests per stat, because an anytime ladder has one real level:
- **LEVEL (the 1+ rung = anytime goal / anytime point; no other rung supplies a level).** `mid` (the bar) · `base` (Bernoulli base rate, the pooled selection-set frequency: goals .161, points .450; the generic with no game information) · `engine` (game-anchored skater layer; no player-level information).
- **SHAPE (every rung except the ladder's main rung, i.e. 2+/3+ goals and 2+/3+ points; the main rung supplies the level).** `mid` · `poisson` (mean solved at the main rung, untuned) · `nb` (zero-inflated NB at the main-rung level, parameters picked on selection: goals π0 .05, α .1; points π0 0, α 0 = Poisson, grid edge) · `engine` (anchored on game lines only) · `engine_rung` (engine draws tilted so the main rung equals its mid: engine shape at the market's level).

## 3. Results, scoring half (227 games), Δ log loss [90% game-clustered]
LEVEL, anytime:
| stat | rows (engine rows) | base − mid | engine − mid | engine − base |
|---|---|---|---|---|
| goals | 7,521 (6,537) | +0.0318 [+0.0272, +0.0362] | +0.0054 [+0.0028, +0.0081] | −0.0263 [−0.0305, −0.0219] |
| points | 4,176 (3,958) | +0.0290 [+0.0221, +0.0361] | +0.0142 [+0.0098, +0.0187] | −0.0159 [−0.0228, −0.0091] |

SHAPE, held-out rungs (generic on all rows; engine on engine rows):
| stat | rows (engine rows) | poisson − mid | nb − poisson | engine − mid | engine_rung − poisson | engine_rung − nb | engine_rung − mid |
|---|---|---|---|---|---|---|---|
| goals 2+/3+ | 3,611 (3,373) | +0.0001 [−0.0010, +0.0012] | +0.0007 [−0.0001, +0.0015] | +0.0002 [−0.0021, +0.0026] | −0.0007 [−0.0019, +0.0006] | −0.0015 [−0.0033, +0.0004] | −0.0004 [−0.0020, +0.0013] |
| points 2+/3+ | 5,374 (5,118) | **−0.0018 [−0.0028, −0.0008]** | 0 (same grid point) | +0.0053 [+0.0007, +0.0100] | +0.0022 [−0.0003, +0.0047] | +0.0022 [−0.0003, +0.0047] | +0.0003 [−0.0026, +0.0032] |
Levels (log loss, engine rows): goals 1+ mid .426 · engine .431 · base .457; points 1+ mid .663 · engine .677 · base .693; goals shape mid .1384 · engine_rung .1379; points shape mid .3409 · poisson .3390 · engine_rung .3412.

What the numbers say, without a verdict:
- **At the anytime level the market's mid is not beaten by either generic or engine.** A base rate is 0.03 behind the mid; the game-anchored engine with no player-level signal is behind the mid by +0.005 (goals) and +0.014 (points) and ahead of the base rate. That is the engine's player split of the team total, and it does not reproduce the market's player-level information.
- **Held-out rungs, goals:** a plain Poisson at the 1+ level equals the market (+0.0001); tuning dispersion does nothing (worse by +0.0007, interval touches zero); engine shape at the market's level is a tie with the mid (−0.0004) and with Poisson (−0.0007, interval spans zero), 0.0015 ahead of the tuned NB with an interval that touches zero.
- **Held-out rungs, points:** Poisson at the main-rung level is **ahead of the market's own 2+/3+ rungs by 0.0018** (interval off zero), a small shape the market does not carry. Engine shape at the market's level does not add to it (+0.0022, spans zero); the engine without the level is behind the mid (+0.0053).

## Not verified / limits
- **One season-half (2026-10-15 → 12-18), 227 scoring clusters, selection and scoring both in the 2026-27 season.** No 2025-26 game; no April; the selection half sits mostly before the floor, the scoring half after. Rungs within a game share a game: intervals are game-clustered but not player-clustered.
- Magnitudes are small (a few thousandths of log loss). Nothing here is net of Kalshi fees or spread; it is a pricing-shape test, not a P&L test.
- Engine: expected lineup from the last 10 box lines (a late scratch or a returning player is wrong); the tie-break goal (OT goal / shootout winner) is **not allocated to a scorer**, so the engine under-prices goals by the OT-goal share (Kalshi's player-goal rule for OT/SO not read); goalie is the proxy in 142 of 227 games; roster match by jersey number + name prefix (349 name mismatches may include true matches with hyphenated or accented names); period shares and fit are the frozen artifact's.
- `engine` for points is points = goals + assists from the layer; assist splits are the league's p0 = 0.10 assumption (161.4 flag).
- Settlement is Kalshi's own `result`; non-yes/no results are dropped. Kalshi codes LA / NJ / SJ / TB are mapped to LAK / NJD / SJS / TBL.

## Routing words
On this sample, **NHL props are priced by a generic shape, not the engine's.** **Anytime goal / anytime point (1+ level): ride the market's mid** — neither a base rate nor the engine's player split matches it (engine +0.005 / +0.014 behind); the engine is an input to a leaf, not the price. **Goals 2+/3+: the generic shape suffices** (Poisson at the 1+ level equals the market; the engine's shape at that level ties it, and a tuned NB does not help). **Points 2+/3+: the generic Poisson at the market's main-rung level earns a small edge on shape** (−0.0018 vs the mid); engine shape does not add to it. Next n: the TO RUN collection (1,014 games: all of 2025-26 and 2026-09-30 → 10-14) lets the selection window sit on 2025-26 and the scoring window on 2026-27; goals shape needs roughly 4× the held-out rungs to put an engine_rung − Poisson effect of ±0.001 off zero.
