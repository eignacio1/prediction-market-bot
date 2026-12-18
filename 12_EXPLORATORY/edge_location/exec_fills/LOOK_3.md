# H-EXEC-4 LOOK 3: filled demo orders vs the close, net of the fee charged (SW-11)

**Last reviewed:** 2026-12-17.

**When:** held 2026-12-17 ~04:20Z. **LATE:** it was due 2026-12-15. The 12-16 04Z run never happened because the operator's usage ran out. Lateness
changes nothing in the procedure: the cut is fixed by PREREG and the D14 amendment, not by the date of the look.

**Method:** unchanged. PREREG.md, `exec_fills.py` and `look_1_run.py` are untouched. Look 3 runs on `look_3_cut` (D14: earned-leaf taker orders
excluded and counted).

**Data:**
- Count read `20261217T040612Z_look_3_count_read` (325 rows, 33,783 bytes, 1 page, plan_sha 7b059a22e994eed3).
- Export `20261217T041248Z_look_3_cut`, read 2026-12-17T04:13:38Z.
- **325 forward fills, 2 unsettled or void.**
- Fills (49,976, 50 pages) and settlements (10,426, 11 pages) were pulled complete.
- t_switch: none. 14 earned-leaf taker orders were dropped, all 14 filled.

**Records:** `look_3_recs.json`, built exactly as look_2_recs.json. Look 2's 301 rows all re-derive (0 missing, 0 mismatches).
Run: `PYTHONPATH=src python3 look_1_run.py look_3_recs.json look_3_result.json`.

## Result: CONTINUE. No cell is SUPPORTED, none is NOT SUPPORTED.
- **Named lead** (2-6 h, all arms pooled, n_target 310): 98 fills / 27 games, t = 0.3161, alpha spent 0.00049. Net **+0.104** per contract,
  interval [-0.243, +0.287]. Continue.
- **All fills pooled:** 323 settled fills / 96 games, t = 0.094, net +0.067, interval [-0.090, +0.200].

## Per cell (judged: >= 10 fills and >= 5 games)
| Arm | Family | Hours | Fills | Games | t | Net / contract | Lower bound | Result |
|---|---|---|---|---|---|---|---|---|
| FADE | KXNBASPREAD | 0-2h | 29 | 18 | 0.0234 | +0.022 | -0.187 | continue |
| FADE | KXNBATOTAL | 0-2h | 11 | 6 | 0.0089 | +0.006 | -0.335 | continue |
| MODEL_FADE | KXNBASPREAD | 0-2h | 21 | 6 | 0.017 | -0.189 | -0.552 | continue |
| MODEL_FADE | KXNBATOTAL | 0-2h | 19 | 9 | 0.0153 | +0.140 | -0.411 | continue |
| MOMENTUM | KXNBASPREAD | 0-2h | 21 | 10 | 0.017 | -0.094 | -0.455 | continue |
| MOMENTUM | KXNBASPREAD | 2-6h | 54 | 14 | 0.0436 | +0.101 | -0.317 | continue |
| MOMENTUM | KXNBASPREAD | 6-24h | 38 | 7 | 0.0307 | +0.290 | -0.069 | continue |
| MOMENTUM | KXNBATOTAL | 0-2h | 24 | 7 | 0.0194 | +0.039 | -0.130 | continue |
| MOMENTUM | KXNBATOTAL | 2-6h | 24 | 6 | 0.0194 | +0.275 | -0.474 | continue |
| RIDE | KXNHLGAME | 6-24h | 15 | 14 | 0.0121 | -0.132 | -0.526 | continue |

20 further cells are below n and not judged. Full list: `look_3_result.json`.

## The stall, in the sample
- Look 2 (12-08) had 301 fills; Look 3 has 325. That is **24 new fills in 9 days (~2.7 a day)**, against ~23 a day before 12-02.
- New fills by day: 12-08 1, 12-10 3, 12-11 3, 12-12 3, 12-13 4, 12-14 2, 12-15 6, 12-17 2.
- The named lead moved from 97 to 98 fills; its n_target is 310.
- Cause (GG-2073): arm orders were priced off the PRODUCTION book and crossed resting demo liquidity, which then emptied.
- DEMO_BOOK_PRICING (#788) is built and OFF. Flipping it is the operator's ruling, which was waiting on this look.
- At the current rate no cell reaches a judgeable t this season. This is an EXECUTION (E1) problem, not a test result.

## Routing
No interval lies wholly below zero, so no hypothesis is closed and nothing is routed away. Every cell stays COLLECTING. Look 4 follows SCHEDULE.md.
