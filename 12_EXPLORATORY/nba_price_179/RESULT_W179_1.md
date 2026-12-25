# W179.1 — the NBA price, joined (result, 2026-12-24)

Everything ships OFF. No order, no install, no switch, Kelly 0. No betting test (add-in). Nothing from a game on or after 2026-11-01 fits,
chooses or judges anything. Seed 20261224; `season_table.csv.gz` sha256 38dbc119c62c3c82; SPEC.md and its two amendments.

## Distance to Kalshi (RMS of our margin minus Kalshi's, 896 games of 2025-26): 4.60 -> 3.78
| Version | To Kalshi, points | Results RMSE, same 896 |
|---|---|---|
| Engine alone | 4.595 | 14.860 |
| + form | 4.150 | 14.698 |
| + stakes | 4.234 | 14.768 |
| + back-to-back | 4.556 | 14.856 |
| + form + stakes | 3.829 | 14.627 |
| **Shipped: form + stakes + back-to-back** | **3.784** | **14.624** |
| (Kalshi itself) | 0 | 14.224 |

What each part is worth inside the shipped version (taken out): form 0.39, stakes 0.34, back-to-back 0.05. Player value: weight 0.
Kalshi has no total in this table, so totals have no ruler. All of 2025-26, results RMSE (printed, not judged): 14.502 -> 14.298.

## The pass rule against results (leave one season out, judged 2022-23 to 2024-25; squared-error change, 90% interval; below 0 is better)
| Margin | Change | Interval | Read |
|---|---|---|---|
| Shipped, joint fit (form .842, stakes .831, home b2b -2.293, away b2b +2.473) | -4.04 | -5.74 to -2.39 | **passes**, each season below 0 |
| form + stakes | -2.85 | -4.32 to -1.46 | passes |
| form alone | -2.08 | -3.22 to -1.00 | passes |
| stakes alone | -0.07 | -0.93 to 0.76 | does not pass alone; passes joint (interval on its weight excludes 0) |
| value alone | 0.33 | -0.02 to 0.69 | weight 0 (joint .131, -.500 to .744) |
| back-to-back on the leftover | -1.23 | -2.01 to -0.45 | passes |

| Total | Change | Interval | Read |
|---|---|---|---|
| **Shipped: form 1.005** | -15.54 | -19.73 to -11.37 | **passes** |
| stakes alone / value alone | 0.68 / -1.88 | -0.03 to 1.42 / -3.11 to -0.63 | joint weights hold 0 (.095; -.345, -.688 to .006): written 0 |
| back-to-back | 0.62 | 0.07 to 1.16 | worse: written 0 |

Other versions tried, not shipped: stretch of our margin (results 0.02, -.22 to .26; ruler 3.956, worse) and a rating from this season's
margins (results -0.39, -.95 to .13, does not pass; ruler 3.776).

## One number (step 2)
- The server's total was 1.9 under the table's because the frozen v3 is trained on 2024-2026 and v4 on 2017-2026. With the same fold's
  coefficients they agree. The fix is a season coefficient file made by the tested recipe (`data/reference/nba_coeffs_2027.json`), loaded
  only under `PM_NBA_SEASON_SHIFTS=on`. No constant; frozen artifacts unchanged. `season_stakes.APPLY` is now True (still behind the switch).
- Residual column: the **news** column (injury report an hour before tip) matches the table's definition (50 games: max 0.0005 points). The
  morning column differs by 2.47 points on average, max 8.2. Form reads `nba_residuals_2026_27_w179.csv` (453 games, news column).
- Live against offline, 50 games, shipped pieces: **same feed 50 of 50** within 0.05 (max 0.0006). ESPN feed, which the server reads:
  **49 of 50** (2026-03-09 OKC v DEN: total -0.054; the two feeds disagree on the three-point-luck input). `parity50*.json`.
  The bar is met on the same feed and missed by one game, by 0.004, on the live feed.

## What our price still misses (`gap.py`, `after.py`; ranked against Kalshi; sizes overlap and do not add)
| # | What | Size, points | t | Does it help on later games? |
|---|---|---|---|---|
| 1 | Which team (same team again and again; last-5 correlation .585) | 2.13 | 9.2 | yes, later-half RMS -0.31 |
| 2 | Team strength read from this season's margins | 0.84 | 5.0 | barely (-0.015) |
| 3 | Time of season (our margin's scale moves by month) | 0.82 | 4.9 | no, gets worse |
| 4 | Who is out | 0.62 | 3.7 | no (-0.03) |
| 5 | Size of favourite | 0.62 | 3.7 | barely (-0.003) |

- Teams Kalshi rates below us: WAS, SAC, MEM, BKN, MIL, DAL. Above us: DEN, CLE, IND, LAL. This needs roster state the engine does not
  hold (trades, shutdowns, who is really playing late). That is the next build; this wave did not build it.
- RMS by month after: Dec 2.79, Jan 2.82, Feb 4.24, Mar 4.03, Apr 5.52. The gap is mostly after the trade deadline.
- Back-to-back was the biggest item finishable today, and it is built. The sizes fitted on results are now slightly bigger than Kalshi's
  (mean leftover on back-to-back games changes sign: home only +0.71, away only -1.04).

## Memory (this Mac, not the box)
| Job | peak_mb | What ran |
|---|---|---|
| Nightly score | 17.9 | one empty night |
| Late pass, pricing child | 30.1 | no games: imports only |
| All season pieces applied to one game | 30.7 | tiny box |

No real game ran either job here. W178.4's estimate for a real late pass is about 83-99 MB; the limit is 90. **The window must read it on Linux.**

## Switch list for the window
1. Merge; nothing changes. Then `board_nba_late_reprice_run` and `engine_vs_kalshi_nightly_run`: both `peak_mb` under 90.
2. Box score file current through last night, today's injury reports cached; `PM_NBA_WHO_PLAYS=on`; read one row's `who_out`.
3. Re-run `12_EXPLORATORY/nba_price_179/build_residuals_179.py` for games since 12-23, commit, deploy.
4. `PM_NBA_SEASON_SHIFTS=on` (also loads the season coefficients: totals move up about 1.9).
5. Read one morning row: form, stakes and rest each give a reason and none says "failed".

## Not verified
- Anything on the box, Linux memory, a real-game peak.
- Rest reads the box file's dates: if last night is not in it yet, or a game is priced more than a day ahead, both sides read as rested.
  The late pass does not recompute the season pieces.
- Older risk, not from this wave: the props box parser raises on all-star sides ('STARS') and could break in February if the box fetch
  keeps those games.
- 2025-26 has been looked at many times. The ruler is margin only.
- Bets the new price opens: not tested (add-in).

Matching Kalshi is the floor. None of this is an edge.
LIBRARY: M10 - a frozen model file and the backtest table can come from different training years; compare coefficient vintage before code.
