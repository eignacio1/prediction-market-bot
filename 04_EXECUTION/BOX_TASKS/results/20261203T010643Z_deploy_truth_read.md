# Box task `deploy_truth_read` — 20261203T010643Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261203T010643Z_deploy_truth_read.toml`
- note: W137.6: confirm capacity_read fills change (#659 fc5ad52) is on the box
- ran: 2026-12-03T01:07:13Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD fc5ad52b 2026-12-02T16:59:27-08:00 GG-2028: test_w130_2 judged non-fills at a fixed 12-03 clock; use now+2d (suite red on all branches) (#661)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-03T01:04:23Z
  OK box HEAD fc5ad52b = origin/main
  OK t4-mlb runs box HEAD code (fc5ad52b; started 2026-12-01T05:18:47Z)
  OK pmbot-web-dashboard runs box HEAD code (fc5ad52b; started 2026-12-03T01:04:20Z)

```
