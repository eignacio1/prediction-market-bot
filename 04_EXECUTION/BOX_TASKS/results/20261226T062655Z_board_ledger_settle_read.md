# Box task `board_ledger_settle_read` — 20261226T062655Z_board_ledger_settle_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261226T062655Z_board_ledger_settle_read.toml`
- note: whole-project review, operator 22:20 PT
- ran: 2026-12-26T06:27:35Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=100M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/board_ledger_settle.py --counts`

```
[mem-wait] waited 0s; MemAvailable=530MB floor=250MB max_wait=40s
{
 "event": "BOARD_LEDGER_SETTLE_COUNTS",
 "ledger": "/opt/prediction-market-bot/exp_output/BOARD_CHALLENGER/BOARD_CHALLENGER.jsonl",
 "families": {
  "nba|KXNBA1HSPREAD": {
   "logged": 456,
   "settled": 0,
   "unsettled": 0,
   "sealed": 456
  },
  "nba|KXNBA1HTEAMTOTAL": {
   "logged": 88,
   "settled": 0,
   "unsettled": 88,
   "sealed": 0
  },
  "nba|KXNBA1HTOTAL": {
   "logged": 456,
   "settled": 0,
   "unsettled": 456,
   "sealed": 0
  },
  "nba|KXNBA1QSPREAD": {
   "logged": 65,
   "settled": 0,
   "unsettled": 0,
   "sealed": 65
  },
  "nba|KXNBA1QTOTAL": {
   "logged": 195,
   "settled": 0,
   "unsettled": 195,
   "sealed": 0
  },
  "nba|KXNBA2HSPREAD": {
   "logged": 76,
   "settled": 0,
   "unsettled": 0,
   "sealed": 76
  },
  "nba|KXNBA3PT": {
   "logged": 262,
   "settled": 0,
   "unsettled": 262,
   "sealed": 0
  },
  "nba|KXNBAAST": {
   "logged": 155,
   "settled": 0,
   "unsettled": 155,
   "sealed": 0
  },
  "nba|KXNBAGAME": {
   "logged": 48,
   "settled": 0,
   "unsettled": 48,
   "sealed": 0
  },
  "nba|KXNBAPRA": {
   "logged": 287,
   "settled": 0,
   "unsettled": 287,
   "sealed": 0
  },
  "nba|KXNBAPTS": {
   "logged": 256,
   "settled": 0,
   "unsettled": 256,
   "sealed": 0
  },
  "nba|KXNBAREB": {
   "logged": 268,
   "settled": 0,
   "unsettled": 268,
   "sealed": 0
  },
  "nba|KXNBASPREAD": {
   "logged": 792,
   "settled": 0,
   "unsettled": 0,
   "sealed": 792
  },
  "nba|KXNBATEAMTOTAL": {
   "logged": 912,
   "settled": 0,
   "unsettled": 912,
   "sealed": 0
  },
  "nba|KXNBATOTAL": {
   "logged": 696,
   "settled": 0,
   "unsettled": 696,
   "sealed": 0
  },
  "nfl|KXNFL1HSPREAD": {
   "logged": 120,
   "settled": 0,
   "unsettled": 0,
   "sealed": 120
  },
  "nfl|KXNFL1HTEAMTOTAL": {
   "logged": 174,
   "settled": 0,
   "unsettled": 174,
   "sealed": 0
  },
  "nfl|KXNFL1HTOTAL": {
   "logged": 106,
   "settled": 0,
   "unsettled": 106,
   "sealed": 0
  },
  "nfl|KXNFL2HSPREAD": {
   "logged": 120,
   "settled": 0,
   "unsettled": 0,
   "sealed": 120
  },
  "nfl|KXNFL2HTOTAL": {
   "logged": 53,
   "settled": 0,
   "unsettled": 53,
   "sealed": 0
  },
  "nfl|KXNFL3QSPREAD": {
   "logged": 10,
   "settled": 0,
   "unsettled": 0,
   "sealed": 10
  },
  "nfl|KXNFL3QTOTAL": {
   "logged": 30,
   "settled": 0,
   "unsettled": 30,
   "sealed": 0
  },
  "nfl|KXNFL4QTOTAL": {
   "logged": 40,
   "settled": 0,
   "unsettled": 40,
   "sealed": 0
  },
  "nfl|KXNFLGAME": {
   "logged": 16,
   "settled": 0,
   "unsettled": 16,
   "sealed": 0
  },
  "nfl|KXNFLPASSYDS": {
   "logged": 74,
   "settled": 0,
   "unsettled": 74,
   "sealed": 0
  },
  "nfl|KXNFLRECYDS": {
   "logged": 53,
   "settled": 0,
   "unsettled": 53,
   "sealed": 0
  },
  "nfl|KXNFLRRYDS": {
   "logged": 6,
   "settled": 0,
   "unsettled": 6,
   "sealed": 0
  },
  "nfl|KXNFLRSHATT": {
   "logged": 35,
   "settled": 0,
   "unsettled": 35,
   "sealed": 0
  },
  "nfl|KXNFLRSHYDS": {
   "logged": 161,
   "settled": 0,
   "unsettled": 161,
   "sealed": 0
  },
  "nfl|KXNFLSPREAD": {
   "logged": 204,
   "settled": 0,
   "unsettled": 0,
   "sealed": 204
  },
  "nfl|KXNFLTD": {
   "logged": 42,
   "settled": 0,
   "unsettled": 42,
   "sealed": 0
  },
  "nfl|KXNFLTEAMTOTAL": {
   "logged": 222,
   "settled": 0,
   "unsettled": 222,
   "sealed": 0
  },
  "nfl|KXNFLTOTAL": {
   "logged": 152,
   "settled": 0,
   "unsettled": 152,
   "sealed": 0
  },
  "nhl|KXNHL1PSPREAD": {
   "logged": 44,
   "settled": 0,
   "unsettled": 0,
   "sealed": 44
  },
  "nhl|KXNHL1PTOTAL": {
   "logged": 66,
   "settled": 0,
   "unsettled": 66,
   "sealed": 0
  },
  "nhl|KXNHL3PTOTAL": {
   "logged": 33,
   "settled": 0,
   "unsettled": 33,
   "sealed": 0
  },
  "nhl|KXNHLGAME": {
   "logged": 88,
   "settled": 0,
   "unsettled": 88,
   "sealed": 0
  },
  "nhl|KXNHLSPREAD": {
   "logged": 176,
   "settled": 0,
   "unsettled": 0,
   "sealed": 176
  },
  "nhl|KXNHLTEAMTOTAL": {
   "logged": 220,
   "settled": 0,
   "unsettled": 220,
   "sealed": 0
  },
  "nhl|KXNHLTOTAL": {
   "logged": 396,
   "settled": 0,
   "unsettled": 396,
   "sealed": 0
  }
 },
 "player_stat_band": {
  "nba|assists|T1": {
   "logged": 155,
   "settled": 0,
   "unsettled": 155,
   "sealed": 0
  },
  "nba|points|T1": {
   "logged": 203,
   "settled": 0,
   "unsettled": 203,
   "sealed": 0
  },
  "nba|points|no_band": {
   "logged": 53,
   "settled": 0,
   "unsettled": 53,
   "sealed": 0
  },
  "nba|pra|T1": {
   "logged": 117,
   "settled": 0,
   "unsettled": 117,
   "sealed": 0
  },
  "nba|pra|T2": {
   "logged": 35,
   "settled": 0,
   "unsettled": 35,
   "sealed": 0
  },
  "nba|pra|no_band": {
   "logged": 135,
   "settled": 0,
   "unsettled": 135,
   "sealed": 0
  },
  "nba|rebounds|T1": {
   "logged": 220,
   "settled": 0,
   "unsettled": 220,
   "sealed": 0
  },
  "nba|rebounds|no_band": {
   "logged": 48,
   "settled": 0,
   "unsettled": 48,
   "sealed": 0
  },
  "nba|threes|T1": {
   "logged": 52,
   "settled": 0,
   "unsettled": 52,
   "sealed": 0
  },
  "nba|threes|T2": {
   "logged": 114,
   "settled": 0,
   "unsettled": 114,
   "sealed": 0
  },
  "nba|threes|no_band": {
   "logged": 96,
   "settled": 0,
   "unsettled": 96,
   "sealed": 0
  },
  "nfl|PASSYDS|T2": {
   "logged": 18,
   "settled": 0,
   "unsettled": 18,
   "sealed": 0
  },
  "nfl|PASSYDS|no_band": {
   "logged": 56,
   "settled": 0,
   "unsettled": 56,
   "sealed": 0
  },
  "nfl|RECYDS|T1": {
   "logged": 53,
   "settled": 0,
   "unsettled": 53,
   "sealed": 0
  },
  "nfl|RRYDS|no_band": {
   "logged": 6,
   "settled": 0,
   "unsettled": 6,
   "sealed": 0
  },
  "nfl|RSHATT|T2": {
   "logged": 14,
   "settled": 0,
   "unsettled": 14,
   "sealed": 0
  },
  "nfl|RSHATT|no_band": {
   "logged": 21,
   "settled": 0,
   "unsettled": 21,
   "sealed": 0
  },
  "nfl|RSHYDS|T2": {
   "logged": 60,
   "settled": 0,
   "unsettled": 60,
   "sealed": 0
  },
  "nfl|RSHYDS|no_band": {
   "logged": 101,
   "settled": 0,
   "unsettled": 101,
   "sealed": 0
  },
  "nfl|TD|no_band": {
   "logged": 42,
   "settled": 0,
   "unsettled": 42,
   "sealed": 0
  }
 },
 "total": {
  "logged": 7653,
  "settled": 0,
  "unsettled": 5590,
  "sealed": 2063
 }
}

```
