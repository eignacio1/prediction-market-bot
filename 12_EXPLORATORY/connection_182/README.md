# Connection check, 2026-12-25 (window)

`nudge.py`: one game, pace +3 possessions a team, which prices move. Illustrative inputs.
`players_follow_the_game.py`: real games, does a player follow what his team is expected to score. Points 0.80 [0.71, 0.89], rebounds 0.47 [0.36, 0.58], assists 0.92 [0.79, 1.04]; the shared game uses 0. In-sample on opened seasons: a diagnosis. GG-2192.

`nudge_other_sports.py`: hockey and baseball pass a better team price to the players; football 0.09 to 0.26 on catches and yards, about 1.2 on touchdowns.

## The NBA fix (`fit_follow.py`, `src/prediction_market_bot/nba_engine/follow_game.py`)
Player mean = his own * (engine's team points / team's average so far) ** b. Fitted on 2022-24 against our engine's own predictions, read on 25,379 player games of 2024-26 (opened before by other work).

| Stat | b | Squared error, change [90%] | Fastest fifth of games, off by | Slowest fifth |
|---|---|---|---|---|
| points | 0.45 | -0.135 [-0.177, -0.094] | +4.9% to +2.2% | -2.8% to -0.7% |
| rebounds | 0.20 | -0.003 [-0.006, -0.000] | +2.0% to +0.8% | -2.1% to -1.1% |
| assists | 0.50 | -0.016 [-0.020, -0.012] | +6.6% to +3.6% | -4.8% to -2.5% |
| threes | 0.65 | -0.003 [-0.005, -0.002] | +5.1% to +1.2% | -2.4% to +0.6% |

The newer seasons want a larger b (points 0.80, assists 1.10). Not used: that would be fitting on the seasons it is read on. Refit when 2026-27 has enough games.
