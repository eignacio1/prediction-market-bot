# Box task `deploy_truth_read` — 20261205T2159Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T2159Z_deploy_truth_read.toml`
- note: W147.3: does the box carry closing_line_read before it runs
- ran: 2026-12-05T21:59:58Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=601MB floor=250MB max_wait=40s
box HEAD 3d532193 2026-12-05T13:36:03-08:00 SW-10: Saturday memory gate not green (evening NBA/NHL stack); nothing switched; B-149 updated
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-05T21:58:03Z
  OK box HEAD 3d532193 = origin/main
  OK t4-mlb runs box HEAD code (3d532193; started 2026-12-05T17:09:13Z)
  OK pmbot-web-dashboard runs box HEAD code (3d532193; started 2026-12-05T18:09:37Z)

```
