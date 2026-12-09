<!-- session-meta
task_id: W152.2
tier: STANDARD
timestamp: 2026-12-09T03:00:00Z
commit: see PR
one_line_summary: W152.2: the earned leaf's exact v1 rule on 196 independent 2025 NFL spread games made -0.4c [-3.6, +2.5], detectable >= 4.8c; the move condition added nothing
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2 verdicts / P3 (one earned leaf replicated on independent data): 1 replication read, did not replicate
gap_delta: none (no gap opened or closed)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 (read-only public GETs run once from the Mac; no cron, service, box task or switch)
-->

# Handoff W152.2 - replication of L|NFL|NFL_SPREAD|T3|4|down on 2025 NFL spreads

**One sentence:** the rule made -0.4c per contract [-3.6c, +2.5c] on 196 independent games (619 rows), detectable >= 4.8c at 80% power; the move condition added nothing (the same favourites without it -0.1c; not-down +0.0c).

Result file: `12_EXPLORATORY/earned_leaf/replication/RESULT_W152_2.md`. Hypothesis row H-LEAF-REPL-1 (hypothesis closed, parked for R&D). No forward PREREG (B-198 is Earl's). No forward row read; the fetch never requested a 2026-27 or post-11-12 NFL game.

## Numbers
- Data: KXNFLSPREAD history exists for 2025 (285 games, 5,852 settled markets, 1-minute bid/ask candles); 2024 not listed. Free, $0.
- Baseline (fav >= 80c, any move): -0.0012 [-0.0234, +0.0207], 231 games. Sensitivity (T3 +-5 min, T2 +-40 min): rule net between -0.0057 and +0.0021, every interval spans 0.
- Transfer (description, power in file): NHL puck line rule -0.0356 [-0.0563, -0.0149] on 741 games (baseline -0.0325); NBA spread (1-in-3 game sample) -0.0351 [-0.0638, -0.0094] on 361 games (baseline -0.0399); NBA moneyline YES-favoured -0.0682 on 98 games; NHL moneyline no row passes the filter.

## Method that matters
The bot logs three snapshots per ticker; the leaf's "down" is T3 mid minus T2 mid (~7 h earlier). Candles emulate that grid (T3 = start-55, T2 = start-465, from the ledger's cadence). 20% of NFL markets have no T2 quote and drop out. Timing is a proxy; stated in the result.

## Not verified
- That the bot's real T3 scan instant matches the grid beyond +-5 min; the leaf's 2026 forward rows (untouched by rule 3); NBA spread beyond the 1-in-3 sample.
- No Look 2 closure file touched or imported (new files under 12_EXPLORATORY/earned_leaf/replication/, one test, one HYPOTHESIS_DOCTRINE row).

## TO RUN
None. (Nothing new runs on the box.)
