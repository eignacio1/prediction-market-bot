# Box task `deploy_truth_read` — 20261209T053818Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261209T053818Z_deploy_truth_read.toml`
- note: W153 close (SW-11, 05:45Z)
- ran: 2026-12-09T05:38:45Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=566MB floor=250MB max_wait=40s
box HEAD 3afe0911 2026-12-08T21:33:55-08:00 Session close: W153.5 handoff (docs-only; PR 769 pin bump still open)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-12-09T05:38:04Z
  OK box HEAD 3afe0911 = origin/main
  OK t4-mlb runs box HEAD code (3afe0911; started 2026-12-09T04:38:47Z)
  OK pmbot-web-dashboard runs box HEAD code (3afe0911; started 2026-12-09T05:28:43Z)

```
