# Box task `board_ledger_settle_read` — 20261226T082923Z_board_ledger_settle_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261226T082923Z_board_ledger_settle_read.toml`
- note: W183.4: per-sport counts after the settle run
- ran: 2026-12-26T08:29:57Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=100M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/board_ledger_settle.py --counts`

```
[mem-wait] waited 0s; MemAvailable=577MB floor=250MB max_wait=40s
{
 "event": "BOARD_LEDGER_SETTLE_COUNTS",
 "ledger": "/opt/prediction-market-bot/exp_output/BOARD_CHALLENGER/BOARD_CHALLENGER.jsonl",
 "families": {
  "nba|KXNBA1HSPREAD": {
   "logged": 589,
   "settled": 0,
   "unsettled": 0,
   "sealed": 589
  },
  "nba|KXNBA1HTEAMTOTAL": {
   "logged": 242,
   "settled": 88,
   "unsettled": 154,
   "sealed": 0
  },
  "nba|KXNBA1HTOTAL": {
   "logged": 589,
   "settled": 456,
   "unsettled": 133,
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
   "settled": 195,
   "unsettled": 0,
   "sealed": 0
  },
  "nba|KXNBA2HSPREAD": {
   "logged": 76,
   "settled": 0,
   "unsettled": 0,
   "sealed": 76
  },
  "nba|KXNBA2HTOTAL": {
   "logged": 133,
   "settled": 0,
   "unsettled": 133,
   "sealed": 0
  },
  "nba|KXNBA3PT": {
   "logged": 262,
   "settled": 262,
   "unsettled": 0,
   "sealed": 0
  },
  "nba|KXNBAAST": {
   "logged": 253,
   "settled": 155,
   "unsettled": 98,
   "sealed": 0
  },
  "nba|KXNBAGAME": {
   "logged": 64,
   "settled": 48,
   "unsettled": 16,
   "sealed": 0
  },
  "nba|KXNBAPRA": {
   "logged": 287,
   "settled": 287,
   "unsettled": 0,
   "sealed": 0
  },
  "nba|KXNBAPTS": {
   "logged": 256,
   "settled": 256,
   "unsettled": 0,
   "sealed": 0
  },
  "nba|KXNBAREB": {
   "logged": 268,
   "settled": 268,
   "unsettled": 0,
   "sealed": 0
  },
  "nba|KXNBASPREAD": {
   "logged": 1056,
   "settled": 0,
   "unsettled": 0,
   "sealed": 1056
  },
  "nba|KXNBATEAMTOTAL": {
   "logged": 1216,
   "settled": 912,
   "unsettled": 304,
   "sealed": 0
  },
  "nba|KXNBATOTAL": {
   "logged": 928,
   "settled": 696,
   "unsettled": 232,
   "sealed": 0
  },
  "nfl|KXNFL1HSPREAD": {
   "logged": 156,
   "settled": 0,
   "unsettled": 0,
   "sealed": 156
  },
  "nfl|KXNFL1HTEAMTOTAL": {
   "logged": 219,
   "settled": 174,
   "unsettled": 45,
   "sealed": 0
  },
  "nfl|KXNFL1HTOTAL": {
   "logged": 133,
   "settled": 106,
   "unsettled": 27,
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
   "settled": 53,
   "unsettled": 0,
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
   "settled": 30,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|KXNFL4QTOTAL": {
   "logged": 40,
   "settled": 40,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|KXNFLGAME": {
   "logged": 20,
   "settled": 16,
   "unsettled": 4,
   "sealed": 0
  },
  "nfl|KXNFLPASSTDS": {
   "logged": 18,
   "settled": 0,
   "unsettled": 18,
   "sealed": 0
  },
  "nfl|KXNFLPASSYDS": {
   "logged": 74,
   "settled": 74,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|KXNFLRECYDS": {
   "logged": 53,
   "settled": 53,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|KXNFLRRYDS": {
   "logged": 6,
   "settled": 6,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|KXNFLRSHATT": {
   "logged": 35,
   "settled": 35,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|KXNFLRSHYDS": {
   "logged": 161,
   "settled": 161,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|KXNFLSPREAD": {
   "logged": 258,
   "settled": 0,
   "unsettled": 0,
   "sealed": 258
  },
  "nfl|KXNFLTD": {
   "logged": 42,
   "settled": 42,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|KXNFLTEAMTOTAL": {
   "logged": 276,
   "settled": 222,
   "unsettled": 54,
   "sealed": 0
  },
  "nfl|KXNFLTOTAL": {
   "logged": 190,
   "settled": 152,
   "unsettled": 38,
   "sealed": 0
  },
  "nhl|KXNHL1PSPREAD": {
   "logged": 66,
   "settled": 0,
   "unsettled": 0,
   "sealed": 66
  },
  "nhl|KXNHL1PTOTAL": {
   "logged": 99,
   "settled": 0,
   "unsettled": 99,
   "sealed": 0
  },
  "nhl|KXNHL3PTOTAL": {
   "logged": 33,
   "settled": 0,
   "unsettled": 33,
   "sealed": 0
  },
  "nhl|KXNHLGAME": {
   "logged": 110,
   "settled": 0,
   "unsettled": 110,
   "sealed": 0
  },
  "nhl|KXNHLSPREAD": {
   "logged": 220,
   "settled": 0,
   "unsettled": 0,
   "sealed": 220
  },
  "nhl|KXNHLTEAMTOTAL": {
   "logged": 330,
   "settled": 0,
   "unsettled": 330,
   "sealed": 0
  },
  "nhl|KXNHLTOTAL": {
   "logged": 495,
   "settled": 0,
   "unsettled": 495,
   "sealed": 0
  }
 },
 "player_stat_band": {
  "nba|assists|T1": {
   "logged": 218,
   "settled": 155,
   "unsettled": 63,
   "sealed": 0
  },
  "nba|assists|no_band": {
   "logged": 35,
   "settled": 0,
   "unsettled": 35,
   "sealed": 0
  },
  "nba|points|T1": {
   "logged": 203,
   "settled": 203,
   "unsettled": 0,
   "sealed": 0
  },
  "nba|points|no_band": {
   "logged": 53,
   "settled": 53,
   "unsettled": 0,
   "sealed": 0
  },
  "nba|pra|T1": {
   "logged": 117,
   "settled": 117,
   "unsettled": 0,
   "sealed": 0
  },
  "nba|pra|T2": {
   "logged": 35,
   "settled": 35,
   "unsettled": 0,
   "sealed": 0
  },
  "nba|pra|no_band": {
   "logged": 135,
   "settled": 135,
   "unsettled": 0,
   "sealed": 0
  },
  "nba|rebounds|T1": {
   "logged": 220,
   "settled": 220,
   "unsettled": 0,
   "sealed": 0
  },
  "nba|rebounds|no_band": {
   "logged": 48,
   "settled": 48,
   "unsettled": 0,
   "sealed": 0
  },
  "nba|threes|T1": {
   "logged": 52,
   "settled": 52,
   "unsettled": 0,
   "sealed": 0
  },
  "nba|threes|T2": {
   "logged": 114,
   "settled": 114,
   "unsettled": 0,
   "sealed": 0
  },
  "nba|threes|no_band": {
   "logged": 96,
   "settled": 96,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|PASSTDS|T1": {
   "logged": 18,
   "settled": 0,
   "unsettled": 18,
   "sealed": 0
  },
  "nfl|PASSYDS|T2": {
   "logged": 18,
   "settled": 18,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|PASSYDS|no_band": {
   "logged": 56,
   "settled": 56,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|RECYDS|T1": {
   "logged": 53,
   "settled": 53,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|RRYDS|no_band": {
   "logged": 6,
   "settled": 6,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|RSHATT|T2": {
   "logged": 14,
   "settled": 14,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|RSHATT|no_band": {
   "logged": 21,
   "settled": 21,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|RSHYDS|T2": {
   "logged": 60,
   "settled": 60,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|RSHYDS|no_band": {
   "logged": 101,
   "settled": 101,
   "unsettled": 0,
   "sealed": 0
  },
  "nfl|TD|no_band": {
   "logged": 42,
   "settled": 42,
   "unsettled": 0,
   "sealed": 0
  }
 },
 "total": {
  "logged": 9726,
  "settled": 4787,
  "unsettled": 2323,
  "sealed": 2616
 }
}

```
