# Box task `deploy_truth_read` — 20261203T021011Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261203T021011Z_deploy_truth_read.toml`
- note: W137.5: box HEAD has compact exporter?
- ran: 2026-12-03T02:10:14Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 54611a89 2026-12-02T18:07:51-08:00 W137.5: exec_fills_export as arrays (first run lost 46 of 296 rows to the 60 KB bridge cap); header carries row count + cap check (#664)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-03T02:08:47Z
  OK box HEAD 54611a89 = origin/main
  OK t4-mlb runs box HEAD code (54611a89; started 2026-12-01T05:18:47Z)
  OK pmbot-web-dashboard runs box HEAD code (54611a89; started 2026-12-03T02:08:46Z)

```
