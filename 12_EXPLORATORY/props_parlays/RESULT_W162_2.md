# W162.2 — props and parlays scored admissibly (REPORT ONLY, no verdict)

Code: `ppl.py` (library), `run.py` (`coverage` | `score` | `combos`). Tests: `tests/test_w162_2_props_parlays.py` (22, fixtures only). Box keys: `props_parlays_coverage_read`,
`props_parlays_score_read` (read-only, MemoryMax 700M, write only `/tmp/w162_2`). No src edit. Admissible only: tip before 2026-11-06T01:03Z (asserted before any
settlement is read); decision = tip − 1 h; quotes from public Kalshi candlesticks, carried forward, age ≤ 5,400 s; settlement = Kalshi's own `result` per market.
**Stacked:** this branch contains the 161.2 and 161.4 (#806) branch commits (merged locally, decision log kept from main); the PR shrinks to this block's files once those land. #805 (161.1) is not in it.

## Read this first — what was and was not run

| Piece | Status |
|---|---|
| Coverage, props (NBA, NFL, NHL count) | **Run here** on a seeded sample of the pre-floor games (NBA 40 of 121, NFL 40 of 121, NHL 12 of 178 events). Full counts: the coverage key. |
| Props: stand-in vs the prop's own mid | **Run here**, 7,442 held-out rungs, 56 games. |
| Props: **engine** and **engine + w161_4_nba_a** columns | **NOT RUN.** The engine draws need the box's NBA inputs (`joint_structure/nba_inputs.load`); #805, #806, #161.2 are still open PRs, so the window runs `props_parlays_score_read`. The code path is written and tested only on the stand-in side. |
| Parlays: quote coverage | **Measured here** (below): combos have **no two-sided book**. |
| Parlays: scored vs the **trade** price | Code written, fixture-tested; **not run** (needs the box's games and engine draws). **Multigame combos are counted, not scored.** |

## 1. Coverage first (counted before anything was scored; `coverage` reads no outcome value)

Seeded sample of pre-floor games (`random.Random(162)`), props quoted at tip − 1 h from candles. "Scoreable ladder" = a (player, stat) ladder with ≥ 2 two-sided rungs;
the rung nearest 0.5 is the anchor rung, every other rung is held out.

| Sport / family | games in sample | games with a quote at tip−1h | games with a scoreable ladder (+ game-anchorable) | markets / settled / two-sided | scoreable ladders | held-out rungs |
|---|---|---|---|---|---|---|
| **NBA** (main ML + spread + total quoted: 40 / 40) | 40 | | | | | |
| KXNBAPTS | 40 | 40 | 40 (40) | 1,939 / 1,894 / 1,691 | 477 | 1,176 |
| KXNBAREB | 40 | 40 | 40 (40) | 2,131 / 2,076 / 1,936 | 464 | 1,430 |
| KXNBAAST | 40 | 40 | 40 (40) | 1,656 / 1,608 / 1,494 | 401 | 1,057 |
| KXNBA3PT | 40 | 40 | 40 (40) | 2,254 / 2,205 / 1,995 | 422 | 1,541 |
| **NFL** (main ML + spread + total quoted: **14 / 40**) | 40 | | | | | |
| KXNFLPASSYDS | 40 (event in 35) | 14 | 14 (14) | 667 / 667 / 255 | 28 | 227 |
| KXNFLRECYDS | 40 (35) | 16 | 16 (14) | 3,720 / 3,646 / 1,538 | 177 | 1,349 |
| KXNFLRSHYDS | 40 (35) | 14 | 14 (14) | 1,994 / 1,957 / 747 | 83 | 662 |
| **NHL** (tip is a PROXY, 23:00Z of the ticker date) | 12 of 178 events | | | | | |
| KXNHLGOAL | 12 | 11 | 10 (10) | 780 / 758 / 443 | 95 | 103 |

Reading: **NBA props are fully scoreable** (every sampled game, ~44 scoreable ladders and ~130 held-out rungs per game across the four families). **NFL yards ladders are
quoted at tip − 1 h in only 35–40% of games** (illiquid: the last candle is older than the 5,400 s age cap); that is a real limit, not a fetch fault (0 failed fetches in 92 games).
NHL goal-scorer ladders exist and are quoted, but the tip is a proxy and the ladders are short (1+, 2+): counted, not scored (stretch).
Full-universe counts (121 NBA + 121 NFL 2026-27 pre-floor games, the box's 2025-26 NBA games, 178 NHL events) come from `props_parlays_coverage_read`.

**Defect found and routed (outside this block's ownership, GG filed in the handoff):** `quant/props_candles.fetch_candles` documents "≤ 100 tickers" per call; the live batch
endpoint answers **empty** (not an error) when a call carries more than ~10 long prop tickers (URL length). Every prop quote pulled that way reads as "no market". `ppl.batch_candles`
uses batches of 10, retries a `None` answer one ticker at a time, and reports tickers it could not fetch as `failed` instead of "no quote". W109.4's prop coverage numbers
(if any call batched more than ~10 long prop tickers) may be understated; I did not re-check them.

## 2. Props — what each column is (all four are priced on the same held-out rungs, paired)

- **mid** — the rung's own two-sided mid at tip − 1 h. The bar.
- **stand-in** — a generic shape whose *level* is solved so its P(stat ≥ anchor rung) equals the ladder's own anchor-rung mid, then priced at every other rung. Negative binomial (counts, var = max(mean, (cv·mean)²)), truncated normal (yards), Poisson (goals). The cv constants (points .42, rebounds .55, assists .65, threes .85, pass yds .28, rec yds .75, rush yds .70) are **fixed a priori from general knowledge, not fitted on any outcome**; the report shows the sensitivity at cv × 0.8 and × 1.25.
- **engine** — v4_pam's player draws reweighted by the **game anchor only** (ML + main spread + main total; `board_draws.anchor`), priced at every rung. **engine + w161_4_nba_a** — the same with the 161.4 correction version. **engine_rung / engine_corr_rung** (supplement) — the engine's draws tilted so the anchor rung equals its mid: engine *shape* at the market's *level*.
- **Asymmetry, stated plainly:** the stand-in has no player layer, so its level comes from the ladder's own anchor rung (market information the engine columns do not get). That is deliberate — it makes the stand-in a *strong* generic baseline (market level + generic shape), exactly the 161.2 lesson — and `engine_rung` is the like-for-like shape comparison.
- Scoring: log loss and Brier, probabilities clipped to [0.005, 0.995] (W161.2), game-clustered 90% percentile intervals on paired differences (negative = first column better).

## 3. Props — stand-in vs the prop's own mid (7,442 held-out rungs, 56 games; engine columns not run)

Difference = stand-in − mid, [game-clustered 90%].

| set | rungs / games | log loss stand-in / mid | Δ log loss | Δ Brier | Δ log loss, mid in 0.10–0.90 |
|---|---|---|---|---|---|
| all | 7,442 / 56 | 0.4641 / 0.4304 | +0.0337 [+0.0218, +0.0471] | +0.0050 [+0.0032, +0.0071] | +0.0324 [+0.0207, +0.0461] |
| **NBA** | 5,204 / 40 | 0.4227 / 0.4124 | **+0.0103 [+0.0044, +0.0168]** | +0.0029 [+0.0013, +0.0046] | +0.0112 [+0.0036, +0.0194] |
| KXNBAPTS | 1,176 / 40 | 0.4626 / 0.4503 | +0.0123 [+0.0045, +0.0201] | +0.0025 [+0.0005, +0.0045] | +0.0072 [−0.0003, +0.0147] |
| KXNBAREB | 1,430 / 40 | 0.4360 / 0.4209 | +0.0151 [+0.0045, +0.0263] | +0.0045 [+0.0014, +0.0075] | +0.0193 [+0.0051, +0.0340] |
| KXNBAAST | 1,057 / 40 | 0.3760 / 0.3606 | +0.0155 [+0.0044, +0.0267] | +0.0053 [+0.0024, +0.0080] | +0.0181 [+0.0053, +0.0309] |
| KXNBA3PT | 1,541 / 40 | 0.4121 / 0.4112 | **+0.0008 [−0.0077, +0.0098]** | +0.0002 [−0.0024, +0.0029] | +0.0017 [−0.0089, +0.0134] |
| **NFL** | 2,238 / 16 | 0.5602 / 0.4721 | **+0.0881 [+0.0613, +0.1155]** | +0.0099 [+0.0057, +0.0148] | +0.0806 [+0.0554, +0.1091] |
| KXNFLPASSYDS | 227 / 14 | 0.4631 / 0.4610 | **+0.0021 [−0.0132, +0.0180]** | −0.0005 [−0.0039, +0.0027] | +0.0010 [−0.0139, +0.0170] |
| KXNFLRECYDS | 1,349 / 16 | 0.5666 / 0.4706 | **+0.0960 [+0.0545, +0.1387]** | +0.0101 [+0.0051, +0.0152] | +0.0847 [+0.0461, +0.1227] |
| KXNFLRSHYDS | 662 / 14 | 0.5805 / 0.4790 | **+0.1015 [+0.0429, +0.1672]** | +0.0130 [+0.0021, +0.0263] | +0.1012 [+0.0413, +0.1699] |

Stand-in cv sensitivity (log loss at cv × 0.8 / 1.0 / 1.25): NBA 0.4241 / 0.4227 / 0.4380; NFL 0.5842 / 0.5602 / 0.5463 (NFL wants wider than my constants and is still 0.074 behind mid).

What the numbers say, without a verdict:
- **NBA:** a generic shape at the market's own anchor-rung level reprices the rest of a player ladder within ~0.010 log loss of the market's own prices (3-pointers within noise). Any engine edge on NBA player props has to show *above* a bar that is already this close to the market's ladder; there is little room between the generic shape and the mid for an engine *shape* to earn.
- **NFL receiving and rushing yards:** the generic normal shape misses the ladder by ~0.10 log loss (intervals exclude zero, 14–16 games each). That gap is the size of the room an engine shape could fill — or a better generic family (skewed / zero-inflated) could. It measures *my chosen* generic family, not "generic shapes" in general. NFL passing yards: within noise of the mid (227 rungs, 14 games, thin).
- NFL has 14–16 games with quotes in a 40-game sample: the NFL intervals rest on 14–16 clusters, below the ~15-cluster comfort line for percentile intervals' coverage on the low side.

## 4. Parlays — measured here, scoring on the box

**There is no combo mid.** KXMVE combos are RFQ markets: from a seeded sample of settled NBA same-game combos (Jan–Apr 2026, `/historical`, per-combo candles), **0 of 60 had a two-sided quote at close − 2, 4 or 6 h, and 1 of 40 ever showed one**; 32 / 20 / 20 of 40 had a *trade* at or before close − 2 / 4 / 6 h. (Tip is not in the combo record; close − X h is the proxy for those games' tip − 1 h, and 2025-26 tips are on the box.) A parlay "scored against the combo's mid" is **untestable as specified**; the only market price a combo has is its last trade (`ppl.last_trade_at`, age ≤ 6 h, labelled a trade, not a quote — a taker price carries the maker's margin, direction unknown).

Universe (`result_combo_universe_20261218.json`; the historical listing has **no game filter**, so it is paged and filtered client-side; 1,500 pages × 1,000 rows each, **listing not exhausted**):

| series | rows seen | game collections | ever traded | with a player leg | full-game-only legs | mean legs |
|---|---|---|---|---|---|---|
| KXMVENBASINGLEGAME | 1,500,000+ (Dec 2025 – Jan 2026 first; Oct 2026 = 569 rows in 16 collections) | 535 | 13.9% | 94.1% | 5.9% | 5.17 |
| KXMVENFLSINGLEGAME | 1,500,000+ (all Jan 2026 playoffs, 25 collections) | 25 | 18.0% | 92.1% | 0.8% | 5.42 |

So the pot-of-gold shape is ~5-leg combos with a player leg; **most never trade** (so most have no price to score against), and no 2026-27 regular-season combo appears in the first 1.5M rows of either listing. Same-game combos of full-game legs only (the ones an engine's margin/total joint prices without a player layer) are 6% (NBA) / 1% (NFL).
`run.py combos` (inside the score key via `--combos --pages 60 --sample 400`) samples ever-traded combos in the box's game universe, takes the last trade ≤ 6 h before tip − 1 h as the bar, and reports for same-game combos: stand-in (anchored generic game draws for the full-game legs × independent ladder-anchored generic marginals for player legs), engine, engine + correction (every leg from one draw index), each vs the bar, plus **lift** (joint ÷ product of the model's own marginals) against the realised lift on the same set (`ppl.lift_summary`: log ratio model/realised with a game-clustered 90% interval). Combos with a leg outside the four prop families, or a period leg, are counted in `not_scored` with the reason; **multigame combos are counted, not scored** (needs every leg-game's draws).

## 5. What this means for the engine roadmap

Routing words, for what is established so far. **Established:** the NBA four-family prop ladders and the NHL goal ladders are *quoted and scoreable* at tip − 1 h, so the engine's player layer *can* be tested there now (the engine columns are one box run away); on NBA a generic shape at the market's level already sits within ~0.010 log loss of the market, so NBA player-prop ladders are routed to **the generic shape suffices unless the engine columns beat it on the box** (engine_rung is the like-for-like shape test); NFL receiving and rushing yards are routed to **the engine shape is where room exists** (generic normal misses by ~0.10), pending the same box run and a challenge from a better generic family (the cheapest test: skewed / zero-inflated stand-in before building more engine); NFL passing yards routes to **the generic shape suffices** on current thin evidence (14 games). **Untestable for lack of quotes:** parlays against a combo *mid* (none exists — RFQ markets), NFL props in the ~60% of games whose ladders are not quoted within 90 minutes of kickoff, NHL beyond counting until real start times exist, and multigame combos until the scorer prices several games. The parlay question that remains testable — whether the engine's dependence prices a 5-leg player combo closer to its realised outcome than independence — is posed against last-trade prices and realised outcomes, and rests on the minority of combos that trade; it is the box run's job, and nothing here says what it will show.

## 6. Forward plan (if the box run's coverage is thin) — start nothing new in the archive

Props and combo prints are recoverable retroactively and for free from public candles (this report), so **no new PRICE_ARCHIVE series is needed to score props** (adding series would add surface: Hard Rule 14). What a candle cannot give is depth / size; that is the only case for archiving (`KXNBAPTS/REB/AST/3PT`, `KXNFLPASSYDS/RECYDS/RSHYDS`, `KXNHLGOAL`) and is the operator's call. n per week from the sample's per-game rates (clusters = games):

| family | games/wk in season | quoted share | scoreable ladders / wk | held-out rungs / wk | 90% half-width on Δ log loss (≈ ±0.0062 at 40 games, ∝ 1/√games) |
|---|---|---|---|---|---|
| NBA PTS+REB+AST+3PT | ~47 | ~100% | ~2,070 (≈ 44/game) | ~6,100 (≈ 130/game) | ±0.006 after one week |
| NFL RECYDS | 16 | ~40% (≈ 6 games) | ~70 | ~500 | ±0.07 after one week (observed ±0.042 at 16 games), ±0.023 after ~9 weeks |
| NFL PASSYDS / RSHYDS | 16 | ~35–40% | ~12 / ~35 | ~100 / ~280 | needs most of a season |
| NHL KXNHLGOAL | ~50 | ~90% | ~400 | ~430 | ladders are short; a tip feed is the blocker |

## Not verified / limits
- **Engine columns not run** (above); `board_draws_nba.build_game_draws` / `A.anchor` paths in `run.py` are exercised only on the stand-in side. `--nba-raw auto` guesses `exp_output/NBA_EVENTS/raw` then `exp_output/NBA_EVENTS` and reports "NOT LOADED" if neither loads; the real path on the box is unverified.
- MemoryMax 700M and the ~3,300 s budget are guesses; the run is resumable from `/tmp/w162_2`.
- Samples are seeded subsets (NBA 40/121, NFL 40/121, NHL 12/178); the key runs the full universe. NFL intervals rest on 14–16 clusters.
- Settlement rules (overtime, voids, "inactive player settles to a fair price") are taken from `result`; markets with a non-yes/no result are dropped, not counted as losses. A fair-price settlement of an inactive player could, if it appears as a `result`, hide in "settled but not scored" (not separately counted here).
- Tip for NHL is the 23:00Z proxy; NFL/NBA 2026-27 tips are from the repo schedules.
- Quote age cap 5,400 s is 161.2's; NFL coverage would rise with a longer cap (not tested: it would change a W161.2 setting).
- The combo two-sided-quote measurement (0/60, 1/40) is a small sample on January–April NBA games with a close-time proxy for tip.
