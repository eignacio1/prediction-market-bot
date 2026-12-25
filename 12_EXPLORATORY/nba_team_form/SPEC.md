# W178.1 — an NBA team rating that moves with the season (SPEC)

## Expert sheet

1. **Discipline:** in-season team rating (state-space / dynamic paired comparison, Glickman–Stern line). Expert: the ratings lead who re-rates 30 teams each morning.
2. **Terms:** *residual* = points scored minus what the engine expected; *state* = a team's offence and defence miss, in points; *drift* = how fast a state may move; *gain* = share of one surprise believed.
3. **Method:** scalar Kalman filter per team-side on engine residuals. **Rejected:** a flat moving average (`l25`, `asof_ew`) as the judged version: it carries no uncertainty, so a trade cannot widen it (both are run as comparators).
4. **Evidence standard:** the wave pass rule, one declared version, leave-one-season-out, date-clustered bootstrap (4,000 draws, seed 20261224).
5. **Reference class:** in-season ratings against a strong baseline gain little; the dynamic-model papers find closing spreads hard to beat (links in RESULT). Expect a drop near the pilot's 1.4 squared points, not a multiple of it.
6. **Failure modes here:** chasing hot three-point nights; slow to believe a trade; settings over-fitted on two seasons; counting injuries twice (the residual is already net of them).
7. **Have:** engine expectation and result for every game 2022-23 to 2025-26, player box. **Lack:** free-throw attempts in live inputs, prior-season three-point attempts, trade dates live. **Proxy:** shooter's rate from this season only; a trade = a player seen playing for another team.

## Declared update rule (written before any code)

- Engine points per side: home = (eng_total + eng_margin)/2, away = (eng_total − eng_margin)/2.
- State per team per season: `a` offence miss, `b` defence miss (positive = better). Home points − engine = `a_home − b_away` + noise; away = `a_away − b_home` + noise.
- Each season starts every state at 0 with variance `P0`. Before each of a team's games both its variances grow by `q`.
- One side-observation updates the two states in it: `S = P_a + P_b + R`; `a += P_a/S·v`, `b −= P_b/S·v`; `P −= P²/S`. Cross-covariance and the correlation between the two sides are ignored.
- `R` is the residual variance of the training seasons (not tuned).
- All games on one date are predicted before any of them updates.
- Shift to add: margin = β_m·[(a_h + b_h) − (a_a + b_a)]; total = β_t·[(a_h − b_h) + (a_a − b_a)]. β_m and β_t are fitted on the training seasons, no intercept.

## The ideas, in order

- **(a) Deadline drift:** after the trade deadline `q` is multiplied by `m`. Deadlines: 2023-02-09, 2024-02-08, 2025-02-06, 2026-02-05, 2027-02-11.
- **(b) Three-point luck:** luck points = 3 × Σ(made − attempts × shooter rate); rate = (made before + 200 × league)/(attempts before + 200), this season's earlier dates only. The surprise used = residual − (1 − w)·luck.
- **(c) Trade jump:** a player seen playing for another team has moved. Minutes = their average over the old team's last 20 games. When departed or arrived minutes (the larger) since the last jump reach 15% of 240, both variances get `J²` added once.

## The one judged version: F-all

The filter with (a), (b) and (c), its five settings picked by least squared margin error on the training seasons only, from this grid (the "off" values are inside it):

| setting | values |
|---|---|
| √P0 (points) | 1.0, 1.5, 2.5, 4.0 |
| √q (points per game) | 0, 0.15, 0.3, 0.6 |
| m | 1, 2, 4 |
| w | 0, 0.33, 0.67, 1 |
| J (points) | 0, 1, 2, 4 |

For a season in 2022-23 to 2024-25 the training seasons are the other two; for 2025-26 they are all three.

**Also run and listed, never judged:** `l25`; `asof_ew` of the residual (halflife picked on training seasons); the filter alone; the filter + (a), + (b), + (c) each. The pilot already compared about eight versions on these seasons.

**Ships:** F-all if it passes the wave rule **and** its pooled change is below `l25`'s −1.37. Otherwise `l25` ships. No setting, grid value or idea is added after the first score.

**Days to believe a 5-point change:** games, then days, until the margin shift reaches 2.5 after a true 5-point step (2.5 offence, 2.5 defence) with no noise, at the fitted settings.

Status: DRAFT challenger. Kelly 0, no order, no switch, nothing installed.
