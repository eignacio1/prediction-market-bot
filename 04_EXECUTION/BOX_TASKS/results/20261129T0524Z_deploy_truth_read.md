# Box task `deploy_truth_read` — 20261129T0524Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261129T0524Z_deploy_truth_read.toml`
- note: W133.1 #626 on box?
- ran: 2026-11-29T05:24:29Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD bca1ae33 2026-11-28T21:19:48-08:00 Regenerate gaps-by-arm index after GG-2020 (fixes guard red on #629) (#630)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-11-29T05:23:04Z
  OK box HEAD bca1ae33 = origin/main
  OK t4-mlb runs box HEAD code (bca1ae33; started 2026-11-29T05:18:47Z)
  OK pmbot-web-dashboard runs box HEAD code (bca1ae33; started 2026-11-29T05:18:45Z)

```
