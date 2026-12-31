# W188.1 SPEC: the race between the old price and the new one

Written 2026-12-30, before any code, pull or score in this block. Shadow only: no order, Kelly 0, $0.

## Expert sheet
- Discipline: forecast comparison (M1, M10), sequential reading (M4), data engineering on the 1 GB server (M9). Terms: proper score, paired difference, cluster (game), look, too early.
- Method: paired Brier difference per market, averaged inside a game, then across games; whole-game bootstrap (`quant/inference.cluster_bootstrap`); two fixed looks. Rejected: pooling markets (a game with 200 props would
  outvote one with 20); log score (one 0.99 miss decides it); a daily running interval (read every morning, it crosses zero by luck).
- Evidence standard: both sides on the same ticker, the same row time, the same quote; every unpaired market and game counted.
- Reference class: 187.1's judge (533 NBA games, gain 1.07 squared points, half-width 0.15); Diebold-Mariano on score differences; Choe and Ramdas on sequential comparison (arXiv 2110.00115), which is why a daily verdict is not allowed.
- Failure mode 1 here: one side saw later news (the late pass moved only the first price).
- Failure mode 2 here: football's second ledger sits on the market's line, so the market races itself.
- Failure mode 3 here: a winner called on ten games, or a miss averaged over markets instead of games.
- Failure mode 4 here: a sealed result read by the scorer (spread and puck-line contracts; NBA props from 2026-11-01: price, fill, settlement).
- Model this specialist starts from: a fixed pre-declared test per sport, not a dashboard of many metrics.
- Have: both ledgers' row schema, saved games, `results_back`, two saved nights. Lack: any night where the second price ran on the server; a season of paired chances.

## Which rows pair
- Key: (ticker, ts, row_source). The second pass is stamped with the first's time; a late pass now writes both, at one time.
- One pair a market a game: the latest common time before the tip (`board_ledger_settle.tip_of`). If the first ledger has a later row than that, the market is counted `second_stale`; the common pair is still the one scored.
- `board` row preferred over `shadow` for a ticker at that time. Combos are left out and counted.
- A market is paired when both chances exist and the result is known. Otherwise one counted reason: `no_second_row`, `no_first_row`, `second_unpriced`, `first_unpriced`, `no_result`, `sealed`.
- A game with a price on one side only is listed, never dropped.

## Which file is the new price
- NBA, NHL: `engine_p` of `..._SECOND.jsonl`.
- NFL: `own_p` of `BOARD_OWN_CENTRE.jsonl` at the same (ticker, ts) where a row exists, else the second ledger's `engine_p`. `own_centre.side_log` writes our margin to its own file and never into either ledger.
  NFL's old price is the first ledger's `engine_p`, whose game lines sit on the market's line.
- Kalshi: the mid of the first row's bid and ask (the same quote for both). None for NBA player props from 2026-11-01: their quotes are never read.

## The miss
- Yes/no markets: (chance - result)^2, x100. Game = mean over its paired markets of (new - old). Sport = mean over games. Negative = new is closer. Kalshi is printed beside, on the markets that have it; it decides nothing.
- Game number: |our margin - final margin| + |our total - final total|, from each side's saved game (NFL new margin: the own-centre row's `our_margin`). Never from a spread contract. New minus old, a game.
- NBA props from 2026-11-01: the result comes from the box score and the ticker's strike, never from Kalshi.

## The promotion rule (one version, this one)
A sport is judged at **two looks only**: the first morning it has N paired games on at least 10 game days, and the first morning it has 2N. Interval: 95% two-sided, whole-game bootstrap (b=2000, the toolbox seed). Two looks at 2.5%
one-sided keep the chance of a wrong "closer" at or under 5%.

| Sport | N | 2N | First look, at the earliest |
|---|---|---|---|
| NBA | 75 | 150 | about 10 nights after the second price is on |
| NHL | 75 | 150 | about 10 nights after the second price is on |
| NFL | 48 | 96 | not this season (13 playoff games left); 2027, about week 4 |

- **closer** (the new price leads the sport's cells): at a look, the whole interval of the chance miss is below zero AND the game-number miss is not clearly worse (its interval is not wholly above zero).
- **further** (old stays, the page names the piece): at a look, either interval is wholly above zero.
- **too early**: any morning before the first look, and after a first look that shows neither (the second look is still to come). No verdict word is printed between looks.
- **no difference shown**: neither at the second look. The old price stays.
- The verdict is stored at the look and does not change between looks. Changing N, the measure or the interval after the first scored night is a new block.
- What applies it: a sport is added to `PM_BOARD_SECOND_LEADS` (Wave 189). `PM_BOARD_SECOND_PRICE` runs the second price and changes no choice.

## Size
The smallest gain found 4 times in 5 at a look is (1.96 + 0.84) x sd / sqrt(N), sd = the spread of the per-game difference. The replayed nights give a first sd per sport (RESULT, step 6); with a handful of games it is rough and moves no number above.

## Game pieces
A miss is filed by sport, kind (winner, total, team total, player stat) and piece: `players` for player markets, `game` for game markets, `tails` when either side's chance is under 0.10 or over 0.90.
