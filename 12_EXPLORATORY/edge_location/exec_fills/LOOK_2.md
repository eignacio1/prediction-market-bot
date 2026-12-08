# H-EXEC-4 LOOK 2 - filled demo orders vs the close, net of the fee charged (SW-11)

**Last reviewed:** 2026-12-08. Held **2026-12-08 ~10:20Z** (due 10:00Z). PREREG.md, `exec_fills.py` and `look_1_run.py` unchanged; procedure identical to LOOK_1.
Data: box task `exec_fills_export` (`04_EXECUTION/BOX_TASKS/results/20261208T101142Z_exec_fills_export.md`), read 2026-12-08T10:12:10Z, **301 of 301**
forward fills (row_bytes 31,386 < 52,000 cap: single export, complete; fills and settlements pages complete). 0 unsettled/void. Records: `look_2_recs.json`
(built from the export exactly as look_1_recs.json: series = ticker prefix, filled true, markout.close null; Look 1's 296 rows re-derive with 0 mismatches).
Run: `PYTHONPATH=src python3 look_1_run.py look_2_recs.json look_2_result.json`.

## Result: CONTINUE. No cell is SUPPORTED, none is NOT SUPPORTED.
**Named lead** (2-6 h, all arms pooled, n_target 310): n 97 fills / 26 games, t = 0.3129, alpha spent 0.00046,
net **+0.111** per contract, interval [-0.224, +0.291] -> continue.
**All fills pooled** (n_target 3,436): 301 fills / 77 games, t = 0.0876, net +0.074, interval [-0.083, +0.227].

## Per cell (judged: >= 10 fills and >= 5 games)
| Arm | Family | Hours | Fills | Games | t | Net / contract | Lower bound | Result |
|---|---|---|---|---|---|---|---|---|
| FADE | KXNBASPREAD | 0-2h | 21 | 12 | 0.017 | +0.028 | -0.212 | continue |
| FADE | KXNBATOTAL | 0-2h | 10 | 5 | 0.0081 | +0.037 | -0.335 | continue |
| MODEL_FADE | KXNBASPREAD | 0-2h | 21 | 6 | 0.017 | -0.189 | -0.552 | continue |
| MODEL_FADE | KXNBATOTAL | 0-2h | 17 | 7 | 0.0137 | +0.146 | -0.457 | continue |
| MOMENTUM | KXNBASPREAD | 0-2h | 21 | 10 | 0.017 | -0.094 | -0.455 | continue |
| MOMENTUM | KXNBASPREAD | 2-6h | 54 | 14 | 0.0436 | +0.101 | -0.317 | continue |
| MOMENTUM | KXNBASPREAD | 6-24h | 38 | 7 | 0.0307 | +0.290 | -0.069 | continue |
| MOMENTUM | KXNBATOTAL | 0-2h | 23 | 6 | 0.0186 | +0.039 | -0.213 | continue |
| MOMENTUM | KXNBATOTAL | 2-6h | 24 | 6 | 0.0194 | +0.275 | -0.474 | continue |
| RIDE | KXNHLGAME | 6-24h | 10 | 9 | 0.0081 | -0.100 | -0.584 | continue |

17 further cells below n: not judged. Full list: `look_2_result.json`.

## The finding that matters more than the verdict: the forward sample stopped growing
Look 1 (12-03) had 296 forward fills over 13 days (~23 / day). Look 2 (12-08) has **301: 5 new fills in 5 days**; the newest fill is 2026-12-07T18:23Z.
The named lead is unchanged at 97 fills (its n_target is 310). At ~1 fill / day no cell reaches a judgeable t this season. Cause not yet known
(orders not placed, placed and not filled, or not joined): SW-11 reads it next (counts only). This is an EXECUTION (E1) problem, not a test result.

## Routing
No interval is wholly below zero: no hypothesis closed, nothing routed away. Every cell stays COLLECTING. Look 3 (12-15) runs on look_3_cut (D14: earned-leaf
taker orders excluded and counted); its paged twin is ready (W151.2).
