# Box task `nba_box_staleness_read` — 20261224T043853Z_nba_box_staleness_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261224T043853Z_nba_box_staleness_read.toml`
- note: SW-12: are current-season NBA player and team files fresh
- ran: 2026-12-24T04:39:19Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nba_box_staleness_read.py`

```
[mem-wait] waited 0s; MemAvailable=518MB floor=250MB max_wait=40s
# NBA box-score staleness @ 2026-12-24T04:39Z  (read-only; since ET date 2026-12-02; expected = tipped > 3 h ago)
box.json: 449 games, latest game date 2026-12-23
players_2027.json: 437 games, latest start 2026-12-23T03:30:00.000Z, latest fetch 2026-12-23T06:49:17.454566+00:00
expected since 2026-12-02: 138 games; missed in box.json: 1; missed in players_2027.json: 12
## per ET day: expected / missed box.json / missed players_2027.json
  2026-12-02: 11 / 0 / 0
  2026-12-03: 3 / 0 / 0
  2026-12-04: 2 / 0 / 0
  2026-12-05: 2 / 0 / 0
  2026-12-06: 7 / 0 / 0
  2026-12-07: 4 / 0 / 0
  2026-12-08: 2 / 0 / 0
  2026-12-10: 13 / 0 / 0
  2026-12-11: 1 / 1 / 1
  2026-12-12: 8 / 0 / 0
  2026-12-13: 6 / 0 / 0
  2026-12-14: 11 / 0 / 0
  2026-12-15: 2 / 0 / 0
  2026-12-16: 13 / 0 / 0
  2026-12-17: 3 / 0 / 0
  2026-12-18: 12 / 0 / 0
  2026-12-19: 4 / 0 / 0
  2026-12-20: 10 / 0 / 0
  2026-12-21: 10 / 0 / 0
  2026-12-22: 3 / 0 / 0
  2026-12-23: 11 / 0 / 11
## games missed per team in box.json (team: n)
  BOS:1, SAS:1
## players (15+ min over last 5 box games): 319; stale by N games (their team's missed count) -> players
  stale 0: 299 players, window shift 0/20 = 0%
  stale 1: 20 players, window shift 1/20 = 5%
## per EXP-047 cell (all four read the same box.json; one table above covers each)
  NBA_PLAYER_POINTS: 20 of 319 players priced from means that lack at least one game
  NBA_PLAYER_REBOUNDS: 20 of 319 players priced from means that lack at least one game
  NBA_PLAYER_ASSISTS: 20 of 319 players priced from means that lack at least one game
  NBA_PLAYER_THREES: 20 of 319 players priced from means that lack at least one game
## NOT measured here: which logged rows used which stale mean (every row logged after the first missed game carries a frozen input), the effect of staleness on a price, DNP / injury changes the box does not know.

```
