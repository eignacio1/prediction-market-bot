# W141.7 — NBA box scores from API-NBA (API-Sports free plan), 2026-12-04

PILLAR: BREADTH B4 / props inputs (GG-2036). SURFACE DELTA: 0 new crons (the two existing jobs call the new module only when `PM_NBA_BOX_SOURCE=apisports`; default `espn`). Merged PRs #685, #690, #691, #692, #693, #694, #695; box HEAD `248c9df0` = origin/main, deploy_truth check all OK (12-04 16:23Z).

## State in one line
Built, deployed, key installed, equality proof run, 14 missed games fetched into a point-in-time cache. **Switch NOT flipped; stores NOT appended.** The window decides on the proof below.

## Key
Installed on the box `.env` (one `API_SPORTS_KEY` line, mode 600, `.env` is git-ignored; box and tests never print it). Status call: plan **Free**, active, 0/100 at install. Calls used 12-04 (UTC) at last read: **49** (budget file `data/raw/nba_apisports/budget.json`). **The operator pasted the key in chat (12-04), not at the hidden prompt, so it sits in the session transcript; rotating it in the API-Sports dashboard is the clean-up if he wants one** (then replace the `.env` line with `scripts/apisports_key_install.py`).

## Terms
NOT read. api-sports.io and api-football.com 403 every automated reader (fetch tool, plain curl); Chrome extension was not connected. Operator 12-04: terms not wanted. D5 stands on his 12-03 decision and the sign-up acceptance. No clause is cited because none was read; whether storing the box scores is allowed is **unverified**.

## Free-plan limits found by calling it (12-04)
- 100 calls/day (UTC day) and **10 requests/minute** (the client paces 6.5 s apart and waits a minute out on a rateLimit reply).
- `/games?date=` serves only a rolling window: "2026-12-03 to 2026-12-05" on 12-04. `/games?season=` only 2022-2024. **`/games?id=` and `/players/statistics?game=` work for older 2026-27 games.** So a date gap of more than ~2 days cannot be backfilled by date; it can by walking ids (the proof does this).
- The 14 missed games were reachable only because 12-03 UTC was still in the window; they are fetched.

## Equality proof (10 games ESPN already had, 2026-11-30 and 12-01; box 12-04 16:05Z)
Mapping: games by (ET date, home, away) <-> ESPN event id; players by explicit name resolution (exact / any order / hyphens dropped / unique initial+surname / 3 listed aliases), else a new `ap:<id>`; tested.

| field | players compared | mismatches |
|---|---|---|
| minutes | 200 | 0 |
| points | 200 | 0 |
| threes | 200 | 0 |
| rebounds | 200 | 1 (Barlow 8 vs 9) |
| assists | 200 | 3 (Embiid 8 vs 9, Holiday 7 vs 8, one more) |
| team points | 10 games | 0 |

No player on one side only (after the name rules). The script verdict is "NOT EQUAL" because 4 of 1,000 values are off by one; recommendation: accept (a ±1 in a 20-game trailing mean is ~0.05), the window's call. Name spellings differ per API (found and handled: "B. Burries", "Hezonja Mario", "JacksonDavis", "V. Edgecombe", "Jamie Jr. Jaquez", "Ron II Holland", "EJ Harkless"). "M. Raynaud" has no ESPN history: a new `ap:` id.

## Call budget
Per night: 1 listing per UTC date (3) + 1 per finished game (~12) = ~15-20 calls; a 14-game catch-up night ~17. Routine work stops at 60, nothing past 90 (hard), every attempt counted, server remaining-header syncs the count. 10-game proof = ~20 calls.

## Backfill: plan and count
- Cached (not in any store): 14 games, 12-02 ET slate (11: BKN@OKC CHA@BOS DEN@PHI IND@ATL LAL@NOP MEM@DET MIN@LAC NYK@MIL ORL@DAL SAC@PHX TOR@SAS) and 12-03 (3: CLE@CHI UTA@POR WAS@MIA); each with `retrieved_utc` 2026-12-04T15:3xZ. (Block said 13; the box has 14.)
- Dry run on COPIES of the live stores (12-04): `box.json` +14 (311 -> 325), `players_2027.json` +14 and `games_2027.json` +14 synthetic completed records (the ESPN scheduled entries are left as they were), 290 rows, 4 rows would have taken new ids before the 3 aliases were added; re-run adds nothing (idempotent).
- To apply: set `PM_NBA_BOX_SOURCE=apisports` for the next `run_nba_engine_props_shadow.py` and `nba_player_box_backfill.py --seasons 2027` runs (cron lines do not source `.env`; the module reads `API_SPORTS_KEY` from `.env` itself, so the switch needs the cron line or a wrapper to set it: the window's change, not made here). Arm rows logged since 12-02 are never rewritten; they stay frozen-input rows per GG-2036.

## Not verified
Terms (above). The switch end to end on the live crons (only the append on copies and the module on the real API). `tests/test_silent_arms_coverage.py` (Python 3.9 on the Mac has no tomllib; CI runs it, green on every PR). Whether API-NBA stays consistent with ESPN beyond these 10 games and whether stats get corrected later (rebounds/assists differ by 1 in 4 values). How the stale ESPN "scheduled" entries in `games_2027.json` interact with the player-points schedule index beside the synthetic completed records.

## Line for the window
API-Sports american-football, hockey and baseball endpoints (same key, 100/day each) are candidates for GG-2037 (NFL scoreboard) and GG-2039 (MLB). Same limits likely apply (rolling date window, per-minute cap): check with one call each before designing.
