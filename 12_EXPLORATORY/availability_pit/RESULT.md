# W167.3 — NFL inactives into the player layer (2026-12-21)

Descriptive. 27 games. **This is not a test** and no verdict follows from it.

Reproduce: `python3 12_EXPLORATORY/availability_pit/measure.py --data <checkout holding exp_output>` (about 5 minutes).
Per game: `per_game.json`. Per moved prop: `moved_props.csv`.

## The rule as built

- Input version `nfl_availability_w167_3`. The frozen player-layer artifact is unchanged; with no snapshot the prices are unchanged.
- Only a snapshot with `snapshot_at_utc` strictly before the price time, and at most 3 days old, is read. The latest one wins.
  A null list means "not published", not "nobody out". Marker rows are skipped.
- A listed player gets zero snaps: every one of their props prices at P(YES) = 0.
- Their rate goes pro rata to the top remaining players at the same stat (`topk` of the layer). For passing, the backup takes the
  vacated attempts at the backup's own per-attempt rate.
- Price time in this measurement: kickoff minus 5 minutes. Board: nflverse closing spread and total, the same in both arms (a mild
  look-ahead on the price time; it cancels in the with/without delta, not in log loss against the market).

## Games changed

- 27 of 27 covered games (11-12 to 11-23) had a snapshot read and at least one prop input changed. 11 games have a mean price move
  under 0.02, six of them under 0.001.
- 13 games from 12-14 on are excluded (H-POOLED-1 sealed).
- Listed names: 159 matched to a rate, 67 matched with nothing to vacate, 94 unmatched (mostly players with no stat row, or whose
  last row is on another team).

## Price deltas

- **Spread, total, moneyline, team total: 0.0 on all 2,000 markets.** By construction: the game engine is anchored to the market line
  and takes no availability input.
- Props: 4,151 quotes priced, 2,805 moved. Yards props are mostly unpriced because their stat gates failed (rush yards, receiving
  yards, pass yards), so they cannot move.

| Group | n | mean abs delta | median | p90 | max | direction |
|---|---|---|---|---|---|---|
| Teammates | 2,755 | 0.045 | 0.008 | 0.145 | 0.492 | all up |
| Listed out | 50 | 0.211 | 0.172 | 0.501 | 0.870 | all down |

Teammates by stat (n, mean abs delta): pass attempts 6, 0.299; completions 6, 0.271; receptions 1,574, 0.059; rush + receiving yards
201, 0.060; rush attempts 208, 0.042; touchdowns 760, 0.010.

## Log loss vs the market

Tight quotes (bid above 0, ask below 1, spread 0.10 or less). Lower is better.

| Group | n markets | games | without input | with input | market |
|---|---|---|---|---|---|
| Teammates | 2,617 | 27 | 0.4549 | **0.4602** | 0.4202 |
| Listed out | 35 | 10 | 0.3221 | 0.0001 | 0.3850 |

- **The redistribution made teammate prices worse.** 11 games better, 16 worse. Mean price: without 0.274, with 0.322, market 0.294,
  realised 0.270. The rule overshoots.
- The listed-out row is true by construction (price 0, no stat row settles NO here). It says the lists were not contradicted: no
  listed player has a stat row. It says nothing about price quality.

## What was not verified

- The redistribution is a rule. It is not fitted and not held out. A teammate's recent rate may already reflect the absence, so it
  can count the same absence twice.
- Kalshi's settlement of a player who does not play was not checked. P(YES) = 0 assumes it settles NO.
- Not wired into any live run: the callers (`board_draws`, `box_sources`, combo shadow) are not this block's files.
- Name matching is full name (accents folded); nicknames are not handled.
- Snapshot files refused at intake may not be vendored. The 12-20 files are stamped 23:59Z, after most of that day's kickoffs.
- NBA new-format lineups were accepted from the written description only; no real Muse file of that format exists yet.

## Practice reports

`nfl:practice` was **not** added. `04_EXECUTION/MUSE_MONDAY_2026-12-21.md` names the job and its times but states no fields.
