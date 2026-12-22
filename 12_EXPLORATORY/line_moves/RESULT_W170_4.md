# W170.4 DESK-MOVE: does a line move continue or reverse?

**EXPLORATORY.** Replay on archived top-of-book quotes, taker at the far touch, exact fee, held to settlement. Theoretical, not
execution evidence (GG-527). Games starting on or after 2026-11-12T00:25Z are sealed and not computed.

## Answer

- **Neither following nor fading a move pays, in this replay.** 0 of 372 follow cells beat riding after BH (q = 0.10). 1 of 372 fade
  cells does, and it still loses money. Routed: no move arm in these leaves. This closes this test only.
- 744 follow / fade cells: own net is clearly above zero in 4 and clearly below zero in 380. The 4 (MLB game total k8 more than 24 h
  out; NHL game total k4 and k8 at 6 to 24 h) do not beat riding (p 0.17 to 0.32).
- Pooled, both follow and fade are worse than riding at 15 min and 1 h for every move size.
- **141 no-bet survivors are a cost finding, not momentum or reversal:** buying the favourite at that snapshot loses the spread and fee.
  135 of them are 6 h or more before start. At spreads of 4¢ or less only 4 survive (NBA team total, MLB team total, MLB F5 run line,
  MLB F3, all 6 to 24 h).

Tables: `../research_desk/rounds/20261222_DESK-MOVE.md`.

## Mechanism (step 3)

| Survivor | Label |
|---|---|
| KXMLBF3 fade, k4 / 1h / 6-24h (+3.0¢ vs ride, own −5.6¢, 551 games) | Not classed. It loses less than riding in a wide book (median 8¢) and disappears at spreads of 4¢ or less. Not shown to be overreaction. |
| 141 no-bet cells | Entry cost. Not a news or overreaction claim. |

**No survivor could be tested against news.** The 170.3 event list (NHL, NBA, NFL) runs from 11-10 on, which is after the seal for all but
about two days, and no list covers MLB. No Muse snapshot time was matched. So "news continues" and "no news reverses" are both untested.

## Add-on (a): against the frozen timing cells

| Timing cell | Line-move cells that overlap | Same effect? |
|---|---|---|
| H-DESK-LATE-1: NBA team total (ride and fade) | 21 no-bet cells on NBA team total | **Yes for ride**: the price of entering early, which waiting reduces. The fade side of LATE-1 has no surviving move cell. |
| H-DESK-LATE-1: NFL team total ride | none | No overlap. |
| H-DESK-MID-1: NFL game total ride, more than 24 h to 6-24 h | 6 no-bet cells on NFL game total, all more than 24 h out (spread about 30¢) | **Yes**: same entry cost in the bucket MID-1 waits out of. |
| H-DESK-MID-1: NFL team total ride | none | No overlap. |
| H-DESK-LATE-MLB-1: MLB team total and run line | 14 team total and 1 spread no-bet cells | Yes, same entry cost. |

Does a move add to the timing effect? Waiting from 6-24 h to 0-2 h saves more after a 2-tick move than without one (outcome-free d):
NBA team total 2.0¢ vs 1.5¢, MLB F3 1.9 vs 1.3, MLB F5 run line 1.0 vs 0.5, MLB team total 0.8 vs 0.5. **That gap was not tested**, the two
groups are different snapshots, and both are positive. So waiting is the effect; a move may make it larger.

The one survivor that is not a timing effect is the MLB F3 fade (no timing cell covers F3, and it picks a side).

## Add-on (b): drafts

`PREREG_DRAFTS.md`, **not frozen**: H-MOVE-FADE-1 (the F3 fade; needs outcomes) and H-MOVE-WAIT-1 (the move cells outside the timing
tests, outcome-free d). Forward key `desk_move_read`, not wired.

## Methods

- **M5 paired replay** (`research_desk.replay`): all policies on the same snapshots. One opportunity per ticker x k x window x
  hours-to-start bucket, the first to qualify, using past snapshots only. The population is archived books, not router decisions, so the
  logging policy's selection does not choose it; game start times do (below).
- **M7 by horizon:** windows 15 min / 1 h / 6 h by hours-to-start bucket. Profit is net of the fee at the takeable price, not CLV.
- **M4:** BH q = 0.10 over every non-pooled candidate x cell as one family, 15-game minimum, 95% game-clustered bootstrap (rungs of one
  game are one cluster). Spread sensitivity rerun at 4¢. No forward e-value: nothing earned one.
- Cells were fixed by the block before results; pooled ALL rows are descriptive and outside BH.

## Literature (10-minute search)

No direct momentum-vs-reversal study on Kalshi sports or Betfair pre-match was found. Related:
[Moskowitz, Asset Pricing and Sports Betting](https://conference.nber.org/conf_papers/f92072/f92072.pdf) (sportsbook lines show
open-to-close momentum that the game result partly reverses);
[Angelini, De Angelis and Singleton](https://cris.unibo.it/retrieve/8c5e3d3d-d36f-4279-b566-da91767d1a5c/information_efficiency_angelini_de_angelis_singleton.pdf)
(Betfair pre-match football efficiency);
[an exchange odds-trend paper](https://arxiv.org/pdf/2211.06052);
[Bürgi, Deng and Whelan](https://www.ifo.de/en/cesifo/publications/2025/working-paper/makers-and-takers-economics-kalshi-prediction-market)
(favourite-longshot bias on Kalshi).

## Not verified

- The 169.5 prints were not found on the box, so resting fills, queue position and maker policies are untested.
- No depth or size: top of book only.
- The archive cadence is about 20 min: "15 min" means the previous snapshot, 12 to 25 min old. Faster moves are invisible.
- NFL, NBA and NHL games with no logged shadow row have no start time and are excluded. NBA is mostly game and team markets; props cover 7 games.
- One season each, mostly MLB (812 games against 107 NBA, 95 NHL, 87 NFL). Regime drift untested.

## Reproduce

`outcomes.py` (public settlement results) then `line_moves.py`, then `write_round.py`; `wait_after_move.py` for d.
Data is the box price archive and shadow ledgers, copied read-only. `--out` must be inside `12_EXPLORATORY/` (fence; e.g. `line_moves/out/`, not committed).
