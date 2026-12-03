# Box task `deploy_truth_read` — 20261203T0108Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261203T0108Z_deploy_truth_read.toml`
- note: W137.4: re-check box HEAD contains f62c380 (first read predated the merge)
- ran: 2026-12-03T01:09:14Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD f535e023 2026-12-02T17:08:00-08:00 W137.4: mem_sample_read request
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-03T01:08:59Z
  OK box HEAD f535e023 = origin/main
  OK t4-mlb runs box HEAD code (f535e023; started 2026-12-01T05:18:47Z)
  OK pmbot-web-dashboard runs box HEAD code (f535e023; started 2026-12-03T01:08:58Z)

```
