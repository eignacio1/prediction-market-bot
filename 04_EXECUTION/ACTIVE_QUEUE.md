# Active queue — the only prompt file to read

> **SW-11. Wave 153 out 12-08 ~20:10 PT: six blocks, 153.1-153.6, below (152 closed; the earned leaf did not replicate). Decide B-198 (unit of testing) and B-134 in "Needs your decision". Memory NOT green. Muse on budget.**
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
> Standing operator directives: `04_EXECUTION/OPERATOR_DIRECTIVES.md` · doctrine: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.

## 🔥 GAP BURNER — standing block, always here (paste into its own terminal any time, alongside any wave)

Target: OPEN gaps **166 (2026-12-07; 214 on 12-05) → under 100**, closures with per-gap evidence only (D15) (operator 12-05 00:23 PT: "I want to get it to less than 100 eventually since we're in
the midst of a large institutional build portion of the project"; earlier 11-17 21:17 PT: "250+ gaps is ridiculously high"). Inflow runs
~2-3 a day from the waves, so the burner runs alongside every wave until the count is under 100.
It owns the status lines of existing gaps; wave blocks only append new ones. The window keeps this section at the top of the file.

```
GAP BURNER - STANDING - BURN OPEN GOVERNANCE GAPS TOWARD UNDER 100 - MODEL: Sonnet

FIRST: run `git fetch origin && git show origin/main:.claude/commands/gap-agent.md` and follow it (it binds this block: the never-list,
the classes, the state files 03_DECISIONS/GG_BURNDOWN.md and GG_AGENT_STATE.md, the stop rule). Read it from origin/main; do not
assume the local copy is current. Then read the newest 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W*.md for which files the running wave
owns - never edit those files.

TARGET: OPEN gaps (`grep -cE "^\*\*Status:\*\* OPEN\b" 03_DECISIONS/GOVERNANCE_GAP_LOG.md`) down by 60 a session, toward under 100.
Start with the HIGH, then MEDIUM, then LOW (live 2026-12-08 04:20Z: 166 OPEN = 0 CRITICAL, 8 HIGH, 78 MEDIUM, 79 LOW, 1 unlabelled;
re-grep before you start - never trust a count written here). D15: close only with per-gap evidence, never by regrouping or archiving.
BULK MODE (operator 2026-11-17 21:47 PT: 2 a tick is far too slow). For this session these pace rules replace gap-agent.md's; its
never-list still binds.
1) Bucket ALL OPEN gaps in one scripted pass: for every gap, extract the files, scripts, PRs, tasks and GG ids it names, and check them
   mechanically (exists, merged, an ancestor of box HEAD, duplicate). Write one table in GG_BURNDOWN.md: id, severity, age, class,
   one-line evidence. Classes: A fixed + evidence / B duplicate / D premise gone (names something that no longer exists, superseded by
   a later ADR or by the doctrine, or a one-season item the season has passed) / C small fix / L large / W owned by the running wave /
   O watch.
2) Close every A, B and D in batches of 20 per commit, each with its evidence line.
3) Then class C: up to 10 per tick.
4) L goes on the "Large (for waves)" list with a size; never start one.
If you stall, report the count per class so the window can route the rest.

COEXISTENCE: a wave runs alongside. You own the status lines of EXISTING gaps; blocks append new ones. `git pull --rebase` right before
every push of the gap log; never rewrite another session's text; run scripts/lib/gg_id_uniqueness_check.py before pushing.

Run as `/loop` ticks if the terminal has it; otherwise tick back to back. Stop per the stop rule. Report each tick: OPEN before -> after,
closed by class, and the Large list.
END OF GAP BURNER
```

> **RULE: prompt text here is ONLY for blocks firing now.** Closed prompts move verbatim to
> `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md`; closed waves keep their ROWS in the Sequencing track below.

**Verified against:** `origin/main` at ebadc90 (2026-12-08 ~04:20Z, SW-11), GitHub REST, and the box bridge (`deploy_truth_read`
20261208T005759Z: box HEAD 4ee4dd5d; `disk_retention_readback` 20261208T010207Z; `mem_sample_read` 20261208T004448Z; `exec_fills_count_read`
20261208T041036Z).

| Fact | Value |
|---|---|
| Highest GG / ADR | **GG-2064** · **ADR-0079** (T and EXP ids: assign at push time, never pre-assigned here) |
| Gap log | **166 OPEN** (0 CRITICAL · 8 HIGH · 78 MEDIUM · 79 LOW · 1 unlabelled), live grep 04:20Z |
| Registry | **129 cells: 76 shadow · 1 active · 2 blocked · 1 dark · 49 not built** (CLAUDE.md Right-now, generated 12-08) |
| Surface (ADR-0074) | 103 registry-live · 0 unreviewed · 9 no-alarm · **red: memory** (12-07 18Z evening minimum 155 MB) |
| Disk | 68.1% used, 7.9 GB free; retention cron live |
| Capital | **$0 real.** `kelly_fraction = 0.0` on every live band; flat demo stakes only (ADR-0050 / 0072) |
| Look 2 (due 10:00Z 12-08) | export 301 rows, 31,386 bytes: fits the 52,000-byte cap, 1 page, plan_sha f5d4430137c7c57e (counts only) |
| Open PRs | Wave 151: #751 (151.3, draft) · #752 (151.4, draft) · #753 (151.2) · #754 (151.5, draft) · 151.1 none yet · #686 parked |

---


## 🌲 RUNNING SITREP — the forest (kept by every strategic window; **SW-11 from Wave 151, 2026-12-07 →**; SW-10 ran Waves 131 → 150. Register: `04_EXECUTION/WINDOW_REGISTER.md`)

*Last update: **SW-10 handoff, 2026-12-07, Wave 150 CLOSED.** The previous sitrep (last recomputed at the W133/134 close) is archived in
ACTIVE_QUEUE_ARCHIVE.md; it was not recomputed at closes 135-150 (SW-10 audit). SW-11 recomputes at every close.*

### 📏 DISTANCE TO OPTIMUM — SW-10 handoff 12-07 (box `distance_read` 20261206T2055Z; D6 box d6_read 12-04 23:07Z)

| Measure | Value | Source / note |
|---|---|---|
| B1 · B1H | 77 / 129 · **65 writing** | B1H counts only cells writing rows (4 stale, 4 FLOW identity copies, 4 MLB out of season) |
| B2 · B3 · B4 | 22 / 26 · 5 of 5 bands · 6 props families, 1 parlay/combo family | |
| D1 | NFL {matchup, personnel, team, weather} on main (148.3); box read still shows team only | |
| D6 | **1-14 / 129** (strict 1 · loose 14, interim) · loose NBA 5 · NFL 2 · NHL 7 | range per D10; loose count winner's-curse prone (W145.1) |
| E1 · E2 · E3 | 6.5% of 6,931 demo orders filled · +$0.049 / filled contract after fees (451 settled) · fills 52.1% vs non-fills 48.4% | E2 interval at Look 1 spans 0 |
| P1 · P2 · P3 | 25 / 49 · 25 verdicts (12 hypotheses parked) · no first-look date | flat all of SW-10 |
| POWER (new, W151.3) | **13 of 34 open tests can decide this season** · NFL 5/12 · NBA 7/14 · NHL 1/2 · MLB 0/2 · cross-sport 0/4 | box `distance_read` 20261208T050921Z |
| OPEN gaps | 166 (GG max GG-2064) | 214 peak 12-04 |
| Surface | 103 live · 0 unreviewed · 9 no alarm · **red: memory** (12-07 18Z 155 MB) | `runtime_registry.py surface`; `mem_sample_read` 12-08 00:44Z |
| Disk | **68.1% used, 7.9 GB free** (was 75% on 12-04); retention cron live, compressing daily, 0 errors | SW-11 box `disk_retention_readback` 20261208T010207Z. The "~80% by 12-14" projection is superseded |

*SW-11 Wave 151 close, 12-08 05:30Z: recomputed from box `distance_read` 20261208T050921Z. B1 77/129, B1H 65, B2-B4, D6 (box d6_read 12-04), E1-E3 (fill join 12-03) and P1-P3 are unchanged; the POWER row is new. The measures that move next are E (Look 2, 10:10Z; the earned-leaf flip) and B1H (memory-gated flips once 151.1 + 152.1 deploy).*

---

## ▶ NOW — WAVE 160 · SW-11 · five Sonnet blocks, 160.1-160.5 (operator 12-15 19:09 PT: "give me 5 more"; "minor fixes that end up needing more work ... recursive / circular in strategic scope is almost useless")

**Wave 159 close (12-16 ~03:30Z).** All five merged. 159.1 landed #785 / #786 / #787 / #790.
- 159.2: NHL routing v2 DRAFT. 20 of 30 NHL leaves go to no bet; 10 puck-line leaves hold, so H-POOLED-1 is untouched.
- 159.3: NBA refs got a reader, built OFF. NHL refs and NFL inactives got a stop, because no caller exists. Both feed next Monday's Muse message.
- 159.4: NFL combo + multigame pooled PREREG DRAFT (H-COMBO-POOLED-1) and readbacks.
- 159.5: NFL in-play flip prepared, never applied. GG-2080: the installer would have duplicated a cron line.

**Why this wave is different: the 12% (window map, 12-15, verified file by file).**
- **The engines don't price our cells.** In every sport, the registered game cells are still priced by the frozen baseline models: EXP-037 NFL
  (nfl_model.py), EXP-038 NBA (nba_model.py), EXP-036 NHL (nhl_pregame.py) and the MLB pre-game model. The sport engines we have been building
  run only as side challengers (NFL board_v3, NBA engine v1-v3), or not at all: NHL's goals engine has no runner, and MLB's
  MLBEngineForecaster's only caller, mlb_board_daily.py, is paused. About 10 of 76 shadow cells log an engine price.
- **No sport prices the whole board from one draw set.** NBA props and combos use two different player layers. NFL's player legs come from the older
  board_v2. MLB's plate-appearance sim is the closest to the vision (game lines and hits from the same draws), but it is unwired.
- **This is the gap behind "12%",** and no amount of defect fixing closes it. Wave 160 builds the vision's core (ADR-0073: one engine per sport, the
  whole board from one simulation) as challengers. That is foundational: each block is built once and used by every family and cell of its sport.

**Pillars: DEPTH D4 / D6 in all five (engine stage; cells wired through the simulated-probability layer), BREADTH B4 (props, combos).**

**Pushback (window).**
- **Challenger first, not a swap.** The frozen models serve cells under their own PREREGs. Replacing them blind would throw away the
  forward evidence they carry. Each engine logs its price beside them; a pooled challenger PREREG judges it; serving changes only on a verdict (Earl's).
- **These are 3-hour slices of multi-wave work.** Each block states what "done for this slice" is, so the next wave continues the build rather
  than redoing it.
- **What's not here:**
  - Switch-ons: NFL in-play, combos, multigame. Those are the window's, one per green evening.
  - NHL routing v2: Earl's call after Look 3.
  - The demo-pricing flip: Earl's call after Look 3.

**Shape (strategic audit 12-15 ~19:45 PT, applied):**
- **One frozen draw spec, `GameDraws`, in COMMON_RULES_W160.** Every engine block emits it; nothing gets re-plumbed later.
- **One challenger runner, one ledger, one switch (160.1).**
- **The router itself sees engine prices,** through a dual-p routing record. Without that, logging engine prices beside serving prices is only a
  model-vs-market comparison, which is never the verdict (DOCTRINE §1).
- **A fast lane:** families with no serving price take the engine as their first price.
- The audit also caught a window miss: NBA already had a GameDraws type (sgp_price.py), which the spec now generalizes (W108).

**Surface:** 160.1 adds one runner, status off. **Dependencies:** none at build time. 160.2-160.5 import the frozen spec; 160.1's golden
tests use the existing NBA / MLB draws.
**Common rules:** `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W160.md` (the "challenger only" rule governs every block). **Gate:** wave_preflight_check: one explained finding (price.py matched inside combo_price.py). **Strategic audit:** SEND WITH CHANGES, all 6 applied.

### W160.1 — THE SHARED BOARD: GameDraws CONTRACT, LEG PARSER, ONE CHALLENGER RUNNER, AND THE ROUTER SEEING ENGINE PRICES

```
W160.1 - DEPTH D4 / D6 (foundational; cross-sport) - MODEL: Sonnet
PURPOSE: today each sport prices legs its own way: NBA has sgp_price.price_combo and combo_price.price_kalshi_combo, NFL combo_price.price_combo, MLB
joint_board.joint_leg. And the router never sees an engine price (decision_trees/router.py route() l.224 takes one Situation.model_p, from the
serving model). Build the one shared board that every engine feeds, and let the tree route on engine prices as well as serving prices.

READ FIRST: COMMON_RULES_W160.md (the frozen GameDraws spec and the challenger rule), nba_engine/sgp_price.py (GameDraws l.41, build_leg, price_combo),
nba_engine/combo_price.py, nfl_engine/combo_price.py, mlb_engine/joint_board.py, mlb_engine/sim.py, decision_trees/router.py (Situation, route l.224),
c5_execution/market_type_registry.py (registered families and ticker forms).
1. new board_draws/contract.py: GameDraws exactly as the spec, generalizing sgp_price.GameDraws (re-export or subclass; never a parallel type).
2. new board_draws/legs.py: Kalshi ticker -> Leg for every REGISTERED family plus combo / multigame leg forms; fixtures from real tickers (no outcomes).
   Also, once, the Kalshi series survey for all four sports (public API, counts per series open now) as a list for the registry; no edit.
3. new board_draws/price.py: single-leg and joint price from GameDraws. Golden tests: equals sgp_price.price_combo and joint_board.joint_leg to 1e-9
   on fixed seeds. List every existing pricer for deprecation in the handoff; replace nothing this slice.
4. Adapters for NBA (sgp_price / joint draws) and MLB (sim.py draws) only; NFL's comes from 160.5, NHL's from 160.4.
5. The dual-p routing record: for one shadow row, route() is called twice (serving p and engine p) and both arms / leaves are recorded. route() is
   unchanged; tests prove identical output for the serving call.
6. The ONE challenger runner + ledger schema (default-OFF switch, one memory line on fixtures), reading any GameDraws a sport emits. Switch nothing on.
7. Handoff (10 min): the contract, families parsed, golden results, the deprecation list, the series survey, and "not verified".
END OF BLOCK
```

### W160.2 — NBA: EMIT ONE GameDraws PER GAME FOR THE WHOLE BOARD (team means + the joint player layer)

```
W160.2 - DEPTH D4 / D6, BREADTH B4 - MODEL: Sonnet
PURPOSE: NBA prices game lines with EXP-038, reb / ast / threes with engine_v2 + props.py (W110.4: wrong same-player covariance), points with a separate
model, and combos with joint.py. Emit ONE GameDraws per game from which every NBA family prices: engine team means plus the joint.py player layer.
That carries the built depth into it: use engine_v4 / engine_v4_pam means, or state exactly why v3.

READ FIRST: COMMON_RULES_W160.md (the GameDraws spec), nba_engine/joint.py, sgp_price.py, engine_v3.py, engine_v4.py, engine_v4_pam.py, live_v3.py,
props.py, pregame_shadow/nba_engine_props_forecaster.py, nba_player_points_model.py, pregame_shadow/nba_model.py (EXP-038: read-only), W110.4's result.
1. new nba_engine/board_draws_v1.py: per game, GameDraws (team scores + every player stat the registered families need, same index), point-in-time
   inputs stamped in inputs_stamp, cached per game per as_of.
2. Tests: same-player covariance matches W110.4's corrected structure; team means match the chosen engine; known-answer prices.
3. PREREG_DRAFT_NBA_BOARD_1.md: router(engine p) vs router(serving p), pooled across families, net per arm, decision date this season.
4. Memory and runtime per slate on fixtures. No runner (160.1 owns it). Handoff (10 min): families covered, the v3 / v4 / v4_pam choice and why,
   memory, the PREREG draft, and "not verified".
END OF BLOCK
```

### W160.3 — MLB: THE PLATE-APPEARANCE ENGINE EMITS GameDraws, WITH PARK FACTORS AND FOUR MORE PROPS (opening-day slice)

```
W160.3 - DEPTH D4 / D6, BREADTH B4 - MODEL: Sonnet
PURPOSE: MLB's engine is the closest to the vision (mlb_engine/sim.py prices moneyline, run line, total, team totals and batter hits from the same
draws), but it is unwired and lacks park factors. This slice: park factors, strikeouts / total bases / HR / RBI from the same draws, and GameDraws
output. Bullpen fatigue and wiring are a later slice: MLB is idle until spring.

READ FIRST: COMMON_RULES_W160.md (GameDraws spec), mlb_engine/ (sim.py, pa_model.py, joint_board.py, forecaster.py, lineup_aware.py, pit.py), SEATS/mlb.toml,
pregame_shadow/mlb_model.py (serving: read-only), the 2026 MLB archive (postseason only: count first, rule 3).
1. pa_model.py: park factors, point-in-time, from free data, with known-answer tests.
2. sim.py: per-batter strikeouts, total bases, HR and RBI tracked on the same draw index as hits.
3. new mlb_engine/board_draws_v1.py: GameDraws per game (scores, periods if cheap, players), inputs stamped.
4. PREREG_DRAFT_MLB_BOARD_1.md (router(engine p) vs router(serving p), pooled, decision dates in the 2027 season). Handoff (10 min): families covered,
   park factors' effect on known answers, memory, and "not verified".
END OF BLOCK
```

### W160.4 — NHL: THE GOALS ENGINE EMITS GameDraws (ML / PUCK LINE / TOTAL), AND NHL's FAST-LANE FAMILIES

```
W160.4 - DEPTH D4 / D6, BREADTH B4 (fast lane) - MODEL: Sonnet
PURPOSE: NHL's engine (nhl_engine/goals.py, model.py: xG cross, goalie GSAx, rest) is used by no cell or runner; it is only imported by filter_supply and
coverage. Every NHL cell is priced by the frozen Poisson GLM (EXP-036). Make it emit one GameDraws per game. Then name which unpriced NHL families it
can price first, through the fast lane (no serving price to challenge).

READ FIRST: COMMON_RULES_W160.md (GameDraws spec, fast lane), nhl_engine/goals.py, model.py, model_pit.py, inputs.py, decision_tree.py,
c3_forecasting/nhl_pregame.py (EXP-036: read-only), archive_intake/snapshots.py (vendored goalies), SEATS/nhl.toml, 160.1's series survey if it is on main.
1. new nhl_engine/board_draws_v1.py: per game, regulation and overtime goals as the markets settle them, and periods, from model.py's intensities.
   The starting goalie from the vendored snapshot where present (flagged absent otherwise), point-in-time, in inputs_stamp.
2. Known-answer tests; the moneyline / puck line / total prices from the draws vs EXP-036's on fixtures (both shown; no verdict).
3. PREREG_DRAFT_NHL_BOARD_1.md: (a) router(engine p) vs router(serving p) for the existing cells; (b) a fast-lane shadow PREREG for team totals and
   periods if Kalshi lists them (160.1's survey, or the public API counted here once).
4. Memory per slate. No runner. Handoff (10 min): families covered, the fast-lane list, memory, and "not verified".
END OF BLOCK
```

### W160.5 — NFL: A PLAYER LAYER ON THE BOARD_V3 DRAWS, EMITTED AS GameDraws (props and combos from one simulation)

```
W160.5 - DEPTH D4 / D6, BREADTH B4 (fast lane for NFL props) - MODEL: Sonnet
PURPOSE: NFL board_v3 (drive-by-drive) gives joint team scores but no players. Player legs still come from the older board_v2 draws (player_layer.py).
Put the player layer on the v3 draws and emit GameDraws, so NFL props and same-game combos price from one simulation. QB availability is the next slice:
the season ends 01-10, so its forward value is next season.

READ FIRST: COMMON_RULES_W160.md (GameDraws spec, fast lane), nfl_engine/board_v3.py (simulate l.233), board_v2.py, player_layer.py, combo_price.py,
v3_params.json, pregame_shadow/nfl_model.py (EXP-037: read-only), pregame_shadow/passyds_model.py, SEATS/nfl.toml, 160.1's series survey if it is on main.
1. Player layer on v3: per-drive play allocation (pass / rush / target shares from nflverse, point-in-time), giving same-index player stat arrays on v3's draws.
   Known-answer tests against board_v2's layer on fixtures.
2. The NFL adapter: v3 draws + players -> GameDraws (inputs stamped).
3. PREREG_DRAFT_NFL_BOARD_1.md: router(engine p) vs router(serving p) for the existing NFL cells (decision date before or at the playoffs), plus a
   fast-lane shadow PREREG for the NFL prop families Kalshi lists.
4. Memory per slate. No runner. Handoff (10 min): the player layer, families covered, the fast-lane list, memory, and "not verified".
END OF BLOCK
```



### W160.6 — MUSE FEED, END TO END: THE BOT GETS MUSE'S FILES EVERY DAY (fire as a sixth terminal, or first in Wave 161)

```
W160.6 - RUNNING / DEPTH (D1 qualitative + availability; the only Muse feed the bot reads is a week stale) - MODEL: Sonnet
PURPOSE: Muse writes its snapshot files daily, but the box's copy (qualitative_data/archive_vendor/snapshots/, MANIFEST archive_sha 8243720d) stops at
2026-12-08 22:00Z. Vendoring (scripts/muse_snapshot_vendor.py) is a manual step pinned to one archive SHA, the pin is also H-DEPTH-NHL-1's frozen pin,
and no job refreshes it. Build the end-state feed once: a daily refresh into a LIVE directory, kept separate from frozen-test pins, with a
freshness alarm. Every current and future Muse family then reaches the bot without anyone remembering to copy it.

READ FIRST: COMMON_RULES_W160.md, src/prediction_market_bot/archive_intake/snapshots.py (vendored_dir, families, manifest, PIT rule), scripts/muse_snapshot_vendor.py,
archive_intake/nba_refs.py, decision_trees/filters/nhl_depth.py (NHL_MUSE_DIR, assert_pit), the H-DEPTH-NHL-1 PREREG (its pin), .github/workflows/*.yml (patterns;
the box-task workflow shows how jobs commit), RUNTIME_REGISTRY.toml, rule 10 (the archive is read-only).
1. Two directories: `.../snapshots/live/<sport>/` refreshed daily, and `.../snapshots/pinned/<test-id>/` for frozen tests (H-DEPTH-NHL-1 keeps its pin;
   move its files there, byte-identical, with tests). Readers take live by default; a frozen test's reader takes its pin.
2. A daily GitHub Actions workflow (after Muse's goalies run, about 22:30Z) that reads the private archive with secret ARCHIVE_READ_TOKEN (a read-only
   fine-grained token Earl creates; never in code), runs muse_snapshot_vendor.py into live/ for the enabled families, verifies the manifest and
   sizes, and commits data-only to main. If the secret is absent it exits 0 with one line saying so. A RUNTIME_REGISTRY entry and a docs_guard
   allowance for data-only commits.
3. A freshness alarm in the governance scan: live snapshot_last older than 36 h while Muse's HEARTBEAT shows the family ran = RED.
4. The same row contract for every family (as the goalie files): snapshot_at_utc, game date / id, team, the family's fields, source; an
   unknown family is refused, not guessed.
5. Nothing reads live/ on the box until its family is enabled (PM_MUSE_SNAPSHOT_FAMILIES), as now. Handoff (10 min): the workflow, the dirs, the alarm,
   what Earl must create (the secret's exact name and scope), and "not verified".
END OF BLOCK
```


### ADDENDUMS 160.2-A .. 160.5-A — paste into the SAME terminal when its block finishes (operator 12-15 19:29 PT: 160.2 finished in 6 minutes)

Each one continues its block toward that sport's end-state engine. It is the work the "emit GameDraws, no runner" cut removed, with
nothing to redo later. Same rules (COMMON_RULES_W160), same handoff, appended to the block's.

```
160.2-A - NBA: THE END-STATE MEANS AND EVERY NBA FAMILY FROM THE DRAWS
1. Means: the draws take engine_v4_pam's team means (v4 matchup + PAM), not v3. If v4_pam cannot run point-in-time for a past game, say which input
   is missing and fall back to v4 for that game only, flagged in inputs_stamp. Memory per slate measured (v4 was gated on memory, B-141).
2. Every registered NBA family prices from the same GameDraws: spread, total, team totals, moneyline, points, rebounds, assists, threes, and same-game
   combos. A family the draws cannot price yet is listed with the missing stat.
3. Calibration on admissible rows only (GG-2075 rule: games before the earliest forward start of any test reading NBA): per family, the draws' price vs the
   serving price, and log loss / Brier beside each other with n. Report only; no verdict (Brier is never the verdict, DOCTRINE §1).
4. Tests: point-in-time (no input stamped after the row), and same-player covariance (W110.4).
```

```
160.3-A - MLB: BULLPEN AND PLATOON INTO THE PLATE-APPEARANCE MODEL
1. Bullpen fatigue: reliever pitches over the last 3 days and back-to-back use cut that reliever's availability in sim.py, point-in-time.
2. Platoon: batter vs pitcher-hand rates by handedness with shrinkage to league (pa_model.py), known-answer tests.
3. A 2026 regular-season backtest set from free MLB data plus Kalshi history (free endpoints, rule 12; cache in the block's folder; count first,
   exclude any row a frozen test owns): calibration per family, with n and power. Report only.
```

```
160.4-A - NHL: A SKATER / GOALIE LAYER ON THE GOAL DRAWS
1. Allocate each drawn goal to a scorer and up to two assisters from point-in-time rates (TOI share, PP unit, shooting%), shrunk to the league.
   Shots and saves from the same draws for the goalie, using the vendored starter where present. players[] in GameDraws on the same index.
2. Price any NHL player families Kalshi lists (160.1's survey, or the public API counted once here) from those draws, as a fast-lane proposal.
3. Tests: per-game goal totals unchanged by the allocation; known-answer shares.
```

```
160.5-A - NFL: QB AVAILABILITY INTO THE SIMULATION, AND TD PROPS
1. The starting QB from the nflverse injury snapshot / QB challenger inputs (nfl_qb_challenger_v1), point-in-time, shifts board_v3's offensive
   parameters (pass efficiency, sack and INT rates). Unknown is flagged in inputs_stamp, never guessed.
2. Anytime-TD and passing-TD prices from the player layer on the v3 draws, for the families Kalshi lists.
3. Known-answer tests: a backup-QB game moves the team's scoring distribution the way the 2016-2025 nflverse record says (fit on early seasons, checked on later ones).
```

## Needs your decision
> **SW-11 12-15 19:30 PT: one action only you can take.** Create a fine-grained GitHub token, read-only, for repository eignacio1/sports-intel-archive
> (Contents: Read), and save it as Actions secret ARCHIVE_READ_TOKEN in eignacio1/prediction-market-bot. Without it the bot's copy of Muse's files
> stays frozen at 12-08 (W160.6 builds the daily refresh that uses it).

> **SW-11, 12-15:** (1) send the Muse message (`04_EXECUTION/MUSE_MONDAY_2026-12-15_DRAFT.md`, paste section); (2) after tonight's Look 3, your ruling on DEMO_BOOK_PRICING (#788; `12_EXPLORATORY/demo_pricing/DECISION_DEMO_PRICING.md`).

> **RULED 2026-12-08 22:14 PT (operator: "Yes you have my approval for the recommendations regarding operator decisions"): all three as recommended.** (1) vendor switch stays on; #769 rebased as #770 and merged by the window. (2) wait for 154.1, then decide (b) as a labeled secondary read. (3) stop t4-mlb until MLB spring training: the window adds a stop task after 154.2 lands (154.2 owns box_tasks.py this wave), registry status in the same PR. Was: SW-11, Wave 153 close - three for the morning:
> **1. Muse NHL snapshots: confirm your yes.** The 153.5 terminal recorded your approval as "Continue -- you have my approvals" and switched
> `PM_MUSE_SNAPSHOT_VENDOR=on` on the box; PR #769 (pin bump to 8243720d) is green. The window did not see that approval, and it is not in
> DECISION_LOG. Your 19:44 ruling said switch-on after memory is green. **Recommended: keep it on and merge #769** (read-only small files;
> NHL goalie rows reached the bot for the first time, 0 -> 590). The window holds #769 until you say yes.
> **2. Execution measurement if the demo book is dead (decide before Look 3, 12-15; 154.1 brings the facts).** (a) Taker orders on demo
> for chosen arms: always fill, but they only measure the cost to cross a thin demo book. (b) Measure execution against the production
> venue's public tape as a labeled counterfactual beside E1. Doctrine says that is not execution evidence (GG-527), so it would need your
> amendment. (c) Accept that real execution evidence waits for G6. **Recommended: wait for 154.1;** if the fast fills were one source that stopped,
> then (b) as a labeled secondary read plus settlement-first pooled tests (154.4), with no change to H-EXEC-4.
> **3. Idle MLB service holds memory.** `run_t4_mlb_live.py` (t4-mlb, the one ACTIVE cell) held 133 MB at the 12-08 evening's lowest
> hour with MLB idle until 2027. Stopping it until spring frees the most memory of any single change, and memory gates the NFL ARITH flips and the
> NHL in-play install. **Recommended: stop t4-mlb until MLB spring training** (no real capital involved; restart is one line). Your call by name.

> **SW-11 (12-07 ~17:50 PT), new:**
> **DONE 2026-12-07 17:37 PT (operator: "Go ahead and switch them off"):** SW-10's two leftover scheduled tasks are disabled. Was: switch off two of SW-10's scheduled tasks: "H-EXEC-4 Look 2 (12-08)" (11:00Z) and "After Look 2: retire markout, lift NFL withholding" (11:40Z). My copies run first (10:10Z, 10:50Z) and ownership is logged in DECISION_LOG, so theirs should stand down; switching them off removes the risk.
> **Muse:** the 12-07 message was applied 05:00Z (16 jobs, 83 runs/week, STATUS 1.32 MB -> 0.33 MB). **Reply to send now** (in chat and below): IG unfollow watch stays off this week (your call: say the word to turn it on); feed-pulse jobs: does it cost usage; claim order C-5889 then the 61 cut-off chunks; usage % in HEARTBEAT.
> **RULED 2026-12-08 19:44 PT (operator: "Proceed with recommendations for those decisions"): (a)+(b) now, (c) after W153.2; DOCTRINE §1 + HYPOTHESIS_DOCTRINE I.6.** Was: Unit of testing (B-198) - the window recommends (a)+(b): 152.2 showed the one earned leaf does not replicate on independent data (-0.4c on 196 games), and 1 BH pass in 83 leaf looks is weak evidence on its own. (a) **No new 15-game leaf tests**; existing frozen ones run to their looks. (b) **New forward tests at the split / mechanism level, pooled across leaves, with sequential monitoring** (e.g. the NBA shot-zone split if 153.6 holds), each with power and a decision date this season stated up front. (c) **Fill-based execution tests** once 153.2 restores fills. Your call: (a)+(b) now, (c) after 153.2; or something else.
> **RULED 2026-12-08 19:44 PT: vendor.** Was: B-134 - Muse snapshot files on the box: the window recommends **vendor** the small daily snapshot files into the bot repo at a pinned archive SHA (the box already pulls the repo; no token on the box). 153.5 builds that path OFF either way; switching it on is a separate step you approve by name once memory is green (and a pin bump is a PREREG amendment, yours).
> **151.4 and B-134:** once the archive split is scored, putting its small derived table on the box is your open B-134 call (vendor at a pinned SHA, recommended). Nothing reaches the box until you say yes.

> **SW-10 handoff (12-07) — open for Earl, one line each, SW-11 owns them:**
> **Unit of testing (SW-10 audit, B-198):** coarser leaves / pooled-sequential / fill-based tests, vs ~one earned leaf a year. Recommended: no new 15-game leaf test until you answer; brief `12_EXPLORATORY/edge_location/power_ledger/STEPBACK_W150_1.md`.
> **Step-back** (your 12-05 ask): after Look 2, using the brief above.
> **GG-2054:** move the stale Mac root checkout (your machine). Recommended: yes.
> **B-134:** Muse token vs vendoring. Open.
> **Class-O gaps:** GG-1254 (pre-register a forward window for the 11 W89.2 survivors: yes, when ride is next scheduled); GG-416 (re-derive Gate 2/G7 on the tick grid before any gate cites it: yes); GG-408 (EXP-027 NFL incumbent has no artifact: retire the head-to-head recommended).
> **Hard Rule 9** band clause vs ADR-0068 horizon bands: your call (open since 11-30).
> **DECIDED 2026-12-06 14:36 PT (D15, operator: "No don't land the batch"):** #737 batch 2 (79 gaps archived unfixed) is not landed; #737 closed by the window (batch 1 already on main via #743). 150.2 does the evidence version and comments its closures on #737.
> **DECIDED 2026-12-06 13:29 PT (D13, operator: "I accept both recommendations"):** the withholding lifts for **the earned leaf only** (taker orders); every other NFL per-leaf leaf stays withheld. The 12-08 11:40Z scheduled run does it with W149.2's switch.
> **DECIDED 2026-12-06 13:29 PT (D14):** earned-leaf taker orders are **excluded** from H-EXEC-4's judged population from Look 3 (dated amendment `12_EXPLORATORY/edge_location/exec_fills/AMENDMENT_2026-12-06_EARNED_LEAF_TAKER.md`); Look 3's cut (look_3_cut -> ab_read) already drops them; 150.3 proves it end to end (B-196).
> **W148 (12-05 14:30 PT), FYI not a decision:** the API-Sports in-play source feeds only the 4 NFL last-quarter (T5) cells. The window flips those itself once 148.5's dry run shows rows, calls under budget and a memory figure the box can carry. The 4 full-game ARITH cells need a pre-registration amendment to run on API-Sports; 148.5 writes that decision for you.
> **DECIDED 2026-12-06 (operator: "proceed with the recommendation") — W148.5, the 4 full-game ARITH cells on API-Sports:** yes, as EXP-NFLINPLAY-003 (dated addendum, own id, 6-minute cadence, drive term off; 001 untouched and BLIND). Pre-registration committed, no code or env yet. Next: a block builds the runner change behind a default-OFF flag, then the window switches it on with the T5 flip. Arithmetic: `04_EXECUTION/W148_5_NFL_T5_FLIP_AND_ARITH_DECISION.md`.
> **W147.3 (12-05), the earned leaf's closing line:** amend the frozen decay-watch PREREG (PREREG_DECAY_WATCH_W146_1 s.2) so CLV is measured against the last archive mid before kickoff (covers 95.7% of rows; the old definition can never be measured for this leaf). Window recommends yes, as a dated amendment. Say yes / no.


> **DRAFT 12-05, your call (W146.1):** the first earned leaf's demo-fill qualification (`12_EXPLORATORY/earned_leaf/PREREG_QUALIFICATION_DRAFT_W146_1.md`).
> (1) Placement: **taker variant for this leaf only (recommended)**, or leave RIDE resting. (2) Lift the NFL withholding for **this leaf only
> (recommended)**, or for all NFL per-leaf leaves as D3 reads today. Accepting changes nothing by itself: the build (a leaf-scoped crossing rule,
> an order tag the placement A/B excludes) is its own block, Kelly stays 0, and it qualifies a leaf, not the NFL book or G6.

> **Decided 12-03 23:01 PT (D5):** NBA box scores from API-NBA's free plan. Account created by the operator 12-03 23:05 PT (100 / day per
> sport). W141.7 asks for the key at its terminal prompt (never the chat) and does the rest.

> **Decided 12-04 08:39 PT (D6):** D6 layer 5 counts by profit, always (theoretical while shadow). DOCTRINE §7; the code follows in B-165.

> **Decided 12-04 15:35 PT (D8, D9):** D6 profit is to be "regression backed against quant mechanics based on the type of bet that's being
> made, market, size etc etc" (B-179, next wave); interim counts reported as both numbers. NFL engine v3: "yes - switch NFL on" (ON).
> **Decided 12-04 15:39 PT (D10):** "our ACCEPTANCE for "profitability" can be banded ... we can proceed with a range". D6 is reported as a
> range (today 1-14 cells, interim); B-179 pre-registers the band edges on the regression-backed estimate.

> **Decided 12-05 10:07 PT (D11, D12):** retire the markout collector ("Yep go ahead and retire it"; the window files it after Look 2 on
> 12-08); the earned leaf's qualification PREREG accepted ("also yes put the demo orders on the leaf"), placement B (taker), in force from
> D3's lift after Look 2 once B-195 builds the taker variant.

> **Approved 12-04 11:04 PT (operator: "Yes approved"):** `nfl_combo_shadow_install` (NFL same-game combos T1-T3, pot of gold; W142.1;
> SW-10 D7). Not filed yet: the disk gate (GG-2049) refuses installs today. The window files it once, after 143.5 merges and a fresh
> disk_read shows the gate's projection within 80%, and reports the result.

> **Decided 12-03 16:33 PT** (operator: "proceed w recommendations for these operator decisions"; DECISION_LOG SW-10 D1-D4):
> 1. ESPN (GG-2033): no routing around the block; tips from a vendored schedule (W139.1); other ESPN consumers get permitted sources or GGs.
> 2. Leaf map (GG-2010): v1 stays frozen until LEAF-MAP-FWD's judged n; v2 is a pre-registered shadow challenger after W139.2's brief.
> 3. NFL per-leaf withholding: stays on until Look 2 (12-08 10:00Z), switched off in the first wave after.
> 4. Pot-of-gold weekly: `evidence_weekly_install` with PM_POT_OF_GOLD_ARM=1, approved; filed by the window once the budget is GREEN.

> **W139.1 (12-04), one line to confirm:** the vendored NBA tip times come from the `sportsdataverse-data` GitHub release (MIT; ESPN's schedule republished there, which the box already reads for its event store), not from an ESPN or NBA host. If you want a league-published file instead, say so and only the by-hand builder changes (GG-2040). The two ESPN hosts that still answer the box (`site.web.api.espn.com`, `sports.core.api.espn.com`) were NOT used. NFL kicked off 12-04 01:15Z with no injury snapshot and no in-play feed (GG-2037); nothing can recover that game.

> **W140.1 (12-04), a source decision for the NFL in-play pricer (GG-2037):** it is installed and live (your 11-25 approval), but it cannot see which game is live: its game list is the ESPN scoreboard (`site.api.espn.com`), which 403s the box. It now logs BLIND instead of IDLE. No permitted source for a live NFL game list exists in the repo (nflverse is post-game only). Two ESPN hosts still answer the box and were NOT used under your 12-03 rule: `site.web.api.espn.com` (scoreboard) and `sports.core.api.espn.com` (the plays feed it already reads once it has a game id). Choose: **(a)** permit one of them for the in-play pricer's game list only; **(b)** the window finds a non-ESPN free live feed (none known); **(c)** leave it BLIND until ESPN lets the box back. Under (b) or (c) the ~12-15 EXP-NFLINPLAY-001 forward look cannot reach its n (>= 40 games) this season. The injury snapshot and the position resolver no longer need ESPN (nflverse injuries / schedule; Kalshi settlement).

> **APPROVED BY NAME 2026-11-25 20:42 PT (approval stands, 0 of 5 installed; 12-01 GREEN read failed on two new peaks, W137.4 fixes them):** `props_arm_orders_install` · `nhl_inplay_install` · `data_offload_install` (accepts MoneyPuck's terms) · `archive_dense_install` · `mlb_board_install` (must run by 2027-03-18).
> **W131.1 STOPPED at the pre-check, 2026-11-26 04:52Z (GG-2014):** box free memory 39 MB (< 250 MB floor), 20 OOM kills / 24 h, SURFACE BUDGET RED (two silent NBA combo arms). Result stems `20261126T0452Z_box_memory_read`, `20261126T0452Z_budget_read`, `20261126T0501Z_silent_arms_read`. Next: a box memory/overlap fix wave, then re-run the pre-check and the five installs. Nothing to decide from the operator.
>
> **W134.6 (2026-12-01): combo RFQ writing rows, 0 OOM kills since #633, budget GREEN, but slate-peak memory unmeasured, so NOT GREEN; 0 of 5 installed.** `mem_sample_install` approved and DONE 00:44Z (logger live, once a minute, read-only, removable with `mem_sample_uninstall`). Next: after one full slate run `mem_sample_read` + `box_memory_read_w134`; GREEN gates the five installs. No yes needed from you now.
>
> **OPEN:**
> - **Muse's GitHub token expires ~2027-02-28** (fine-grained, sports-intel-archive only, made 11-30). Renew it before then: same steps, paste the new one into Muse's Settings → Secure store.
> - **Muse's git transport (Muse, 11-27):** Muse's runtime strips the SSH setting from its git config on every call, so Muse can't pull its queue or push snapshots. Fix it on Muse's side before runs resume Mon 11-30: allowlist that setting there, or give Muse HTTPS access with a token scoped to the archive repo only. Window recommends the scoped HTTPS token; never disable the safety wrapper.
> - ~~SW-9's Monday check-in~~ DONE 2026-11-25 20:49 PT: cancelled (operator); re-scheduled into SW-10's chat for Mon 11-30 21:00 PT (`trig_01F9qqN998ufNNN7w9Vo1WXU`).
> - Muse goalie / referee files on the box (W129.1): (a) read-only token in box .env, or (b) vendor small files at a pinned SHA. Window recommends (b), pinned past 11-24 after Muse resumes.
> - Long-carried: GG-529 (EXP-038 second look before January) · leaf map v2 promotion (GG-2010) · PM_LEAF_MAP_VERSION is yours.
> - **Markout collector cron minute (W145.5, 12-05):** `deploy/cron.demo_fill_markout` runs `4-54/10`, so :14 :24 :44 :54 land on the same minute as `nba_player_points_t3`
>   (`14,24,44,54`). The memory cut makes the overlap cheap (peak ~52 MB on the fixture vs 266), so this is tidiness, not urgency. Candidate: `9,29,49 * * * *` (every 20 min; the only
>   other jobs on :29 / :49 are the daily 13Z `nhl_event_store_refresh` and the 13:49 job). A 20-min cadence delays a +30 min markout by under 10 min. There is no install task for this
>   cron yet; it needs a `demo_fill_markout_cron_install` box task built first, then your approval of that name. **Also yours:** the job has written 0 new rows since 11-19 06:24Z
>   (no shadow orders logged after 11-18 00:51Z); retire it or keep it for when shadow orders return.

---

## DO NOT — standing

- **Never bypass, disable, or work around a permission control.** Record the exact command and the exact refusal text, then hand back. An approval authorizes a CHANGE, never a bypass.
- **Submit no order against the production Kalshi account or with real funds. Demo only, always.**
- Touch sizing or any `kelly_fraction` without an ADR, including T1.
- Push code to main while an MLB game is live (until GG-432 is decided).
- Promote `assert_ledger_invariants.py` to `--strict`.
- Repair or backfill a DERIVED field without establishing provenance first (GG-228).
- Land red work to clear a backlog.
- Relabel a pre-registered verdict, or change a pre-registered parameter, after seeing results.
- Recommend against a sport, band or market family on one finding.
- Modify or re-time an existing price-capture window. Additive sibling writers only.
- Rotate, truncate or clear a VPS log or journal.
- Restart a production service without a scoped, written authorization. Do not hand-pull on the VPS.
- Add or edit a cron entry without explicit operator authorization.
- Pre-assign T-/GG-/ADR- numbers. Claim at run time; verify uniqueness across `git log --all`.
- Report a live fix RESOLVED without proving the RUNNING process contains it.
- Manufacture a position, a row, a cohort member, a price, a fill, or a final score.
- Delete, truncate or rewrite a live pool file. Work on copies.
- Weaken a predicate, or widen an allowlist without citation, to raise a count.
- Modify `p_hits_gte_threshold` — 1,694 rows' provenance citation rests on its source hash.

