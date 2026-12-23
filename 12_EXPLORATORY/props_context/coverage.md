# W175.5 coverage

## Leaves known on rows.csv (decision = quote time)

| sport | season | rows | player_type | role | opp_defence | fav | mate_out | usage_trend |
|---|---|---|---|---|---|---|---|---|
| NFL | 2025 | 846 | 80% | 72% | 94% | 71% | 0% | 54% |
| NFL | 2026 | 324 | 53% | 26% | 85% | 25% | 0% | 3% |
| NHL | 2025 | 567 | 100% | 100% | 100% | 99% | 0% | 100% |
| NHL | 2026 | 279 | 87% | 62% | 91% | 60% | 0% | 49% |

## Unknown reasons

| sport | leaf | reason | rows |
|---|---|---|---|
| NFL | fav | fewer_than_5_games | 489 |
| NFL | mate_out | no_inactives_file_before_decision | 1170 |
| NFL | opp_defence | no_opponent_games | 96 |
| NFL | player_type | no_pam_record | 322 |
| NFL | role | fewer_than_5_games | 478 |
| NFL | usage_trend | fewer_than_6_games | 702 |
| NHL | fav | equal_margin | 6 |
| NHL | fav | fewer_than_5_games | 108 |
| NHL | mate_out | no_muse_skater_availability | 846 |
| NHL | opp_defence | no_opponent_games | 24 |
| NHL | player_type | no_pam_record | 37 |
| NHL | role | fewer_than_5_games | 105 |
| NHL | usage_trend | fewer_than_6_games | 143 |

## Name misses: 0 rows, 0 players. Ten most common

| sport | player | team | reason | rows |
|---|---|---|---|---|

## Muse availability on the current slates (team-games; mate_out known)

| sport | team-games | known | key_out | unknown reasons |
|---|---|---|---|---|
| NFL | 82 | 54 (66%) | 16 | {'no_inactives_file_before_decision': 28} |
| NBA | 214 | 211 (99%) | 50 | {'no_lineup_file_before_decision': 1, 'no_out_list': 2} |
| NHL | - | 0 | 0 | no Muse skater availability file exists |
