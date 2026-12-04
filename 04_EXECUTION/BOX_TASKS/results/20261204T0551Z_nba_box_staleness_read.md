# Box task `nba_box_staleness_read` — 20261204T0551Z_nba_box_staleness_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T0551Z_nba_box_staleness_read.toml`
- note: W140.2 verify
- ran: 2026-12-04T05:52:21Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nba_box_staleness_read.py`

```
# NBA box-score staleness @ 2026-12-04T05:52Z  (read-only; since ET date 2026-12-02; expected = tipped > 3 h ago)
box.json: 311 games, latest game date 2026-12-01
players_2027.json: 311 games, latest start 2026-12-02T04:00Z, latest fetch 2026-12-02T10:04:05.580654+00:00
expected since 2026-12-02: 13 games; missed in box.json: 13; missed in players_2027.json: 13
## per ET day: expected / missed box.json / missed players_2027.json
  2026-12-02: 11 / 11 / 11
  2026-12-03: 2 / 2 / 2
## games missed per team in box.json (team: n)
  ATL:1, BKN:1, BOS:1, CHA:1, CHI:1, CLE:1, DAL:1, DEN:1, DET:1, IND:1, LAC:1, LAL:1, MEM:1, MIA:1, MIL:1, MIN:1, NOP:1, NYK:1, OKC:1, ORL:1, PHI:1, PHX:1, SAC:1, SAS:1, TOR:1, WAS:1
## players (15+ min over last 5 box games): 308; stale by N games (their team's missed count) -> players
  stale 0: 42 players, window shift 0/20 = 0%
  stale 1: 266 players, window shift 1/20 = 5%
## per EXP-047 cell (all four read the same box.json; one table above covers each)
  NBA_PLAYER_POINTS: 266 of 308 players priced from means that lack at least one game
  NBA_PLAYER_REBOUNDS: 266 of 308 players priced from means that lack at least one game
  NBA_PLAYER_ASSISTS: 266 of 308 players priced from means that lack at least one game
  NBA_PLAYER_THREES: 266 of 308 players priced from means that lack at least one game
## NOT measured here: which logged rows used which stale mean (every row logged after the first missed game carries a frozen input), the effect of staleness on a price, DNP / injury changes the box does not know.

```
