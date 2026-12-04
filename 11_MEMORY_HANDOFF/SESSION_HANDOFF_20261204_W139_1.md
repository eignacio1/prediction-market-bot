# Session Handoff — 2026-12-04T02:05Z

<!-- session-meta
task_id: W139.1
tier: STANDARD
timestamp: 2026-12-04T02:05:00Z
commit: ae2c781
one_line_summary: W139.1: NBA tip times restored from a vendored schedule without touching ESPN's block; ESPN / cdn consumers inventoried on the box; C2 / S / PAM5 cause found (truncated box.json) and fixed; GG-2035..2041.
gg_touched: GG-2033, GG-2035, GG-2036, GG-2037, GG-2038, GG-2039, GG-2040, GG-2041
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B1 / B4
gap_delta: not measured: the five silent NBA arms write rows only after the 02:39Z runs (next read below); no number claimed
pattern_sweep: grepped src/ scripts/ tests/ deploy/ .github/ for site.api.espn.com, sports.core.api.espn.com, cdn.nba.com, stats.nba.com; every runtime caller is in the inventory table. Same defect class (non-atomic write of a file several crons share): box.json, tips.json now atomic; the other writers of shared files were not swept (see Not verified).
surface_delta: 0 (no cron, service or registry entry; one read-only box task, espn_block_inventory_read)
-->

**Strategic Decisions This Session:** None. The operator's 12-03 16:33 PT decision (no routing around ESPN's block, tips from a vendored schedule) was carried out as written.

## Inventory (box read `20261204T013421Z_espn_block_inventory_read`, 01:34Z)
| consumer | host | last good write / state | feeds | stale now |
|---|---|---|---|---|
| props refresh (:39, also :41 combo and 18:17 RFQ) | site.api.espn.com | `box.json` latest game 12-01; `tips.json` was `{}` (0 keys) | EXP-047 / C2 / S / PAM5, combo shadow, combo RFQ | tips: fixed here; box scores: 14 games behind (GG-2036) |
| EXP-047-C2 / S / PAM5 | (via box.json) | C2 last row 12-02 16:39Z; S and PAM5 `.lock` only, 32.9 h | props shadows | silent, cause below (GG-2035) |
| combo shadow | via refresh | last row 12-02 03:41Z | B4 | silent, tips |
| combo RFQ demo | via refresh | last row 12-03 18:29Z | demo execution | wrote once on 12-03 |
| lineup window (*/15) | site.api.espn.com | log fresh, swallows the 403 silently | injury timing capture | tips for its window (GG-2038) |
| player box (10:04) | site.api.espn.com | `players_2027.json` 15.5 h | player-points shadow + settlement | box scores (GG-2036) |
| legacy NBA T4 / T1 paper | site.api.espn.com | `ESPN game ID discovery failed: 403` every run | paper only | GG-2038 |
| NFL injury snapshot (:22/:52) | site.api.espn.com | `REFUSED ... 403` every run | pre-kickoff injury capture | 12-04 01:15Z game lost (GG-2037) |
| NFL in-play pricer | site.api.espn.com | writing every 2 min, `scoreboard_error 403`, `live_games 0` | T4NFL shadow | IDLE rows during a live game (GG-2037) |
| NFL resolution (manual) | site.api.espn.com | n/a | final scores for open NFL paper | GG-2037 |
| MLB family | site.api.espn.com | idle until March | resolution, T4 live | GG-2039 |
| cdn.nba.com | cdn.nba.com | probe only (`data_offload`, `blend_test_read`) | nothing found | none |

Probes 01:34Z, one GET each, no retry: NBA scoreboard 403, NFL scoreboard 403, `cdn.nba.com` boxscore 403, `sports.core.api.espn.com` 200 (not used).

**NFL, plainly:** the game at 01:15Z has no injury snapshot and no in-play feed; nothing recovers it. The in-play pricer is running (the registry says paused, the log says it writes every 2 minutes) and logs IDLE for a live game.

## The schedule source
`data/reference/nba_schedule_2026_27.json`: 1,226 regular-season tips, from the `sportsdataverse-data` GitHub release `espn_nba_schedules/nba_schedule_2027.parquet` (MIT; asset updated 2026-12-02T13:02:45Z; source sha256 in the file), snapshot stamped 2026-12-04T00:49Z. Point in time: base known from the snapshot, a reschedule is an `amendments` row applied only from its `known_at` (tested). `refresh()` fills only the tips ESPN did not supply, lists them in `tips_static.json`, and their rows say `start_time_source = static_schedule_snapshot`. No cron, service or ESPN call. The file's rows are ESPN's schedule republished on GitHub: one confirm line is in the queue (GG-2040). Limits: regular season only, no amendment feed.

## What resumes and when
First run after deploy: 02:39Z (props) and 02:41Z (combo). The 12-04 ET slate tips 12-05 00:00Z and later, inside T1 (12-48 h), so EXP-047 and the challengers can log T1 rows from 02:39Z if Kalshi lists those props; the combo shadow needs a game within 0-3 h of tip, so its first row is about 12-04 21:00Z. NOT yet confirmed: see the read below.

## C2 / S cause
`box.json` truncated: last Traceback `JSONDecodeError: Unterminated string ... char 1806316` in the PAM5 section's re-read. `refresh()` used a plain `write_text`; three crons share the file; the :39 run re-read it once per challenger; C2 raising skipped S and PAM5. EXP-047 main parses first, so it survived. PAM5 also has no silent-arm probe (GG-2041). Fixed in #675: atomic writes, one read per run, isolated challengers.

## Not verified
- That C2 and S raised the same error (only the last Traceback was read; the inventory now counts them).
- Any row written after the fix (first runs 02:39Z); the 5 installs were not touched.
- That the vendored ET dates match Kalshi's event-ticker dates for a late-night tip (the unit test checks ET conversion only, not a live ticker).
- The 6-s-per-date retry cost behind the race timing (estimate).
- Other non-atomic writers of files shared by crons (not swept).
- Whether `nfl_inplay` is meant to be running.

**Resume:** `espn_block_inventory_read` then `silent_arms_read` on the box after 02:45Z; GG-2035 closes when C2 / S / PAM5 rows exist.
