# Pilots behind Wave 187 (window, 2026-12-30)

Public nflverse data only, regular season 2013 to 2026-12-28, 2,974 games. The "own rating" here is a plain walk-forward rating from margins, simpler than ours. A regular
starter played 60% or more of his side's snaps in at least 3 of his last 4 games. Quarterbacks are left out (186.1 has them).

| Count of starters out | Points per extra one, against our plain rating | Against the closing line | Known before kickoff |
|---|---|---|---|
| Listed Out or Doubtful for this game (`nfl_listed_out.py`) | **+0.67** (error 0.19) | +0.22 (0.18) | yes |
| Really sat (`nfl_starters_out.py`) | +0.66 (0.11) | +0.27 (0.11) | no, a ceiling |
| Missed the last game | +0.29 (0.14) | +0.20 (0.14) | yes |

- Size fitted on 2013-19 (+0.66), scored on 1,519 games of 2020-26: miss 12.988 to 12.955 (close 12.489); squared -0.86, 90% by week [-1.95, +0.18]. Close, not clear.
- 0.74 starters a side are listed; 1.88 really sit. The rest are mostly on injured reserve, which the injury report does not show: that is where the block can do better.
- By group (really sat): line +0.69, receivers and backs +0.88, front +0.62, secondary +0.50, errors 0.23 to 0.28. They cannot be told apart, so one size, not four.
- Versions run: these three counts, and "first game missed" on top (+0.44, error 0.22). Nothing else.

Hockey: a goalie who played the last game starts the next one 45.7% of the time (`nhl_whole_186/CHANCE.md`). Second hockey price on the server, dry: 328 of 328 markets, peak 208.8 MB
(box result `20261230T094903Z_bundle_nhl_dry`). Second NBA price: 296.8 MB of 300 on six games (`20261230T043242Z_bundle_nba_dry`).

NBA mix (`nba_mix.py`): should our own number pick a prop's side? 2025-26 quotes 60 minutes before tip, spread 5c or less, 180.1's player price (no trim on it), weight fitted on
the first half by date and scored on the second. Squared miss x1000, 90% by game:

```
4860 quotes to fit, 4999 to score, 262 games
all: weight +0.074; ours 240.4, Kalshi 233.2, mix minus Kalshi -0.002 90% [-0.163, +0.158] x1000, n 4999
assists: weight -0.160; ours 246.6, Kalshi 235.2, mix minus Kalshi +0.000 90% [+0.000, +0.000] x1000, n 998
points: weight +0.085; ours 232.2, Kalshi 221.6, mix minus Kalshi +0.115 90% [-0.180, +0.396] x1000, n 1797
rebounds: weight +0.198; ours 248.2, Kalshi 245.4, mix minus Kalshi -0.496 90% [-1.195, +0.216] x1000, n 1320
threes: weight +0.287; ours 238.1, Kalshi 236.4, mix minus Kalshi -0.432 90% [-1.483, +0.590] x1000, n 884
```
No mix is clearly better than Kalshi alone; rebounds and threes lean that way and are not clear. So an NBA prop's side stays with the market's ladder. These quotes had been read before for
distance and for 182.1's tree, never for this mix. Not tested: the price with 184.4's shot volume in it (it stands 6.85c from Kalshi against about 10c here), on these same quotes.
