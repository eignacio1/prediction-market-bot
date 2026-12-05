# Gaps by Arm — GENERATED (do not hand-edit)

Source: `GOVERNANCE_GAP_LOG.md` live entries only (resolved-class gaps live in the archive). Regenerate: `python3 scripts/generate_gap_arm_index.py`. Arm = T-374 manual classification where one exists, else title-keyword **(auto)** — 141 of 153 are auto and unreviewed.

**Counts:** Core=108 (73 OPEN), MLB=18 (4 OPEN), NBA=17 (7 OPEN), NHL=10 (5 OPEN) — 153 live gaps.

## Core (108)

- GG-014 — PARTIALLY RESOLVED · UNSPECIFIED: Kalshi API HTTP 429: ~50% of Order Placements Rate-Limited in Paper Mode
- GG-020 — ACCEPTED UNCERTAINTY · UNSPECIFIED: Kalshi Taker Fee Rate (0.07) Never Verified Against Actual Transaction Receipts
- GG-045 — OPEN · LOW: Maximum Effective Bankroll Constrained by Kalshi Market Depth: Capital Ceiling Unanalyzed
- GG-091 — PARTIAL RESOLVE · MEDIUM: `mypy --strict` Full-Tree Baseline: 365 Pre-Existing Errors in 57 Files, Not Yet Remediated
- GG-127 — IN PROGRESS · UNSPECIFIED: 00_ADMIN/README.md (designated nav hub, ADR-0001) went ~7 weeks with zero updates while the project moved thro
- GG-134 — OPEN · MEDIUM _(auto)_: `mc_empirical_bootstrap.py`'s forward-risk projection has four unmodeled scope gaps not disclosed as limitatio
- GG-136 — IN PROGRESS · UNSPECIFIED _(auto)_: No standing archival cadence exists for `04_EXECUTION/TODO_NEXT.md`'s own `## T-NNN` task sections (same class
- GG-158 — OPEN · MEDIUM _(auto)_: Price archive had zero off-VPS copies for 3+ sessions despite repeated "verified"/"deployed" reports; same fai
- GG-183 — OPEN · LOW _(auto)_: Per-cell kill-switch state (ADR-0053 §2.3/§6.3 item 4) has a store and a resolution helper but is not wired in
- GG-184 — PARTIALLY RESOLVED · LOW _(auto)_: `open_position()`'s `market_type` parameter defaults silently; 100% of live call sites rely on the default rat
- GG-186 — PARTIALLY RESOLVED · HIGH _(auto)_: SESSION_CLAIMS.md closure rows for T-458 and T-460 asserted "CLOSED" from local branch/commit state alone, wit
- GG-187 — OPEN · LOW _(auto)_: T2's gross-edge formula is known but epoch-conditional; unsafe to backfill into assert_ledger_invariants.py's 
- GG-192 — OPEN · MEDIUM _(auto)_: C4 tracks exposure at exactly two granularities (single bet-evaluation, whole portfolio) with nothing in betwe
- GG-206 — OPEN · MEDIUM _(auto)_: `t4_mlb_totals_outcome_store.jsonl` (and its sibling `t4_mlb_outcome_store.jsonl`) are gitignored under a rule
- GG-216 — WATCH ITEM · LOW _(auto)_: Venue registry tracked "CA eligibility" but never account-level geo/IP jurisdiction; a Kalshi-side account cla
- GG-730 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: nflverse pbp_participation has no 2026 file: current-season coverage, pressure and personnel unavailable
- GG-731 — ACCEPTED UNCERTAINTY · LOW _(auto)_: No free table of NFL offensive/defensive coordinators or the actual play caller
- GG-732 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: nflverse injuries and officials carry no publication timestamp
- GG-733 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: nflverse games.parquet lines are closing values in a rolling, overwritten file, not as-of-kickoff snapshots
- GG-734 — ACCEPTED UNCERTAINTY · LOW _(auto)_: No free historical weather FORECAST archive confirmed; stored temp/wind are at-game values
- GG-749 — OPEN · MEDIUM _(auto)_: Measurement-path failures are swallowed or counted but never alarmed
- GG-752 — OPEN · MEDIUM _(auto)_: vps_deploy.sh has no rollback; deploy_status.json alarm and heal_dirty_tree coverage unverified
- GG-754 — OPEN · MEDIUM _(auto)_: demo_fill_forward_report: no_outcome check not epoch-gated; two plain write_text writers
- GG-755 — OPEN · MEDIUM _(auto)_: Fee formula inlined at 9 src sites plus a second fee model (GG-673 grew from 7)
- GG-764 — OPEN · LOW _(auto)_: Read-side holes: assert_ledger_invariants crashes on a corrupt file; validators reset state on decode error
- GG-775 — ACCEPTED UNCERTAINTY · LOW _(auto)_: No free receiver/defender alignment or routes-run denominator (slot vs wide, TE/RB role)
- GG-776 — ACCEPTED UNCERTAINTY · LOW _(auto)_: No free OL block-level win rates or blocker attribution
- GG-777 — ACCEPTED UNCERTAINTY · LOW _(auto)_: No free defender coverage assignment (who covered whom, man vs zone per defender)
- GG-778 — ACCEPTED UNCERTAINTY · LOW _(auto)_: No free DL/EDGE pass-rush snap counts or alignment
- GG-779 — ACCEPTED UNCERTAINTY · LOW _(auto)_: No free tracking-derived separation / speed / route quality
- GG-915 — IN PROGRESS · MEDIUM _(auto)_: SURFACE BUDGET counted import-blind "behind HEAD" hours (false RED on unrelated merges)
- GG-1261 — ACCEPTED UNCERTAINTY · LOW _(auto)_: NFL venue (N13) and weather (N14) have no out-of-sample per-game points term, so their share priced cannot be 
- GG-2013 — OPEN · MEDIUM _(auto)_: RUNTIME_REGISTRY status stays "paused" after a component is installed, so the state page and the surface count
- GG-232 — IN PROGRESS · MEDIUM _(auto)_: ADR-0054(a) staffing gap: three named-not-staffed follow-ons (replay-harness `market_type=`, cell-unaware ledg
- GG-254 — PARTIALLY RESOLVED · HIGH _(auto)_: No moneyline/categorical-outcome settlement logic exists anywhere in `src/`, for any sport; `paper_trader.py::
- GG-257 — OPEN · LOW _(auto)_: `settle_position()`'s boolean win/loss model cannot express Kalshi's $0.50/$0.50 split payout for an NFL money
- GG-289 — OPEN · LOW _(auto)_: Auto-mode classifier's Self-Modification block on `.claude/commands/session-end.md` + `scripts/close_session_c
- GG-298 — OPEN · MEDIUM _(auto)_: `rejected_positions` field name implies risk-engine declines but actually holds post-approval exchange-side or
- GG-299 — OPEN · LOW _(auto)_: ADR-0046's ECE baseline (0.0680, n=261) drifts +22% relative (to 0.0832) when its own exact methodology is re-
- GG-312 — OPEN · HIGH _(auto)_: Register-parity failure class: 36 accepted ADRs accumulated with no `APPROVALS_REGISTER.md` row of their own, 
- GG-327 — OPEN · LOW _(auto)_: EXP-032 clock sanity gate range [2.0, 4.5]h is mis-sized for partial-game families; F3/F5/F5SPREAD/F5TOTAL cou
- GG-328 — WATCH ITEM · LOW _(auto)_: Archive books are exactly complementary (no_ask = 1 - yes_bid); YES/NO cost asymmetry exists only in availabil
- GG-332 — OPEN · MEDIUM _(auto)_: Kalshi fee schedule PDF unreachable (HTTP 429) from every source tried; ADR-0016 divergence cannot be confirme
- GG-333 — OPEN · HIGH _(auto)_: EXP-035 Part 1 correctness gate FAILED (G2, G3, G4, G5, G7): hourly candles do not reproduce the archive's B/H
- GG-340 — OPEN · MEDIUM _(auto)_: Frozen gate pre-registrations can leave a lookback/window unspecified, so a 'none exists' outcome is implement
- GG-341 — OPEN · LOW _(auto)_: exp_output raw stores are gitignored, so experiment quote/candle files are not reproducible from git (hash in 
- GG-415 — WATCH ITEM · LOW _(auto)_: players_2026.json is stale
- GG-418 — OPEN · LOW _(auto)_: VPS HEAD and branch SHAs recorded in handoffs drift between sessions
- GG-421 — OPEN · MEDIUM _(auto)_: vps_job --rate-cap is recorded and cross-checked, not enforced by the runner
- GG-529 — OPEN · MEDIUM _(auto)_: EXP-038 second-look date trigger ('or 2027-01-31, whichever first') is undefined
- GG-1750 — OPEN · MEDIUM _(auto)_: ADR-0072 forward test: "the look is taken once" (10-21 addendum) vs a report that recomputes daily; which day 
- GG-560 — PARTIALLY RESOLVED · MEDIUM _(auto)_: Kalshi DEMO order writes return HTTP 404 not_found for every order (bot and canary alike) as of 2026-10-11; W6
- GG-620 — OPEN · MEDIUM _(auto)_: GG-610's "34% injury coverage" was a URL rename (2025-12-22), not missing data
- GG-624 — WATCH ITEM · LOW _(auto)_: NFL shadow fills' settle-minus-price (+0.39) rests on ~4 correlated games; must not be cited as E2
- GG-670 — OPEN · MEDIUM _(auto)_: No log rotation or disk alarm on the VPS (logs 1.9G, exp_output 2.6G, journal 1.1G; disk 51%)
- GG-675 — OPEN · MEDIUM _(auto)_: demo_fill_policy swallows audit-row write errors and never retries a failed cancel
- GG-676 — OPEN · LOW _(auto)_: deploy/cron.conf mirror drifts from the live crontab (run_mlb_pregame 22:45 live vs 18:45 mirror); crontab is 
- GG-680 — PARTIALLY RESOLVED · MEDIUM _(auto)_: Remaining non-atomic state/cache writers in src/ and scripts/ (W72.2 follow-up audit)
- GG-800 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: No free field holds pre-snap motion DIRECTION or boundary side (F6 granularity gap)
- GG-801 — ACCEPTED UNCERTAINTY · LOW _(auto)_: Coverage shell is known on only 55-61% of scrimmage plays, and motion on none before 2022
- GG-971 — OPEN · MEDIUM _(auto)_: Security posture gaps recorded in ACCESS_CONTROL_MATRIX, unregistered until now
- GG-990 — OPEN · MEDIUM _(auto)_: Installer gate treats any red reason that is not its own as a blocker, and the daily healthcheck line holds th
- GG-1090 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: No Kalshi candle history for NFL spread, total or team-total markets, nor for the 2026 season: the market-anch
- GG-1181 — ACCEPTED UNCERTAINTY · LOW _(auto)_: irls_logistic differs from quant.slope_intercept by 1.8e-5 / 1.3e-4
- GG-1182 — ACCEPTED UNCERTAINTY · LOW _(auto)_: scoring._best_side_e_net chooses the side by gross edge; core net_edge by net edge
- GG-1183 — ACCEPTED UNCERTAINTY · LOW _(auto)_: Forward-test CI is analytic (Z=1.645 one-sided); the core and every other look use a percentile bootstrap
- GG-1192 — OPEN · LOW _(auto)_: Per-event cap `max_single_event_exposure_usd` (500) has a stale depth rationale
- GG-1231 — OPEN · MEDIUM _(auto)_: A failing cache-sync workflow raised no alarm; only the downstream silent-arm check caught it, ~31h later
- GG-1232 — OPEN · MEDIUM _(auto)_: Kalshi list payload has no usable quote time: market.updated_time is static, so shadow rows could not be check
- GG-1241 — PARTIALLY RESOLVED · MEDIUM _(auto)_: The exposure gate has no read-back that every book feeds: MLB_T4 absent from the state file and the settled-fe
- GG-1251 — ACCEPTED UNCERTAINTY · LOW _(auto)_: Candle history is partial and local-only, so price paths between archive snapshots cannot be rebuilt
- GG-1293 — OPEN · MEDIUM _(auto)_: W90.1 Part A undone items
- GG-1470 — OPEN · MEDIUM _(auto)_: The frozen ride evidence (EXP-042 x11, EXP-043 x2) is not yet shown to reproduce on the full archive
- GG-1471 — OPEN · LOW _(auto)_: `nfl_board_v2` JSONs from the GG-1460 defect are not regenerated; 93.4's result is unverified
- GG-1472 — OPEN · LOW _(auto)_: `frozen_settle_fetch*` box tasks write a derived cache file, so they are not strictly read-only
- GG-1521 — OPEN · MEDIUM _(auto)_: EXP-045's pinned schedules parquet is on neither the box nor the local checkout
- GG-1580 — OPEN · LOW _(auto)_: Picks sheet cannot say why: ledger rows hold `feature_row_sha256`, not the features
- GG-1773 — OPEN · MEDIUM _(auto)_: `live.run()` loads history and calibrates before checking for pending events, so every cron fire pays full mem
- GG-1774 — OPEN · MEDIUM _(auto)_: `flock -w 240` cron lines exit silently on lock timeout (v3 confirmed; other lanes not audited)
- GG-1896 — OPEN · LOW _(auto)_: Shadow rows cannot carry size_for: the pregame_shadow safety test forbids c4_risk_engine imports (W113.1)
- GG-1897 — OPEN · MEDIUM _(auto)_: Same-game cap has no joint draws: only same market and side merge until 113.3 (W113.1)
- GG-1933 — OPEN · MEDIUM _(auto)_: NFL layer 3 is 0 on the box: NflProviders snapshots are not on disk there (W114.2)
- GG-1951 — OPEN · MEDIUM _(auto)_: Layer 3 credits a cell from the split file, not from rows that fired a kept split (W116.3)
- GG-1937 — OPEN · MEDIUM _(auto)_: Kalshi's own market history is not usable as a prior until its candles are parsed (W116.1)
- GG-1938 — OPEN · MEDIUM _(auto)_: Settled shadow rows carry no filter column, so router v2 cannot fit the filter level (W116.1)
- GG-1943 — OPEN · MEDIUM _(auto)_: rest_inside is cancelled at 60 s on the arm path but the model's rest_inside evidence is the never-cancelled A
- GG-1958 — OPEN · LOW _(auto)_: Live Terminal "Mac copy" row cannot see the Mac's LAST_RUN.json when the dashboard runs on the box (W121.4)
- GG-1959 — OPEN · MEDIUM _(auto)_: No box task deploys code: a newly merged box task fails until someone pulls over ssh (W121.1)
- GG-2008 — OPEN · LOW _(auto)_: RIDE board demo caps (500 per event, 150 per day) are copies of real-money constants with no derivation of the
- GG-2011 — OPEN · LOW _(auto)_: NBA_PLAYER_POINTS has no leaves in the frozen v1 map; its candidate leaves cannot reach D6 layers 6 and 7
- GG-2014 — OPEN · HIGH _(auto)_: Box has ~39 MB free memory and 20 OOM kills in 24 h, so five approved installs are blocked by the pre-check (W
- GG-2018 — OPEN · MEDIUM _(auto)_: forward_test.py documents Kalshi strike N as "> N"; live NFL tickers mean ">= N" (EXP-045 may be off by one)
- GG-2020 — OPEN · LOW _(auto)_: Fill-cause read cannot see venue queue position, per-fill latency, or full trade tape; book_at_submit missing 
- GG-2022 — OPEN · LOW _(auto)_: D6 layer 5 missing on NBA_SPREAD|T1 and NHL_GAME_TOTAL|T1: their leaves are NO_BET or carry no held-out games 
- GG-2023 — OPEN · LOW _(auto)_: D6 layer 7 missing on five NFL cells (GAME_TOTAL T1/T2, SPREAD T2, TEAM_TOTAL T1/T2): no placed arm orders, wi
- GG-2024 — OPEN · LOW _(auto)_: d6_trace_read still resolves fills with budget-capped per-order GETs (pattern sweep of the W134.3 layer-7 fix)
- GG-2037 — OPEN · MEDIUM _(auto)_: NFL paths that need ESPN fail from 12-04 01:15Z (first game since the block): injury snapshot, in-play pricer,
- GG-2047 — OPEN · LOW _(auto)_: `run_nba_engine_props_shadow` (EXP-047 REB / AST / 3PT) loads no `deploy/demo_fill.env`, so the W141.1 switche
- GG-2048 — OPEN · MEDIUM _(auto)_: `ArchiveSplits` read every `arch_def_overall` leaf as `unknown`: the vendored table's `overall` rows are scrap
- GG-2045 — OPEN · LOW _(auto)_: `nfl_combo_shadow.py` reads its schedule from `exp_output/NFL_EVENTS/raw/schedules`, which does not exist on t
- GG-2049 — OPEN · HIGH _(auto)_: Box disk 74% and growing 0.5 %/day: the install budget gate now refuses every new install (projected 89-93% in
- GG-2051 — OPEN · MEDIUM _(auto)_: The leaf-map reader cannot side POT_OF_GOLD: `LeafMap.decide` returns NO_BET `unknown_arm:POT_OF_GOLD` althoug
- GG-2052 — OPEN · MEDIUM _(auto)_: OPERATOR_DIRECTIVES.md carries none of the operator's directives from 11-24 onward (last reviewed 11-11) (SW-1
- GG-2054 — OPEN · HIGH _(auto)_: The Mac's root checkout sat on branch w120-2-candidate-arms, 1,105 commits behind main: two "vanished" blocks 
- GG-2055 — OPEN · MEDIUM _(auto)_: CI "Enforce skip ceiling" fails every Test Suite run between 09:00 and 15:00 UTC: `test_w128_5_data_offload::t
- GG-2056 — OPEN · LOW _(auto)_: nhl_inplay_shadow.py merges _last_state.json forever ({**prev_all, **new_state}) and never prunes (W146 audit)
- GG-2057 — OPEN · MEDIUM _(auto)_: Every candidate map's logged arm can be a live filter-split override, not the map's own arm (found by the W146
- GG-2058 — OPEN · LOW _(auto)_: Closing-line value cannot be measured for the first earned leaf: every leaf row is its ticker's last shadow ro

## MLB (18)

- GG-004 — OPEN · HIGH: EV Validation Benchmark Was Never the Commercial Question
- GG-060 — IN PROGRESS · MEDIUM: Silent Success Indistinguishability: Zero Bets from "No Edge" Looks Identical to Zero Bets from Pipeline Failu
- GG-064 — LIKELY RESOLVED · UNSPECIFIED: Kalshi DEMO Market `open_time` Lags LIVE for Same Ticker (Discovered During GG-063 Verification, Unconfirmed a
- GG-078 — WATCH ITEM · LOW: T4 MLB's Real ~341-Bet/Day Cadence Means Kill-Switch Fate Is Decided Within ~15 Days Regardless of True Edge S
- GG-121 — WATCH ITEM · UNSPECIFIED: 2026-07-11 T1 MLB `SemanticFloorViolation` (games_fetched=16, matched_players=0) surfaced by GG-049's own hear
- GG-185 — PARTIALLY RESOLVED · CRITICAL _(auto)_: 532 closed T4M-PROJ epoch-12 positions carry a ticker-vs-`game_date` mismatch despite the GG-166 guard, which 
- GG-188 — PARTIALLY RESOLVED · MEDIUM _(auto)_: T-463 (team runs-scored outcome store for archived `KXMLBTOTAL` game-events, Phase 2 unblock) was claimed and 
- GG-203 — PARTIALLY RESOLVED · HIGH _(auto)_: T4M-PROJ has approved zero bets to execution since 2026-08-15T00:06:20Z: every Kalshi order submission has fai
- GG-763 — OPEN · LOW _(auto)_: Data observations for PROOF: NFL ties scored y=0.5, thin T4M-PROJ cross-path coverage, legacy null outcomes
- GG-920 — IN PROGRESS · HIGH _(auto)_: SURFACE BUDGET read a stale t4-mlb as current (running SHA estimated from commit dates) → false GREEN
- GG-255 — LIKELY RESOLVED · HIGH _(auto)_: `measurement_stake.py` defines all nine ADR-0058 T1 game-market cells but has exactly one real importer codeba
- GG-282 — PARTIALLY RESOLVED · MEDIUM _(auto)_: Investigation: do the two new T1 game-market run scripts inherit the live $10 `min_bet_usd` floor instead of t
- GG-410 — OPEN · LOW _(auto)_: NFL/MLB shadow T1, T2 and T3 use identical features
- GG-453 — PARTIALLY RESOLVED · HIGH _(auto)_: EXP-037 MLB postseason shadow arm has no cron: 12 MLB game-market cells never log, queue says armed
- GG-470 — PARTIALLY RESOLVED · HIGH _(auto)_: MLB pregame shadow cannot run on the VPS: games cache absent and unbuildable/unrefreshable (statsapi 406 on ra
- GG-842 — WATCH ITEM · LOW _(auto)_: t4-mlb armed message names only the legacy flag path
- GG-1342 — WATCH ITEM · LOW _(auto)_: Ride cells have no scored look until MLB resumes: forward looks start 2027-04
- GG-2053 — OPEN · LOW _(auto)_: `MLB Games Cache Sync` fails every scheduled run in the offseason (`cache last Final 2026-10-28 is >21d behind

## NBA (17)

- GG-027 — OPEN · LOW: PAM Integration Incomplete Across Bands: T2/T3/T5 Have No Archetype Wiring; Environment Classifier Not Built
- GG-056 — PLAN ACCEPTED · MEDIUM: NBA Main Pool Dormant at 24.9% Drawdown; No Reactivation Plan Before October Resume
- GG-910 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: NBA engine: no point-in-time injury history before 2026-09-08
- GG-911 — ACCEPTED UNCERTAINTY · LOW _(auto)_: NBA engine: officials crew has no assignment timestamp
- GG-912 — ACCEPTED UNCERTAINTY · LOW _(auto)_: NBA engine: coaches are season-level with no tenure dates
- GG-1895 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: NBA granularity index: data limits on lineup, position, tracking and props splits (W111.4)
- GG-253 — PARTIALLY RESOLVED · HIGH _(auto)_: No NFL C1 ingestion module exists; the only generic `team_stats_store.py` is NBA-shaped (`plus_minus`-derived)
- GG-570 — OPEN · LOW _(auto)_: NBA shadow pregame cron lines are pinned credential-free (EXP-038), so SHADOW_FLAT_STAKE cannot reach NBA shad
- GG-621 — OPEN · LOW _(auto)_: VPS lacked 2025-26 NBA player box scores; EXP-039/EXP-040 would have logged nothing
- GG-1031 — ACCEPTED UNCERTAINTY · LOW _(auto)_: NBA play-type frequencies have no definition or event-store labels, so Muse's play-type class is gradeable by 
- GG-1060 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: NBA PAM mass tier: archetypes and modifiers with no free signal at all stay UNSCORED
- GG-1061 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: NBA PAM mass tier: the event store lacks height, age, years, hustle, catch-and-shoot, contested rebounds and d
- GG-1062 — ACCEPTED UNCERTAINTY · LOW _(auto)_: NBA PAM taxonomy v4 clauses that cannot be scored as written
- GG-2010 — OPEN · MEDIUM _(auto)_: NBA / NFL moneyline rows land on leaves the frozen v1 leaf map has never seen (`leaf_not_in_map`), so layer 4 
- GG-2038 — OPEN · LOW _(auto)_: Legacy NBA paper paths and the lineup-window capture hit the ESPN 403 and say nothing (W139.1)
- GG-2040 — OPEN · MEDIUM _(auto)_: The vendored NBA schedule is a snapshot: no refresh path, no amendment feed, scope limited to the regular seas
- GG-2046 — OPEN · HIGH _(auto)_: NBA PAM (H-DEPTH-PAM-7) and archive (H-DEPTH-ARCH-1) splits log only `unknown`: no NBA roster / rotation provi

## NHL (10)

- GG-403 — PARTIALLY RESOLVED · MEDIUM _(auto)_: NHL Kalshi OT/SO settlement treatment and TEAM_ALIASES unverified
- GG-405 — OPEN · LOW _(auto)_: NHL shadow: T1 abstentions uninvestigated, T3 cron-window coverage and 2026 schedule match unverified, travel 
- GG-514 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: NHL judged n=2,500 unreachable this season; NFL first-look date rests on one week of coverage
- GG-1010 — OPEN · HIGH _(auto)_: NHL engine: confirmed pre-game starting goalie not available free
- GG-1013 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: NHL engine: no free injury or availability history
- GG-1250 — PARTIALLY RESOLVED · MEDIUM _(auto)_: NHL, NBA and every parlay/multi-leg Kalshi family are not in the price archive, so none can be calibration-tes
- GG-1302 — ACCEPTED UNCERTAINTY · LOW _(auto)_: NBA and NHL pre-game history is one hourly-candle season-start window (n<=119 signals), too thin to carry a ro
- GG-1930 — OPEN · LOW _(auto)_: Archive vs bot definitional mismatches: NBA turnovers, neutral-site home/road, NHL penaltiesFor (W113.4)
- GG-1940 — OPEN · MEDIUM _(auto)_: NHL rows reach the arm path without a router block (W115.3 / W116.3)
- GG-1936 — OPEN · MEDIUM _(auto)_: No free NBA / NHL closing-line history to give router v2 a long-history prior (W116.1)
