# W174.3 — Selling a whole first-scorer board (12-23)

**Short answer: not shown.** The asks add to well over $1, but a seller only collects when somebody buys, and on the judge
boards the worst-place-in-line seller is not clear of zero. Exploratory, demo money nowhere, no order placed.

| Question | Answer |
|---|---|
| Can only one line pay, so the board is worth at most $1? | **No, not proven.** 3 NFL boards paid two "yes" lines, and non-players settle at a fair price, so many boards paid more than $1. |
| Do the asks add to more than $1? | Yes. Median 2 h before the game: NFL $1.14, NHL $1.25. |
| Do the bids alone add to more than $1 plus fees? | On **1 board of 79** (the Super Bowl). Dollars we can prove were sellable: **$0**. |
| Sell into the bids | **-35c** per dollar [-64, -8] on 36 judge boards. Loses. |
| Sell at the ask, last in line | **+10.5c** per dollar [-35, +52]. $80 on $756 sold. **Not clear of zero: bar not met.** |
| Sell at the ask, first in line | +16.7c [+3.6, +30]. $461 on $2,761 sold. Without the best 3 boards: +8c [-4, +20]. |
| Dollars a night at 100 contracts a line | NFL $18 to $54; NHL $0 to $87. The low end is noise around nothing. |
| Money locked to do it | Selling YES means buying NO: about $13,000 (last in line) to $52,000 (first) held across 36 boards to make $80 to $461. |

**Power.** The pull reached its call cap at **79 of 140 boards** (43 fit, 36 judge). The block's 1c-a-dollar detection was not
reached: the worst-place interval is about ±44c wide.

## 1. Exclusivity (every listed, finished board before 11-01)

| | Boards | No line "yes" | One | Two | Mean paid per $1 board | Max | Boards paying over $1 |
|---|---|---|---|---|---|---|---|
| NFL first TD | 393 | 33 | 357 | 3 | $0.95 | $2.00 | 184 |
| NHL first goal | 1,212 | 227 | 985 | 0 | $0.84 | $1.93 | 469 |

- The two-winner boards are return touchdowns that paid both the player and his team's D/ST: 25DEC07SEAATL, 26JAN17SFSEA,
  26SEP27MINTB.
- A player who does not play settles at the fair market price, not at zero. Mean such payout is about 3c a line; the largest 90c.
  189 NFL and 545 NHL boards carried at least one.
- "No yes line" boards include unlisted scorers. A "No touchdown / no goalscorer" line was listed on 381 NFL and only 135 NHL
  boards. 151 NHL boards paid nothing at all.
- So "a payout that cannot exceed $1" is false. "Usually exactly one winner" is true.

## 2. The sums (79 drawn boards, medians)

| | 6 h bid / ask | 2 h bid / ask | Last quote bid / ask | Highest bid sum |
|---|---|---|---|---|
| NFL | 0.49 / 1.13 | 0.60 / 1.14 | 0.63 / 1.27 | 1.21 |
| NHL | 0.00 / 1.26 | 0.02 / 1.25 | 0.11 / 1.43 | 0.90 |

Ask sums use only boards where every line had an ask. Taker fees on a whole board ran about 3 to 4c on NFL.

**Risk-free sales: one board**, KXNFLFIRSTTD-26FEB08SEANE (fit half), at all three hours.

| Time | Bids added | Fees | Left per set | Lines with a sale at the bid or better that hour |
|---|---|---|---|---|
| 6 h | $1.16 | $0.074 | +8.6c | 13 of 22 |
| 2 h | $1.21 | $0.077 | +13.3c | 20 of 22 |
| Last | $1.17 | $0.075 | +9.5c | 18 of 21 |

Proven size is zero, because at least one line had no such sale in the hour. Hourly candles carry no depth, so there may have been
size on screen. Where lines did trade, the median was 6 to 198 contracts, so this is pocket change either way.

## 3. Who overpays (every taker-YES print before the game, all 79 boards)

Buyers of YES paid $2.47M and got back $2.07M: **-23c** per dollar [-41, -2.5]. The resting seller's side, after maker fees, made
+14.8c per dollar [-5, +33].

| Price paid | Paid | Returned | Seller per dollar |
|---|---|---|---|
| Under 5c | $401k | $84k | +77c [+52, +90] |
| 5 to 10c | $1.27M | $696k | +43c [+7, +78] |
| 10 to 20c | $710k | $1.29M | -83c [-182, +21] |
| 20c and up | $97k | $0.3k | +98c, **88% of it one board** |

- **It is the longshots.** Under 10c the overpayment is visible; from 10 to 20c the sign flips.
- By time: over 6 h before +5c [-32, +29]; 6 h to 2 h +14c [-12, +43]; last 2 h +19c [+2, +34].
- NFL +14.8c, NHL +14.4c. Fit half +22c, judge half +6.5c [-32, +44].
- Gross of fees the worst single board lost the sellers $188k and the best made $170k. Luck does matter.

## 4. The resting seller (the primary)

Rest a YES offer at the 2-hour ask on every line, 100 contracts, until the game starts, filled only by real taker-YES prints.
"Last in line" counts only prints above our price; "first in line" counts prints at or above it.

| Cut | Last in line | First in line |
|---|---|---|
| **Primary, judge 36** | **+10.5c [-35, +52]** | +16.7c [+3.6, +30] |
| Without the best 3 boards | -16c [-64, +33] | +8c [-4, +20] |
| Post at 6 h | +42c [+7, +76] | +17c [+5, +29] |
| One cent under the ask | +10c [-10, +31] | +4c [-11, +19] |
| NHL with no maker fee | +11c [-35, +53] | +17c [+4, +31] |
| Fit 43 | +22c [-11, +58] | +27c [+13, +41] |
| All 79 | +16c [-13, +43] | +22c [+12, +32] |
| Judge NFL 20 | +14c [-38, +60] | +13c [-3, +28] |
| Judge NHL 16 | -0.2c [-123, +98] | +25c [-0.4, +51] |

- The 6-hour row is clear of zero at both ends. It is one of several secondary cuts, on $819 sold at the worst end. It is a
  candidate for a new test, not a result.
- Last in line, 148 of 779 offered lines filled; first in line, 592.
- Mild adverse selection: a line that went on to pay filled 25% / 82% of the time, one that did not 19% / 76%.

## 5. Season boards open now (quotes only, 12-23 17:08Z, `season_boards.json`)

No season board's bids beat $1 plus fees.

| Board | Lines | Bids / asks | Months | Cash cost of holding, per $1 |
|---|---|---|---|---|
| Super Bowl | 18 | 0.93 / 1.11 | 1.7 | 0.04c |
| NBA title | 30 | 0.90 / 1.21 | 7.2 | 0.24c |
| NHL title | 32 | 0.90 / 1.22 | 6.2 | 0.21c |
| World Series | 30 | 0.89 / 1.09 | 10.3 | 0.39c |
| NFL conferences (2) | 8, 10 | 0.96 / 1.04-1.06 | 1.5 | 0.02c |
| NBA conferences (2) | 15 | 0.92-0.97 / 1.07-1.12 | 6.2 | 0.06-0.17c |
| NHL conferences (2) | 16 | 0.90-0.99 / 1.15 | 6.2 | 0.02-0.21c |
| NFL / NBA MVP | 49, 54 | 0.98-0.99 / 1.47-1.54 | 2.7, 7.2 | 0.02c |
| NFL rookie awards (2) | 43, 40 | 0.97-1.02 / 1.38-1.45 | 3.2 | under 0.03c |
| Win margin, NFL / NBA (mean of 4 / 16) | 7, 8 | 0.72-0.87 / 1.05-1.14 | - | - |

Contracts at the touch and dollar sizes per board are in the JSON. The holding cost shown is on the unsold part,
(1 - bids) × 4% × months / 12; a seller of every line at the ask would tie up far more, for the whole term. MLB league, MVP and
Cy Young boards and the AFC East had no open event.

## What was not verified

- 61 of the 140 planned boards were never pulled.
- Queue position and depth: nothing public has them. "Last" and "first" are bounds.
- Hourly candles: a "2 h quote" can be up to 6 h old, and bids from one hour are not all live at one instant.
- The "bid or worse" size rule in the SPEC was run as sales at the bid **or better for the seller** (price at or above the bid).
- `money.fee` has no row for KXNHLFIRSTGOAL and charges it a maker fee; the venue's series record says it has none. Both are
  shown. No fee table was edited; the missing row is
  in the handoff for the window.
- The NFL schedule (nflverse `games.csv`) and the NHL schedule (`exp_output/NHL_EVENTS/`) are local inputs, not committed, as are
  the raw pulls in `cache/`.
- "Nights" for the NFL are game dates.

## Verdict

The hypothesis "selling a whole first-scorer board at the ask collects the surplus" is **not shown at this sample** and is parked
for R&D (DESK-EXCL-BOARDS). Two things to test next, each pre-registered first: offers resting from 6 h out, and longshots only
(under 10c).

## Reproduce

`python3 pull.py lists && python3 pull.py boards` (about an hour, resumable), `python3 season.py`, `python3 score.py`,
`python3 -m pytest test_score.py`. Call budget used: about 3,554 of 3,600.
