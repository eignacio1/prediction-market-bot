# Box task `deploy_truth_read` — 20261222T051520Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261222T051520Z_deploy_truth_read.toml`
- note: W169.3: box HEAD vs GG-2163 raw-path fix (b339a26)
- ran: 2026-12-22T05:15:57Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=576MB floor=250MB max_wait=40s
box HEAD 5b831292 2026-12-21T21:12:20-08:00 Session claim: GG TBD — W169.4 engine gap as tree split (challenger), runner bands, NFL availability switch. PURPOSE: DEPTH D5(b)/D6
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-12-22T05:13:04Z
  OK box HEAD 5b831292 = origin/main
  OK t4-mlb PAUSED (registry), not a failure and no restart owed: paused since 2026-12-09: MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training
  OK pmbot-web-dashboard runs box HEAD code (5b831292; started 2026-12-22T04:08:46Z)

```
