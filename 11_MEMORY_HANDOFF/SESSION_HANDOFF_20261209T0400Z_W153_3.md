<!-- session-meta
task_id: W153.3
tier: STANDARD
timestamp: 2026-12-09T04:00:00Z
commit: see PR
one_line_summary: W153.3: RUNNING R1 / R2 is now a number - 282 built components inventoried by phase x kind; cell runners 65 / 72 running (B1H); every other kind needs the box run (TO RUN)
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: RUNNING (R1 / R2; PROOF-adjacent measurement, not a pillar)
gap_measure: R1 running / built per phase x kind; R2 off + not-writing items with gate and age
gap_delta: none opened or closed; 4 items below are candidates for a gap (see "Findings")
pattern_sweep: PM_* keys swept across src/ and scripts/ (43 found, all classified; tests/test_running_inventory.py fails on any new unclassified key); deploy/ and .claude/ hold no PM_* switch definitions beyond the env mirror already read
surface_delta: 0 (read-only script + data file + test; no cron, service, box task or switch)
-->

# Handoff W153.3 - MEASURE: R1 / R2 (built vs running)

**Built:** `scripts/running_inventory.py`, `02_ARCHITECTURE_DESIGN/RUNNING_INVENTORY.json` (data, 282 items), the R1 / R2 rows in `scripts/distance_to_optimum.py`
(own section `running()`), `tests/test_running_inventory.py`. Default-OFF: nothing new runs anywhere; R1 / R2 print in `distance_read` once this is on the box.

## First R1 table (basis: cell runners from box result 20261208T050921Z_distance_read, ran 2026-12-08 05:09Z; everything else needs the box run)
Window = B1H grace 36 h. Never pooled. "no readback" = no evidence path is defined for the item (itself a finding).

| phase | kind | running / built | not writing | off | no readback | needs box | other |
|---|---|---|---|---|---|---|---|
| incident | cell_runner | **65 / 72** | 4 (NFL ARITH) | 3 (2 blocked, 1 dark) | 0 | 0 | 4 MLB out of season, 4 NFL FLOW identity-copy (not counted) |
| incident | tree_split | 0 / 13 | 0 | 9 | 4 | 0 | |
| incident | logging_key | 0 / 3 | 0 | 3 | 0 | 0 | |
| incident | order_path | n/a / 9 | 0 | 1 | 7 | 1 | |
| incident | engine_model | n/a / 3 | 0 | 2 | 0 | 1 | |
| incident | box_install | n/a / 49 | 0 | 4 | 1 | 44 | |
| preparation | engine_model | n/a / 16 | 0 | 2 | 13 | 1 | |
| preparation | logging_key | 0 / 2 | 0 | 2 | 0 | 0 | |
| preparation | box_install | n/a / 31 | 0 | 4 | 7 | 20 | |
| preparation | muse_intake | 0 / 39 | 0 | 38 | 1 | 0 | |
| post_incident | logging_key | 0 / 3 | 0 | 3 | 0 | 0 | |
| post_incident | box_install | n/a / 34 | 0 | 4 | 0 | 30 | |

The cell-runner row equals B1H (65 writing). A "0 / N" is a real zero (every item is switched off); "n/a" means the box has to read it, never 0.
R2: 79 items off or not writing. By gate: memory 6 · approval 10 · look 4 · switch 53 · defect 6.

## Ten oldest R2 items (age = days since first commit / delivered)
1. 183 d `post_game_resolve.yml` workflow - paused 2026-07-29 (T-399), manual dispatch only - gate: switch
2. 165 d `t4-mlb.timer` systemd - enabled but dead since 2026-07-04, service runs persistently - gate: switch
3. 67 d `run_mlb_pregame_shadow.py --bands T1 --refresh` cron - paused - gate: switch
4. 64 d `nhl_goalie_probe.yml` workflow - paused - gate: switch
5. 64 d `PM_NBA_SETTLE_KALSHI_FALLBACK` - OFF until step 1 shows 0 disagreements + a DECISION_LOG line - gate: look
6. 50 d `PM_PAM_NFL_LOG` - logged field, default OFF - gate: switch
7. 40 d `PM_NBA_V4` - NBA engine v4, OFF waiting on box memory - gate: memory
8-10. 36 d each: Muse MLB assets `muse_mlb_bullpen_availability`, `muse_mlb_closing_lines_probables_timing`, `muse_mlb_compound_splits_the_conceptual_layer` - delivered, no code reads them - gate: switch (no better class exists)

The four not-writing NFL ARITH cells have no age (B1H gives no last-row time); they print under R2 once the box run reports them.

## Findings (the window decides what becomes a gap)
- **38 of 39 Muse groups have no consumer** in ASSET_REGISTRY: built, delivered, read by nothing. muse_intake R1 is 0 / 39 by that definition.
- **No readback exists for 33 items** (13 engine/PAM assets, 7 order switches, 4 tree splits, 8 installs without a `writes` path, etc.). Until each gets an evidence path they cannot count as running.
- Several items show gate "switch" because the code names no look, approval or memory condition ("W151.4 BUILT OFF, nothing named"). That is the weakest gate class; they are the first to ask Earl about.
- 1 default-ON kill switch and 5 selectors are excluded with reasons (inventory `excluded_keys`).

## Decisions I made that the window should confirm
1. **Phase mapping for installs** is by registry pillar (BREADTH / EXECUTION -> incident, DEPTH / PLUMBING -> preparation, PROOF -> post-incident); the registry states no phase. PLUMBING has no phase in DOCTRINE s1a; I put it in preparation and marked `phase_basis` on every item.
2. **A cron whose only product is a log counts as running when its log is inside its `max_age_h`** (36 h default, 8 d for weekly / day-of-week jobs). That is weaker than "rows": it is printed as its own evidence class. Say so if you want it moved to "no readback".
3. Out-of-season MLB items are not counted (same as B1H).
4. Age for a not-writing item = days since its last row; for an off item = days since first commit. Cells have no first-commit date.

## TO RUN (window, outside 16Z-04Z; nothing here is heavy but the box needs this branch deployed first)
- `distance_read` after this merges and deploys: fills the "needs box" column (44 + 30 + 20 installs, 3 engines, 1 order path). Streams ledger tails only (12 files x 256 KB per evidence path, ~14 paths); the cell part is B1H's existing read. Not run by me: the box runs deployed main, so a run now would not contain this code.

## Not verified
- Box numbers for every kind except cell runners (above). Evidence paths for the router-row field (`router.filter_leaves`), `exp_output/PREGAME_SHADOW_NFLV3`, `NBA_ENGINE_LIVE_V4`, `COMBO_SHADOW/*`, `logs/arm_orders/orders.jsonl` are read from code, not from a box listing; a "not writing" result on first box run is a map question first (same caveat as B1H's map).
- `ARM_*` / `PM_*` ON/OFF comes from the repo mirror (deploy/demo_fill.env and live registry command lines), not from the box's environment.
- Tests: 87 pass locally on the touched files plus the ledger-read guards; full suite not run (local pyarrow / NumPy mismatch breaks collection of unrelated tests). CI is the check.
- Python 3.11 used; the machine default is 3.9 and cannot import the registry TOML.
