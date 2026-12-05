# Consolidated gap backlog, 2026-12-05 (W147.5)

Operator go-ahead 2026-12-05 ("Proceed with executing recommendations"): real, unfixed, unstaffed gaps with no owner today are grouped here so the gap log can be read. **Nothing here is fixed or accepted as fine.** Each entry keeps its id and its original text in `GOVERNANCE_GAP_LOG_ARCHIVE.md`. The strategic window promotes a group to backlog tickets when it staffs it; reopen any gap by restoring it from the archive. Not moved: anything touching a pre-registration, frozen artifact, Kelly, G6, execution safety (GG-752, 749, 764, 754, 675), kill switch / invariants (GG-183, 187), irreplaceable-data backups (GG-158, 206), or a running wave's files.

## G-TOOLING — Governance tooling, hygiene and doc debt (35)

- GG-151: merge=union` does not guarantee dedup: identical content reaching both merge sides via different commit paths can be dup
- GG-160: Four `file:line` citations across three Phase 0/1 docs had drifted from source with nothing catching it; no mechanism ex
- GG-162: GG-NNN numbers picked mid-session have no atomic reservation, unlike T-/ADR- ranges claimed at session start; two concur
- GG-177: session_end_prep.sh`'s Step 0 SESSION_CLAIMS.md lookup matches on the worktree branch's timestamp, but `claim_session.sh
- GG-256: scripts/claim_session.sh`'s rebase-retry did not prevent a duplicate T-number claim; two concurrent sessions both claime
- GG-275: lib_chain_archive.py` silently discards the prior "Last reviewed" line on every single-entry chain collapse (regression 
- GG-279: A code fix landing (and even fully migrating on-disk state) in a long-running service's source is not activated in that 
- GG-167: deploy.yml`'s dirty-tree guard only inspects tracked files; an untracked-file collision on the VPS silently blocked `git
- GG-133: CHANGELOG.md has not been updated since 2026-05-30 despite ~2 months of major changes, violating its own staleness trigg
- GG-353: Claim rows with open-ended or TBD ID ranges give no collision protection and block later claims
- GG-355: Nothing checks that a closing session produced Q1-Q7 evidence
- GG-356: Transient GitHub push failure ('unable to write file ...pack') with no retry guidance
- GG-342: Remote branch hygiene: a stale pre-rebase branch, 33 unmerged remote branches, ~8 of them content-landed under other SHA
- GG-331: PRICE_ARCHIVE exists only in the shared main tree (gitignored); isolated worktrees cannot reproduce archive-based result
- GG-970: Foundation-doc staleness review (GG-074 monthly cadence) lapsed; doc registry + alarm now exist, most LIVING docs still 
- GG-1001: A newly registered cron is RED against the surface budget until its first write, so its own installer refuses to install
- GG-1032: Python 3.9 on the operator's Mac cannot collect tests/test_seat_interface.py and scripts/render_seat.py (tomllib); /usr/
- GG-766: Golden-SHA test `test_default_output_unchanged` fails off the pinned pandas; suite is not env-proof
- GG-760: Type debt: mypy 162 errors on c4/c5/pregame_shadow, including unsound unions in kalshi_client and paper_trader
- GG-759: Stale comments that now state the wrong thing
- GG-677: Hygiene/CI findings: /hygiene command stale, ruff F-class and swallow sites, unpinned deps, root-run services, legacy NB
- GG-1180: Monitor ECE bins by np.linspace edges; every pre-registered ECE bins by int(p*n)
- GG-850: W76.3 pattern-sweep remainder: unclassified write sites in src/ and scripts/ (follow-up to GG-748)
- GG-885: W77.3 pattern-sweep remainder: archive/diagnostic readers that silently skip unparseable lines (GG-764 follow-up)
- GG-1291: The exploratory fence scan does not see Path.open("w") / method-form writes, so bulk-cache writers sit outside the fence
- GG-2034: The whole-file-read detector cannot see a reader whose path is a parameter (W139.3)
- GG-2029: evidence weekly `state.json` is not deterministic: float sums depend on PYTHONHASHSEED
- GG-1480: Docs-only pushes under `12_EXPLORATORY/` run the full deploy gate (up to 23 min)
- GG-1522: Box-task output is lost when the bridge ssh link drops
- GG-1720: proof_calendar_read` box task drops its ssh session (exit 255) on the long `--emit` run and sits at the 60 KB cap
- GG-761: Layering inversions and sport literals outside C4/C6 (GG-674 unchanged)
- GG-674: Sport defaults and registry dependence: venue layer defaults to NBA, C7 drift baselines NBA/MLB only, NBA registry cells
- GG-1191: Shadow books have no fill-priced per-game P&L
- GG-402: Shadow runner hardcodes fee_multiplier=1
- GG-409: EXP-037 brief's five-branch list was not recoverable from session context

## G-DEPTH — Engine depth factors not yet built or piped (PAM, travel, officials, goalie/lineup, state tables) (18)

- GG-913: NBA engine: no travel / venue geometry (coordinates, time zones, miles)
- GG-914: NBA engine: PAM and structured qualitative factors not piped into the NBA engine
- GG-1011: NHL engine: travel and venue geometry factor not built
- GG-1012: NHL engine: officials, head coaches and scratches are free but not in the store
- GG-1014: NHL engine: PAM-derived and structured qualitative factors not piped into the engine
- GG-1451: NBA availability, lineups->total and officials factors not built (EXP-044b stays v2_core)
- GG-1282: 2026-27 rookies and new signings have no PAM role
- GG-2003: NBA player props (EXP-047) have no role-state input: `mu` ignores who is out tonight
- GG-2004: No player-level shrinkage in the NBA props path: four games carry full weight
- GG-2005: PAM has no point-in-time player-state table; four of the five attribute classes are state, not classification
- GG-2016: NBA matchup class has no point-in-time shot-zone data; engine v4 uses box-score proxies and assumes orthogonality to v3 
- GG-2019: NFL PIT archetypes use a hit-or-sack pressure proxy; true pressure, coverage faced, snap share and formation / motion ar
- GG-2026: NHL PIT archetypes are fit on one season (2025-26) and lack rush / cycle, zone starts, PP / PK time and xG: registered g
- GG-1000: PFR advanced passing is not capturable by a plain GET (Cloudflare 403); the source card says CAPTURABLE
- GG-1063: Muse's NBA 2026 play-type games-played values appear to predate season end; 2024 values differ from the store
- GG-756: NFL engine interface is not sport-agnostic and the code does not match INTERFACE.md
- GG-137: A1's holdout-Brier-optimal K=400 shrinkage candidate gives only ~7% weight to actual player data; may trade calibration 
- GG-2044: The NFL matchup book is a one-off snapshot (data through 2026-11-10) with no refresh job: every NFL matchup input after 

## G-DATA — Evidence gaps that only close by forward accrual or a new capture route (26)

- GG-1260: NBA game-level Kalshi price history is not stored: the W88.3 pull of 1,228 games was kept only as aggregates, so no NBA 
- GG-1280: KXNBAPTS mid-quote anchor can sit days before tip
- GG-1283: Two preseason KXNBAPTS events not joined
- GG-1281: Joined KXNBAPTS data shows zero DNP rows
- GG-1284: Other Kalshi candlestick callers not audited for the window-400 limit
- GG-1331: News timing is not a measured routing condition
- GG-1332: No measured momentum transition table exists
- GG-1333: FADE not replayed against shadow ledgers
- GG-1393: W93.3 no 2026-27 NBA schedule/team_box in the event store
- GG-1394: W93.3 no NBA candles (89.7) to score the engine against
- GG-1395: W93.3 too few archive snapshots and zero settlements for engine-vs-market scoring
- GG-1420: NBA availability cannot be tested against a price: no 2026-27 event data and no pre-tip price history
- GG-1064: NBA player-points shadow rows cannot settle the PRF-1 cross: no outcome field and no 2026-27 games in the store
- GG-985: KXNBAPTS price history cannot be joined to absence announcement times (lineup cross part 5)
- GG-588: KXNBATEAMTOTAL has never listed and the archive cannot date last season's KXNBAPTS listing, so 3 NBA_TEAM_TOTAL cells (a
- GG-1254: The W89.2 survivors have no out-of-sample window
- GG-1292: The ride hold-out scan is underpowered: 52-121 games per family, 1 of 1,850 discovery cells testable
- GG-1300: No archive of observed news-report timestamps; the W90.3 news/no-news split is a calendar proxy
- GG-404: Live Kalshi quotes can be very wide; shadow scoring must filter on half_spread
- GG-408: EXP-027 NFL incumbent has no persisted artifact and is moneyline-only: no head-to-head possible
- GG-416: Gate 2 / G7 passed on one family and by a floating-point margin on a 0.005 tick grid
- GG-1341: Kalshi public market-data rate limit (~4 req/s global, 429s) makes every-strike candle fetch infeasible in one block
- GG-1252: NFL tickers carry the date only, so a D0 first snapshot may be in-play
- GG-1390: NBA referee crew assignment has no timestamp in the archive and no verified free live-capture route, so the officials fa
- GG-261: T-528's capture-fidelity "zero coverage gaps" verdict tested kickoff-instant coverage only, not pregame-window coverage;
- GG-326: The price archive has a 6-12h-to-close capture hole and ~20-minute resolution; policy (c) fill evidence and the 6-12h co

