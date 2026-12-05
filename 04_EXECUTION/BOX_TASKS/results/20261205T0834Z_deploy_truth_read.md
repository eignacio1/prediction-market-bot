# Box task `deploy_truth_read` — 20261205T0834Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T0834Z_deploy_truth_read.toml`
- note: W145.4 post-merge (#716): box HEAD must contain the leaf_map_forward_read merge
- ran: 2026-12-05T08:34:51Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=601MB floor=250MB max_wait=40s
box HEAD 03181c1f 2026-12-05T00:31:48-08:00 GA-8: close 24 gaps (MLB 2026 data -> D, 2027 code -> B-187, dead sources, 2 fixed with evidence); operator lines
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-12-05T08:33:05Z
  OK box HEAD 03181c1f = origin/main
  OK t4-mlb runs box HEAD code (03181c1f; started 2026-12-05T07:28:41Z)
  OK pmbot-web-dashboard runs box HEAD code (03181c1f; started 2026-12-05T08:13:28Z)

```
