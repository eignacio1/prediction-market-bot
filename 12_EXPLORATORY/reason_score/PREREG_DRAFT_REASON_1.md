# H-REASON-1 — DRAFT, not frozen. Nothing is ordered.

**Recommendation: do not freeze this.** The same score lost on history (RESULT_W177_2.md): top third minus bottom third -3.97c,
and the draft rule below, replayed on 1,006 past games, lost 7.9c a contract. It is written so the question exists if the reasons change.

- **Question (one):** does a flat $1 order on the side the reason score picks, on NBA games, keep money after price and fee?
- **Population (one):** NBA 2026-27 games tipping after the freeze. Winner, spread, total and team total contracts, read 60 minutes before
  the tip. One contract per game: the row with the largest |score| among those where the rule acts (at least 2 reason groups for, against
  at most half of for, the price after the score clears ask plus fee). Side and price from that row.
- **Weights:** `decision_trees/reason_weights.json` at the freeze commit, hash written here. No refit before the look.
- **Primary:** mean of (settled − price paid − fee) per filled contract, 2,000 game resamples, one-sided 95%. Pass: lower end above 0.
- **One look:** at 363 filled orders, or on 2027-12-31 with what there is (stated as short of power). No look before.
- **Games needed:** the rule acted on 271 of 1,006 past games (0.27); spread per contract 46c. 363 orders detects +6c with 80% power and
  needs about 1,350 games: the rest of this season gives about 200 orders, so the look lands in the 2027-28 season. +3c would need
  1,450 orders, about 5,400 games.
- **Stop rule:** the kill switch, or cumulative demo loss of $60 (see note). A stop
  ends the test unjudged. Upper end below 0 at the look: "H-REASON-1 hypothesis closed, parked for R&D".
- **Orders:** flat $1, demo only, `kelly_fraction` 0, `source="reason_v1"`, its own book `REASON_ARM_ORDERS`, its own log
  `logs/reason_arm_orders/orders.jsonl`, its own named test `H-REASON-1` in the order permit. Never counted in H-ENGINE-ORDERS-1 (paused,
  draft not frozen). Skips a market another demo stream already holds.
- **Fills:** the look reports filled and unfilled separately; a resting fill that skips winners is a result, not noise.

## Gates before the first order (none is built)
1. A live facts feed: player box and official injury report as of the row's time. Without it a live row knows only the line move, the
   book width and (where logged) the engine price, so the score is not this score.
2. An order runner for this source and its permit entry; an install is approved by name.
3. An override for `held_out_passes: false`, which today keeps every row at NO_BET. That is the operator's call and is the freeze itself.
4. The score reads no settled field.

Note on the $60: one $1 order at a price near 41c has a standard deviation near $1.13 of profit, so 363 orders have about $22; $60 is
about 2.7 of those and bounds the demo cash, it is not a judgment on the signal.
