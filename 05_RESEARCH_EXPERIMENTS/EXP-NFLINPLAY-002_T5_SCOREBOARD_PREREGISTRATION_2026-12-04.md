# EXP-NFLINPLAY-002 — NFL last-quarter (T5) price from a scoreboard-only state, pre-registration

**Last reviewed:** 2026-12-04 (W142.6). Committed BEFORE the first row: no T5 row can be written until the window sets `PM_NFL_INPLAY_SOURCE=apisports`
AND `PM_NFL_INPLAY_TIMER` (below), and neither is set by this commit. Shadow only: no order, no stake, no fill, kelly 0, no kelly import.

## Why a second experiment, not a source swap under EXP-NFLINPLAY-001
ESPN's site API has 403'd the box since 2026-12-04 01:15Z (GG-2037); the operator ruled no routing around it (12-03) and chose API-Sports
(free plan, 100 calls / day, own counter for football). The state that source gives is **score, quarter, a minute-resolution timer**.
It has no down, distance, yard line or possession (read 12-04 from the box: `/games` and `/games/events` carry none; events are scoring
plays only). EXP-NFLINPLAY-001's pricer used the current drive's expected points. This is therefore a **different model** and is judged
on its own rows; it borrows nothing from 001's verdict.

## What is tested
`quant/inplay_nfl.py` exactly as frozen in 001, called with `possession=""`, `yards_to_endzone=None`, `down=0`: drive term = 0.
Mean = score margin + M·tau/60; variance = s2·tau, with **s2 inherited unchanged** (`S2_MARGIN_PM` 3.2717, `S2_TOTAL_PM` 3.2161, fitted
in 001 WITH the drive term). Pre-game line: nflverse `spread_line` (home favoured > 0, so M = spread_line) and `total_line`, read from the
nflverse schedule and cached at first sight before kickoff, stamped with our own clock (`line_pre_kickoff`). Team total: the 001 extension,
still unvalidated (`mode = team_total_ext_unvalidated_no_drive`).
**Known misspecification, declared now:** s2 was fitted conditional on the drive term, so with the term off the stated variance is too small
in states where the offense is in scoring range, and the mean ignores who has the ball. Both push the price toward overconfidence near the
end of a game. A challenger (a refit s2 without the drive term, or an NFL possession feed) is a separate pre-registration.

## Population
Forward only: NFL regulation Q4 states logged by `scripts/run_nfl_inplay_shadow.py` on the API-Sports path, from the first Sunday the window flips it.
Each priceable open Kalshi market of the game (KXNFLGAME, KXNFLSPREAD, KXNFLTOTAL, KXNFLTEAMTOTAL) gets one row per poll. Excluded and counted:
overtime, a game with no pre-kickoff line, a poll whose Q4 timer does not parse, a one-sided book. Games first seen after kickoff are logged with
`line_pre_kickoff=false` and are not judged.

## Cadence (measured, not assumed)
One `GET /games?live=all` per poll returns every live game. Polls are due at one per 6 minutes from kickoff+2h10 to kickoff+3h25 (or while
any game is last seen in Q4 / OT), one per 30 minutes from kickoff to kickoff+4h15 otherwise, hard stop 90 calls / UTC day, soft stop 80.
Simulated 13-game Sunday (7 at 13:00 ET, 2 at 16:05, 3 at 16:25, 1 at 20:20): 56 calls (42 late-game, 14 coarse); a game starting every 45
minutes: 72. Rows exist ONLY at poll times, so a row's state is seconds old when quoted; the lag of API-Sports itself behind the real game is
unmeasured and is read from `apisports_capture.jsonl` (the poll at which a score change first appears, against the Kalshi quote jump).
T4 (Q1-Q3, every minute matters) is NOT served by this cadence and writes no price.

## The clock, and why a flag
`status.timer` was null on the one finished game read; its unit during play (minutes elapsed or remaining in the quarter, whole minutes
or M:SS) has not been seen. **No price is made until `PM_NFL_INPLAY_TIMER` is set to `remaining` or `elapsed`**, a decision made by the
window after reading the first live captures (the timer must move monotonically within a quarter, and Q4 must end at its lowest or
highest value). The declared value is written into every row (`timer_semantics`). If the capture contradicts the declared value after
rows exist, those rows are void and the look says so. Clock resolution is one minute: a state can be up to 60 s off the true clock.

## Measures (per family, per leaf where a leaf exists; values only in the look)
Rows and games scored; Brier vs outcome; Brier of the Kalshi mid on the same rows; gross / half-spread cost / net side by side (cost = half
the bid-ask spread each way); game-clustered bootstrap 95% CI (resample games, 2000 draws, seed 20261204). Outcomes come from the Kalshi
`result` (W140.1), not from the scoreboard source. Judged at >= 40 games and >= 300 priceable rows per cell (the 001 addendum's rule). No
score is read below that n.

## Modal outcome (stated before looking)
The model has the score and the clock and the market has both plus possession, so it is NOT expected to beat the Kalshi mid net of cost,
least of all in the last 5 minutes where possession decides. The likely reading is a routing result: ride the market / no bet in most Q4
leaves, with any positive leaf found only in the early part of Q4 and in totals. That is a result for the tree, not a stop.

## Closing rule
A losing look closes only this hypothesis: "hypothesis closed (EXP-NFLINPLAY-002, parked for R&D)". No cell, market or arm closes. The T5
cells flip from NOT_IMPLEMENTED to SHADOW in `market_type_registry.py` in the same change in which the window sets the two flags on the box (a registry cell says SHADOW only when rows can be written).
