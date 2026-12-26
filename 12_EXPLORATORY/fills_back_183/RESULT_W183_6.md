# W183.6 RESULT: what a bet costs and whether it fills (EXPLORATORY)

2026-12-26. Demo/shadow only, Kelly 0, no order, no switch, nothing installed. SPEC committed first (`4285b0a`).
Numbers: `results.json`, `picks.json`. One-page table: `COSTS_ONE_PAGE.md`. Rerun from the repo root:
`PYTHONPATH=src python3 scripts/fills_back_build.py && PYTHONPATH=src python3 12_EXPLORATORY/fills_back_183/picks.py`
(input hashes are in `results.json`; no random step).

## Cost and fill by kind of bet (all hours and prices)

Cents per contract. Take = half spread + taker fee, over mid. Fill = a bid resting 30 min at the best price, worst place in line
(best in brackets). Rest cost = maker fee less the 5-min move after a fill. `b` = borrowed from the neighbouring kinds.

| Kind | Take | Fill % | Rest cost |
|---|---|---|---|
| NBA moneyline | 1.9 | 22.1 (92) | 1.1 |
| NBA spread | 2.7 | 10.1 b | 0.9 b |
| NBA total | 2.9 | 5.8 (16) | 0.6 |
| NBA team total | 4.7 | 1.5 (6) | 0.9 b |
| NBA props: points / rebounds / assists / threes | 3.6 / 3.8 / 3.8 / 4.0 | 10.1 (24), rest b | 0.6, rest b |
| NFL moneyline / spread | 2.4 b / 2.4 | 3.7 b | 0.6 b |
| NFL total / team total | 2.4 / 1.7 | 5.1 (45) / 2.0 (19) | 0.6 / 0.6 b |
| NHL moneyline / puck line | 2.2 / 2.0 | 9.0 (76) / 5.2 b | 0.8 / 0.1 b |
| NHL total / team total / points | 1.9 / 2.1 / 2.4 | 5.6 / 1.6 / 4.3 | 0.2 / 0.1 b / 0.1 b |

Errors, price ranges and hour bands are in `lessons/execution.jsonl` (1,011 rows; 663 borrowed and marked). One-sided books and
spreads over 20c are not costed: 17-27% of NBA prop quotes. Demo fill, apart and never read by a choice: NBA 5.8%, NHL 1.3%, NFL 25.4%.

## Picks changed

`arm_costs/choice_cost.py` on the old map (`leaf_map.json`) arms, thin leaves left out:

| Sport | Unchanged | No bet -> resting bid | Take -> rest, same arm | Other |
|---|---|---|---|---|
| NBA | 48 | 12 | 0 | 0 |
| NFL | 51 | 10 | 2 | 0 |
| NHL | 31 | 12 | 1 | 2 (the map's own rule, not cost: they differ with every cost set to zero) |
| MLB | 7 | 0 | 0 | 0 |

One slate (NBA 2026-04-10, 108 markets): bets 74 -> 99, 25 changed. BKN at MIL: `MIL1`, `MIL4` spreads and `MIL121` team total go
from no bet to a resting bid worth 0.03-0.04c an order; the takes (`MIL10` spread 1.0c, total 209 4.3c) stay takes.

**What this means.** Cost and fill change no good take: with 2-10% fills a resting bid almost never beats taking a positive arm.
It adds resting bids on arms that lose by less than the taking cost, worth 0.04-0.06c an order on average in NBA and NFL. The old
map's nets carry no error and are not significant (W173.7), so **these added bids are not a reason to bet**; they show where the
cost, not the price, decided the no. A kind that never fills adds nothing, which is the "loses its place" rule; it cannot remove a
positive take.

## Older numbers replaced

Taking cost 1.5-2.3c / 4-8c (W106.2) and the flat 2.5c and +0.50c resting (W174.1): replaced by the table above. The W166.3 arm
cost table still has 0 rows and is not filled here. Details per wave in `COSTS_ONE_PAGE.md`.

## Method and failure modes checked

M3 + M4 (`variance.partial_pool`, game-clustered) + M5. Checked: wide or one-sided mids (dropped and counted); demo read as real
(separate name; tested that no choice reads it); thin kinds on their own noise (under 20 games never stands alone); no outcome
column loaded (`usecols` / `columns` named; `net` and `take_net` never read); production vs demo kept apart.

## Not verified

- **The join against the exchange's counts (step 1) was not re-run.** Demo rates are copied from the box's `fill_cause_read` of 12-09.
- Nothing connects our own fills to a tree yet: still **0 of 5** order streams. Real fill and cost come from public trades; the
  nightly line refreshes only the demo rate, and it is not installed.
- Queue position is not observed; fill is a worst/best range. A 30-min rest only; post-then-take is not scored.
- MLB quotes are thin (134 rows a kind). NHL puck line take comes from 906 intents' spreads, not a season of quotes.
- Old map nets were computed with W92 fees. The nightly job's memory is not measured on the box.

## For the merge

`lessons/execution.jsonl` is force-added: `.gitignore` ignores every `*.jsonl`, so a new lessons file written by a later job
would silently stay uncommitted. `tests/test_box_tasks.py` has two names added to its own-write list (not a file in this
block's ownership). The builder is `scripts/fills_back_build.py` because exploratory scripts may not write into `src/`.

## OPEN FOR THE WINDOW

The shared choices format has no take/rest field, so `reprice` returns it beside the file. A block that applies costs live needs
one in `one_machine.py`.

travelled: down - take cost, rest cost and fill for every sport, market and band the old map bets; across - 663 rows borrowed from
neighbours; back up - **not closed**: a fill of ours still changes no tree.

## TO RUN (keys are not on main until this merges)

`fills_back_nightly_run` (one pass, writes nothing, prints peak memory; 200 MB cap). `fills_back_install` is prepared and needs the
operator's approval by name; it also refuses on a red memory gate.

LIBRARY: nothing new
