# Box task `deploy_truth_read` — 20261129T0058Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261129T0058Z_deploy_truth_read.toml`
- note: W132.1: recheck box pulled #617
- ran: 2026-11-29T00:58:36Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 651533d1 2026-11-28T16:50:09-08:00 Session close: W132.3 — CLOSED
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-11-29T00:53:06Z
  OK box HEAD 651533d1 behind origin/main b0cdbb8a, no file a service uses differs
  OK t4-mlb runs box HEAD code (651533d1; started 2026-11-28T23:53:57Z)
  OK pmbot-web-dashboard runs box HEAD code (651533d1; started 2026-11-29T00:34:32Z)

```
