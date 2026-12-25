# Box task `board_ledger_settle_read` — 20261225T113155Z_board_ledger_settle_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T113155Z_board_ledger_settle_read.toml`
- note: W180.6: which sports/stats/bands the board ledger writes, counts only
- ran: 2026-12-25T11:32:30Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=100M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/board_ledger_settle.py --counts`

```
[mem-wait] waited 0s; MemAvailable=334MB floor=250MB max_wait=40s
{
 "event": "BOARD_LEDGER_SETTLE_COUNTS",
 "ledger": "/opt/prediction-market-bot/exp_output/BOARD_CHALLENGER/BOARD_CHALLENGER.jsonl",
 "families": {
  "nba|KXNBA1HSPREAD": {
   "logged": 285,
   "settled": 0,
   "unsettled": 0,
   "sealed": 285
  },
  "nba|KXNBA1HTOTAL": {
   "logged": 285,
   "settled": 0,
   "unsettled": 285,
   "sealed": 0
  },
  "nba|KXNBA1QSPREAD": {
   "logged": 65,
   "settled": 0,
   "unsettled": 0,
   "sealed": 65
  },
  "nba|KXNBA1QTOTAL": {
   "logged": 130,
   "settled": 0,
   "unsettled": 130,
   "sealed": 0
  },
  "nba|KXNBAAST": {
   "logged": 155,
   "settled": 0,
   "unsettled": 155,
   "sealed": 0
  },
  "nba|KXNBAGAME": {
   "logged": 30,
   "settled": 0,
   "unsettled": 30,
   "sealed": 0
  },
  "nba|KXNBAPRA": {
   "logged": 150,
   "settled": 0,
   "unsettled": 150,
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
   "logged": 495,
   "settled": 0,
   "unsettled": 0,
   "sealed": 495
  },
  "nba|KXNBATEAMTOTAL": {
   "logged": 570,
   "settled": 0,
   "unsettled": 570,
   "sealed": 0
  },
  "nba|KXNBATOTAL": {
   "logged": 435,
   "settled": 0,
   "unsettled": 435,
   "sealed": 0
  },
  "nfl|KXNFL1HSPREAD": {
   "logged": 75,
   "settled": 0,
   "unsettled": 0,
   "sealed": 75
  },
  "nfl|KXNFL1HTEAMTOTAL": {
   "logged": 108,
   "settled": 0,
   "unsettled": 108,
   "sealed": 0
  },
  "nfl|KXNFL1HTOTAL": {
   "logged": 67,
   "settled": 0,
   "unsettled": 67,
   "sealed": 0
  },
  "nfl|KXNFL2HSPREAD": {
   "logged": 75,
   "settled": 0,
   "unsettled": 0,
   "sealed": 75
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
  "nfl|KXNFL4QTOTAL": {
   "logged": 40,
   "settled": 0,
   "unsettled": 40,
   "sealed": 0
  },
  "nfl|KXNFLGAME": {
   "logged": 10,
   "settled": 0,
   "unsettled": 10,
   "sealed": 0
  },
  "nfl|KXNFLPASSYDS": {
   "logged": 18,
   "settled": 0,
   "unsettled": 18,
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
  "nfl|KXNFLSPREAD": {
   "logged": 129,
   "settled": 0,
   "unsettled": 0,
   "sealed": 129
  },
  "nfl|KXNFLTD": {
   "logged": 42,
   "settled": 0,
   "unsettled": 42,
   "sealed": 0
  },
  "nfl|KXNFLTEAMTOTAL": {
   "logged": 139,
   "settled": 0,
   "unsettled": 139,
   "sealed": 0
  },
  "nfl|KXNFLTOTAL": {
   "logged": 95,
   "settled": 0,
   "unsettled": 95,
   "sealed": 0
  },
  "nhl|KXNHL1PSPREAD": {
   "logged": 22,
   "settled": 0,
   "unsettled": 0,
   "sealed": 22
  },
  "nhl|KXNHL1PTOTAL": {
   "logged": 33,
   "settled": 0,
   "unsettled": 33,
   "sealed": 0
  },
  "nhl|KXNHL3PTOTAL": {
   "logged": 33,
   "settled": 0,
   "unsettled": 33,
   "sealed": 0
  },
  "nhl|KXNHLGAME": {
   "logged": 66,
   "settled": 0,
   "unsettled": 66,
   "sealed": 0
  },
  "nhl|KXNHLSPREAD": {
   "logged": 132,
   "settled": 0,
   "unsettled": 0,
   "sealed": 132
  },
  "nhl|KXNHLTEAMTOTAL": {
   "logged": 110,
   "settled": 0,
   "unsettled": 110,
   "sealed": 0
  },
  "nhl|KXNHLTOTAL": {
   "logged": 297,
   "settled": 0,
   "unsettled": 297,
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
  "nba|pra|no_band": {
   "logged": 33,
   "settled": 0,
   "unsettled": 33,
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
  "nfl|PASSYDS|no_band": {
   "logged": 18,
   "settled": 0,
   "unsettled": 18,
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
  "nfl|TD|no_band": {
   "logged": 42,
   "settled": 0,
   "unsettled": 42,
   "sealed": 0
  }
 },
 "total": {
  "logged": 4737,
  "settled": 0,
  "unsettled": 3449,
  "sealed": 1288
 }
}

```
