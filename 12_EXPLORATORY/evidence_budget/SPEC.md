# W172.4 evidence budget: spec (committed before any new number)

EXPLORATORY. Challenger only, Kelly 0, no order. No frozen test is changed, stopped or re-read. No sealed outcome is read.
Seen before writing: the 64 rows of `scripts/forward_look_ledger.py --json` (inputs, not results) and the H-DESK PREREGs.

## 1. Sorting rule (one call per ledger row, first rule that matches)
1. **REACHES (date)**: a recorder is on now, and the games it can collect by the end of this season (NFL 2027-02-07;
   NBA / NHL regular season mid-April 2027; MLB rows: the 2027 season) meet the test's own judged n. Date = the test's
   decision look.
2. **HISTORY**: the claim uses only market prices, spreads and settlements (no forecast of ours, no fill, no routing
   record), and free history holds them. The series and seasons are named.
3. **NEEDS OUR ROWS**: it scores our forecast, routing, orders or fills, so history cannot answer it, and it can still
   reach its n within 2026-27 and 2027-28 (with a switch or recorder where one is missing, which is named).
4. **PARK**: neither. What is lost is stated. A recommendation only: the test stays as written.

"Games it will have" is the ledger's projection, which is a ceiling (every game from the start date), not a measured
rate; where a PREREG states a lower supply, that is used. Smallest visible effect: a one-test 80% power figure scaled
from the test's own (effect, n) as effect x sqrt(n needed / n supplied); "not stated" where the test registers none.
A row the sources do not settle says so.

## 2. Late entry on history
- Markets: `KXNBATEAMTOTAL` (2025-26, and 2026-27 games starting before 2026-12-23) and `KXMLBTEAMTOTAL` (2026).
  Target 500 games per sport, random order, seed 1724, sports alternated so the 2,000-call cap cuts both equally.
- Rungs: two per game, one team (seed). Probe the middle strike of that team's ladder, read its first mid, then take
  the adjacent strike in the direction of 50c. This stands in for "the two rungs nearest 50c at the first quote":
  finding those exactly needs every rung's candles, about 8x the cap. The first-mid distribution is reported.
- Candles: hourly, 36 h to start. A quote at horizon h is the last candle ending at or before start - h and no more
  than 1 h older, two-sided and uncrossed. Horizons 24h, 6h, 2h, last (the last candle ending at or before start).
  First quote = the earliest two-sided candle in the window.
- Start: the venue's milestone `start_date` (as `market_calibration/builder.py`), else ticker time ET (MLB) or
  expected expiration minus 3 h (NBA). The rule's agreement with `rows.parquet` `start_ts` is reported.
- Sides, fixed at the first quote: favoured = the side with mid above 0.5 (RIDE's proxy), other = its complement
  (FADE's proxy). A rung at exactly 0.5 takes YES as favoured. Cost = price taken at the touch (ask of that side) +
  exact taker fee (`quant/money.fee_rate`, unrounded).
- Measure: saving = cost at the earlier horizon - cost at the later one (positive means waiting was cheaper), for
  24h>6h, 6h>2h, 2h>last, 24h>last, 6h>last, on rungs holding both quotes. Game = mean over its rungs; 90% interval,
  t on game means. No multiplicity correction: descriptive.
- Split: saving = price drift (change in the side's mid) + spread narrowing (change in half the spread) + fee change.
- Outcomes are never read: the settlement fields of the market lists are dropped on read.
- This is a proxy for H-DESK-LATE-1 / LATE-MLB-1 / MID-1. It does not replace their looks: their baseline is our
  first routed decision, not a fixed hour, and their rows are forward.

## Dated note, 2026-12-22, written before the scored run

The first smoke test (partial pull, rule start only) showed NBA "last" quotes that had already resolved. Cause: the pull
took the header's rule (expected expiration minus 3 h) and that rule is 3 h late on markets whose expected expiration is
start + 3 h rather than start + 6 h. This SPEC already names the milestone `start_date` first; the scored run uses it,
and the rule only where a game has no milestone. Nothing else changes. The smoke-test numbers are discarded.


Second dated note, same day, also before the scored run: the wave's fee addendum replaces `quant/money.fee_rate` with a
taker fee of 0.07 x p x (1-p) a contract on every series used here (the repo table still says half for MLB, which has been
full again since 12-14). `money.py` and the table are block 172.6's and are not edited.
