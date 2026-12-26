# Every cost and fill number we own (W183.6, 2026-12-26)

| Wave | Measured | Markets | Real / demo | Number | Stands? |
|---|---|---|---|---|---|
| W106.2 | take cost, one way | game lines; props and team totals | real quotes (archive snapshots, calendar-day proxy) | 1.5-2.3c lines; 4-8c props/team totals; 10-27c half spread a day out | Replaced by W183.6 per kind (cents over mid, after fee): NBA/NFL game lines 2.4-2.9 (team totals NBA 4.7, NFL 1.7), NHL 1.9-2.2, NBA props 3.6-4.0, MLB 1.8-2.1. The 10-27c wide books are not costed here (spread > 20c dropped), not disproven |
| W106.2 | maker net per fill; 1-min markout | NFL/NBA/NHL, YES-only resting, pre-epoch | **demo** | -0.6c to -4.3c; -0.5c to -4.1c (13,164 fills) | Stands as a demo reading only. Not a cost |
| W164.5 | exec backfill | print series | real | built, no numbers | No number |
| W166.3 | arm cost table; demo fill rates by arm | 13,677 arm orders 11-06..12-19 | **demo** | table shipped with 0 rows; FADE rest 3.8%, MODEL_FADE 1.7%, MOMENTUM 7.6%, RIDE 2.2% | Table stays empty. Demo fill now by sport: NBA 5.8%, NHL 1.3%, NFL 25.4% (`demo_rest_fill`) |
| W156.1 | why demo fills | demo book vs production bid | **demo** | 85% of fills were taker; fills per 100 orders 12.1 -> ~1 from 12-02 | Stands (why demo fills are not real fills) |
| W172.2 | post at best bid, 30 min | GAME/TOTAL/TEAMTOTAL/PTS, 4 sports | real trades | join net per fill +0.6c best / -0.3c worst; post minus take +2.2c / +2.0c; 5-min markout after fill +0.4c / -0.5c | Stands. Source of `rest_fill` / `rest_cost`, now split by kind |
| W172.6 | exact fees | all series | schedule | maker fee on NBA/NFL/NHL game lines, 0.44c at 50c | Stands (`money.fee_rate`) |
| W173.4 | cost at 6 h; post-then-take | router picks, 906 intents | real quotes and trades | taking 1.96c over mid; saving +0.50c worst / +1.56c best; post 6 h fill 19-21% worst, 42-74% best | Stands for the router's picks at 6 h. Not the cost of an arbitrary strike. Its 19-21% fill is a 6 h rest; ours is 30 min |
| W174.1 | game-line arms at touch / resting / mid | NBA, MLB, NFL, 2,725 games | real quotes | taking about 2.5c; resting adds 0.50c (W173.4 average, not a fill model) | About 2.5c stands for NBA/NFL lines; NHL is lower. Its flat +0.50c for resting is replaced by fill x (mid net - rest cost) |

## Where they disagree (and what settles it)

1. Maker markout: W106.2 (demo) -0.5 to -4.1c against W172.2 (real) +0.4 to -0.5c. Different market: the demo number is not a real cost.
2. Taking cost on game lines: 1.5-2.3c (W106.2), 1.96c (W173.4), about 2.5c (W174.1). Different samples, hours and price mix; settled per kind by W183.6 on all two-sided strikes.
3. Fill rate: demo 2-8% per order (W166.3) against real-trade 30-min worst 2-25% and best 9-93% by kind (W172.2).
4. Fees: `kalshi_fees_w92.json` is dated and `costs.py` k007 overstates; `money.fee_rate` is the source.
