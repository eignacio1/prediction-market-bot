# RESULT W175.2 — NHL player points / goals / assists

## Plain answer
- The price is now within the bar on finished games it was not set on: **goals +0.08c** from the mid, **points -1.05c** (bar 1.5c). Before: -0.81c and -2.83c.
- No NHL player combination can be priced.
- Nine cells are registered (171 -> 180), not logging. The switch is off. Nothing was installed. Kelly 0.

## Gap by cause
116 games, 10-15 to 10-31 ladders, one quote per ticker; our price minus mid, mean [90%, clustered by game].

| Stat (tickers, mean mid) | Before | + overtime goal | + last-game lineup (now) | Actual dressed list | Actual ice time | Tilted to market totals |
|---|---|---|---|---|---|---|
| Goals (4203, 0.138) | -0.81c [-0.96, -0.68] | -0.52c [-0.66, -0.39] | **+0.08c [-0.03, +0.20]** | +0.05c | +0.02c | +0.20c |
| Points (5160, 0.270) | -2.83c [-3.10, -2.59] | -2.28c [-2.54, -2.04] | **-1.05c [-1.28, -0.83]** | -1.11c | -1.31c | -0.83c |

- **Overtime missing:** +0.29c goals, +0.55c points.
- **Who is listed:** about +0.6c goals and +1.2c points. This was the larger cause. The old rule ("3 of the last 10") listed people who did not play, which diluted everyone.
- **Ice time and league rate:** small. Team goals: model 6.29, market-level 6.34, actual 6.35.
- **Left on points (-1.05c):** actual ice time does not close it; tilting to market totals closes about 0.2c. The rest is not identified.
- **Against results, same tickers:** goals paid 15.08%, mid 13.77%, ours 13.85%. Points paid 27.81%, mid 26.98%, ours 25.92%.

**Held-out outcomes** (season 2025-26, 328 games, parameters from 2023-24 and 2024-25; expected / actual per listed dressed skater): top nine goals .214 / .212, points .588 / .601
(before: .201 / .213, .551 / .606). Others: goals .133 / .135, points .342 / .334.

**Late scratches** (listed, did not dress): 6.2% (260 of 4176), from 15.3% under the old rule.

## What changed
- `player_layer_v1.py`: the overtime goal and its assists are allocated in draws decided in overtime, not by shootout (shootout share from earlier seasons; overtime
  weights fitted on earlier seasons, `fit_ot.py`). Listed = dressed in the team's latest game and not for another team since (`lineup_rule.py`, chosen on 2023-25
  lineups). Off switch: output unchanged (tested).
- `price.py`: two or more legs of one NHL game, any of them a player leg, return `nhl_player_combo_gg2155` (GG-2155). Single legs, NHL team joints, NBA, NFL unchanged.
- `legs.py`, `market_type_registry.py`: `KXNHLPTS`, `KXNHLGOAL`, `KXNHLAST` x T1-T3, NOT_IMPLEMENTED. Saves stay unpriceable.

## End to end (this Mac, ten games 10-15 to 10-31, producer and challenger, `--no-anchor`)
| | Switch off | Switch on |
|---|---|---|
| Games built | 10 | 10 |
| Rows written / errors | 882 / 0 | 882 / 0 |
| Goals priced (tickers; players) | 0 of 420 | 407 of 420; 321 of 332 |
| Points priced | 0 of 462 | 456 of 462; 215 of 219 |
| Producer peak memory | 159 MB | 268 MB |
| Bytes per game | 62 KB | 566 KB |
| Challenger peak memory | 71 MB | 80 MB |

**Names missed** (14 player-game entries, 12 players):
- **Shared code, dropped for both (4 entries):** Albert and Anton Johansson, both Detroit, both `AJOHANSSON`. The ticker carries the jersey (20, 42), so this is fixable
  by putting the jersey in the key; that key is shared with `legs.py` and was not changed here.
- **Not on the list (10 entries, 10 players):** none had dressed in their team's latest game (checked against the store); they came back and played.
Assists: the file has no assists quotes, so coverage is unmeasured (358 player arrays were drawn).

## Switch-on order for the window
1. Merge this PR. Nothing changes on the box while the switch is unset.
2. Check box memory: producer peak rose 109 MB on the Mac for one game. The box gate is 280 MB free every hour and has been missed this week.
3. Apply `12_EXPLORATORY/nhl_props_live/promote_nhl_player_cells.patch` (nine cells to SHADOW, seat rows, and the shadow-count pins 76 -> 85 and 15 -> 24).
4. Set `PM_NHL_PLAYER_DRAWS=1` for the board-draws producer only, before 12-27.
5. Read back after the first slate: player rows by stat, `no_quote` / `player_not_in_draws` counts, producer peak memory, no NHL player combo row.

## Not verified
- Box memory, box paths and the live store's freshness with the switch on.
- The market anchor path (the end-to-end run used `--no-anchor`).
- Assists: no gap, no prop shape, no quotes.
- The lineup cause was **found** on the October diagnostic; the rule itself was chosen on 2023-25 lineups only. The October gap is therefore not fully untouched for that step.
- Points under the bar on 17 days of October; later months are not tested.
- Goalie saves are still drawn independently of goals.
- `rows.csv` was not used.
