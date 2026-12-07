# Box task `deploy_truth_read` — 20261207T010158Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261207T010158Z_deploy_truth_read.toml`
- note: W150.3 post-merge deploy truth
- ran: 2026-12-07T01:02:03Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=644MB floor=250MB max_wait=40s
box HEAD 8a47f8a5 2026-12-06T14:38:19-08:00 SW-10 minimal window handoff (usage nearly spent)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-07T00:58:03Z
  OK box HEAD 8a47f8a5 = origin/main
  OK t4-mlb runs box HEAD code (8a47f8a5; started 2026-12-05T17:09:13Z)
  OK pmbot-web-dashboard runs box HEAD code (8a47f8a5; started 2026-12-06T22:19:17Z)

```
