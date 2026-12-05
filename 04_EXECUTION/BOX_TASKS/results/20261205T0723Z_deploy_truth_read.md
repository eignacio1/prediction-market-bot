# Box task `deploy_truth_read` — 20261205T0723Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T0723Z_deploy_truth_read.toml`
- note: W144.5 after merge of #713: is the rotation / memory-wait code on the box?
- ran: 2026-12-05T07:24:04Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=510MB floor=250MB max_wait=40s
box HEAD f7becfcd 2026-12-04T23:08:15-08:00 W144.4: NBA-only multi-game combos pre-registered (EXP-NBAMULTI-001), own ledger + MODEL_ID behind PM_MULTIGAME_COMBO (OFF); cell not flipped until a row exists (#714)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-05T07:23:03Z
  OK box HEAD f7becfcd = origin/main
  OK t4-mlb runs box HEAD code (f7becfcd; started 2026-12-05T03:13:41Z)
  OK pmbot-web-dashboard runs box HEAD code (f7becfcd; started 2026-12-05T07:13:27Z)

```
