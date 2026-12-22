# W170.2: do a game's ladders contradict each other? (EXPLORATORY, run 2026-12-22)

## Answer
**Routing result: after fees there is nothing to take at the touch.** 761 games (NBA 317, NFL 103, NHL 341), 2026-11-06 to 12-22, every
archived snapshot in the 24 h before start: **1 violation**, +1.18c per contract, one NFL game, gone by the next snapshot. No family pair
passes BH, so there is no candidate arm and **no DESK entry** (baseline no bet stands). Hypothesis closed (W170.2, parked for R&D): a
taker trading a same-game Kalshi contradiction from 20-minute top-of-book snapshots.

Before fees the books do contradict each other, but only by about 1c, almost all in the two moneyline sides (NHL 187 game-snapshots over
37 games, NBA 83 over 46). The two-leg fee is about 3.5c at mid prices.

## The one violation
`nfl:26NOV22PITPHI`, 2.3 h before start: YES PHI moneyline at 0.70 + NO "PHI by 2+" at 0.26. The pair pays at least $1 in every score
and cost 96c, 98.8c with fees (a second portfolio of the same pair also cleared). Depth at that stamp: not sampled. Re-priced on the next
snapshot: -4.7c.

## Trade prints (add-on, 2026-12-22)
**The one violation could not be traded on the tape.** Public prints for both tickers, 15 minutes either side of the stamp
(`print_check.py`; a print counts only if a taker bought that leg's side at that price):

- **At the stamp (within 10 s):** the moneyline traded at 0.75, not the quoted 0.70, and the spread had no trade.
- **Both legs, at least one contract each, paying after fees:** the closest two prints are **15.5 s apart** (0.71 and 0.24, +2.3c),
  both before the stamp, while the moneyline was swinging between 0.69 and 0.77.
- **Closer than that:** one pair 1.8 s apart, but its spread print was 0.01 contracts (+0.15c).

So the snapshot caught a moving market. No survivor: **no CONFIRM pre-registration and no forward key.** Prints cannot show what a
resting quote would have filled, so this is evidence that nobody did trade the pair, not proof that nobody could. The 1c gross
overlaps were not checked on prints: fees already remove them.

## Per family pair
"gross" = before fees, "net" = after. Cells are violating game-snapshots / games. "placebo" = share of game-snapshots with a violation when
each leg's quote is taken from the previous or next snapshot instead of the same one.

| sport | family pair | tested | gross | net | placebo net | placebo gross |
|---|---|---|---|---|---|---|
| NBA | excl_ml | 13,816 | 83 / 46 | 0 / 0 | 0.61% | 3.01% |
| NBA | excl_spread | 12,553 | 0 / 0 | 0 / 0 | 0.08% | 0.15% |
| NBA | ml_spread | 12,553 | 4 / 2 | 0 / 0 | 0.25% | 0.80% |
| NBA | mono_spread | 12,553 | 0 / 0 | 0 / 0 | 0.29% | 1.02% |
| NBA | mono_total | 12,554 | 1 / 1 | 0 / 0 | 0.05% | 0.22% |
| NBA | mono_tt | 12,269 | 0 / 0 | 0 / 0 | 0.04% | 0.10% |
| NBA | tt_total | 12,269 | 0 / 0 | 0 / 0 | 0.00% | 0.00% |
| NBA | tt_total_margin | 12,269 | 0 / 0 | 0 / 0 | 0.00% | 0.00% |
| NFL | excl_ml | 2,045 | 0 / 0 | 0 / 0 | 0.73% | 1.27% |
| NFL | excl_spread | 2,045 | 0 / 0 | 0 / 0 | 0.49% | 0.64% |
| NFL | ml_spread | 2,045 | 1 / 1 | 1 / 1 | 0.98% | 1.12% |
| NFL | mono_spread | 2,045 | 0 / 0 | 0 / 0 | 1.52% | 1.66% |
| NFL | mono_total | 2,045 | 0 / 0 | 0 / 0 | 1.27% | 1.32% |
| NFL | mono_tt | 2,045 | 0 / 0 | 0 / 0 | 0.98% | 1.08% |
| NFL | tt_total | 2,045 | 0 / 0 | 0 / 0 | 0.29% | 0.34% |
| NFL | tt_total_margin | 2,045 | 0 / 0 | 0 / 0 | 0.68% | 0.73% |
| NHL | excl_ml | 14,507 | 187 / 37 | 0 / 0 | 0.00% | 1.54% |
| NHL | excl_spread | 14,507 | 0 / 0 | 0 / 0 | 0.00% | 0.00% |
| NHL | ml_spread | 14,507 | 0 / 0 | 0 / 0 | 0.00% | 0.00% |
| NHL | mono_spread | 14,507 | 0 / 0 | 0 / 0 | 0.00% | 0.00% |
| NHL | mono_total | 14,507 | 0 / 0 | 0 / 0 | 0.00% | 0.00% |
| NHL | mono_tt | 14,507 | 0 / 0 | 0 / 0 | 0.00% | 0.00% |
| NHL | tt_total | 14,507 | 0 / 0 | 0 / 0 | 0.00% | 0.00% |
| NHL | tt_total_margin | 14,507 | 0 / 0 | 0 / 0 | 0.00% | 0.00% |

Size and persistence of everything that violated:

| sport, pair | size p50 / max | next snapshot still violating | episodes (seen more than once) | longest |
|---|---|---|---|---|
| NFL ml_spread, net | 1.18c / 1.18c | 0 of 1 | 1 (0) | single snapshot |
| NHL excl_ml, gross | 1c / 2c | 132 of 161 | 55 (23) | 400 min |
| NBA excl_ml, gross | 1c / 2c | 27 of 72 | 56 (11) | 120 min |
| NBA ml_spread, gross | 1c / 1c | 0 of 2 | 4 (0) | single snapshot |
| NBA mono_total, gross | 1c / 1c | 0 of 1 | 1 (0) | single snapshot |
| NFL ml_spread, gross | 4c / 4c | 0 of 1 | 1 (0) | single snapshot |

**BH (pre-set in `ladder_run.py`, q = 0.10, one test per sport x family pair with a violation):** the statistic is the per-game mean net of
the same legs bought on the NEXT snapshot (at-touch profit at the same instant is positive by construction, so it is not a test). Net: one
test, one game, p = 1.0. Nothing passes. In the gross run only NHL excl_ml passes (+0.42c before fees, 90% [+0.21, +0.62], 29 games),
which fees erase.

## Reading
- The placebo finds violations where the same-stamp check finds almost none, so the checker can see them: quotes are consistent at an
  instant and move between snapshots. Mixing instants manufactures contradictions; NHL net is the exception (none either way).
- The persistent 1c gross moneyline overlap is what a book looks like when the fee is wider than the overlap. A resting-order version
  would be a maker question with its own adverse selection; this block did not test it.

## Method
- **Portfolios** (`ladder_check.py`, docstring lists each): buys only, one contract per leg, guaranteed payoff of at least $1 in every
  score. Monotonicity (all nested rungs, not only adjacent), disjoint spreads, both moneyline sides, moneyline vs spread, team totals vs
  total, team totals vs total + spread / moneyline (the margin x total dependence, M6). An NFL tie pays 0.50 a side.
- **M3:** buy at the ask (NO at 1 - yes bid); every leg needs a live quote under the same `run_ts`; fee = `quant.money.fee`, taker,
  prelive, the function the backfill uses; depth is read only from a depth row at the same stamp, never imputed.
- **M4:** game is the cluster (sign-flip, bootstrap); rungs are never counted as independent; BH across family pairs.
- **Seals:** no shadow row, result or ledger is read and none of the sealed tests' router arms is assigned, so this is a price-only
  description of games inside those windows. That is this block's reading of `exec_backfill/sealed.py`, and a test pins it. Applied
  literally (`LEAF-MAP-FWD` seals every arm from 11-12), only 11-06 to 11-11 games would be reportable; the window can overrule.
- **Search (under 10 min):** no published method for Kalshi ladders found. Closest:
  [arXiv 2508.03474](https://arxiv.org/abs/2508.03474) and [arXiv 2605.00864](https://arxiv.org/abs/2605.00864) (Polymarket arbitrage;
  executability is the binding issue). Neither was used beyond that framing.

Rerun: `python3 12_EXPLORATORY/structural_consistency/ladder_run.py --data <tree with exp_output> > out.json` (`--no-fee` for gross).

## Not verified
- **Simultaneity inside one run:** series are fetched one after another under one `run_ts`; the skew is not recorded.
- **Prints:** fetched for the violating pair only (26,317 prints, 2 tickers).
- **Depth:** unknown for the violation (and for every gross one): the depth file samples 1 to 2 markets per family.
- **Between snapshots:** a contradiction that opens and closes inside about 20 minutes is invisible. "Longest" is a floor.
- **NFL coverage is thin** (2,045 game-snapshots, the archive runs on selected days and hours), so NFL says less than NBA or NHL.
- **Settlement wording:** the strike rule is the repo's settled "at least N" (`board_draws/legs.py`). Whether NHL totals and team totals
  count a shootout goal was not checked.
- **NBA Cup:** 5 games missing from the schedule file use an assumed 22:00Z start (before any ET evening tip).
- **MLB:** no game in the window. **Win-margin buckets, halves and quarters, players, combos:** not checked.
- **Portfolio shapes:** only those listed; a contradiction needing four or more legs would not be seen (no linear-program sweep was run).
