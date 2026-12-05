# Box task `deploy_truth_read` — 20261205T0847Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T0847Z_deploy_truth_read.toml`
- note: W145.4 post-merge recheck: does box HEAD contain ee26d90 (leaf_map_forward_read)
- ran: 2026-12-05T08:47:26Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=574MB floor=250MB max_wait=40s
box HEAD ab5f4bd0 2026-12-05T00:42:57-08:00 W145.3: NFL WR PAM archetype split (logged, PM_NFL_PAM_WR_SPLITS OFF) (#718)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-05T08:43:29Z
  OK box HEAD ab5f4bd0 = origin/main
  OK t4-mlb runs box HEAD code (ab5f4bd0; started 2026-12-05T07:28:41Z)
  OK pmbot-web-dashboard runs box HEAD code (ab5f4bd0; started 2026-12-05T08:43:29Z)

```
