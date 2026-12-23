# W174.5 — breadth by dollars

EXPLORATORY, 2026-12-23. Plan and expert sheet: `PLAN.md` (committed before any pull). Code: `pull.py`, `rank.py`, `dryrun.py`. Table: `ranking.csv` (234 rows). Raw: `out/families.json`, `out/dryrun_{off,on}.json`. No outcome was scored; no DESK row.

## Answer first

- **Next to build: NFL player props.** TD, receiving yards, rushing yards and receptions are 12 registered cells with no runner, about $5.6M a day, and the engine already prices them. NFL has few games left this season, so they are built early or they log little.
- **The most money is in combos** (about $100M a day on the tape, more than all our single-game families), and no engine of ours can price the cross-game kind. That is a pricing decision, not a cell build.
- **NHL player props now produce rows** in a dry run (0 → 565 on five October games). The switch is OFF. The model sits below the mid on points.
- **18 of the 91 unbuilt cells should come off the plan** (small, wide, or bucket markets). 24 MLB cells wait for spring.

## How to read the dollars

- Dollars a day = contracts × YES price, over 14 days. NBA, NFL, NHL: games of Dec 9–22. This is a holiday-season window, not a season average.
- Price per contract is the mean of hourly-candle prices at contract-weighted sample points. Pre-game and in-game are split by the share of hourly candles before the start.
- Combos are not in any series query; their figure comes only from 100 random pages of the public trade tape. The tape is noisy: per family it differs from the candle figure by up to about 5×. Totals: combos $100M a day (90% range $83M–120M); our single-game families $76M ($50M–105M).
- On the same combo prints, taker-side dollars were $499M, 5× the YES-price figure. I have not established what `taker_side` means on combo prints, so nothing about who buys combos is read from it.
- **MLB dollars are not measured.** 223 of 226 cached MLB game events came back with no markets attached. MLB's $0 rows in the CSV mean "unknown".
- The CSV's maker fee for series missing from `quant/kalshi_fees.json` is the standard fee, which `money.fee_rate` charges by default. It may overstate the cost.
- "Buyer" is measured only where W172.1 sampled the family. Every other row is labelled `inferred`.

## The ranking (top of `ranking.csv`)

| rank | family | $/day | pre-game $/day | engine | registry | W172.1 resting-side net, ¢ (judge) |
|---|---|---|---|---|---|---|
| 1 | cross-category combos | $91.3M (tape) | n/a | no | 3 unbuilt | not measured |
| 2 | NBA winner | $24.8M | $3.0M | yes | logging | −9.8 |
| 3 | NFL winner | $24.2M | $4.1M | yes | 7 cells, 2 unbuilt | −13.5 |
| 4 | combos, second series | $9.0M (tape) | n/a | no | **not listed** | not measured |
| 5 | NFL spread | $7.0M | $3.2M | yes | 7 cells, 2 unbuilt | not measured |
| 6–9 | NBA spread, NBA total, NHL winner, NFL total | $3.4M–4.5M | $0.6M–1.1M | yes | logging | total +1.7; NHL winner +7.8; NFL total −2.3 |
| 10 | **NFL TD** | $2.4M | $1.1M | yes | **3, all unbuilt** | −6.1 |
| 11 | NBA points | $2.0M | $0.3M | yes | logging | +1.7 |
| 12–13 | **NFL receiving, rushing yards** | $1.3M each | $0.3M each | yes | **3 + 3, all unbuilt** | not measured |
| 14 | NHL total | $1.25M | $0.2M | yes | logging in part | +0.6 (the one passing pool) |

The pre-start spread is 1–2¢ on every family in the top 40 that has one.

W172.1 judge figures mostly span zero; only NBA 3PT (−6.7) and the NBA and NFL winners are clear of it. A negative number means the resting side lost there.

## Traded by Kalshi, absent from our registry

197 of the 234 rows have no registered cell, about $20.5M a day. The ones that matter:

| group | families | about $/day | engine today |
|---|---|---|---|
| Combos, second series | `KXMVECROSSCATEGORY0` | $9.0M | no |
| First-half spread and total, NFL and NBA | `NFL1HSPREAD` `NFL1HTOTAL` `NBA1HSPREAD` `NBA1HTOTAL` | $2.6M | no: no period draws |
| NBA quarters | `1QTOTAL` `1QSPREAD` `3QTOTAL` `2QTOTAL` `3QSPREAD` and others | $1.5M+ | no: no period draws |
| NHL players | `NHLPTS` `NHLAST` `NHLGOAL` | $0.74M | yes, behind the new switch |
| Champion futures | `KXNBA` `KXNFLAFCCHAMP` and others | $0.5M+ for NBA alone | not classified |
| Half winners (only one can win) | `NBA1H` `NBA1Q` `NFL1H` | $0.78M | no |
| Longshot scorers | `NFLFIRSTTD` `NHLFIRSTGOAL` | $0.34M | no: scorer order not drawn |
| "PROT" variants | `NFLTDPROT` `NBAPTSPROT` | $0.15M each | no: variant not defined in our pricer |

NHL saves trade almost nothing (`NHLSAVE` $10k, `NHLSAVES` $0). Kalshi lists no NHL shots series, so no shots price was built.

## Order: ten to build next

Hours are my estimates for one terminal and are not measured. I did not check what a new cell runner needs beyond the price.

| # | family | cells | $/day | reason | hours |
|---|---|---|---|---|---|
| 1 | NFL TD | 3 | $2.4M | largest unbuilt; 46% pre-game; priced | 2, including the shared prop runner |
| 2 | NFL receiving yards | 3 | $1.3M | same runner, priced | 0.5 after #1 |
| 3 | NFL rushing yards | 3 | $1.3M | same | 0.5 |
| 4 | NFL receptions | 3 | $0.6M | same; only 4 boards open at the pull | 0.5 |
| 5 | NHL points | not listed | $0.33M | layer built; needs registration | 2 |
| 6 | NHL goals and assists | not listed | $0.41M | same layer; goals are 59% pre-game | 1 after #5 |
| 7 | NBA PRA | 3 | $0.18M | priced, 59% pre-game | 1 |
| 8 | NFL pass TDs and rush attempts | 6 | $0.33M | cheap once #1 exists | 0.5 |
| 9 | First-half spread and total | not listed | $2.6M | needs period draws in the NBA and NFL engines first; NBA is about 90% in-game | 6+ |
| 10 | NHL team total | 3 | $0.07M | priced; one new board for NHL | 1 |

- **Timing:** NFL's regular season ends in early January, then 13 playoff games. Items 1–4 and 8 are worth building this wave or not this season.
- **A counter-argument the window should weigh:** `PDTP_EDGE_ASSESSMENT.md` stops breadth builds that serve neither T1 (sell combos) nor T3 (thin markets). Items 1–4 are thin derivative markets of the T3 kind, but T3's hypothesis is closed. This order is by dollars and coverage (B1, B4); it claims no profit.

## The 91 unbuilt cells

| what | cells | call |
|---|---|---|
| NFL TD, receiving, rushing, receptions, pass TDs, rush attempts; NBA PRA; NHL team total | 24 | **build** (order above) |
| NBA and NFL winning margin | 6 | **drop:** about $40k a day each, exclusive buckets, the thinnest boards |
| NFL pass completions, interceptions, attempts; rush + receiving yards | 12 | **drop:** $40k–75k a day each |
| Game-line cells in other bands (NFL 8, NHL 6) | 14 | **last:** those boards already log; raises B1, adds no new board |
| Combos (cross-category, multigame, single-game) | 11 | **take out of the build order:** they wait on a pricer and T1 is parked |
| MLB | 24 | **defer to March 2027:** season idle and dollars unmeasured. Not dropped on evidence. |

Dropping means off the Wave 175–181 plan, not out of the registry. The window decides.

## The fix: NHL player props

**What was wrong:** `NhlBoxSource` passed `players={}`, and `player_layer_v1.py` had no caller.

**What changed:** `player_layer_v1.box_player_layer` builds the inputs (expected lineup = last 10 box lines before `as_of`; league rates from seasons 2021–2024; only games finished at least 4 h before `as_of`). `board_draws/box_sources.py` calls it. `board_draws_v1.py` needed no edit.

**Switch:** `PM_NHL_PLAYER_DRAWS`, **default OFF**, classified in `scripts/running_inventory.py`. Off, the output is byte-identical (tested). Nothing was installed on the box.

**Dry run**, five finished games (Oct 17–31):

| | before (OFF) | after (ON) |
|---|---|---|
| Player rows | 0 | 565 (111–115 a game) |
| Team draws hash | same | same |
| Peak memory (Mac) | 149 MB | 226 MB (**+77 MB**) |

| series | tickers | priced | model − mid: mean / median / mean abs | inside the spread |
|---|---|---|---|---|
| `KXNHLGOAL` | 245 | 219 (26 player not in draws) | −0.008 / −0.015 / 0.040 | 36 |
| `KXNHLPTS` | 230 | 226 | −0.035 / −0.033 / 0.057 | 26 |

The mid is **one hour before the start**, not the closing mid the plan named. This agrees with W164.4: ride the mid on anytime goal and point.

**Settlement rule** (`NHLPLAYERSTAT.pdf`): overtime goals count; shootout attempts and goals do not; only officially credited stats count (own goals are not mentioned); a player who never enters resolves at the last fair price.

**Known gaps**
- The layer gives no overtime goals to players, so it prices goals and points low. How much of the bias above that explains was not measured.
- Each prop is priced alone (GG-2155: home/away goals in the joint draws have the wrong sign). **Turning the switch on would also let `price.py` price combinations with NHL player legs**, and nothing stops that today. Add that block before the switch goes on.
- Lineups come from past box lines, so a late scratch is still priced. October games had no named starting goalie (the goalie snapshots start Nov 10).
- `board_draws/legs.py` still says NHL player stats are missing (`players={}`); that file is not this block's.

## Not verified

- MLB dollars.
- Assists and saves against market quotes (none collected).
- Box memory with the switch on; the 77 MB is a Mac figure and the box gate is already tight.
- Dollars for a normal week, or any week outside the window.
- Whether `quant/kalshi_fees.json` is current for the unlisted series (`scripts/refresh_kalshi_fees.py`).
- Fill odds anywhere. Volume says people trade, not that we would be filled.

## Method

M7 (dollars, and who is on the other side), M2 (the W160.4 skater layer, no tuning), M9 (nothing after `as_of`; unmatched names counted), M14 (a price counts only if `board_draws.price` finds it under the leg's own key). Failure modes from the plan were checked: contracts vs dollars, window stated, accented names dropped silently (found and fixed: both spellings are now matched), switch-off output, Mac vs box memory.
