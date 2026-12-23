# W171.4 — thin-book fair value from the liquid rungs (thesis T3). SPEC, committed before any score

EXPLORATORY look-back. Not a pre-registration, not a verdict, no capital, kelly 0. One look at the judge set.

## Data and split
- `../market_calibration/rows.parquet` (sha256 a549899f...), nothing else. Sealed spread rows are already absent from it.
- **Train:** start_ts before 2026-12-01. **Judge:** 2026-12-01 on. MLB has no judge games: counted, not tested.
- **Thin:** spread >= 0.05 (no upper cap). **Liquid:** spread <= 0.02. All four horizons; 2h+30m and spread <= 0.10 are side rows.

## Fair value (only OTHER liquid markets, same game, same horizon; x = N - 0.5; S clipped to [0.005, 0.995])
- **ladder:** same series and same player / team / game total. If liquid rungs sit on both sides of x: straight line in probit(S) between the
  nearest two. Otherwise `ladder.fit_normal` (>= 3 liquid rungs with mid in [0.03, 0.97]), clamped to not cross the nearest liquid rung.
  Otherwise unfilled, counted. 2D, 3D and GAME have no ladder.
- **tt_cross** (team totals): normal fits (>= 3 liquid rungs) to the game total and to the margin from the spread rungs; team score =
  (total +/- margin)/2 with total and margin taken as uncorrelated.
- **pra_parts** (NBA points+rebounds+assists): normal fits (>= 2 liquid rungs each) to the player's points, rebounds and assists ladders;
  sum is normal with one common pairwise correlation rho, chosen on TRAIN by least squares against liquid PRA mids.

## Cells, measures, bar
- Cell = series x method. Tested if >= 15 train games and >= 15 judge games with filled thin rows. All tested cells form ONE BH family, q 0.10.
- **Blend:** p = mid + w (fair - mid), w from `blend.fit_w` on train thin rows of the cell. Judge: mean log-loss gain per row over the mid,
  90% game bootstrap interval, one-sided p = share of resamples <= 0.
- **Control:** the same on liquid rows (each held out from its own neighbours). Expected about zero.
- **Money (judge, raw fair, not the blend):** side = sign(fair - mid); trade when |fair - mid| > spread/2 + taker fee at the touch price.
  One trade per ticker, the earliest horizon that qualifies. Net per contract = payoff - touch - fee (`money.fee`, 100 contracts).
  Second number, same trades: payoff - mid - maker fee (needs a resting fill that nothing here proves).
- **Fresh:** every number also with the thin row and every neighbour used at stale_s < 300.
- **Bar:** a cell survives only if (1) the gain's 90% interval is above zero AND it passes BH, and (2) net at the touch is above zero with its 90%
  game interval above zero. Else: "hypothesis closed (T3 on this family, parked for R&D)".
- **Hand read:** 20 trades each from the best and worst cell by touch net (tested cells with trades), sampled with seed 171.
