# Box task `deploy_truth_read` — 20261204T1925Z_w143_3_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T1925Z_w143_3_deploy_truth_read.toml`
- note: W143.3: after merge 6eb9ebb (NHL T5 tagging in nhl_inplay_shadow.py) - does the box carry it before first puck 12-05 00:00Z
- ran: 2026-12-04T19:23:45Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 25412e46 2026-12-04T11:06:49-08:00 Session claim: TBD — W143.4 D5(b) NBA rotation split S7 + PM_NBA_BOX_SOURCE switch reach. PURPOSE: moves D5(b) NBA personnel/availability aggregated->applied
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-04T19:23:05Z
  OK box HEAD 25412e46 = origin/main
  OK t4-mlb runs box HEAD code (25412e46; started 2026-12-04T17:58:38Z)
  OK pmbot-web-dashboard runs box HEAD code (25412e46; started 2026-12-04T19:03:47Z)

```
