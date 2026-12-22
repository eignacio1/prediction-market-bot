# W168.4 - status: both parts scored. Challenger only, default unchanged, `prop_shapes.py` untouched.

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

## NBA: playing-probability input (`nba_engine/availability.py`, `nba_score.py`, `w168_4_nba.json`)
Rule: last lineup snapshot before tip-1h. Out or "ruled out" 0; starter on a Confirmed side 1; Expected starter and day-to-day = rate
measured from snapshots on earlier dates only, shrunk (k=20) to a prior (0.900 starter, 0.917 day-to-day). Observed over the window:
projected 0.994 (n=836), day-to-day 0.598 (n=97). Vacated volume (times the fraction of the last 10 games the absent player appeared in)
goes to teammates by own share times lambda: minutes 0.113, points 0.216, rebounds 0.199, assists 0.257, threes 0.181 (2024-26 regular
seasons, 28,673 player-games; MSE gain over no transfer is small: 0.3-1.2%). Engine: v4 means without PAM, joint "base".

93 games (of 107 with lineups; 10 had no snapshot before tip-1h), Nov 10-24, tight quotes. Log loss; intervals are 95% game-clustered.
`level` is a control: "without" lifted by one log-odds constant per stat to the same mean as "with", with no information on who is out.

| stat | n | without | with | level | mid | with - without | with - level |
|---|---|---|---|---|---|---|---|
| all | 16,863 | 0.5227 | 0.5155 | 0.5171 | 0.4798 | -0.0072 [-0.0100, -0.0045] | -0.0016 [-0.0035, +0.0003] |
| points | 4,214 | 0.5680 | 0.5537 | 0.5550 | 0.5066 | -0.0143 [-0.0207, -0.0081] | -0.0013 [-0.0058, +0.0030] |
| rebounds | 4,629 | 0.5046 | 0.5007 | 0.5027 | 0.4724 | -0.0039 [-0.0058, -0.0021] | -0.0020 [-0.0036, -0.0005] |
| assists | 3,394 | 0.4903 | 0.4858 | 0.4870 | 0.4588 | -0.0045 [-0.0066, -0.0024] | -0.0012 [-0.0029, +0.0005] |
| threes | 4,626 | 0.5232 | 0.5172 | 0.5189 | 0.4783 | -0.0060 [-0.0102, -0.0020] | -0.0017 [-0.0050, +0.0019] |
| moved >1c | 7,606 | 0.5807 | 0.5669 | 0.5730 | 0.5275 | -0.0138 [-0.0193, -0.0082] | -0.0061 [-0.0099, -0.0021] |

- **Read:** about three quarters of the pooled gain is level, not availability. The base engine prices yes at 0.359 against 0.417
  observed (mid 0.412), so any added volume helps. Who is out adds 0.0016 pooled (spans 0), 0.0061 on the markets it moves (clears 0).
- Both arms stay well behind the mid (with - mid +0.0357 [+0.0288, +0.0431]). The base engine's low level is a separate defect.
- Markets on a listed-out player that settled yes/no (he played) stay in the score: 18.

## Not verified
- NBA coverage is Nov 10-24 only (Dec 8 and 15 lineup files are MISSED markers). Rosters come from 2027 box games only; no PAM.
- NBA lambdas are fit on box games where "absent" is inferred from the last 10 games, not from a pre-game report.
- NFL used no snap data; "absence" is a missing stat row, so an active player with zero stats counts as absent.
- Neither input is wired to a live forecaster; no fills, no net-after-costs per arm.
