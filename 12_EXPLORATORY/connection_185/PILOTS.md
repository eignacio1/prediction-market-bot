# Window checks and pilots for Wave 185 (2026-12-28, SW-12)

**184.3 rebuilt from nothing** (`replay_check.py`, written without reading `resting.py`'s output, run on the Mac's raw one-minute prices). NO bid one cent inside the spread at 240 minutes, pulled at 30, filled only when a trade prints through; worth per order sent; errors by game.

| Stat | Orders | Games | Filled | Worth | Error | Regular season only |
|---|---|---|---|---|---|---|
| points | 3,885 | 977 | 74% | +2.00c | 0.68 | +2.01c (0.71), 887 games |
| threes | 2,099 | 819 | 63% | +2.54c | 0.87 | +2.26c (0.91), 731 games |
| assists | 2,434 | 903 | 49% | +1.10c | 0.68 | +1.00c (0.70) |
| rebounds | 3,092 | 933 | 52% | +0.72c | 0.63 | +0.52c (0.65) |

Same as the terminal's on every stat. By month, points and threes: Nov -1.37 (47 games), Dec +2.43, Jan +4.39, Feb +2.54, Mar +0.73, Apr +1.74, May +5.15. By spread: 2c +1.77, 3 to 5c +3.08, 6 to 11c +2.15, 12c and over +0.59 (error 0.99). Players who then sat out are in it and do not carry it (one-hour version: +0.03c points, -0.42c threes on 250 orders).

**A night** (same script; points and threes, $1 contracts, 183 nights): 32.7 orders, 22.9 filled, average +$0.72, worst five -6.0, -4.8, -4.5, -4.0, -3.9, best five +7.6 to +9.4, 39% lose. Spread of a night 2.48 against 2.23 if the bets were unrelated. By night the worth is +2.19c, error 0.55.

**Our price** (`v2`, chance of the over, minus the market's middle). Points and threes unders: ours 8+ points below +2.61c, 3 to 8 below +2.47, within 3 +1.96, 3 to 8 above +3.04, 8+ above +0.79 (1.29). Rebounds: below the middle +2.16c (0.82, 1,676 orders), above it -1.00c (0.96, 1,416). Assists: +1.20 and +0.98, no difference. Leaving out points and threes 8+ above, and taking rebounds only below: 6,836 orders at +2.35c, against 5,984 at +2.19c for the simple rule. **Same season that found the arm; several cuts looked at; not held out.**

**Nights a new test needs:** error 0.55c on 183 nights. To see 2.19c at 80% power, one-sided 10%: about 50 nights. To see half of it: about 200.

## At the minute the server can act (added after the audit)
The hourly props run is at :39, so its last look at 4 hours or more is 243 to 291 minutes out. Same rule, order declared then, pulled at 30 minutes:

| | Orders | Filled | Worth | Error | First / second half |
|---|---|---|---|---|---|
| points | 3,540 | 74% | +1.94c | 0.72 | +3.62 / +0.66 |
| threes | 1,863 | 63% | +1.77c | 0.90 | +1.89 / +1.64 |
| both | 5,403 | 70% | **+1.88c** | 0.60 | +2.93 / +1.00 |
| both, regular season | 4,775 | 68% | +1.91c | 0.62 | +2.87 / +1.44 |
| assists | 2,108 | 52% | +1.29c | 0.76 | +0.69 / +1.82 |
| rebounds | 2,666 | 52% | +1.17c | 0.68 | +0.63 / +1.66 |

**Our price on rebounds mostly fades:** under the middle +1.82c (0.94), over it +0.41c (0.98). At exactly 240 it was +2.16 against -1.00. Not clear; told to Earl as such.
**Nights a new test needs, from these:** about 80 for the full size, about 310 for half of it.
