# Box task `deploy_truth_read` — 20261203T0420Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261203T0420Z_deploy_truth_read.toml`
- note: W138.4: confirm box HEAD contains c33af1b (demo_fill_forward_report memory cut)
- ran: 2026-12-03T04:21:19Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD c33af1bf 2026-12-02T19:49:49-08:00 W138.4: demo_fill_forward_report peak memory cut (rows sliced to read keys, events released before arm log loads); mem_sample_read names the top process per hourly minimum (GG-2030) (#668)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-03T04:18:03Z
  OK box HEAD c33af1bf = origin/main
  OK t4-mlb runs box HEAD code (c33af1bf; started 2026-12-01T05:18:47Z)
  OK pmbot-web-dashboard runs box HEAD code (c33af1bf; started 2026-12-03T03:53:46Z)

```
