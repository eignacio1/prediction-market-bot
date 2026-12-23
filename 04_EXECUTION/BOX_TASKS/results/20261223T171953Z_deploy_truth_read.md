# Box task `deploy_truth_read` — 20261223T171953Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T171953Z_deploy_truth_read.toml`
- note: code version for H-POOLED-1 Amendment 1
- ran: 2026-12-23T17:20:27Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=463MB floor=250MB max_wait=40s
box HEAD e0c12fd0 2026-12-23T09:04:43-08:00 Session claim: W174.4 — W174.4 NHL live overs resting-seller replay. PURPOSE: PROOF SW-12 goals 1,4
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-23T17:13:03Z
  OK box HEAD e0c12fd0 behind origin/main fbf34a1c: 5 code file(s) a service or cron uses (12_EXPLORATORY/pooled_forward_1/PREREG_POOLED_1.md, CLAUDE.md, scripts/box_tasks.py) unpulled for 6.8 min (alarm > 45 min; check logs/vps_deploy.log for a red gate or dirty-tree abort)
  OK t4-mlb PAUSED (registry), not a failure and no restart owed: paused since 2026-12-09: MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training
  OK pmbot-web-dashboard runs box HEAD code (e0c12fd0; started 2026-12-23T17:03:34Z)

```
