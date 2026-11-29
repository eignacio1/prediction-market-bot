# Box task `deploy_truth_read` — 20261129T0122Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261129T0122Z_deploy_truth_read.toml`
- note: W133.1 step1: does box have #617 (timing vs gap)
- ran: 2026-11-29T01:22:29Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD e45173dd 2026-11-28T17:11:12-08:00 Session close: W132.1 — CLOSED
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-11-29T01:18:05Z
  OK box HEAD e45173dd = origin/main
  OK t4-mlb runs box HEAD code (e45173dd; started 2026-11-28T23:53:57Z)
  OK pmbot-web-dashboard runs box HEAD code (e45173dd; started 2026-11-29T00:59:02Z)

```
