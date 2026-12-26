# The ruler: one row per NBA player-stat Kalshi listed, 2025-26

File: `quotes.json.gz`. Read it with `build.read()` (returns a DataFrame). Rebuild: `pull.py` → `price.py` → `build.py`.

One row is one player in one game for one stat (points, rebounds, assists, threes), at the listed strike nearest that
player's average over earlier games. "Over" means the player reached the strike rounded up (strike 14.5 → 15 or more).

| Column | What it is | Source |
|---|---|---|
| game, date, season_type | NBA game id, game day, regular / playoffs | NBA schedule |
| player, name, team | NBA person id, name, team tricode | box scores; Kalshi listing |
| stat, strike, ticker | stat, strike (x.5), Kalshi market | Kalshi historical markets |
| mean_before, games_before | the player's average and games before this one (chose the strike) | box scores |
| settle | Kalshi settlement, 1 or 0; a fraction = player never played, settled at last fair price | Kalshi |
| bid240 / ask240 / vol240, …60, …30 | best bid, best ask, contracts traded so far; 4 h, 60 and 30 min before tip. Empty = no two-sided book | Kalshi 1-minute candles |
| mid240, mid60, mid30, spread240 | middle of bid and ask; ask minus bid at 4 h | derived |
| low_next_hour, high_next_hour | trade low / high in the hour after the 4 h mark | candles |
| v2 | our chance of over, as of 4 h before tip, assuming the player plays | `props_v2` with Wave 180's fit |
| mean_exp, nb_size | our expected count and the spread parameter of its distribution | same |
| min_exp, sd_min, rate_exp | our expected minutes, their spread, expected count per minute | same |
| role_min, last5, games_n | season minutes a game, last-five minutes, games, all before this one | box scores |
| stars_out, vac_min, listed_out | star teammates out, teammate minutes missing, this player listed Out | pre-tip injury report |
| found_in_lineup | the player was in the lineup feed for this game | Wave 180 lineup file |
| b2b | the team played the day before | schedule |
| games_missed | team games in a row the player had not appeared in before this one | box scores |
| played, min_played, actual, rate_real, over | the result. Empty when the player did not play | box scores |

`v2`, `mean_exp` and `min_exp` assume the player plays. Kalshi's price does too, in effect: a no-show settles at the last
fair price, not at 0.

## The other files

| File | What it is | Made by |
|---|---|---|
| RESULT_W182_1.md | the write-up | by hand from the files below |
| causes.csv, distance.csv, team_games.csv, GAPS.json | where we are wrong, team sums, threes | `gaps.py --prices <prices.json> --store <NBA_EVENTS/raw>` |
| ruler.csv, leaves.csv, RESULT.json | the market's own misses, the leaf table, weight / tree / resting price | `analyze.py` |

`prices.json` and the raw pull are not in git. The copies from this run are in the main folder, `exp_output/NBA_PROPS_W182_1/`;
a rerun of `pull.py` or `price.py` writes to `cache/` here. `walk_listed.py` is Wave 180's pricing walk with six lines changed.
