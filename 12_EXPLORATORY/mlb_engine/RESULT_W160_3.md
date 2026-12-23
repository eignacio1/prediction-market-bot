# W160.3 / 160.3-A: MLB engine, park factors, bullpen fatigue, 2026 regular-season backtest (REPORT ONLY)
**Last reviewed:** 2026-12-16. Script `w160_3/run_w160_3_backtest.py`; numbers `w160_3/RESULTS_W160_3.json`; Kalshi counts `w160_3/COUNTS_KALSHI_MLB.json`.
Held-out: all **2,429** 2026 regular-season games in the local Statcast store (2026-03-25 to 2026-09-27; every one had a full lineup and both starters), engine trained on PA before 2026-01-01,
1,000 draws per game, common random numbers across configs. Outcomes are Statcast only: no ledger, forward or Kalshi row is read, so no frozen test owns a row used.
Diagnostics, not a verdict (the verdict is net per arm, held out). Power beside every number: MDE = smallest |bias| (or log-loss difference) the 2,429 games see at 80% power, one-sided 0.05.

## 1. Calibration of the base engine (bias = mean p minus realised, game-clustered)
| Family | obs | mean p | realised | bias | MDE |
|---|---|---|---|---|---|
| game total (ge 5..12) | 19,432 | .476 | .544 | **-0.068** | 0.019 |
| first-five total | 9,716 | .504 | .567 | **-0.063** | 0.021 |
| team total (ge 2..7) | 29,148 | .467 | .510 | **-0.042** | 0.013 |
| moneyline (home) | 2,429 | .500 | .529 | -0.028 | 0.025 |
| run line | 14,574 | .366 | .376 | -0.010 | 0.007 |
| batter hits (ge 1, 2) | 87,444 | .440 | .411 | **+0.030** | 0.006 |
| batter total bases (ge 2) | 43,722 | .380 | .350 | **+0.030** | 0.007 |
| batter strikeouts (ge 1, 2) | 87,444 | .448 | .415 | **+0.033** | 0.005 |
| batter HR (ge 1) | 43,722 | .123 | .115 | +0.009 | 0.004 |
| starter strikeouts (ge 3..7) | 24,290 | .533 | .507 | +0.026 | 0.012 |

Read plainly: the engine under-prices run scoring (totals, team totals, first five) and over-prices batter counting props, each beyond what the sample can hide. Moneyline and run line are inside noise.
Possible causes, **none tested**: 2026 scoring above the 2024-25 training years (league rates frozen on training); no pinch hitters or early exits, which gives every slot full PA; no home-field term.
A router that reads p as calibrated is mis-fed here.
Home-win rate 52.9% against p .500 is a home-field term the engine does not have (stated limit since W126.3).

## 2. Park factors (new, W160.3)
2026 per-game factor ranges (min to max across parks): HR 0.785 to 1.272, 2B 0.813 to 1.243, 1B 0.896 to 1.152, K 0.894 to 1.150, 3B 0.44 to 2.19 (thin). Effect on held-out log-loss (park minus base, negative = better, 95% game-clustered CI):
game total -0.0002 [-0.0044, +0.0036]; team total +0.0007 [-0.0014, +0.0029]; moneyline +0.0002; first five -0.0015 [-0.0048, +0.0022]; batter hits +0.00002; starter K -0.0015 [-0.0033, +0.0005];
**batter HR +0.00076 [+0.00026, +0.00127] (worse; CI excludes 0)**. Park moves the total bias from -0.068 to -0.065 only. **Not distinguishable from nothing on nine of ten families, and slightly worse on HR.**
Probable reason (stated in `pa_model.py`): a batter's own history already carries his home park, so the factor double-counts for the home side. Park stays default-OFF; the freeze decides.

## 3. Bullpen fatigue (new, 160.3-A)
Training fit on PA before 2026: relief PA in the loaded quartile (38,054) against the rested quartile (38,347); load anchors 121 and 208 (pitches over 3 days + 25 per back-to-back reliever). The shrunk
tired-minus-rested class-rate shift is about zero (largest: 1B +0.005, BB -0.003, K -0.002, OUT +0.001): **no measurable bullpen-fatigue effect on PA outcomes in 2024-25 under this definition.**
Held-out (full minus park): every family inside its MDE; batter HR -0.00005, total -0.0002, moneyline +0.0010 [-0.0009, +0.0027]. The hook is built and tested (`bullpen.py`, `sim.simulate(pen_u, P_tired)`); it does nothing detectable on this data. Left default-OFF.
Not tested: per-reliever availability, closer usage, rest beyond 3 days, leverage.

## 4. Platoon (pa_model.py)
Batter-by-pitcher-hand rates and pitcher-by-batter-side rates, each shrunk to the league rate for that stand/throws matchup, were **already built in W126.3** (`combine`, `game_inputs`); this block added known-answer
tests (a planted 0.12 / 0.02 HR split by pitcher hand is recovered 2x apart after shrinkage; thin history narrows the gap). Not added: a team-specific bullpen hand share (fixed at 0.72 right-handed).

## 5. Kalshi history (count first, rule 12)
Free public endpoints, count only (no candles fetched, nothing cached beyond counts). Settled 2026-03-20 to 2026-09-30 markets: KXMLBGAME **4,906**, KXMLBTOTAL **29,822**, KXMLBSPREAD **20,987**, KXMLBTEAMTOTAL **33,376**,
KXMLBHIT >= 78,596 (page cap hit, incomplete). Older markets live under `/historical/markets` (cutoff 2026-10-16), the live list holds only postseason. **The market-price join is not built**: a candle fetch at 1.5 req/s is about
1.4 h for KXMLBGAME alone, about 6 h for all four game series. The repo's own price archive (`exp_output/PRICE_ARCHIVE`, 2026-08-01 on) already prices the Aug-Sep slice. The Kalshi-benchmark calibration is therefore **not run**.

## 6. Not verified
No RBI outcome scored (the PA table has none). Lineups and starters are as played. 1,000 draws (MC sd about 0.016 per game p). First-five outcome = score after the last pitch of inning 5. The pitcher-K stat keys the starter only.
Real `board_draws.contract.GameDraws` not yet on main (160.1): the emitter uses a field-exact stand-in until it lands; the Kalshi series names for TB / HR / K / RBI were not surveyed here.
