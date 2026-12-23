# Gaps by Arm — GENERATED (do not hand-edit)

Source: `GOVERNANCE_GAP_LOG.md` live entries only (resolved-class gaps live in the archive). Regenerate: `python3 scripts/generate_gap_arm_index.py`. Arm = T-374 manual classification where one exists, else title-keyword **(auto)** — 142 of 152 are auto and unreviewed.

**Counts:** Core=105 (69 OPEN), MLB=18 (4 OPEN), NBA=17 (6 OPEN), NHL=12 (6 OPEN) — 152 live gaps.

## Core (105)

- GG-014 — PARTIALLY RESOLVED · UNSPECIFIED: Kalshi API HTTP 429: ~50% of Order Placements Rate-Limited in Paper Mode
- GG-020 — ACCEPTED UNCERTAINTY · UNSPECIFIED: Kalshi Taker Fee Rate (0.07) Never Verified Against Actual Transaction Receipts
- GG-045 — OPEN · LOW: Maximum Effective Bankroll Constrained by Kalshi Market Depth: Capital Ceiling Unanalyzed
- GG-091 — PARTIAL RESOLVE · MEDIUM: `mypy --strict` Full-Tree Baseline: 365 Pre-Existing Errors in 57 Files, Not Yet Remediated
- GG-127 — IN PROGRESS · UNSPECIFIED: 00_ADMIN/README.md (designated nav hub, ADR-0001) went ~7 weeks with zero updates while the project moved thro
- GG-134 — OPEN · MEDIUM _(auto)_: `mc_empirical_bootstrap.py`'s forward-risk projection has four unmodeled scope gaps not disclosed as limitatio
- GG-136 — IN PROGRESS · UNSPECIFIED _(auto)_: No standing archival cadence exists for `04_EXECUTION/TODO_NEXT.md`'s own `## T-NNN` task sections (same class
- GG-151 — OPEN · LOW _(auto)_: `merge=union` does not guarantee dedup: identical content reaching both merge sides via different commit paths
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
- GG-755 — OPEN · MEDIUM _(auto)_: Fee formula inlined at 9 src sites plus a second fee model (GG-673 grew from 7)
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
- GG-275 — OPEN · MEDIUM _(auto)_: `lib_chain_archive.py` silently discards the prior "Last reviewed" line on every single-entry chain collapse (
- GG-298 — OPEN · MEDIUM _(auto)_: `rejected_positions` field name implies risk-engine declines but actually holds post-approval exchange-side or
- GG-299 — OPEN · LOW _(auto)_: ADR-0046's ECE baseline (0.0680, n=261) drifts +22% relative (to 0.0832) when its own exact methodology is re-
- GG-326 — OPEN · MEDIUM _(auto)_: The price archive has a 6-12h-to-close capture hole and ~20-minute resolution; policy (c) fill evidence and th
- GG-327 — OPEN · LOW _(auto)_: EXP-032 clock sanity gate range [2.0, 4.5]h is mis-sized for partial-game families; F3/F5/F5SPREAD/F5TOTAL cou
- GG-328 — WATCH ITEM · LOW _(auto)_: Archive books are exactly complementary (no_ask = 1 - yes_bid); YES/NO cost asymmetry exists only in availabil
- GG-340 — OPEN · MEDIUM _(auto)_: Frozen gate pre-registrations can leave a lookback/window unspecified, so a 'none exists' outcome is implement
- GG-341 — OPEN · LOW _(auto)_: exp_output raw stores are gitignored, so experiment quote/candle files are not reproducible from git (hash in 
- GG-402 — OPEN · LOW _(auto)_: Shadow runner hardcodes fee_multiplier=1
- GG-404 — OPEN · MEDIUM _(auto)_: Live Kalshi quotes can be very wide; shadow scoring must filter on half_spread
- GG-408 — OPEN · MEDIUM _(auto)_: EXP-027 NFL incumbent has no persisted artifact and is moneyline-only: no head-to-head possible
- GG-409 — OPEN · LOW _(auto)_: EXP-037 brief's five-branch list was not recoverable from session context
- GG-415 — WATCH ITEM · LOW _(auto)_: players_2026.json is stale
- GG-416 — OPEN · MEDIUM _(auto)_: Gate 2 / G7 passed on one family and by a floating-point margin on a 0.005 tick grid
- GG-529 — OPEN · MEDIUM _(auto)_: EXP-038 second-look date trigger ('or 2027-01-31, whichever first') is undefined
- GG-1750 — OPEN · MEDIUM _(auto)_: ADR-0072 forward test: "the look is taken once" (10-21 addendum) vs a report that recomputes daily; which day 
- GG-560 — PARTIALLY RESOLVED · MEDIUM _(auto)_: Kalshi DEMO order writes return HTTP 404 not_found for every order (bot and canary alike) as of 2026-10-11; W6
- GG-620 — OPEN · MEDIUM _(auto)_: GG-610's "34% injury coverage" was a URL rename (2025-12-22), not missing data
- GG-624 — WATCH ITEM · LOW _(auto)_: NFL shadow fills' settle-minus-price (+0.39) rests on ~4 correlated games; must not be cited as E2
- GG-675 — OPEN · MEDIUM _(auto)_: demo_fill_policy swallows audit-row write errors and never retries a failed cancel
- GG-680 — PARTIALLY RESOLVED · MEDIUM _(auto)_: Remaining non-atomic state/cache writers in src/ and scripts/ (W72.2 follow-up audit)
- GG-800 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: No free field holds pre-snap motion DIRECTION or boundary side (F6 granularity gap)
- GG-801 — ACCEPTED UNCERTAINTY · LOW _(auto)_: Coverage shell is known on only 55-61% of scrimmage plays, and motion on none before 2022
- GG-850 — OPEN · LOW _(auto)_: W76.3 pattern-sweep remainder: unclassified write sites in src/ and scripts/ (follow-up to GG-748)
- GG-885 — OPEN · LOW _(auto)_: W77.3 pattern-sweep remainder: archive/diagnostic readers that silently skip unparseable lines (GG-764 follow-
- GG-971 — OPEN · MEDIUM _(auto)_: Security posture gaps recorded in ACCESS_CONTROL_MATRIX, unregistered until now
- GG-990 — OPEN · MEDIUM _(auto)_: Installer gate treats any red reason that is not its own as a blocker, and the daily healthcheck line holds th
- GG-1090 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: No Kalshi candle history for NFL spread, total or team-total markets, nor for the 2026 season: the market-anch
- GG-1180 — OPEN · LOW _(auto)_: Monitor ECE bins by np.linspace edges; every pre-registered ECE bins by int(p*n)
- GG-1181 — ACCEPTED UNCERTAINTY · LOW _(auto)_: irls_logistic differs from quant.slope_intercept by 1.8e-5 / 1.3e-4
- GG-1182 — ACCEPTED UNCERTAINTY · LOW _(auto)_: scoring._best_side_e_net chooses the side by gross edge; core net_edge by net edge
- GG-1183 — ACCEPTED UNCERTAINTY · LOW _(auto)_: Forward-test CI is analytic (Z=1.645 one-sided); the core and every other look use a percentile bootstrap
- GG-1191 — OPEN · MEDIUM _(auto)_: Shadow books have no fill-priced per-game P&L
- GG-1192 — OPEN · LOW _(auto)_: Per-event cap `max_single_event_exposure_usd` (500) has a stale depth rationale
- GG-1231 — OPEN · MEDIUM _(auto)_: A failing cache-sync workflow raised no alarm; only the downstream silent-arm check caught it, ~31h later
- GG-1241 — PARTIALLY RESOLVED · MEDIUM _(auto)_: The exposure gate has no read-back that every book feeds: MLB_T4 absent from the state file and the settled-fe
- GG-1251 — ACCEPTED UNCERTAINTY · LOW _(auto)_: Candle history is partial and local-only, so price paths between archive snapshots cannot be rebuilt
- GG-1280 — OPEN · LOW _(auto)_: KXNBAPTS mid-quote anchor can sit days before tip
- GG-1281 — OPEN · LOW _(auto)_: Joined KXNBAPTS data shows zero DNP rows
- GG-1282 — OPEN · MEDIUM _(auto)_: 2026-27 rookies and new signings have no PAM role
- GG-1284 — OPEN · LOW _(auto)_: Other Kalshi candlestick callers not audited for the window-400 limit
- GG-1291 — OPEN · LOW _(auto)_: The exploratory fence scan does not see Path.open("w") / method-form writes, so bulk-cache writers sit outside
- GG-1395 — OPEN · LOW _(auto)_: W93.3 too few archive snapshots and zero settlements for engine-vs-market scoring
- GG-1480 — OPEN · LOW _(auto)_: Docs-only pushes under `12_EXPLORATORY/` run the full deploy gate (up to 23 min)
- GG-1472 — OPEN · LOW _(auto)_: `frozen_settle_fetch*` box tasks write a derived cache file, so they are not strictly read-only
- GG-1521 — OPEN · MEDIUM _(auto)_: EXP-045's pinned schedules parquet is on neither the box nor the local checkout
- GG-1522 — OPEN · LOW _(auto)_: Box-task output is lost when the bridge ssh link drops
- GG-1720 — OPEN · MEDIUM _(auto)_: `proof_calendar_read` box task drops its ssh session (exit 255) on the long `--emit` run and sits at the 60 KB
- GG-1773 — OPEN · MEDIUM _(auto)_: `live.run()` loads history and calibrates before checking for pending events, so every cron fire pays full mem
- GG-1774 — OPEN · MEDIUM _(auto)_: `flock -w 240` cron lines exit silently on lock timeout (v3 confirmed; other lanes not audited)
- GG-1897 — OPEN · MEDIUM _(auto)_: Same-game cap has no joint draws: only same market and side merge until 113.3 (W113.1)
- GG-1958 — OPEN · LOW _(auto)_: Live Terminal "Mac copy" row cannot see the Mac's LAST_RUN.json when the dashboard runs on the box (W121.4)
- GG-2008 — OPEN · LOW _(auto)_: RIDE board demo caps (500 per event, 150 per day) are copies of real-money constants with no derivation of the
- GG-2024 — OPEN · LOW _(auto)_: d6_trace_read still resolves fills with budget-capped per-order GETs (pattern sweep of the W134.3 layer-7 fix)
- GG-2034 — OPEN · LOW _(auto)_: The whole-file-read detector cannot see a reader whose path is a parameter (W139.3)
- GG-2037 — OPEN · MEDIUM _(auto)_: NFL paths that need ESPN fail from 12-04 01:15Z (first game since the block): injury snapshot, in-play pricer,
- GG-2044 — OPEN · MEDIUM _(auto)_: The NFL matchup book is a one-off snapshot (data through 2026-11-10) with no refresh job: every NFL matchup in
- GG-2049 — OPEN · HIGH _(auto)_: Box disk 74% and growing 0.5 %/day: the install budget gate now refuses every new install (projected 89-93% in
- GG-2052 — OPEN · MEDIUM _(auto)_: OPERATOR_DIRECTIVES.md carries none of the operator's directives from 11-24 onward (last reviewed 11-11) (SW-1
- GG-2054 — RESOLVED · HIGH _(auto)_: The Mac's root checkout sat on branch w120-2-candidate-arms, 1,105 commits behind main: two "vanished" blocks 
- GG-2056 — OPEN · LOW _(auto)_: nhl_inplay_shadow.py merges _last_state.json forever ({**prev_all, **new_state}) and never prunes (W146 audit)
- GG-2058 — OPEN · LOW _(auto)_: Closing-line value cannot be measured for the first earned leaf: every leaf row is its ticker's last shadow ro
- GG-2059 — OPEN · MEDIUM _(auto)_: The NFL in-play silent-arm probe would read OK on `apisports_capture.jsonl` alone: it excludes only `pass_log.
- GG-2067 — OPEN · MEDIUM _(auto)_: H-EXEC-4's forward fill population mixes two order lifetimes: cancels landed 65-120 s+ (11-18..11-28) and ~60 
- GG-2076 — OPEN · LOW _(auto)_: H-POOLED-1's power rests on a row-pooled sd (0.287); the equal-weight per-game sd of the frozen statistic is n
- GG-2077 — OPEN · MEDIUM _(auto)_: The per-sport admissibility cut for a backward table is not settled: the ADR-0072 arm-order epoch (2026-11-06)
- GG-2079 — OPEN · MEDIUM _(auto)_: A NO_BET leaf in the map can still be re-armed by a kept filter split, so "NO_BET" alone does not stop orders 
- GG-2080 — OPEN · MEDIUM _(auto)_: `nfl_inplay_install` appends a changed cron line beside the old one instead of replacing it, so setting an env
- GG-2084 — OPEN · MEDIUM _(auto)_: Two statements of what a Kalshi strike suffix N means: `nfl_engine/forward_test.py` says "YES iff value > N", 
- GG-2083 — OPEN · LOW _(auto)_: `engine_v2.simulate` documents "ties are broken by a coin flip" but leaves about half of tied draws tied, so h
- GG-2161 — OPEN · MEDIUM _(auto)_: the NFL price archiver has no pre-slate pull: a game's newest ladder rung is up to ~25 h old when the board-dr
- GG-2167 — OPEN · LOW _(auto)_: the maker fee lookup returns 0 for a full combo ticker
- GG-2168 — OPEN · MEDIUM _(auto)_: the W169.1 combo sample drops combos that settled `scalar`, so it understates what a seller paid

## MLB (18)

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
- GG-453 — PARTIALLY RESOLVED · HIGH _(auto)_: EXP-037 MLB postseason shadow arm has no cron: 12 MLB game-market cells never log, queue says armed
- GG-470 — PARTIALLY RESOLVED · HIGH _(auto)_: MLB pregame shadow cannot run on the VPS: games cache absent and unbuildable/unrefreshable (statsapi 406 on ra
- GG-842 — WATCH ITEM · LOW _(auto)_: t4-mlb armed message names only the legacy flag path
- GG-1342 — WATCH ITEM · LOW _(auto)_: Ride cells have no scored look until MLB resumes: forward looks start 2027-04
- GG-2053 — OPEN · LOW _(auto)_: `MLB Games Cache Sync` fails every scheduled run in the offseason (`cache last Final 2026-10-28 is >21d behind
- GG-2065 — OPEN · LOW _(auto)_: visual_tree_data parses fill_join_read with its own regex that lists only ALL / NBA / NFL / NHL / MLB, so the 
- GG-2075 — OPEN · MEDIUM _(auto)_: COMMON_RULES_W154 rule 3 and block 154.4 disagree on NBA / NHL rows before 2026-11-12, so the family CLV reade

## NBA (17)

- GG-056 — PLAN ACCEPTED · MEDIUM: NBA Main Pool Dormant at 24.9% Drawdown; No Reactivation Plan Before October Resume
- GG-910 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: NBA engine: no point-in-time injury history before 2026-09-08
- GG-911 — ACCEPTED UNCERTAINTY · LOW _(auto)_: NBA engine: officials crew has no assignment timestamp
- GG-912 — ACCEPTED UNCERTAINTY · LOW _(auto)_: NBA engine: coaches are season-level with no tenure dates
- GG-1895 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: NBA granularity index: data limits on lineup, position, tracking and props splits (W111.4)
- GG-253 — PARTIALLY RESOLVED · HIGH _(auto)_: No NFL C1 ingestion module exists; the only generic `team_stats_store.py` is NBA-shaped (`plus_minus`-derived)
- GG-1031 — ACCEPTED UNCERTAINTY · LOW _(auto)_: NBA play-type frequencies have no definition or event-store labels, so Muse's play-type class is gradeable by 
- GG-1060 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: NBA PAM mass tier: archetypes and modifiers with no free signal at all stay UNSCORED
- GG-1061 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: NBA PAM mass tier: the event store lacks height, age, years, hustle, catch-and-shoot, contested rebounds and d
- GG-1062 — ACCEPTED UNCERTAINTY · LOW _(auto)_: NBA PAM taxonomy v4 clauses that cannot be scored as written
- GG-1063 — OPEN · LOW _(auto)_: Muse's NBA 2026 play-type games-played values appear to predate season end; 2024 values differ from the store
- GG-1394 — OPEN · MEDIUM _(auto)_: W93.3 no NBA candles (89.7) to score the engine against
- GG-2038 — OPEN · LOW _(auto)_: Legacy NBA paper paths and the lineup-window capture hit the ESPN 403 and say nothing (W139.1)
- GG-2070 — OPEN · MEDIUM _(auto)_: Muse's NBA lineups source (parlae.io) is gone: both 12-08 slots MISSED, and no NBA lineup or referee snapshot 
- GG-2081 — OPEN · MEDIUM _(auto)_: Two pot-of-gold writers have no memory or disk bound the window can read: the NBA combo run line carries no RS
- GG-2091 — OPEN · LOW _(auto)_: NBA player points over-link to the team total and teammates' points are too negative; the latent-scale route t
- GG-2166 — RESOLVED · HIGH _(auto)_: NBA draws producer builds 0 games on the box: the raw files it loads are not there

## NHL (12)

- GG-403 — PARTIALLY RESOLVED · MEDIUM _(auto)_: NHL Kalshi OT/SO settlement treatment and TEAM_ALIASES unverified
- GG-405 — OPEN · LOW _(auto)_: NHL shadow: T1 abstentions uninvestigated, T3 cron-window coverage and 2026 schedule match unverified, travel 
- GG-514 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: NHL judged n=2,500 unreachable this season; NFL first-look date rests on one week of coverage
- GG-1013 — ACCEPTED UNCERTAINTY · MEDIUM _(auto)_: NHL engine: no free injury or availability history
- GG-1250 — PARTIALLY RESOLVED · MEDIUM _(auto)_: NHL, NBA and every parlay/multi-leg Kalshi family are not in the price archive, so none can be calibration-tes
- GG-1302 — ACCEPTED UNCERTAINTY · LOW _(auto)_: NBA and NHL pre-game history is one hourly-candle season-start window (n<=119 signals), too thin to carry a ro
- GG-1930 — OPEN · LOW _(auto)_: Archive vs bot definitional mismatches: NBA turnovers, neutral-site home/road, NHL penaltiesFor (W113.4)
- GG-2066 — OPEN · MEDIUM _(auto)_: `nhl_depth.starts_from_tables` raises NameError (`pd` is not imported at module level), so `default_store()` r
- GG-2071 — OPEN · MEDIUM _(auto)_: Muse NHL snapshots never reach the box: `exp_output/NHL_MUSE` is empty since 2026-11-26 (found by W153.5)
- GG-2078 — OPEN · MEDIUM _(auto)_: The NHL precomputed-filters file is stamped with the bytes of three code files, so a deploy of any of them sen
- GG-2155 — OPEN · MEDIUM _(auto)_: NHL board draws carry the wrong sign and shape for home x away goals and for period pairs (found by W161.4's a
- GG-2090 — PARTIALLY RESOLVED · MEDIUM _(auto)_: The NHL board producer has no inputs on the box: no frozen engine fit and no upcoming-game feature row (found 
