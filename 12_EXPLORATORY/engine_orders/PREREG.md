# PREREG: H-ENGINE-ORDERS-1 (W167.1)

**Status:** drafted 2026-12-21 (PT), committed before any order. The strategic window freezes it (delegated 12-08). Not frozen yet.
**Switch:** `PM_ENGINE_ORDER_FAMILIES` (empty = OFF). Code: `decision_trees/engine_arm_orders.py`, `scripts/run_engine_arm_orders.py`.
**Population start (UTC):** not set (the window writes the later of freeze and switch-on here; the scorer reads it).
**Money:** Kalshi DEMO only, flat $1 per order, Kelly 0. No capital follows from any outcome.

## 1. Claim
Orders whose arm was chosen by the ENGINE price (the `dual.engine` route of a board challenger row) net above zero per filled
contract after the fee charged.

## 2. Population
`logs/engine_arm_orders/orders.jsonl`, `event = arm_order`, `ok = true`, `source = engine_v1`, with at least one fill, for games
starting at or after the later of the freeze and the switch-on. Family = series ticker; arm = `leaf_arm` of the engine route.
Net per filled contract = settlement value of the side bought minus fill price minus fee charged, held to settlement. Unfilled and
cancelled orders are reported (fill rate, fills vs non-fills: E1, E3) and are not in the net. Would-orders (`--dry`) never count.

## 3. Unit, rule, looks
- Cell = family x arm. Unit = game: the mean net of the cell's filled contracts in that game; games weigh equally.
- n = games with a fill. **n_max 210, looks at n = 53, 105, 158, 210.** Lan-DeMets O'Brien-Fleming-type, total one-sided alpha 0.05,
  boundaries z = **3.77, 2.54, 2.02, 1.72** (computed for equal quarters, 4,000,000 paths, seed 20261222).
- A look opens Tuesday 10:00 UTC on or after the day the n-th game (start order) started. Looks are read in order, once each.
- **SUPPORTED:** z (mean / (s / sqrt n)) is at or above the boundary **and** the cell passes BH q = 0.10 across the cells judged that
  day. **NOT SUPPORTED:** the 90% game-clustered bootstrap interval is wholly below zero. **COLLECTING:** otherwise.
  **UNDECIDED** at n_max, or when the season ends first: printed with n, sd and the smallest net that n could see.
- A result routes that cell (keep the engine arm / ride / no bet in those leaves). NOT SUPPORTED reads "hypothesis closed
  (H-ENGINE-ORDERS-1, cell), parked for R&D". No cell, market or arm closes.
- Cells are never pooled after the fact. A pooled test needs its own pre-registration.
- Scorer: `scripts/engine_orders_score.py` (box key `engine_orders_score_read`). Below a cell's look it prints only counts (orders,
  fills, games with a fill) and the stream-wide fills vs non-fills win rate (E3, descriptive, never a verdict). BH is applied
  across the looks that open on the same Tuesday. A look waits until every order of its games has a known fill and result.

## 4. Detectable effect at 80% power (net per filled contract)
Per-game sd is **not measured for this stream**. Two values are stated: 0.287, the committed per-game sd of MODEL_FADE on the
handicap-line families (`pooled_forward_1/POWER_TABLE.md`, held-out, not fills), and 0.50, the one-contract-per-game ceiling.
The first look replaces them with the measured sd; n_max and boundaries do not move.

| n (games with a fill) | boundary z | smallest net at 80% by this look, sd 0.287 | sd 0.50 |
|---|---|---|---|
| 53 | 3.77 | 0.182 | 0.317 |
| 105 | 2.54 | 0.095 | 0.165 |
| 158 | 2.02 | 0.065 | 0.114 |
| 210 | 1.72 | 0.051 | 0.088 |

The table applies to every cell below. Cells = the arms the frozen leaf map routes in non-thin leaves (count in brackets); a
cell outside this list that the engine route produces is logged and reported, not judged.

| Family (series) | Arm (routed leaves) | n_max | detectable at n_max (sd 0.287 / 0.50) |
|---|---|---|---|
| KXNBASPREAD | FADE (5), MOMENTUM (4), MODEL_FADE (1) | 210 each | 0.051 / 0.088 |
| KXNBATOTAL | MOMENTUM (5), MODEL_FADE (4), RIDE (3), FADE (3) | 210 each | 0.051 / 0.088 |
| KXNBATEAMTOTAL | MOMENTUM (4), RIDE (2), FADE (1), MODEL_FADE (1) | 210 each | 0.051 / 0.088 |
| KXNFLSPREAD | RIDE (9), FADE (3), MODEL_FADE (1) | 210 each | 0.051 / 0.088 |
| KXNFLTOTAL | FADE (6), RIDE (5), MOMENTUM (2), MODEL_FADE (2) | 210 each | 0.051 / 0.088 |
| KXNFLTEAMTOTAL | RIDE (9), MOMENTUM (3), FADE (2), MODEL_FADE (2) | 210 each | 0.051 / 0.088 |
| KXNHLSPREAD | FADE (4), MODEL_FADE (3), MOMENTUM (2), RIDE (1) | 210 each | 0.051 / 0.088 |
| KXNHLTOTAL | RIDE (7), MOMENTUM (3), FADE (2), MODEL_FADE (2) | 210 each | 0.051 / 0.088 |
| KXNHLGAME | MODEL_FADE (4), RIDE (2) | 210 each | 0.051 / 0.088 |

**Reachability (estimate).** Board games per week (box read 12-05): NBA 45.5, NHL 51.5, NFL 14.5. If every game gave a cell a fill,
NBA and NHL cells would reach 210 in about 5 weeks; a cell with fills in a quarter of games, about 20 weeks, past both seasons'
mid-April end. **No NFL cell can reach look 2 this season** (season ends 01-10 plus playoffs): NFL reads are look 1 at most, else
UNDECIDED. Fill rates for this stream are unknown until it runs.

## 5. Keeping the frozen populations sealed
Every row carries `source = engine_v1`, `book = ENGINE_ARM_ORDERS`, in its own log. Fixture proof:
`tests/test_w167_1_engine_orders.py`.

| Frozen or registered test | Its population filter reads | engine_v1 excluded by |
|---|---|---|
| H-POOLED-1 | settled shadow ledgers only (`pooled_1_look.py`) | no order log is read; a fed engine row is dropped (no `ts_utc`) |
| LEAF-MAP-FWD, LEAF-MAP-V2-FWD / router-v2 | settled shadow ledgers only | same; `slim` refuses an order row |
| H-EXEC-4 | `logs/arm_orders/orders.jsonl`, `book = ARM_ORDERS` | separate log and book |
| H-EXEC-5 | `logs/arm_orders/orders.jsonl` | separate log |
| H-DEMO-BOOK-EXEC-1 (draft) | reader names the game-arm and props logs | separate log. **Its draft prose says "every order" priced off the demo book: at freeze the window must add `source != engine_v1`.** |

Shared resources, not rows: (a) demo cash: an engine order needs $1,908 to remain (the game-arm raised day cap $1,500 plus the
props day cap $408); (b) demo book: the stream skips a market another stream already ordered that day. **Residual, not removed:**
another stream can order a market after the engine did; engine resting orders are cancelled by the placement rule
(`DEMO_FILL_CANCEL_AFTER_S`), so overlap is limited to that window.

## 6. Gates and caps (each derived for this stream)
Gates in order: family listed, demo host, kill switch, engine route (tree, side, known leaf), band at order time from
`draws.inputs_stamp.tip_utc`, one order per (leaf, market, UTC day), other-stream market, event and day cap, listing, cash,
ADR-0072 placement. Every skip is a counted reason.
- Stake $1.00 flat.
- Event cap $54: the widest ladder listed under one event in `exp_output/PRICE_ARCHIVE` 11-28 to 12-22 (KXNBATEAMTOTAL) x $1.
- Day cap $2,320: the widest one-game game-line board (NBA 43 spread + 46 total + 54 team total + 2 moneyline = 145) x 16 games.

## 7. Not tested here, and not built
Queue position, size, production book, real capital. The look scorer is `scripts/engine_orders_score.py`
(join: `arm_orders_read.make_join_inputs` and `placement/join.py`).
