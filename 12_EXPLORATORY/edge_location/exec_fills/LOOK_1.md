# H-EXEC-4 LOOK 1 - filled demo orders vs the close, net of the fee charged (W137.5)

**Last reviewed:** 2026-12-03. Held **2026-12-03 ~02:15Z** (the 12-01 10:00Z slot was **not held**; reported, not filled in). PREREG.md and `exec_fills.py` unchanged.
Data: box task `exec_fills_export` (`04_EXECUTION/BOX_TASKS/results/20261203T021151Z_exec_fills_export.md`), read 2026-12-03T02:11:59Z,
296 of 296 forward fills (first export run lost 46 rows to the 60 KB bridge cap and was NOT used). Forward = first fill after 2026-11-20T20:00Z,
13 days. 294 settled, 2 unsettled/void (counted, not imputed). Fee: every row carried the fee actually charged (0 schedule fallbacks).
Rows used: `look_1_recs.jsonl` (no order ids). Code: frozen `exec_fills.py` (net, cell, game, bucket, split) + `look_1_run.py` (applies PREREG 4-5).

## Result: CONTINUE. No cell is SUPPORTED, none is NOT SUPPORTED.
**Named lead** (2-6 h, all arms pooled, n_target 310): n 97 fills / 26 games, t = 0.313, OBF one-sided alpha spent 0.00046,
net **+0.111** per contract, interval at that level [-0.224, +0.291] -> **continue (not supported yet)**. SUPPORTED needs the lower bound above 0.
**All fills pooled** (n_target 3,436): 294 fills / 70 games, t = 0.086, net +0.079, interval [-0.089, +0.202] (alpha spent ~0 at t this low).

## Per cell (arm x family x hours-to-start; cell n_target 1,238 per arm x family)
A cell is judged at >= 10 fills and >= 5 games. `lo` is the lower bound at the OBF spent level for the cell's t; at t this small the spent alpha
is ~0, so no cell can be SUPPORTED regardless of its mean.
| Arm | Family | Hours | Fills | Games | t | Net / contract | Lower bound | Result |
|---|---|---|---|---|---|---|---|---|
| FADE | NBA SPREAD | 0-2h | 21 | 12 | 0.017 | +0.028 | -0.212 | continue |
| FADE | NBA TOTAL | 0-2h | 10 | 5 | 0.008 | +0.037 | -0.335 | continue |
| MODEL_FADE | NBA SPREAD | 0-2h | 21 | 6 | 0.017 | -0.189 | -0.552 | continue |
| MODEL_FADE | NBA TOTAL | 0-2h | 17 | 7 | 0.014 | +0.146 | -0.457 | continue |
| MOMENTUM | NBA SPREAD | 0-2h | 21 | 10 | 0.017 | -0.094 | -0.455 | continue |
| MOMENTUM | NBA SPREAD | 2-6h | 54 | 14 | 0.044 | +0.101 | -0.317 | continue |
| MOMENTUM | NBA SPREAD | 6-24h | 38 | 7 | 0.031 | +0.290 | -0.069 | continue |
| MOMENTUM | NBA TOTAL | 0-2h | 23 | 6 | 0.019 | +0.039 | -0.213 | continue |
| MOMENTUM | NBA TOTAL | 2-6h | 24 | 6 | 0.019 | +0.275 | -0.474 | continue |

17 further cells have fewer than 10 fills or 5 games: **not judged (below n)**, never judged alone. Full list: `look_1_obf.json`.
Reading, not a verdict: MOMENTUM spread 6-24 h is +0.29 on 38 fills but those are 7 games; MOMENTUM total 2-6 h +0.27 on 6 games.

## Routing
No cell's interval is wholly below zero, so no "hypothesis closed for that cell (H-EXEC-4, parked for R&D)" is issued at this look. Every judged cell
stays COLLECTING; placement and size priority are not awarded to any cell. Nothing is routed away.

## Not done / limits
- Secondary CLV (`markout.close`) is null for every row: the fill join runs without candles. Not reported.
- Control variate, EB partial pooling and BH are not wired into frozen `exec_fills.py` main; with nothing passing the raw clustered interval, BH has nothing to test and
  shrinkage toward a pooled mean of +0.079 cannot lift a cell over a bound this wide. Variance reduction is **not measured**. Pre-cut fills were not exported (157 counted, descriptive only).
- Design factor 2 (game clustering) is still an assumption; the forward fill rate is ~296 in 13 days (~23/day), vs the PREREG's 157 in 8 days (~20/day).
  At ~23/day the lead's 310 fills at 2-6 h is slower than 2026-12-26 (97 lead fills in 13 days = ~7.5/day -> ~2027-01-12 for 310). ESTIMATE.

## Next look
**2026-12-08 10:00Z** (Tuesday), then weekly. Modal outcome, stated before it is read: continue; the lead reaches t ~0.45 (~140 fills), where spent alpha is ~0.004.
