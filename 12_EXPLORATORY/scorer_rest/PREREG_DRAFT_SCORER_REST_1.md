# H-SCORER-REST-1 — DRAFT pre-registration, re-drafted 2026-12-23 (W176.5) on give-up + gap (not frozen; the window or the operator freezes it)

Replaces the W175.4 draft (net to settlement on filled bids: ±5c on 93 fills, answer in late March). No row of the test population has
been pulled or scored. Challenger, Kelly 0. **It needs no order and no install:** it reads public quotes, prints and settlements.

## Question (one)

On games the lead never read, is give-up plus gap above zero for a $1 YES bid on a cheap anytime scorer, posted 6 h before the start,
no pull rule, filled at the worst place in line?

## Measure

- Population: every NHL goal 1+ and NFL touchdown 1+ game with a start from **2026-11-01** on, taken in start order, until **850 games**
  have at least one eligible bid. No game in `scorer_props/rows.csv` or `scorer_rest/bids_w176_5.csv` counts. Bid rule, eligibility (mid 3c
  to 20c at start − 6 h), fills and "last mid" exactly as in `SPEC.md`, W176.5; any change restarts the count. Every listed contract is
  read, never a selection by volume or result.
- **Give-up (G):** last mid before the start − our price − maker fee, mean over bids filled at the worst place.
- **Gap (D):** settled − last mid over ALL eligible bids, filled or not; tiers 3-10c and 10-20c, weighted as the fills are.
- **Primary:** S = G + D. 90% interval by bootstrap over games, both terms resampled together. NHL and NFL pooled.
- Beside it, never the verdict: D alone, each sport, best place, unfilled, net to settlement on the fills, worst night.
- Non-binary settlements and bids with no last mid are excluded and counted.

## One look

At 850 games, on the first Tuesday 10:00Z after. No earlier read of D or S on these games.

- **Pass:** lower end of S > 0 AND lower end of D > 0 → the window asks the operator to approve the stream's install (demo), with S as the
  number. Not a capital step.
- **No bet:** upper end of S < 0 → "resting YES on cheap scorers routed to no bet; hypothesis closed (H-SCORER-REST-1, parked for R&D)".
- **Otherwise:** UNDECIDED; stream stays OFF.
- **Modal outcome:** UNDECIDED (the W176.5 new rows gave D = -2.7c ± 4.9c, the all-rows NHL+NFL figure +2.1c ± 1.7c).

## Size and date

W176.5: D has a half-width of 1.7c at 619 games, so at 850 games its standard error is about 0.9c and the one look has 80% power
(one-sided 5%) for a gap of about 2.2c. Estimate, not measured: games from 2026-11-01 arrive at roughly 7 NHL a day plus the NFL card,
so 850 finished games about mid-February 2027. Latest 2027-04-15; fewer then = read what there is, same verdict rule. Cost: public calls
only, several thousand over separate runs.

## Worst night, $1 a contract (if installed)

- Capped: $400 of orders a day and $25 a game, so a night cannot lose more than $400 (demo money).
- From W176.5's NHL+NFL games resampled into 16-game nights, worst-place fills: 1-in-100 night -$15.4, average of the worst 1% -$16.8.
  Worst single game -$3.9.
