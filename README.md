# Prediction Market Trading Bot

A calibration engine for probabilistic reasoning, structured as a trading bot. Prediction markets on Kalshi (MLB, NFL, NHL,
NBA) are the laboratory: binary outcomes, short feedback loops, and the market's own price as the benchmark. The question every
part of this repository serves: **does the model know something the market doesn't?** Paper and demo only — no real capital
until the G6 gate is cleared.

## Front door

| Looking for | Go to |
|---|---|
| Doctrine (wins over everything) | [DOCTRINE.md](02_ARCHITECTURE_DESIGN/DOCTRINE.md) |
| What is happening now | [ACTIVE_QUEUE.md](04_EXECUTION/ACTIVE_QUEUE.md) |
| Every hypothesis, live or parked | [HYPOTHESIS_DOCTRINE.md](02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md) |
| Results, Wave 171 | [alt ladders](12_EXPLORATORY/pot_of_gold/RESULT_W171_2.md), [thin fair value](12_EXPLORATORY/thin_fair_value/RESULT_W171_4.md), [NBA depth pool](12_EXPLORATORY/nba_depth_pool/RESULT_W171_5.md) |
| Results, Wave 172 | [who pays](12_EXPLORATORY/who_pays/RESULT_W172_1.md), [posted price](12_EXPLORATORY/posted_price/RESULT_W172_2.md), [in-play overshoot](12_EXPLORATORY/inplay_overshoot/RESULT_W172_3.md), [evidence budget](12_EXPLORATORY/evidence_budget/RESULT_W172_4.md), [route ablation](12_EXPLORATORY/route_ablation/RESULT_W172_5.md), [exact fees](12_EXPLORATORY/fees_exact/RESULT_W172_6.md) |
| Results, Wave 173 | [NBA tree refit](12_EXPLORATORY/tree_refit_nba/RESULT_W173_1.md), [NHL tree refit](12_EXPLORATORY/tree_refit_nhl/RESULT_W173_2.md), [MLB tree refit](12_EXPLORATORY/tree_refit_mlb/RESULT_W173_3.md), [entry policy](12_EXPLORATORY/entry_policy/RESULT_W173_4.md), [slate risk](12_EXPLORATORY/slate_risk/RESULT_W173_5.md), [NFL tree refit](12_EXPLORATORY/tree_refit_nfl/RESULT_W173_6.md), [bet selectivity](12_EXPLORATORY/bet_selectivity/RESULT_W173_7.md) |
| Overall assessment | [PDTP_EDGE_ASSESSMENT.md](12_EXPLORATORY/edge_question/PDTP_EDGE_ASSESSMENT.md) (no durable edge demonstrated) |
| Open gaps | [GOVERNANCE_GAP_LOG.md](03_DECISIONS/GOVERNANCE_GAP_LOG.md) |
| Can it trade real money? | No: [G6 checklist](08_MODEL_RISK_GOVERNANCE/G6_GATE_CHECKLIST.md) |

## Before you do anything here

Know what it is for. Every task in this project — a terminal block, a review, an outside model's audit, a reminder — names,
before it starts, which **distance-to-optimum** measure it is meant to move (breadth, depth, execution or proof; defined in
[`CLAUDE.md`](CLAUDE.md) § "What winning looks like", current values at the top of the RUNNING SITREP), or says plainly that it
is plumbing. If you cannot say what your task is for, stop and ask.

## If you are picking this up

1. **Where the project is right now:** the RUNNING SITREP at the top of [`04_EXECUTION/ACTIVE_QUEUE.md`](04_EXECUTION/ACTIVE_QUEUE.md)
   — bottom line, pillar scoreboard, calendar, the operator's open calls, and the wave in flight.
2. **What winning looks like:** [`CLAUDE.md`](CLAUDE.md) § "What winning looks like" — the operator's north star in four
   pillars (BREADTH, DEPTH, EXECUTION, PROOF). The same file holds the hard rules and the mandatory session-start protocol.
3. **Navigation:** [`00_ADMIN/README.md`](00_ADMIN/README.md) (where everything lives) and
   [`11_MEMORY_HANDOFF/MEMORY_BANK.md`](11_MEMORY_HANDOFF/MEMORY_BANK.md) (module index + dated state snapshot).
4. **Why things are the way they are:** [`03_DECISIONS/DECISION_LOG/DECISION_LOG.md`](03_DECISIONS/DECISION_LOG/DECISION_LOG.md)
   (newest at the bottom), the ADRs in `03_DECISIONS/`, and open gaps in
   [`03_DECISIONS/GOVERNANCE_GAP_LOG.md`](03_DECISIONS/GOVERNANCE_GAP_LOG.md).

Live counts (open gaps, sample adequacy, silent arms) come from `.claude/hooks/governance_scan.sh`, and cell status from
`MARKET_TYPE_REGISTRY` in `src/prediction_market_bot/c5_execution/market_type_registry.py` — never from a number written in a
document.

## How it is run

The operator directs; a strategic window (a Claude session) writes waves of numbered blocks into the active queue; terminal
sessions execute them and push to `main`. CI (`.github/workflows/`) runs the tests; the VPS pulls `main` itself every 5 minutes; scheduled GitHub
Actions and VPS crons do anything that has to wait.

**Last reviewed:** 2026-12-23 (W174.6)
