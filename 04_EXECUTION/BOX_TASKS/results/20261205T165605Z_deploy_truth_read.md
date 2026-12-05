# Box task `deploy_truth_read` — 20261205T165605Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T165605Z_deploy_truth_read.toml`
- note: W146.2 after #726 merge (7e241a4): box HEAD contains the LEAF-MAP-V2-FWD scorer?
- ran: 2026-12-05T16:56:25Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=564MB floor=250MB max_wait=40s
box HEAD e7d14579 2026-12-05T08:48:33-08:00 W146.4: demo_fill_markout_retire task (cron line only, gated 12-08 10:00Z) + stale-base session guard + session-end landed gate (GG-2054) (#724)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-05T16:54:14Z
  OK box HEAD e7d14579 = origin/main
  OK t4-mlb runs box HEAD code (e7d14579; started 2026-12-05T07:28:41Z)
  OK pmbot-web-dashboard runs box HEAD code (e7d14579; started 2026-12-05T16:54:13Z)

```
