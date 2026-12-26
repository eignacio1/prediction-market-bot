# W183.4: what settled results teach the shared layers

## Expert sheet
1. Discipline: post-trade attribution (implementation-shortfall style: the mid at the row's own time is the arrival price). Terms: our price = prop_shape_p, else anchored_p, else engine_p; error = outcome - price; price version = model id + which switches built the draws; game = the cluster.
2. Method: fixed causal ladder, information -> game -> price given game -> choice given price -> fill. Signed error and log loss minus the mid's, clustered by game (`clustered_mean`), leaves shrunk to the level above (`partial_pool`).
3. Rejected: Shapley over links (nothing here can be re-run with one input swapped) and the BIN model (needs many forecasters per event). Web search: nothing better for this; [BIN](https://faculty.wharton.upenn.edu/wp-content/uploads/2022/03/mnsc.2020.3882.pdf) and [market error decomposition](https://arxiv.org/abs/1702.07810) do not fit one forecaster's ledger.
4. Evidence: a lesson is a measured number with its error and game count. It is not a test, arms nothing, and no interval here is read as a finding. Reference class: our own rows, this season, one price version at a time.
5. Failure 1: many strikes of one game counted as many results (cluster; floor the error at sqrt(p(1-p)/games)).
6. Failure 2: a sealed or frozen row entering a lesson (H-POOLED-1 spreads; old-map `dual` arms never read). Failure 3: luck read as a link's fault (an error is assigned to a link only when a field shows that link moved; the rest is `unexplained`).
7. Have: price, mid, stamps, Kalshi's settlement, a fraction = did not play, final scores on the box. Lack: who started, minutes at price time on game rows. Proxy: none; those links are written as one.

## The links and the field that shows each

| Link | Field | Read when | Otherwise |
|---|---|---|---|
| information | player row settled at a fraction (player did not play) | `leg.kind == "player"` and 0 < outcome < 1 | game rows: written with `game` as `information+game` |
| information (late) | the mid moved between the row and the last row before start | two or more pre-start rows of a ticker | not read |
| game | final score against the engine's mean margin / total (`draws.inputs_stamp`) | NBA stamps with `mean_margin_total` and a final score | written with `information` |
| price | outcome - our price, and against outcome - mid | every settled row with a price and a two-sided quote | counted, `no_price` / `no_quote` |
| choice | `arm` and `candidate_arms` (W180.6 decision path) | row has `arm` | `not read`; `dual` is never read |
| fill | no order stands behind a board row | never | `not read` (lane 183.6, `lessons/execution.jsonl`) |

The row judged is the FIRST pre-start row per (ticker, price version): what we said before the late news, so the later rows show the news.

## Cannot be separated
- Information and game on game lines: no row says who started or played.
- Bias and luck on one row or one night: only the average over games, with its error.
- Price version and slate: versions changed on 12-24, 12-25 and 12-26, so each version is its own nights.
- Band and horizon within a night: T1 and T2 rows of one game share one result.

## Built here
`attribution.py` (pure), `scripts/results_back.py`, `decision_trees/lessons/{game,information}.jsonl`, `tests/test_results_go_back.py`, a box job and its installer (not run), and `evidence/weekly.py` writing its look as count lessons plus one changed-since line.
