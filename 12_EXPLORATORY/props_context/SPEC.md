# W175.5 — props context leaves (SPEC, fixed before any code)

## Expert sheet
- Discipline: player-context features for sports props. Terms: decision time = quote time of the row; "as of" = games that started 4h or more before it.
- Method: named thresholds fixed here, one pure function, data passed in. Rejected: a fitted tree on rows.csv (2,016 rows already cut many ways; it would mine them).
- Evidence: cell mean net of maker fee, shrunk to the sport's mean, clustered by game, Benjamini-Hochberg 10% over every leaf value. Description only.
- Reference class: W174.2 cuts (depth/star, favourite/underdog). Those two are REPEATS here, not new findings.
- Failure modes: (1) a later file or same-night game leaks in; (2) a name miss read as "average"; (3) small cells read as a finding.
- Have: NHL event store, nflverse pbp, committed PIT PAM records and fit params, Muse files, rows.csv. Lack: NFL snaps (touch share is the proxy), NBA game log, NHL/NBA skater injury feed.
- Web (1 search, 12-23): nothing better than point-in-time stamping and shift-before-rolling ([playbook](https://velobot-wiki.pages.dev/article/software/point-in-time-feature-store-training-serving-skew-playbook/), [safety guide](https://temporalcv.readthedocs.io/en/latest/tutorials/feature_engineering_safety.html)).

## The six leaves (every unknown carries a reason; never a default "average")
| leaf | rule | why a bettor would misprice it |
|---|---|---|
| player_type | top PAM family from a PIT record; "mixed" if top weight < 0.40 | buyers price the name, not how the player gets chances |
| role | NHL, NFL: "star" if top 3 on the team by share of team goals / TDs this season so far (team >= 5 games), else "depth". REPEAT of W174.2 | stars draw buyers, depth is ignored |
| opp_defence | opponent's scores allowed per game this season, shrunk to the league mean with k=10 games: >= +10% "leaky", <= -10% "tight", else "neutral" | name reputation lags this season's defence |
| fav | team's mean score margin this season so far above the opponent's = "favourite", else "underdog" (>= 5 games each). REPEAT of W174.2 | longshot buyers ignore team context |
| mate_out | a teammate in the team's top 3 by role or usage is on a Muse out / inactive list written before decision time: "key_out", else "full" | replacement usage is repriced slowly |
| usage_trend | last 3 games' usage (NHL ice time; NFL targets + carries) vs the earlier games this season: >= +10% "up", <= -10% "down", else "flat" (>= 6 games) | price anchors on the season average |

Player types: pooled across sports only as known / unknown; a family is compared inside its own sport. Kept splits are LOGGED ONLY (GG-2079).
