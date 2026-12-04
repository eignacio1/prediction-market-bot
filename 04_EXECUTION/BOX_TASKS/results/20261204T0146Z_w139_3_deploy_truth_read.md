# Box task `deploy_truth_read` — 20261204T0146Z_w139_3_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T0146Z_w139_3_deploy_truth_read.toml`
- note: W139.3: box HEAD after merge fdc275f
- ran: 2026-12-04T01:47:16Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD fdc275ff 2026-12-03T17:40:13-08:00 W139.3: box memory - name -m modules, stream NBA engine archive and calibration ledgers (GG-2030) (#674)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-04T01:43:46Z
  OK box HEAD fdc275ff = origin/main
  OK t4-mlb runs box HEAD code (fdc275ff; started 2026-12-03T06:02:31Z)
  OK pmbot-web-dashboard runs box HEAD code (fdc275ff; started 2026-12-04T01:43:46Z)

```
