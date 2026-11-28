# Box task `deploy_truth_read` — 20261128T234842Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261128T234842Z_deploy_truth_read.toml`
- note: W131.2 step 3: did the box pull #609 (ab772a2)
- ran: 2026-11-28T23:49:05Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD ec45f342 2026-11-28T15:47:28-08:00 W131.3 B-136: complete fill join - fill_join_read box task (fills + settlements paged once, joined to every post-epoch order); state_of_the_bot uses it instead of per-order lookups (#608)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-11-28T23:48:59Z
  OK box HEAD ec45f342 = origin/main
  OK t4-mlb runs box HEAD code (ec45f342; started 2026-11-27T06:39:13Z)
  OK pmbot-web-dashboard runs box HEAD code (ec45f342; started 2026-11-28T23:48:58Z)

```
