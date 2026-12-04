<!-- session-meta
task_id: W141.1
tier: STANDARD
timestamp: 2026-12-04T08:30:00Z
commit: see PR
one_line_summary: W141.1: the three logging switches are in deploy/demo_fill.env (commented, OFF), proven order-identical on/off; NBA PAM / archive leaves would log only `unknown` (no NBA provider, GG-2046); composite-unknown leaves now pool as unknown; calendar and RSS probe written
gg_touched: GG-2046 (new, OPEN), GG-2047 (new, OPEN)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH D5(b) / PROOF (every built split starts its record the day the window switches the lines on) - NOT yet moved: lines are OFF, memory box not GREEN
gap_measure: D5(b) NBA / NHL; B-141
gap_delta: none measured (flags OFF; no flag-on row exists on the box)
pattern_sweep: grep filters_fired / filters_n / split_untested_n across src scripts deploy .claude (consumers: arm_orders split_path, d6_trace_read L3_filters_n, web_dashboard tape: reporting only); grep PM_PAM_SPLITS / PM_ARCHIVE_SPLITS / PM_FILTER_LEAVES (filter_supply, shadow_route, archive_splits, pam_splits); every cron that routes (NBA game, NBA player points, NHL, nba_engine_props) checked for demo_fill.env
surface_delta: 0 runtime components (3 commented lines, 2 read-only scripts, 1 reader fix)
-->
# Handoff W141.1 — built depth splits log their leaf (switch built, OFF)

## What changed
- `deploy/demo_fill.env`: `#PM_FILTER_LEAVES=on`, `#PM_PAM_SPLITS=on`, `#PM_ARCHIVE_SPLITS=on` (commented = OFF; verified the cron `export $(grep -sv '^#' ...)` exports nothing). NHL, NBA game, NBA player-points and arm-order cron lines already load this file.
- `evidence/weekly.split_leaves_of`: a `filter_leaves` composite with an unknown part (`unknown>unknown`, `creator>unknown`, `wing|unknown`) now pools as `unknown`. Before, W138.2's pooling would have made a spurious child leaf called `unknown>unknown` holding every NBA row. Only the `filter` block is touched; depth / candidate leaves and flag-off pooling are unchanged (tested).
- New: `scripts/w141_1_rss_probe.py`, `scripts/w141_1_split_calendar.py` (+ `12_EXPLORATORY/split_calendar_w141/calendar.json`), `tests/test_w141_1_*.py` (23 tests).

## Proof the flags change no order (`tests/test_w141_1_filter_leaves_switch.py`)
Fixed fixture: 7 real-arm rows (NHL total RIDE / FADE / MOMENTUM; NBA total MOMENTUM, spread RIDE, team total FADE / RIDE) + 1 NBA prop, through `FilterSupply.for_row` -> `router_fields` -> `arm_orders.act` with a fake venue, flags off vs on. Guard test: all 7 reach the venue (so size and price are compared, not a NO_BET skip).
- Router block: only `filters_fired`, `filters_n`, `split_untested_n`, `filter_leaves` may differ; arm, side, leaf_id, reason, split_kept / conflict / path and every `router_candidates` entry are equal. PAM / archive names are in no `filter_splits.json` entry, so they are `untested` and cannot move an arm.
- Order: ticker, side, `size_usd`, `mid_price`, band, client order id equal; the logged order record is equal in every field except `split_path.filters_fired` (more names listed with flags on: the PAM / archive values). Say so to anyone reading order records: `d6_trace_read` (`L3_filters_n`) and the dashboard tape read that field, reporting only.

## Splits that log, per sport (what the lines add vs what already logged)
| Sport | Split | PREREG (committed before its code) | Leaf logged today? | Judged n / leaf (3c) |
|---|---|---|---|---|
| NBA | depth S1 / S2 / S4 | EXP-NBADEPTH-001 (11-17; code 11-18) | already, every NBA row (`depth_leaves`) | best leaf 238 games (power ledger) |
| NBA | props: minutes_trend, rest, zone_defence, pace | EXP-NBAPROPS-001 (11-20 06:58; code 07:19) | already (`nba_props.prop_leaves`, PM_CANDIDATE_ARMS default on) | 716 player-games |
| NBA | PAM lineup / player (3 filters) | H-DEPTH-PAM-7 (11-30) | **with the lines: `unknown` only** | 1,717 / 1,073 / 716 |
| NBA | archive defense tiers (6 filters) | H-DEPTH-ARCH-1 (11-30) | **with the lines: `unknown` only** | 1,717 / 1,073 / 716 |
| NHL | PAM goalie x danger (1) | H-DEPTH-PAM-8 (11-30) | with the lines: known (83.5% local W138.2; 60 of 60 on the last 60 local games) | 1,073 games |
| NHL | goalie / refs (A abstains) | EXP-NHLDEPTH-001 (11-24; code same commit, default on 11-24+) | already (`nhl_depth.split_leaves`) | 1,030 games |
Count with a known leaf after the lines go on: NBA 7 (3 depth + 4 props), NHL 3 (PAM-8, G, R). NBA PAM / archive = 9 filter names that log but are unjudgeable: **GG-2046** (no NBA roster / rotation provider; probe 270 of 270 NBA leaf values unknown). NFL: none switched (`PM_NFL_SPLITS`, `PM_NFL_PLAYLEVEL` stay off; not in this block). No new PREREG was needed: every built split's PREREG predates its first row. "Judged n" is unreached for all of them; every look before it is NOT YET JUDGED.

## Power calendar (`scripts/w141_1_split_calendar.py`, 12-04; league-calendar rates, even leaf shares = best case, regular season only)
- NBA PAM / archive: **never** until a provider exists (0% known). If one lands at the 60% coverage floor: PAM side 2044, PAM total 2030, PAM player 2027-08-30; archive side 2036, total 2028-12, player 2027-01-23.
- NHL PAM-8: 4.5 games / leaf / week -> 85 of 1,073 by 04-16 (8%); 2031-07 at this rate: not judgeable in 2026-27 (PREREG says the same).
- NHL goalie / refs: 16 / leaf / week -> 30% by season end; 2028-02.
- NBA props splits: 166 player-games / leaf / week -> 716 by 2027-01-03 (best case; real leaves are lopsided).
- NBA depth S2 (power ledger, not recomputed): 2027-05-22.

## Memory (`scripts/w141_1_rss_probe.py`, LOCAL macOS, 60 real NHL games / 180 NBA rows, three runs)
- NHL routing process: 297 MB off / 297 MB on (peak is the NHL store state both ways; the PAM provider adds nothing measurable). NBA routing process: **24 MB off -> 51 MB on (+27 MB)** (PAM records + archive vendor load per process).
- Box budget before switching on: `mem_sample_read` must read GREEN (hourly minima >= 250 MB, 0 OOM kills) AND the lowest hour of the last 24 h >= 280 MB (floor + 27 MB + margin), because the NBA writers (pregame t1-t3, player points t1-t3) each grow by ~27 MB. **Box today (12-04 07:09Z read): NOT GREEN** (min 23 MB 12-02, 9 of the last 24 hourly minima under 250 MB, latest 12-04 00Z). Do not switch on yet.

## Window checklist
1. After a GREEN `mem_sample_read` and `deploy_truth_read`: uncomment the three lines in `deploy/demo_fill.env`, deploy.
2. Check a new route row carries `router.filter_leaves` (NHL KXNHLTOTAL; NBA rows show `unknown>unknown`, expected until GG-2046).
3. A week of rows, THEN `PM_SPLIT_POOLING` (W138.2 order). Never before: the splits would look tested.

## NOT verified
- Nothing on the box: no flag-on row, no box RSS (the probe is local; macOS `ru_maxrss`, store dated 11-02), no box known-share. "Already logging" for NBA depth / props / NHL depth is read from the code and defaults, not from box rows.
- `deploy_truth_read` for THIS change not run (not merged / deployed when written; see the PR). The 07:09Z read is of the prior HEAD.
- NHL known share 60 / 60 is a late-October local slice; real share moves with goalie records and backups.
- Calendar rates are league-calendar arithmetic with even leaf shares, not a measured box yield; props assume ~10 priced player-games per game (PREREG).
- Local Python 3.9: `test_silent_arms_coverage.py` not run (no `tomllib`); CI runs it.

Pushback: switching on while the box memory is NOT GREEN would add 27 MB to six NBA writers; the checklist above gates it. Surface: no live component added. Dependencies: GG-2046 (NBA provider) before the NBA PAM / archive counts mean anything; GG-2047 at the `nba_engine_props_shadow_install`.
