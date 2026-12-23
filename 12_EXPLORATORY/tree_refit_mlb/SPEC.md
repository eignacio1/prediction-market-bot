# W173.3 SPEC: the MLB engine and tree against Kalshi's 2026 prices (EXPLORATORY)
**Last reviewed:** 2026-12-22. Committed before any price is joined to an outcome.

## Expert sheet
1. **Discipline:** baseball market modelling (forecast scoring and market-efficiency testing). Rejects on sight: lineups the price had not seen; correction fit on judge games.
2. **Terms:** encompassing = does the engine add anything once the price is in; price move = mid at the last quote less mid earlier; net = after spread and full fee.
3. **Method:** encompassing logit on the price, plus net of MODEL FADE. **Rejected:** engine-vs-mid Brier or log loss alone (says who is closer, not whether the engine adds or pays).
4. **Evidence:** one look, held out by date, 90% game-clustered interval, detectable effect stated first. **Reference:** the Kalshi mid at the same time.
5. **Likely failures here:** lineup leak (6 h, 24 h); eight contracts of one game treated as independent; a level bias (totals 7 points low) read as a signal or hiding one.
6. **Data:** have hourly bid / ask candles, results, 2,000-draw engine. Lack lineup post times and book depth. Proxy: lineups public from about 2 h.
7. **Search (Fair-Shiller / Chong-Hendry encompassing is the standard; nothing better found, nothing MLB-on-Kalshi):**
   https://ideas.repec.org/a/eee/intfor/v26yi3p606-621.html ; https://arxiv.org/abs/2604.17194 ; https://nfldraftbuzz.com/article/8461-When-an-NFL-Betting-Model-Disagrees-With-the-Market-Start-With-Why (check injury / lineup timing first).

## Games and contracts
- Regular season 2026 (store: 2026-03-25 to 09-27) with a Kalshi market and an engine row. **Fit:** game date <= 07-15. **Judge:** after.
- Draw: six strata (Mar+Apr, May, Jun, Jul, Aug, Sep), 73 games each, seed 1733, pulled round-robin so a truncated pull stays even.
- Eight contracts a game, at FIXED strikes: total over 7.5 / 8.5 / 9.5, each team total over 3.5, each side wins by over 1.5, home team wins.
  `volume_fp` is not used to pick rungs: lifetime volume includes in-game trading and so depends on how the game went.
- Start = the ticker's Eastern date and time. Unmatched games are dropped and counted.
  **Amended before any scoring:** every doubleheader game is dropped. The settlement check showed `game_pk` order is not play order and the
  store has no start time, so a G1 / G2 ticker cannot be joined without using the result.
- Quotes: hourly candle closing at or before 24 h, 6 h, 2 h, and the last one before start, at most 3 h stale, two-sided and uncrossed.
- Outcome: Kalshi's `result`. Fee: today's full taker fee, `money.fee(series, price, 100, at=now)/100`.

## Engine
W160.3 `base` config, cached 2,000 draws a game (not rerun). **Correction:** one logit shift per family (total, team total, run line,
winner), fit by log loss on EVERY fit-period store game at the same strikes (Statcast outcomes, no price), then frozen. Raw and corrected
are both reported. **Known leak:** the engine uses as-played lineups and starters. They are public near 2 h and not at 24 h or 6 h.

## Test (a): MODEL FADE, pooled
At the last quote (lineups public there): on each contract take the side where corrected p - price - fee > 0. Game value = mean net of the
contracts taken. One look on judge games, 90% game bootstrap.

## Does the engine know anything? (secondary, stated now)
1. Slope of (mid_last - mid_6h) on (p - mid_6h), game-clustered; the same from 2 h to last as the lineup-public control.
2. outcome ~ a + b*logit(mid) + c*(logit p - logit mid), fit on fit games at the last quote; judge-game log loss against the same model
   with c = 0. The engine knows something the price does not only if c > 0 and the judge log loss falls with an interval below zero.

## Test (b): the routed tree
- Row = contract x time. Leaf = market type | favoured price (50-65, 65-80, 80-85, 85-92, 92-98c) | time | spread (<= 3c, wider) | move
  (the serving map's: YES mid change since the previous time, flat under 0.5c). Favoured price >= 98c is dropped. Volume is not a split.
- Arms: RIDE, FADE, FOLLOW the last move, MODEL (engine side when it clears cost; 2 h and last only, because of the leak), NO BET.
- Partial pooling down the chain price -> +market -> +time -> +spread -> +move (method-of-moments between-child variance, game-clustered
  errors). A leaf takes the arm with the highest pooled lower one-sided 80% bound, only if it is above zero.
- One primary test: net per routed contract on judge games, 90% game-clustered, one look. Then the paired difference against the serving
  `leaf_map.json` on the same rows (net per opportunity, no bet = 0; 24 h = T1, 6 h = T2, 2 h and last = T3), then leaves with BH q 0.10.
  The serving map was fit on 2026 rows, so it is not held out here.

## Smallest detectable effect, before looking
About 437 games, about 185 judge. Per-game sd of net across up to eight correlated contracts is about 0.28 to 0.35 (contract sd 0.48,
within-game correlation 0.25 to 0.5). One-sided 0.05, 80% power: **about 5 to 6c a contract** for (a) and (b). Anything smaller cannot be
seen here. The fit-sample figure is recorded in the frozen fit file before the judge look.

L01, L02, R03, R04 were found on 2026 data: described only, never confirmed here. `kalshi_fees_w92.json` is never selected.

## Amendment 1 (window add-in, SW-12; committed before any judge score)
**State when written:** no judge outcome had been scored against a price or an engine number. A code test had joined results to the
partial pull in a scratch file and **shuffled them before computing anything**; the settlement check printed ticker, result and box
score for ten contracts (no price, no engine number).
- **600 added judge games** (after 07-15), seed 1733, drawn from matched non-doubleheader games not in the original draw. Two contracts
  each: total over 8.5 and home team wins. Separate cap of 1,200 calls, one a second, after the main pull.
- **Test (a)** stays one pooled look, clustered by game, over original plus added. The original draw alone is printed as a description.
- **The two engine questions** (price move, encompassing) use the same pooled judge games, original alone printed beside. Corrections and
  the encompassing coefficients are still fit on fit games only. The price-move slope is read on judge games.
- **Test (b), the tree**, keeps the original games and eight contracts, as do the serving-map comparison and the described tables.
- **Smallest detectable effect, test (a):** about 785 judge games (185 + 600), per-game sd about 0.38: **about 3.4c a contract** (was 5
  to 6c). The added games carry two contracts, so the pooled sample leans to totals and the winner; families are printed separately.

## Amendment 2 (expert review; committed before fit and before any judge outcome or price-move number was read)
- **Rejected first:** the 6 h to last slope. The engine holds as-played lineups and the 6 h price does not, so a positive slope can be lineup news alone.
- **Fix:** the price-move reading that counts is **2 h to last**. The 6 h and 24 h slopes are printed and labelled lineup-contaminated: they are not evidence that
  the engine knows something. A slope at or below zero there still counts against it, since the leak favours the engine.
- The last quote's age is now recorded and reported, because a stale "last" price could predate the lineups.
- Remaining limit: the lineup post time is not in the data, so "public at 2 h" is an assumption.
