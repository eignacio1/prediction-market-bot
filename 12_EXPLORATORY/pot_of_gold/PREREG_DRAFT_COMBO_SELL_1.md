# PREREG DRAFT — H-COMBO-SELL-1 (NOT FROZEN, NOT REGISTERED; recommendation: park)

Written by W171.2 because its kill rule did not fire (`RESULT_W171_2.md` §6). Nothing accrues until someone freezes this.

**Hypothesis.** A seller who asks (product of leg mids) + 1c on 8+ leg own-game combos nets above zero per contract after the maker fee on
the trades that ask would have won.
- **Group (one):** KXMVE combos, 8+ legs, every leg a different event, all legs NBA / NFL / NHL, traded ≥1 h before the first leg.
- **Margin (one):** 1c. A trade is won only when ask ≤ traded price.
- **Quotes:** strict rule of `w171_2_pull.py` (every leg has a candle after the first minute of [t-10 min, t]; no leg wider than 10c).
- **Measure (one):** mean net per contract, 1 contract per combo, at settlement value (**scalar included**), maker fee `KXMVE`.
- **Population:** nights from the freeze date on. Every print in the same hourly windows, paginated to the end (W169.1 read one page).
  First print per ticker.
- **Interval:** night-clustered 90% bootstrap, seed 171.

**Size and what it can detect** (80% power, one-sided 5%, trades treated as independent; night clustering makes it worse). Per-trade SD is
0.25 to 0.43 in the backfill.

| trades won | detectable net |
|---|---|
| 1,000 | 2.0c to 3.4c |
| 10,000 | 0.6c to 1.1c |

The margin less fee is under 1c, so 1,000 cannot detect the edge being claimed. Rate: 7 won per 45 nights at one page per window; with full
pagination, about 9 a night IF a full window holds about 59 times as many as one page (measured on one 5-minute window, 11-07, for trades,
not for this group). That is ~110 nights to 1,000 and ~1,100 nights to 10,000. The rate has to be measured before any freeze.

**Look.** One look, no interim reads: at 1,000 won trades and not before 2027-04-15; if not reached, one read on 2027-06-30 at whatever n,
labelled underpowered.
**Kill line.** Lower bound ≤ 0 at the look → hypothesis closed (H-COMBO-SELL-1, parked for R&D).
**Modal outcome (registered guess).** Lower bound ≤ 0.
**Passing would license** a second, demo-only test of whether the quotes are actually accepted. No capital, Kelly 0.

**Before freezing, settle:** (a) the measured won-trade rate under full pagination; (b) pull cost (about one candle call per own-game combo);
(c) whether a wider group is worth it: the carried quote rule, which a live seller would also see, loses in the backfill.
