# Box task `deploy_truth_read` — 20261201T0040Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261201T0040Z_deploy_truth_read.toml`
- note: W134.6 install failed: mem_sample_install.py missing on box; did box pull #639 (d4b2ee8)?
- ran: 2026-12-01T00:41:24Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 6e4ba4f2 2026-12-01T00:31:07+00:00 Box tasks: results 2026-12-01T00:31Z
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-01T00:38:03Z
  OK box HEAD 6e4ba4f2 = origin/main
  OK t4-mlb runs box HEAD code (6e4ba4f2; started 2026-11-29T05:18:47Z)
  OK pmbot-web-dashboard runs box HEAD code (6e4ba4f2; started 2026-12-01T00:34:22Z)

```
