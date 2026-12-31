#!/usr/bin/env python3
"""W80R.1: the box bridge -- a narrow, allowlisted way for a cloud session to run NAMED jobs on the box and read the
result. Driven by .github/workflows/box_tasks.yml (GitHub Actions runners reach the box over ssh with VPS_SSH_KEY).

A request is a file 04_EXECUTION/BOX_TASKS/requests/<UTC>_<name>.toml pushed to main, holding exactly:
    task = "<name in TASKS>"
    note = "<why, <= 200 chars>"          (optional)
Nothing else in the request is read: no arguments, no paths, no shell. The command run is TASKS[task], verbatim, from
this file as it stands on main. The output (stdout+stderr, redacted, bounded) is written to
04_EXECUTION/BOX_TASKS/results/<same stem>.md and to the job summary.

Subcommands (the workflow uses these; tests import the functions):
  collect --before SHA --after SHA        list request files ADDED in that push range
  dispatch --task NAME [--note TEXT]      write a request file for a workflow_dispatch run, print its path
  run REQUEST --out RESULT [--key PATH]   validate, ssh, redact, write the result
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - py<3.11
    import tomli as tomllib  # type: ignore

ROOT = Path(__file__).resolve().parents[1]
REQ_DIR = "04_EXECUTION/BOX_TASKS/requests"
RES_DIR = "04_EXECUTION/BOX_TASKS/results"
HOST = "root@157.230.91.33"
BOX = "/opt/prediction-market-bot"
TIMEOUT_S = 900
MAX_OUT_BYTES = 60_000
NOTE_MAX = 200
NAME_RE = re.compile(r"^[a-z][a-z0-9_]{2,40}$")
STEM_RE = re.compile(r"^[0-9]{8}T[0-9]{4,6}Z_[a-z0-9_]{3,60}$")

PY = "PYTHONPATH=src:. venv/bin/python"
# Fixed allowlist: task name -> exact command, run in /opt/prediction-market-bot. Read tasks change nothing.
# capture_install refuses unless the SURFACE BUDGET reads GREEN (scripts/thin_capture_install.py, Hard Rule 14).
TASKS: dict[str, str] = {
    "budget_read": f"{PY} scripts/runtime_registry.py live --refresh; echo; tail -n 40 logs/health.log | grep '^===' | tail -1",
    "silent_arms_read": f"{PY} -m prediction_market_bot.pregame_shadow.silent_arms",
    "b1h_ledger_listing_read": f"{PY} scripts/b1h_ledger_listing.py",  # W148.5, read-only: files + last row of every ledger dir B1H maps; run outside 16Z-04Z
    "finals_lag_read": f"{PY} -m prediction_market_bot.pregame_shadow.finals_lag",  # W146.5, read-only: game markets past end+24h with no settled row
    "nba_kalshi_crosscheck_read": f"{PY} scripts/kalshi_settlement_crosscheck.py exp_output/PREGAME_SHADOW/settled --sports NBA --out /tmp/nba_kalshi_crosscheck.json",  # W146.5, read-only: public Kalshi reads, result cache only
    "nba_settle_fallback_dryrun_read": f"{PY} scripts/run_nba_pregame_shadow_settle.py --dry-run",  # W146.5: counts rows the Kalshi fallback WOULD settle, appends nothing
    "nfl_total_rows_read": f"{PY} scripts/nfl_total_rows_read.py",  # W99.2 Part C, read-only per-game rows
    "nba_engine_coverage_read": f"{PY} scripts/nba_engine_coverage_read.py",  # W101.1 B-030, read-only per-arm per-night coverage
    "blend_test_read": f"{PY} scripts/blend_test_read.py",  # W105.1 B-051, read-only, gated: counts only until a planned look
    "nfl_total_agg_read": f"{PY} scripts/nfl_total_rows_read.py --agg",  # W100.2 Part B, read-only per-game aggregates (<60KB)
    # W154.2 GG-2068: the `arm_orders_read` task key is retired (609 MB RSS took the box to 27 MB free at 12-08 10:27Z; exit 124 at 900 s). scripts/arm_orders_read.py stays: ten readers import it. Per-arm order counts: order_attribution_read.
    "placement_fill_read": f"{PY} scripts/placement_fill_read.py",  # W125.1 B-095/B-113, read-only: fill model per arm x family x hours + skip-reason counts, compact (<60KB)
    "capacity_read": f"{PY} scripts/capacity_read.py",  # W121.3 B-097, read-only: fillable size per cell and arm from logged depth
    "router_error_read": f"{PY} scripts/router_error_read.py",  # W125.2 GG-2007, read-only: ERROR / UNROUTED arm skips by exception, cell, date
    "nba_box_staleness_read": f"{PY} scripts/nba_box_staleness_read.py",  # W140.2 GG-2036, read-only: games missed in box.json / players_2027.json since 12-02, per team, players stale by N games per EXP-047 cell
    "espn_block_inventory_read": f"{PY} scripts/espn_block_inventory.py --probe",  # W139.1 GG-2033, read-only: every ESPN / cdn.nba.com consumer, last good write, last 403 / Traceback in its log, challenger ledgers, 4 probe GETs (no retry, no other host)
    "nfl_resolution_proof_read": f"{PY} scripts/nfl_resolution_proof.py --budget-s 600",  # W140.1 GG-2037, read-only: Kalshi result vs nflverse y on every settled NFL shadow row; writes nothing
    "props_c2_read": f"{PY} scripts/props_c2_read.py",  # W128.2 B-116, read-only: NBA props C2 vs EXP-047 rows since 11-25 (descriptive, no outcome) + forward look schedule
    # W129.1: Muse NHL goalie/referee snapshots at the PINNED archive SHA via the GitHub API into NHL_MUSE_DIR only (idempotent, byte-capped, 150M memory cap). Never a clone, never a write to the archive.
    "nhl_muse_fetch": f"systemd-run --scope -q -p MemoryMax=150M -p MemorySwapMax=0 env {PY} scripts/nhl_muse_fetch.py",
    "nhl_depth_recount": f"{PY} scripts/nhl_depth_recount.py",  # W129.1, read-only: NHL game join (goalie leaf) muse-only vs store+muse
    "fill_cause_read": f"{PY} scripts/fill_cause_read.py",  # W133.2, read-only: per-book cause of unfilled demo orders (placement offset / queue / lifetime / market flow); samples public trades
    "demo_fill_counterparty_read": f"{PY} scripts/demo_fill_counterparty_read.py",  # W154.1, read-only: per day (11-29..12-08) who is on the other side of demo fills: is_taker share, DEMO prints +-2 s of each fill, own-order self-cross, demo flow per day; production tape as labelled counterfactual context only (GG-527); joins no settlement / outcome / P&L
    "demo_liquidity_read": f"{PY} scripts/demo_liquidity_read.py",  # W155.1 GG-2073, read-only: demo liquidity loss; CROSSING (fills vs the production-priced limit), authenticated demo books NOW (traded x new-listing cells), demo tape 11-25..12-02 (traded vs never-traded tickers, our taker share of prints); production only as labelled counterfactual; counts only
    "prod_counterfactual_fill_read": f"{PY} scripts/prod_counterfactual_fill_read.py",  # W155.2, read-only: COUNTERFACTUAL (GG-527, in no E1-E3 / H-EXEC-4 row): would PRODUCTION prints at or through our limit have filled the demo arm orders during their rest; match rate, fill under two rules, touch, 1-min markout per family x arm; production public API only, no demo call, no fill / settlement / outcome field; run outside 16Z-04Z
    "demo_liquidity_read_tape_1208": f"{PY} scripts/demo_liquidity_read.py --tape-to 2026-12-08",  # W156.1-A, read-only, same script as demo_liquidity_read (W155.1) with its TAPE section run to 12-08 (the default stops at 12-02, before fills fell off); counts only; run outside 16Z-04Z, one job alone
    "prod_counterfactual_placement_variants": f"{PY} scripts/prod_counterfactual_fill_read.py --variants",  # W156.1, read-only, TO RUN after the 2026-12-15 Look 3 is published: COUNTERFACTUAL (GG-527, in no E1-E3 / H-EXEC-4 row): per family x arm, cross at the production touch vs rest at the touch 20/60/300 s vs 1 tick inside 60 s; fill rate, cost vs mid, +1/+5 min markouts, game-clustered 95%; production public API only, no demo call, no fill / settlement / outcome field; ~700 s, outside 16Z-04Z
    "exec_backfill_calibrate_read": f"systemd-run --scope -q -p MemoryMax=150M -p MemorySwapMax=0 env {PY} 12_EXPLORATORY/exec_backfill/calibrate_read.py",  # W164.5, read-only, COUNTS AND PRICES ONLY, TO RUN outside 16Z-04Z: every placed demo arm order since 11-06 through the execution backfill (production archive + tape) vs what the demo venue did (authenticated GET /portfolio/fills joined on order_id): agreement, direction of the miss (over-fill), price gap, depth / book / tape coverage per market family; no settlement / outcome / P&L field; BACKFILL, not execution evidence (GG-527)
    "exec_backfill_net_read": f"systemd-run --scope -q -p MemoryMax=400M -p MemorySwapMax=0 env {PY} scripts/exec_backfill_net_read.py",  # W164.5, read-only apart from ONE sealed file, TO RUN outside 16Z-04Z: backfilled net after costs per arm / family / leaf on every settled game, game-clustered, taker-only and taker + sure-resting; the frozen tests' own populations (sealed.SEALS) are computed blind into exp_output/sealed/ (0600, gitignored) and only its sha256 is printed; BACKFILL, not execution evidence (GG-527)
    "path_lines_dry_read": f"systemd-run --scope -q -p MemoryMax=200M -p MemorySwapMax=0 env {PY} 12_EXPLORATORY/path_lines_189/dry_run.py",  # W189.1, read-only, writes nothing: today's game-line quotes through the OFF lines part against the server's saved games; rows answered, reasons, oldest game, peak RSS. Run outside 16Z-04Z
    "desk_confirm_read": f"systemd-run --scope -q -p MemoryMax=400M -p MemorySwapMax=0 env {PY} scripts/desk_confirm_read.py",
    "flb_confirm_read": f"systemd-run --scope -q -p MemoryMax=200M -p MemorySwapMax=0 env {PY} scripts/flb_confirm_read.py",  # W170.1, read-only: H-FLB-TT-1 (DRAFT) forward game count; a statistic only at a reached look. Run outside 16Z-04Z
    "desk_confirm_gate1_read": f"systemd-run --scope -q -p MemoryMax=400M -p MemorySwapMax=0 env {PY} scripts/desk_confirm_read.py --gate1",
    "forward_look_ledger_read": f"systemd-run --scope -q -p MemoryMax=200M -p MemorySwapMax=0 env {PY} scripts/forward_look_ledger.py",  # W171.1, read-only, COUNTS ONLY: one row per live hypothesis (RED-UNREAD / RED-SILENT / RED-PAST / NO-RECORDER / UNREACHABLE / OK); never a price, probability, outcome or score; peak RSS to stderr. Run outside 16Z-04Z; wanted at every wave close
    "game_path_read": f"systemd-run --scope -q -p MemoryMax=90M -p MemorySwapMax=0 env {PY} scripts/push_test.py --server-read",  # W189.5, read-only, COUNTS ONLY: cells whose ledger rows of the last 48 h carry game_decision (rows, priced, latest time); no price, no outcome. Run after a PM_GAME_PATH switch is on
    "proof_scoreboard_read": f"systemd-run --scope -q -p MemoryMax=400M -p MemorySwapMax=0 env {PY} scripts/proof_scoreboard.py",  # W170.2, read-only, PROOF P1-P3 table
    "exec_backfill_pull_prints": f"systemd-run --scope -q -p MemoryMax=150M -p MemorySwapMax=0 env {PY} scripts/archive_dense_capture.py --mode history --max-seconds 700",  # W169.5, TO RUN outside 16Z-04Z, resumable (rerun until "left": 0): public prints per ticker of every order-stream and ledger market, decision window only, <=8 req/s, writes exp_output/TRADE_PRINTS/history + _covered.jsonl; not a cron, installs nothing
    "conviction_board_read": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env {PY} scripts/conviction_board.py --box",  # SW-12 12-23 (EL-01), read-only, EXPLORATORY: ranks settled shadow rows by conviction; rows a frozen test could own are dropped before their result is used. Run outside 16Z-04Z
    "desk_explore_how_read": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env {PY} scripts/desk_explore.py DESK-HOW --stdout-only",  # W167.6: paired placement replay (EXPLORATORY), read-only; frozen populations dropped before routing; prints the round table
    "desk_explore_when_read": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env {PY} scripts/desk_explore.py DESK-WHEN --stdout-only",  # W168.3: paired timing replay (EXPLORATORY), read-only; frozen populations dropped before routing
    "desk_explore_what_read": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env {PY} scripts/desk_explore.py DESK-WHAT --stdout-only",  # W168.3: paired market-selection replay (EXPLORATORY), read-only; frozen populations dropped before routing
    "arm_funnel_read": f"{PY} scripts/arm_funnel_read.py",  # W138.1 B-147, read-only: slate -> router -> arm -> order -> fill -> settled per sport x family x arm, skip reasons classed a/b/c/d
    "nhl_order_stream_by_leaf": f"systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env {PY} scripts/nhl_order_stream_by_leaf.py",  # W159.2, read-only, COUNTS ONLY: NHL arm events per leaf x arm x event vs the v1 map and the NHL routing v2 draft (12_EXPLORATORY/nhl_routing_v2); marks orders whose arm came from a filter split; streams orders.jsonl, writes nothing. TO RUN outside 16Z-04Z
    "archive_access_probe": "git ls-remote https://github.com/eignacio1/sports-intel-archive HEAD; echo probe_exit=$?",  # SW-11 12-21: can the box's existing git credential read the archive? read-only, seconds; decides whether a new token is needed
    "demo_book_funnel_read": f"systemd-run --scope -q -p MemoryMax=90M -p MemorySwapMax=0 env {PY} scripts/demo_book_funnel_read.py",  # W162.4, read-only, TO RUN after 04Z on 2026-12-18: per night since the DEMO_BOOK_PRICING flip (derived from the logs): demo-book orders, refused, demo_book_empty, demo_book_read_failed, filled orders, fill rows, taker share (authenticated demo GET /portfolio/fills joined on order_id); COUNTS ONLY, no price / outcome / settlement / P&L column; PREREG draft 12_EXPLORATORY/demo_pricing/PREREG_DRAFT_DEMO_BOOK_EXEC_1.md
    "demo_cross_read": f"systemd-run --scope -q -p MemoryMax=90M -p MemorySwapMax=0 env {PY} scripts/demo_cross_read.py",  # W163.3, read-only, TO RUN after 04Z: demo-book order BOOK STATES per arm family (spread ticks, own / far touch size, distance of our price from the touch, breakeven edge = half-spread + taker fee) + resting vs taker fills per order (authenticated demo GET /portfolio/fills joined on order_id) + the DERIVED E1-per-week projection under DEMO_BOOK_CROSSING=edge; no outcome / settlement / price-after / P&L / model probability
    "e1_restated_read": f"systemd-run --scope -q -p MemoryMax=90M -p MemorySwapMax=0 env {PY} scripts/e1_restated_read.py",  # W157.3 GG-2073, read-only, TO RUN after 04Z: E1 per book x day since 11-06 from the DEMO orders + fills endpoints (authenticated; horizon printed), taker share; the earned leaf's taker orders and the demo book NOW vs the production taker price; prints one E1_JSON line; counts and prices only (no settlement / outcome / P&L)
    "order_attribution_read": f"{PY} scripts/order_attribution_read.py",  # W153.2, read-only: per day x sport x family x arm x placement: orders sent / filled / cancelled / ended and the non-fills' distance from the touch + cancel delay; counts only, joins no settlement / close / markout / won
    "slate_gap_read": f"{PY} scripts/slate_gap_read.py --list",  # W144.2 GG-2031, read-only: archive games with no arm-order event, per game and cause (before_router_log / shadow_row_no_arm_event / named outages / unknown)
    "fill_join_read": f"{PY} scripts/fill_join_read.py",  # W131.3 B-136, read-only: E1/E2/E3 per book from EVERY post-epoch demo order (fills + settlements paged once, joined by order_id)
    "placement_brief_read": f"{PY} scripts/placement_brief_read.py",  # W141.5 B-159, read-only: unfilled-order distance to the traded price, crossing / +1-2 tick counterfactuals and the H-EXEC-5 rule per sport x arm x hours (<58KB)
    "exec_fills_export": f"{PY} scripts/exec_fills_export.py",  # W137.5, read-only: per-fill rows (frozen H-EXEC-4 fields, no ids) for forward fills since 11-20T20Z
    "ab_read": f"{PY} scripts/ab_read.py",  # W145.2 B-142, read-only: placement A/B by ab_arm (PREREG_W144_3_AB s2); "no A/B yet" until a switch is recorded; refuses on a T_switch conflict
    "look_3_cut": f"{PY} scripts/look_3_cut.py",  # W145.2 B-142, read-only: exec_fills_export's rows cut to orders placed before T_switch (H-EXEC-4 Look 3 onward); refuses on a T_switch conflict
    "exec_fills_count_read": f"{PY} scripts/exec_fills_count_read.py",  # W150.3, read-only, COUNTS and bytes only (no outcome column): rows / row_bytes of the H-EXEC-4 export and its page plan; says which export the Look runs; run outside 16Z-04Z
    "exec_fills_export_paged": f"{PY} scripts/exec_fills_export_paged.py",  # W150.3, read-only: exec_fills_export's rows split by fill_ts into pages under the bridge cap; PAGE 1 (the allowlist takes no arguments)
    "look_3_count_read": f"{PY} scripts/look_3_count_read.py",  # W151.2 B-201, read-only, COUNTS and bytes only (no outcome column): rows / row_bytes of the Look 3 cut, its page plan, the D14 earned_leaf_taker drop count, and which task the look runs; run outside 16Z-04Z
    "look_3_cut_paged_p1": f"{PY} scripts/look_3_cut_paged.py --page 1",  # W151.2 B-201, read-only: look_3_cut's rows (same cut function) as page 1 of N under the bridge cap; every page prints plan_sha + total_rows; a page past N prints "page_exists": false
    "look_3_cut_paged_p2": f"{PY} scripts/look_3_cut_paged.py --page 2",  # W151.2 B-201, read-only: look_3_cut's rows (same cut function) as page 2 of N under the bridge cap; every page prints plan_sha + total_rows; a page past N prints "page_exists": false
    "look_3_cut_paged_p3": f"{PY} scripts/look_3_cut_paged.py --page 3",  # W151.2 B-201, read-only: look_3_cut's rows (same cut function) as page 3 of N under the bridge cap; every page prints plan_sha + total_rows; a page past N prints "page_exists": false
    "look_3_cut_paged_p4": f"{PY} scripts/look_3_cut_paged.py --page 4",  # W151.2 B-201, read-only: look_3_cut's rows (same cut function) as page 4 of N under the bridge cap; every page prints plan_sha + total_rows; a page past N prints "page_exists": false
    "state_of_the_bot_read": f"{PY} scripts/state_of_the_bot.py",  # W130.5 Part C, read-only: the one-page state of what runs (arms, demo orders, fills, D6, installs pending, red signals)
    "profit_bands_read": f"{PY} scripts/profit_bands_read.py",  # W145.1 B-179, read-only apart from exp_output/PROFIT_BANDS/result.json: banded, regression-backed profit (loose / middle / strict) on pre-11-12 rows; D6 reads its result file
    "leaf_map_forward_read": f"{PY} scripts/leaf_map_forward_read.py",  # W145.4, read-only: LEAF-MAP-FWD forward scorer (counts below n, first looks at n)
    "earned_leaf_read": f"{PY} scripts/earned_leaf_read.py",  # W146.1 B-185 / B-186, read-only: the first earned leaf's mirrored decay watch, closing-line value and capacity band; streams NFL spread rows only, reports its own peak RSS
    "earned_leaf_stress_read": f"{PY} scripts/earned_leaf_stress_read.py",  # W148.4 PROOF P3, read-only and DESCRIPTIVE (not a test): what the earned leaf's +0.0750 rests on (leave-one-week/team-out, price bin, home/away, move size, top-5 share) and same-rule placebos on rows the look did not use; streams NFL/NBA/NHL settled ledgers twice, <= 60 MB, run outside 16Z-04Z
    "closing_line_read": f"{PY} scripts/closing_line_read.py",  # W147.3 GG-2058, read-only: the earned leaf's ARCHIVE closing line (last price-archive mid before kickoff) beside the frozen not-measurable one; coverage first, streams .gz days, peak RSS reported
    "forward_counts_read": f"systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env {PY} scripts/forward_counts_read.py",  # W156 power ledger, read-only, COUNTS ONLY (games per sport x market_type since each forward start, trailing-14-day rate): never a price, probability or outcome value (rule 3); streams the settled ledgers once, peak RSS printed. Filed by the window, TO RUN after 04Z
    # W162.1: engine acceptance of the market anchor (W161.2), one sport per request, REPORT ONLY. Writes only exp_output/BOARD_ANCHOR/. Heavy: outside 16Z-04Z.
    # MemoryMax is a cap set from the stand-in run's 466 MB (it cached every archive day); acceptance now clears the day cache, first box peak (maxrss_mb in the output) sets the real number.
    "board_anchor_accept_nba": f"systemd-run --scope -q -p MemoryMax=400M -p MemorySwapMax=0 env {PY} 12_EXPLORATORY/board_anchor/run_accept.py nba",
    "board_anchor_accept_nfl": f"systemd-run --scope -q -p MemoryMax=400M -p MemorySwapMax=0 env {PY} 12_EXPLORATORY/board_anchor/run_accept.py nfl",
    "board_anchor_accept_nhl": f"systemd-run --scope -q -p MemoryMax=400M -p MemorySwapMax=0 env {PY} 12_EXPLORATORY/board_anchor/run_accept.py nhl",  # W166.5: NHL engine (frozen fit) vs the anchored generic stand-in vs mid vs raw on held-out alt spreads / totals / team totals; archived NHL games tipping before 2026-12-14 (H-POOLED-1's NHL_PUCK_LINE x MODEL_FADE start there). RESUMABLE: prints STATUS: INCOMPLETE under the 900 s limit; request again until STATUS: COMPLETE. Report only
    "pooled_1_counts_read": f"systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env {PY} scripts/pooled_1_look.py --counts",  # W155.3 H-POOLED-1, read-only, COUNTS ONLY (games, positions per family, the next look's n and date): no outcome number is computed in this mode, safe any time. The look mode (`--look`) is NOT allowlisted: a window task on a look date, written once. Streams the settled ledgers once; filed by the window
    # Amendment 1 (operator 12-23 09:12 PT): the look itself. The script refuses before its date or n, and refuses a second read; the
    # look file goes to exp_output on the box and the window commits it to 12_EXPLORATORY/pooled_forward_1/looks/.
    "pooled_1_look_read": f"systemd-run --scope -q -p MemoryMax=150M -p MemorySwapMax=0 env {PY} scripts/pooled_1_look.py --look --looks-dir exp_output/POOLED_1/looks",
    "pooled_1_sd_read": f"systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env {PY} scripts/pooled_1_sd_read.py",  # W156.2 GG-2076, read-only: equal-weight per-game sd of H-POOLED-1's statistic on admissible PRE-CUT games only (rows at/after 2026-11-12T00:25Z, NFL 10-28, dropped unread), implied n_max, in-sample / held-out labelled; streams the settled ledgers once, peak RSS printed. Heavy: the window runs it one at a time outside 16Z-04Z, by 12-12
    "clv_family_read": f"systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env {PY} scripts/clv_family_read.py",  # W154.4 B-198(b), read-only: archive closing-line value per family x arm on rows BEFORE 2026-11-12 only (NFL, MLB; NBA/NHL need a rule-3 ruling), labelled in-sample / held-out to the v1 map; coverage first, streams, peak RSS <= 60 MB. Filed by the window, not by W154.4
    "leaf_key_fav_read": f"systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env {PY} scripts/leaf_key_fav_read.py",  # W146.6, read-only apart from exp_output/LEAF_KEY_FAV/result.json: favoured-side leaf key, pre-cut look-back + LEAF-KEY-FAV-FWD counts (first looks only at judged n); peak RSS printed
    "leaf_map_v2_forward_read": f"{PY} scripts/leaf_map_v2_forward_read.py",  # W146.2, read-only (writes only exp_output/LEAF_MAP_V2_FWD/result.json): LEAF-MAP-V2-FWD scorer, arm table + T-A / T-E (counts below n, first looks at n; output bounded)
    # W164.3: overnight props collection (public Kalshi GETs, writes only 12_EXPLORATORY/props_collect/out). The key STARTS one detached systemd unit (MemoryMax 250M, nice 10, own flock, chunks <= 55 min that resume, stops at 16Z) and prints its status; run it again to see progress. Refuses to start 16Z-04Z.
    "props_collect_nfl_2025": f"{PY} scripts/props_collect_launch.py launch nfl_2025",
    "props_collect_nba_2025_26": f"{PY} scripts/props_collect_launch.py launch nba_2025_26",
    # W164.3: re-score 163.2 on the collected cache (selection 2025 weeks 1-9, scored on the rest before the floor). Read-only: refuses until the collection reports done. Run once.
    "props_score_nfl": f"systemd-run --scope -q -p MemoryMax=450M -p MemorySwapMax=0 nice -n 10 env {PY} 12_EXPLORATORY/props_collect/score.py",
    # W166.4: NBA props scored on what props_collect_nba_2025_26 has collected (2025-26 + 2026-27 to date). Selection on the earlier dates, scoring on the later; generic columns always, engine columns on the games that have engine inputs (2025-26; none after the 2026-11-06 floor). Read-only, REPORT ONLY: prints PARTIAL while the collection is not done. --engine-deadline-s 600 keeps the key inside the 900 s timeout; engine columns are cached per game in out/ so a rerun resumes (it says how many games it deferred).
    "props_score_nba": f"systemd-run --scope -q -p MemoryMax=450M -p MemorySwapMax=0 nice -n 10 env {PY} 12_EXPLORATORY/props_collect/score_nba.py --engine-deadline-s 600",
    # W166.4: build the NBA engine inputs once (nba_inputs.load: ~1 min locally, which is why it is NOT inside the score key). STARTS one detached unit (MemoryMax 600M, nice 10) and returns; run props_score_nba after it finishes (out/inputs.pkl). Read-only on the NBA store, writes only 12_EXPLORATORY/props_collect/out.
    "props_build_inputs_nba": f"systemd-run -q --collect --unit=props-build-inputs-nba -p MemoryMax=600M -p MemorySwapMax=0 -p WorkingDirectory=$(pwd) nice -n 10 env {PY} 12_EXPLORATORY/props_collect/build_inputs_nba.py",
    # W162.2 (props / parlays scored admissibly; public Kalshi reads only, writes only 12_EXPLORATORY/props_parlays/out (gitignored, fenced); run outside 16Z-04Z, it makes ~30 calls a game)
    "props_parlays_coverage_read": f"systemd-run --scope -q -p MemoryMax=700M -p MemorySwapMax=0 env {PY} 12_EXPLORATORY/props_parlays/run.py coverage --sports nba nfl nhl --nba-raw auto --budget-s 3300 --cache 12_EXPLORATORY/props_parlays/out --out 12_EXPLORATORY/props_parlays/out/coverage.json",  # counts only: admissible games with prop ladders quoted at tip - 1 h, per sport and family; reads no outcome value
    "props_parlays_score_read": f"systemd-run --scope -q -p MemoryMax=700M -p MemorySwapMax=0 env {PY} 12_EXPLORATORY/props_parlays/run.py score --sports nba nfl --nba-raw auto --combos --pages 60 --sample 400 --deadline-s 720 --cache 12_EXPLORATORY/props_parlays/out --out 12_EXPLORATORY/props_parlays/out/score.json",  # W165.3: --deadline-s 720 = the whole run under the 900 s box timeout (3300 ran into it: exit 124); every phase checkpoints to the cache, so a rerun resumes and says STATUS: INCOMPLETE / COMPLETE. REPORT ONLY, no verdict: stand-in vs the prop's own mid, and the engine columns when the box's NBA inputs load; then the KXMVE combo survey (60 pages, 400 ever-traded combos) scored against the last trade price; reuses the coverage cache
    # W169.3 (GG-2166): run the NBA current-season refresh now (the 12:33 / 15:46Z cron's command, same flock): sportsdataverse release assets on github.com (DATA_SOURCES id "github"). Writes only exp_output/NBA_EVENTS/current. Then lists the raw history dirs the draws producer loads.
    "nba_current_season_refresh": f"flock -n /tmp/nba_engine_live.lock systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env {PY} -m prediction_market_bot.c1_signal_ingestion.nba_current_season; rc=$?; ls exp_output/NBA_EVENTS/raw/schedule exp_output/NBA_EVENTS/raw/espn_schedule exp_output/NBA_EVENTS/raw/team_box | head -60; exit $rc",
    "board_draws_nba_dry": f"systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env {PY} scripts/board_draws_produce.py --sport nba --dry-run --next-slate",  # W161.3, measures only: W165.3 --next-slate: builds the next calendar slate's NBA games at now (any hour), measures bytes in a scratch dir, writes nothing to any store; prints one JSON line (games, skips by reason, seconds, peak RSS, bytes). TO RUN outside 16Z-04Z, one request per push
    "board_draws_nhl_dry": f"systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env {PY} scripts/board_draws_produce.py --sport nhl --dry-run --next-slate",  # W161.3, measures only: W165.3 --next-slate: builds the next calendar slate's NHL games at now (any hour), measures bytes in a scratch dir, writes nothing to any store; prints one JSON line (games, skips by reason, seconds, peak RSS, bytes). TO RUN outside 16Z-04Z, one request per push
    "nhl_team_form_box_check": f"systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env {PY} scripts/nhl_team_form_box_check.py",  # W179.3, read-only: does the box hold what PM_NHL_TEAM_FORM reads (store files, skater values, Muse nhl:injuries) and the next slate's shifts; one JSON line, no score, writes nothing; ~150 MB. TO RUN outside 16Z-04Z
    "board_draws_nfl_dry": f"systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env {PY} scripts/board_draws_produce.py --sport nfl --dry-run --next-slate",  # W161.3, measures only: W165.3 --next-slate: builds the next calendar slate's NFL games at now (any hour), measures bytes in a scratch dir, writes nothing to any store; prints one JSON line (games, skips by reason, seconds, peak RSS, bytes). TO RUN outside 16Z-04Z, one request per push
    "box_keys_smoke": f"{PY} scripts/box_keys_smoke.py",  # W165.3 stretch, read-only: each key the 04Z chain depends on, run 25 s under its own command; prints exit code + bytes + seconds per key (124 = alive at the cut, 137 = OOM-killed, 255 / 1 = dead)
    # SW-12 12-25: the approved price switches measured before they are turned on. Same dry run: scratch dir, no store, no order, one JSON line with peak RSS.
    "board_draws_nba_switch_dry": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_NBA_WHO_PLAYS=on PM_NBA_SEASON_SHIFTS=on {PY} scripts/board_draws_produce.py --sport nba --dry-run --next-slate",
    "nba_injury_feed_probe": f"systemd-run --scope -q -p MemoryMax=150M -p MemorySwapMax=0 env {PY} scripts/nba_injury_feed_probe.py",  # SW-12 12-25, read-only, writes nothing: can the box read today's NBA injury report (max 5 plain GETs), and which days it holds
    "board_draws_stamps_read": f"systemd-run --scope -q -p MemoryMax=100M -p MemorySwapMax=0 env {PY} scripts/board_draws_stamps_read.py",  # SW-12 12-25, read-only: which price switches each saved game was built with; no draw, no outcome
    # SW-12 12-25: the Wave 180 switches Earl approved 11:13 PT, measured before each is turned on (scratch dir, no store, no order, one JSON line with peak RSS).
    "board_draws_nhl_players_dry": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_NHL_TEAM_FORM=on PM_NHL_PLAYER_DRAWS=1 PM_NHL_PLAYER_USAGE=1 {PY} scripts/board_draws_produce.py --sport nhl --dry-run --next-slate",
    "board_draws_nfl_w180_dry": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_NFL_PLAYER_USAGE=on PM_NFL_SIM_V4=on PM_NFL_GAME_RATING=1 {PY} scripts/board_draws_produce.py --sport nfl --dry-run --next-slate",
    "board_facts_nba_dry": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_BOARD_CHALLENGER=on PM_BOARD_PROP_SHAPES=on PM_BOARD_FACTS=on PM_PROPS_CONTEXT=on {PY} scripts/run_board_challenger.py --board --sport nba --draws-root exp_output/BOARD_DRAWS --out /tmp/board_facts_dry_nba.jsonl",  # SW-12 12-25: facts on the challenge step, rows to /tmp only; all stored slates, so the peak is an upper bound
    "board_facts_nfl_dry": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_BOARD_CHALLENGER=on PM_BOARD_PROP_SHAPES=on PM_BOARD_FACTS=on PM_PROPS_CONTEXT=on {PY} scripts/run_board_challenger.py --board --sport nfl --draws-root exp_output/BOARD_DRAWS --out /tmp/board_facts_dry_nfl.jsonl",  # SW-12 12-25: facts on the challenge step, rows to /tmp only; all stored slates, so the peak is an upper bound
    "board_facts_nhl_dry": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_BOARD_CHALLENGER=on PM_BOARD_PROP_SHAPES=on PM_BOARD_FACTS=on PM_PROPS_CONTEXT=on {PY} scripts/run_board_challenger.py --board --sport nhl --draws-root exp_output/BOARD_DRAWS --out /tmp/board_facts_dry_nhl.jsonl",  # SW-12 12-25: facts on the challenge step, rows to /tmp only; all stored slates, so the peak is an upper bound
    "board_draws_nhl_switch_dry": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_NHL_TEAM_FORM=on {PY} scripts/board_draws_produce.py --sport nhl --dry-run --next-slate",
    "board_draws_scratch_run": f"systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env {PY} scripts/board_draws_produce.py --sport nba --root exp_output/BOARD_DRAWS_SCRATCH --prune",  # W161.3: writes the NBA slate to the SCRATCH store only (exp_output/BOARD_DRAWS_SCRATCH, never the real draws root); TO RUN outside 16Z-04Z
    "board_draws_scratch_challenger": f"systemd-run --scope -q -p MemoryMax=200M -p MemorySwapMax=0 env PM_BOARD_CHALLENGER=on PM_BOARD_PROP_SHAPES=on {PY} scripts/run_board_challenger.py --board --sport nba --draws-root exp_output/BOARD_DRAWS_SCRATCH --out exp_output/BOARD_DRAWS_SCRATCH/BOARD_CHALLENGER_SCRATCH.jsonl",  # W161.3: board-mode challenger over the scratch store into a SCRATCH ledger (not exp_output/BOARD_CHALLENGER); needs board_draws_scratch_run first; prints rows and peak RSS. W166.1: PM_BOARD_PROP_SHAPES=on, so prop rows carry prop_shape/_evidence/_route/_status and the summary line has prop_rows by sport|stat|shape|route
    "board_draws_nhl_scratch_run": f"systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env {PY} scripts/board_draws_produce.py --sport nhl --root exp_output/BOARD_DRAWS_SCRATCH_NHL --next-slate --prune",  # W166.5: the next NHL slate's draws into a SCRATCH store (exp_output/BOARD_DRAWS_SCRATCH_NHL, never the real draws root); prints the one JSON summary line. TO RUN outside 16Z-04Z
    "board_draws_nhl_scratch_challenger": f"systemd-run --scope -q -p MemoryMax=200M -p MemorySwapMax=0 env PM_BOARD_CHALLENGER=on {PY} scripts/run_board_challenger.py --board --sport nhl --draws-root exp_output/BOARD_DRAWS_SCRATCH_NHL --out exp_output/BOARD_DRAWS_SCRATCH_NHL/BOARD_CHALLENGER_SCRATCH.jsonl",  # W166.5: board-mode challenger over the NHL scratch store into a SCRATCH ledger; needs board_draws_nhl_scratch_run first. Orders nothing, Kelly 0
    "board_draws_nhl_scratch_read": f"systemd-run --scope -q -p MemoryMax=100M -p MemorySwapMax=0 env {PY} scripts/board_challenger_family_read.py --ledger exp_output/BOARD_DRAWS_SCRATCH_NHL/BOARD_CHALLENGER_SCRATCH.jsonl --last-run --draws-root exp_output/BOARD_DRAWS_SCRATCH_NHL --sport nhl",  # W166.5: COUNTS ONLY per family of the newest scratch run: rows, engine-priced, unpriced by reason, anchor status, engine route side. Reads no outcome
    "board_ledger_settle_run": f"systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env {PY} scripts/board_ledger_settle.py --run",  # W168.2: appends settled copies of board challenger rows (Kalshi public results) beside the ledger; never edits the logged ledger; sealed H-POOLED-1 spread / puck line results are not requested; prints counts only
    "board_ledger_settle_read": f"systemd-run --scope -q -p MemoryMax=100M -p MemorySwapMax=0 env {PY} scripts/board_ledger_settle.py --counts",  # W168.2: COUNTS ONLY logged / settled / unsettled / sealed per sport and series; no outcome printed
    "board_forward_score_read": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env {PY} 12_EXPLORATORY/board_forward/forward_score.py",  # W168.2, read-only, REPORT ONLY: engine vs generic vs mid on settled logged rows; sealed rows dropped; needs board_ledger_settle_run first
    "d6_read": f"{PY} scripts/d6_read.py",  # W114.2 B-090, read-only: D6 counted against the box's real logs
    "map_arm_contamination_read": f"{PY} scripts/map_arm_contamination_read.py",  # W147.2, read-only, writes nothing: candidate rows whose logged arm differs from the frozen map arm, per candidate
    "map_leaf_cause_read": f"{PY} scripts/map_leaf_cause_read.py",  # W149.3, read-only, counts only (no score, no LOOKS.json): WHY each candidate leaf id is not in its frozen map artifact, by cause; streams the shadow rows once, run outside 16Z-04Z
    "candidate_arms_read": f"{PY} scripts/candidate_arms_read.py",  # W120.2, read-only: shadow rows carrying candidate-map arms, per sport
    "d6_trace_read": f"{PY} scripts/d6_trace_read.py",  # W115.3 B-091, read-only: one game per sport through the seven layers
    # SW-9 2026-11-18: the last healthcheck run's FAIL / WARN lines (read-only). A RED budget refused an approved install (Hard
    # Rule 14) and no read task showed which check failed.
    # SW-12 12-23: the leftover .env copy that keeps the health check RED. check prints names only; remove deletes that one file, only if .env holds all of it.
    "env_bak_check": f"{PY} scripts/ops/env_bak.py check",
    "env_bak_remove": f"{PY} scripts/ops/env_bak.py remove",
    "kalshi_hosts_read": f"{PY} scripts/kalshi_hosts_read.py",  # GG-2206, read-only public GETs: each Kalshi address, old and new, its answer and whether the same market reads the same
    "health_read": "awk '/^=== VPS Health Check/{buf=\"\"} {buf=buf $0 \"\\n\"} END{printf \"%s\", buf}' logs/health.log | grep -E '^(=== |\\[FAIL\\]|\\[WARN\\])'",
    # W117.3: run the healthcheck exactly as its cron line does (same env export, appends to logs/health.log), then print the run's lines.
    # Not read-only in the strict sense: it appends one run to logs/health.log, which is what the cron does every day.
    "health_rerun": "export $(grep -v '^#' .env | xargs); bash deploy/healthcheck.sh >> logs/health.log 2>&1; "
                    "awk '/^=== VPS Health Check/{buf=\"\"} {buf=buf $0 \"\\n\"} END{printf \"%s\", buf}' logs/health.log | grep -E '^(=== |\\[FAIL\\]|\\[WARN\\])'",
    "disk_read": f"{PY} scripts/disk_read.py",  # W118.4 B-102, read-only: df, 25 largest dirs, logs/ + exp_output/ sizes, journald, 7-day growth
    # SW-12 12-29, read-only: name, size and short hash of every price file, to prove the server holds what the Mac holds before the Mac copy goes
    "price_archive_hash_read": "cd exp_output/PRICE_ARCHIVE && for f in *; do [ -f \"$f\" ] && echo \"$(nice -n 19 sha256sum \"$f\" | cut -c1-16) $(stat -c %s \"$f\") $f\"; done",
    "state_sizes_read": f"{PY} scripts/state_sizes_read.py",  # W141.6 B-149, read-only: size + age of the non-ledger JSON/parquet/CSV state files recurring readers load whole; dirs with many small files
    "deploy_truth_read": "git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check",
    "capture_install": f"{PY} scripts/thin_capture_install.py install",
    "capture_readback": f"{PY} scripts/thin_capture_install.py readback",
    "thin_depth_stats": f"{PY} 12_EXPLORATORY/thin_markets/depth_stats.py",
    # W83.1: weekly NFL source-card capture (install is budget-gated; run = one-off backfill of this week's state)
    "source_capture_install": f"{PY} scripts/source_capture_install.py install",
    "source_capture_readback": f"{PY} scripts/source_capture_install.py readback",
    "source_capture_run": f"{PY} scripts/source_capture_nfl.py --log logs/source_capture_cron.log",
    "source_capture_uninstall": f"{PY} scripts/source_capture_install.py uninstall",
    "capture_uninstall": f"{PY} scripts/thin_capture_install.py uninstall",
    # W107.2 B-060: prepared news-lag burst capture. NOT RUN until the operator approves news_burst_capture_install by name.
    "news_burst_capture_install": f"{PY} scripts/news_burst_capture_install.py install",
    "news_burst_capture_readback": f"{PY} scripts/news_burst_capture_install.py readback",
    "news_burst_capture_uninstall": f"{PY} scripts/news_burst_capture_install.py uninstall",
    # W92.1: NBA/NHL price-archiver cron lines (install is budget-gated, backs up the crontab first)
    "archive_cron_install": f"{PY} scripts/archive_cron_install.py install",
    "archive_cron_readback": f"{PY} scripts/archive_cron_install.py readback",
    "archive_cron_uninstall": f"{PY} scripts/archive_cron_install.py uninstall",
    # W95.1: NBA engine (EXP-044 v1 + EXP-044b v2) refresh + runner cron lines (install is budget-gated)
    "nba_engine_cron_install": f"{PY} scripts/nba_engine_cron_install.py install",
    "nba_engine_cron_readback": f"{PY} scripts/nba_engine_cron_install.py readback",
    "nba_engine_cron_uninstall": f"{PY} scripts/nba_engine_cron_install.py uninstall",
    # W97.1: NBA engine v3 (EXP-044c) runner cron line (install is budget-gated)
    "nba_engine_v3_cron_install": f"{PY} scripts/nba_engine_v3_cron_install.py install",
    "nba_engine_v3_cron_readback": f"{PY} scripts/nba_engine_v3_cron_install.py readback",
    "nba_engine_v3_cron_uninstall": f"{PY} scripts/nba_engine_v3_cron_install.py uninstall",
    "nba_engine_catchup_install": f"{PY} scripts/nba_engine_catchup_install.py install",
    "nba_engine_catchup_readback": f"{PY} scripts/nba_engine_catchup_install.py readback",
    "nba_engine_catchup_uninstall": f"{PY} scripts/nba_engine_catchup_install.py uninstall",
    # W98.3: picks-sheet builder cron line (B-026; install is budget-gated, backs up the crontab first)
    "picks_sheet_cron_install": f"{PY} scripts/picks_sheet_cron_install.py install",
    "picks_sheet_cron_readback": f"{PY} scripts/picks_sheet_cron_install.py readback",
    "picks_sheet_cron_uninstall": f"{PY} scripts/picks_sheet_cron_install.py uninstall",
    # W105.5 / B-054: ride/fade board cron line (decisions logged; orders OFF). Install is budget-gated, backs up the crontab first. NOT run without the operator's named approval.
    "ride_board_install": f"{PY} scripts/ride_board_install.py install",
    # W109.5: dashboard MemoryMax 128M -> 384M via systemd drop-in (cgroup hit its cap 5082x; /api/data build peaks ~260 MB). NOT run without the operator's named approval.
    "dashboard_memmax_install": f"{PY} scripts/dashboard_memmax_install.py install",
    # W109.3 / B-070 (EXP-047): NBA engine props SHADOW cron line (evaluate-and-log only). Budget-gated, backs up the crontab first. NOT run without the operator's named approval.
    "nba_engine_props_shadow_install": f"{PY} scripts/nba_engine_props_shadow_install.py install",
    "nba_engine_props_shadow_readback": f"{PY} scripts/nba_engine_props_shadow_install.py readback",
    "nba_engine_props_shadow_uninstall": f"{PY} scripts/nba_engine_props_shadow_install.py uninstall",
    # W185.1 EXP-NBAREST-001: declared resting NO orders scored on real trades. No order. install needs the operator's approval by name
    "resting_forward_run": f"systemd-run --scope -q -p MemoryMax=100M -p MemorySwapMax=0 env {PY} scripts/resting_forward.py --run",
    "resting_forward_read": f"systemd-run --scope -q -p MemoryMax=100M -p MemorySwapMax=0 env {PY} scripts/resting_forward.py --read",
    "resting_forward_install": f"{PY} scripts/resting_forward_install.py install",
    "resting_forward_readback": f"{PY} scripts/resting_forward_install.py readback",
    "resting_forward_uninstall": f"{PY} scripts/resting_forward_install.py uninstall",
    "props_arm_orders_install": f"{PY} scripts/props_arm_orders_install.py install",
    "engine_orders_replay_read": f"systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env {PY} scripts/engine_orders_replay.py",  # W167.1, read-only, COUNTS ONLY (no outcome field): re-routes logged board challenger rows per sport x family x arm
    "engine_arm_orders_install": f"{PY} scripts/engine_arm_orders_install.py install",  # W167.1, operator approved by name (DECISION_LOG 2026-12-22); the window runs it
    "engine_arm_orders_uninstall": f"{PY} scripts/engine_arm_orders_install.py uninstall",
    "engine_arm_orders_install_readback": f"{PY} scripts/engine_arm_orders_install.py readback",
    "engine_arm_orders_read": f"systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env {PY} scripts/run_engine_arm_orders.py --readback",  # W167.1, read-only: event and skip-reason counts of logs/engine_arm_orders/orders.jsonl
    "engine_orders_score_read": f"systemd-run --scope -q -p MemoryMax=200M -p MemorySwapMax=0 env {PY} scripts/engine_orders_score.py",  # W167.1, read-only demo GETs: E1 / E3 counts per family x arm; net, z and verdict only for a look that has opened (PREREG section 3)
    "props_arm_orders_readback": f"{PY} scripts/props_arm_orders_install.py readback",
    "props_arm_orders_uninstall": f"{PY} scripts/props_arm_orders_install.py uninstall",
    # W167.2 (H-PROPS-SHAPE-1): shape-priced props demo orders. Install approved by name 2026-12-21 16:56 PT; the window runs it. The read is counts only, no venue call.
    "props_shape_orders_install": f"{PY} scripts/props_shape_orders_install.py install",
    "props_shape_orders_readback": f"{PY} scripts/props_shape_orders_install.py readback",
    "props_shape_orders_uninstall": f"{PY} scripts/props_shape_orders_install.py uninstall",
    "props_shape_orders_read": f"{PY} scripts/run_props_shape_orders.py --read",
    "scorer_rest_install": f"{PY} scripts/scorer_rest_install.py install",
    "scorer_rest_readback": f"{PY} scripts/scorer_rest_install.py readback",
    "scorer_rest_uninstall": f"{PY} scripts/scorer_rest_install.py uninstall",
    "scorer_rest_read": f"{PY} scripts/run_scorer_rest_orders.py --read",
    "props_arm_orders_counts_read": f"systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env {PY} scripts/props_arm_orders_read.py --counts",  # W156.5, read-only, COUNTS AND PRICES ONLY (rule 3; no settlement, no P&L): placed / filled / cancelled per day per prop cell since 12-04, taker share, price source. Streams the order and cancel logs, pages demo fills keeping only our ids; peak RSS printed. Run outside 16Z-04Z; filed by the window
    "props_arm_orders_dry": "export $(grep -v '^#' .env | xargs) && export $(grep -sv '^#' deploy/demo_fill.env | xargs) && PROPS_ARM_ORDERS=dry " + f"{PY} scripts/run_props_arm_orders.py",
    # W127.3 Part C (B-024): NBA same-game combo shadow cron. NOT RUN until the operator approves nba_combo_shadow_install by name.
    # W168.1: the daily producer + challenger line. The window runs the install (operator approved board_engines_install 12-21 18:36 PT).
    "board_engines_install": f"{PY} scripts/board_engines_install.py install",
    "board_engines_install_readback": f"{PY} scripts/board_engines_install.py readback",
    # W177.1: one by-hand late pass with the switch on. Needs draws built with PM_NBA_WHO_PLAYS=on (else it prints no_inputs_file). No orders.
    "board_nba_late_reprice_run": f"systemd-run --scope -q -p MemoryMax=150M -p MemorySwapMax=0 env PM_NBA_WHO_PLAYS=on PM_NBA_SEASON_SHIFTS=on PM_MUSE_SNAPSHOT_VENDOR=on PM_MUSE_SNAPSHOT_FAMILIES=nba:lineups PM_BOARD_CHALLENGER=on PM_BOARD_PROP_SHAPES=on {PY} scripts/run_nba_late_reprice.py",
    # W178.4: the late re-price (its own install, W177.1 shipped none) and the nightly score vs Kalshi. Both NOT RUN until the operator approves the *_install task by name.
    "nba_late_reprice_install": f"{PY} scripts/w178_4_cron_install.py late install",
    "nba_late_reprice_install_readback": f"{PY} scripts/w178_4_cron_install.py late readback",
    "nba_late_reprice_uninstall": f"{PY} scripts/w178_4_cron_install.py late uninstall",
    "engine_vs_kalshi_nightly_install": f"{PY} scripts/w178_4_cron_install.py score install",
    "engine_vs_kalshi_nightly_install_readback": f"{PY} scripts/w178_4_cron_install.py score readback",
    "engine_vs_kalshi_nightly_uninstall": f"{PY} scripts/w178_4_cron_install.py score uninstall",
    "engine_vs_kalshi_nightly_run": f"systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env PM_NBA_WHO_PLAYS=on {PY} scripts/engine_vs_kalshi_nightly.py",  # one by-hand pass; reads settled box scores, writes only its own two files
    "board_engines_read": f"{PY} scripts/run_board_engines.py --read",  # rows per sport per slate per step from the run log; reads no outcome
    # W187.3: hockey's late re-price when the goalie is named. NOT RUN until the operator approves nhl_late_reprice_install by name. No orders.
    "nhl_late_reprice_install": f"{PY} scripts/run_nhl_late_reprice.py --cron install",
    "nhl_late_reprice_install_readback": f"{PY} scripts/run_nhl_late_reprice.py --cron readback",
    "nhl_late_reprice_uninstall": f"{PY} scripts/run_nhl_late_reprice.py --cron uninstall",
    # W181.5: the near-start board line. NOT RUN until the operator approves board_near_start_install by name; it also refuses on a red memory gate.
    "board_near_start_install": f"{PY} scripts/w181_5_near_start_install.py install",
    "board_near_start_install_readback": f"{PY} scripts/w181_5_near_start_install.py readback",
    "board_near_start_uninstall": f"{PY} scripts/w181_5_near_start_install.py uninstall",
    # W182.5: the nightly parlay log. NOT RUN until the operator approves parlay_log_install by name; it also refuses on a red memory gate.
    "parlay_log_install": f"{PY} scripts/parlay_log_install.py install",
    "parlay_log_install_readback": f"{PY} scripts/parlay_log_install.py readback",
    "parlay_log_uninstall": f"{PY} scripts/parlay_log_install.py uninstall",
    # W183.6: the nightly demo fill rate. NOT RUN until the operator approves fills_back_install by name. _run is one bounded pass for the memory number.
    "fills_back_nightly_run": f"systemd-run --scope -q -p MemoryMax=200M -p MemorySwapMax=0 {PY} scripts/run_fills_back_nightly.py --print",
    "fills_back_install": f"{PY} scripts/fills_back_install.py install",
    "fills_back_install_readback": f"{PY} scripts/fills_back_install.py readback",
    "fills_back_uninstall": f"{PY} scripts/fills_back_install.py uninstall",
    "nba_combo_shadow_install": f"{PY} scripts/nba_combo_shadow_install.py install",
    "nba_combo_shadow_readback": f"{PY} scripts/nba_combo_shadow_install.py readback",
    "nba_combo_shadow_uninstall": f"{PY} scripts/nba_combo_shadow_install.py uninstall",
    # W133.4: NFL same-game combo shadow cron. NOT RUN until the operator approves nfl_combo_shadow_install by name (after the box is GREEN).
    "nfl_combo_shadow_install": f"{PY} scripts/nfl_combo_shadow_install.py install",
    "nfl_combo_shadow_readback": f"{PY} scripts/nfl_combo_shadow_install.py readback",
    "nfl_combo_shadow_uninstall": f"{PY} scripts/nfl_combo_shadow_install.py uninstall",
    # W159.4: READ-ONLY readback for the three pot-of-gold combo runners (NFL same-game, NFL multigame, NBA multigame): ledger rows / bytes / coverage counts per UTC day beside the
    # run lines' own row claims and peak RSS. COUNTS AND MEMORY ONLY (rule 3: no engine_p, edge, arm, price or outcome is read). Streams; <= 120 MB cgroup.
    "nfl_pot_of_gold_readback": f"systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env {PY} scripts/nfl_pot_of_gold_readback.py --days 3",
    # W134.6 (GG-2014): memory sampler cron (1 line/min to logs/mem_sample.log). Install runs only on the operator's approval of mem_sample_install by name.
    "mem_sample_install": f"{PY} scripts/mem_sample_install.py install",
    "mem_sample_readback": f"{PY} scripts/mem_sample_install.py readback",
    "mem_sample_uninstall": f"{PY} scripts/mem_sample_install.py uninstall",
    # W146.4: retire the idle markout collector's CRON LINE only (file, markouts.jsonl and registry entry stay). Runs only on the operator's approval of demo_fill_markout_retire by name, and the script itself refuses before 2026-12-08T10:00Z.
    "demo_fill_markout_retire": f"{PY} scripts/demo_fill_markout_retire.py retire",
    "demo_fill_markout_retire_readback": f"{PY} scripts/demo_fill_markout_retire.py readback",   # read-only
    "mem_sample_read": f"{PY} scripts/mem_sample_read.py --since '2026-12-01 00:00'",
    # W163.4: READ-ONLY, run outside 16Z-04Z. Per-hour 00Z-07Z attribution for the last 7 nights + the one-line gate, the deploy-gate (pytest) runs with their
    # times, and the top processes by RSS with full command lines right now (the sampler keeps names only).
    "mem_evening_attrib": f"{PY} scripts/mem_sample_read.py --since '2026-12-01 00:00' --evenings 7; {PY} scripts/mem_sample_read.py --since '2026-12-01 00:00' --summary; "
                          "echo '--- vps_deploy gate runs (the unowned pytest)'; grep -iE 'gate|pytest' logs/vps_deploy.log | tail -40; "
                          "echo '--- top 12 by RSS now, full command lines'; ps -eo rss,etime,args --sort=-rss | head -13 | cut -c1-260",
    # W155.5 (GG-2060): READ-ONLY. Is #760 / #765 ACTIVE in the running crons and services (commit per run, precomputed file taken, window table written, service start vs deploy)? Streams logs, peak << 60 MB.
    "activation_read": f"{PY} scripts/activation_read.py",
    # W155.5 (GG-2060): stops and disables t4-mlb.service until MLB spring training. Refuses unless RUNTIME_REGISTRY has it `paused` on the box checkout. Runs only on the window's filing, after the registry change is deployed.
    "t4_mlb_stop": f"{PY} scripts/t4_mlb_stop.py",
    # W127.3 Part A: DEMO-only RFQs on NBA same-game combos (kalshi_rfq.py refuses any non-demo host; caps in code; Kelly 0). One run per request.
    "combo_rfq_demo_run": "export $(grep -v '^#' .env | xargs); BOT_ENV=paper PM_COMBO_RFQ_DEMO=on " + PY + " scripts/combo_rfq_demo.py",
    "pot_of_gold_rfq_answers_read": f"systemd-run --scope -q -p MemoryMax=90M -p MemorySwapMax=0 env {PY} scripts/pot_of_gold_rfq_answers_read.py",  # W164.1, read-only, COUNTS AND PRICES ONLY (no settlement, no P&L): per UTC night since the first COMBO_RFQ_DEMO record, RFQs sent / answered / answer latency / answered YES price vs our engine_p and the legs' product; streams the ledger once; peak RSS printed. TO RUN outside 16Z-04Z
    "pot_of_gold_dry": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_POT_OF_GOLD=on {PY} scripts/run_pot_of_gold.py --sport nba --draws-root exp_output/BOARD_DRAWS --dry-run",  # W164.1, measures only: prices tonight's NBA slate from the draws store, writes no ledger row and asks no RFQ; the POT_OF_GOLD_RUN line carries peak_rss_mb. Under MemoryMax=300M: a kill is the answer. TO RUN after the merge, outside 16Z-04Z
    "combo_rfq_demo_read": "tail -n 80 exp_output/COMBO_RFQ_DEMO/COMBO_RFQ_DEMO.jsonl",
    "combo_rfq_settle_read": f"systemd-run --scope -q -p MemoryMax=150M -p MemorySwapMax=0 env {PY} scripts/combo_box_settle.py rfq",  # W169.1, read-only on the RFQ ledger (public GETs, no order): every answered demo RFQ settled by leg; quoted YES vs engine_p vs result, log loss / Brier / hit by leg count, night-clustered; settled combos cached in exp_output/COMBO_RFQ_SETTLE so a re-run (file a new request) grows n. TO RUN outside 16Z-04Z
    "combo_public_engine_read": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env {PY} scripts/combo_box_settle.py public",  # W169.1 add-on, read-only: the committed public combo sample priced with the product of our latest shadow leg p before each trade, vs traded price vs result, by leg count; streams the shadow ledgers, keeps only the sample's legs. TO RUN outside 16Z-04Z
    # W116.3 / B-092 (GG-1953): NHL event store daily refresh cron line (fetch + streamed two-season compile). Budget-gated, backs up the crontab first. NOT run without the operator's named approval.
    "disk_retention_dryrun": f"{PY} scripts/run_disk_retention.py --dry-run",   # W118.4 B-102, read-only: lists what retention would compress + bytes saved
    "disk_retention_install": f"{PY} scripts/disk_retention_install.py install",
    "disk_retention_readback": f"{PY} scripts/disk_retention_install.py readback",
    "disk_retention_uninstall": f"{PY} scripts/disk_retention_install.py uninstall",
    "archive_dense_install": f"{PY} scripts/archive_dense_install.py install",       # W124.4: budget-gated; operator approves by name
    "archive_dense_gate_read": f"{PY} scripts/archive_dense_install.py gate",   # W126.1 Part C, read-only: budget gate verdict + numbers as JSON
    "archive_dense_readback": f"{PY} scripts/archive_dense_install.py readback",
    "archive_dense_uninstall": f"{PY} scripts/archive_dense_install.py uninstall",
    "mlb_board_install": f"{PY} scripts/mlb_board_install.py install",              # W129.3: budget-gated; operator approves by name
    "mlb_board_gate_read": f"{PY} scripts/mlb_board_install.py gate",              # read-only: gate verdict + numbers as JSON
    "mlb_board_readback": f"{PY} scripts/mlb_board_install.py readback",
    "mlb_board_uninstall": f"{PY} scripts/mlb_board_install.py uninstall",
    "mlb_board_dryrun": f"{PY} scripts/mlb_board_daily.py --dry-run",              # read-only: one board pass, writes nothing
    "mlb_board_healthcheck": f"{PY} scripts/mlb_board_install.py healthcheck",     # read-only: the two GG-1957 alarms
    "archive_dense_dryrun": f"{PY} scripts/archive_dense_capture.py --mode games --dry-run",   # read-only: one games pass, writes nothing
    # W128.5: Muse's file / API families as one polite server job. Gate read + probe are read-only; install is the operator's named approval.
    "data_offload_gate_read": f"{PY} scripts/data_offload_install.py gate",   # read-only: budget gate verdict + MB/day as JSON
    "data_offload_probe": "systemd-run --scope -q -p MemoryMax=150M -p MemorySwapMax=0 /bin/true; echo systemd_run_rc=$?; " + f"{PY} scripts/data_offload.py probe",   # read-only: reachability + one capped sample per family in a temp dir (deleted), peak RSS + runtime per scraper
    "data_offload_install": f"{PY} scripts/data_offload_install.py install",       # budget-gated; operator approves by name
    "data_offload_readback": f"{PY} scripts/data_offload_install.py readback",
    "data_offload_uninstall": f"{PY} scripts/data_offload_install.py uninstall",
    "nfl_live_feed_probe": f"{PY} scripts/nfl_live_feed_probe.py",   # W129.6 read-only: ESPN NFL live feed reachability from the box (3 GETs, writes nothing)
    "evidence_weekly_run": f"{PY} scripts/run_evidence_weekly.py",   # W121.1: writes only exp_output/EVIDENCE_WEEKLY/ (and nothing that places an order)
    "evidence_weekly_install": f"{PY} scripts/evidence_weekly_install.py install",
    "evidence_weekly_readback": f"{PY} scripts/evidence_weekly_install.py readback",
    "evidence_weekly_uninstall": f"{PY} scripts/evidence_weekly_install.py uninstall",
    "nhl_event_store_install": f"{PY} scripts/nhl_event_store_install.py install",
    "nhl_event_store_readback": f"{PY} scripts/nhl_event_store_install.py readback",
    "nhl_event_store_uninstall": f"{PY} scripts/nhl_event_store_install.py uninstall",
    # W118.3: ONE run of the already-approved refresh job now (same script, same flock as the cron line, appends the same log) so the store exists before 13:29Z. Writes exp_output/NHL_EVENTS/ only; no order, stake or kelly.
    "nhl_event_store_refresh_once": f"( flock -n 9 || {{ echo LOCKED; exit 0; }}; BOT_ENV=paper PYTHONPATH=src:. nice -n 10 venv/bin/python scripts/run_nhl_event_store_refresh.py >> logs/nhl_event_store_refresh.log 2>&1; tail -n 3 logs/nhl_event_store_refresh.log ) 9>/tmp/nhl_event_store_refresh.lock",
    # W129.7: NHL live game-state feed. Probe is read-only (public GETs + one Kalshi read, writes nothing); install is budget-gated and runs only after the operator approves it by name.
    "nhl_live_probe": f"{PY} scripts/nhl_live_probe.py --games 8 --samples 30 --interval 10 --market-move --jump 2",
    "nhl_inplay_install": f"{PY} scripts/nhl_inplay_install.py install",
    "nhl_inplay_readback": f"{PY} scripts/nhl_inplay_install.py readback",
    "nhl_inplay_uninstall": f"{PY} scripts/nhl_inplay_install.py uninstall",
    "nfl_inplay_install": f"{PY} scripts/nfl_inplay_install.py install",   # W130.1: approved by name only (done 2026-11-26; registry entry now live)
    "nfl_inplay_readback": f"{PY} scripts/nfl_inplay_install.py readback",
    "nfl_inplay_switch_install": f"{PY} scripts/nfl_inplay_install.py install",   # W159.5: the in-play env flip (cron.nfl_inplay vs the installed block: REPLACES, never duplicates); approved by THIS name only, each stage
    "nfl_inplay_rows_read": f"{PY} scripts/nfl_inplay_rows_read.py",  # W159.5 GG-2037, read-only, streams: T4NFL / T5 rows per cell per game day by source, capture timers, pass recency, API-Sports calls. Counts only, no score
    "nfl_inplay_uninstall": f"{PY} scripts/nfl_inplay_install.py uninstall",
    # W98.3 / GG-1581: T3 runners get a per-runner flock + skip row (install backs up the crontab first); read-only memory probe
    "t3_lock_stagger_install": f"{PY} scripts/t3_lock_stagger.py install",
    "t3_lock_stagger_readback": f"{PY} scripts/t3_lock_stagger.py readback",
    "t3_lock_stagger_uninstall": f"{PY} scripts/t3_lock_stagger.py uninstall",
    # W99.3 / B-036: ONE batch (T3 lock -> NBA events refresh -> NBA engine v3 -> picks builder), one gate rule, stops at the first failed step
    "install_batch_w99_install": f"{PY} scripts/install_batch_w99.py install",
    "install_batch_w99_readback": f"{PY} scripts/install_batch_w99.py readback",
    "install_batch_w99_uninstall": f"{PY} scripts/install_batch_w99.py uninstall",
    # W109.6: re-arm the demo-fill forward test (moves deploy/demo_fill.override.env aside; refuses if the epoch-gated report still trips)
    "demo_fill_rearm_check": f"{PY} scripts/demo_fill_rearm.py check",
    "demo_fill_rearm": f"{PY} scripts/demo_fill_rearm.py apply",
    "box_memory_read": f"{PY} scripts/box_memory_read.py --since '24 hours ago'",
    # W101.3 / B-027: READ-ONLY. Fixed window 11-03 20:00Z -> now = pre-lock night (11-03 PT slate) + the lock install (11-05 02:11Z) + the first locked night.
    "box_memory_read_w101": f"{PY} scripts/box_memory_read.py --since '2026-11-03 20:00'",
    # W134.6 / GG-2014: READ-ONLY. Fixed window from the #633 deploy (11-29 06:53Z) so the 11-29 NBA slate and both 18:17Z combo runs are inside it
    # whatever day it is read (the 24 h task above slides off Sunday's slate after a day).
    "box_memory_read_w134": f"{PY} scripts/box_memory_read.py --since '2026-11-29 06:53'",
    "picks_sheet_read": f"{PY} scripts/picks_sheet_read.py",
    # W94.Q: read-only JSON for scripts/proof_calendar.py --input (engine cells + settle dates + archive game counts)
    "proof_calendar_read": f"{PY} scripts/proof_calendar.py --emit",
    "proof_calendar_aggregate": f"{PY} scripts/proof_calendar.py --aggregate",
    # W98.2 Part A: READ-ONLY. Prints the released first-look verdicts from the latest saved calibration-engine JSON (no re-scoring).
    "forward_entry_cost_read": f"{PY} 12_EXPLORATORY/forward_entry_cost/entry_cost.py --log logs/demo_fill_policy.jsonl --report",
    "first_look_verdicts_read": f"{PY} scripts/first_look_verdicts_read.py --report",
    "distance_read": (
        f"{PY} scripts/distance_to_optimum.py; echo; echo '--- forward-test report (tail)'; "
        "tail -n 60 logs/demo_fill_forward_report.log 2>&1"
    ),
    # W81.1: labelled forward-test read; writes to its own --out so the cron's report/cache are untouched
    "forward_report_read": (
        f"mkdir -p exp_output/FORWARD_TEST/w81_1 && {PY} scripts/demo_fill_forward_report.py "
        "--out exp_output/FORWARD_TEST/w81_1/demo_fill_forward_report.json --no-act; echo; "
        "python3 -c \"import json;r=json.load(open('exp_output/FORWARD_TEST/w81_1/demo_fill_forward_report.json'));"
        "print(json.dumps({k:r.get(k) for k in ('test_start_utc','topup_utc','assignment_check','tripped')},indent=1));"
        "[print(json.dumps(c)) for c in r['cells']]\""
    ),
    # W82.2: prints the JSON the report already wrote (the cron's, or a detached run's); never re-fetches fills
    "markout_book_proof_read": f"{PY} scripts/markout_book_proof_read.py",  # W102.2 Part B: legacy markout rows are all shadow_order
    "forward_verdict_read": (
        f"{PY} scripts/demo_fill_forward_report.py --print-json exp_output/FORWARD_TEST/w82_2/demo_fill_forward_report.json"
    ),
    # 2026-10-21: DigitalOcean PHP RCE notice (CVE-2026-109618/-109619). Read-only inventory: is PHP on the box, what listens.
    "php_inventory_read": (
        "echo '--- php binaries'; (command -v php php-fpm php-cgi 2>/dev/null; ls /usr/bin/php* /usr/sbin/php* 2>/dev/null) || true; "
        "echo '--- php packages'; (dpkg -l 2>/dev/null | grep -i -E '^ii +(php|libapache2-mod-php)' || echo 'no php packages'); "
        "echo '--- php processes'; (pgrep -a -f 'php' | grep -v pgrep || echo 'none running'); "
        "echo '--- web servers'; (dpkg -l 2>/dev/null | grep -E '^ii +(nginx|apache2|caddy|lighttpd) ' || echo 'no web server packages'); "
        "echo '--- listening tcp'; ss -tlnp 2>/dev/null | awk 'NR==1 || /LISTEN/'; "
        "echo '--- os'; grep PRETTY_NAME /etc/os-release"
    ),
    # 2026-10-21: the dashboards as the operator's tunnel sees them (status, bytes; the web section present on /visual).
    # 2026-11-05 (window): READ-ONLY. Is /visual serving the compact picks panel (#428)? Counts new vs old panel markers.
    "dashboard_visual_markers_read": (
        "printf 'compact picks panel markers on /visual (0 = old panel still served): '; "
        "curl -s --max-time 60 http://127.0.0.1:8050/visual | grep -o 'pk-tabs' | wc -l"
    ),
    # W108.5 (READ-ONLY, no redirection): why /visual does not follow main, and how close the unit sits to its memory cap.
    "dashboard_visual_headline_read": (
        "printf 'box HEAD: '; git log -1 --format='%h %cI'; printf '/visual headline: '; "
        "curl -s --max-time 60 http://127.0.0.1:8050/visual | grep -o 'State of the system . [0-9-]* . Wave [0-9]*' | head -1; "
        "printf '/visual footer build: '; curl -s --max-time 60 http://127.0.0.1:8050/visual | grep -o 'dash-build[^<]*' | head -1; "
        "systemctl show pmbot-web-dashboard.service -p ActiveEnterTimestamp,NRestarts"
    ),
    "dashboard_build_peak_read": f"{PY} scripts/dashboard_build_peak.py",  # W108.5: peak RSS of one build per page, fresh subprocess each
    "dashboard_journal_read": (
        "journalctl -u pmbot-web-dashboard.service --since '-1 hour' --no-pager 2>&1 | tail -n 60; "
        "echo '--- error-ish lines, last hour'; journalctl -u pmbot-web-dashboard.service --since '-1 hour' --no-pager 2>&1 "
        "| grep -c -i -E 'error|traceback|memoryerror|oom|killed|slow build'"
    ),
    "dashboard_cgroup_read": (
        "cg=/sys/fs/cgroup/system.slice/pmbot-web-dashboard.service; echo '--- memory.events'; cat $cg/memory.events; "
        "echo '--- memory.peak'; cat $cg/memory.peak 2>&1; echo '--- memory.current / max'; cat $cg/memory.current $cg/memory.max; "
        "echo '--- memory.stat (anon, file, slab)'; grep -E '^(anon|file|slab|shmem) ' $cg/memory.stat; "
        "echo '--- cpu.stat'; cat $cg/cpu.stat; "
        "echo '--- process RSS'; ps -o pid,rss,etime,cmd -C python3 | grep web_dashboard"
    ),
    "dashboard_pages_read": (
        "for u in / /api/data /visual /project; do printf '%-10s ' \"$u\"; "
        "curl -s -o /dev/null -w '%{http_code} %{size_download}B %{time_total}s' --max-time 60 \"http://127.0.0.1:8050$u\"; echo; done; "
        "printf 'museweb sections on /visual: '; curl -s --max-time 60 http://127.0.0.1:8050/visual | grep -o 'id=.museweb.' | wc -l; "
        "printf 'backlog sections on /visual: '; curl -s --max-time 60 http://127.0.0.1:8050/visual | grep -o 'id=.backlog.' | wc -l; "
        "systemctl show pmbot-web-dashboard.service -p NRestarts,ActiveState,MemoryCurrent,MemoryMax"
    ),
    # W95.2: frozen-evidence reproduction on the box's full archive. Read-only on the archive and the repo; `frozen_settle_fetch`
    # writes only its own derived settlement cache (frozen_evidence_check/_cache/settle, public unauthenticated Kalshi GETs, resumable).
    "frozen_inventory_read": f"{PY} 12_EXPLORATORY/frozen_evidence_check/repro.py inventory --archive exp_output/PRICE_ARCHIVE",
    "frozen_settle_fetch": (
        f"{PY} 12_EXPLORATORY/frozen_evidence_check/repro.py fetch --archive exp_output/PRICE_ARCHIVE "
        "--cache frozen_evidence_check/_cache/settle --budget 780"
    ),
    "frozen_settle_fetch_short": (  # same resumable cache; short budget because a >5 min bridge SSH session was reset by the peer twice
        f"{PY} 12_EXPLORATORY/frozen_evidence_check/repro.py fetch --archive exp_output/PRICE_ARCHIVE "
        "--cache frozen_evidence_check/_cache/settle --budget 200"
    ),
    "frozen_repro_full": (
        f"{PY} 12_EXPLORATORY/frozen_evidence_check/repro.py run --archive exp_output/PRICE_ARCHIVE "
        "--settle frozen_evidence_check/_cache/settle"
    ),
    "frozen_repro_window": (
        f"{PY} 12_EXPLORATORY/frozen_evidence_check/repro.py run --archive exp_output/PRICE_ARCHIVE "
        "--settle frozen_evidence_check/_cache/settle --until 2026-10-28"
    ),
    # W97.2 (GG-1520): the same reproduction in resumable units, each call inside the 900 s limit; re-request until remaining_units is 0.
    "frozen_resume_step": f"{PY} 12_EXPLORATORY/frozen_evidence_check/resume.py step --budget 700",
    "frozen_resume_combine": f"{PY} 12_EXPLORATORY/frozen_evidence_check/resume.py combine",
    # W96.2: re-runs 93.4's three nfl_board_v2 scripts unchanged with safe_out redirected to a /tmp scratch dir; prints the JSONs.
    "nfl_board_v2_regen_read": f"{PY} 12_EXPLORATORY/frozen_evidence_check/regen_nfl_board.py --archive exp_output/PRICE_ARCHIVE",
    "nba_opening_preflight": (
        "git log -1 --format='box HEAD %h %cI'; echo '--- ledgers'; "
        "ls -l --time-style=+%FT%T exp_output/PREGAME_SHADOW/NBA_*.jsonl exp_output/PREGAME_SHADOW_PRESEASON/*.jsonl "
        "exp_output/PREGAME_SHADOW_EXP040/*.jsonl 2>&1 | tail -n 60; "
        f"echo '--- flip check (regular-season ledgers)'; {PY} scripts/w59_3_nba_flip_check.py --ledger-dir exp_output/PREGAME_SHADOW; "
        f"echo '--- flip check (preseason ledgers)'; {PY} scripts/w59_3_nba_flip_check.py --ledger-dir exp_output/PREGAME_SHADOW_PRESEASON; "
        "echo '--- nba cron lines'; crontab -l | grep -n -i nba; "
        "echo '--- nba log tails'; for f in logs/nba_pregame_shadow_t1.log logs/nba_pregame_shadow_preseason.log "
        "logs/nba_player_points_shadow_t1.log logs/nba_autoflip.log; do echo \"== $f\"; tail -n 4 \"$f\" 2>&1; done; "
        "echo '--- CORRUPT_READ counts'; grep -c CORRUPT_READ logs/nba_*.log 2>/dev/null; "
        f"echo '--- silent arms'; {PY} -m prediction_market_bot.pregame_shadow.silent_arms"
    ),
    # W170.7: R1 / R2 readback -- newest row time and 48 h row count per built component, crontab read-only. Times and counts only, writes nothing.
    "running_inventory_read": f"systemd-run --scope -q -p MemoryMax=200M -p MemorySwapMax=0 env {PY} scripts/running_inventory_read.py",
    "path_trace_read": f"systemd-run --scope -q -p MemoryMax=200M -p MemorySwapMax=0 env {PY} scripts/path_trace.py --last 20 --fills",  # W172.5, read-only, TO RUN outside 16Z-04Z: the newest 20 settled NBA shadow decisions, one line per DOCTRINE section 1 layer (MISSING names the file); authenticated GET /portfolio/fills joined on order_id; the result line is SEALED for every frozen test's own population (exec_backfill/sealed.py), no P&L; writes nothing
    "order_permit_replay_read": f"systemd-run --scope -q -p MemoryMax=200M -p MemorySwapMax=0 env {PY} 12_EXPLORATORY/order_permit/replay.py --days 7",  # W176.6, read-only, TO RUN outside 16Z-04Z: the last 7 days of demo orders by stream / permit / test and each night's worst 1% before and after the permit; counts and dollars at risk only, no fill / settlement / outcome field; writes nothing
    "exit_manager_log_read": "tail -n 5 logs/exit_manager.log 2>&1; tail -n 80 logs/exit_manager/decisions.jsonl 2>&1; tail -n 20 logs/exit_manager/closes.jsonl 2>&1",  # W177.3, read-only
    # W177.5: NBA in-game recorder cron line (rows only, no order). Budget-gated, backs up the crontab first. NOT run without the operator's named approval.
    "nba_inplay_install": f"{PY} scripts/nba_inplay_install.py install",
    "nba_inplay_lineups_install": f"{PY} scripts/nba_inplay_install.py install-lineups",  # also turns on the vendored nba:lineups read for that one process
    "nba_inplay_readback": f"{PY} scripts/nba_inplay_install.py readback",
    "nba_inplay_uninstall": f"{PY} scripts/nba_inplay_install.py uninstall",
    "board_lowmem_nba_dry": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_BOARD_LOW_MEM=on PM_NBA_WHO_PLAYS=on PM_NBA_SEASON_SHIFTS=on {PY} scripts/board_draws_produce.py --sport nba --dry-run --next-slate; systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_BOARD_LOW_MEM=on PM_BOARD_CHALLENGER=on PM_BOARD_PROP_SHAPES=on PM_BOARD_FACTS=on PM_PROPS_CONTEXT=on PM_NBA_WHO_PLAYS=on PM_NBA_SEASON_SHIFTS=on {PY} scripts/run_board_challenger.py --board --sport nba --draws-root exp_output/BOARD_DRAWS --out /tmp/board_lowmem_dry_nba.jsonl",  # W182.6: NBA draws (scratch dir, no store) then facts (rows to /tmp) with PM_BOARD_LOW_MEM=on; no order; two JSON lines with peak RSS. TO RUN outside 16Z-04Z
    "board_lowmem_nfl_dry": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_BOARD_LOW_MEM=on PM_NFL_PLAYER_USAGE=on PM_NFL_SIM_V4=on PM_NFL_GAME_RATING=1 {PY} scripts/board_draws_produce.py --sport nfl --dry-run --next-slate; systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_BOARD_LOW_MEM=on PM_BOARD_CHALLENGER=on PM_BOARD_PROP_SHAPES=on PM_BOARD_FACTS=on PM_PROPS_CONTEXT=on PM_NFL_PLAYER_USAGE=on PM_NFL_SIM_V4=on PM_NFL_GAME_RATING=1 {PY} scripts/run_board_challenger.py --board --sport nfl --draws-root exp_output/BOARD_DRAWS --out /tmp/board_lowmem_dry_nfl.jsonl",  # W182.6: NFL draws (scratch dir, no store) then facts (rows to /tmp) with PM_BOARD_LOW_MEM=on; no order; two JSON lines with peak RSS. TO RUN outside 16Z-04Z
    "board_lowmem_nhl_dry": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_BOARD_LOW_MEM=on PM_NHL_TEAM_FORM=on PM_NHL_PLAYER_DRAWS=1 PM_NHL_PLAYER_USAGE=1 {PY} scripts/board_draws_produce.py --sport nhl --dry-run --next-slate; systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_BOARD_LOW_MEM=on PM_BOARD_CHALLENGER=on PM_BOARD_PROP_SHAPES=on PM_BOARD_FACTS=on PM_PROPS_CONTEXT=on PM_NHL_TEAM_FORM=on PM_NHL_PLAYER_DRAWS=1 PM_NHL_PLAYER_USAGE=1 {PY} scripts/run_board_challenger.py --board --sport nhl --draws-root exp_output/BOARD_DRAWS --out /tmp/board_lowmem_dry_nhl.jsonl",  # W182.6: NHL draws (scratch dir, no store) then facts (rows to /tmp) with PM_BOARD_LOW_MEM=on; no order; two JSON lines with peak RSS. TO RUN outside 16Z-04Z
    "board_draws_nhl_whole_dry": f"systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_BOARD_LOW_MEM=on PM_NHL_TEAM_FORM=on PM_NHL_ENDGAME=on PM_NHL_PLAYER_DRAWS=1 PM_NHL_PLAYER_USAGE=1 PM_NHL_SOURCE_STAMP=on {PY} scripts/board_draws_produce.py --sport nhl --dry-run --next-slate",  # W186.2: end-game draws, players and the source stamp for the next slate; dry (scratch dir, no store, no order). TO RUN outside 16Z-04Z
    "results_back_run": f"systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env {PY} scripts/results_back.py",  # W183.4: settles the board ledger (sealed rows not requested), checks Kalshi vs final scores, writes exp_output/LESSONS/ and prints the lessons; exit 1 + ALARM when none; no order
    "fills_back_dry": f"systemd-run --scope -q -p MemoryMax=90M -p MemorySwapMax=0 env {PY} scripts/fills_back.py --dry",  # W190.4, read-only, TO RUN: orders read a stream, strings touched, peak memory; counts only, writes nothing, no order
    "results_back_install": f"{PY} scripts/results_back_install.py install",  # W183.4: PREPARED, NOT RUN -- operator approves by name
    "results_back_readback": f"{PY} scripts/results_back_install.py readback",
    "results_back_uninstall": f"{PY} scripts/results_back_install.py uninstall",
    "price_race_dryrun_read": f"systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env {PY} scripts/price_race.py --no-fetch --out /tmp/price_race_dry; cat /tmp/price_race_dry/latest.md",  # W188.1, TO RUN after the second price has written: scores old vs new price from the files on disk, writes /tmp only; no order
    "price_race_read": "cat exp_output/PRICE_RACE/latest.md; tail -n 3 exp_output/PRICE_RACE/SPORTS.jsonl; cat exp_output/PRICE_RACE/LOOKS.json",  # W188.1, read-only: the morning job's page, one line a sport and the looks taken
    "ledger_copy_dry": f"systemd-run --scope -q -p MemoryMax=150M -p MemorySwapMax=0 env {PY} scripts/ledger_copy.py list",  # W184.1 GG-2197, read-only: files and bytes by class and folder (what the second copy would hold); run outside 16Z-04Z
    "ledger_copy_one": f"systemd-run --scope -q -p MemoryMax=150M -p MemorySwapMax=0 env {PY} scripts/ledger_copy.py check logs/arm_orders/orders.jsonl",  # W184.1, read-only: the biggest order log through compress + decompress in memory: rows, sha256, compressed bytes, peak MB; writes nothing, sends nothing
    "shadow_ledger_check": f"{PY} scripts/assert_ledger_invariants.py --shadow-only",  # W184.1, read-only: newest NBA/NFL/NHL shadow rows: prices, quotes, logged before the start; reads no outcome
    # W184.2: the server's own runner, one sport, both prices, everything written under /tmp. Each step keeps the runner's cap (300 MB producers).
    # No order. NBA also appends its one morning-record line a game (the next scheduled run supersedes it). TO RUN outside 16Z-04Z.
    "bundle_nba_dry": "export $(grep -v '^#' .env | xargs) && d=$(mktemp -d /tmp/bundle_dry_nba.XXXXXX) && PM_BOARD_SECOND_PRICE=on " + f"{PY} scripts/run_board_engines.py --sports nba" + " --quote-root $d/quotes --draws-root $d/draws --second-root $d/draws2 --ledger $d/old.jsonl --second-ledger $d/new.jsonl --log $d/runs.jsonl",
    "bundle_nfl_dry": "export $(grep -v '^#' .env | xargs) && d=$(mktemp -d /tmp/bundle_dry_nfl.XXXXXX) && PM_BOARD_SECOND_PRICE=on " + f"{PY} scripts/run_board_engines.py --sports nfl" + " --quote-root $d/quotes --draws-root $d/draws --second-root $d/draws2 --ledger $d/old.jsonl --second-ledger $d/new.jsonl --log $d/runs.jsonl",
    "bundle_nhl_dry": "export $(grep -v '^#' .env | xargs) && d=$(mktemp -d /tmp/bundle_dry_nhl.XXXXXX) && PM_BOARD_SECOND_PRICE=on " + f"{PY} scripts/run_board_engines.py --sports nhl" + " --quote-root $d/quotes --draws-root $d/draws --second-root $d/draws2 --ledger $d/old.jsonl --second-ledger $d/new.jsonl --log $d/runs.jsonl",
}

_REDACT = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S), "[REDACTED PRIVATE KEY]"),
    (re.compile(r"(?im)^(\s*(?:export\s+)?[A-Z0-9_]*(?:KEY|SECRET|TOKEN|PASSWORD|PASSWD|CREDENTIAL)[A-Z0-9_]*\s*[=:]\s*).+$"),
     r"\1[REDACTED]"),
    (re.compile(r"(?i)\b(bearer|authorization:?)\s+[A-Za-z0-9._\-+/=]{8,}"), r"\1 [REDACTED]"),
    (re.compile(r"\b(?:ghp|gho|ghs|github_pat)_[A-Za-z0-9_]{20,}\b"), "[REDACTED TOKEN]"),
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}\b"), "[REDACTED TOKEN]"),
]


class BadRequest(ValueError):
    pass


def redact(text: str) -> str:
    for pat, rep in _REDACT:
        text = pat.sub(rep, text)
    return text


def bound(text: str, limit: int = MAX_OUT_BYTES) -> str:
    b = text.encode()
    if len(b) <= limit:
        return text
    head, tail = b[: limit // 2].decode(errors="ignore"), b[-limit // 2:].decode(errors="ignore")
    return f"{head}\n\n[... {len(b) - limit} bytes cut ...]\n\n{tail}"


def parse_request(path: Path) -> tuple[str, str]:
    """(task, note). Anything but the two allowed keys, an unknown task or a bad stem is refused."""
    if not STEM_RE.match(path.stem) or path.suffix != ".toml":
        raise BadRequest(f"request file name must be <UTC>_<name>.toml, got {path.name}")
    try:
        data = tomllib.loads(path.read_text())
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
        raise BadRequest(f"not valid TOML: {e}") from e
    extra = set(data) - {"task", "note"}
    if extra:
        raise BadRequest(f"only 'task' and 'note' are read; refusing extra keys {sorted(extra)}")
    task, note = data.get("task"), data.get("note", "")
    if not isinstance(task, str) or task not in TASKS:
        raise BadRequest(f"task {task!r} is not in the allowlist {sorted(TASKS)}")
    if not isinstance(note, str) or len(note) > NOTE_MAX or any(ord(c) < 32 for c in note):
        raise BadRequest(f"note must be a single-line string <= {NOTE_MAX} chars")
    return task, note


# W144.5: the box has 1 GB and the crons dip MemAvailable at slate peaks; a box task launched into a dip adds its own RSS to it. Non-exempt tasks
# wait (polling /proc/meminfo, bounded) until MemAvailable is at or above MEM_FLOOR_MB, run regardless when the bound is hit, and print what
# they did as the first output line so the result file records the wait. 250 MB is the W134.6 slate-peak figure (mem_sample.py). The bound
# keeps wait + TIMEOUT_S + ssh connect inside ssh_run's TIMEOUT_S + 60.
MEM_FLOOR_MB = 250
MEM_WAIT_MAX_S = 40
MEM_POLL_S = 5
MEM_WAIT_EXEMPT = frozenset({"exec_fills_export", "exec_fills_export_paged", "exec_fills_count_read", "look_3_cut", "look_3_count_read", "look_3_cut_paged_p1", "look_3_cut_paged_p2", "look_3_cut_paged_p3", "look_3_cut_paged_p4", "first_look_verdicts_read", "box_memory_read", "box_memory_read_w101", "box_memory_read_w134"})
assert TIMEOUT_S + MEM_WAIT_MAX_S + 15 <= TIMEOUT_S + 60


def mem_wait_snippet() -> str:
    return ("w=0; m=$(awk '/^MemAvailable:/{print int($2/1024)}' /proc/meminfo); "
            f"while [ \"${{m:-0}}\" -lt {MEM_FLOOR_MB} ] && [ $w -lt {MEM_WAIT_MAX_S} ]; do sleep {MEM_POLL_S}; w=$((w+{MEM_POLL_S})); "
            "m=$(awk '/^MemAvailable:/{print int($2/1024)}' /proc/meminfo); done; "
            f"echo \"[mem-wait] waited ${{w}}s; MemAvailable=${{m:-?}}MB floor={MEM_FLOOR_MB}MB max_wait={MEM_WAIT_MAX_S}s\"; ")


def remote_command(task: str) -> str:
    pre = "" if task in MEM_WAIT_EXEMPT else mem_wait_snippet()
    return f"cd {BOX} && {pre}timeout {TIMEOUT_S} bash -c {_sh_quote(TASKS[task])}"


def _sh_quote(s: str) -> str:
    return "'" + s.replace("'", "'\"'\"'") + "'"


def ssh_run(task: str, key: str, runner=subprocess.run) -> tuple[int, str]:
    # -n + stdin=DEVNULL: ssh must never read the caller's stdin (in a `while read` loop it swallowed the remaining
    # request list, so a 3-request push ran only the first -- W80R.1 run 2).
    cmd = ["ssh", "-n", "-i", key, "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=15", "-o", "BatchMode=yes",
           HOST, remote_command(task)]
    try:
        r = runner(cmd, capture_output=True, text=True, timeout=TIMEOUT_S + 60, stdin=subprocess.DEVNULL)
        return r.returncode, (r.stdout or "") + (("\n[stderr]\n" + r.stderr) if r.stderr else "")
    except subprocess.TimeoutExpired:
        return 124, f"[bridge] timed out after {TIMEOUT_S + 60}s"


def render(request: Path, task: str, note: str, rc: int, output: str, now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc)
    body = bound(redact(output)).replace("```", "``​`")
    return (f"# Box task `{task}` — {request.stem}\n\n"
            f"- request: `{request.as_posix()}`\n- note: {note or '(none)'}\n"
            f"- ran: {now:%Y-%m-%dT%H:%M:%SZ} on {HOST}:{BOX}\n- exit code: {rc}\n"
            f"- command (allowlisted, scripts/box_tasks.py): `{TASKS.get(task, '?')[:300]}`\n\n"
            f"```\n{body}\n```\n")


def run(request: Path, out: Path, key: str, runner=subprocess.run) -> int:
    try:
        task, note = parse_request(request)
    except BadRequest as e:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(f"# Box task REFUSED — {request.name}\n\n{e}\n\nNothing was run on the box.\n")
        print(f"REFUSED {request.name}: {e}")
        return 0
    rc, output = ssh_run(task, key, runner)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(request, task, note, rc, output))
    print(f"ran {task} rc={rc} -> {out}")
    return 0


def collect(before: str, after: str, cwd: Path = ROOT) -> list[str]:
    if not before or set(before) == {"0"}:
        rng = [after]
        args = ["git", "show", "--name-only", "--diff-filter=A", "--format=", after]
    else:
        rng = [f"{before}..{after}"]
        args = ["git", "diff", "--name-only", "--diff-filter=A", *rng]
    out = subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True).stdout
    return sorted(p for p in out.split() if p.startswith(REQ_DIR + "/") and p.endswith(".toml"))


def dispatch(task: str, note: str, cwd: Path = ROOT, now: datetime | None = None) -> Path:
    if not NAME_RE.match(task or ""):
        raise BadRequest(f"bad task name {task!r}")
    now = now or datetime.now(timezone.utc)
    p = cwd / REQ_DIR / f"{now:%Y%m%dT%H%M%SZ}_{task}.toml"
    p.parent.mkdir(parents=True, exist_ok=True)
    note = (note or "")[:NOTE_MAX].replace('"', "'").replace("\\", "/")
    note = "".join(c for c in note if ord(c) >= 32)
    p.write_text(f'task = "{task}"\nnote = "{note}"\n')
    return p


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect"); c.add_argument("--before", default=""); c.add_argument("--after", required=True)
    d = sub.add_parser("dispatch"); d.add_argument("--task", required=True); d.add_argument("--note", default="")
    r = sub.add_parser("run"); r.add_argument("request"); r.add_argument("--out", required=True)
    r.add_argument("--key", default=str(Path.home() / ".ssh" / "id_ed25519_droplet"))
    a = ap.parse_args(argv)
    if a.cmd == "collect":
        print("\n".join(collect(a.before, a.after)))
        return 0
    if a.cmd == "dispatch":
        print(dispatch(a.task, a.note).relative_to(ROOT).as_posix())
        return 0
    return run(Path(a.request), Path(a.out), a.key)


if __name__ == "__main__":
    sys.exit(main())
