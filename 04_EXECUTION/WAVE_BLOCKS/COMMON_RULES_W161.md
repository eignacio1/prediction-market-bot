# Common rules, Wave 161 (SW-11, 2026-12-17): read before your block; every block follows all of them

**Wave purpose.** Move the engines from "emit GameDraws in code" to "a priced board every evening": draws written daily, anchored to the
market, joint structure calibrated, and logged beside serving prices and in families that have no serving price. Shape memo:
`04_EXECUTION/WAVE_BLOCKS/SHAPE_W161.md`. Doctrine: price = the market's probability + tested adjustments (operator 10-21). The engines supply the
joint shape and the deltas; the market supplies the levels of liquid lines.

## 1. Frozen interfaces (code against these from hour 0; changing one needs the window)
```python
# board_draws/quotes.py (161.2 owns)
@dataclass(frozen=True)
class Quote:
    ticker: str; yes_bid: Optional[float]; yes_ask: Optional[float]   # dollars 0..1, None when that side is empty
    ts: str                                                            # UTC ISO, when the book was read
    depth: Optional[int] = None; source: str = ""                      # "price_archive" | "kalshi_candles" | "live_book" | "stub"
def quotes_at(tickers, decision_ts: str, *, max_age_s: int, root: str) -> list[Quote]   # point in time: quote.ts <= decision_ts

# board_draws/anchor.py (161.2 owns)
@dataclass(frozen=True)
class AnchoredDraws:
    draws: GameDraws; w: np.ndarray          # (n,) weights, >= 0, sum to 1, same draw index
    ess: float; status: str                  # "ok" | "fallback_raw" | "infeasible" | "no_quotes"
    anchored_on: tuple                       # tickers whose quotes set the tilt
    residuals: Mapping[str, float]           # anchored p minus the nearest edge of the quote's band (0 when inside)
    quotes_stamp: Mapping[str, str]          # ticker -> "source @ ts"
    method: str = "exp_tilt.v1"
def anchor(g: GameDraws, quotes: Sequence[Quote], *, decision_ts: str, ess_floor: float, max_age_s: int) -> AnchoredDraws

# board_draws/price.py (161.2 owns): every pricer takes optional weights; w=None reproduces today's output to 1e-12
price_leg(g, leg, w=None); price_joint(g, legs, w=None); price_combo(draws, combo, weights=None)
```
- **Stub for 161.4 / 161.5 until 161.2 lands:** `anchor()` returning `AnchoredDraws(g, np.full(n, 1/n), n, "no_quotes", (), {}, {})`. Commit the stub
  as `board_draws/anchor.py` ONLY if 161.2 has not pushed it yet. If you need it first, write it in your test conftest, never in src.
- **Ledger v2 (161.3 owns `challenger.py`):** `board_challenger.v2` = v1 fields + `anchored_p`, `anchored_mc_se`, `anchor_status`, `anchor_ess`,
  `anchor_on`, `quote_ts`, and `row_source` ("shadow" | "board"). These fields are None until the runner gets an `anchor_fn`.
  A v1 reader must still read v2 rows. The engine route uses `anchored_p` when present, else raw engine p flagged `raw_engine`.
- **`joint_version` (161.3 producers, 161.4 corrections):** every producer takes `joint_version: str = "base"`; 161.4 publishes corrections as ids
  the producer passes through to the player layer. Default output is unchanged.

## 2. File ownership (touch only yours; anything else gets a GG / T number)
| Block | Owns |
|---|---|
| 161.1 | #800 branch (mlb_engine/*, `board_draws/adapters.py` MLB part); `nba_engine/sgp_price.py` + `nba_engine/combo_price.py` + `nfl_engine/combo_price.py` (shims only); `scripts/nba_combo_shadow.py`; one hunk in `nba_engine/board_draws_nba._break_ties` (overtime settlement, named in the PR so 161.4 merges it); the duplicate GG-2083 renumber. NEVER `engine_v2` / `engine_v4*` (EXP-047 is frozen on v2) |
| 161.2 | new `board_draws/quotes.py`, new `board_draws/anchor.py`, `board_draws/price.py`, `quant/sgp.py` (weighted helpers only), `12_EXPLORATORY/board_anchor/` |
| 161.3 | new `board_draws/producers.py`, new `scripts/board_draws_produce.py`, `board_draws/challenger.py`, `board_draws/store.py`, `scripts/run_board_challenger.py`, their RUNTIME_REGISTRY entries, the new allowlist keys in `scripts/box_tasks.py`, BOX_TASKS requests |
| 161.4 | `nba_engine/board_draws_nba.py` + `nba_engine/joint.py` (player layer), `nhl_engine/player_layer_v1.py`, `nfl_engine/player_layer.py`, `12_EXPLORATORY/joint_structure/`. MLB is READ-ONLY (a lab) |
| 161.5 | `board_draws/legs.py`, `c5_execution/market_type_registry.py`, `12_EXPLORATORY/anchored_delta/`, new PREREG drafts, HYPOTHESIS_DOCTRINE lines for them |

## 3. Data admissibility (no peeking)
**CORRECTED 2026-12-18 15:01 PT (operator; window error W113).** The floor below was over-broad. Games after 2026-11-06 are usable for every measure,
EXCEPT outcome-based measures on a frozen test's own population (its arm x family / leaf, from its start date, per HYPOTHESIS_DOCTRINE). Those are
computed blind and sealed (exp_output/sealed/ on the box, sha256 in the handoff) and opened by the window at the test's look. The original text follows.
- Backtests and calibration use games that **tipped before 2026-11-06T01:03Z** (the GG-2075 floor). No measure in this wave reads an outcome of a later
  game. The frozen tests (H-POOLED-1, H-EXEC-4, LEAF-MAP-FWD, every PREREG'd cell) are never scored, read or touched.
- Every input is point in time and stamped in `inputs_stamp` / `quotes_stamp`. A quote counts only if `ts <= decision_ts`. Historical Kalshi candles are
  public and $0 (`quant/props_candles.py`, `scripts/kalshi_thin_history_fetch.py`). A site that refuses you is never routed around.

## 4. Standing rules
- **Challenger only.** Serving prices, routing on serving p, orders, sizing: all unchanged. Every new row carries `orders: false`, `kelly_fraction: 0`.
- **Nothing is switched on or installed by a block.** Blocks build, test and measure. The window installs, one per green evening (memory gate: every
  evening hour 00Z-07Z >= 280 MB). Every new component gets a RUNTIME_REGISTRY entry in the same PR (status `paused`) and a measured memory line.
- **Box reads:** one request per push; heavy reads only outside 16Z-04Z.
- **Before the ONE push:** `python3 scripts/prepush_check.py` must say CLEAN (Hard Rule 17, operator 12-18). Push once, open the PR, write the
  handoff, end. Never wait on, watch or poll CI; the window merges on green. Never force-push someone else's branch; merge main INTO it.
  Path-scoped commits only.
- **Words:** never "no edge". A losing pattern is "routed to ride / no bet"; a losing test is "hypothesis closed (id, parked for R&D)".
- **Handoff (10 min):** `vision_pillar`, `gap_measure`, `gap_delta` (source + date), `pattern_sweep`, `surface_delta`, TO RUN lines for the window,
  and "not verified".
- **Done means the slice's stated end state.** If you finish early, take your block's STRETCH. Do not stop and report early.
