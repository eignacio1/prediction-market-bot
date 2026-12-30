# W185.1 SPEC — resting NO on NBA player unders, tested on new games

## Expert sheet
- Discipline: execution / market making (posted-price evaluation, forward shadow). Terms: per order sent, trade-through fill, adverse selection, clustered error, sequential look.
- Method: declare each order before the game from the quote we read, score it next morning on trade prints; mean per order sent, error clustered by night, one-sided 10%. Rejected: a queue-position fill model (hftbacktest) — we have no depth history, so it would be invented.
- Evidence standard: a print strictly through our price after placement; a touch is reported, never judged; the number of nights is fixed before the first row.
- Reference class: a forward paper test of a quoting rule whose effect was picked on the data it will be compared with; expect shrinkage (plan on less than +1.88c).
- Failure modes here: (1) an order written after the fact or at a minute the server never looks; (2) many orders a player (every strike, every hour) scored as one rule; (3) stopping or re-slicing after a good first fortnight.
- Data have: live bid / ask / top-of-book size, Kalshi trade prints, settlement. Lack: queue position, our own market impact. Proxy: trade-through = worst place in line.
- Sources: https://hftbacktest.readthedocs.io/en/latest/order_fill.html · https://arxiv.org/pdf/2409.12721 (fills cluster in adverse moves; backtests that fill on touch are optimistic). Nothing better found for pre-registering a quoting rule.

## What is saved at the minute of the order (one line per order, `exp_output/PREGAME_SHADOW_NBAREST/orders.jsonl`, append only)
`run_id, ts_utc, quote_ts_utc, ticker, event_ticker, game_date, player, stat, strike, mean_before, games_before, judged, side=NO, price, yes_bid, yes_ask, spread, book_yes_bid_size, book_yes_ask_size, our_p_yes, tip_utc, tip_source, place_ts, cancel_ts, rule_version, code_sha, orders=false, kelly_fraction=0`.
`our_p_yes` is the EXP-047 engine's number, kept for 185.2; the rule does not read it. `rule_version` is a hash of the rule's constants; a changed constant is a new test.

## The rule (one version; the pre-registration is the binding text)
`05_RESEARCH_EXPERIMENTS/EXP_NBAREST_001.md`.

## Versions tried and not judged
Rebounds and assists (declared and scored the same way, reported only). "Pulled at the first injury-report change" (reported beside, never judged). Touch fills (reported beside).
