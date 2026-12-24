# W176.1 SPEC: one live-state record from Kalshi (NFL, NBA, NHL)

**Last reviewed:** 2026-12-23 (W176.1). Shadow only, Kelly 0, no order path.

## Expert sheet
- Discipline: real-time sports data engineering at an in-play desk. Terms: provider time, fetch time, delay, stale, blind, price move.
- Method: poll Kalshi live data, keep provider time AND our fetch time, measure delay only live from our first sight of a play to the first 3c mid move. Rejected: delay from provider stamps alone (stamps are mixed `first_seen`/`provider`; one 10-04 game spans 44 minutes).
- Evidence: period scores equal nflverse / NBA schedule on >= 58 of 60 finished games; missing and unparsed plays counted; unknown shape fails closed.
- Reference class: exchange in-play feeds; suspend (here: do not price) on doubt. EXP048 Part B's 120 s replay lag.
- Most likely failures here: (1) a lagging `status` field read as truth; (2) a feed that answers with an old state (stale read as live); (3) 429 above ~1-2 calls a second.
- Have: score, clock, down/distance/possession, plays. Lack or unproven: live delay, five on floor, a frozen NBA total variance. Proxy: none invented; a missing input is null with a reason.
- Web search (<= 10 min): nothing better than the above found for measuring feed-vs-price delay; context only: https://developers.statsperform.com/low-latency-sports-data-for-in-play-markets , https://sbcnews.co.uk/latestnews/2026/05/20/cost-stream-delay-live-betting/

## Disclosure
One schema look (`/milestones` for three sports, ids and field names, no score computed) ran before this sheet was committed.

## The record (`LiveState`)
`sport, milestone_id, event_ticker, home, away` (Kalshi codes) · `status` in {pre, live, break, final} from LIVE DATA, never the milestone status · `period, secs_left_period, secs_left_reg` · `home_score, away_score, period_scores` · `possession` in {home, away, ""} · situation: NFL `down, distance, yards_to_endzone`; NHL `strength` · `on_floor_home, on_floor_away` (null unless the source states them) · `provider` · `provider_time` + `wall_clock_source` (null when the source has none) · `fetch_time` (ours).

## Stale and blind are different states (M12)
- **BLIND:** no usable state: request failed, HTTP error, unknown shape or provider, score or period missing. Row count: a counted reason, never a price.
- **STALE:** a parsed state we will not price: fetch older than 90 s, or `status=live` and the newest timed play older than 300 s (the `nfl_live_feed` rule). Counted by reason.
- No clock on plays (2025 NFL, all NHL): staleness by play time cannot be tested; the row carries `play_clock_usable=false` and only the fetch test applies.
- A game's clock is usable only if first-to-last play is 2 to 5 hours, never runs backwards, and no two consecutive plays are more than 45 minutes apart. The third test was added after the first run: finished games stamped `first_seen` pack most plays into under an hour and then jump hours, which passes a span-only test (SF at ATL 10-25: one 10,233 s jump).

## Shapes accepted at intake (M14; added as they were read)
- No provider name is accepted only for a pre-game or final state; a live state without one is BLIND.
- An empty clock on final or break is 0. Blank play rows are skipped and counted.
- Overtime periods numbered from 1 are renumbered to 5 and up; NBA overtime has `secs_left_reg=0`.

## Delay (measured only live)
`play provider_time` -> `first_seen` (our fetch that first shows the play) -> `first mid move >= 3c` on the winner market. Report feed delay (first_seen - provider_time, only where the stamp is `provider`) and price lead (price move - first_seen; negative = the price moved before we saw the play).

## Rows from this source
A new test. Never pooled with EXP-NFLINPLAY-001 / 002 / 003. NBA total rungs carry `p_yes=null` (`no_frozen_total_variance`): W103.3 froze a margin variance only (4.83).

## Consumers
- **NFL** (`PM_NFL_INPLAY_SOURCE=kalshi`, off): a new test, EXP-NFLINPLAY-004 (addendum draft). ARITH rows Q1-Q4 with the drive term from possession and yard line, T5 rows, and FLOW rows in mode `flow_input_logged`: the price equals ARITH and the row also carries `flow_*` (plays, yards and points by side over the last 300 s of game clock). The input is logged; nothing uses it and nothing is claimed.
- **NBA** (`run_nba_inplay_shadow.py`, `PM_NBA_INPLAY`, off): winner, spread and total rungs, at most one row a minute per rung; pre-game line from Kalshi's last pre-game spread and total mids; price from `quant/inplay_nba.py` (imported, unchanged); overtime and totals unpriced with a reason.

## What the replay cannot show
`replay.py` cannot measure delay, and the finished NFL play list has no yard line, so the drive term is off in replay (on live).
