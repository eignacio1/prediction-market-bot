# W176.3 — who is on the floor (SPEC, committed before any code, pull or score, 2026-12-23)

**Measure:** DEPTH D5(b). **Zone:** EXPLORATORY look-back, challenger only: no order, no switch, no arm changed.

## Expert sheet
- Discipline: lineup value (ridge-regularised adjusted plus-minus, RAPM) and event-study market microstructure.
- Terms: ppp = points per possession; floor value = predicted home minus away points per 100 for these ten; gap = value now minus the value the price lived with (time-weighted, previous 6 game minutes).
- Chosen: possession-level ridge, separate offence and defence effect per player, shrunk to zero around the role terms (creator, shooter, rim protector counts). Rejected: raw five-man plus-minus (~25-30 possessions per lineup; noise).
- Evidence: held-out 2025-26 possessions, game-clustered 90%; a price claim needs a quote taken >= 60 s after the change.
- Reference class: published RAPM / L-RAPM (arXiv 2601.15000): lineup priors from players beat raw lineup ratings out of sample; no in-game betting evidence found.
- Failure modes: (1) look-ahead in ratings or roles; (2) benches follow the score, so "gap" is score in disguise; (3) stale or lagged change stamps, so the price had already moved.
- Data: have pbp/possessions/shots 2022-23..2025-26, Kalshi feed and minute candles; lack tracking and defender assignment; proxy for "defensive player" = ridge defence effect.

## Floor value
- Rows: possessions, seasons 2023..2026 (end year). Ratings for date D use games dated before D only. Older seasons weighted 0.5 per season back. Refit each game date.
- Model: points = intercept + home + sum(off effects of five) + sum(def effects of five) + role counts (offence five and defence five). Ridge penalty on player effects, chosen from {1000, 2000, 4000, 8000} on season 2025 only, then fixed. Intercept, home, role terms unpenalised.
- Roles, as of D, from the same store: creator = top quintile assists per 100, rim protector = top quintile blocks per 100, shooter = three share >= league median and 3P% (shrunk) >= league mean; 300 possessions minimum else none. PAM point-in-time family is used to name guards in the worked example.
- Test on season 2026, per possession: squared error against the baseline "off team season-to-date ppp + def team season-to-date allowed ppp - league". Paired difference, game-clustered 90%. Cuts: all; Q4; last 5 minutes within 5; floors with <= 6 season starters of ten (starter = started most of the team's earlier games); floors with >= 7.
- Five parts per entry: value, rank against earlier seasons, sample (possessions per player and for the five together), line moved (winner and spread: net gap; total: sum), stage (what the leaf test found).

## Worked example
Point guards (PAM creator family) by mid-range FG% in the last 2 minutes, defensive five on the floor, against a defence top-5 overall and bottom-10 on perimeter. Print attempts behind each. Then widen (last 5 close, fourth quarter, all game, four seasons) and report the first level where split-half correlation reaches 0.3 with >= 20 rankable players.

## Leaf T4-LINEUP (one primary)
- Games: 2025-26 games with a KXNBAGAME market, a random 350 by seed 20261223 (fewer if the 1,400-call cap binds). Split half fit, half judge by the same seed.
- Change: a `lineupchange` event (or, for the autumn-2026 shape, a `rotations` entry) with all ten names mapped to ids; unmapped = no row, counted.
- Gap: as above, pts per 100. Side = sign(gap) toward home if positive.
- Quotes: q0 = first 1-minute candle ending >= 60 s after the change; q1 = first candle ending >= 180 s after q0's end. Both wall clock. Mid = (bid+ask)/2; one-sided or spread > 10c = no row.
- Windows: non-overlapping within a game, taken in time order (next change must come after the last q1). Game clock running (periods 1-4 and OT).
- One number per game: mean of sign(gap) * (mid1 - mid0) over its windows. Primary = mean over judge games, 90% (game is the cluster).
- Fit (fit half only): the minimum |gap| for a window, from {0, 2, 4, 6} pts per 100; the largest fit-half mean signed move among values keeping >= 100 games. Frozen to fit.json before the judge half is scored.
- Placebo: for each real window, a random minute of the same game, same period, home margin within 4 points, no window of its own overlapping it; same sign. Primary pair = real minus placebo, per game.
- Before the look: print the detectable effect (80% power, one-sided 5%) from the judge-half window count and the fit-half per-game sd.
- Pass: the 90% lower bound is above 0 for BOTH the real move and real-minus-placebo. Then mean >= 2c (one round cost) = arm candidate, draft pre-registration; mean < 2c = feature for W176.2, no arm. Anything else: hypothesis closed (W176.3 T4-LINEUP, parked for R&D), leaf = no bet.
- Beside it, not primary: total rung (strike nearest the two teams' as-of expected total) signed by the off+def gap; last 6 game minutes only; taker net (buy the side at the ask of q0, sell at the bid of q1, both fees from quant.money); the mean without the best three games.

## Data and seals
- No result, score or box line of a game on or after 2026-11-01 is read. One 2026-27 feed payload is read for its SHAPE only (the `rotations` key), scores not printed.
- Kalshi: one call per 1.5 s, 429 waits 10 s doubling to 120; cap 1,400 calls, raw cached in the main checkout's exp_output/NBA_FLOOR (not in git).
