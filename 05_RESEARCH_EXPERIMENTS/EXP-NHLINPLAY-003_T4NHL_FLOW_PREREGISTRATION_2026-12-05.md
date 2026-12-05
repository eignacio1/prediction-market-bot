# EXP-NHLINPLAY-003 — NHL T4NHL-FLOW: the market's unexplained recent move, as an adjustment to the in-play arithmetic price (shadow only)

**Last reviewed:** 2026-12-05 (W146.3). **Committed before any FLOW row exists** (`PM_NHL_INPLAY_FLOW` is OFF in `deploy/cron.nhl_inplay`; no
`*_T4NHL-FLOW.jsonl` file exists on the box or in the repo when this is committed). No order, no stake, no fill, `kelly_fraction` 0, no kelly import.
**Data rule:** NHL domains carry Content-Signal ai-train=no. The feed is fetched; nothing is trained on it, and **no number below was fitted**.

## What this is
EXP-NHLINPLAY-001 prices every live regulation state from the pre-game rates and the game state (`T4NHL-ARITH`). EXP-NHLINPLAY-002 and the
registry said `T4NHL-FLOW` "needs a flow adjustment that does not exist". This is that adjustment, built, so the cell logs something the ARITH
cell does not:

    resid  = (mid_now − mid_then) − (p_arith_now − p_arith_then)      same market; `then` = the pass closest to 10 min earlier
    adj    = clip(SHRINK × resid, −CAP, +CAP)
    p_flow = clip(p_arith_now + adj, 0.001, 0.999)

A goal, a penalty or an empty net moves the mid **and** the arithmetic price by about the same amount, so they cancel. What is left is the
market moving on something the state arithmetic cannot see: a lineup or injury read, momentum, order flow. FLOW carries a small, shrunk, capped
share of that into the price. It is one input to the tree, never the bet (DOCTRINE §1).

## Frozen parameters (not fitted; a change is a new experiment id, never an edit of this file)
| Name | Value | Why this and not a fit |
|---|---|---|
| `K_MIN` | 10.0 min lookback | five polls at the 2-minute cron; long enough to span a stoppage, short enough to stay inside one game state |
| `K_TOL_MIN` | ±3.0 min | the `then` sample is the one closest to 10 min inside 7–13 min; cron skips and lock-outs happen |
| `SHRINK` | 0.25 | a quarter of the unexplained move: a mid-to-mid difference over 10 minutes is noisy (quote bounce, thin books), so most of it is deliberately not carried |
| `CAP` | 0.03 probability points | meant to stay small next to a live quote's half-spread; the real half-spread distribution is read from the ARITH rows' `half_spread` at the first look, not assumed here |

Chosen from the structure of the problem (poll rate, quote noise), written down before a row exists. None came from the replay or from any ledger.

## Rows
`data/shadow/nhl_inplay/<MARKET_TYPE>_T4NHL-FLOW.jsonl`, one row per priced ARITH row **that has a lookback sample**; `mode` "flow", `experiment`
"EXP-NHLINPLAY-003", the full ARITH row's fields, `p_yes` = the FLOW price, plus `p_arith`, `flow_resid`, `flow_adj`, `flow_adj_uncapped`,
`flow_capped`, `flow_k_min_actual`, `flow_mid_then`, `flow_p_arith_then`. **No lookback sample = no row**, counted as the skip `flow_no_history`;
the runner never writes a FLOW row that is an identity copy of ARITH by construction (the NFL FLOW cells' `flow_identity` mode is exactly what this
avoids). A row whose residual happens to be 0 is a real FLOW result and is kept.
The ARITH and T5 files are written first and are byte-identical with the flag on or off (`tests/test_w146_3_nhl_flow.py`, same normalisation as the
W143.3 golden test). The lookback history is its own state file, `_flow_history.json` (per ticker, the last ≤12 samples inside 15 min, pruned each
pass, whole ticker dropped after 30 min of silence); the runner never reads a ledger to build it.

## Population and test (judged later; no look before n)
Forward only, from the first FLOW row. Unit: (market, game, pass). Clustered by game. Per cell (NHL_MONEYLINE, NHL_PUCK_LINE, NHL_GAME_TOTAL × T4NHL-FLOW):
1. Brier(FLOW) − Brier(Kalshi mid at the quote's fetch time), paired, game-clustered bootstrap (2000 draws, seed 20261205); gross, round-trip cost
   (half-spread both sides), net side by side.
2. The increment: Brier(FLOW) − Brier(ARITH) on the same rows (does the adjustment help the arithmetic price at all).
3. The arm per leaf is read by the router, not here; this experiment says only whether FLOW earns a leaf.
Outcomes from the Kalshi `result`. **Judged n: ≥ 40 games and ≥ 300 FLOW rows per cell** (the 001/002 rule). No score is read below it.

## Modal outcome (stated before looking)
FLOW is indistinguishable from ARITH, and neither beats the Kalshi mid net of cost. The cap (3 points) is small by design, so the
increment over ARITH is tiny and the net read is ARITH's net read within noise. The expected result is a routing result for the tree
(ride the market / no bet in most leaves), plus a measured answer on whether the unexplained move carries information at all. That is a result, not a stop.
Timing: with the first row only after the flag goes on and ~8 passes needed before a game's first FLOW row, 300 rows per cell is multi-week; the
calendar is estimated from the first measured weeks, not asserted now.

## Cost
Memory per pass: the history file for a full 400-ticker board with a full lookback is about 0.1–0.2 MB (tested bound < 500 KB), read and written once per pass; no ledger is read. Disk: one
FLOW row per ARITH row after the first ~8 minutes of a market, the same size as an ARITH row; **MB/day is measured on the box from the first day's
FLOW files and reported in the handoff, not estimated here.**

## Off by default
`PM_NHL_INPLAY_FLOW` is not set in `deploy/cron.nhl_inplay`. Turning it on is a cron edit on the box, i.e. an install-class change the operator approves by name.
The three `T4NHL-FLOW` cells stay `NOT_IMPLEMENTED` in `market_type_registry.py` until a `*_T4NHL-FLOW.jsonl` row is read on the box; then they flip to
SHADOW in the change that reads it (the T5 precedent), and the SHADOW pin in `tests/test_pregame_shadow_framework.py` rises by 3.

## Closing rule
A losing look closes only this hypothesis: "hypothesis closed (EXP-NHLINPLAY-003, parked for R&D)". No cell, market or arm closes.
