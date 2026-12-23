# W174.3 SPEC: exclusive boards (first touchdown, first goal). Written before any code or pull.

## Expert sheet
- **Discipline:** market microstructure and exclusive-outcome bookmaking (M3, M6, M7, M4). **Terms:** board = one event's lines; overround = sum of asks - 1; underround of bids = sum of bids - 1; dollars sold = price x contracts filled.
- **Method:** settle real pre-game prints and a resting-offer replay with best / worst queue place, clustered by board. **Rejected:** de-vigging the board (normalise / power / Shin) and calling ask minus fair the profit: it assumes a sale nobody made.
- **Evidence standard:** net per dollar sold on judge boards after the fee, 90% board-clustered, above zero under the WORST queue place. **Reference class:** retail longshot money on many-outcome boards.
- **Three failure modes here:** (1) quotes from different moments making bids add past $1; (2) the fills are not the board: a seller is filled on a few lines, mostly the ones turning true, and holds no hedge; (3) a line that pays outside "one winner" (did-not-play settlement, co-scorers, missing line).
- **Data:** have hourly bid / ask, every print, settled values. **Lack:** book depth and queue position (proxied by the two bounds).
- **Search (12-23):** Saguillo et al. price Polymarket sum-to-one arbitrage from executed trades (https://arxiv.org/abs/2508.03474); de-vig methods differ and only data picks one (https://arxiv.org/pdf/2604.17194). Nothing better than print settlement with queue bounds was found for this question.

## Fixed rules
- **Universe:** finished KXNFLFIRSTTD and KXNHLFIRSTGOAL boards with game start before 2026-11-01. Start: nflverse kickoff (US/Eastern) / NHL official start. No start: dropped and counted.
- **Draw (seed 1743):** 70 per sport, evenly by month, random order inside month; a seeded coin halves each sport into fit and judge. Pull order alternates sport and month so a stopped pull stays balanced.
- **Pull:** one request a second, cap 3,600 calls, resumable. Per line: hourly candles from 24 h before start to start; trades (to start) only if the candles show any pre-game volume. If the cap is hit first, score the boards completed and say so. No market is ever picked by volume or result.
- **Exclusivity:** on EVERY listed finished board (not just the draw): number of lines with settlement value > 0 and the sum of settlement values; plus the rules text.
- **Sums:** at 6 h, 2 h and the last hour before start, bids and asks added over every line on the board, each from the last candle at or before that hour, at most 6 h old. A line with no bid adds 0 to bids; a board with any line lacking an ask is flagged and left out of the ask sum.
- **Risk-free sale:** sum over lines of (bid - taker fee) > $1 at one hour. "Same hour" (every quoted bid from that hour's candle) is reported apart from carried-forward. Size: the smallest number of contracts sold into the bid-or-worse across the quoted lines within that hour; candles carry no depth.
- **PRIMARY:** at 2 h before start, rest a YES offer at the best ask on every line with an ask, 100 contracts a line, until start. Filled only by taker-YES prints after the post: **worst** = contracts printed strictly above our price, **best** = at or above. Maker fee from `money.fee`. Net / dollars sold, pooled over judge boards of both sports, 90% board-clustered.
- **Secondary (described, no verdict):** the same posted at 6 h; offer one cent under the best ask; by sport; by price (under 5, 5-10, 10-20, 20c+); fit boards; the whole-flow view (seller of every pre-game taker-YES print) and what YES buyers paid against what settled, by price and time; dollars per game night.
- **Season boards:** live quotes and touch size only; no outcome read.
- **Seals:** no game on or after 2026-11-01 is scored.
