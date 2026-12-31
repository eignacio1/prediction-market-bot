#!/usr/bin/env python3
"""RUNNING inventory and R1 / R2 (W153.3, CLAUDE.md "RUNNING - built vs running", DOCTRINE s1a). Read-only except ``--write``.

"How much of what is built actually runs" as a number. A component RUNS only when a readback shows a row newer than B1H's grace window
(distance_to_optimum.HONEST_GRACE_H, measured from its sport's last game start; for a component with no sport, from now). A registry status,
a ``status = "live"`` line or a switch line in a mirror file is never evidence of running (GG-2013): those only LIST candidates.

Inventory (committed as data: 02_ARCHITECTURE_DESIGN/RUNNING_INVENTORY.json) -- every BUILT component, by kind, with its phase
(preparation / incident / post-incident, DOCTRINE s1a) and the evidence path that would prove it runs:
  cell_runner   market_type_registry cells that are built (any status but not_implemented)           evidence: B1H, the cell's own ledger
  engine_model  engine / PAM assets and the engine switches                                           evidence: the engine's own ledger
  tree_split    split modules behind their PM_* flag, and the tree data the assets register          evidence: a router-row field
  logging_key   default-OFF PM_* keys that add a logged field or ledger                              evidence: a router-row field / the ledger
  order_path    the ARM_* / PM_* order switches                                                       evidence: the arm-order ledger
  box_install   RUNTIME_REGISTRY components (live and paused; retired is not built)                   evidence: the cron's own log, inside max_age_h
  muse_intake   ASSET_REGISTRY muse_group assets                                                     evidence: a code reader (none = built, not read)
The PM_* keys are found by reading the code (``discover_pm_keys``) and every key is classified here as a default-OFF switch (an inventory item)
or as something else (a default-ON kill switch, a path or source selector) with the reason: a key found in the code and in neither table fails
tests/test_running_inventory.py, so a new switch cannot be built without being counted.

States: running | not_writing (installed, no row in the window) | off (built, switched / paused / gated) | unverifiable (no readback defined)
| n/a (this checkout holds no ledgers: the box computes it) | out_of_season (MLB, not counted) | identity_copy (NFL FLOW, not counted).
Gate "no_reader" (W171.3): a delivered file no code reads; there is nothing to switch on.
Gate "season" (W155.5): paused for the sport's off-season on purpose (t4-mlb); counted built-OFF, not out of season.
R1 = running / built per phase x kind, never pooled. R2 = every off and not_writing item with its gate and its age.

Usage: python3 scripts/running_inventory.py [--repo PATH] [--write] [--check] [--json] [--r2]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

REPO = Path(__file__).resolve().parent.parent
INVENTORY_REL = "02_ARCHITECTURE_DESIGN/RUNNING_INVENTORY.json"
RUNTIME_REL = "02_ARCHITECTURE_DESIGN/RUNTIME_REGISTRY.toml"
ASSET_REL = "02_ARCHITECTURE_DESIGN/ASSET_REGISTRY.toml"
RESULTS_REL = "04_EXECUTION/BOX_TASKS/results"
DEMO_ENV_REL = "deploy/demo_fill.env"

KINDS = ("cell_runner", "engine_model", "tree_split", "logging_key", "order_path", "box_install", "muse_intake")
PHASES = ("preparation", "incident", "post_incident")
GATES = ("memory", "approval", "look", "switch", "defect", "no_path", "season", "no_reader")
PILLAR_PHASE = {"BREADTH": "incident", "EXECUTION": "incident", "DEPTH": "preparation", "PROOF": "post_incident", "PLUMBING": "preparation"}
MAX_FILES = 12            # newest files read per ledger evidence (bounded, streaming tails only)
TAIL_BYTES = 262144
TIME_KEYS = ("ts_utc", "ts", "timestamp", "logged_at")

# --------------------------------------------------------------------------- the PM_* keys, classified (read from code, 2026-12-08)
# Default-OFF on/off switches become inventory items. ``text`` is the gate as the code's own comment / the env mirror states it.
_LEAVES = {"type": "ledger", "dir": "exp_output/PREGAME_SHADOW", "glob": "NBA_*.jsonl", "field": "router.filter_leaves", "sport": "NBA"}
_MEM = "OFF until the window turns it on after a GREEN box memory read (deploy/demo_fill.env comment)"
SWITCHES: dict[str, dict] = {
    "PM_FILTER_LEAVES": dict(kind="logging_key", phase="incident", gate="memory", text=_MEM, defined_in="src/prediction_market_bot/decision_trees/filter_supply.py", evidence=_LEAVES),
    "PM_PAM_SPLITS": dict(kind="tree_split", phase="incident", gate="memory", text=_MEM, defined_in="src/prediction_market_bot/decision_trees/pam_splits.py", evidence=_LEAVES),
    "PM_ARCHIVE_SPLITS": dict(kind="tree_split", phase="incident", gate="memory", text=_MEM, defined_in="src/prediction_market_bot/decision_trees/filter_supply.py", evidence=_LEAVES),
    "PM_NFL_COVERAGE_SPLITS": dict(kind="tree_split", phase="incident", gate="switch", text="W144.1 pre-committed; OFF until the window turns it on (logging_switches.py)", defined_in="src/prediction_market_bot/decision_trees/nfl_coverage_splits.py", evidence=None),
    "PM_SLATE_COVERAGE": dict(kind="logging_key", phase="incident", gate="switch", text="DEAD (W174.6): nothing reads it (logging_switches.DEAD_KEYS); W144.2 built no live use", defined_in="src/prediction_market_bot/decision_trees/logging_switches.py", evidence=None),
    "PM_MULTIGAME_COMBO": dict(kind="logging_key", phase="incident", gate="switch", text="W144.4 pre-committed; OFF until the window turns it on (logging_switches.py)", defined_in="scripts/nba_combo_shadow.py", evidence=None),
    "PM_ENGINE_ORDER_FAMILIES": dict(kind="logging_key", phase="incident", gate="switch", text="W167.1 default empty (OFF): families whose engine-routed rows place flat $1 DEMO orders (H-ENGINE-ORDERS-1); Kelly 0; the window sets it", defined_in="src/prediction_market_bot/decision_trees/engine_arm_orders.py", evidence=None),
    "PM_BOARD_CHALLENGER": dict(kind="logging_key", phase="incident", gate="switch", text="W160.1 pre-committed; OFF until the window turns it on (engine price routed beside the serving price, Kelly 0, no orders)", defined_in="src/prediction_market_bot/board_draws/challenger.py", evidence=None),
    "PM_GAME_BOARD": dict(kind="logging_key", phase="post_incident", gate="switch",
                         text="Wave 190 default OFF: one game's every line x arm, each at its own price and horizon; its own caller writes its own file; on, or a list of stages; no order reads it",
                         defined_in="src/prediction_market_bot/decision_trees/game_board/__init__.py", evidence=None),
    "PM_GAME_PATH": dict(kind="logging_key", phase="post_incident", gate="switch",
                         text="Wave 189 default OFF: each cell's decision from the sport's shared game, logged beside today's as game_decision; on, or a list of parts; no order reads it",
                         defined_in="src/prediction_market_bot/decision_trees/game_path/__init__.py", evidence=None),
    "PM_ONE_MACHINE": dict(kind="logging_key", phase="post_incident", gate="switch",
                           text="logs the game-line choice that asks about our price, the other lines and the move, beside the old router (W183.2)",
                           defined_in="src/prediction_market_bot/decision_trees/line_answers.py", evidence=None),
    "PM_SPLIT_NET": dict(kind="logging_key", phase="post_incident", gate="switch", text="W172.5 default OFF: logs the held-out net of the arm a kept filter split chose (router.split_net); no tree / side / size change", defined_in="src/prediction_market_bot/decision_trees/split_net.py", evidence=None),
    "PM_SAME_GAME_DRAWS": dict(kind="order_path", phase="post_incident", gate="switch", text="W173.5 default OFF: same-game draws for game-line legs and a variance-neutral cut of the arm-order stake (never raises it); Kelly 0, no limit changed", defined_in="src/prediction_market_bot/c4_risk_engine/slate_exposure.py", evidence=None),
    "PM_PAPER_STAKE": dict(kind="logging_key", phase="post_incident", gate="switch", text="W177.4 default OFF: paper_stake_usd / why / evidence step on arm-order log rows, sized by forward-look evidence; no order reads it, placed stake unchanged, Kelly 0", defined_in="src/prediction_market_bot/c4_risk_engine/paper_stake.py", evidence=None),
    "PM_ARM_COST_TABLE": dict(kind="logging_key", phase="post_incident", gate="switch", text="W166.3 default OFF: attaches the frozen arm-cost row (backfilled taker cost, fill share, evidence id) to the Route; annotation only, no tree / side / size change; table is empty until exec_backfill_net_read has run", defined_in="src/prediction_market_bot/decision_trees/arm_costs/__init__.py", evidence=None),
    "PM_RESTING_ARM": dict(kind="logging_key", phase="preparation", gate="switch",
                           text="W185.1 default OFF: the hourly NBA props run writes declared resting NO orders (EXP-NBAREST-001) and board player rows carry a resting answer; no order",
                           defined_in="src/prediction_market_bot/decision_trees/arm_costs/resting.py", evidence=None),
    "PM_REST_TREE": dict(kind="logging_key", phase="preparation", gate="switch",
                         text="W185.2 default OFF: a NBA player-prop row may carry the rest choices file's pick beside the simple rule's; no order; no runner calls it yet",
                         defined_in="src/prediction_market_bot/decision_trees/rest_answers.py", evidence=None),
    "PM_NFL_AVAILABILITY": dict(kind="logging_key", phase="incident", gate="switch", text="W169.4 default OFF (challenger only): listed-inactive NFL players' usage moves to teammates by the W168.4 measured shares in the board draws; Kelly 0, no orders", defined_in="src/prediction_market_bot/board_draws/box_sources.py", evidence=None, sport="NFL"),
    "PM_NFL_GAME_RATING": dict(kind="logging_key", phase="incident", gate="switch", text="W180.2 ON 2026-12-25 in run_board_engines.py (operator 11:13 PT): our NFL margin and total (teams, expected passer, starters out, wind, stakes) is stamped beside the market's in the NFL draw stamps; moves no price, centre or order; needs a weekly ratings file built off the box; Kelly 0", defined_in="src/prediction_market_bot/nfl_engine/game_rating.py", evidence=None, sport="NFL"),
    "PM_NFL_OWN_CENTRE": dict(kind="logging_key", phase="incident", gate="switch", text="W182.3 default OFF: every NFL market gets a second price from the same simulated games reweighted to our margin and the market total, written only to exp_output/BOARD_OWN_CENTRE/; needs PM_BOARD_CHALLENGER and PM_NFL_GAME_RATING; no order or settle job reads it; Kelly 0", defined_in="src/prediction_market_bot/board_draws/own_centre.py", evidence=None, sport="NFL"),
    "PM_NFL_STARTER_FIX": dict(kind="logging_key", phase="incident", gate="switch", text="W182.3 default OFF: the passer loader takes GG-2191's corrected starting quarterbacks from data/reference/nfl_starter_corrections.csv; used by off-box rating builds only; Kelly 0", defined_in="src/prediction_market_bot/nfl_engine/passer.py", evidence=None, sport="NFL"),
    "PM_NFL_SEASON_STAKES": dict(kind="logging_key", phase="incident", gate="switch", text="W178.6 default OFF (challenger only): late-season starters' usage in the NFL board draws is scaled by the measured share-if-he-plays for what the team is playing for; needs the window's hooks in box_sources.py and producers.py and a Monday rerun; Kelly 0, no orders", defined_in="src/prediction_market_bot/nfl_engine/season_stakes_nfl.py", evidence=None, sport="NFL"),
    "PM_NFL_PLAYER_USAGE": dict(kind="logging_key", phase="incident", gate="switch", text="W179.6 ON 2026-12-25 in run_board_engines.py (operator 11:13 PT) (challenger only): NFL board draws take player shares, catch rates and yards per touch from the weekly usage table built off the box; needs a weekly table build; Kelly 0, no orders", defined_in="src/prediction_market_bot/nfl_engine/player_usage.py", evidence=None, sport="NFL"),
    "PM_NFL_SIM_V4": dict(kind="engine_model", phase="incident", gate="switch", text="W180.3 ON 2026-12-25 in run_board_engines.py (operator 11:13 PT) (challenger only): NFL board draws re-weight winning margins to how often they happen and give each team its own number of catches; Kelly 0, no orders", defined_in="src/prediction_market_bot/nfl_engine/board_v3.py", evidence=None, sport="NFL"),
    "PM_NFL_PLAYOFF_INPUTS": dict(kind="logging_key", phase="incident", gate="switch", text="W186.1 default OFF: the live football inputs that drop playoff games (player rates, matchup plays and book, pre-kickoff capture) take WC, DIV, CON and SB from the 2026 season; training filters and player-attribute builds unchanged; off is byte-identical", defined_in="src/prediction_market_bot/nfl_engine/playoffs.py", evidence=None, sport="NFL"),
    "PM_NFL_QB_KNOWN": dict(kind="engine_model", phase="incident", gate="switch", text="W186.1 default OFF: a new NFL starter counts in the second price from the day the change is public (data/reference/nfl_qb_change_dates.csv), with a fitted extra drop whose own gain was not shown; needs a ratings file built after W186.1; off is byte-identical; Kelly 0, no orders", defined_in="src/prediction_market_bot/nfl_engine/game_rating.py", evidence=None, sport="NFL"),
    "PM_NFL_WHO_IS_OUT": dict(kind="logging_key", phase="incident", gate="switch", text="W187.2 default OFF: NFL margin takes its starters-out, and receivers, backs and tight ends leave the player lines, from the dated who-is-out list; the :22/:52 injury job refreshes the list when the switch is in the second price's file; Kelly 0, no orders", defined_in="src/prediction_market_bot/nfl_engine/who_is_out.py", evidence=None, sport="NFL"),
    "PM_NFL_NAMED_PASSER": dict(kind="engine_model", phase="incident", gate="switch", text="W187.2 default OFF: a dated NFL starter change gives the named passer the passing lines and the benched man none (GG-2214); Kelly 0, no orders", defined_in="src/prediction_market_bot/nfl_engine/player_layer.py", evidence=None, sport="NFL"),
    "PM_NFL_TEAM_FOLLOW": dict(kind="engine_model", phase="incident", gate="switch", text="W183.1 default OFF (challenger only): NFL rushing yards, passing yards and passing touchdowns follow the team's expected points at their measured sizes; receivers, team lines and totals unchanged; Kelly 0, no orders", defined_in="src/prediction_market_bot/nfl_engine/draws_adapter.py", evidence=None, sport="NFL"),
    "PM_NHL_PLAYER_DRAWS": dict(kind="logging_key", phase="incident", gate="switch", text="W174.5 default OFF (challenger only): NHL board draws also carry goals / assists / points / saves per player, each prop priced alone (GG-2155); Kelly 0, no orders", defined_in="src/prediction_market_bot/nhl_engine/player_layer_v1.py", evidence=None, sport="NHL"),
    "PM_NHL_PLAYER_USAGE": dict(kind="logging_key", phase="incident", gate="switch", text="W180.5 default OFF (challenger only): NHL player draws take position-specific rates, role and power-play share from recent shifts, and who assists whom; needs PM_NHL_PLAYER_DRAWS and shifts in the store; Kelly 0, no orders", defined_in="src/prediction_market_bot/nhl_engine/player_usage_nhl.py", evidence=None, sport="NHL"),
    "PM_NHL_WHO_PLAYS": dict(kind="engine_model", phase="incident", gate="switch", text="W178.5 default OFF: NHL board draws shift goals for missing skater value (Muse nhl:injuries); failed its pass rule (RESULT_W178_5.md); Kelly 0, no orders", defined_in="src/prediction_market_bot/nhl_engine/who_plays_nhl.py", evidence=None, sport="NHL"),
    "PM_NHL_SCRATCHES": dict(kind="engine_model", phase="incident", gate="switch", text="W181.7 default OFF: who_plays_nhl adds the public NHL API right-rail scratches (publication time unknown; injured reserve mostly absent) to its injury rows, which the live team-form shift reads; NOT judged; Kelly 0, no orders", defined_in="src/prediction_market_bot/nhl_engine/who_plays_nhl.py", evidence=None, sport="NHL"),
    "PM_NHL_TEAM_FORM": dict(kind="engine_model", phase="incident", gate="switch", text="W179.3 ON 2026-12-25 in run_board_engines.py (operator 02:06 PT): NHL board draws shift goals for current form and missing skaters (passed its held-out test on results, 12_EXPLORATORY/nhl_price_179/RESULT_W179_3.md); replaces PM_NHL_WHO_PLAYS when on; Kelly 0, no orders", defined_in="src/prediction_market_bot/nhl_engine/team_form_nhl.py", evidence=None, sport="NHL"),
    "PM_BOARD_FACTS": dict(kind="logging_key", phase="post_incident", gate="switch", text="W180.6 default OFF (challenger only): game facts from filter_supply on every board row, under the game's own event name; logged only, no tree / side / size / order change", defined_in="src/prediction_market_bot/board_draws/challenger.py", evidence=None),
    "PM_BOARD_SECOND_PRICE": dict(kind="logging_key", phase="post_incident", gate="switch", text="W184.2 default OFF: after the morning board run, a second price with deploy/board_switches_184.env goes to its own draws root and ledger; choices read it only for sports named in PM_BOARD_SECOND_LEADS; the first pass is unchanged; Kelly 0, no orders", defined_in="scripts/run_board_engines.py", evidence=None),
    "PM_BOARD_LOW_MEM": dict(kind="logging_key", phase="post_incident", gate="switch", text="W182.6 default OFF: the morning board run holds less memory (C allocator; only the slate's own quotes are loaded; W187.1: box.json trimmed and loaded once, team history from last season); same rows and draws; no price, tree or order change", defined_in="scripts/run_board_engines.py", evidence=None),
    "PM_BOARD_GAME_QUOTES": dict(kind="logging_key", phase="incident", gate="switch", text="W181.5 default OFF: the morning board run also writes each game's quotes to exp_output/BOARD_NEAR so the near-start look can state the move since the morning; no price, row, tree or order change", defined_in="scripts/run_board_engines.py", evidence=None),
    "PM_BOARD_PLAYER_RUNGS": dict(kind="logging_key", phase="incident", gate="switch", text="W164.2 default OFF (challenger only): anchors each quoted player's main rung too; OFF is the game-lines-only anchor byte for byte; Kelly 0, no orders", defined_in="src/prediction_market_bot/board_draws/challenger.py", evidence=None),
    "PM_REASON_SCORE": dict(kind="tree_split", phase="incident", gate="switch",
        text="W177.2 default OFF: record one score from all reasons on NBA game rows; failed its held-out test, changes no route",
        defined_in="src/prediction_market_bot/decision_trees/reasons.py", evidence=None),
    "PM_PROPS_CONTEXT": dict(kind="logging_key", phase="post_incident", gate="switch", text="W176.4 default OFF: player type, role and who is out on NBA / NFL / NHL prop rows; logged only, no tree / side / size / order change; NBA reads the ESPN box store and Muse lineups / injuries", defined_in="src/prediction_market_bot/decision_trees/props_context_data.py", evidence=None),
    "PM_PROPS_TONIGHT": dict(kind="logging_key", phase="preparation", gate="switch", text="W179.2 default OFF: tonight's expected minutes given who is listed out, on NBA player-prop rows; logged only, no tree / side / size / order change", defined_in="src/prediction_market_bot/nba_engine/prop_minutes.py", evidence=None, sport="NBA"),
    "PM_NBA_SHOT_MATCHUP": dict(kind="engine_model", phase="preparation", gate="switch", text="W177.6 default OFF: NBA player means move with where the player shoots and how the opponent guards those spots (logged C2 props rows, board rosters); no demo order reads it; Kelly 0", defined_in="src/prediction_market_bot/nba_engine/shot_matchup.py", evidence=None, sport="NBA"),
    "PM_BOARD_PROP_SHAPES": dict(kind="logging_key", phase="incident", gate="switch", text="W165.5 / W166.1 default OFF (challenger only): prices each player-prop row by its measured (sport, stat) shape and fills the prop_shape* columns; Kelly 0, no orders", defined_in="src/prediction_market_bot/board_draws/prop_shapes.py", evidence=None),
    "PM_NFL_PAM_WR_SPLITS": dict(kind="tree_split", phase="incident", gate="switch", text="W145.3 pre-committed; OFF until the window turns it on (logging_switches.py)", defined_in="src/prediction_market_bot/decision_trees/filter_supply.py", evidence=None),
    "PM_NHL_SHAPE_V2": dict(kind="engine_model", phase="incident", gate="switch", text="W181.3 default OFF: home/away goals move slightly against each other and periods are linked (new draws model id); OFF is byte-identical; passed legs may then price together (price.refused_together)", defined_in="src/prediction_market_bot/nhl_engine/board_draws_v1.py", evidence=None, sport="NHL"),
    "PM_NHL_ENDGAME": dict(kind="engine_model", phase="incident", gate="switch", text="W182.4 default OFF: the NHL regulation score is built in three pieces with the last five minutes scored by the current score (new draws model id); same expected goals and winner price; OFF is byte-identical", defined_in="src/prediction_market_bot/nhl_engine/board_draws_v1.py", evidence=None, sport="NHL"),
    "PM_NHL_SOURCE_STAMP": dict(kind="logging_key", phase="incident", gate="switch", text="W186.2 default OFF: every NHL board-draws row names the goalie file it read and its age, and says whether absences came from an injury file or are unknown (GG-2205); labels only, no price moves; Kelly 0, no orders", defined_in="src/prediction_market_bot/nhl_engine/board_draws_v1.py", evidence=None, sport="NHL"),
    "PM_BOARD_SECOND_LEADS": dict(kind="logging_key", phase="post_incident", gate="switch", text="W188.1 default OFF ('on' or a list, 'nhl,nfl'): the choices read the second price's saved games for the named sports; changed by the rule in 12_EXPLORATORY/price_race_188/SPEC.md; no orders, Kelly 0", defined_in="src/prediction_market_bot/decision_trees/line_answers.py", evidence=None),
    "PM_NHL_LATE_REPRICE": dict(kind="engine_model", phase="preparation", gate="switch", text="W187.3 default OFF: the board run saves each NHL game's priced inputs and a late pass re-prices a game when its goalie is named or changes, before the start; needs PM_MUSE_SNAPSHOT_VENDOR; challenger only, Kelly 0, no orders", defined_in="src/prediction_market_bot/board_draws/box_sources.py", evidence=None, sport="NHL"),
    "PM_MUSE_STATUS_ROWS": dict(kind="logging_key", phase="incident", gate="switch", text="W187.3 default OFF: a Muse goalie file that carries a *_status column in place of *_confirmed is accepted and read; off, it is refused as before", defined_in="src/prediction_market_bot/archive_intake/snapshots.py", evidence=None, sport="NHL"),
    "PM_NHL_INPLAY_FLOW": dict(kind="engine_model", phase="incident", gate="switch", text="W145.4 pre-committed (T4NHL-FLOW); OFF until the window turns it on", defined_in="src/prediction_market_bot/c3_forecasting/nhl_inplay_flow.py", evidence=None, sport="NHL"),
    "PM_LEAF_MAP_NEXT": dict(kind="logging_key", phase="post_incident", gate="switch", text="DEAD (W174.6): nothing reads it (logging_switches.DEAD_KEYS); W146.2 wired no next map to it", defined_in="src/prediction_market_bot/decision_trees/logging_switches.py", evidence=None),
    "PM_NBA_SETTLE_KALSHI_FALLBACK": dict(kind="logging_key", phase="post_incident", gate="look", text="W146.5: OFF until step 1 shows 0 disagreements and a DECISION_LOG line accepts it (demo_fill.env)", defined_in="scripts/run_nba_pregame_shadow_settle.py", evidence=None, sport="NBA"),
    "PM_NFL_V3_SPLITS": dict(kind="tree_split", phase="incident", gate="memory", text="W148.3: OFF until the window turns it on (memory gate); needs PM_NFL_ENGINE_V3 on (demo_fill.env)", defined_in="src/prediction_market_bot/decision_trees/nfl_v3_splits.py", evidence=None, sport="NFL"),
    "PM_NFL_ENGINE_V3": dict(kind="engine_model", phase="preparation", gate="switch", text="NFL engine v3 challenger; operator turned it ON 12-04 (demo_fill.env); shadow only", defined_in="src/prediction_market_bot/nfl_engine/board_v3.py", evidence={"type": "ledger", "dir": "exp_output/PREGAME_SHADOW_NFLV3", "glob": "*.jsonl", "sport": "NFL"}, sport="NFL"),
    "PM_NBA_SEASON_SHIFTS": dict(kind="engine_model", phase="preparation", gate="switch", text="W178.4 ON 2026-12-25 in run_board_engines.py (operator 02:06 PT) (challenger only): form, stakes and player value added to the NBA engine means at committed weights (W179.1: form, stakes and back-to-back on the margin, form on the total); needs PM_NBA_WHO_PLAYS; Kelly 0, no orders", defined_in="src/prediction_market_bot/nba_engine/season_shifts.py", evidence=None, sport="NBA"),
    "PM_POG_PAIR_PRICE": dict(kind="logging_key", phase="incident", gate="switch",
                              text="W181.6 tested two-leg parlay pair price logged inside the pot-of-gold row's rule block; the runner is paused; no order",
                              defined_in="scripts/run_pot_of_gold.py", evidence=None),
    "PM_PARLAY_LINKS_V2": dict(kind="logging_key", phase="preparation", gate="switch",
                               text="W184.5 default OFF: each logged parlay row carries buy, sell or pass from its market legs and tested links; no order",
                               defined_in="scripts/run_parlay_log.py", evidence=None),
    "PM_ONE_MACHINE_PLAYERS": dict(kind="logging_key", phase="preparation", gate="switch",
                                   text="W183.3 default OFF: player, parlay and NHL team-total rows carry their cell's five scored arms from decision_trees/choices; parlays judged on market legs and tested links; no order",
                                   defined_in="src/prediction_market_bot/board_draws/challenger.py", evidence=None),
    "PM_FRESH_WORTH": dict(kind="logging_key", phase="preparation", gate="switch",
                           text="W185.5 default OFF: a player or NHL team-total row's choice uses each arm's worth moved by its own settled nights (exp_output/LESSONS/night.jsonl, written by results_back), inside fixed bounds; no model changes, no order",
                           defined_in="src/prediction_market_bot/decision_trees/arm_costs/fresh.py", evidence=None),
    "PM_NBA_PROPS_V2": dict(kind="logging_key", phase="preparation", gate="switch",
                            text="W180.1 v2 prop price (tonight's minutes and per-minute rate) logged beside the old prices; no order",
                            defined_in="src/prediction_market_bot/nba_engine/props_v2.py", evidence=None, sport="NBA"),
    "PM_NBA_NO_REPORT_PRICE": dict(kind="engine_model", phase="preparation", gate="switch", text="W181.1 default OFF: with PM_NBA_WHO_PLAYS on and no injury report or lineup yet, the NBA board price keeps form and stakes (nobody ruled out, row says NO_REPORT_YET); challenger only, no order", defined_in="src/prediction_market_bot/nba_engine/who_plays.py", evidence=None, sport="NBA"),
    "PM_NBA_TOTAL_V2": dict(kind="engine_model", phase="preparation", gate="switch", text="W182.7 default OFF: with PM_NBA_WHO_PLAYS on, the NBA board total is moved toward one built from possessions, points per possession and tonight's players; the margin is not touched; challenger only, no order", defined_in="src/prediction_market_bot/nba_engine/total_v2.py", evidence=None, sport="NBA"),
    "PM_NBA_TRIES": dict(kind="engine_model", phase="preparation", gate="switch", text="W184.4 default OFF: shots and touches a player should get tonight (recent form in tries, never makes) move the NBA player means in the board's shared game and the v2 prop price; game margin and total untouched; challenger only, no order", defined_in="src/prediction_market_bot/nba_engine/shot_volume.py", evidence=None, sport="NBA"),
    "PM_NBA_SETTLED_FORM": dict(kind="engine_model", phase="preparation", gate="switch", text="W186.3 default OFF, needs PM_NBA_TRIES: a settled player's downward form counts for nothing and his missing minutes mostly come back; the board's shared game then draws the prop's minutes; game margin and total untouched; challenger only, no order", defined_in="src/prediction_market_bot/nba_engine/player_form.py", evidence=None, sport="NBA"),
    "PM_NBA_TRIM_CENTRE": dict(kind="engine_model", phase="preparation", gate="switch", text="W187.1 default OFF: the NBA shared game still moves minutes to the bench in blowouts, but each player's average stays the minutes the prop is priced on; morning and late pass; game margin and total untouched; challenger only, no order", defined_in="src/prediction_market_bot/nba_engine/joint.py", evidence=None, sport="NBA"),
    "PM_NBA_TEAM_MINUTES": dict(kind="engine_model", phase="preparation", gate="switch", text="W189.4 default OFF: each NBA team's expected minutes add to 240 (listed men plus the minutes of men off the list) before anything is priced, each mean moving with its man's minutes; morning and late pass; challenger only, no order", defined_in="src/prediction_market_bot/nba_engine/who_plays.py", evidence=None, sport="NBA"),
    "PM_NBA_SOLVE_POINTS": dict(kind="engine_model", phase="preparation", gate="switch", text="W188.4 default OFF: in a team-game with room the NBA shared game draws each player's mean points at his price (stars were cut when prices nearly filled the team total); morning and late pass; challenger only, no order", defined_in="src/prediction_market_bot/nba_engine/joint.py", evidence=None, sport="NBA"),
    "PM_NBA_THREE_FLOOR": dict(kind="engine_model", phase="preparation", gate="switch", text="W187.1 default OFF: the NBA shared game keeps each player's made-threes average at his rate (drawing from whole threes of points ran it low); morning and late pass; challenger only, no order", defined_in="src/prediction_market_bot/nba_engine/joint.py", evidence=None, sport="NBA"),
    "PM_PROP_TIE_TOL": dict(kind="engine_model", phase="preparation", gate="switch", text="W187.1 default OFF (GG-2212): a prop or game row's candidate side treats numbers within 1e-9 as equal, so a side never comes from float rounding; no order", defined_in="src/prediction_market_bot/board_draws/challenger.py", evidence=None, sport=None),
    "PM_NBA_PACE_FOLLOW": dict(kind="engine_model", phase="preparation", gate="switch", text="W183.1 default OFF: NBA players' points and rebounds follow possessions and points per possession separately instead of the points ratio; needs PM_NBA_TOTAL_V2 and PM_NBA_WHO_PLAYS on, else nothing changes; challenger only, no order", defined_in="src/prediction_market_bot/nba_engine/follow_game.py", evidence=None, sport="NBA"),
    "PM_NBA_AVAILABILITY": dict(kind="engine_model", phase="preparation", gate="switch", text="W169.3 default OFF: lineup-snapshot playing probability inside the NBA board draws; also needs the vendored read (PM_MUSE_SNAPSHOT_VENDOR, family nba:lineups); Muse's lineup source is gone (GG-2070)", defined_in="src/prediction_market_bot/nba_engine/availability.py", evidence=None, sport="NBA"),
    "PM_NBA_WHO_PLAYS": dict(kind="engine_model", phase="preparation", gate="switch", text="W177.1 ON 2026-12-25 in run_board_engines.py (operator 02:06 PT) (challenger only): tonight's report and this season's rotation feed the v4 lineup factors and the player layer in the NBA board draws; the late pass re-prices a game on news; Kelly 0, no orders", defined_in="src/prediction_market_bot/nba_engine/who_plays.py", evidence=None, sport="NBA"),
    "PM_NBA_ROSTER_MOVED": dict(kind="engine_model", phase="preparation", gate="switch", text="W178.3 default OFF (GG-2181): the NBA props roster drops players who moved teams or missed the team's last 10 games; changes EXP-047 probabilities, which run_props_arm_orders.py reads for demo orders; Kelly 0", defined_in="src/prediction_market_bot/nba_engine/who_plays.py", evidence=None, sport="NBA"),
    "PM_NBA_PERIODS": dict(kind="engine_model", phase="preparation", gate="switch", text="W176.2 default OFF: half / quarter period draws in the NBA board draws (rest_of_game.py)", defined_in="src/prediction_market_bot/nba_engine/board_draws_nba.py", evidence=None, sport="NBA"),
    "PM_NBA_V4": dict(kind="engine_model", phase="preparation", gate="memory", text="NBA engine v4 (EXP-NBAMATCHUP-001): OFF waiting on box memory (engine_v4_pam.py)", defined_in="src/prediction_market_bot/nba_engine/live_v3.py", evidence={"type": "ledger", "dir": "exp_output/NBA_ENGINE_LIVE_V4", "glob": "*.jsonl", "sport": "NBA"}, sport="NBA"),
    "PM_NBA_V4_PAM": dict(kind="engine_model", phase="preparation", gate="memory", text="W151.5: BUILT OFF; PAM rotation archetypes inside the v4 game means (engine_v4_pam.py)", defined_in="src/prediction_market_bot/nba_engine/engine_v4_pam.py", evidence=None, sport="NBA"),
    "PM_MUSE_SNAPSHOT_VENDOR": dict(kind="tree_split", phase="preparation", gate="approval", text="W153.5 / B-134: BUILT OFF; vendored Muse NHL snapshots are read only when Earl approves the switch-on by name (archive_intake/snapshots.py)", defined_in="src/prediction_market_bot/archive_intake/snapshots.py", evidence=None, sport="NHL"),
    "PM_MUSE_SNAPSHOT_FAMILIES": dict(kind="tree_split", phase="preparation", gate="approval", text="W159.3: BUILT OFF; opts a Muse snapshot family added after W153.5 (nba:refs) into vendored reads, on top of PM_MUSE_SNAPSHOT_VENDOR; unset = none (archive_intake/snapshots.py, nba_refs.py)", defined_in="src/prediction_market_bot/archive_intake/snapshots.py", evidence=None, sport="NBA"),
    "PM_NBA_ARCHIVE_ZONES": dict(kind="tree_split", phase="incident", gate="switch", text="W151.4: BUILT OFF (nba_archive.py); no look or approval named in code", defined_in="src/prediction_market_bot/decision_trees/filters/nba_archive.py", evidence=None, sport="NBA"),
    "PM_NHL_ARCHIVE_XG": dict(kind="tree_split", phase="incident", gate="switch", text="W152.3: BUILT OFF (nhl_archive_xg.py); hypothesis H-DEPTH-NHL-XG-1 closed (parked for R&D), no router call, no look or approval named in code", defined_in="src/prediction_market_bot/decision_trees/filters/nhl_archive_xg.py", evidence=None, sport="NHL"),
    "PM_NFL_SPLITS": dict(kind="tree_split", phase="incident", gate="look", text="W126.5 EXP-NFLSPLITS-001 factor splits; off until the pre-registered look (nfl_splits.py)", defined_in="src/prediction_market_bot/decision_trees/filters/nfl_splits.py", evidence=None, sport="NFL"),
    "PM_NFL_PLAYLEVEL": dict(kind="tree_split", phase="incident", gate="look", text="W128.3 EXP-NFLPLAYLEVEL-001 play-level crosses; off until the pre-registered look (nfl_playlevel.py)", defined_in="src/prediction_market_bot/decision_trees/filters/nfl_playlevel.py", evidence=None, sport="NFL"),
    "PM_PAM_NFL_LOG": dict(kind="logging_key", phase="preparation", gate="switch", text="W133.3 logged field, default OFF; never touches model_p (passyds_model.py)", defined_in="src/prediction_market_bot/pregame_shadow/passyds_model.py", evidence=None, sport="NFL"),
    "PM_SPLIT_POOLING": dict(kind="logging_key", phase="post_incident", gate="switch", text="W137.1: weekly pooling; turned on only after a week of leaf rows (demo_fill.env order note)", defined_in="src/prediction_market_bot/decision_trees/evidence/weekly.py", evidence=None),
    "PM_PROPS_SHAPE_FAMILIES": dict(kind="order_path", phase="incident", gate="switch", text="W167.2 (H-PROPS-SHAPE-1): sport:stat list whose routed shape places demo props orders; empty until the window sets it (install approved 12-21)", defined_in="src/prediction_market_bot/decision_trees/props_shape_orders.py", evidence=None),
    "PM_SCORER_REST": dict(kind="order_path", phase="incident", gate="switch", text="W175.4: one resting demo bid per cheap anytime scorer, with a real-market twin; OFF until the window sets it after scorer_rest_install", defined_in="src/prediction_market_bot/decision_trees/scorer_rest_orders.py", evidence=None),
    "PM_EXIT_STREAMS": dict(kind="order_path", phase="incident", gate="switch", text="W177.3: order logs the exit manager reads; empty (default) means it does nothing; the arm-order stream cannot be named", defined_in="scripts/run_exit_manager.py", evidence=None),
    "PM_EXIT_MODE": dict(kind="order_path", phase="incident", gate="switch", text="W177.3: off (default) | log | on; on cancels dead resting orders and sends reduce-only closes on the demo host", defined_in="scripts/run_exit_manager.py", evidence=None),
    "PM_POT_OF_GOLD_ARM": dict(kind="order_path", phase="incident", gate="approval", text="W138.3c: pot-of-gold arm; ON only inside the evidence_weekly cron line, which needs evidence_weekly_install approved by name", defined_in="src/prediction_market_bot/decision_trees/evidence/pipeline.py", evidence=None),
    "PM_EARNED_LEAF_TAKER": dict(kind="order_path", phase="incident", gate="look", text="W148.1: taker orders for the earned leaf; code refuses before 2026-12-08T10:00Z (Look 2); ON in demo_fill.env but places nothing until PM_NFL_PER_LEAF_SCOPE lifts the withholding", defined_in="src/prediction_market_bot/decision_trees/earned_leaf_taker.py", evidence=None, sport="NFL"),
    "PM_ORDER_PERMIT": dict(kind="order_path", phase="incident", gate="switch", text="W176.6: one pre-trade permit per demo order (PROVEN / MEASURING(test) / NONE) and a per-game worst-case dollar limit; off | log | on; log first; on withholds unnamed and unproven orders", defined_in="src/prediction_market_bot/decision_trees/order_permit_io.py", evidence=None),
    "PM_ONE_BUDGET": dict(kind="order_path", phase="incident", gate="switch", text="one budget per game across the five streams, logged only (W183.5)",
                          defined_in="src/prediction_market_bot/decision_trees/order_permit_io.py", evidence=None),
    "PM_PLACEMENT_BRANCH": dict(kind="order_path", phase="incident", gate="switch", text="W135.3: placement branch (D6 layer 7) is LOGGED on every row; the switch makes it ORDER-bearing (placement_branch.py)", defined_in="src/prediction_market_bot/decision_trees/placement_branch.py", evidence=None),
    "PM_COMBO_SHADOW": dict(kind="engine_model", phase="incident", gate="approval", text="NBA same-game combo shadow: OFF unless the cron line sets it; install named nba_combo_shadow_install", defined_in="scripts/nba_combo_shadow.py", evidence={"type": "ledger", "dir": "exp_output/COMBO_SHADOW", "glob": "NBA_SAME_GAME_COMBO.jsonl", "sport": "NBA"}, sport="NBA"),
    "PM_NFL_MULTIGAME_COMBO": dict(kind="engine_model", phase="incident", gate="approval", text="W156.4: NFL multigame combo shadow OFF until the window approves PREREG_DRAFT_MULTIGAME_POOLED.md by name and installs the cron line after the box is GREEN", defined_in="scripts/nfl_multigame_combo_shadow.py", evidence={"type": "ledger", "dir": "exp_output/COMBO_SHADOW", "glob": "NFL_MULTIGAME_COMBO.jsonl", "sport": "NFL"}, sport="NFL"),
    "PM_NFL_COMBO_SHADOW": dict(kind="engine_model", phase="incident", gate="approval", text="W133.4: NFL combo shadow OFF until the operator approves nfl_combo_shadow_install after the box is GREEN", defined_in="scripts/nfl_combo_shadow.py", evidence={"type": "ledger", "dir": "exp_output/COMBO_SHADOW", "glob": "NFL_SAME_GAME_COMBO.jsonl", "sport": "NFL"}, sport="NFL"),
    "PM_COMBO_RFQ_DEMO": dict(kind="order_path", phase="incident", gate="switch", text="W127.3: DEMO RFQ for NBA same-game combos, runs on the box with demo credentials; OFF unless set (combo_rfq_demo.py)", defined_in="scripts/combo_rfq_demo.py", evidence=None, sport="NBA"),
    "PM_POT_OF_GOLD": dict(kind="engine_model", phase="incident", gate="approval", text="W163.1: one pot-of-gold runner (store draws, anchor, price_combo, entry rule evaluated and not placed); OFF unless set, registered PAUSED, no cron line until the window approves its install by name (run_pot_of_gold.py)", defined_in="scripts/run_pot_of_gold.py", evidence={"type": "ledger", "dir": "exp_output/POT_OF_GOLD", "glob": "POT_OF_GOLD.jsonl", "sport": "NBA"}, sport="NBA"),
    "PM_PROPS_C1": dict(kind="logging_key", phase="preparation", gate="switch", text="NBA props shadow candidate C1; OFF unless --c1 or the key (run_nba_engine_props_shadow.py)", defined_in="scripts/run_nba_engine_props_shadow.py", evidence=None, sport="NBA"),
}
# Order switches that are not PM_* keys but live in deploy/demo_fill.env (an uncommented line = ON, the file's own convention).
ENV_SWITCHES: dict[str, dict] = {
    "ARM_ORDERS": dict(kind="order_path", phase="incident", gate="approval", text="ADR-0072 addendum, operator 2026-11-11: router-arm demo orders; DEMO only, kelly 0", defined_in="src/prediction_market_bot/decision_trees/arm_orders.py", evidence={"type": "ledger", "dir": "logs/arm_orders", "glob": "orders.jsonl"}),
    "ARM_BOOK_CAPS": dict(kind="order_path", phase="incident", gate="approval", text="raised demo arm book caps, operator approved 2026-11-17", defined_in="src/prediction_market_bot/decision_trees/arm_orders.py", evidence=None),
    "ARM_PLACEMENT_POLICY": dict(kind="order_path", phase="incident", gate="approval", text="frozen per-arm placement table, operator approved 2026-11-17", defined_in="src/prediction_market_bot/c5_execution/demo_fill_policy.py", evidence=None),
    "SHADOW_FLAT_STAKE": dict(kind="order_path", phase="incident", gate="approval", text="ADR-0072 flat demo stake", defined_in="src/prediction_market_bot/c5_execution/shadow_flat_stake.py", evidence=None),
    "PM_NFL_PER_LEAF_SCOPE": dict(kind="order_path", phase="incident", gate="look", text="W149.2: how far the NFL per-leaf withholding lifts; value earned_leaf counts as ON; before Look 2 (2026-12-08T10:00Z) behaves as withhold_all", defined_in="src/prediction_market_bot/decision_trees/arm_orders.py", evidence=None, sport="NFL", off_values=("", "withhold_all")),
    "PM_MAP_ORDERS_OFF": dict(kind="order_path", phase="incident", gate="approval", text="SW-12 12-23: stops demo orders from the judged leaf map per sport (nhl,nba); shadow rows keep logging; operator ruling, it thins H-EXEC-4", defined_in="src/prediction_market_bot/decision_trees/arm_orders.py", evidence=None),
}
# Keys found in the code that are NOT default-OFF on/off switches: why each is not an inventory item.
EXCLUDED: dict[str, str] = {
    "PM_NHL_": "a name prefix (run_nhl_late_reprice restores the saved hockey switches by it), not a key",
    "PM_BOARD_": "a name prefix (run_board_engines.second_env reads the board's lines by it), not a key",
    "PM_SHADOW_DIR": "path selector (where the shadow ledgers live)",
    "PM_PRICE_ARCHIVE_DIR": "path selector",
    "PM_NFL_MATCHUP_BOOK_V3_DIR": "path selector",
    "PM_NBA_BOX_SOURCE": "data-source selector (espn / apisports), not on/off; set to apisports 12-04",
    "PM_LEAF_MAP_VERSION": "version selector (v1 default)",
    "PM_NFL_INPLAY_SOURCE": "source selector (espn / apisports / kalshi)",
    "PM_NFL_INPLAY_ARITH_SOURCE": "source selector for the ARITH cells (W149.4)",
    "PM_NFL_INPLAY_TIMER": "clock-direction selector (remaining / elapsed)",
    "PM_PLACEMENT_T_SWITCH": "timestamp parameter (H-EXEC-4 Look 3 cut), not a switch",
    "PM_NBA_INPLAY": "gates the NBA in-game recorder cron (W176.1, default OFF); counted as box_install once installed, it has no cells",
    "PM_NFL_INPLAY": "gates the NFL in-play cron; that cron's cells are counted as cell_runner and its install as box_install",
    "PM_NHL_INPLAY": "gates the NHL in-play cron; that cron's cells are counted as cell_runner and its install as box_install",
    "PM_NHL_DEPTH": "default-ON kill switch (nhl_depth.py: on unless 'off')",
    "PM_BIG_LOCK": "default-ON kill switch for the shared evening memory lock (big_lock.py: on unless off / 0 / false; W163.4)",
    "PM_BIG_LOCK_PATH": "path selector for the shared memory lock file (big_lock.py, default /tmp/pm_big.lock; W163.4)",
    "PM_BIG_LOCK_ROOM_MB": "threshold parameter for the memory-aware lock wait (MemAvailable MB a big job needs before it starts; W165.4), not on/off",
    "PM_CANDIDATE_ARMS": "default-ON kill switch (shadow_route.py: on unless 'off')",
    "PM_PROPS_C2": "default-ON kill switch (run_nba_engine_props_shadow.py)",
    "PM_PROPS_PAM5": "default-ON kill switch (run_nba_engine_props_shadow.py)",
    "PM_PROPS_SHRUNK": "default-ON kill switch (run_nba_engine_props_shadow.py)",
}

# --------------------------------------------------------------------------- evidence paths for the items that had none (W154.2)
# Each path is read from the writer's own code (cited in ``why``); a row / file time inside the window is the only thing that counts as running.
# NOT VERIFIED against the box: the first box run of distance_read decides; "not writing" on that run is a map question first (same caveat as B1H).
_ORD = {"type": "ledger", "dir": "logs/arm_orders", "glob": "orders.jsonl"}
_NBA_SHADOW = {"type": "ledger", "dir": "exp_output/PREGAME_SHADOW", "glob": "NBA_*.jsonl", "sport": "NBA"}
EVIDENCE_PATHS: dict[str, dict] = {
    # order switches: placed-order rows in the arm-order log (arm_orders.py appends one row per placed order, with these fields)
    "switch:ARM_PLACEMENT_POLICY": {**_ORD, "field": "placement", "why": "arm_orders.py: every placed order row carries the placement the frozen policy chose"},
    "switch:ARM_BOOK_CAPS": {**_ORD, "field": "book_caps", "equals": "raised", "why": "arm_orders.act sets base[\"book_caps\"] = caps.profile on every row that reaches the sizer (W155.5: was listed no_path in error); \"raised\" = the switch is ON in the running process"},
    "switch:SHADOW_FLAT_STAKE": {**_ORD, "field": "stake_usd", "why": "arm_orders.py: every placed order row carries the flat demo stake"},
    "switch:PM_EARNED_LEAF_TAKER": {**_ORD, "field": "placement", "equals": "earned_leaf_taker", "why": "earned_leaf_taker.PLACEMENT: a taker order row says so"},
    "switch:PM_COMBO_RFQ_DEMO": {"type": "ledger", "dir": "exp_output/COMBO_RFQ_DEMO", "glob": "COMBO_RFQ_DEMO.jsonl", "sport": "NBA", "why": "combo_rfq_demo.run appends every RFQ record (ts_utc)"},
    # engines: the sport's own shadow ledger (the engine's p is a row value)
    "asset:nba_engine_v3": {**_NBA_SHADOW, "why": "live_v3 writes the NBA shadow rows (engine_version v3 / v4); a row proves the engine ran, not which version"},
    "asset:nba_engine_v4": {"type": "ledger", "dir": "exp_output/NBA_ENGINE_LIVE_V4", "glob": "*.jsonl", "sport": "NBA", "why": "same ledger as PM_NBA_V4"},
    "asset:nba_engine_v2": {"type": "ledger", "dir": "exp_output/PREGAME_SHADOW_EXP047", "glob": "*.jsonl", "sport": "NBA", "why": "the props shadow prices from engine v2 draws (RUNTIME_REGISTRY nba_engine_props_shadow)"},
    "asset:nfl_engine": {"type": "ledger", "dir": "exp_output/PREGAME_SHADOW", "glob": "NFL_*.jsonl", "sport": "NFL", "why": "NFL shadow rows (B1H's own ledger root)"},
    "asset:nhl_engine": {"type": "ledger", "dir": "data/shadow/nhl", "glob": "*.jsonl", "sport": "NHL", "why": "NHL shadow rows (B1H's own ledger root)"},
    "asset:mlb_engine": {"type": "ledger", "dir": "exp_output/PREGAME_SHADOW", "glob": "MLB_*.jsonl", "sport": "MLB", "why": "MLB shadow rows (idle until 2027: out of season, not counted)"},
    # the router's own row fields prove the tree tables are read at run time
    "asset:leaf_map": {**_NBA_SHADOW, "field": "router.leaf_id", "why": "router.leaf_id is set from leaf_map on every routed row (arm_orders.py reads router.get('leaf_id'))"},
    "asset:filter_splits": {**_NBA_SHADOW, "field": "router.filters_fired", "why": "router.filters_fired lists the filter splits that fired (non-empty only when one applied)"},
    # files a workflow / service writes on the box (mtime inside the window; MLB items follow the season)
    "install:workflow|mlb_games_cache_sync.yml": {"type": "file", "path": "exp_output/MLB_GAME/cache_w47/games_current.meta.json", "sport": "MLB", "max_age_h": 36, "why": "the workflow scp's it to the box (REMOTE in the workflow file)"},
    "install:workflow|mlb_features_sync.yml": {"type": "file", "path": "exp_output/MLB/mlb_feature_matrix.meta.json", "sport": "MLB", "max_age_h": 36, "why": "the workflow scp's it to the box after the gate; an off-season clean skip writes nothing, so MLB follows the season"},
    "install:systemd|t4-mlb.service": {"type": "file", "path": "logs/t4_mlb_cycle_log.jsonl", "sport": "MLB", "max_age_h": 36, "why": "run_t4_mlb_live.CYCLE_LOG_PATH; one row per 45 s cycle in season"},
    "switch:PM_NHL_LATE_REPRICE": {"type": "ledger", "dir": "exp_output/BOARD_CHALLENGER", "glob": "BOARD_CHALLENGER.jsonl", "sport": "NHL", "why": "run_nhl_late_reprice.py appends the re-priced game's rows here; proves NHL rows arrive, the late pass itself by its own readback"},
    "switch:PM_RESTING_ARM": {"type": "ledger", "dir": "exp_output/PREGAME_SHADOW_NBAREST", "glob": "*.jsonl", "sport": "NBA", "why": "the hourly NBA props run appends each declared resting order (EXP-NBAREST-001)"},
    "switch:PM_BOARD_CHALLENGER": {"type": "ledger", "dir": "exp_output/BOARD_CHALLENGER", "glob": "BOARD_CHALLENGER.jsonl", "why": "challenger.py LEDGER: one row per shadow row x engine; written only while the switch is on"},
}
# No evidence path exists. Listed in R2 as "no evidence path - cannot count as running" (gate no_path), one gap for all of them (NO_PATH_GG).
NO_PATH_GG = "GG-2074"
NO_PATH: dict[str, str] = {
    "install:systemd|pmbot-web-dashboard.service": "serves a page; writes nothing (registry writes = []); a probe would be a new box task",
    "install:workflow|deploy.yml": "manual-fallback deploy (workflow_dispatch); the normal path is the vps_deploy.sh cron, counted on its own; the run status lives on GitHub, not the box",
    "install:workflow|docs_guard.yml": "CI check; its status is on GitHub, nothing on the box",
    "install:workflow|tests.yml": "CI check; its status is on GitHub, nothing on the box",
    "install:workflow|nba_ir_relay.yml": "commits to a GitHub data branch; the box has no readback of a relay run",
    "asset:nba_engine_v1": "superseded; only live.py consumes it and no row says which engine version wrote it",
    "asset:nba_engine_filters": "called inside the router's filter supply; no row field names its output",
    "asset:pam_nba_mass_tier": "static, pre-PIT, no consumer",
    "asset:pam_nba_pit_archetypes": "data files; every consumer is behind a default-OFF key (PM_PAM_SPLITS / PM_NBA_V4_PAM / props shadow); no row field names the archetype",
    "asset:pam_nfl_pit_archetypes": "data files; read only behind PM_PAM_NFL_LOG / PM_PAM_SPLITS (OFF)",
    "switch:PM_NBA_SEASON_SHIFTS": "the challenger row exists either way; use is in the draws stamps, read by the box task board_draws_stamps_read, not by this probe (12-25: 0 of 5 used)",
    "switch:PM_NBA_WHO_PLAYS": "same as PM_NBA_SEASON_SHIFTS: draws stamps, box task board_draws_stamps_read (12-25: 0 of 5 used)",
    "switch:PM_BOARD_SECOND_PRICE": "writes its own ledger (BOARD_CHALLENGER_SECOND.jsonl); no probe reads it yet",
    "switch:PM_BOARD_SECOND_LEADS": "changes which saved games a choice reads; no row field this probe checks names it",
    "switch:PM_BOARD_PROP_SHAPES": "changes how a prop row is priced; no row field this probe checks names it",
    "asset:reason_weights": "weights file read by the reason score; no row field this probe checks names it",
    "switch:PM_MUSE_SNAPSHOT_FAMILIES": "opens snapshot families to readers; no row field names it",
    "switch:PM_MUSE_SNAPSHOT_VENDOR": "opens the vendored snapshot folder to readers; no row field names it",
    "asset:pam_nfl_wr_mass_tier": "data files; read only by nfl_pam_wr_splits behind PM_NFL_PAM_WR_SPLITS (OFF)",
    "asset:pam_nhl_pit_archetypes": "data files; read only by pam_splits behind PM_PAM_SPLITS (OFF)",
    "asset:filter_data": "point-in-time snapshots read by the filters; no row field names them",
    "asset:nba_team_zone_table": "not on the box (Earl's call, B-134); read only behind PM_NBA_ARCHIVE_ZONES (OFF)",
    "asset:muse_snapshots_nhl_vendored": "vendored files; read only behind PM_MUSE_SNAPSHOT_VENDOR (OFF, Earl approves by name); no row field names them",
    "asset:muse_nba_defense_tracking_hustle": "read by archive_splits behind PM_ARCHIVE_SPLITS (OFF); no row field names it",
    "asset:nhl_xg_team_games": "not on the box (Earl's call, B-134); read only behind PM_NHL_ARCHIVE_XG (OFF, no router call); no row field names it",
    "asset:muse_nhl_xg_lines_edge_sources": "the group's only reader is filters/nhl_archive_xg.py behind PM_NHL_ARCHIVE_XG (OFF); no row field names it",
    "asset:muse_nhl_goalie_starts_workload": "read by nhl_depth behind NHL_MUSE_DIR (shadow tag, split_applied False); a goalie leaf count in shadow rows is a TO RUN read, not a field this probe checks",
    "asset:muse_nba_referees": "profiles loaded by filter_supply; the S5 ref_crew leaf is logged only and unknown in production (GG-2070); no row field names it",
    "switch:PM_NFL_PER_LEAF_SCOPE": "scope switch; the order row names no scope, only the orders it lets through",
    "switch:PM_ORDER_PERMIT": "its evidence is order_permit/permits.jsonl, written only under log or on",
    "switch:PM_ONE_BUDGET": "its evidence is order_permit/one_budget.jsonl, written only under log",
    "switch:PM_MAP_ORDERS_OFF": "stops orders; its evidence is the skip reason in the order log, not a new row",
    "switch:PM_POT_OF_GOLD_ARM": "arm in the evidence pipeline; its state is written only inside the evidence_weekly cron (not installed)",
}


# The four NFL ARITH cells B1H reports stale (distance_read 20261209T055813Z). The cron that feeds them is installed and live, so config says "on";
# the feed is BLIND (ESPN scoreboard 403s the box since 2026-12-04 01:15Z, GG-2037) and the swap to the permitted source (PM_NFL_INPLAY_SOURCE=apisports,
# W142.6) is held until box memory is green (ACTIVE_QUEUE, Wave 154: "the NFL ARITH flips ... wait on memory"). Gate named per cell; nothing is turned on here.
_ARITH_TEXT = ("memory: the NFL in-play cron is live but BLIND (ESPN scoreboard 403s the box since 2026-12-04 01:15Z, GG-2037); the source swap "
               "PM_NFL_INPLAY_SOURCE=apisports waits on a green box memory read (ACTIVE_QUEUE W154, RUNTIME_REGISTRY nfl_inplay)")
CELL_GATES: dict[str, tuple[str, str]] = {
    f"cell:NFL_{mt}/T4NFL-ARITH": ("memory", _ARITH_TEXT) for mt in ("MONEYLINE", "SPREAD", "GAME_TOTAL", "TEAM_TOTAL")}


# --------------------------------------------------------------------------- small helpers
def _utc(s: str) -> Optional[datetime]:
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)
    except (ValueError, AttributeError):
        return None


def _toml(path: Path) -> dict:
    try:
        import tomllib
    except ModuleNotFoundError:  # python < 3.11: tomli if present
        import tomli as tomllib  # type: ignore
    return tomllib.loads(path.read_text())  # ledger-read-ok: config / registry / source text or the committed inventory (small), not a ledger


def _first_commit(repo: Path, rel: str) -> Optional[str]:
    """Date (YYYY-MM-DD) the file was first committed (git, --follow), None when git history is not there (a shallow CI checkout)."""
    try:
        out = subprocess.run(["git", "-C", str(repo), "log", "--follow", "--diff-filter=A", "--format=%cI", "--", rel],
                             capture_output=True, text=True, timeout=30).stdout.split()
        return out[-1][:10] if out else None
    except Exception:
        return None


def discover_pm_keys(repo: Path) -> dict[str, list[str]]:
    """{PM_KEY: [files]} for every quoted PM_* name in src/ and scripts/ (the code is the source, not a name list)."""
    found: dict[str, list[str]] = {}
    for root in ("src", "scripts"):
        for p in sorted((repo / root).rglob("*.py")):
            try:
                text = p.read_text(errors="ignore")  # ledger-read-ok: config / registry / source text or the committed inventory (small), not a ledger
            except OSError:
                continue
            for k in set(re.findall(r"""["'](PM_[A-Z0-9_]+)["']""", text)):
                found.setdefault(k, []).append(str(p.relative_to(repo)))
    return found


def env_mirror_on(repo: Path) -> dict[str, str]:
    """Uncommented KEY=value lines of deploy/demo_fill.env (the file's own convention: commented = OFF)."""
    out: dict[str, str] = {}
    p = repo / DEMO_ENV_REL
    if p.exists():
        for ln in p.read_text().splitlines():  # ledger-read-ok: config / registry / source text or the committed inventory (small), not a ledger
            m = re.match(r"^([A-Z0-9_]+)=(\S+)\s*$", ln.strip())
            if m and not ln.lstrip().startswith("#"):
                out[m.group(1)] = m.group(2)
    return out


def live_cron_env(repo: Path, components: list) -> dict[str, str]:
    """PM_* assignments set inline on a LIVE registry command (a paused or draft cron line sets nothing)."""
    out: dict[str, str] = {}
    for c in components:
        if c.get("status") == "live":
            for k, v in re.findall(r"\b((?:PM|ARM)_[A-Z0-9_]+)=(\S+)", c.get("command", "")):
                out[k] = v
    return out


# --------------------------------------------------------------------------- build the inventory (static facts only)
def _cell_items(repo: Path) -> list[dict]:
    sys.path.insert(0, str(repo / "src"))
    from prediction_market_bot.c5_execution import market_type_registry as r
    items = []
    for c in sorted(r.MARKET_TYPE_REGISTRY.values(), key=lambda x: (x.market_type.name, x.band.value)):
        st = c.status.value
        if st == "not_implemented":
            continue
        mt, band = c.market_type.name, c.band.value
        it: dict[str, Any] = dict(id=f"cell:{mt}/{band}", kind="cell_runner", phase="incident", sport=mt.split("_", 1)[0], registry_status=st,
                                  evidence={"type": "b1h", "market_type": mt, "band": band}, built_on=None, cfg="on", source=REGISTRY_SRC)
        if st == "blocked":
            it.update(cfg="off", gate="look" if "EXP-" in (c.reason or "") else "defect", text=c.reason)
        elif st == "dark":
            it.update(cfg="off", gate="approval", text=c.reason)
        items.append(it)
    return items


REGISTRY_SRC = "src/prediction_market_bot/c5_execution/market_type_registry.py"


def _switch_items(repo: Path, comps: list) -> list[dict]:
    mirror, cron = env_mirror_on(repo), live_cron_env(repo, comps)
    items = []
    for key, d in {**SWITCHES, **ENV_SWITCHES}.items():
        val = mirror.get(key, cron.get(key))
        off_values = d.get("off_values", ())
        on = val is not None and val.lower() not in ("off", "0", "false", "no") and val not in off_values
        it: dict[str, Any] = dict(id=f"switch:{key}", kind=d["kind"], phase=d["phase"], sport=d.get("sport"), evidence=d.get("evidence"),
                                  built_on=_first_commit(repo, d["defined_in"]), cfg="on" if on else "off", source=d["defined_in"],
                                  config_line=f"{key}={val}" if val is not None else f"{key} unset / commented in {DEMO_ENV_REL} and in every live cron line")
        if not on:
            it.update(gate=d["gate"], text=d["text"])
        else:
            it["gate_when_off"] = {"class": d["gate"], "text": d["text"]}
        items.append(it)
    return items


def _install_gate(repo: Path, comp: dict) -> tuple[str, str]:
    src = repo / comp.get("source", "")
    names: list[str] = []
    if src.is_file():
        names = sorted(set(re.findall(r"\b([a-z0-9_]+_install)\b", src.read_text(errors="ignore"))))  # ledger-read-ok: config / registry / source text or the committed inventory (small), not a ledger
    if names:
        return "approval", f"install task {names[0]} approved by name (from {comp['source']})"
    if comp.get("paused_since") and "season" in comp.get("paused_reason", ""):   # W155.5: paused for the sport's off-season (t4-mlb)
        return "season", f"paused {comp['paused_since']}: {comp['paused_reason']}"
    return "switch", (comp.get("purpose", "")[:160] or "paused in RUNTIME_REGISTRY.toml, no reason recorded")


def _component_items(repo: Path, comps: list) -> list[dict]:
    items = []
    for c in comps:
        if c["status"] == "retired":
            continue                         # retired = removed, not built
        pillar = c.get("pillar", "PLUMBING")
        w = (c.get("writes") or [None])[0]
        it: dict[str, Any] = dict(id=f"install:{c['key']}", kind="box_install", phase=PILLAR_PHASE.get(pillar, "preparation"), pillar=pillar,
                                  phase_basis="pillar default (the phase is not stated in the registry)", sport=None, registry_status=c["status"],
                                  schedule=c.get("schedule"), built_on=_first_commit(repo, c.get("source", "")), source=c.get("source"),
                                  evidence={"type": "log", "path": w, "max_age_h": c.get("max_age_h")} if w else None,
                                  cfg="on" if c["status"] == "live" else "off")
        if c["status"] != "live":
            g, t = _install_gate(repo, c)
            it.update(gate=g, text=t)
        items.append(it)
    return items


def _asset_items(repo: Path) -> list[dict]:
    if not (repo / ASSET_REL).exists():
        return []
    items = []
    for a in _toml(repo / ASSET_REL).get("asset", []):
        k = a["kind"]
        if k == "muse_group":
            consumers = a.get("consumers") or []
            it: dict[str, Any] = dict(id=f"asset:{a['id']}", kind="muse_intake", phase="preparation", sport=a.get("sport"), built_on=a.get("updated"),
                                      source=ASSET_REL, evidence=None, cfg="on" if consumers else "off", registry_status=a["status"], consumers=len(consumers))
            if not consumers:
                it.update(gate="no_reader", text="delivered into the repo/archive, no code reads it (no consumer in ASSET_REGISTRY)")
            items.append(it)
        elif k in ("engine", "pam"):
            items.append(dict(id=f"asset:{a['id']}", kind="engine_model", phase="preparation", sport=a.get("sport"), built_on=a.get("updated"), source=ASSET_REL,
                              evidence=None, cfg="on", registry_status=a["status"], consumers=len(a.get("consumers") or [])))
        elif k in ("tree_table", "tree_data", "seat"):
            reaches = bool(a.get("reaches_tree"))
            it = dict(id=f"asset:{a['id']}", kind="tree_split", phase="incident", sport=a.get("sport"), built_on=a.get("updated"), source=ASSET_REL,
                      evidence=None, cfg="on" if reaches else "off", registry_status=a["status"], reaches_tree=reaches)
            if not reaches:
                it.update(gate="look", text="built, no decision_trees file reads it at run time (reaches_tree = false): not yet a tested split")
            items.append(it)
    return items


def build_inventory(repo: Path) -> dict:
    repo = Path(repo)
    comps = _toml(repo / RUNTIME_REL)["component"]
    items = _cell_items(repo) + _switch_items(repo, comps) + _component_items(repo, comps) + _asset_items(repo)
    for it in items:
        if it["id"] in EVIDENCE_PATHS:
            it["evidence"] = dict(EVIDENCE_PATHS[it["id"]])
        elif it["id"] in NO_PATH and it["cfg"] == "on":
            it["evidence"] = {"type": "none", "why": NO_PATH[it["id"]], "gg": NO_PATH_GG}
    found = discover_pm_keys(repo)
    unclassified = sorted(k for k in found if k not in SWITCHES and k not in ENV_SWITCHES and k not in EXCLUDED)
    return {"generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "sources": [REGISTRY_SRC, RUNTIME_REL, ASSET_REL, DEMO_ENV_REL, "PM_* keys discovered in src/ and scripts/"],
            "pm_keys_found": len(found), "unclassified_pm_keys": unclassified,
            "excluded_keys": {k: EXCLUDED[k] for k in sorted(EXCLUDED) if k in found},
            "items": sorted(items, key=lambda i: (i["kind"], i["id"]))}


def _strip(inv: dict) -> list:
    return [{k: v for k, v in i.items() if k != "built_on"} for i in inv["items"]]


# --------------------------------------------------------------------------- evaluate against readbacks
def _field(row: dict, dotted: str) -> Any:
    cur: Any = row
    for part in dotted.split("."):
        if not isinstance(cur, dict):
            return None
        cur = cur.get(part)
    return cur


def ledger_last_row(repo: Path, ev: dict, now: datetime) -> tuple:
    """('n/a' | 'no_rows' | 'rows', newest row time <= now). Reads only row TIMES (and one field's presence), never a price or an outcome."""
    from prediction_market_bot.io_jsonl import ledger_files
    from prediction_market_bot.pregame_shadow import silent_arms as sa
    d = repo / ev["dir"]
    if not d.exists():
        return "n/a", None
    files = ledger_files(d, ev["glob"])
    files = sorted(files, key=lambda p: p.stat().st_mtime if p.exists() else 0, reverse=True)[:MAX_FILES]
    best = None
    for p in files:
        if not Path(p).exists():
            continue
        for ln in reversed(sa._tail_lines(Path(p), TAIL_BYTES)):
            try:
                row = json.loads(ln)
            except ValueError:
                continue
            if ev.get("field") and not _field(row, ev["field"]):
                continue
            if ev.get("equals") is not None and _field(row, ev["field"]) != ev["equals"]:
                continue
            t = next((x for x in (sa._parse(row.get(k)) for k in TIME_KEYS) if x), None)
            if t and t <= now:
                best = t if best is None or t > best else best
                break
    return ("rows", best) if best else ("no_rows", None)


def cron_window_h(schedule: Optional[str], max_age_h: Any) -> float:
    if max_age_h:
        try:
            return float(max_age_h)
        except ValueError:
            pass
    f = (schedule or "* * * * *").split()
    if len(f) == 5 and (f[2] != "*" or f[4] != "*"):
        return 8 * 24.0             # a weekly / day-of-week job: one missed period is not silence
    return 36.0


def cron_out_of_season(schedule: Optional[str], now: datetime) -> bool:
    f = (schedule or "").split()
    if len(f) != 5 or f[3] == "*":
        return False
    months: set[int] = set()
    for part in f[3].split(","):
        a, _, b = part.partition("-")
        try:
            months |= set(range(int(a), int(b) + 1)) if b else {int(a)}
        except ValueError:
            return False
    return now.month not in months


def newest_b1h_result(repo: Path) -> Optional[tuple[str, dict]]:
    """Parse the newest committed box ``distance_read`` result's B1H detail lines: {ran, stale, no_rows, unverifiable, out_of_season, identity}."""
    d = repo / RESULTS_REL
    files = sorted(d.glob("*_distance_read.md")) if d.exists() else []
    for p in reversed(files):
        text = p.read_text(errors="ignore")  # ledger-read-ok: config / registry / source text or the committed inventory (small), not a ledger
        if not re.search(r"^\s+B1H ", text, re.M):
            continue
        ran = (re.search(r"^- ran: (\S+)", text, re.M) or [None, None])[1]
        det: dict[str, Any] = {"ran": ran, "identity": []}
        for k in ("stale", "no_rows", "unverifiable", "out_of_season"):
            m = re.search(rf"^\s+{k}: (.*)$", text, re.M)
            det[k] = [x.strip() for x in m.group(1).split(";")] if m else []
        for m in re.finditer(r"^\s+identity-copy \w+: (.*)$", text, re.M):
            det["identity"] += [x.strip() for x in m.group(1).split(";")]
        return p.name, det
    return None


def _starts(repo: Path, now: datetime) -> dict:
    sys.path.insert(0, str(Path(__file__).parent))
    import distance_to_optimum as dto
    return dto.sport_last_starts(repo, now)


def evaluate(inv: dict, repo: Path, now: Optional[datetime] = None) -> dict:
    """{items: [ {id, kind, phase, state, last_row, age_days, age_basis, gate, text, evidence_class} ], basis: {...}}."""
    repo = Path(repo)
    now = now or datetime.now(timezone.utc)
    sys.path.insert(0, str(repo / "src"))
    sys.path.insert(0, str(Path(__file__).parent))
    import distance_to_optimum as dto
    on_box = any((repo / r).exists() for r, _ in dto.B1H_LEDGER_ROOTS)
    starts = _starts(repo, now) if on_box else {}
    b1h_file = newest_b1h_result(repo)
    basis = {"on_box": on_box, "b1h_result": b1h_file[0] if b1h_file else None, "b1h_ran": b1h_file[1]["ran"] if b1h_file else None,
             "grace_h": dto.HONEST_GRACE_H}
    live_cells: dict[str, str] = {}
    cells = [i for i in inv["items"] if i["kind"] == "cell_runner" and i["cfg"] == "on"]
    if on_box and cells:
        logging = [(i["evidence"]["market_type"], i["evidence"]["band"], i["registry_status"]) for i in cells]

        def last_row(mt, band):
            files = dto.cell_ledger(repo, mt, band)
            if files is None:
                return "unmapped"
            ok = dto.cell_row_filter(mt, band)
            return dto._last_row(files, now, ok, 4 * 1024 * 1024 if ok else 262144)
        c = dto.classify_cells(logging, starts, last_row, now=now)
        for st, names in (("running", c["writing"]), ("not_writing", c["stale"] + c["no_rows"]), ("unverifiable", c["unverifiable"]),
                          ("out_of_season", c["out_of_season"]), ("identity_copy", sum(c["identity"].values(), []))):
            for n in names:
                live_cells[n] = st
    out = []
    for it in inv["items"]:
        r: dict[str, Any] = dict(id=it["id"], kind=it["kind"], phase=it["phase"], state="unverifiable", last_row=None, age_days=None, age_basis=None,
                                 gate=it.get("gate"), text=it.get("text"), evidence_class="none")
        ev = it.get("evidence")
        if it["cfg"] == "off":
            r["state"] = "off"
            r["evidence_class"] = "config"
            if it.get("built_on"):
                r["age_days"] = (now.date() - datetime.fromisoformat(it["built_on"]).date()).days
                r["age_basis"] = "days since first commit / delivered"
        elif ev and ev["type"] == "b1h":
            name = f"{ev['market_type']} / {ev['band']}"
            r["evidence_class"] = "rows (B1H)"
            if name in live_cells:
                r["state"] = live_cells[name]
                r["basis"] = "box ledgers"
            elif b1h_file:
                det = b1h_file[1]
                r["basis"] = f"box result {b1h_file[0]}"
                if name in det["identity"]:
                    r["state"] = "identity_copy"
                elif name in det["out_of_season"]:
                    r["state"] = "out_of_season"
                elif name in det["stale"] or name in det["no_rows"]:
                    r["state"] = "not_writing"
                elif name in det["unverifiable"]:
                    r["state"] = "unverifiable"
                else:
                    r["state"] = "running"
            else:
                r["state"] = "n/a"
        elif ev and ev["type"] == "ledger":
            r["evidence_class"] = "rows"
            if not on_box:
                r["state"] = "n/a"
            else:
                cls, t = ledger_last_row(repo, ev, now)
                sp = ev.get("sport") or it.get("sport")
                start = starts.get(sp) if sp else None
                if cls == "n/a":
                    r["state"] = "n/a"
                elif sp and start == "unreadable":
                    r["state"] = "unverifiable"
                elif sp == "MLB" and (start is None or (isinstance(start, datetime) and now - start > timedelta(hours=dto.HONEST_GRACE_H))):
                    r["state"] = "out_of_season"
                elif t is None:
                    r["state"] = "not_writing"
                else:
                    floor = (start - timedelta(hours=dto.HONEST_GRACE_H)) if isinstance(start, datetime) else now - timedelta(hours=dto.HONEST_GRACE_H)
                    r["state"] = "running" if t >= floor else "not_writing"
                    r["last_row"] = t.strftime("%Y-%m-%dT%H:%MZ")
        elif ev and ev["type"] == "none":
            r.update(state="unverifiable", gate="no_path", evidence_class="none",
                     text=f"no evidence path - cannot count as running ({ev['gg']}): {ev['why']}")
        elif ev and ev["type"] == "file" and ev.get("sport") == "MLB" and on_box and (
                starts.get("MLB") is None or (isinstance(starts.get("MLB"), datetime) and now - starts["MLB"] > timedelta(hours=dto.HONEST_GRACE_H))):
            r["evidence_class"] = "file (mtime of a file it writes)"
            r["state"] = "out_of_season"
        elif ev and ev["type"] in ("log", "file"):
            r["evidence_class"] = "log (the cron's product is a log, rows unproven)" if ev["type"] == "log" else "file (mtime of a file it writes)"
            if cron_out_of_season(it.get("schedule"), now):
                r["state"] = "out_of_season"
            elif not on_box:
                r["state"] = "n/a"
            else:
                p = repo / ev["path"]
                if not p.exists():
                    r["state"] = "not_writing"
                else:
                    t = datetime.fromtimestamp(p.stat().st_mtime, timezone.utc)
                    r["last_row"] = t.strftime("%Y-%m-%dT%H:%MZ")
                    r["state"] = "running" if now - t <= timedelta(hours=cron_window_h(it.get("schedule"), ev.get("max_age_h"))) else "not_writing"
        if r["state"] == "not_writing":
            r["gate"] = "defect"
            r["text"] = f"on in config, no row inside the window (last row {r['last_row'] or 'none found'}); cause not diagnosed here"
            if it["id"] in CELL_GATES:
                r["gate"], r["text"] = CELL_GATES[it["id"]]
            lr = _utc(r["last_row"]) if r["last_row"] else None
            if lr:
                r["age_days"], r["age_basis"] = (now - lr).days, "days since the last row"
            elif it.get("built_on"):
                r["age_days"], r["age_basis"] = (now.date() - datetime.fromisoformat(it["built_on"]).date()).days, "days since first commit (no row ever seen)"
        out.append(r)
    return {"basis": basis, "items": out}


# --------------------------------------------------------------------------- R1 / R2
def r1_table(res: dict) -> list[dict]:
    """One row per (phase, kind): built = running + not_writing + off + unverifiable + n/a; out_of_season and identity_copy are not counted."""
    rows = []
    for ph in PHASES:
        for kd in KINDS:
            sel = [i for i in res["items"] if i["phase"] == ph and i["kind"] == kd]
            if not sel:
                continue
            n = lambda s: sum(1 for i in sel if i["state"] == s)       # noqa: E731
            built = len(sel) - n("out_of_season") - n("identity_copy")
            rows.append(dict(phase=ph, kind=kd, built=built, running=n("running"), not_writing=n("not_writing"), off=n("off"), unverifiable=n("unverifiable"),
                             na=n("n/a"), out_of_season=n("out_of_season"), identity_copy=n("identity_copy")))
    return rows


def r1_text(r: dict) -> str:
    run = "n/a" if r["na"] and not r["running"] else str(r["running"])
    extra = [f"{r['not_writing']} not writing", f"{r['off']} off", f"{r['unverifiable']} no readback"]
    if r["na"]:
        extra.append(f"{r['na']} need the box")
    if r["out_of_season"]:
        extra.append(f"{r['out_of_season']} out of season")
    if r["identity_copy"]:
        extra.append(f"{r['identity_copy']} identity-copy")
    return f"{r['phase']:13} {r['kind']:12} {run:>3} / {r['built']:<3} running · " + " · ".join(extra)


def r2_rows(res: dict) -> list[dict]:
    rows = [i for i in res["items"] if i["state"] in ("off", "not_writing") or i.get("gate") == "no_path"]
    return sorted(rows, key=lambda i: (-(i["age_days"] if i["age_days"] is not None else -1), i["id"]))


def r2_lines(rows: list[dict], top: int = 10) -> list[str]:
    by = {g: sum(1 for r in rows if r["gate"] == g) for g in GATES}
    out = ["R2 by gate: " + " · ".join(f"{g} {n}" for g, n in by.items()) + f" · total {len(rows)}"]
    for r in rows[:top]:
        age = f"{r['age_days']} d" if r["age_days"] is not None else "age n/a"
        out.append(f"R2 {r['id']} [{r['kind']}/{r['phase']}] {r['state']} · gate {r['gate']}: {(r['text'] or '')[:150]} · {age} ({r['age_basis'] or 'no date'})")
    return out


def render(res: dict, all_r2: bool = False) -> str:
    b = res["basis"]
    lines = [f"RUNNING (W153.3) - readback basis: {'box ledgers (this checkout holds them)' if b['on_box'] else 'NO ledgers in this checkout; cell runners from box result ' + str(b['b1h_result'])}"
             + (f", ran {b['b1h_ran']}" if b.get("b1h_ran") else "") + f"; window = B1H grace {b['grace_h']:g} h", "R1 running / built, per phase x kind (never pooled):"]
    lines += ["  " + r1_text(r) for r in r1_table(res)]
    rows = r2_rows(res)
    lines += ["  " + ln for ln in r2_lines(rows, len(rows) if all_r2 else 10)]
    return "\n".join(lines)


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=str(REPO))
    ap.add_argument("--write", action="store_true", help=f"regenerate {INVENTORY_REL}")
    ap.add_argument("--check", action="store_true", help="exit 1 if the committed inventory differs from what the code and registries say")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--r2", action="store_true", help="print every R2 row, not the ten oldest")
    a = ap.parse_args(argv)
    repo = Path(a.repo)
    path = repo / INVENTORY_REL
    inv = build_inventory(repo) if (a.write or a.check) else None
    if a.write:
        path.write_text(json.dumps(inv, indent=1, sort_keys=False) + "\n")
        print(f"wrote {INVENTORY_REL}: {len(inv['items'])} items")
    if a.check:
        cur = json.loads(path.read_text()) if path.exists() else {"items": []}  # ledger-read-ok: config / registry / source text or the committed inventory (small), not a ledger
        bad = _strip(cur) != _strip(inv) or inv["unclassified_pm_keys"]
        if bad:
            print(f"DRIFT: {INVENTORY_REL} differs from the code / registries; unclassified PM_* keys: {inv['unclassified_pm_keys']}. Run --write.")
        return 1 if bad else 0
    stored = inv if a.write else json.loads(path.read_text())  # ledger-read-ok: config / registry / source text or the committed inventory (small), not a ledger
    res = evaluate(stored, repo)
    print(json.dumps(res, indent=1) if a.json else render(res, a.r2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
