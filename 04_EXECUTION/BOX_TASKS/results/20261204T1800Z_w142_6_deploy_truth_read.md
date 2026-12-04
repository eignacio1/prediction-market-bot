# Box task `deploy_truth_read` — 20261204T1800Z_w142_6_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T1800Z_w142_6_deploy_truth_read.toml`
- note: W142.6 post-merge (ab19aed): confirm box HEAD has the API-Sports NFL path; PM_NFL_INPLAY_SOURCE is unset so behaviour must be unchanged (nfl_inplay still logs BLIND)
- ran: 2026-12-04T17:54:13Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 697b26d4 2026-12-04T09:31:20-08:00 W142.1: NFL passing yards T1 SHADOW (rows live), NFL combo T1/T2/T3 pre-registered + band-tagged, GG-2045 fixed in code, player-layer column read (RSS 813 -> 363 MB) (#699)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-04T17:53:03Z
  OK box HEAD 697b26d4 = origin/main
  OK t4-mlb runs box HEAD code (697b26d4; started 2026-12-04T17:33:47Z)
  OK pmbot-web-dashboard runs box HEAD code (697b26d4; started 2026-12-04T17:33:45Z)

```
