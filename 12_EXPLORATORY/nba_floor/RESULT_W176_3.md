# W176.3 — who is on the floor (RESULT, 2026-12-23)

EXPLORATORY look-back, challenger only. No order, switch, arm, box or `leaf_map.json` change. SPEC: `SPEC.md` (committed before any code, pull or score).

**Verdict: hypothesis closed (W176.3 T4-LINEUP, parked for R&D). Leaf = no bet. No pre-registration draft.** After a substitution the winner mid does not move toward the floor gap in the next three minutes: **0.00c, 90% [-0.37, +0.37]**, 160 held-out games, 877 windows.

## 1. The floor table (held out: 2025-26 possessions)
Possession-level ridge (lambda 2000, chosen on 2025 only) over 1,042,853 possessions, 877 players, 5,282 games, 2022-23 to 2025-26; ratings for a date use earlier games only. Baseline: the two teams' season-to-date points per possession. Gain = lower squared error per possession, 90% game-clustered.

| cut | possessions | games | MSE gain [90%] | gain % | calibration slope | disagreement sd, pts/100 |
|---|---|---|---|---|---|---|
| all | 262,420 | 1,322 | 0.00153 [0.00121, 0.00184] | 0.107 | 0.91 | 4.4 |
| Q4 | 63,029 | 1,322 | 0.00150 [0.00074, 0.00225] | 0.106 | 0.85 | 4.7 |
| last 5 min within 5 | 9,026 | 589 | 0.00122 [-0.00032, 0.00277] | 0.092 | 0.87 | 4.1 |
| 6 or fewer season starters of ten | 197,651 | 1,322 | 0.00183 [0.00145, 0.00222] | 0.129 | 0.95 | |
| 7 or more season starters | 64,769 | 928 | 0.00059 [0.00006, 0.00111] | 0.041 | 0.67 | |

Small and real overall; strongest on bench-heavy floors; not shown in the clutch cut. The percentages are tiny because one possession is mostly noise.

## 2. The operator's question
"Point guards by mid-range shooting in the last 2 minutes, defensive five, against a top-5 defence that is bottom-10 on the perimeter": **13 attempts in 2025-26, 11 players, most by one player 2. It ranks nobody** (Booker 1 of 2, Spencer 0 of 2, D'Angelo Russell 1 of 1).
Widening: last 5 close 18 attempts, fourth quarter 71, whole game 299, four seasons 519 — still no ranking; no opponent in 2023 or 2024 and one in each of 2025 and 2026 had that defensive shape. Drop the opponent (four seasons, defensive five: 28,244 attempts, 194 players) and the split-half correlation is 0.15.
It stops being thin only at **any zone, any five, any opponent** (237 players, 207,228 attempts, split-half 0.53). Full ladder: `example.json`. "Defensive five" here = the shooter plus at least two of the other four in the best third by ridge defence effect. Guards = PAM creator family.

## 3. The leaf
- Change table: `data/changes.csv.gz`, 9,226 rows from 10,883 changes in 350 games (1,657 without a usable quote pair; 353 without a gap). Typical |gap| 3.2 pts/100 (75th 5.6, 90th 8.3). Median wait to the first usable quote: 90 s.
- Fit half: minimum gap 6 pts/100 (+0.26c there). Frozen in `fit.json` (commit before the judge). Detectable effect on the judge half: **0.62c**, much finer than the ~2c the block expected.

| judge half, cents, signed toward the gap | games | windows | mean [90%] |
|---|---|---|---|
| **primary: mid, next 3 min** | 160 | 877 | **0.00 [-0.37, +0.37]** (-0.20 without the best 3 games) |
| placebo minutes (same game, score, period) | 160 | 868 | +0.23 [-0.18, +0.66] |
| real minus placebo | 160 | 868 | -0.20 [-0.76, +0.35] |
| total rung, off+def gap | 126 | 526 | +0.22 [-0.40, +0.87] |
| last 6 game minutes only | 23 | 29 | -2.65 [-5.88, +0.69] (too thin to read) |
| **taker, after spread and both fees** | 160 | 877 | **-3.60 [-3.97, -3.21]** |
| before the first quote (not pre-registered) | 160 | 875 | +0.01 [-0.31, +0.33] |

**What this says:** a one-round-cost move (about 2c) is outside the interval, so there is no arm and no measurable price feature from substitutions at this horizon. **What it does not say:** that the market prices the bench. The floor table's edge over team averages is small, and the mid moved toward the gap neither before the quote nor after it.
Join check: corr(mid, home margin) 0.80; mean home mid 0.88 up by 10+, 0.16 down by 10+.

## 4. Wired (logged only)
`nba_engine/floor_state.py`: `value_on(book, date, ten names)` returns value, percentile, sample, the lines it moves, the stage and how stale the book is, or names what it does not know; `gap(...)` compares with the last 6 game minutes; `feed_floors` reads both feed shapes. A book dated after the game is refused. The committed book is as of 2026-07-01: **stale for 2026-27** (no rookies, old teams); `floor.py YYYY-MM-DD` writes a dated book to `exp_output/`. Seat row B14 in `nba.toml`. Nothing calls it in a serving path; surface_delta 0 live.

## Name misses
65 of 78,675 name slots (7 players: Yang Hansen 24, Tyler Burton 13, Adama Bal 12, Hayden Gray 7, Keshon Gilbert 6, Chris Manon 2, LJ Cryer 1); 105 of 11,363 floor states had an unmapped side and were dropped.

## Feed shape, autumn 2026
One payload read for shape on 2026-12-23: each period has `rotations: [{clock, home: [5 names], away: [5 names]}]`, unordered; `events` has no `lineupchange`, no wall clock on rotations, and no entry at a period's start. So in 2026-27 the opening five and the wall time of a change both have to come from elsewhere (the score events carry wall clock and game clock).

## Departures from the block and SPEC
- Roles come from the event store as of the date, not from PAM's files (PAM names the guards in the example).
- The baseline is team season-to-date ppp shrunk (k = 200) with a home adjustment.
- "Already moved before the quote" was added after the SPEC; it is descriptive.
- `example.py` reads the W171.5 depth data from that worktree, not from main.

## Not verified
- All figures are from this Mac, not the box.
- Whether a `rotations` entry is the five after or before its clock; player-name match rate on 2026-27.
- Kalshi change stamps against broadcast time (a lagged stamp would hide an early move; the pre-quote row is the only check).
- Why 16 sampled games had no feed.

## Method
M2 (ridge shrinkage to player and role), M3 (price move at a quote a full minute after the change), M4 (one primary), M7 (the in-game fan as the slow side). Failure modes checked: look-ahead (dated ratings, date guard), score in disguise (placebo matched on score and clock), stale stamps (60 s wait, pre-quote move).

LIBRARY: M3 - size the detectable effect from the fit half's per-game sd before the look; here it was 0.6c, not the 2c guessed from per-window price swings.

Rerun: the scripts keep their cache in `12_EXPLORATORY/nba_floor/raw/` (ignored by git). Copy `exp_output/NBA_FLOOR` there to avoid a new pull. After the path change, floor.py, leaf.py build and example.py reproduced the committed outputs.
