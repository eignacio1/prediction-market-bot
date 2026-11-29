<!-- session-meta
task_id: W132.1
tier: STANDARD
timestamp: 2026-11-29T00:45:00Z
commit: b61d948
one_line_summary: W132.1: #609 confirmed on box; peaks measured; shadow dedup bounded (#612, #616, on box); post-slate verification and installs TO RUN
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
**Combo RFQ / combo shadow cause: NOT diagnosed.** Not read: combo logs, OOM-to-process mapping for 18:18Z 11-26. Next step: read the combo RFQ log and `journalctl -k` OOM lines for that window via a box task; fix in code if ours.
**TO RUN (step 3, after ~07:00Z):** box_memory_read, budget_read, silent_arms_read, one push each. GREEN = MemAvailable >= 250 MB at peak, 0 OOM kills/24 h, SURFACE BUDGET GREEN, both combo arms with rows. If not GREEN: next-biggest are web_dashboard (320 MB peak) and the 189 MB arm_orders readers; fix, merge on green, update GG-2014.
**TO RUN (steps 5-6):** installs (props_arm_orders -> nhl_inplay -> data_offload -> archive_dense -> mlb_board) only on GREEN; none filed. Then distance_read, d6_read, state_of_the_bot_read. mlb_board_install due by 2027-03-18.
**Not verified:** any post-fix memory number; combo arms; the NBA T1/T2 runners' new peaks.
