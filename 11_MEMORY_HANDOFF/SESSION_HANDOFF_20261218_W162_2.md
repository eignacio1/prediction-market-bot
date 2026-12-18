# Session Handoff — 2026-12-18T19:30Z

<!-- session-meta
task_id: W162.2
tier: STANDARD
timestamp: 2026-12-18T19:30:00Z
commit: 5262457
one_line_summary: W162.2: props and parlays scored admissibly: NBA props scoreable (generic shape within +0.010 log loss of the market ladder), NFL yards ladders quoted in ~40% of games, combos have no two-sided quote; engine columns and parlay scoring wait for the box key
gg_touched: none (one defect to file, see below)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b) applied (measured where the engine can earn: props / parlays) / PROOF P1
gap_delta: none (no cell wired; coverage + stand-in-vs-mid measured on 56 games / 7,442 held-out rungs @ result_local_sample_20261218.json 2026-12-18; engine columns NOT run)
pattern_sweep: batch-candle >10-ticker silent-empty: grep -rn "fetch_candles(" src scripts 12_EXPLORATORY -> props_candles.fetch_candles (docstring says <=100), 12_EXPLORATORY/quant_w108_props/fetch_props.py, board_draws/quotes.quotes_from_candles consumers; only this block's ppl.batch_candles fixed (not owned elsewhere), the rest listed under "defect to file"
surface_delta: +2 read-only box keys (props_parlays_coverage_read, props_parlays_score_read); 0 cron / service / install
-->

**What happened.** Coverage and props scored from public Kalshi candles ($0), 92 sampled games (NBA 40/121, NFL 40/121, NHL 12/178 events). Report: `12_EXPLORATORY/props_parlays/RESULT_W162_2.md` (numbers, coverage table, roadmap paragraph, forward plan).

**Numbers.** NBA: 40 of 40 games have scoreable ladders in all four families (~44 ladders, ~130 held-out rungs per game); generic shape at the market's anchor-rung level vs the rung's own mid, Δ log loss +0.0103 [+0.0044, +0.0168] (5,204 rungs); 3-pointers +0.0008 [−0.0077, +0.0098]. NFL: ladders quoted at tip−1h in only 14–16 of 40 games; rec yds +0.0960 [+0.0545, +0.1387], rush yds +0.1015 [+0.0429, +0.1672], pass yds +0.0021 [−0.0132, +0.0180] (14 games). NHL goals: 10 of 12 sampled events scoreable (tip is a proxy; counted only). **Combos: no two-sided quote exists** (0/60 at close−2/4/6h, 1/40 ever); 1.5M+ NBA and 1.5M+ NFL same-game rows seen, 14% / 18% ever trade, 94% / 92% have a player leg, ~5 legs.

**NOT RUN (the window must):** `props_parlays_score_read` on the box (engine and engine+w161_4_nba_a columns, engine_rung supplement, 2025-26 NBA games via `nba_inputs.load`, combo scoring against last-trade price, lift). Unverified there: the NBA_EVENTS raw path (`--nba-raw auto` tries `exp_output/NBA_EVENTS/raw` then `exp_output/NBA_EVENTS`), MemoryMax 700M, the 3,300 s budget (resumable, cache `/tmp/w162_2`). Run outside 16Z–04Z. Run `props_parlays_coverage_read` first (full counts, no outcome read). Multigame combos are counted, not scored.

**Defect to file (outside my ownership; GG id left to the window to avoid colliding with 162.1/.3/.4):** `quant/props_candles.fetch_candles` says "≤ 100 tickers" but the live batch endpoint answers empty (not an error) beyond ~10 long prop tickers, so those quotes read as "no market". Consumers: `fetch_props.py` (W108/W109.4), anything calling `fetch_candles`. W109.4's prop coverage may be understated if it batched >10.

**Stack.** Branch contains the merged 161.2 and 161.4 (#806) branches (decision-log conflicts resolved to main's version). #805 not in it. PR shrinks when those land.

**Process slip (logged here):** I ran an unscoped `git stash` once in my own worktree and popped it the same minute (only my stash entry; the older `pre-worktree-stash` entry untouched). No loss.

**Pending:** PR + CI (py3.9 here has no `tomllib`; two unrelated test modules fail to collect locally: test_silent_arms_coverage, test_w143_5_disk_rate). 22 new tests + test_box_tasks (48) + test_w161_2_anchor + test_w161_4_joint_versions (27) pass.
