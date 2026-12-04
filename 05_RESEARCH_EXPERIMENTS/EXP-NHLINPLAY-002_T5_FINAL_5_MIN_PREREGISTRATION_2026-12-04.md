# EXP-NHLINPLAY-002 — NHL T5 (final 5 minutes of regulation): a judged slice of the in-play pricer, shadow only

**Last reviewed:** 2026-12-04 (W143.3). **Committed before any T5 row exists** (the pricer was installed 2026-12-04T18:49Z; first puck of the
slate 2026-12-05 00:00Z; no `*_T5.jsonl` file exists when this is committed). No order, no stake, no fill, `kelly_fraction` 0, no kelly import.
**Data rule:** NHL domains carry Content-Signal ai-train=no. The feed is fetched; nothing is trained on it.

## What this is, and what it is not
EXP-NHLINPLAY-001 prices every live regulation state (`T4NHL-ARITH`). This experiment gives the **last part of regulation its own cell**, so the
tree can route that leaf separately (the time-remaining split the band design already has: "T5 — final 2–5 minutes"). It is a **slice, not a
second model**: a T5 row is the same price, from the same pass, quote and state as the ARITH row it is copied from, plus the tag
(`band` "T5", `t5_source_band`, `t5_window_max_min_left`). The T5 and ARITH populations therefore **overlap by construction**; each is judged on
its own rows and neither verdict borrows the other's n. Nothing about the pricer changes. ARITH rows are written first, exactly as before
(`tests/test_w143_3_nhl_t5.py` compares them with a golden produced by the pre-change runner, field for field, with only `code_sha` and the
measured `feed_latency_ms` normalised).

## Window (frozen here)
`period == 3` and `period_type == REG` and `0 < minutes_left_reg <= 5.0`. 5.0 is the upper edge of the band's stated horizon ("final 2–5
minutes", `EXECUTION_BANDS.md`). Overtime and shootout never enter (the pricer abstains there). The feed's clock is an event-refreshed
snapshot (EXP-NHLINPLAY-001 limits), so a row's true clock can be a little later than `minutes_left_reg`; that lag is measured by the existing
probe, and is not corrected here.

## Population
Forward only: rows written by the installed runner from its first T5 row. Unit: one (market, game, pass). Priceable rows only (fresh state,
two-sided book, known strength). Clustered by game. At a 2-minute poll a game contributes at most ~2–3 passes in the window per market.
Excluded and counted by the runner's own skip counters: stale state, frozen clock, one-sided book, no pre-game rates. A late-game blowout can
have no two-sided quote in the window; those games contribute no row and the count of such games is reported with the verdict.

## Test (judged later; no look before n)
Per cell (NHL_MONEYLINE, NHL_PUCK_LINE, NHL_GAME_TOTAL × T5): Brier(model) − Brier(Kalshi mid at the quote's fetch time), paired,
game-clustered bootstrap (resample games, 2000 draws, seed 20261204); gross, round-trip cost (half-spread both sides) and net side by side.
Outcomes come from the Kalshi `result`. **Judged n: ≥ 40 games and ≥ 300 priceable rows per cell** before any read (the 001 rule). No score is
read below that n.

## Modal outcome (stated before looking)
The model does not beat the Kalshi mid net of cost in the last 5 minutes: the market reprices on goals and on a pulled goalie faster than a
2-minute poll, and the pricer's known limits (Poisson ties under-priced, empty-net multipliers fitted on whole-game pooled data) bite hardest
here. The expected reading is a routing result: ride the market / no bet in most T5 leaves. That is a result for the tree, not a stop.
At ~2–3 passes per game per market, 300 rows per cell is a **multi-week** accumulation for the moneyline and a shorter one for spread /
total (several strikes per game); the calendar is estimated from the first measured weeks, not asserted now.

## Not built, and why (so the registry does not claim it)
- **T4 (coarse, `T4_IN_PLAY`)**: would be a relabelled copy of ARITH. Not built.
- **`T4NHL-FLOW`**: needs a flow adjustment (a book-flow feed) that does not exist. An identity copy would add logging cells that measure nothing
  new. Not built; needs its own pre-registration when a real adjustment exists.

## Closing rule
A losing look closes only this hypothesis: "hypothesis closed (EXP-NHLINPLAY-002, parked for R&D)". No cell, market or arm closes. The three T5
cells flip from NOT_IMPLEMENTED to SHADOW in `market_type_registry.py` in the change that first reads a `*_T5.jsonl` row on the box.
