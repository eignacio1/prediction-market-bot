# Inputs for the post-Look-3 placement review (W156.1; H-EXEC-5; GG-527, GG-2073)

**Last reviewed:** 2026-12-09 (W156.1). **COUNTERFACTUAL - production prints, NOT execution evidence (GG-527). In no E1-E3 row and no H-EXEC-4 row.**
Built and fixture-tested, **not run**. It runs after the 2026-12-15 Look 3 is published (COMMON_RULES_W156 rule 3: per-arm markouts on
H-EXEC-4's order stream sit too close to its measure to read earlier). No numbers exist yet; this file fixes the layout and what each
number would tell the review, so no one decides the reading after seeing the table.

## What it is, and the ruling it serves
The placement rule we use when real execution starts (G6) can only be measured on a real book. Demo liquidity at our prices stopped
(W154.1, GG-2073), so under the 12-09 rulings (DECISION_LOG: "Wave 155 window decisions" (3), and Earl's "keep production-priced for
H-EXEC-4" row) production prints and 1-minute candles carry the execution question as a labelled counterfactual. This table is that
counterfactual extended from "would our resting order have filled" (155.2) to "which placement rule". **No new option set is proposed
here**: the only options on the table are the two Earl's 12-09 ruling already names (keep the production-priced order; a demo-priced
arm only as a draft PREREG after `demo_liquidity_read`).

## The run
`TO RUN: prod_counterfactual_placement_variants` (box task, read-only, `scripts/prod_counterfactual_fill_read.py --variants`; production
public API only; ~700 s; outside 16Z-04Z; peak <= 60 MB). Orders 2026-11-06..2026-12-14. Narrower: `--family`, `--from`, `--to`
(CLI on the box by hand only; the allowlisted task takes none).

**Sample.** The 155.2 sampler, strata ISO week x family x arm, deterministic, evenly spaced by (ts, id); the per-stratum cap is chosen
as the largest that touches <= 600 distinct tickers (~4 calls each at 0.3 s = the 700 s budget). About 15k orders cannot all be read;
the SAMPLE table prints, per family x arm: orders sampled, quoted at submit, games. A wall-clock cut drops tickers in a fixed hash
order (not alphabetical), counted as "not fetched (budget)". The number to check first is **games per cell**: under 8, no interval.

## The table (per family x arm, five variants)
| Column | Meaning |
|---|---|
| `n_q`, `games` | orders with a quote at submit, and distinct games among them |
| `thr` | share of quoted orders with a print **strictly through** our price on the hitting side in the rest window (queue-safe fill) |
| `at+` | same, at or through (the at-price print may have gone to the queue ahead of us) |
| `cost` | our price minus the production mid at submit, cents (buyer pays +); a function of the spread and the variant only |
| `mk1`, `mk5` (n) | own-side mid of the production 1-min candle at fill time +1 / +5 min, minus our price, over primary fills; n beside it |
| `ev5` | mean `mk5` per quoted order, an unfilled order counting 0 |

Variants: **X0** cross at the production touch (taker; counted as filled whenever a quote exists, size assumed because candles carry no
depth); **R20 / R60 / R300** rest at the touch 20 / 60 / 300 s (primary fill = `thr`); **I60** rest one tick inside for 60 s (alone at
that price, so primary fill = `at+`; a one-tick spread = `no_room`, counted). Every interval is a game-clustered 95% bootstrap, fixed
seed. Counts, prices and markouts only. A family with under 50% of its sampled orders quoted at submit prints "no counterfactual".

## What each number would tell the review
| Number | Tells the review | Cannot tell it |
|---|---|---|
| X0 `cost`, `mk1`, `mk5` | what certainty of fill costs: the half-spread paid, and whether price drifts further from us or back | whether the whole size fills at that price (depth not in candles) |
| R-variants `thr` rising from R20 to R300 | how much waiting buys in fill probability, by family and arm | queue position inside an at-price print |
| `thr` vs `at+` gap | how much of a resting fill depends on being first in the queue | our own order's effect on the price |
| `mk1`/`mk5` on resting fills vs X0 | adverse selection: a resting fill that the price then leaves (negative) versus one it moves toward (positive) | a P&L: there is no outcome in it |
| I60 `at+` vs R60 `thr`, and I60 `cost` | whether paying a tick to jump the queue buys fill probability worth the tick | whether the tick is worth it after fees (see below) |
| `ev5` across variants | the per-order markout of each rule with fill probability included: the single column to rank rules on | a confidence statement when `games` is small: read the interval first |

## Read these before any ranking
- **Fees are not in `cost` or the markouts.** A crossing order pays the taker fee and a resting one the maker fee; the review adds the fee schedule in force.
- **Power.** Cells under 8 games print no interval. Where a cell has an interval, quote n, games and the interval together; do not rank two variants whose intervals overlap.
- **Quoted at submit** uses the last quoted production candle ending at or before submit, at most 120 s old: a stale touch can place a variant at a price that was no longer the touch.
- The H-EXEC-4 population is untouched; nothing here changes `demo_fill_policy` or `kalshi_client`.
- Rule 3 reading, for the window to confirm when it files the task: the run reads submit time, ticker, side, size and arm from the order log and joins production tape only. It reads no demo fill, settlement or outcome and prints no mean of any H-EXEC-4 measure. It includes NBA / NHL 2026-27 arm orders as the order stream; the block directs this and places the run after Look 3.
