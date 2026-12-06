# Box task `deploy_truth_read` — 20261206T2047Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261206T2047Z_deploy_truth_read.toml`
- note: W148.2: is 5ac97db (evening memory peaks) on the box? File mem_sample_read for the next two evenings only after this shows it deployed.
- ran: 2026-12-06T20:47:50Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=428MB floor=250MB max_wait=40s
box HEAD 9189fe65 2026-12-06T12:41:12-08:00 Session close: W148.5 — CLOSED
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-12-06T20:43:08Z
  OK box HEAD 9189fe65 = origin/main
  OK t4-mlb runs box HEAD code (9189fe65; started 2026-12-05T17:09:13Z)
  OK pmbot-web-dashboard runs box HEAD code (9189fe65; started 2026-12-06T20:15:27Z)

```
