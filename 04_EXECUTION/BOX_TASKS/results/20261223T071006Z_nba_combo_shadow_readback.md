# Box task `nba_combo_shadow_readback` — 20261223T071006Z_nba_combo_shadow_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T071006Z_nba_combo_shadow_readback.toml`
- note: SW-12 overnight read
- ran: 2026-12-23T07:10:32Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nba_combo_shadow_install.py readback`

```
[mem-wait] waited 0s; MemAvailable=520MB floor=250MB max_wait=40s
CRONTAB BLOCK (2 lines):
# BEGIN W127.3 NBA COMBO SHADOW LINE
41 * * * * ( flock -n 9 || exit 0; cd /opt/prediction-market-bot && BOT_ENV=paper PM_COMBO_SHADOW=on PYTHONPATH=/opt/prediction-market-bot/src:/opt/prediction-market-bot 
17 18 * * * ( flock -n 8 || exit 0; cd /opt/prediction-market-bot && export $(grep -v '^#' .env | xargs) && BOT_ENV=paper PM_COMBO_RFQ_DEMO=on PYTHONPATH=/opt/prediction-
# END W127.3 NBA COMBO SHADOW LINE
  NBA_SAME_GAME_COMBO.jsonl  140302680 bytes  mtime 2026-12-23T02:49Z

LOG TAIL (logs/nba_combo_shadow.log), error lines in last 500: 0
refresh: espn_ok=False espn_calls=1 tips_espn=0 tips_static=20 box_games=436 (box scores STALE: ESPN blocked, no permitted source)
{"event": "COMBO_SHADOW_RUN", "rows": 0, "games": 0, "ts": "2026-12-23T05:41:22.870291+00:00", "peak_rss_mb": {"pages": 113.1, "rows": 113.1}}
{"event": "BIG_LOCK_TIMEOUT", "runner": "nba_combo_shadow", "waited_s": 540.2, "mem_available_mb": 384, "note": "ran without the lock; the row is not dropped"}
schedule_refresh: {'checked': False, 'reason': 'interval', 'amendments': 12}
refresh: espn_ok=False espn_calls=1 tips_espn=0 tips_static=20 box_games=437 (box scores STALE: ESPN blocked, no permitted source)
{"event": "COMBO_SHADOW_RUN", "rows": 0, "games": 0, "ts": "2026-12-23T06:50:54.269421+00:00", "peak_rss_mb": {"pages": 111.3, "rows": 111.3}}

RFQ LEDGERS (exp_output/COMBO_RFQ_DEMO):
  COMBO_RFQ_DEMO.jsonl  323958 bytes  mtime 2026-12-22T18:23Z
RFQ LOG TAIL (logs/combo_rfq_demo.log):
{"event": "COMBO_RFQ_DEMO_RUN", "day": "2026-12-21", "candidates": 992, "sampled": 12, "nightly_budget": 12, "created": 12, "quoted": 12, "no_quote": 0, "accepted": 6, "executed": 6, "not_listed_on_demo": 0, "none_reason": null, "skips": {"one_sided_negative": 5, "cap": 1}, "stages": {"fetched": 80000, "same_game": 4747, "rows": 4746, "engine_p": 2328, "resolved": 4012, "mc_se_ok": 4059, "flagged": 1283, "unpriced": 2418, "window_min": [30.0, 1800.0], "games_seen": 11, "tips_loaded": 28, "tips_keys": [["2026-12-21", ["BKN", "POR"]], ["2026-12-21", ["CHA", "PHI"]], ["2026-12-21", ["CLE", "NYK"]], ["2026-12-21", ["DEN", "LAC"]], ["2026-12-21", ["IND", "LAL"]], ["2026-12-21", ["CHI", "MIA"]]], "tips_file_bytes": 1204, "games_no_tip": ["26DEC25SASNYK"], "tips_sample": {"26DEC21CHIMIA": "2026-12-22T00:30:00+00:00", "26DEC21DENLAC": "2026-12-22T03:30:00+00:00", "26DEC21INDLAL": "2026-12-22T03:00:00+00:00", "26DEC21MEMNOP": "2026-12-22T01:00:00+00:00", "26DEC21MILSAS": "2026-12-22T01:00:00+00:00", "26DEC21NYKCLE": "2026-12-22T00:00:00+00:00", "26DEC21PHICHA": "2026-12-22T00:00:00+00:00", "26DEC21PHXMIN": "2026-12-22T01:00:00+00:00"}, "min_to_tip": [342.5, 342.5, 342.5, 342.5, 342.5]}}
schedule_refresh: {'checked': False, 'reason': 'interval', 'amendments': 12}
refresh: espn_ok=False espn_calls=1 tips_espn=0 tips_static=18 box_games=434 (box scores STALE: ESPN blocked, no permitted source)
{"event": "COMBO_RFQ_DEMO_RUN", "day": "2026-12-22", "candidates": 378, "sampled": 12, "nightly_budget": 12, "created": 12, "quoted": 12, "no_quote": 0, "accepted": 5, "executed": 5, "not_listed_on_demo": 0, "none_reason": null, "skips": {"edge_below_threshold": 1, "accept_failed": 1, "one_sided_negative": 3, "cap": 2}, "stages": {"fetched": 80000, "same_game": 4288, "rows": 4283, "engine_p": 1829, "resolved": 3238, "mc_se_ok": 3273, "flagged": 1629, "unpriced": 2454, "window_min": [30.0, 1800.0], "games_seen": 5, "tips_loaded": 18, "tips_keys": [["2026-12-22", ["DAL", "GSW"]], ["2026-12-22", ["DET", "OKC"]], ["2026-12-22", ["TOR", "WAS"]], ["2026-12-23", ["ATL", "DET"]], ["2026-12-23", ["BKN", "SAS"]], ["2026-12-23", ["BOS", "POR"]]], "tips_file_bytes": 774, "games_no_tip": ["26DEC25OKCMIN", "26DEC25SASNYK"], "tips_sample": {"26DEC22DALGSW": "2026-12-23T03:30:00+00:00", "26DEC22DETOKC": "2026-12-23T01:00:00+00:00", "26DEC22TORWAS": "2026-12-23T00:00:00+00:00", "26DEC25OKCMIN": null, "26DEC25SASNYK": null}, "min_to_tip": [342.8, 342.8, 342.8, 342.8, 342.8]}}

```
