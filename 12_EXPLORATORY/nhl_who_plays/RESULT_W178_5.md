# W178.5 RESULT: who is out, for the hockey engine

**Last reviewed:** 2026-12-24. DEPTH D4 (NHL availability). Challenger only. Switch `PM_NHL_WHO_PLAYS` ships OFF. Kelly 0.

## Verdict: FAIL on the pre-registered rule (SPEC.md)
2022-23 to 2025-26, 5,248 regular-season games, each season judged with a weight fitted on the other three.

| check | result | needed |
|---|---|---|
| winner log loss change | -0.00092, 95% [-0.00212, +0.00022] | interval below zero: **no** |
| seasons below zero | 4 of 4 | 3 of 4: yes |
| total log loss change | -0.00178, 95% [-0.00322, -0.00034] | below zero: yes |
| 2025-26 apart | winner -0.00122 [-0.00392, +0.00151]; total -0.00195 [-0.00457, +0.00065] | reported |

H-DEPTH-NHL-WHO-1: hypothesis closed for the winner rule, parked for R&D.

**What the data could have shown.** The smallest winner gain these games can show (80% power) is 0.00165; the measured gain is 0.00092. In probability terms the SPEC said four seasons need a 3.9 point rms move, and the model moves the win
probability 2.1 points rms. So a fail here means "too small to prove on the winner", not "nothing there". The total improved with an interval below zero, but the rule needed both.

**Second reading (does not change the rule).** Goals likelihood: weight b = 1.80, 95% 1.16 to 2.44, so absences do move scoring. b = 1 would mean a missing goal of value costs one goal. The SPEC expected about 3 standard errors at b = 1; it came out 5.5 at b = 1.8.
The first standard error I computed (0.059) was wrong (a second difference over a capped likelihood); it was replaced with the Fisher information (0.327). No judged number depends on it.

## A second reason to leave it off: the expert's rejection condition is met
The goalie moves opponent goals by 0.096 sd, 0.19 at the 95th percentile, about 0.41 at the most. With b = 1.8, 42 of 1,069 skaters in the 2026 vintage exceed the goalie's 95th percentile, 19 exceed the 99th, and 5 reach the 0.35 cap.
The best skaters would count for more than a good goalie. Possible cause (not tested): the ridge shrinks the values too hard and b scales them back up, or the absence carries other things with it.

## Skater value, 2026-27 vintage (2024-25 and 2025-26 only), goals per game above replacement
Top 20: MacKinnon .245, Werenski (D) .233, Draisaitl .223, Fox (D) .208, Hagel .201, Robertson .193, Kucherov .191, Q. Hughes (D) .191, Marner .187, Seider (D) .181, McDavid .173, Spence (D) .172, Dahlin (D) .169, Panarin .165,
Thomas .162, J. Hughes .158, Kaprizov .156, Schaefer (D) .154, Hutson (D) .151, Bouchard (D) .141. Ten best defencemen: Werenski, Fox, Q. Hughes, Seider, Spence, Dahlin, Schaefer, Hutson, Bouchard, Severson (.118).
Mostly passes the fan test. McDavid reads low; Spence and Severson are surprises. Penalty kill is not valued.

## Does hockey fall away after the deadline? No (MONTHS.md)
Winner log loss before Mar 8: 0.6716 (0.0195 better than a flat home rate). After: 0.6625 (0.0254 better). Total bias (actual minus predicted goals) +0.03 before, +0.12 after.
**Found on the way:** the engine's winner gain over a flat rate falls every season: 0.0326, 0.0235, 0.0185, 0.0088 (2022-23 to 2025-26). Cause not looked at.

## Form (`l25`, copied from the NBA pilot, reported only)
Margin miss per unit of l25: +0.48 [+0.30, +0.67] goals, correlation 0.073. The interval excludes zero. Nothing was fitted or wired; a lead for its own pre-registration.

## What was built
- `nhl_engine/who_plays_nhl.py`: reads the `nhl:injuries` contract, matches club and player names, counts every row it could not use, returns a goals shift per side. Missing input gives zeros and a reason, never an error.
- `nhl_engine/board_draws_v1.py`: takes `who_out`; only with the switch on does it move the goal rates, and the row stamp records who was out. Switch off is identical to today.
- Sample file test (real store, 2026-27, COL at home to VGK): 4 rows read for the two clubs, 1 not out, 1 unmatched team, 1 unmatched player; shift home -0.35 (capped), away -0.28; out: MacKinnon, Eichel.
- Yardstick `yardstick.csv.gz` (reproduces the frozen artifact's coefficients exactly, M10), `skater_value.py`, `values.csv.gz`, `run.py`.

## Box hook (not written: `box_sources.py` is W178.4's)
In `NhlBoxSource.nhl`, import `for_game` from `nhl_engine.who_plays_nhl` and add to the returned dict `"who_out": for_game(rows.root, int(m["season"]), home, away, date, as_of)`. `produce_nhl` already forwards extra keys to `emit_game_draws`.
It returns None while the switch is off.

## Muse's hockey jobs
- **Lines and power play (Dec 26, 27, 28): can stop.** Nothing in `src/` or `scripts/` reads them, and this study does not need them.
- **Injuries (Dec 26, 27, 28): can stop for the board.** Their only reader is this module, which stays off. Three days (about 30 games) cannot test anything. Keep them only if the operator wants to collect forward reports for a whole season.
- **Goalies: keep.** The engine uses them.

## Not verified
- No past injury report exists. "Out" in the test means missed the previous game and this one; a live report also names players who played the previous game, so the live effect is not the tested one.
- A long-absent player left off Muse's list reads as back, which shifts the side upward.
- Muse's team-name spelling and status words are unknown until real files arrive (unknown ones are counted, not guessed).
- Live minutes use each skater's last 10 games of total ice time times the vintage's 5v5 and power-play shares, a small departure from the SPEC.
- The box hook is not wired, the switch has never run on the box, and the box's two-season store was not checked for this.

LIBRARY: M2 availability - price an absence net of what the team ratings already hold, and set the winner test beside a goals-likelihood reading; in low-scoring sports the winner alone cannot see a skater-sized effect.
