# Switch order for the 30 "switch"-gated items that are not dead files (W171.3, 2026-12-22)

**Nothing here was turned on.** R2 had 65 items gated "switch". 35 are Muse files that no code reads; they are now gate `no_reader` in
`RUNNING_INVENTORY.json`. These are the other 30 (10 box installs, 20 switches).

**Calls.** FLIP = feeds a test that can decide. HOLD = waits on something named. RETIRE = dead timer, superseded runner, or closed hypothesis.
"Memory" is filled only where a probe measured it; "not measured" means exactly that. A FLIP still waits for memory to clear and, for
order paths, for the approval already on file. Every box figure below comes from earlier handoffs and was not re-measured by this block.

## FLIP, sorted by what it lets us decide

| # | Items | What it records | Hypothesis it feeds | Can it reach its n this season? | Memory | What has to happen first |
|---|---|---|---|---|---|---|
| 1 | `install: board_draws_produce.py` | game draws, one game at a time | the chain under rows 2-4; also H-BOARD-NBA-1 and H-ANCHOR-CMP-1 (both drafts, not frozen) | H-BOARD-NBA-1 first look at 350 NBA games or more: yes | NHL dry run on the box about 166-170 MB; 11-game slate 154-156 MB | memory clears the evening gate (`board_engines_install` approved 12-21) |
| 2 | `install: run_board_challenger.py`, `PM_BOARD_CHALLENGER` | per-market engine price beside the serving price | same chain; both order tests below read these rows | yes for NBA and NHL | about 92 KB per game over the draws (laptop) | row 1 |
| 3 | `PM_PROPS_SHAPE_FAMILIES`, `PM_BOARD_PROP_SHAPES` | demo orders on routed player-prop shapes, and the shape price they need | **H-PROPS-SHAPE-1**, frozen 12-21 before any order | 184 games pooled: reachable through NBA. NFL rows are skipped until GG-2164 / GG-2165 are fixed | not measured | rows 1-2; `props_shape_orders_install` approved 12-21 with memory green |
| 4 | `install: run_engine_arm_orders.py`, `PM_ENGINE_ORDER_FAMILIES` | demo orders where the engine disagrees with the market, with fills | **H-ENGINE-ORDERS-1** | looks at 53 / 105 / 158 / 210 games with a fill per cell: NBA and NHL game lines can reach a look; NFL cannot pass look 1 | not measured | **the window freezes the PREREG first** (not frozen today); rows 1-2 |
| 5 | `PM_NHL_INPLAY_FLOW` | NHL in-play FLOW arm rows | **EXP-NHLINPLAY-003**, pre-registered 12-05 | 40 games and 300 FLOW rows per cell, forward only: yes | not measured | a memory probe (ARITH is installed; FLOW was never measured) |
| 6 | `PM_MULTIGAME_COMBO` | NBA multi-game combo prices | **EXP-NBAMULTI-001**, pre-registered 12-04 | 250 scored rows per leaf from 40 or more slate-days: reachable if started now | Mac fixture: about +21 MB on the combo writer after step 1; box not measured | step 1 of this block deployed and measured on the box |

Rows 1-4 are one switch-on in four steps. Stopping after row 2 buys logged prices and no fills.

## HOLD

| Item | What it records | Hypothesis | This season? | Why held |
|---|---|---|---|---|
| `install: run_board_challenger.py --board` | board-family engine prices | H-ANCHOR-CMP-1 (draft, supersedes H-BOARD-FAM-1) | NFL not judged this season | PREREG not frozen |
| `install: run_pot_of_gold.py` | longshot / parlay prices | H-COMBO-POOLED-1 (draft), EXP-NBACOMBO | unknown | box dry run hit the time limit under a 300 MB cap; peak not measured |
| `install: nfl_multigame_combo_shadow.py` | NFL multi-game combo prices | H-MULTIGAME-POOLED-1, superseded for scoring by the H-COMBO-POOLED-1 draft | unlikely: about 3-7 NFL slate-days left by 01-10 (derived) | draft not frozen. Install patch: `12_EXPLORATORY/pot_of_gold/switch_on_nfl/patches/` |
| `install: run_mlb_pregame_shadow.py --bands T1` | MLB T1 shadow rows | MLB T1 cells | no: MLB is idle until 2027 | season |
| `install: nhl_goalie_probe.yml` | when NHL goalies are confirmed | EXP-036 T3 timing (H-DEPTH-NHL-2 parked) | not verified whether the timing question was already answered | answer that first; runs on GitHub, no box memory |
| `PM_NBA_AVAILABILITY` | availability split | NBA lineup factor | lineup source is gone (GG-2070) | re-check after the Muse NBA lineup v2 re-emit, 12-23 |
| `PM_NFL_AVAILABILITY` | availability split, challenger | NFL | season ends about January | little left to log |
| `PM_ARM_COST_TABLE` | cost annotation per arm | none directly | n/a | the table is empty until `exec_backfill_net_read` fills it |
| `PM_BOARD_PLAYER_RUNGS` | player ladder anchors | none frozen | n/a | no frozen test names it |
| `PM_LEAF_MAP_NEXT` | next leaf map beside v1 | router successor (LEAF-MAP-FWD) | n/a | frozen router books are open |
| `PM_SPLIT_POOLING` | pooled split estimates | H-ROUTER-2 (looking) | needs a week of leaf rows first | `PM_FILTER_LEAVES` and the split logs are not on |
| `PM_PLACEMENT_BRANCH` | lets layer-7 placement change orders | H-EXEC-4 / H-EXEC-5 | n/a | changes a live order path while H-EXEC-4 is frozen |
| `PM_PAM_NFL_LOG` | NFL player-matrix field (cheap) | H-DEPTH-PAM-6 | no: 219 QB-games per leaf, checkpoint end 2027 | cannot decide this season |
| `PM_NBA_ARCHIVE_ZONES` | NBA shot-zone split | H-DEPTH-ARCH-2 (exploratory; forward rows are the real test) | detectable effect 0.09-0.14 per leaf | its data file is not on the box |
| `PM_NFL_COVERAGE_SPLITS` | NFL coverage split | H-DEPTH-NFL-COV-1 | no: 12-19 seasons | cannot decide |
| `PM_NFL_PAM_WR_SPLITS` | NFL receiver matrix split | H-DEPTH-PAM-WR-1 | no: 8.5-24 seasons | cannot decide |

## RETIRE (a proposal; nothing was removed)

| Item | Why |
|---|---|
| `install: systemd t4-mlb.timer` | dead since 07-04; the service runs persistently instead |
| `install: post_game_resolve.yml` | paused since 07-29 (T-399), manual only |
| `PM_SLATE_COVERAGE` | nothing reads it; W144.2 said no live use was built |
| `PM_PROPS_C1` | EXP-047-C1 retro 11-23: hypothesis closed for the uniform rule (parked for R&D); points carries into EXP-047-C2 (`PM_PROPS_C2`) |
| `PM_NHL_ARCHIVE_XG` | H-DEPTH-NHL-XG-1: hypothesis closed (EXP-W152.3-NHLXG-1, parked for R&D) |

**Related, not one of the 30:** `PM_PAM_SPLITS`, `PM_ARCHIVE_SPLITS` and `PM_FILTER_LEAVES` are memory-gated. Turning them on starts the
H-DEPTH-NBA-S7 clock, so they are the first candidates when memory clears.

**Count:** FLIP 9 items (6 rows), HOLD 16, RETIRE 5.
