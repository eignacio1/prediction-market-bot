# W185.1: the resting NO on NBA props has a forward record to fill

Built 2026-12-28. **Off. No order of any kind, nothing installed, $0.** Pre-registration `05_RESEARCH_EXPERIMENTS/EXP_NBAREST_001.md`
(committed before any row). Spec `SPEC.md`.

## What answers differently once switched on
| cell | today | switch on |
|---|---|---|
| `nba_player_points` T2 | no bet | resting NO one cent inside, **judged** |
| `nba_player_threes` T2 | no bet | resting NO one cent inside, **judged** |
| `nba_player_rebounds` / `_assists` T2 | no bet | the same row, logged, not judged |

One real night, every declared market before and after: `ONE_NIGHT.md`. T1 and T3 cannot hold this rule (it is placed once, about four hours before tip).

## The pieces
- **Declare:** the hourly NBA props run at :39 writes each order to `exp_output/PREGAME_SHADOW_NBAREST/orders.jsonl`, behind `PM_RESTING_ARM`
  (OFF). Off is byte-identical and the EXP-047 files are unchanged either way (tested). Board rows carry the same answer when on.
- **Score:** `scripts/resting_forward.py --run`, the morning after, from real one-minute trades; one line per order and per night; `--read` prints
  the record. An order not written before the game is never scored.
- **Server:** box keys `resting_forward_run`, `_read`, `_install`, `_readback`, `_uninstall`; cron `deploy/cron.resting_forward` at 15:32Z,
  registered as paused.

## Checks
- **Dress rehearsal** (`rehearsal.py`, 2026-03-29, live code end to end against stored trades): 124 declared, 124 scored, **0 orders differ** from a
  replay at the same minute. Judged: 69 orders, 57 filled, +$3.11 in both. Box score against settlement: 0 mismatches.
- **Memory:** scorer peak **51 MB** on 124 orders, with today's box store and with one three times the size. Bar 100 MB. Measured on a Mac.

## When it is judged
**92 game nights**, one look, one-sided 10%: about **2027-04-08** if the first night is January 1. A harm-only stop at 46. Last season's effect
(+1.88c an order, standard error 0.63c) gives 80% power only if it holds in full; at half it is 41%. Most likely outcome: not passed, parked.

## A night as one position (`night_risk.py`, 2025-26, seen data, one contract each, every order taken as filled)
| | most contracts | paid on that night (most it can lose) | worst 1% | 1-in-100 |
|---|---|---|---|---|
| points and threes | 91 (2026-03-08) | $43.79 | $28.02 | $24.79 ($10.79 if independent) |
| all four stats | 168 (2026-03-08) | $79.21 | $54.68 | $49.21 ($14.21 if independent) |

A night of 91 orders behaves like about 15 separate bets. **Most the rule should ever hold: 91 contracts a night** (about $44 at risk). Derivation:
one contract per order is all that was measured (no queue or depth data), one order per player and stat, so the largest judged night seen is the
ceiling. No real-money constant was borrowed. It is not enforced in code, because no code here can send an order. The worst judged night that
actually happened was -$5.31.

## Not verified, and limits
- No queue position or depth history: a print through our price is the only fill counted, and our own order's effect on the market is unknown.
- The strike is picked from the season mean in the box store. A stale store (the ESPN pull has been refused with 403) can change which strike is picked.
- The rehearsal cannot exercise strike choice: the stored history holds one strike per player and stat.
- Any manual run of the props job counts as that hour's :39.
- The board runs at 07:05Z and 14:30Z answer only for games already inside the window then; the record comes from the hourly run.
- "Pulled at the first injury-report change" needs report files already cached on the server; the scorer never fetches them.
- The installer has not been run, the scorer has not run on the server, and no live order row exists yet.

## Travelled
- **Down:** every NBA prop row the board writes can carry the answer.
- **Across:** the fill, settlement and record code is sport-free. The box check and the injury variant are NBA only; another sport needs its own reader.
- **Back up:** `fills.jsonl` holds each night's fills and results for the resting lesson. **Nothing reads it yet** (185.5's part).

## To run, in order
1. Add `PM_RESTING_ARM=on` to `deploy/demo_fill.env` (window or operator call; it only logs).
2. `resting_forward_install` (needs the operator's approval of that task by name), then `resting_forward_readback`.
3. After the first game day with rows: `resting_forward_run`, `resting_forward_read`.
