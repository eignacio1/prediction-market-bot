# W180.6 — Whole board, price to tree (SPEC)

## Expert sheet
1. Discipline: head of trading systems, multi-sport book: one reference table of market types, one decision path, every decision logged with its reason.
2. Terms: row = one quoted market at one time; arm = ride|fade|momentum|model|rest; NO_BET = the decision until a leaf earns an arm; fact filled|unknown(why)|error.
3. Chosen: extend the board-challenger row (W175.1) to all sports and game lines. Rejected: a second ledger or a path per market type (two settle steps, two counters, they drift).
4. Evidence standard: a cell counts only when its own rows exist and are fresh on the box (M12); no score is read; counts only (M4).
5. Reference class: 1 web search, nothing better found than general data-lineage advice ([sccg](https://sccgmanagement.com/sccg-articles/2026/03/06/the-sports-betting-data-odds-ecosystem/)); the class is our own W175.1 NFL prop road.
6. Failure modes here: (a) a cell called live because code exists but no row is written; (b) a facts column that is always null (event names do not translate); (c) rungs of one game counted as independent.
7. Have: draws engines, shape prices, quotes, props context, game filter supply, settle step. Missing: momentum's previous quote, box rows for new cells. Proxy: a saved Kalshi slate for the end-to-end test.

## Cell map (the 51 + game lines), seven D6 layers, read from code on 2026-12-25

L1 price · L2 market state · L3 facts as splits · L4 tree picks arm · L5 per-leaf held-out net · L6 risk/sizing · L7 execution + fills.
H = have, I = built but not joined/off, M = missing. File: `ch` = board_draws/challenger.py, `lg` = board_draws/legs.py, `rbe` = scripts/run_board_engines.py.

| Cells (x T1,T2,T3) | L1 | L2 | L3 | L4 | L5 | L6 | L7 | What blocks the row |
|---|---|---|---|---|---|---|---|---|
| NFL REC_YDS, RECEPTIONS, RUSH_YDS, ANYTIME_TD | H ch:269 (shape p) | H ch:348 | I ch:426 (context OFF) | I ch:140 (NO_BET, NFL player only) | M | M | M | registry says not built (W175.1 patch unapplied) |
| NFL PASS_TDS, PASS_ATT, PASS_COMP, RUSH_ATT, RUSH_REC_YDS | H lg:147 priceable, quoted rbe:43 (check per series) | H | I | I | M | M | M | registry |
| NFL PASS_INT | H lg:147 | M: not in rbe:43 | I | I | M | M | M | never quoted |
| NFL WIN_MARGIN | H lg:147 | M: not in rbe:43 or board_series | M (game facts not joined) | M (game lines get no decision) | M | M | M | never quoted |
| NBA WIN_MARGIN | H lg:147 | M: not quoted | M | M | M | M | M | never quoted |
| NBA PRA | H lg:147 | H rbe:45 | I (filter_supply does not parse KXNBAPRA) | M (ARM_SPORTS=nfl ch:129) | M | M | M | no decision |
| NHL POINTS, GOALS, ASSISTS | I (PM_NHL_PLAYER_DRAWS OFF) | H rbe:47 (assists have no quotes, W175.2) | I | M | M | M | M | draws off; no decision |
| NHL TEAM_TOTAL | H lg:147 | H rbe:47 | M | M | M | M | M | no decision |
| Game lines: NFL/NBA/NHL ML, spread, total, team total | H draws | H | I (filter_supply not joined to board rows) | M on this path (other path: pregame shadow) | M on this path | M | M | no decision on board rows |

**Bands the two runs reach** (07:05Z, 14:30Z; windows T1 12-48 h, T2 4-8 h, T3 0.25-1 h before start): T1 for almost every game the day before or the morning before;
T2 only for starts 18:30Z-22:30Z (14:30Z run) or 11:05Z-15:05Z (07:05Z run); T3 never. Evening US games (00Z-04Z starts) get T1 only unless a third run is added. No T3 cell is registered.

## Plan
1. One decision for every live sport and kind (game and player): NO_BET + reason + ride / fade / momentum / model / rest priced at the quote.
2. Facts: player = props_context_data; game = filter_supply with an event-name translation; filled / unknown / error counted by fact and sport.
3. Fetch win margins (board_series + quote pass) and interceptions (quote pass).
4. Register T1 (and T2 where reached) only for market types a real slate carries end to end; B1H learns the board ledger.
5. Counting command; no score.
