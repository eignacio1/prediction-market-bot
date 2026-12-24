# W175.4 SPEC: do cheap scorer bids fill, and do they fill only when wrong?

Written 2026-12-23 before any code or pull. Challenger. Demo orders only, Kelly 0. Block: W175.4. Lead: `12_EXPLORATORY/scorer_props/RESULT_W174_2.md`.

## Expert sheet

1. Discipline: passive execution in a thin retail binary; adverse selection (Glosten-Milgrom); METHODS M3, M4, M8, M7.
2. Terms: best place = first NO-taker print at or below our bid fills us; worst place = only a print strictly below it does. Net = settle - bid - maker fee, per contract. Markout = mid 1/5/30 min after the fill minus our bid.
3. Method: trade-print replay with both queue bounds, game-cluster bootstrap. Rejected: queue-position simulation from book depth (no historical depth; [PredictionMarketBench](https://arxiv.org/html/2602.00133) needs it).
4. Evidence: filled-only net with its interval and fill share, unfilled and take-at-ask beside it. A posted bid is never counted as filled.
5. Reference class: Kalshi makers earn more than takers on YES overbetting, but single-name markets carry larger informed impact ([Bartlett & O'Hara](https://law.stanford.edu/publications/adverse-selection-in-prediction-markets-evidence-from-kalshi/), [NBER copy](https://conference.nber.org/conf_papers/f243677.pdf)). W172.2: posted bids earned ~0, picked off from the back.
6. Failures: (a) fills come when a lineup or injury kills the player, so filled loses while unfilled wins; (b) the same games produced the lead, so a gain repeats it rather than confirms it; (c) demo fills read as real money (GG-2073).
7. Have: minute quotes, trade prints, settlements, NHL store and nflverse starts. Lack: queue position, our own market impact. Proxy: the two bounds.

## Fixed rule (not tuned after the pull)

- Contracts: NHL goal 1+ (`KXNHLGOAL`, floor 0.5) and NFL touchdown 1+ (`KXNFLANYTD`, `KXNFLTD`; "no touchdown" and defense rows excluded). YES.
- T0 = start - 6 h. Mid at T0 = last minute quote at or before T0, no older than 1 h, 0 < bid < ask < 1. Keep 3c <= mid <= 20c.
- Price: bid + 1c; bid itself when the spread at T0 is 1c or less (reported apart).
- Rest from T0 to start - 5 min. $1, one order per contract.
- "At most the listed players per game" is read as: one order for each listed player that passes the price rule, and no one else.

## Replay

- Universe: the games in `scorer_props/rows.csv` (all before 2026-11-01). Seed 20261223 shuffles games; sports alternate.
- Each game: list every market of the event, shuffle players by the seed, probe at most 10. rows.csv's players are not reused (chosen on 1 h quotes).
- Candles: start - 7 h to start, 1 call. Trades: T0 to start - 5 min, only for eligible contracts.
- Cap 3,000 calls, 1 a second, resumable; endpoints as `posted_price/pull.py` (historical paths). No key.
- A contract without a 0/1 settlement is counted and dropped.

## Scoring (decided now)

- Primary: both sports pooled, WORST place, net per filled contract, filled bids only, 90% game-cluster bootstrap (`quant/inference.cluster_bootstrap`). One binary-fill row per bid; the share of fills with printed size >= our size is reported.
- Beside it: best place; each sport; 1c-spread group; unfilled bids' net; filled minus unfilled; take-at-ask-at-T0 control; markouts 1/5/30 min.
- Detectable effect at 80% power, two-sided 5%, from the clustered standard error at the fill share found.
- Verdict: interval wholly below zero = **stop**. Spanning zero = **not answered** (install to measure). Wholly above zero = still a candidate, same games as the lead (install).

## Stream (`scorer_rest_orders.py`, switch `PM_SCORER_REST`, default OFF)

- Demo host only; kill switch; one log line per contract per decision with its skip reason; own log `logs/scorer_rest/orders.jsonl`.
- Start time: Kalshi `/milestones` `start_date` for the event (official scheduled start). No milestone = skip `no_start_time`; `occurrence_datetime` is about game end and is not used.
- Price from the production book. Posts once, when start - now is in (5 h 45 m, 6 h]; cancels when now >= start - 5 min (cron every 5 min cancels from start - 10 min).
- Skips a contract another order already exists on. Intent is logged with a deterministic client order id before submit; a restart lists resting orders and cancels its own by that id.
- Real-market twin: for every contract that passed the price rule (also ones demo could not take), public prints decide best and worst fill. That is the test's measure, not the demo fill.

---

# W176.5: give-up, gap, and a bid that leaves (committed 2026-12-23, before any new pull or score)

## Expert sheet

1. Discipline: passive execution on thin binaries; adverse selection (M3), longshot (M6), one primary (M4), worst night (M8).
2. Terms: give-up = last mid before start − our price − maker fee; gap = settled value − that mid; worst place = a print strictly below our price.
3. Method: split the net into give-up (small swing) + gap. Rejected: net to settlement on the fills (±5c on 93 fills, answer in late March).
4. Evidence: 90% game-clustered bootstrap; rule chosen on the 136 old games by one number, judged once on new games.
5. Reference class: maker returns on Kalshi longshots; single-name markets carry more informed flow (Bartlett & O'Hara, https://law.stanford.edu/publications/adverse-selection-in-prediction-markets-evidence-from-kalshi/). 12-23 search: no published pull rule found.
6. Failure modes: (a) a pull rule that "wins" by never filling; (b) reading quotes the 5-minute runner would not yet have; (c) a gap borrowed from the games that made the lead.
7. Have: minute candles, public prints, settled values. Lack: book depth, queue place (GG-2073), lineup-news timestamps. Proxy: best/worst queue bounds; quote moves stand in for news.

## Fixed

- **Bids:** as W175.4 (price rule, mid 3c to 20c at start − 6 h, $1, rest to start − 5 min). Old = its 720 bids on 136 games.
- **New bids:** (a) NHL/NFL scorer contracts not in `scorer_props/rows.csv` and not probed by W175.4, in games W175.4 did not draw; (b) NBA
  KXNBAPTS and KXNBA3PT rungs, 2025-26, games before 2026-11-01. Both drawn by seed 1765; volume and result never read for selection.
  NBA starts from `/milestones`. Bid counts are printed before any score. All calls together at most 1,300.
- **Last mid before start:** last minute quote ending at or before the start, at most 1 h old, 0 < bid < ask < 1. None = row dropped, counted.
- **PRIMARY:** give-up per filled bid, worst place, mean with 90% game-clustered interval. Best place, unfilled, by sport and tier beside it.
- **Gap:** settled − last mid, tiers 3-10c and 10-20c by sport. All rows = `scorer_props` rows with mid 3c to 20c (its quote) plus new rows.
  New rows apart. The verdict's gap is all NHL+NFL rows, tiers weighted as the fills are; NBA uses its own rows.

## The three pull rules (no others)

Each is checked every 5 minutes after posting, on the quote at that time; a print at or before the check still fills; after it nothing does.

- **R1 two hours out:** cancel at start − 2 h.
- **R2 step down:** if the rule's price for the current quote is below the resting price, move the bid down to it (never up).
- **R3 the others fall:** cancel when the mean mid of the other scorer contracts of the same game (those quoted at posting and now; NBA: same
  series) is 1c or more below its value at posting.

**Choice (old games only):** the rule, R0 (no rule) included, with the highest value per bid PLACED: filled × (give-up + old gap of its tier),
worst place. So a rule that never fills scores 0, not a saving. **Judged once** on new games: saving per bid placed against R0 =
change in filled × give-up, 90% game-clustered.

## Verdict (written before the numbers)

- **Ship and ask to install:** give-up (chosen rule, new games) + gap > 0, AND the new rows' gap alone > 0, AND the rule's saving on new
  games has a 90% interval above zero with a better give-up per fill. If R0 is chosen there is no rule to ship.
- **Routed to no bet:** give-up + UPPER end of the gap's 90% interval < 0.
- **Otherwise:** stream stays OFF; the give-up is the result and the next question is only the gap.

**Also described, no verdict:** minutes from posting to the fill; in the 30 minutes before it, moves of the player's next rung, the other
scorers, and the game total (pulled for old filled bids only, if calls remain); worst night at $1.
