# GG burn-down ledger (`/gap-agent`)

Purpose: PLUMBING, scored — OPEN gaps before → after, per tick. Procedure: `.claude/commands/gap-agent.md`.

## Per-tick totals
| Tick | Time (UTC) | OPEN before → after | Closed A / B / C | Triaged | PRs |
|---|---|---|---|---|---|
| 1 | 2026-10-16T00:25Z | log 186 → 185 exact-OPEN (GG-429 resolved); governance-scan count was 164, re-read next tick | 1 / 0 / 0 | 7 | branch session/20261016T000911Z-gap-agent; also retired 23 resolved-class entries to archive (211 retained; parity 212=212, uniqueness OK) |
| 2 | 2026-10-16T01:00Z | log 185 → 185 exact-OPEN (no A/B found among the 25 triaged); scan count not re-read this tick | 0 / 0 / 0 | 25 (15 HIGH bucketed + 10 UNSPECIFIED severities filled) | branch session/20261016T000911Z-gap-agent |
| 3 | 2026-10-16T02:00Z | log 185 → 185 exact-OPEN (no A/B yet; GG-156/158 queued as A-candidates pending read-only ssh) | 0 / 0 / 0 | 24 (10 severities filled + 14 bucketed) | branch session/20261016T000911Z-gap-agent |
| 4 (GA-5 tick 1) | 2026-10-22T02:40Z | grep-exact OPEN 207 → 206 (GG-890 A; 6 other resolved-class entries retired, no OPEN change) | 1 / 0 / 0 | 9 (all 28 HIGH + CRITICAL carry an owner; 4 new HIGH bucketed; 3 box-read candidates tested) | session/20261022T021353Z-gap-agent |

| 7 (GA-7 bulk) | 2026-12-05T08:50Z | grep-exact OPEN 212 -> 205 (7 closed, GG-2053 registered; retired to archive) | 2 / 4 B / 1 D / 0 C | all 205 bucketed (A/B/D need proof; C 15, O 19, L 75, W 96) | session/20261205T082536Z-gap-burner |
| 8 (GA-8, W145 addendum) | 2026-12-05T09:20Z | grep-exact OPEN 205 -> 181 (24 closed: 7 D, 2 A, 14 B incl. 12 to B-187 and GG-266 to SW-10 D1 / DATA_SOURCES espn; 12 ids added to B-187 gg_ids) | 2 / 14 / 0 (+7 D) | buckets 3, 1 (partial), 4 (partial) | session/20261205T082536Z-gap-burner |
| 9 (GA-9, W145 bucket 6) | 2026-12-05T10:00Z | grep-exact OPEN 181 -> 172 | 2 A / 3 accepted / 4 B-or-D | bucket 6 (9 of 106 closable on proof; rest L, W or operator) | session/20261205T082536Z-gap-burner |
| 10 (W147.5 batch 1) | 2026-12-05T21:55Z | grep-exact OPEN 177 -> 170 | 6 A / 0 B / 1 C | 7 closed with evidence (GG-347, 2006, 2012, 1690, 1600, 1520 A; GG-2050 C: NHL in-play probe excludes pass_log) | branch session/20261205T213106Z-w1475-gap-burn |
| 11 (W149.5) | 2026-12-06T22:00Z | grep-exact OPEN 182 -> 173 (#737 batch 1 landed by cherry-pick: 7 closed, 182 -> 175; then GG-256, GG-2055 A: 175 -> 173). Batch 2 of #737 (79 gaps moved to archive without a fix) NOT landed, operator call | 9 A / 0 B / 0 C (GG-2050 C counted in batch 1) | 15 Bucket-1 gaps re-read at HEAD; 13 still true | branch session/20261206T213220Z-w1495-gap-burn |

## Ledger
| GG | Sev | Class | Evidence / reason | Next owner | Tick |
|---|---|---|---|---|---|
| GG-429 | HIGH | A → RESOLVED | Fix is in `Live Terminal.html` (49.2 `1594b36`); box at `0a44b8f5` carries it (lines 334/340/341/383); dashboard active since 00:08Z, NRestarts=0 | — | 1 |
| GG-170 | CRITICAL | L | External MLB gameLog date instability; fix touches live resolver `run_resolve_mlb.py` (pin dated query + cross-check) — not a ≤20-min safe fix | Window block | 1 |
| GG-417 | HIGH | O | Fix is a `session_guard.sh` stale-lock check = hook file (never-list). Recommend operator-approved add | Operator | 1 |
| GG-611 | HIGH | L | EXP-040 forecaster/runner/registry cell/deploy; touches EXP-039 NBA runner | Window block | 1 |
| GG-740 | HIGH | L | Needs registry wired into governance scan + review of 75 auto-classified entries vs live crontab | Window block | 1 |
| GG-741 | HIGH | O | Close condition (two waves in new format + handoff extends log) is a window judgement; W75/W76 appear in format and log has W19/W20. Recommend window closes it | Window | 1 |
| GG-038 | HIGH | W | Kill-switch latency (ADR-0060) verification overlaps W76.1 kill-switch drill (GG-745) | W76.1 | 2 |
| GG-046 | HIGH | O | T4 independent validation track; already marked Blocked-On-Operator | Operator | 2 |
| GG-172 | HIGH | O | Band-activation boxes for MARKET_EXPANSION_ACTION_PLAN = strategy/plan decision | Operator/window | 2 |
| GG-189 | HIGH | L | 46 stuck-open T4M-PROJ positions need live-ledger row corrections (never-list) | Window block | 2 |
| GG-190 | HIGH | L | Root-cause investigation of game_date corruption onset; no new evidence | Window block | 2 |
| GG-204 | HIGH | O | Needs superseding ADR for ADR-0028 G6 closure condition (ADRs immutable) | Operator | 2 |
| GG-295 | HIGH | O | Provenance review of undocumented live-ledger backfill (42 NFL rows) | Operator | 2 |
| GG-296 | HIGH | W | Persisting rejections touches paper_trader/ledger writers (W76.3 ownership) | W76.3 | 2 |
| GG-301 | HIGH | L | Re-run t571 Variant B once fill confirmation expands; blocked on GG-300 | Window block | 2 |
| GG-312 | HIGH | L | Backfill ~36 APPROVALS_REGISTER rows: needs per-ADR research, risk of misattributing approvals | Window block | 2 |
| GG-316 | HIGH | L | Add run_id/host/trigger to NFL T1 rows and audit events (ledger writer change) | Window block | 2 |
| GG-320 | HIGH | O | T4M-PROJ band placement (ADR-0068 C5) | Operator | 2 |
| GG-333 | HIGH | O | Run pre-registered D3 on fresh family (pre-registration) | Operator | 2 |
| GG-441 | HIGH | W | Kill switch input/persistence overlaps W76.1 drill | W76.1 | 2 |
| GG-745 | HIGH | W | Kill switch single-switch work = W76.1 (drill on running processes) | W76.1 | 2 |
| GG-004 | HIGH (was UNSPECIFIED) | L | G6 sample-adequacy blocker; accrues with data, re-run run_power_calc.py | Window | 2 |
| GG-027 | LOW (was UNSPECIFIED) | L | Entry impact says LOW now; NBA dark | NBA preseason | 2 |
| GG-037 | HIGH (was UNSPECIFIED) | L | Anti-predictive edge (alpha half unexplained); fold into NBA preseason | NBA preseason | 2 |
| GG-039 | MEDIUM (was UNSPECIFIED) | L | Entry impact says MEDIUM (design gap) | NBA preseason | 2 |
| GG-040 | LOW (was UNSPECIFIED) | L | Entry impact: LOW now (HIGH pre-Phase 8) | NBA preseason | 2 |
| GG-041 | LOW (was UNSPECIFIED) | L | Entry impact says LOW; data not recoverable | NBA season capture | 2 |
| GG-066 | MEDIUM (was UNSPECIFIED) | O | Blocks event-driven T4 sub-bands; needs a C1 feed decision | Operator | 2 |
| GG-078 | LOW (was UNSPECIFIED) | L | Moot while kelly_fraction is 0.0 (ADR-0048); reopens on reactivation | At reactivation | 2 |
| GG-094 | HIGH (was UNSPECIFIED) | L | MLB has no qualitative layer: the DEPTH pillar gap | Window block | 2 |
| GG-105 | HIGH (was UNSPECIFIED) | L | Significant anti-predictive tercile in the only ACTIVE band; retest on clean_n=1898 | Window block | 2 |
| GG-133 | LOW (was UNSPECIFIED) | C-later | CHANGELOG stale ~6wk; doc-only, window-owned nav | Window | 3 |
| GG-134 | MEDIUM (was UNSPECIFIED) | L | MC report limitations section | Window block | 3 |
| GG-137 | LOW (was UNSPECIFIED) | L | Depends on GG-105 retest | GG-105 | 3 |
| GG-140 | MEDIUM (was UNSPECIFIED) | L | Depends on GG-105 retest | GG-105 | 3 |
| GG-150 | LOW (was UNSPECIFIED) | O | Blocking control for cross-book conflicts is an operator decision | Operator | 3 |
| GG-151 | LOW (was UNSPECIFIED) | C-later | Post-merge duplicate-row check; touches hooks/claims, needs care | Later tick | 3 |
| GG-156 | HIGH (was UNSPECIFIED) | A-candidate | Needs read-only ssh check of PRICE_ARCHIVE continuity before close | Next tick | 3 |
| GG-157 | HIGH (was UNSPECIFIED) | L | paper_trader fill/depth validation; EXECUTION pillar | Window block | 3 |
| GG-158 | MEDIUM (was UNSPECIFIED) | A-candidate | Needs read-only check of off-VPS archive copy recency | Next tick | 3 |
| GG-160 | MEDIUM (was UNSPECIFIED) | L | Citation resolver build | Window block | 3 |
| GG-098/154/161/164/192/196/224 | - | L | Same-file or multi-session work (161 shares run_resolve_mlb.py with GG-170; 224 has no service-side ADR-0061 enforcement) | Waves | 3 |
| GG-153/168/174/202/206/216 | - | O | Need operator/window call (206: sibling outcome store is laptop-only and git-ignored) | Operator | 3 |
| GG-209 | - | W | Wave-owned | Wave | 3 |
| GG-890 | HIGH | A → RESOLVED | Box read-only 2026-10-21/22: `nba_autoflip.log` 8 + 4 promotions = 12/12 NBA game cells; `nba_pregame_shadow_t1.log` run 20261022T001104Z wrote all four NBA game families; box HEAD ff415aca | — | 4 |
| GG-302 | HIGH | L | NFL T1 42-row actor provenance (ledger forensics, live-ledger adjacent); pairs with GG-295/316 | Window block | 4 |
| GG-1010 | HIGH | L | NHL pre-game starting goalie: forward-only timestamped capture of NHL lines/probable-starter pages; a new cron = new running component (never-list for this agent) | Window (NHL depth lane) | 4 |
| GG-1030 | HIGH | W | NBA CDN 403 from box = 84.1 owned (`nba_lineup_window_capture.py`, injury-report route) | W84.1 | 4 |
| GG-038 | HIGH | O | ADR-0060 ACCEPTED as target architecture only, "not authorized to build now"; W76.1 drill (GG-745) shows 29.5 s worst-case halt, inside NFR-03 60 s but not the ≤5 s T4 target. Stays OPEN; operator owns the build trigger | Operator | 4 |
| GG-441 | HIGH | L | monitor.py l.34-35 still realized-loss-only, in-memory (W59.1 note, code unchanged); needs kill-switch input + persistence change in C4/C7 | Window block | 4 |
| GG-346 | MEDIUM | tested, NOT moot | schedule_validator_mlb.log still logs HTTP 406 as of 2026-10-21 08:30Z (128 occurrences); fix = request headers in the validator, class C candidate next tick | Next tick (C) | 4 |
| GG-348 | LOW | tested, NOT moot | t4-mlb.timer still inactive, last fired 2026-07-04; t4-mlb.service active. Still true | Later (C: doc/unit cleanup) | 4 |
| GG-262/676 | LOW/MED | tested, NOT moot | live crontab `run_mlb_pregame` 22:15 vs repo mirror 18:45; drift persists. Season end does not change it | Window (cron mirror) | 4 |

## Operator lines
- GG-417: approve adding a stale `.git/index.lock` check (age>10min, no live git) to `.claude/hooks/session_guard.sh` — hook edits are outside this agent's remit.
- GG-741: recommend the strategic window verify the format condition and resolve.
- GG-046, GG-172, GG-204, GG-295, GG-320, GG-333, GG-066, GG-150, GG-153, GG-168, GG-174, GG-202, GG-206, GG-216: each needs an operator/window call (see ledger rows).
- Intake note: handoffs mention tensions registered without GG ids (W76 NFL/NBA tension registers); the window may assign ids if wanted.

## Operator lines (tick 4 add)
- GG-038: ADR-0060 build trigger is yours; the drill shows 29.5 s worst-case halt, so NFR-03 holds today. Recommend leaving OPEN until T4M-PROJ is reactivated.

## Large (for waves)
- GG-170 — pin `run_resolve_mlb.py` gameLog query to dated split + cross-check totals; ~1 session; PROOF integrity.
- GG-611 — wire EXP-040 shadow logging (forecaster, runner, registry cell, injury fetch, deploy); ~1 session; BREADTH/DEPTH.
- GG-740 — registry into governance scan + review 75 entries; ~1 session; PLUMBING.
- GG-189/190 (live-ledger fixes, game_date root cause), GG-301, GG-312 (register backfill), GG-316 (NFL run provenance), GG-094/105 (MLB depth/anti-predictive): each ~1 session.
- GG-302, GG-441, GG-1010 — see ledger rows (tick 4); each ~1 session.

## Tick 5 (manual burn-through, 2026-10-22)
- GG-765 RESOLVED: register rows for ADR-0070..0075 + APR-0034..0036 added, APR-0007/0016 evidence repointed; `check_register_parity.py` CLEAN (93 docs).
- GG-346 stays OPEN: ISO-date fix + regression test landed in repo (box read-only test: ISO 200, MM/DD/YYYY 406); closes after deploy and a clean box run.
- OPEN 206 -> 205.

## Sweep tally
| Sweep | OPEN before -> after | Ids closed / re-filed |
|---|---|---|
| GS-3 (2026-10-22) | 210 -> 199 | Closed: GG-233, GG-258, GG-292, GG-420, GG-195, GG-260, GG-350 (shared-folder protocol). Re-filed WATCH ITEM: GG-285, GG-328, GG-624, GG-078 |
| W89.6 batch 1 (2026-10-26) | 213 -> 210 | Closed with evidence: GG-229, GG-426, GG-352; closed on PR #341 merge: GG-430, GG-691 |
| W89.6 batch 2 (2026-10-26, operator-decision) | 210 -> 205 | Closed: GG-309, GG-306 (CLAUDE.md edits). Re-filed WATCH ITEM: GG-415, GG-842, GG-216. Notes only, still OPEN: GG-289 (LOW), GG-342 (prune list awaits OK), GG-570 (0 NBA shadow_order rows), GG-153, GG-204 (ADR-0057 s4 is the operator choice). Pending PR #347: GG-452 |

## Sweep lists
- GS-3 class P (closed with evidence): GG-233, GG-258, GG-292, GG-420.
- GS-3 class O (WATCH ITEM): GG-285, GG-328, GG-624, GG-078.
- GS-3 skipped: GG-234/243/256/353/422 (C, claim_session/check_id_collision code), GG-342 (31 unmerged remote branches, none provably on main), GG-195/260/349/350/417 (shared-tree drift, retirement not authorized), GG-409/418/312/763/299/327/041/266/045/410/423/330/331/691 (C, L or operator), E-class engine gaps untouched.
- GS-3 follow-up: GG-349/GG-417 (index.lock, session_guard.sh check) remain OPEN, class C, not drift.
- W89.6 class C worked: GG-229, GG-426 (already fixed), GG-352 (doc line), GG-430, GG-691 (PR #341). Skipped: GG-842 (live runner message), GG-309 (CLAUDE.md edit needs operator), GG-452 (needs VPS pip freeze), GG-415 (cron/box change). E-class engine gaps untouched.

## Tick GA-6.1 (2026-11-18)
OPEN 272 -> 270. Closed A: GG-230 (check script reads 73 chars, was 5159). Closed B: GG-1452 (duplicate of GG-1462).
Triaged, not closed: GG-1939/1940/1935/1942/1952 are W118-wave-owned (class W; fixes in flight, box trace pending). GG-1480 NOT moot (DOCS_ONLY_ROOTS still omits 12_EXPLORATORY/; vps_deploy.sh is a running component, so class L/window). GG-133 NOT moot (CHANGELOG last entry 2026-05-30). GG-1032 NOT moot (local python 3.9.6, no tomllib).
Large add: GG-1480 (one-line roots edit in vps_deploy.sh plus a box read-back; window).

## Tick GA-6.2 (2026-11-18)
OPEN 270 -> 268. Closed A: GG-1440 (start_grace_h=0.5, 152f076 ancestor of box HEAD 53c83e86), GG-757 (invariants moved into tests/test_nfl_engine_v0.py). GG-759 left: the BOT_ENV comment cannot be checked without reading the box .env (blocked by permissions); next tick can read it via a box task.

## Tick GA-6.3 (2026-11-18)
OPEN 268 -> 266. Closed A: GG-892 (PR #275 ancestor of box HEAD 53c83e86), GG-891 (12/12 NBA game cells flipped, GG-890 box read). Still true, not closed: GG-1774 (2 flock -w 240 lines in deploy/cron.conf, no log on timeout; cron.conf is a running component, window), GG-1001, GG-1231, GG-406 (needs box read).


## GA-6 bulk pass (2026-11-18, OPEN 266 at start)

Mechanical pass: files exist, PRs merged, SHAs ancestors of origin/main. Class counts: C 160 · O 72 · W 21 · L 9 · A 1 (GG-452 closed). The C rows have NO closure proof yet: the pass only shows what each names. Classes are rule-based (id range, wave) and are not read-verified except GG-452.

| id | sev | first date | class | evidence |
|---|---|---|---|---|
| GG-004 | H | 26-06-01 | C | no mechanical closure signal; needs manual read |
| GG-007 | L | 26-06-02 | C | no mechanical closure signal; needs manual read |
| GG-027 | L | 26-05-28 | C | no mechanical closure signal; needs manual read |
| GG-037 | H | 26-06-16 | C | no mechanical closure signal; needs manual read |
| GG-038 | H | 26-07-15 | C | no mechanical closure signal; needs manual read |
| GG-039 | M | 26-07-15 | C | no mechanical closure signal; needs manual read |
| GG-040 | L | 26-07-15 | C | no mechanical closure signal; needs manual read |
| GG-041 | L | 26-06-02 | C | no mechanical closure signal; needs manual read |
| GG-045 | L | 26-06-26 | C | no mechanical closure signal; needs manual read |
| GG-046 | H | 26-06-26 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-066 | M | 26-07-02 | C | no mechanical closure signal; needs manual read |
| GG-094 | H | 26-07-06 | C | no mechanical closure signal; needs manual read |
| GG-098 | M | 26-07-06 | C | no mechanical closure signal; needs manual read |
| GG-105 | H | 26-07-10 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-133 | L | 26-05-30 | C | no mechanical closure signal; needs manual read |
| GG-134 | M | 26-07-22 | C | no mechanical closure signal; needs manual read |
| GG-137 | L | 26-07-22 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-140 | M | 26-07-16 | C | no mechanical closure signal; needs manual read |
| GG-150 | L | 26-07-31 | C | no mechanical closure signal; needs manual read |
| GG-151 | L | 26-07-15 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-153 | M | 26-07-15 | C | no mechanical closure signal; needs manual read |
| GG-154 | M | 26-07-29 | C | no mechanical closure signal; needs manual read |
| GG-156 | H | 26-07-30 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-157 | H | 26-07-31 | C | no mechanical closure signal; needs manual read |
| GG-158 | M | 26-08-01 | C | no mechanical closure signal; needs manual read |
| GG-160 | M | 26-07-30 | C | no mechanical closure signal; needs manual read |
| GG-161 | M | 26-08-04 | C | no mechanical closure signal; needs manual read |
| GG-162 | L | 26-07-07 | C | no mechanical closure signal; needs manual read |
| GG-164 | M | 26-07-02 | C | no mechanical closure signal; needs manual read |
| GG-165 | L | 26-08-05 | C | no mechanical closure signal; needs manual read |
| GG-167 | L | 26-08-07 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-168 | M | 26-08-07 | C | no mechanical closure signal; needs manual read |
| GG-170 | C | 26-08-03 | C | no mechanical closure signal; needs manual read |
| GG-172 | H | 26-06-04 | C | no mechanical closure signal; needs manual read |
| GG-174 | M | 26-08-13 | C | no mechanical closure signal; needs manual read |
| GG-177 | L | 26-08-14 | C | no mechanical closure signal; needs manual read |
| GG-183 | L | 26-08-15 | C | no mechanical closure signal; needs manual read |
| GG-187 | L | 26-07-05 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-189 | H | 26-07-02 | C | no mechanical closure signal; needs manual read |
| GG-192 | M | 26-05-29 | C | no mechanical closure signal; needs manual read |
| GG-196 | M | 26-08-04 | C | no mechanical closure signal; needs manual read |
| GG-190 | H | 26-08-02 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-202 | M | 26-08-21 | C | no mechanical closure signal; needs manual read |
| GG-206 | M | 26-08-17 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-209 | M | 26-08-26 | C | no mechanical closure signal; needs manual read |
| GG-224 | M | 26-08-28 | C | no mechanical closure signal; needs manual read |
| GG-234 | L | 26-09-01 | C | no mechanical closure signal; needs manual read |
| GG-487 | L | 26-10-07 | C | no mechanical closure signal; needs manual read |
| GG-730 | M | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-731 | L | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-732 | M | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-733 | M | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-734 | L | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-740 | H | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-741 | H | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-747 | M | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-748 | M | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-749 | M | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-750 | M | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-752 | M | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-754 | M | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-755 | M | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-756 | M | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-758 | L | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-759 | L | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-760 | L | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-761 | L | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-762 | L | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-763 | L | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-764 | L | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-766 | L | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-775 | L | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-776 | L | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-777 | L | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-778 | L | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-779 | L | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-910 | M | 26-09-08 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-911 | L | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-912 | L | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-913 | M | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-914 | M | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1000 | L | 26-10-21 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1001 | L | 26-10-22 | C | no mechanical closure signal; needs manual read |
| GG-1260 | M | 26-10-27 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1261 | L | 26-10-27 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1895 | M | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-243 | L | 26-07-07 | C | no mechanical closure signal; needs manual read |
| GG-256 | L | 26-07-07 | C | no mechanical closure signal; needs manual read |
| GG-257 | L | 26-09-07 | C | no mechanical closure signal; needs manual read |
| GG-261 | M | 26-09-05 | C | no mechanical closure signal; needs manual read |
| GG-262 | L | 26-09-09 | C | no mechanical closure signal; needs manual read |
| GG-266 | L | 26-09-09 | C | no mechanical closure signal; needs manual read |
| GG-275 | M | 26-09-11 | C | no mechanical closure signal; needs manual read |
| GG-279 | M | 26-09-11 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-289 | L | 26-09-18 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-295 | H | 26-09-17 | C | no mechanical closure signal; needs manual read |
| GG-296 | H | 26-08-13 | C | no mechanical closure signal; needs manual read |
| GG-298 | M | 26-07-02 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-299 | L | 26-07-16 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-301 | H | 26-07-31 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-304 | M | 26-09-24 | C | no mechanical closure signal; needs manual read |
| GG-307 | L | 26-09-24 | C | no mechanical closure signal; needs manual read |
| GG-312 | H | 26-07-17 | C | no mechanical closure signal; needs manual read |
| GG-316 | H | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-317 | M | 26-09-29 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-320 | H | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-323 | M | 26-07-02 | C | no mechanical closure signal; needs manual read |
| GG-326 | M | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-327 | L | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-330 | L | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-331 | L | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-332 | M | 26-10-02 | C | no mechanical closure signal; needs manual read |
| GG-333 | H | 26-10-02 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-340 | M | 26-10-02 | C | no mechanical closure signal; needs manual read |
| GG-341 | L | 26-10-02 | C | no mechanical closure signal; needs manual read |
| GG-342 | L | 26-10-02 | C | no mechanical closure signal; needs manual read |
| GG-344 | M | 26-10-02 | C | no mechanical closure signal; needs manual read |
| GG-345 | M | 26-09-27 | C | no mechanical closure signal; needs manual read |
| GG-346 | M | 26-07-03 | C | no mechanical closure signal; needs manual read |
| GG-347 | M | 26-10-03 | C | no mechanical closure signal; needs manual read |
| GG-348 | L | 26-07-04 | C | no mechanical closure signal; needs manual read |
| GG-349 | M | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-353 | M | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-354 | L | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-355 | M | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-356 | L | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-402 | L | 26-10-02 | C | no mechanical closure signal; needs manual read |
| GG-404 | M | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-406 | M | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-408 | M | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-409 | L | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-410 | L | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-416 | M | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-417 | H | 26-10-03 | C | no mechanical closure signal; needs manual read |
| GG-418 | L | 26-10-08 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-421 | M | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-422 | M | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-423 | L | 26-10-05 | C | no mechanical closure signal; needs manual read |
| GG-425 | L | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-452 | L | 26-05-22 | A | requirements-base.txt aligned to pyproject (sklearn 1.8.0, scipy 1.12.0) 2026-10-26; line 8 cites GG-452 |
| GG-538 | M | 26-10-09 | C | no mechanical closure signal; needs manual read |
| GG-529 | M | 26-10-08 | C | no mechanical closure signal; needs manual read |
| GG-1750 | M | 26-11-02 | C | no mechanical closure signal; needs manual read |
| GG-536 | M | 26-10-09 | C | no mechanical closure signal; needs manual read |
| GG-562 | L | 26-09-29 | C | no mechanical closure signal; needs manual read |
| GG-564 | M | 26-10-10 | C | no mechanical closure signal; needs manual read |
| GG-570 | L | 26-10-11 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-587 | M | ? | C | no mechanical closure signal; needs manual read |
| GG-596 | M | 26-10-13 | C | no mechanical closure signal; needs manual read |
| GG-610 | M | 26-10-12 | C | no mechanical closure signal; needs manual read |
| GG-611 | H | ? | C | no mechanical closure signal; needs manual read |
| GG-588 | L | 26-10-12 | C | no mechanical closure signal; needs manual read |
| GG-630 | M | 26-07-28 | C | no mechanical closure signal; needs manual read |
| GG-620 | M | 26-10-13 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-621 | L | 26-10-13 | C | no mechanical closure signal; needs manual read |
| GG-670 | M | ? | C | no mechanical closure signal; needs manual read |
| GG-671 | M | ? | C | no mechanical closure signal; needs manual read |
| GG-673 | M | ? | C | no mechanical closure signal; needs manual read |
| GG-674 | M | 26-10-20 | C | no mechanical closure signal; needs manual read |
| GG-675 | M | ? | C | no mechanical closure signal; needs manual read |
| GG-676 | L | ? | C | no mechanical closure signal; needs manual read |
| GG-677 | L | ? | C | no mechanical closure signal; needs manual read |
| GG-690 | M | 26-10-14 | C | no mechanical closure signal; needs manual read |
| GG-800 | M | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-801 | L | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-850 | L | 26-10-16 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-885 | L | 26-10-16 | C | no mechanical closure signal; needs manual read |
| GG-970 | M | 26-07-23 | C | no mechanical closure signal; needs manual read |
| GG-971 | M | 26-10-20 | C | no mechanical closure signal; needs manual read |
| GG-985 | M | 26-10-20 | C | no mechanical closure signal; needs manual read |
| GG-990 | M | 26-10-21 | C | no mechanical closure signal; needs manual read |
| GG-1010 | H | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1011 | L | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1012 | M | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1013 | M | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1014 | M | 26-10-14 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1030 | H | 26-10-21 | C | no mechanical closure signal; needs manual read |
| GG-1031 | L | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1032 | L | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1060 | M | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1061 | M | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1062 | L | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1063 | L | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1064 | L | 26-10-18 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1090 | M | ? | C | no mechanical closure signal; needs manual read |
| GG-1180 | L | ? | C | no mechanical closure signal; needs manual read |
| GG-1181 | L | ? | C | no mechanical closure signal; needs manual read |
| GG-1182 | L | ? | C | no mechanical closure signal; needs manual read |
| GG-1183 | L | ? | C | no mechanical closure signal; needs manual read |
| GG-1190 | M | ? | C | no mechanical closure signal; needs manual read |
| GG-1191 | M | ? | C | no mechanical closure signal; needs manual read |
| GG-1192 | L | ? | C | no mechanical closure signal; needs manual read |
| GG-1230 | H | 26-10-04 | C | no mechanical closure signal; needs manual read |
| GG-1231 | M | 26-10-25 | C | no mechanical closure signal; needs manual read |
| GG-1232 | M | 26-10-20 | C | no mechanical closure signal; needs manual read |
| GG-1251 | L | 26-10-27 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1252 | M | 26-10-27 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1254 | M | 26-08-01 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1280 | L | 26-10-27 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1281 | L | 26-10-27 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1282 | M | 26-10-27 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1283 | L | 26-10-20 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1284 | L | 26-10-27 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1291 | L | 26-10-27 | C | no mechanical closure signal; needs manual read |
| GG-1331 | L | 26-10-27 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1332 | M | 26-10-27 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1333 | L | 26-10-27 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1334 | M | 26-10-27 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1300 | M | 26-10-27 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1301 | L | 26-10-27 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1302 | L | 26-10-27 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1292 | M | 26-10-27 | C | no mechanical closure signal; needs manual read |
| GG-1293 | M | 26-10-27 | C | no mechanical closure signal; needs manual read |
| GG-1340 | M | 26-08-01 | C | no mechanical closure signal; needs manual read |
| GG-1341 | M | 26-10-28 | C | no mechanical closure signal; needs manual read |
| GG-1441 | L | 26-10-06 | C | no mechanical closure signal; needs manual read |
| GG-1460 | L | 26-10-29 | C | no mechanical closure signal; needs manual read |
| GG-1450 | M | 26-10-29 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-1451 | M | ? | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1461 | L | 26-10-29 | C | no mechanical closure signal; needs manual read |
| GG-1462 | L | 26-10-16 | C | no mechanical closure signal; needs manual read |
| GG-1420 | M | 26-10-28 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1390 | M | 26-10-28 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1393 | M | 26-10-28 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1394 | M | 26-10-28 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1395 | L | 26-10-28 | O | registered data/factor gap (doctrine: paid-only or absent factor stays a registered gap) |
| GG-1430 | L | 26-10-29 | C | no mechanical closure signal; needs manual read |
| GG-1431 | L | 26-10-29 | C | no mechanical closure signal; needs manual read |
| GG-1480 | L | 26-10-30 | L | needs box task / runtime change (never-list or >1 session) |
| GG-1481 | M | 26-10-12 | C | names merged PR/commit; fix present, closure evidence (box read or test) still needed |
| GG-1470 | M | 26-10-30 | L | needs box task / runtime change (never-list or >1 session) |
| GG-1471 | L | 26-10-30 | L | needs box task / runtime change (never-list or >1 session) |
| GG-1472 | L | 26-10-30 | L | needs box task / runtime change (never-list or >1 session) |
| GG-1520 | M | 26-10-30 | L | needs box task / runtime change (never-list or >1 session) |
| GG-1521 | M | 26-10-30 | C | no mechanical closure signal; needs manual read |
| GG-1522 | L | 26-10-30 | L | needs box task / runtime change (never-list or >1 session) |
| GG-1580 | L | 26-11-03 | C | no mechanical closure signal; needs manual read |
| GG-1581 | H | 26-11-03 | L | needs box task / runtime change (never-list or >1 session) |
| GG-1582 | L | 26-07-10 | C | no mechanical closure signal; needs manual read |
| GG-1600 | L | ? | L | needs box task / runtime change (never-list or >1 session) |
| GG-1690 | L | 26-11-04 | C | no mechanical closure signal; needs manual read |
| GG-1720 | M | 26-11-05 | L | needs box task / runtime change (never-list or >1 session) |
| GG-1773 | M | 26-11-05 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1774 | M | 26-11-05 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1896 | L | 26-11-12 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1897 | M | 26-11-12 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1898 | M | 26-11-12 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1930 | L | 26-11-12 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1931 | M | 26-11-12 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1932 | L | 26-11-12 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1933 | M | 26-11-13 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1935 | M | 26-11-13 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1939 | H | 26-11-17 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1940 | M | 26-11-17 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1951 | M | 26-11-17 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1952 | L | 26-11-17 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1953 | M | 26-11-17 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1936 | M | 26-11-17 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1937 | M | 26-11-17 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1938 | M | 26-11-17 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1942 | H | 26-11-17 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1943 | M | 26-11-17 | W | W113-W117 wave-owned (COMMON_RULES_W118) |
| GG-1944 | M | 26-11-17 | W | W113-W117 wave-owned (COMMON_RULES_W118) |

### GA-6 tick 5 (2026-11-18)
Closed GG-1462 (A). Checked, left open: GG-1581 (flock now on 6 box T3 lines, but OOM kills continued 2026-11-15, 9 in the kernel journal since 11-10, so the cause is not fully fixed), GG-1460 and GG-1461 (`_fence.py`/scan unchanged).

### GA-6 tick 6 (2026-11-18): read-all-C pass
Read all 151 C gaps individually. Closed GG-587, GG-596 (fix commits on box HEAD). Left open after check: GG-611 (box NBA player-points rows carry no EXP-040 sha c47cbac7 in the last 400KB), GG-348 (t4-mlb.timer still inactive on box; retire-or-rearm is a decision), GG-1230 (fix on box; no post-fix successful run visible in off-season). OPEN 264 -> 262.

## GA-7 bulk bucket (2026-12-05, after closing 7: OPEN 213 -> 206 incl. new GG-2053)
Method: script extracted every OPEN entry's paths / GG ids and checked existence at origin/main; then every entry was read (compact form) and classed by hand. A/B/D need a proof, so they are few. L/W are by entry text, not box probes; W (96) is a loose over-approximation (it lumps exploratory W89-W98 items with the running waves' D6/router work), so the window should re-route it. Counts: {'O': 19, 'L': 75, 'C': 15, 'W': 96}.

Closed this tick:
| GG | Sev | Class | Evidence |
|---|---|---|---|
| GG-1230 | HIGH | A | seed fix at workflow l.57 + test; cache chained 10-04 -> 10-28; last success 11-17 |
| GG-165 | LOW | A | 0 OPEN entries UNSPECIFIED |
| GG-243, GG-234 | LOW | B | folded into GG-256 |
| GG-673 | MED | B | dup of GG-755 |
| GG-2032 | LOW | B | dup of GG-2008 |
| GG-610 | MED | D | premise gone, GG-620 |

| GG | Sev | Age | Class | One-line evidence |
|---|---|---|---|---|
| GG-0004 | HIGH | 187d | O | G6 sample adequacy |
| GG-0027 | LOW | 191d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0045 | LOW | 162d | O | live-depth sizing gate |
| GG-0133 | LOW | 189d | C | add CHANGELOG entries since 2026-08-23 |
| GG-0134 | MEDIUM | 136d | C | add limitations section to MC report |
| GG-0137 | LOW | 136d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0151 | LOW | 143d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0158 | MEDIUM | 126d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0160 | MEDIUM | 128d | C | citation resolver (small script) |
| GG-0162 | LOW | 151d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0164 | MEDIUM | 156d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0166 | CRITICAL | 125d | L | MLB ledger outcome re-derivation for 93 positions = live-ledger rewrite (never-list); 170 mitigation `_verify_official_date` is built, season over, closes with 166 |
| GG-0167 | LOW | 120d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0170 | CRITICAL | 124d | L | MLB ledger outcome re-derivation for 93 positions = live-ledger rewrite (never-list); 170 mitigation `_verify_official_date` is built, season over, closes with 166 |
| GG-0177 | LOW | 113d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0183 | LOW | 112d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0187 | LOW | 153d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0192 | MEDIUM | 190d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0196 | MEDIUM | 123d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0190 | HIGH | 125d | L | MLB ledger outcome re-derivation for 93 positions = live-ledger rewrite (never-list); 170 mitigation `_verify_official_date` is built, season over, closes with 166 |
| GG-0206 | MEDIUM | 110d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0224 | MEDIUM | 99d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0487 | LOW | 59d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0748 | MEDIUM | d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0749 | MEDIUM | d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0750 | MEDIUM | d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0752 | MEDIUM | d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0754 | MEDIUM | d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0755 | MEDIUM | d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0756 | MEDIUM | d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0758 | LOW | d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0759 | LOW | d | C | fix 3 stale comments |
| GG-0760 | LOW | 52d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0761 | LOW | d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0762 | LOW | d | C | require tz-aware as_of in mlb_game_pregame_features |
| GG-0763 | LOW | d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0764 | LOW | d | C | try/except around assert_ledger_invariants load_json |
| GG-0766 | LOW | 52d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0913 | MEDIUM | d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-0914 | MEDIUM | 52d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1000 | LOW | 45d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1001 | LOW | 44d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1260 | MEDIUM | 39d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2013 | MEDIUM | 15d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-0256 | LOW | 151d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0257 | LOW | 89d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0261 | MEDIUM | 91d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0262 | LOW | 87d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0266 | LOW | 87d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0275 | MEDIUM | 85d | C | keep prior Last reviewed line on single-entry collapse |
| GG-0279 | MEDIUM | 85d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0289 | LOW | 78d | O | classifier barrier |
| GG-0298 | MEDIUM | 156d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0299 | LOW | 142d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0312 | HIGH | 141d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0326 | MEDIUM | 58d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0327 | LOW | 58d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0331 | LOW | 58d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0332 | MEDIUM | 64d | O | operator downloads fee PDF |
| GG-0333 | HIGH | 64d | O | pre-registered D3 |
| GG-0340 | MEDIUM | 64d | O | pre-registration template |
| GG-0341 | LOW | 64d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0342 | LOW | 64d | O | operator OK on prune list A |
| GG-0346 | MEDIUM | 155d | C | switch schedule validator date shape |
| GG-0347 | MEDIUM | 63d | O | operator attribution 'probably' - not closable on probably |
| GG-0348 | LOW | 154d | O | retire or reinstall t4-mlb.timer |
| GG-0353 | MEDIUM | 58d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0355 | MEDIUM | 58d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0356 | LOW | 58d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0402 | LOW | 64d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0404 | MEDIUM | 58d | O | needs pre-registration |
| GG-0405 | LOW | 63d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0408 | MEDIUM | 58d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0409 | LOW | 58d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0410 | LOW | 58d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0416 | MEDIUM | 58d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0418 | LOW | 58d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0421 | MEDIUM | 58d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0529 | MEDIUM | 58d | O | pre-registration edit |
| GG-1750 | MEDIUM | 33d | O | look definition (pre-registration) |
| GG-0564 | MEDIUM | 56d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0570 | LOW | 55d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0588 | LOW | 54d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0620 | MEDIUM | 348d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0621 | LOW | 53d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0670 | MEDIUM | d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0671 | MEDIUM | d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0674 | MEDIUM | 46d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0675 | MEDIUM | d | C | log failed demo_fill_policy audit write; retry cancel |
| GG-0676 | LOW | d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0677 | LOW | d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0690 | MEDIUM | 52d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0850 | LOW | 50d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0885 | LOW | 50d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0970 | MEDIUM | 135d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-0971 | MEDIUM | 46d | O | security posture (OQ-009) |
| GG-0985 | MEDIUM | 46d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-0990 | MEDIUM | 45d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-1010 | HIGH | d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1011 | LOW | d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1012 | MEDIUM | d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1014 | MEDIUM | 52d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1030 | HIGH | 45d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1032 | LOW | d | C | tomllib guard / python3.11 note |
| GG-1063 | LOW | d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1064 | LOW | 48d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1180 | LOW | d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1181 | LOW | d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1182 | LOW | d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1183 | LOW | d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1191 | MEDIUM | d | O | ADR-0076 qualification |
| GG-1192 | LOW | d | O | ADR-0076 cap blank |
| GG-1231 | MEDIUM | 41d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-1232 | MEDIUM | 46d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-1252 | MEDIUM | 39d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1254 | MEDIUM | 126d | O | pre-registration |
| GG-1280 | LOW | 39d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1281 | LOW | 39d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1282 | MEDIUM | 39d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1283 | LOW | 46d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1284 | LOW | 39d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1291 | LOW | 39d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-1331 | LOW | 39d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1332 | MEDIUM | 39d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1333 | LOW | 39d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1334 | MEDIUM | 39d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1300 | MEDIUM | 39d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1301 | LOW | 39d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1292 | MEDIUM | 39d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1293 | MEDIUM | 39d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1340 | MEDIUM | 126d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1341 | MEDIUM | 38d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1451 | MEDIUM | d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1420 | MEDIUM | 38d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1390 | MEDIUM | 38d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1393 | MEDIUM | 38d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1394 | MEDIUM | 38d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1395 | LOW | 38d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1430 | LOW | 37d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1431 | LOW | 37d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1480 | LOW | 36d | C | add 12_EXPLORATORY/ to DOCS_ONLY_ROOTS in scripts/ops/vps_deploy.sh (PR) |
| GG-1481 | MEDIUM | 54d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-1470 | MEDIUM | 36d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1471 | LOW | 36d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1472 | LOW | 36d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1520 | MEDIUM | 36d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1521 | MEDIUM | 36d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1522 | LOW | 36d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1580 | LOW | 32d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1600 | LOW | d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1690 | LOW | 31d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1720 | MEDIUM | 30d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1773 | MEDIUM | 30d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1774 | MEDIUM | 30d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1896 | LOW | 23d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1897 | MEDIUM | 23d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1930 | LOW | 23d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1931 | MEDIUM | 23d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1932 | LOW | 23d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1933 | MEDIUM | 22d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1940 | MEDIUM | 18d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1951 | MEDIUM | 18d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1952 | LOW | 18d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1936 | MEDIUM | 18d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1937 | MEDIUM | 18d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1938 | MEDIUM | 18d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1943 | MEDIUM | 18d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1957 | MEDIUM | 61d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1958 | LOW | 15d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-1959 | MEDIUM | 15d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2003 | MEDIUM | 14d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2004 | MEDIUM | 14d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2005 | LOW | 14d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2006 | MEDIUM | 11d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2008 | LOW | 18d | O | demo caps derivation (needs pre-reg'd value) |
| GG-2010 | MEDIUM | 10d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2011 | LOW | 10d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2012 | LOW | 10d | C | add read-only props_c2_read box task (PR) |
| GG-2014 | HIGH | 9d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2016 | LOW | 7d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2018 | MEDIUM | 6d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2019 | LOW | 6d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2020 | LOW | 6d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2022 | LOW | 5d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2023 | LOW | 5d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2024 | LOW | 5d | C | swap d6_trace_read to join_fills_for |
| GG-2026 | LOW | 5d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2027 | watch | 3d | O | venue concentration, operator (strategic) |
| GG-2029 | LOW | 2d | C | sort set/dict iteration in evidence weekly |
| GG-2030 | MEDIUM | 2d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2034 | LOW | 1d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |
| GG-2037 | MEDIUM | 1d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2038 | LOW | 1d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2039 | MEDIUM | 1d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2040 | MEDIUM | 3d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2046 | HIGH | 1d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2047 | LOW | 1d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2048 | MEDIUM | 38d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2044 | MEDIUM | 25d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2045 | LOW | 1d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2049 | HIGH | 1d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2050 | MEDIUM | 1d | W | owned by the running waves (router / D6 / NBA-NHL-NFL depth / box ops) or an exploratory frozen-evidence item |
| GG-2051 | MEDIUM | 1d | C | add POT_OF_GOLD branch + test in LeafMap.decide |
| GG-2052 | MEDIUM | 24d | O | window pass on OPERATOR_DIRECTIVES |
| GG-2053 | LOW | 38d | L | real, unfixed, needs more than a 20-minute safe change (entry text read 2026-12-05) |

## Operator lines (GA-8, 2026-12-05) — never decided; one recommendation each
- GG-312 (HIGH): backfill the ~36 missing APPROVALS_REGISTER rows. Rec: window pass at next wave close; rows cite the ADR's own accept date, no new approvals invented.
- GG-333 (HIGH): EXP-035 candle numbers VOID. Rec: leave the verdict standing; pre-register D3 on a fresh family only if candle history is wanted again.
- GG-340: pre-registration template lacks a lookback / no-data rule. Rec: add one line to the template (it changes pre-reg form, so your OK).
- GG-1470, GG-1520, GG-1600: frozen ride evidence not reproduced on the full archive; repro exceeds the 900 s box limit. Rec: chunked, resumable repro over several box tasks; no change to frozen artifacts.
- GG-1472: frozen_settle_fetch writes a gitignored cache. Rec: relabel "read-only except cache" in the task text.
- GG-1521: EXP-045 pinned schedules parquet is on neither box nor Mac. Rec: re-pull from nflverse (free) and pin its sha in the pre-reg addendum.
- GG-1773: live.run() loads history before checking pending events (frozen runner). Rec: leave frozen; fix in the successor runner.
- GG-1937: Kalshi candles unparsed as a prior. Rec: parse after the 12-08 Look 2; wave-owned.
- GG-1943: rest_inside cancelled at 60 s on arm path vs never-cancelled control. Rec: keep ON; log arm orders at rest_inside before any table names it.
- GG-2010, GG-2022: leaf-map v1 is frozen and lacks live leaves. Rec: forward-map candidate (Wave 145 quant/leaf_map_forward.py), no edit to frozen v1.
- GG-756: NFL engine interface not sport-agnostic. Rec: do it when NHL/NBA engines are consolidated (D4), not before.
- GG-327: EXP-032 clock gate mis-sized for partial-game families. Rec: new pre-registration for those families, frozen gate untouched.
- GG-850: unclassified write sites. Rec: sweep after GG-748 lands under B-187.
- GG-289: classifier blocks session-end.md edits. Rec: stay blocked; run close-out steps by hand.
- GG-1192: 500 per-event cap has stale depth rationale. Rec: leave blank per ADR-0076 s4 until G6 re-derivation.
- GG-347: operator attribution is "probably" (home connection). Rec: say yes, once, and it closes.

- Stray sweep 2026-12-05 (W145 addendum): remote branches 13 -> 12, worktrees 308 -> 151, local branches 701 -> 491; kept-with-unique-work table in `03_DECISIONS/STRAY_KEPT_2026-12-05.md`. GG-2054 root-checkout part stays OPEN (Earl).

- Stray sweep 2026-12-05 (after Wave 146): remote branches 9 -> 6 (3 deleted, all in origin/main or PR merged), worktrees 158 -> 110 (48 removed, clean and HEAD in origin/main), local branches 512 -> 425 (87 `-d`, none forced). Kept: 3 never-touch remote classes + `w120-2-candidate-arms` (4 unique commits, Mac root, GG-2054), 109 worktrees (dirty, unique work, or patch-equal under another SHA), local unmerged branches; full table in `11_MEMORY_HANDOFF/SWEEP_W146_KEPT.md`. Own worktree left for last.

| W150.2 (2026-12-06) | OPEN 173 -> 165 | A: GG-913, 1011, 1451, 2005, 2003, 2004, 1393; B: GG-761 -> GG-674 | evidence in SESSION_HANDOFF_20261206T2300Z_W150_2.md |
