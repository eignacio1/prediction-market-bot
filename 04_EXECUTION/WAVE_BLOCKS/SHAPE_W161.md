# Shape memo, Wave 161 (SW-11, 2026-12-17 ~01:30Z): written and audited BEFORE any block

## AUDIT RESULT (independent strategic auditor, 12-17 ~01:40Z): SHAPE OK WITH CHANGES. All six applied, plus one window catch.
1. **Order.** #801 landed by the window at 01:4xZ (89573d8), so main is green and all five blocks start together. 161.1 converges #800 and retires the legacy pricers.
2. **Gap 2 is not circular.** Correlations are measured and fitted on ANCHORED draws (via `anchor()`, with stub quotes until 161.2 lands).
   Tilting carries the engine's dependence into parlay prices, so the 0.088 overshoot survives anchoring. That makes gap 2 mandatory.
3. **Gap 3 uses two keys.**
   - Liquid legs: RAW engine p - devigged market p. Anchored p equals the market there, so it carries no signal.
   - Illiquid legs and parlays: anchored p - the retail quote (the pot-of-gold key).
   - Gap 3 is exploratory and feeds a PREREG; it is not a verdict.
4. **Gap 1 names its pitfalls:**
   - match inside the bid/ask band;
   - project inconsistent quotes onto a consistent set first, then fall back;
   - tilt on smooth statistics only;
   - an ESS floor, with MC se per leg;
   - point-in-time quotes, stamped;
   - pushes at integer lines.
5. **Gap 1 acceptance test.** Anchor on the main lines only, then score held-out quoted alt lines and props against the market and against raw draws. Admissible games only.
6. **Holds.**
   - The PREREG approvals stay held. The wave DRAFTS the anchored-comparison PREREG.
   - The challenger switch-on is NOT held: it goes on the first green evening its inputs exist, and `anchored_p` is added when 161.2 lands.
7. **WINDOW CATCH (the auditor did not see it):** nothing on the box writes the GameDraws store. `board_draws.store.save` has no caller outside its
   own module, and `run_board_challenger.py` needs `--draws-root`. So "switch the challenger on" is impossible today. The missing foundation is a
   **daily draws producer per sport**: one runner, one store, all four sports' adapters, memory measured. Without it neither anchoring, nor the challenger,
   nor the fast lane ever runs. This is now gap 0 (block 161.3).
   - Gap 4 (fast-lane rows) rides on it: the runner gains a board mode, so families with no serving price log engine / anchored prices.
   - Gap 3 (delta split) folds into 161.5 with the PREREG draft.

## Where the finished system stands after Wave 160 (fresh reads)
- **Built (merged):**
  - one shared board (board_draws: GameDraws contract, ticker -> Leg, one pricer, dual-p routing record, challenger runner `PM_BOARD_CHALLENGER`, OFF);
  - NHL and NFL engines emit GameDraws;
  - a player layer on NFL board_v3.
- **Open:**
  - #799: NBA v4_pam draws;
  - #800: MLB park factors and props, on a stand-in GameDraws;
  - #798: Muse live feed, which needs Earl's ARCHIVE_READ_TOKEN;
  - #801: the fix for main, which has been red since #796.
- **Calibration (#799, 428 admissible NBA games, report only):**
  - **Liquid game lines:** raw engine draws are worse than the frozen EXP-038 on moneyline / spread / team total. The market is far ahead of both: moneyline Brier
    0.194 draws, 0.176 EXP-038, 0.153 Kalshi mid.
  - **Props:** rebounds / assists / threes are indistinguishable from serving.
  - **Joint structure:** the same-player points x threes correlation overshoots by 0.088.
  - **MLB (#800, 2,429 games, 2026):** the engine under-prices runs (total -0.068) and over-prices batter props (+0.03).

## What the finished system needs (operator doctrine, 10-21 / 11-05 / 11-10)
- **Price = the market's probability + tested factor adjustments.** Depth exists to sharpen the ride / fade / no-bet routing, not to out-price the
  market. The pot of gold starts with retail-priced flow ("beating buddy off his phone placing parlays").
- **So the engines' end-state job is NOT to set the level of liquid game lines; the market does that.** Their job is twofold:
  - (a) **Structure:** the joint shape that prices what the market prices thinly or not at all: alternate lines, team totals, props, same-game and
    multigame parlays, consistent with the liquid lines.
  - (b) **Deltas:** where and by how much the engine disagrees with the market. That disagreement is a candidate split in the tree, judged per arm, net after costs.

## The five gaps this wave closes (each passes "the finished system still contains this as built")
1. **Market-anchored draws (shared, board_draws).** Reweight each GameDraws (minimum-KL / exponential tilt) so its liquid legs match the market's
   prices at decision time, keeping the engine's joint structure. Every illiquid leg and parlay then prices consistently with the market.
   One module, every sport. This is the pricing core of the pot of gold.
2. **Joint-structure calibration.** Once the market sets the levels, the remaining error is in correlation and shape: points x threes overshoots by 0.088,
   and MLB's prop / run mix is off. Measure same-player, teammate and cross-team correlations per sport on admissible data, and fit shrinkage in each
   player layer. That makes the anchored parlay prices right.
3. **The engine delta as a tree split.** Backward, admissible rows only: per arm, net after costs, split by engine-vs-market disagreement bins, per sport where
   the rows exist (NBA 428 games 2025-26; MLB 2,429 games 2026; NFL / NHL to be counted). This is the doctrine's "depth enhances the trees", measured.
4. **Fast-lane breadth from anchored draws.** Families with no serving price take anchored-draw prices as their first price, as shadow cells logged
   through the one challenger runner (rows, not new processes), each under a pooled PREREG: NHL team totals / periods, NFL props, NBA same-game and multigame
   parlays not yet logged.
5. **Land and converge Wave 160.**
   - #801 first, so main is green.
   - #799 onto the contract; GG-2083 is duplicated by #799 and #800, so renumber one.
   - #800's stand-in GameDraws replaced by the 160.1 contract. Otherwise it is rework later.
   - Retire the three legacy pricers behind golden tests: the end-state has one pricer.
   - #798 lands; it runs once the token exists.

## Deliberately not in this wave (and why it is not rework)
- **Approving the per-sport PREREG drafts (router(engine p) vs router(serving p)):** HELD. After gap 1, the right comparison is the anchored engine plus
  its tested deltas, not raw engine p. Approving now would freeze a test that gap 1 obsoletes.
- **Switching on PM_BOARD_CHALLENGER:** after gaps 1 and 4 land, and only on a green evening, so it logs anchored prices from day one.
- **QB availability:** NFL next season.
- **Bullpen depth:** MLB is idle until spring.

## Interfaces fixed up front
- `board_draws.anchor(draws, market_quotes) -> AnchoredDraws` (weights over the same draw index).
- `price(anchored, legs)` unchanged.
- The anchored-delta split key = (engine p - market p) binned per family, logged by the dual-p record.

## Earl's decisions this wave touches
- DEMO_BOOK_PRICING after Look 3 (tonight's read);
- ARCHIVE_READ_TOKEN (for #798);
- NHL routing v2 (draft, after Look 3).
