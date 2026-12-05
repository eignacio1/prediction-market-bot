# Box task `nba_box_staleness_read` — 20261205T074557Z_nba_box_staleness_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T074557Z_nba_box_staleness_read.toml`
- note: SW-10 Wave 144 close
- ran: 2026-12-05T07:48:16Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nba_box_staleness_read.py`

```
[mem-wait] waited 0s; MemAvailable=596MB floor=250MB max_wait=40s
# NBA box-score staleness @ 2026-12-05T07:48Z  (read-only; since ET date 2026-12-02; expected = tipped > 3 h ago)
box.json: 327 games, latest game date 2026-12-04
players_2027.json: 311 games, latest start 2026-12-02T04:00Z, latest fetch 2026-12-02T10:04:05.580654+00:00
expected since 2026-12-02: 16 games; missed in box.json: 0; missed in players_2027.json: 16
## per ET day: expected / missed box.json / missed players_2027.json
  2026-12-02: 11 / 0 / 11
  2026-12-03: 3 / 0 / 3
  2026-12-04: 2 / 0 / 2
## games missed per team in box.json (team: n)
  
## players (15+ min over last 5 box games): 307; stale by N games (their team's missed count) -> players
  stale 0: 307 players, window shift 0/20 = 0%
## per EXP-047 cell (all four read the same box.json; one table above covers each)
  NBA_PLAYER_POINTS: 0 of 307 players priced from means that lack at least one game
  NBA_PLAYER_REBOUNDS: 0 of 307 players priced from means that lack at least one game
  NBA_PLAYER_ASSISTS: 0 of 307 players priced from means that lack at least one game
  NBA_PLAYER_THREES: 0 of 307 players priced from means that lack at least one game
## NOT measured here: which logged rows used which stale mean (every row logged after the first missed game carries a frozen input), the effect of staleness on a price, DNP / injury changes the box does not know.

```
