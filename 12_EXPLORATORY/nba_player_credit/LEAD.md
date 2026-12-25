# Lead: credit recent form to the players, not the team (window, 2026-12-25)

EXPLORATORY. Not a result: six settings were tried on games looked at before.

Each game leftover (real margin minus engine) is shared over the players by minutes, ridge toward zero, walking forward by date (`lam` = ridge, `decay` = daily fade, `carry` = what survives into the next season). Tonight = the sum over each team, minutes averaged over its last five games. `ruler` = RMS distance to Kalshi margin on 896 games of 2025-26 after form, stakes and player credit (no back-to-back term): **3.829 before, 3.518 best**. `LOSO` = change in squared error against form + stakes, seasons 2022-23 to 2024-25, left one out.

When Kalshi disagrees with form + stakes, the result follows Kalshi with slope .94 (t 7.5); a team miss of the last five games repeats with slope .62 (t 19) and shows in results with .49 (t 3.4).

```
match 1.0 []
seasons {2024: 1215, 2023: 1214, 2025: 1213, 2026: 1213} ruler before 3.829
10 1 0.5 weights [0.62 0.78 0.21] t [4.1 4.  2.8] | LOSO vs form+stakes -0.14 t -0.5 | ruler 3.545 2026 results -1.23
10 0.99 0.3 weights [0.67 0.8  0.17] t [4.4 4.1 2.3] | LOSO vs form+stakes 0.04 t 0.2 | ruler 3.614 2026 results -1.01
30 1 0.5 weights [0.58 0.78 0.32] t [3.8 3.9 3.1] | LOSO vs form+stakes -0.41 t -1.4 | ruler 3.52 2026 results -1.33
30 0.99 0.3 weights [0.64 0.8  0.26] t [4.2 4.1 2.3] | LOSO vs form+stakes -0.12 t -0.5 | ruler 3.603 2026 results -1.0
80 1 0.5 weights [0.58 0.79 0.48] t [3.8 4.  3.2] | LOSO vs form+stakes -0.54 t -1.8 | ruler 3.518 2026 results -1.34
80 0.99 0.3 weights [0.64 0.81 0.42] t [4.1 4.1 2.3] | LOSO vs form+stakes -0.19 t -0.8 | ruler 3.603 2026 results -1.0
```

**Control (audit agent, 12-25):** the same ridge on TEAM names instead of players: squared error -0.32, distance 3.642 (from 3.829). Player minus team -0.22 [-0.50, +0.05]. So more than half of the lead is a better team rating; players add the rest, not proven.
