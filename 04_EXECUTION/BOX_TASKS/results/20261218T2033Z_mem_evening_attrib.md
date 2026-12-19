# Box task `mem_evening_attrib` — 20261218T2033Z_mem_evening_attrib

- request: `04_EXECUTION/BOX_TASKS/requests/20261218T2033Z_mem_evening_attrib.toml`
- note: W163.4: 00Z-07Z attribution, last 7 nights; pytest owner; run outside 16Z-04Z
- ran: 2026-12-18T21:45:43Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/mem_sample_read.py --since '2026-12-01 00:00' --evenings 7; PYTHONPATH=src:. venv/bin/python scripts/mem_sample_read.py --since '2026-12-01 00:00' --summary; echo '--- vps_deploy gate runs (the unowned pytest)'; grep -iE 'gate|pytest' logs/vps_deploy.log | ta`

```
[mem-wait] waited 0s; MemAvailable=485MB floor=250MB max_wait=40s
--- vps_deploy gate runs (the unowned pytest)
2026-12-09T16:18:05Z docs-only: pulled to 45892b34; no gate, no restart
2026-12-09T16:23:04Z docs-only: pulled to 25fca470; no gate, no restart
2026-12-09T16:28:04Z docs-only: pulled to 7c080106; no gate, no restart
2026-12-09T16:39:14Z deploy done: HEAD 96222901 W154.2: RUNNING evidence paths for the no-readback items, NFL ARITH gates, retire arm_orders_read box key (GG-2068) (#774) rc=0
2026-12-09T16:43:08Z docs-only: pulled to 20a82ca2; no gate, no restart
2026-12-09T16:58:04Z docs-only: pulled to a04c126f; no gate, no restart
2026-12-09T17:18:05Z docs-only: pulled to 5b998d65; no gate, no restart
2026-12-09T17:43:05Z docs-only: pulled to 0f450bdf; no gate, no restart
2026-12-09T21:08:07Z docs-only: pulled to 880c074d; no gate, no restart
2026-12-09T21:23:06Z docs-only: pulled to 55d9a448; no gate, no restart
2026-12-09T21:28:04Z docs-only: pulled to e5bc7ecc; no gate, no restart
2026-12-09T21:38:08Z docs-only: pulled to 4446bfeb; no gate, no restart
2026-12-09T21:43:06Z docs-only: pulled to e4e04bc3; no gate, no restart
2026-12-09T22:08:58Z deploy done: HEAD f8727b94 wave_preflight_check: mechanical gate - every path, script, switch, id and box task a wave names must exist (W104/W105, operator 12-09 14:04 PT) rc=0
2026-12-09T22:33:11Z docs-only: pulled to f97157bc; no gate, no restart
2026-12-09T22:53:10Z docs-only: pulled to 6e1fa81f; no gate, no restart
2026-12-09T23:03:06Z docs-only: pulled to f80f88a5; no gate, no restart
2026-12-10T01:58:05Z docs-only: pulled to caa7b6fb; no gate, no restart
2026-12-10T02:23:05Z docs-only: pulled to 3d9f469d; no gate, no restart
2026-12-10T04:33:06Z docs-only: pulled to 3d9e9692; no gate, no restart
2026-12-15T21:48:06Z docs-only: pulled to 243d039f; no gate, no restart
2026-12-16T00:58:07Z docs-only: pulled to 86627574; no gate, no restart
2026-12-16T01:03:08Z docs-only: pulled to 8e9879f4; no gate, no restart
2026-12-16T01:23:08Z docs-only: pulled to eeef3a0d; no gate, no restart
2026-12-16T02:43:05Z docs-only: pulled to 1d12db0c; no gate, no restart
2026-12-16T03:18:10Z docs-only: pulled to cc74c5af; no gate, no restart
2026-12-16T03:23:07Z docs-only: pulled to 61619ee4; no gate, no restart
2026-12-16T03:28:07Z docs-only: pulled to 1099d138; no gate, no restart
2026-12-16T03:38:04Z docs-only: pulled to 7944fb16; no gate, no restart
2026-12-17T00:58:04Z docs-only: pulled to 34a71b2a; no gate, no restart
2026-12-17T01:08:06Z docs-only: pulled to 2eebcee9; no gate, no restart
2026-12-17T04:08:04Z docs-only: pulled to e4a45a5e; no gate, no restart
2026-12-17T04:13:03Z docs-only: pulled to 6724b4dc; no gate, no restart
2026-12-17T04:23:04Z docs-only: pulled to 05e9555d; no gate, no restart
2026-12-17T05:28:04Z docs-only: pulled to f15199cd; no gate, no restart
2026-12-18T15:43:03Z docs-only: pulled to d112d83c; no gate, no restart
2026-12-18T17:28:05Z docs-only: pulled to dea7079f; no gate, no restart
2026-12-18T17:33:07Z docs-only: pulled to af28eef3; no gate, no restart
2026-12-18T18:18:06Z docs-only: pulled to a32ab399; no gate, no restart
2026-12-18T20:43:05Z docs-only: pulled to 6ec85f0d; no gate, no restart
--- top 12 by RSS now, full command lines
  RSS     ELAPSED COMMAND
103460      04:41 /opt/prediction-market-bot/venv/bin/python scripts/nba_combo_shadow.py
46540       00:41 /opt/prediction-market-bot/venv/bin/python scripts/demo_cancel_sweeper.py
40428    01:29:41 /opt/prediction-market-bot/venv/bin/python scripts/run_nba_pregame_shadow.py --bands T2
36892       11:41 /opt/prediction-market-bot/venv/bin/python scripts/run_nhl_shadow_staked.py --band T2 --run-id T2-20261218T2134
33256       03:41 /opt/prediction-market-bot/venv/bin/python scripts/nhl_inplay_shadow.py
27008  6-15:41:53 /sbin/multipathd -d -s
20252  1-15:03:32 /opt/prediction-market-bot/venv/bin/python src/prediction_market_bot/run_t4_mlb_live.py
14080  8-14:54:54 /usr/lib/systemd/systemd-journald
10368       00:01 sshd: root@notty
 9508       16:53 /usr/bin/python3 /opt/prediction-market-bot/scripts/web_dashboard.py --log-dir /opt/prediction-market-bot/logs/ --host 127.0.0.1 --port 8050
 8832 203-19:31:26 /usr/lib/systemd/systemd --system --deserialize=97
 6536    15:21:15 /usr/libexec/fwupd/fwupd

[stderr]
usage: mem_sample_read.py [-h] [--since SINCE] [--until UNTIL] [--floor FLOOR]
mem_sample_read.py: error: unrecognized arguments: --evenings 7
usage: mem_sample_read.py [-h] [--since SINCE] [--until UNTIL] [--floor FLOOR]
mem_sample_read.py: error: unrecognized arguments: --summary

```
