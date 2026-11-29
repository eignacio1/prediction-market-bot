# Box task `nba_combo_shadow_readback` — 20261129T0048Z_nba_combo_shadow_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261129T0048Z_nba_combo_shadow_readback.toml`
- note: W132.1 combo diagnosis: crontab + env flags
- ran: 2026-11-29T00:48:23Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nba_combo_shadow_install.py readback`

```
CRONTAB BLOCK (2 lines):
# BEGIN W127.3 NBA COMBO SHADOW LINE
41 * * * * ( flock -n 9 || exit 0; cd /opt/prediction-market-bot && BOT_ENV=paper PM_COMBO_SHADOW=on PYTHONPATH=/opt/prediction-market-bot/src:/opt/prediction-market-bot 
17 18 * * * ( flock -n 8 || exit 0; cd /opt/prediction-market-bot && export $(grep -v '^#' .env | xargs) && BOT_ENV=paper PM_COMBO_RFQ_DEMO=on PYTHONPATH=/opt/prediction-
# END W127.3 NBA COMBO SHADOW LINE
  NBA_SAME_GAME_COMBO.jsonl  4397828 bytes  mtime 2026-11-28T23:45Z

LOG TAIL (logs/nba_combo_shadow.log), error lines in last 500: 0
{"event": "COMBO_SHADOW_RUN", "rows": 0, "games": 0, "ts": "2026-11-28T16:41:36.539519+00:00"}
{"event": "COMBO_SHADOW_RUN", "rows": 0, "games": 0, "ts": "2026-11-28T17:41:43.979223+00:00"}
{"event": "COMBO_SHADOW_RUN", "rows": 0, "games": 0, "ts": "2026-11-28T18:41:48.615776+00:00"}
{"event": "COMBO_SHADOW_RUN", "rows": 88, "games": 1, "ts": "2026-11-28T19:41:46.215659+00:00"}
{"event": "COMBO_SHADOW_RUN", "rows": 156, "games": 2, "ts": "2026-11-28T20:41:37.349448+00:00"}
{"event": "COMBO_SHADOW_RUN", "rows": 263, "games": 3, "ts": "2026-11-28T23:41:25.981823+00:00"}

RFQ LEDGERS (exp_output/COMBO_RFQ_DEMO):
  COMBO_RFQ_DEMO.jsonl  12132 bytes  mtime 2026-11-26T18:18Z
RFQ LOG TAIL (logs/combo_rfq_demo.log):
{"event": "COMBO_RFQ_DEMO_RUN", "day": "2026-11-26", "candidates": 3, "sampled": 3, "nightly_budget": 12, "created": 3, "quoted": 3, "no_quote": 0, "accepted": 1, "executed": 1, "not_listed_on_demo": 0, "none_reason": null, "skips": {"one_sided_negative": 2}, "stages": {"fetched": 80000, "same_game": 8, "rows": 5, "engine_p": 3, "resolved": 5, "mc_se_ok": 5, "flagged": 0, "unpriced": 2, "window_min": [30.0, 1800.0], "games_seen": 4, "tips_loaded": 16, "tips_keys": [["2026-11-27", ["MIA", "NYK"]], ["2026-11-27", ["DET", "MIL"]], ["2026-11-27", ["IND", "PHI"]], ["2026-11-27", ["BKN", "TOR"]], ["2026-11-27", ["ATL", "BOS"]], ["2026-11-27", ["MEM", "MIN"]]], "tips_file_bytes": 688, "games_no_tip": [], "tips_sample": {"26NOV27ATLBOS": "2026-11-28T01:00:00+00:00", "26NOV27BKNTOR": "2026-11-28T00:30:00+00:00", "26NOV27DENUTA": "2026-11-28T02:30:00+00:00", "26NOV27MIANYK": "2026-11-28T00:00:00+00:00"}, "min_to_tip": [1782.8, 1782.8, 1782.8, 1782.8, 1782.8]}}

```
