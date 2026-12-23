# W175.4 RESULT: cheap scorer bids do fill sometimes; net on the filled ones is about zero, and not answered

EXPLORATORY. 2026-12-23. Spec and expert sheet: `SPEC.md`. Numbers: `results.json`, `rows.csv` (`replay.py pull`, `replay.py score`).

## The replay (public quotes and trades, finished games before 2026-11-01)

183 games drawn by seed 20261223 (92 NHL, 91 NFL), 1,829 players probed, 2,767 of 3,000 calls. 565 had no quote 6 h out, 511 were
outside 3c to 20c, 33 had a non-0/1 settlement, **720 bids** on 136 games (NHL 273 on 45, NFL 447 on 91). Net is per filled
contract after the maker fee; 90% game-cluster bootstrap.

| Group | Place | Filled / bids | Fill share | Net on filled | Net on unfilled |
|---|---|---|---|---|---|
| Pooled (primary: worst) | worst | 93 / 720 | 12.9% | **-0.5c [-5.3, +4.4]** | +4.3c [+2.2, +6.4] |
| Pooled | best | 185 / 720 | 25.7% | **+2.4c [-1.2, +6.0]** | +4.1c [+1.9, +6.4] |
| NHL | worst | 22 / 273 | 8.1% | 0.0c [-10.2, +11.9] | +4.9c [+1.8, +8.0] |
| NHL | best | 32 / 273 | 11.7% | +6.5c [-3.1, +17.3] | +4.2c [+1.1, +7.4] |
| NFL | worst | 71 / 447 | 15.9% | -0.6c [-5.7, +4.7] | +4.0c [+1.2, +6.8] |
| NFL | best | 153 / 447 | 34.2% | +1.5c [-2.2, +5.1] | +4.1c [+0.9, +7.4] |
| 1c spread (join the bid) | worst | 36 / 228 | 15.8% | -2.5c [-9.3, +5.2] | +2.3c [-1.5, +6.5] |
| 1c spread | best | 112 / 228 | 49.1% | +4.6c [+0.1, +9.6] (one of many cuts; not a finding) | -1.5c [-5.4, +2.8] |
| Bid + 1c | worst | 57 / 492 | 11.6% | +0.8c [-5.6, +7.9] | +5.2c [+2.7, +7.9] |

- **Verdict by the rule fixed before the pull: not answered** (the primary interval spans zero). Not "stop".
- **Smallest gain or loss it could detect** (80% power) at the fill share found: 8.4c at worst place, 6.0c at best.
- **The fills are worse than the misses.** Filled minus unfilled, worst place: -4.8c [-9.9, +0.9]; best: -1.7c [-5.8, +2.5]
  (interval added after the scoring). Markouts at worst place are below zero at 1, 5 and 30 min (-0.5c, -0.4c, -0.3c; intervals
  below zero). That is the adverse selection W172.2 saw. The fills are not only losers: filled bids won 10.8% at a mean price of 11.2c.
- **W174.2's "bid plus 1c would have made 2.95c if every bid filled"**: here every-bid-filled is +3.7c [+1.8, +5.6] and the money is
  in the bids that did not fill. Counting posted bids as filled would have shown a gain that is not there.
- Without the three best games: worst -3.4c, best +0.2c.
- Taking at the ask 6 h out instead: -1.1c [-3.0, +0.7].
- Filled bids where the prints covered our whole $1 size: 78% (worst), 82% (best).
- With the 33 non-0/1 settlements added back (753 bids): worst -0.2c [-4.5, +4.5], best +2.4c [-1.0, +5.7]. Same answer.
- Weighted by $1 orders instead of per contract (cheaper contracts buy more) the worst-place fills sum positive. That weighting was
  not chosen beforehand and is not used.

## The stream

`decision_trees/scorer_rest_orders.py`, `scripts/run_scorer_rest_orders.py`, `scripts/scorer_rest_install.py`, `deploy/cron.scorer_rest`,
switch `PM_SCORER_REST` (default OFF), 16 tests pass. Demo host only, $1, caps $25 a game and $400 a day, own log, cancels what it left
resting after a restart. The real-market twin runs in the same runner (`twin.jsonl`).

Dry run on a saved list of open markets (`dryrun/open_markets.json`, 2026-12-23T20:15Z, 618 NFL contracts): every contract accounted.
At the real time: 339 not a 1+ scorer, 279 too early. With the clock set to 2026-12-27T12:02Z: 64 would post, 39 outside 3c to 20c,
119 past the post window, 339 not a 1+ scorer, 57 too early.

## Recommendation: install, to measure

The replay does not show the bids lose, so the block's stop rule is not met. It does not show they earn: expect about zero. Install is
worth it only as the measurement in `PREREG_DRAFT_SCORER_REST_1.md` (5c detectable about late March 2027). Needs: the operator's
approval of `scorer_rest_install` by name, the window's ruling on the ADR-0072 addendum draft, then the switch.

## Not verified

- No order was ever sent or cancelled: the demo checks (order list, listing, cash, demo book, submit, cancel) ran against fakes only.
- The dry run had no open NHL goal market (holiday gap), so the NHL path ran in tests and the replay only.
- The replay uses the lead's own games (seeded draw of them), so it is not a second, independent look at the lead.
- Queue place is bounded, not known; our own order's effect on the book is not modelled; $1 orders only.
- The replay probed 10 players a game; the live stream takes every listed player, so its mix may differ.
- A kill-switch halt stops new posts but does not cancel resting ones (ruling asked in the addendum draft).
