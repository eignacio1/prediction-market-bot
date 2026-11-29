# Box task `deploy_truth_read` — 20261129T0210Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261129T0210Z_deploy_truth_read.toml`
- note: W133.1: confirm e6a3c96 on box
- ran: 2026-11-29T02:17:08Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 44a828e7 2026-11-28T18:10:19-08:00 Box task request: 20261129T0210Z_deploy_truth_read (W133.1)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-11-29T02:13:05Z
  OK box HEAD 44a828e7 = origin/main
  OK t4-mlb runs box HEAD code (44a828e7; started 2026-11-28T23:53:57Z)
  OK pmbot-web-dashboard runs box HEAD code (44a828e7; started 2026-11-29T02:09:20Z)

```
