<!-- session-meta
task_id: W132.1
tier: STANDARD
timestamp: 2026-11-29T00:45:00Z
commit: 054ee0d
one_line_summary: W132.1: #609 confirmed on box; peaks measured; shadow dedup bounded (#612, #616, on box); combo fetch bounded (#617, merged, NOT on box: cron-only scripts don't trigger a pull); post-slate verification and installs TO RUN
gg_touched: GG-2014 (numbers written, still OPEN)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: none moved (PLUMBING: box memory)
gap_measure: MemAvailable at NBA peak, OOM kills/24h, SURFACE BUDGET colour
gap_delta: none measured post-slate yet
pattern_sweep: streamed + run_id-bounded dedup in CellLedger._load and nhl_shadow_eval.append_rows. Not swept: web_dashboard, arm_orders 189 MB readers.
surface_delta: 0
-->
# Handoff W132.1 - box fixed before the slate; verification and installs TO RUN

**Done:** queue replaced on main (b2fbd0e). Box HEAD contains ab772a2 (#609) and now b61d9483 (#616; `20261129T0034` deploy_truth_read). Memory before (00:03-00:17Z): 72-107 MB free, 34-35 OOM kills/24 h, NBA pregame T3 peak 468 MB, NHL T3 676/400 MB. Inputs are small (NBA 6.8 MB, NHL 104 MB); ledgers (12 x 39-78 MB) are the driver. Fix: dedup holds only the current run_id's keys (exact). #612 NHL streamed dedup + data-input sizes in box_memory_read; #616 run_id-bounded keys. CI green on both. Numbers in GG-2014.
**Combo cause (partly diagnosed).** Combo SHADOW is working: cron `41 * * * *` wrote `COMBO_SHADOW_RUN` rows 88/156/263 (1/2/3 games) on 11-28; 0-row runs earlier were no games in window, so the earlier silent-arm flag was timing. Combo RFQ demo (`17 18 * * *`) last ran 11-26 18:18Z (3 created, 3 quoted, 1 accepted, 1 executed; fetched 80000, same_game 8); no log line for 11-27 or 11-28 18:17Z. Suspected, NOT proven: OOM kill (it held ~80,000 market dicts to keep 8) or a held flock. Fix merged (#617): filter while paging, fetched count kept, same rows. **Deploy gap found:** the box did NOT pull #617 (box HEAD 651533d1, `deploy_truth_read` 20261129T0057Z and recheck: "behind origin/main, no file a service uses differs"). Cron-only scripts do not trigger a pull, so `combo_rfq_demo.py` on the box stays old until some service-file change lands. Needs a deploy-trigger decision (GG filed in the same wave if not already). 11-29 18:17Z RFQ run is therefore expected to run old code unless something pulls first. Not verified: OOM timestamps at 18:17Z 11-27/28 (box_memory_read prints only the last 12 kills).
**TO RUN (step 3, after ~07:00Z):** box_memory_read, budget_read, silent_arms_read, one push each. GREEN = MemAvailable >= 250 MB at peak, 0 OOM kills/24 h, SURFACE BUDGET GREEN, both combo arms with rows. If not GREEN: next-biggest are web_dashboard (320 MB peak) and the 189 MB arm_orders readers; fix, merge on green, update GG-2014.
**TO RUN (steps 5-6):** installs (props_arm_orders -> nhl_inplay -> data_offload -> archive_dense -> mlb_board) only on GREEN; none filed. Then distance_read, d6_read, state_of_the_bot_read. mlb_board_install due by 2027-03-18.
**Not verified:** any post-fix memory number; combo arms; the NBA T1/T2 runners' new peaks.
