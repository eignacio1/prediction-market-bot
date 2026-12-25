# W178.2: what a team is playing for. Result (2026-12-24)

**Pass rule: FAIL, by a hair.** Margin, 1,429 games after a team's 50th, seasons 2022-23 to 2024-25, each judged with weights from the
other seasons: squared error changed by **-2.23, 95% interval -4.67 to +0.007** (date-clustered bootstrap, 4,000 draws, seed 20261224).
Below zero in two of three seasons. The interval touches zero, so the engine gets no shift from this. The honest reading is **too small to
see on this many games**, not "nothing there". Hypothesis closed (H-STAKES-NBA-1, parked for R&D).

| Season | Change in squared error | Games where a state applied | Average miss before → after |
|---|---|---|---|
| 2022-23 | **+2.47** (worse) | 308 | 10.29 → 10.44 |
| 2023-24 | -5.29 | 290 | 11.08 → 10.82 |
| 2024-25 | -3.84 | 241 | 11.60 → 11.41 |
| 2025-26 (seen before) | | 266 | 12.36 → 12.21 |

2025-26 next to Kalshi (472 late games with a price): engine error 15.14, shifted 14.96, Kalshi 13.94 (root mean square, points).

**Totals got worse:** +5.75, interval +0.05 to +11.79. Do not give the total shift any weight.

## Is it still growing?

The engine's miss, seen from the team in the state (points of margin, standard error in brackets). Negative: the team did worse than the
engine said.

| State | 2022-23 | 2023-24 | 2024-25 | 2025-26 (seen before) |
|---|---|---|---|---|
| Shut down | +0.27 (1.7) | -3.05 (1.2) | **-6.35 (1.5)** | **-5.77 (1.2)** |
| Safe (30 games or so a season) | -8.22 | -8.90 | -1.69 | +3.25 |
| Desperate | +0.02 | +3.84 | +2.71 | +3.35 |

Shutting down went from nothing in 2022-23 to about six points in the last two seasons: it grew to 2025 and held. That is the signal
behind the Kalshi gap on Sacramento, Washington, Memphis and Milwaukee. Safe is not stable. Desperate teams beat the engine a little.

**Seen in play, not proven in the score:** when a team is first called shut down, its best five fall from about 45% of the minutes to
about 30%, and rookies go from 14% to 22% of the minutes (35 entries).

## What is built

- `nba_engine/season_stakes.py`: the four states, known the morning of the game, and `shift(...)`. **`APPLY` is False**: the live call
  names the states in `why` and adds zero points. Nothing calls it.
- `shift.csv.gz`: the declared version's shift for every game, for 178.4's joint fit. It is non-zero although this piece failed on its
  own; the window's fit may give it zero weight.
- `build.py`, `fit.py`, `tonight.py`, `parity.py`, `entries.txt` (the step-3 list), `teams_today.txt` (30 teams).

**Tonight (morning of 24 December): all 30 teams are PLAYING.** Weakest records: Milwaukee 5-27, Sacramento 4-25, LA Clippers 6-23, New
Orleans 8-24, Utah 8-23. A record alone never flips a team.

**First flip this season: not before 12 February 2027** (deadline 11 February, and 50 games played). In each of the last four seasons the
first shut-down appeared 10 or 11 February.

## Definition and versions

SPEC.md was committed before any code, and the step-3 reading before any score. One declared version was judged. One other denominator was
printed (either team past 50 games, n 1,466: -2.17, interval -4.46 to +0.09; same verdict). The pilot had already compared about eight
versions on these seasons, so these seasons are not fresh. The count here (1,429) differs from the pilot's 1,380 because games played is
counted differently.

## Limits, and what was not verified

- **The rule changed.** The 2027 draft uses the new "3-2-1" lottery, which removes the reward for finishing bottom three. The 2023-26
  effect may overstate 2026-27.
- No free dated source for two-way status; draft-pick protections are not in the definition.
- Dallas resting players in April 2023 is not caught. Many shut-downs are injuries the engine already counts.
- The live call matches the offline states on all 2,426 games of 2024-25 and 2025-26, fed from the event store, not from real 2026-27 box
  rows. ESPN box reads can go stale (GG-2033); then the call returns zero and says why.
- Memory: the call adds about 2 MB over its inputs; no pandas, no numpy.
- The `residuals` input (178.4) does not exist yet.
