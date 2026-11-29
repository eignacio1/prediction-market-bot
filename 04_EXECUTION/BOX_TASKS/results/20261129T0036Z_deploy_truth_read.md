# Box task `deploy_truth_read` — 20261129T0036Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261129T0036Z_deploy_truth_read.toml`
- note: W132.1: confirm box pulled b61d948
- ran: 2026-11-29T00:36:34Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD b61d9483 2026-11-28T16:32:47-08:00 W132.1: shadow-ledger dedup holds only this run's run_ids (exact; drops ~100k historical keys per cell) (GG-2014) (#616)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-11-29T00:34:34Z
  OK box HEAD b61d9483 = origin/main
  OK t4-mlb runs box HEAD code (b61d9483; started 2026-11-28T23:53:57Z)
  OK pmbot-web-dashboard runs box HEAD code (b61d9483; started 2026-11-29T00:34:32Z)

```
