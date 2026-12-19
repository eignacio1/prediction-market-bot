# W163.1 — one pot-of-gold runner on the shared board (REPORT ONLY, nothing installed, nothing switched on)

Code: `scripts/run_pot_of_gold.py`, `board_draws/challenger.build_combo_row` (`row_source: "combo"`, ledger v2), an opt-in hook in `scripts/combo_rfq_demo.py`
(`run(..., accept=True, on_answer=None)`; defaults are today's behaviour, the 14 existing RFQ tests pass unchanged). Tests: `tests/test_w163_1_pot_of_gold.py` (19, fixtures only).
Registry: one entry, **paused**, never scheduled. Switch `PM_POT_OF_GOLD` (default OFF). Orders false, Kelly 0; the RFQ is asked with `accept=False`, so the runner can never accept a quote.

## What a row is
Per open combo whose games all have draws in the store: draws read, anchored on the game's main lines (the board challenger's own `anchor_fn`), `price_combo` on the weights in **two shapes** —
`engine` (the draws' joint, dependence kept) and `standin` (full-game legs jointly; each player leg its own anchored marginal; player legs independent of each other and of the game) —
`--shape engine|standin` picks the one the entry rule and the RFQ ask run on, so tonight's answer re-routes with a flag. `--joint-version` is passed through and checked against each game's
stored `inputs_stamp.joint_version`: a mismatch is a counted skip, never priced on another layer. The entry rule is `nfl_combo_shadow.pick_arm` (edge after ask + default fee >= `combo_rfq_demo.EDGE_MARGIN`; ask <= `POT_OF_GOLD_ASK`), read from where it lives. **No constant is defined in the new runner.**
Stand-in caveat: it is built from the draws' own marginals so it isolates *dependence*; it is not W162.2's ladder-anchored generic marginals (those need ladder quotes the runner does not hold).

## Finding to route: there is no "router arm config" for combos
The block says the entry rule comes "from the router's arm config". The router has none for combos (`router.py` routes single markets). The only combo rule is the flat `pick_arm`, copied into `nfl_combo_shadow.py`, with the same 0.03 as `combo_rfq_demo.EDGE_MARGIN`. The runner imports them lazily. **Retiring `nfl_combo_shadow.py` therefore needs `pick_arm`, `EDGE_MARGIN`, `POT_OF_GOLD_ASK` moved to `src/` in the same swap step** (otherwise the import breaks). Not done here: moving them touches files outside this block's ownership.

## Parity (fixtures; every difference named)
| Old runner / path | New | Result |
|---|---|---|
| `nba_engine.combo_price.price_kalshi_combo`, 3 shapes of same-game combo (game+player legs; game legs only; single leg) | `row.engine` (raw, un-anchored) | `p_all`, `p_naive`, `mc_se` equal at **1e-9**; flags equal; unpriced-leg count equal |
| `nba_combo_shadow.build_rows` row | same combo | `engine_p`, `p_product_of_legs`, `lift` at 1e-9; `band`, `minutes_to_tip` equal; `fee_at_ask` equals `fee_at_ask_default` |
| `nba_combo_shadow.price_multigame` (2 games) | `price_combo`, 2 games | `p_all` 1e-9, `mc_se` rel 1e-9. Old field `independence_across_games="assumed"` is now the pricer's `games_independent` flag: same declaration |
| `nfl_engine.combo_price.price_combo` on an exact (margin, total) board | `price_combo` on 200,000 draws sampled from that board | agree within 4 MC se. **Not byte-equal and cannot be: one is exact, one is a sample.** NFL production parity needs real NFL draws in the store (producer exists, not run) |
| (no old equivalent) | anchored blocks | **Anchoring** is the named difference: old runners never anchored. With a tilt the anchored p moves off the raw p; raw stays the old number |
| fee | `quant.money.fee(series, p, 1)` | equals the old `0.07*p*(1-p)` round-up on a 99-point grid. `costs.fee_per_contract` does **not** (it amortises the centicent over 100 lots, up to 0.0001 apart) — the demo RFQ is 1 contract, so the 1-contract fee is used |
| NFL player legs: old runner priced them from `player_layer` conditional on the board | the store's draws carry whatever players the NFL producer wrote | not compared (no NFL player draws on a fixture); stays a difference until NFL draws exist |
| unquoted sample: old runners kept a 5% hash sample of no-quote combos | new keeps every combo whose games have draws, quoted first, capped at 4,000 rows | **population difference**, see the amendment draft |
| window: shadow 0-180 min (NBA), 0-48 h (NFL), 15-60 min (multigame) | one window, default `combo_rfq_demo.WINDOW_MIN` (30 min - 30 h) | **population difference**; `--window` is not exposed, the default is the RFQ's |

## Memory
Fixture, one process each: **200 combos x 1 game x 20,000 draws: new runner 105 MB peak RSS vs the old NBA pricing path 104 MB** — the pricing step is the same size. The old runner's 327 MB evening peak is
its engine (box.json parse, C2 forecaster, `joint.simulate_team`) and the combo fetch; the new runner imports none of the engine (draws come from the store) and pages with the same 250-market pages and filter-while-paging.
**Not measured: the new runner's peak on the box with a real fetch.** Expect roughly the fetch's ~158 MB (W134.1, same page size) plus the draws in hand (<= 4 games); that is an estimate, `peak_rss_mb` is printed on every run line, and the first box run is the measurement.
Draws are held at most `MAX_CACHED_GAMES = 4` at a time; rows (~2 KB) are held to the end for the RFQ pairing, capped at 4,000 (~8 MB).

## RFQ answer rate
On fixtures the rate is set by the fake client (all-quote: 2 of 2; no-answer: 0 of 2) and means nothing. The only real figure is the existing demo runner's own record: **11-26, 3 RFQs created, 3 quoted (1 accepted/executed, 2 one-sided-negative skips)**, times to quote 1.0-4.6 s, on 2-leg `KXMVECROSSCATEGORY` combos (`04_EXECUTION/BOX_TASKS/results/20261201T0022Z_combo_rfq_demo_read.md`). n = 3: no rate is claimed. The runner records `rfq.status` per row (`quote | no_answer | not_requested | not_listed | failed`) so the rate is a count off the ledger from the first box run.

## Swap plan (the window runs it; nothing here installs)
1. Producer first: `board_draws_produce.py` must be writing NBA draws nightly (it is registered paused). Provide a `tips.json` map `{game_key: ISO tip}` (the producer's `source.tip_for` has it; it does not write it today — **gap: the runner reads `--tips FILE`, and nothing writes that file yet**). Without it every combo is a counted `no_tip` skip.
2. Install the paused entry with `--sport nba --shape engine --joint-version base --tips <file>`; **one evening of overlap** with `nba_combo_shadow`. Read decision columns only (`engine.p_all`, `anchored_*.p_all`, `rule.arm`, quote, `rfq`), never settlement: compare per combo `engine.p_all` against the old row's `engine_p` (expect equality where the same draws were used; the old runner seeds its own draws, so equality holds only if both ran off the same store file — otherwise expect MC-size differences and say so).
3. Retire `nba_combo_shadow` (+ its cron line in `deploy/cron.nba_combo_shadow`), `nfl_combo_shadow`, `nfl_multigame_combo_shadow` **only after** moving `pick_arm`, `EDGE_MARGIN`, `POT_OF_GOLD_ASK` into `src/` (see finding above) and after NFL draws exist in the store.
4. **Keep `combo_rfq_demo`'s cron.** It is the only path that accepts a quote (E1 demo fills on combos); the new runner never accepts. Retiring it ends combo execution evidence.
5. **What keeps writing `box.json` / `tips.json`:** `scripts/run_nba_engine_props_shadow.py` (registry line "nba_engine_props_shadow", `writes` lists both), via `refresh()`. `nba_combo_shadow` and `combo_rfq_demo` call the same `refresh()` and list the files in their `writes`; they are co-writers, not owners. After the swap `run_nba_engine_props_shadow` is the sole writer (the two registry `writes` entries should be dropped from the retired runners' entries in the retire step). The new runner reads neither.
6. Disk: rows ~2 KB; 4,000 rows/run cap = 8 MB/day worst case on the box; the box's room is the scarce thing (W118), so the first run reports bytes.

## STRETCH — cross-sport (NBA x NHL same night)
`--sport` repeats, `store_keys` and the fetch filter accept several sports, and `row.sport` is `"cross"` with the product of per-game joints (independence declared, `games_independent`). **Not exercised on a real combo**: no cross-sport combo was found in the repo's evidence (the survey counts NBA-only and NFL-only multigame combos; `H-MULTIGAME-POOLED-1` records NHL "inactive (no pricer)"), and NHL draws are not wired (163.5). Fixture-tested only for the product arithmetic that NBA multigame already pins.

## Not verified / limits
- Never run against Kalshi or the demo; no box run. The fetch is the old writers' paging logic restated (the leg-event suffix pre-filter is new), tested only through `--combos`.
- Anchoring with a real `anchor_fn` (price archive quotes) is exercised on fixtures with a hand-built `AnchoredDraws`, not through `quotes_at`.
- `tickers_by_game` for the anchor is built from the combos' own full-game main-line legs, not from the game's open board, so a game whose combos contain no ml/spread/total legs gets no anchor (status `no_quotes`, raw prices). Cheaper than a board fetch; a real gap for player-only combos. Fixing it = a board-fetch step, flagged not built.
