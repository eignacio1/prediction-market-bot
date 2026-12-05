# COMBO arm pre-registration EXTENSION - NBA-only MULTI-GAME combos, cell (multigame_combo, T3) (W144.4, EXP-NBAMULTI-001)

**Last reviewed:** 2026-12-04. Committed before any row: `PM_MULTIGAME_COMBO` is OFF at merge (`deploy/demo_fill.env`, commented). `COMBO_PREREG.md` (EXP-COMBO-001) and
`COMBO_PREREG_BANDS.md` (EXP-NBACOMBO-002) are **not edited**; the same-game ledger, its `MODEL_ID` (`nba_combo_shadow_w128_2`) and its rows are unchanged (golden test
`tests/test_w144_4_multigame_combo.py`). Measures: BREADTH **B1** (+1 when `multigame_combo` T3 flips to SHADOW) and **B4** (a retail parlay family the board did not log).
Arm: pot of gold, retail-flow class (operator 10-16, "beating buddy off his phone placing parlays, that's the first step"; DOCTRINE section 6). Surface: 0 (the :41 cron is live).

## Measured first (Kalshi public API, 2026-12-04 23:4xZ, one paged fetch of `mve_filter=only`)
- Fetch stopped at my 400-page cap (**100,000 open combos seen, not the whole list**), so every count is a **floor**. By `mve_collection_ticker` (NBA-only = every leg a `KXNBA*` event):

| Collection | NBA-only, 2+ games | NBA-only, 1 game (same-game ledger) | other legs |
|---|---|---|---|
| `KXMVECROSSCATEGORY-R` | **29,310** | 15,592 | 52,089 |
| `KXMVECROSSCATEGORY-1MISS-R` | **104** | 10 | 2,895 |
| `KXMVESPORTSMULTIGAMEEXTENDED` (the registry's series string) | 0 seen | 0 | 0 |

  **>= 29,414 open NBA-only multi-game combos** (not 0, so the block proceeds). The existing writer pages at most 320 pages (80,000 markets), so even the same-game pass can miss combos listed late; **not fixed here, noted for the window**.
- Shape (300 of them, first-page order): 2 games 93% (3 games 3.7%, 4 games 2.3%, 5 games 0.7%); legs 2-41, median ~10; leg series: player points 1,052, rebounds 442, assists 373, threes 348, moneyline 180, totals 59, spreads 51, the `...PROT` variants 841, PRA 89, steals/blocks/stocks/double-double ~60.
  Quote state: **6.3% show an ask, 0 two-sided**, 93.7% no quote. Estimated share with every leg of a kind the engine prices (`combo_price.parse_leg`): 51% (leg-level 71%); the real `engine_p` share needs the box.
- **Row size, measured on those 300 real combos** (rows built with the real builder, engine fields at full float width, every leg unpriced = conservative): **mean 1,693 B, median 1,565, p90 2,440, max 3,807**.
  So the 1,000,000 B/day cap holds ~590 rows. Uncapped estimate on the floor: quoted 6.3% x ~29k + 5% x the rest ~ 3,200 candidates ~ 5.4 MB/day, **so the cap will bind** and quoted-first ordering keeps the rows the arm can trade.
  **Not measured:** the writer run on a real slate (the box holds the NBA box/tips store; this window has none), so rows-per-run and the `undrawn` share are unmeasured until the first box run.

## Population (the cell is defined by its LEGS; the collection is logged on every row)
NBA-only Kalshi combos whose every leg is a NBA **game-market** event (`KXNBA*-<YY><MON><DD><AWAY3><HOME3>`) and whose legs span **2 or more games**. A combo with any other leg
(a futures market, another sport, an event ticker that does not parse) is **not a member**: it is counted, never raised on, never priced from its other legs.
Row collection: `mve_collection_ticker` (today `KXMVECROSSCATEGORY-R`, `-1MISS-R`). **Registry note:** the registry's series string for this market type is
`KXMVESPORTSMULTIGAMEEXTENDED`; no open combo of that collection was seen in the measure, so the cell here is the legs-defined one, not that collection. Not edited.

## Price
`engine_p` = product over games of that game's joint probability from the draws **already made this run** for the same-game pass (no new draws; a combo with a game not drawn this run is
skipped and counted `undrawn`). **Independence across games is declared** (no cross-game dependence in the draws, as in the NBA engine: games are simulated separately); within a game the
draws carry the engine's dependence. `p_priced_subset` (product of per-game priced-leg joints) is logged even when a leg is unpriced (`engine_p` then None); unpriced legs and their reason
are logged by leg index. `mc_se` is the delta-method combination of the per-game standard errors. Fee: default multiplier, `fee_multiplier_verified=false` (as EXP-COMBO-001).

## Window, sampling, cap
- **Window:** the EARLIEST leg's game tips 15 <= minutes < 60 from the run (T3, `pregame_shadow/bands.py`). Hourly runs are 60 min apart, so a combo is seen at most once.
- **Sampling:** quoted (bid or ask with size) or traded combos always; the rest at the same 5% hash share as the same-game writer (own salt `mg|`); kept at paging time only if the
  earliest game is dated today +-1 day (memory: the full multi-game population is never resident).
- **Cap: <= 1,000,000 bytes of ledger per UTC day (hard), <= 250,000 bytes per hourly run**; quoted first, then hash order; rows dropped by the cap are counted in the run line (`capped`).
  Day state: `exp_output/COMBO_SHADOW/NBA_MULTIGAME_COMBO.state.json`. Compact rows (leg strings, unpriced by index).
- **Frozen inputs flagged:** each row carries `inputs_box_latest` (latest game date in the box store the means came from; GG-2036). A row whose box is more than 2 days older than its
  game is scored in a separate stratum and never pooled with fresh-input rows.
- **Ledger:** `exp_output/COMBO_SHADOW/NBA_MULTIGAME_COMBO.jsonl`, `model_id = nba_multigame_combo_w144_4`.

## Test, judged n, modal outcome
- **Test:** EXP-COMBO-001's per-leaf net after costs (pot_of_gold / fade_yes / fade_no / ride / no_bet), scored rows only (`engine_p` present, no flags, `mc_se <= 0.01`), cluster-robust by
  **slate-day** (combos share games across the slate, so the cluster is wider than one game). Leaves: games {2, 3+} x legs {2-3, 4-6, 7+} x any team-market leg {yes, no}.
- **Judged n:** 250 scored rows per leaf from >= 40 distinct slate-days is the EXP-COMBO-001 variance derivation carried over; **if the slate-day count cannot reach 40 this season the leaf
  is reported in a band below the judged-n bar (operator D10, 12-04), never as a verdict.** No score is read below it.
- **Modal outcome (stated before looking): coverage only, no verdict, P ~ 0.9.** Most multi-game combos carry 6+ legs including player props and `...PROT` variants the engine does not price, so
  `engine_p` will be None for most rows; the first look reports the share with a full price and the share quoted, nothing about edge.
- **Not claimed:** no fills, no edge, no verdict, no order path.

## Hypothesis closed / not closed
None closed. Nothing here closes a cell, market or arm.
