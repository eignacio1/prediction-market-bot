# W168.4 - status: PARTIAL (NFL scored; NBA not started). Challenger only, default unchanged.

## NFL: measured-share redistribution (`fit_shares.py`, `fit_shares.json`)
Fit: 2019-2025 + 2026 weeks 1-9 (scored games start week 10). 2025 holdout MSE, targets: no transfer 4.373, fitted 4.290,
all-to-same-position 5.528; carries: 6.893, 6.166, 7.327. 29 games, tight quotes, n=3,227 (`measure_w168_4.py`, `w168_4_nfl.json`).

| arm | log loss | minus base, 95% game-clustered |
|---|---|---|
| base (no availability) | 0.4543 | |
| w167_3 (pro rata) | 0.4605 | +0.0062 [-0.0070, +0.0181] |
| w168_4 (measured shares) | 0.4463 | -0.0079 [-0.0247, +0.0033] |
| market mid | 0.4171 | -0.0372 [-0.0601, -0.0182] |

- Listed-out players settle at a fair price (scalar), not No: unpriced and excluded. 167.3's P=0 was wrong.
- Backup-QB passing rule still overshoots (n=9 markets, 3 games); unchanged.

## Not verified / not done
- NBA `nba_engine/availability.py`: not written, nothing scored. Lineup files cover Nov 10-24 only (Dec 8/15 are MISSED markers).
- No new tests for w168_4; prepush_check not run; not pushed, no PR.
- No snap data used; "absence" in the fit is a missing stat row, so an active player with zero stats counts as absent.
