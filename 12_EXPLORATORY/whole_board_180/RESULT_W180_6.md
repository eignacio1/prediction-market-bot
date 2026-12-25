# W180.6 — Whole board, price to tree (RESULT, 2026-12-25)

BET TEST: routing. Every row ships `NO_BET`. No order, no score, no install. SPEC and the cell map (seven D6 layers, file:line): `SPEC.md`.

## Verdict
- One decision path now covers NFL, NBA and NHL, game lines and player props: `board_draws/challenger.py::prop_decision`. Each row carries `NO_BET` with its
  reason and what ride, fade, momentum, model and a resting order would each cost at the quote.
- **10 cells registered SHADOW** (not 17): registry 96 unbuilt → 86, shadow 80 → 90.
- **None of the 10 has been proven writing on the box by this change.** End to end is shown on saved slates and in a test only.
- **The facts column is empty on the box until `PM_BOARD_FACTS` is switched on** (OFF, window's call).

## Path, one row (saved real slates, this Mac)
| Layer | Football moneyline `KXNFLGAME-26DEC24HOUPHI-HOU` | Receiving yards `…PHIDGOEDERT88-80` | Hockey points `KXNHLPTS-26OCT15BUFTOR-BUFJDOAN91-1` |
|---|---|---|---|
| quote | 0.75 / 0.76 | 0.02 / 0.06 | 0.40 / 0.44 (typed in: an October market, no saved quote) |
| our price | none: `no_draws_for_game` (no draws on the Mac) | same | same |
| facts, game | 31 filters | 31 filters | 12 filters, goalie unknown |
| facts, player | n/a | error `no_nfl_pbp_or_roster_store` | 5 of 6 filled; `mate_out` unknown |
| decision | NO_BET / no_tested_rule | NO_BET / no_tested_rule | NO_BET / no_tested_rule |
| arms priced | ride YES 0.76, fade NO 0.25 | ride NO 0.98, fade YES 0.06 | momentum, model, rest carry their reason |
| band | none (slate carries no tip time here) | none | T1 |

Lost fields = the work list: our price and band cannot be shown locally for NFL/NBA (box has both: 12-24 07:05Z run priced NBA 510/765, NFL 116/204, NHL 165/165);
momentum needs a second quote; NFL and NBA player facts need box data stores. The NHL player markets had 0 open on the saved 12-25 slate.

## Registered
| Cells | Bands |
|---|---|
| NFL anytime TD, receiving yards, receptions, rush yards | T1, T2 |
| NBA points+rebounds+assists | T1 |
| NHL team total | T1 |

Box ledger read 12-25 11:31Z (4737 rows, 0 settled): NBA PRA T1 117, NFL receiving yards T1 53, NHL team total 110 (family count), NFL TD 42 with no band.
**No NFL receptions or rush-yards row yet, and no T2 row of any kind has been seen.**

Left "not built", with the missing layer:
| Cells | Missing |
|---|---|
| NFL / NBA win margin | quotes: fetched from this change on; no row seen |
| NFL interceptions | quotes: same |
| NFL pass TDs, attempts, completions, rush attempts, rush+rec yards | no slate showed a full row |
| NHL player points, goals | `PM_NHL_PLAYER_DRAWS` OFF: no row is produced |
| NHL player assists | no quotes (W175.2) |
| NBA / NHL T2 | evening starts are never 4-8 h after a run |
| Every T3 (17) | no run is 15-60 min before any start |
| Parlays, MLB partial games | outside this block |

## Facts (saved slates, per-series 100: 3,966 NFL rows, 399 NBA game rows, 442 NHL game rows)
| Sport | Game facts | Below 50% = findings | Player facts |
|---|---|---|---|
| NFL | about 100% except the four below | spread bucket 0%, total bucket 0% (local schedule snapshot has no lines), weather 20% | 0 of 1099: not measurable on the Mac |
| NBA | about 100% except two | shooters vs defenders 19%, defensive lineup 18%; shooting lineup 75% | 0 of 117: not measurable on the Mac |
| NHL | 100% except goalie 65% | none | October games, 882 rows: fav and opp defence 100%, role 98%, player type 91%, usage trend 90%, **mate_out 0%** (no skater availability feed) |

## Fetch
Win margins (NFL, NBA) are in `board_series` and the quote pass; NFL interceptions are in the quote pass.

## Switches (all OFF, none flipped)
| Switch | Turns on | Before flipping |
|---|---|---|
| `PM_BOARD_FACTS` (new) | game facts on board rows | measure NHL memory on the box (below) |
| `PM_PROPS_CONTEXT` | player facts | box read of its fill rate |
| `PM_NHL_PLAYER_DRAWS` | NHL points and goals rows | then register those cells |

Peak memory on the Mac, facts on / off: NFL 146 / 133 MB, NBA 92 / 92 MB, **NHL 224 / 90 MB, over the 200 MB cap**. That NHL figure is the fallback with no
precomputed filter file; with the file it was not measured.

## Count, no score
`python3 scripts/board_ledger_settle.py --cells [--ledger PATH]`: by cell, rows, games, settled, facts filled, games needed before anyone may read a score.
"Games needed" assumes a per-bet sd of 0.5, a 3c effect and within-game correlation 0.5. All three are assumed, not fitted.

## Run times that would reach T2 and T3 (window's call; none added)
Today: 07:05Z (T2 for starts 11:05-15:05Z) and 14:30Z (T2 for 18:30-22:30Z).
| Add | Reaches |
|---|---|
| 12:00Z | T2 for starts 16:00-20:00Z, including 1pm ET football |
| 19:00Z | T2 for 23:00-03:00Z, the NBA / NHL evening slate |
| T3 | a run 15-60 min before each start wave, e.g. 17:30Z (1pm ET football) and 23:30Z; several a day, not one |

Cost of each run on the box (12-24 read): produce 165-239 MB then challenge about 135 MB, facts off. The box showed a low of 185 MB available on 12-23 against
a 280 MB gate, and the 19:00Z and 23:30Z slots fall in game hours. I would not add one until memory is green.

## Method and limits
- M12 (one row end to end; unknown counted with why, never zero), M10 (momentum uses only the quote logged before; player context as of the decision time),
  M9 (peak RSS above), M4 (counts only).
- Failure modes checked: a cell live because code exists (each of the 10 builds its row in `tests/test_w180_6_whole_board.py`; B1H counts rows, not files);
  an always-null facts column (true on the box today, stated above); rungs counted as independent (`games`, not rows, in the counter).
- Not verified: nothing of this code has run on the box; no T2 row; NFL/NBA engine prices and player facts; NHL facts memory with the precomputed file;
  `run_nfl_slate` cannot run here (no NFL event data).
- No frozen file, frozen log or NBA props stream row was touched. No leaf borrows `leaf_map.json`.
- Reference: one web search, only general data-lineage advice ([sccg](https://sccgmanagement.com/sccg-articles/2026/03/06/the-sports-betting-data-odds-ecosystem/)).
- LIBRARY: M12 - "a registered cell" should need its own row on the box; a saved-slate test proves the path, not the cell.
