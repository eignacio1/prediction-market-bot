# Session Handoff — 2026-12-04T05:55Z

<!-- session-meta
task_id: W140.2
tier: STANDARD
timestamp: 2026-12-04T05:55:00Z
commit: 6acb050
one_line_summary: W140.2: NBA box-score drift measured (13 games missed, 266 of 308 rotation players stale by 1 game); no permitted box-score source exists, registered and stopped; schedule refresh path built; PAM5 silent-arm probe live.
gg_touched: GG-2035, GG-2036, GG-2040, GG-2041
adr_touched: none
plan_deliverable_moved: yes
vision_pillar: BREADTH
gap_measure: B4 / input integrity
gap_delta: PAM5 now probed (silent-arm probes on the props cron 4 -> 5); C2 / S / PAM5 rows confirmed written 05:52Z. No box-score staleness change (none possible).
pattern_sweep: grepped src/ scripts/ tests/ for the props arm list (silent_arms, state_of_the_bot, tests); all three updated.
surface_delta: +1 read-only box task (nba_box_staleness_read); no cron, service or registry entry.
-->

**Strategic Decisions This Session:** None.

## Games missed (box read 12-04 05:52Z, `nba_box_staleness_read`)
13 games tipped more than 3 h ago since 12-02 (11 on 12-02, 2 on 12-03). All 13 are missing from both `box.json` (311 games, latest 12-01) and `players_2027.json` (311 games, last fetch 12-02 10:04Z). Every one of 26 teams is 1 game behind. Of 308 players averaging 15+ minutes over their last 5 box games, 266 are stale by 1 game (window shift 1/20, about 5%) and 42 are current. All four cells (points, rebounds, assists, threes) read the same box, so each has the same 266 of 308. The count grows by each slate: 12-04 and later tip after this read.

## Box-score source: none permitted today, stopped as directed (GG-2036)
- sportsdataverse `player_box_2027.parquet`: ESPN's box scores republished on GitHub. Repo MIT covers packaging, not ESPN's data; it conflicts with the operator's 12-03 "no routing around the block" unless he says otherwise. Also latest game date 2026-12-01 (asset updated 12-02 13:01Z), so it would not fill the gap.
- stats.nba.com / cdn.nba.com: 403 from the box; no terms grant. Paid feeds: $0 rule.
- No equality proof, no backfill, no source switch: nothing to prove against. No arm row rewritten. Rows logged since 12-02 carry frozen inputs.
- **Needs the operator:** is ESPN data republished on GitHub acceptable for box scores (as accepted for the schedule)? Even if yes, that file is 2 days behind.

## Schedule refresh (GG-2040)
`nba_static_schedule.refresh_amendments`, called from `refresh()` in the existing :39 / :41 / 18:17 jobs. Same GitHub release file, one conditional download per 6 h, writes added / retimed / removed games to `data/raw/nba_props/schedule_amendments.json` with `known_at` = retrieval time; applied only from then. Repo file never rewritten; past games untouched; a truncated upstream (<90% of games) records no removals. 9 new tests. Playoff and play-in rows are accepted only if upstream carries them (it holds regular season only today).

## PAM5 probe (GG-2041)
Added to `silent_arms`, `WRITER_COVERAGE`, `state_of_the_bot`. Deployed read: PAM5 OK, 7 games, rows written. C2 and S also OK, so GG-2035 is RESOLVED.

## Not verified
- A live schedule amendment on the box (upstream has not changed since 12-02 13:02Z); the first `schedule_refresh:` log line in `logs/nba_engine_props_shadow.log` was not read.
- The 1/20 window shift is an estimate, not a refit; the effect of staleness on any price was not measured.
- Which logged rows used which stale mean (all rows from 12-02 on are treated as frozen-input).
- Playoff / play-in / Cup rows in upstream when they appear.
- Local venv could not run `test_run_paper_trade`, `test_run_backtest`, `test_t3_integration` (no `nba_api`); CI ran the full suite green on PR #679.

**Resume:** read `logs/nba_engine_props_shadow.log` for `schedule_refresh:`; ask the operator the box-score source question; re-run `nba_box_staleness_read` after each slate until a decision.
