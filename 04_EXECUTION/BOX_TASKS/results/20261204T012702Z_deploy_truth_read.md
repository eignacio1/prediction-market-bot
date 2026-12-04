# Box task `deploy_truth_read` — 20261204T012702Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T012702Z_deploy_truth_read.toml`
- note: W139.4: confirm box HEAD contains 18cc333 (tree on /visual)
- ran: 2026-12-04T01:27:23Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 77849aea 2026-12-03T17:21:30-08:00 Session claim: B-149, GG-2014, GG-2030 — W139.3 box memory: mem_sample names -m modules; hourly minima under 250 MB after 12-03 05:12Z get their process fixed. PURPOSE: PLUMBING (GG-2014/GG-2030, B-149): box GREEN read gates five installs
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-12-04T01:23:08Z
  OK box HEAD 77849aea = origin/main
  OK t4-mlb runs box HEAD code (77849aea; started 2026-12-03T06:02:31Z)
  OK pmbot-web-dashboard runs box HEAD code (77849aea; started 2026-12-03T06:13:32Z)

```
