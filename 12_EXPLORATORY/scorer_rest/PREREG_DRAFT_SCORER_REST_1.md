# H-SCORER-REST-1 — DRAFT pre-registration (not frozen; the window or the operator freezes it)

Written 2026-12-23 after the W175.4 replay. No row of the test population exists yet. Challenger, demo orders only, Kelly 0.

## Question (one)

Does a resting $1 YES bid on a cheap anytime scorer, posted 6 h before the start and filled at the WORST place in line on the real
exchange, return more than zero per filled contract after the maker fee?

- Population: `logs/scorer_rest/twin.jsonl` rows (NHL goal 1+, NFL touchdown 1+, mid 3c to 20c at post time, bid + 1c or the bid on a
  1c spread) for games starting after the freeze. Rule and code as in `SPEC.md`; any change to either restarts the count.
- Measure: `net_if_filled` = settlement - price - maker fee, over rows with `worst_filled`. A non-0/1 settlement (player did not
  play) is kept at its value: it is what the bid would have been paid.
- Interval: game-clustered; both sports pooled. Demo fills are not the measure.
- Beside it, never the verdict: best place, each sport, 1c-spread group, unfilled bids, filled minus unfilled, markouts.

## Sample, looks, date

From the replay (720 bids, 136 games): worst-place fill share 12.9% (NHL 8.1%, NFL 15.9%), best 25.7%; clustered standard error
2.99c at 93 filled, so 80% power (two-sided 5%) for 8.4c there and for **5c at about 262 filled bids (about 2,000 bids)**.
A 3c gain would need about 730 filled bids (about 5,600 bids) and will not be reached this season: the test can catch a loss or a
large gain, not the hoped-for 3 to 4c.

- Looks (O'Brien-Fleming, 2 looks): look 1 at 130 worst-filled bids, z 2.80; look 2 at 262, z 1.98. Each on the first Tuesday 10:00Z
  on or after the count is reached.
- Expected (assumes install by 12-31; the replay's bids per game, lower than a full card because it probed 10 players a game):
  look 1 about mid-February 2027, look 2 about late March 2027. Latest 2027-04-15; fewer than 262 then = UNDECIDED.
- Verdict: below the lower boundary = "resting YES on cheap scorers routed to no bet; hypothesis closed (H-SCORER-REST-1, parked for
  R&D)", stream off. Above the upper = candidate routing leaf (own pre-registration for any stake). Neither = UNDECIDED, not "stop".
- Modal outcome: no crossing.

## Worst night, $1 a contract

- Capped: the stream stops at $400 of orders a day and $25 a game, so a night cannot lose more than $400 (demo money).
- Without the caps: the loss is every stake placed, $1 x eligible contracts (a 16-game card at 12 each = about $190).
- From the replay's games resampled into 16-game nights (10 players probed a game, worst-place fills): 1-in-100 night -$12.8,
  average of the worst 1% -$14.5. One game's worst was -$3.9.
