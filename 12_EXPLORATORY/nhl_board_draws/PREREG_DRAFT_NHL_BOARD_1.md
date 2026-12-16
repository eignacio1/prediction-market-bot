# PREREG DRAFT: NHL board engine, (a) router(engine p) vs router(serving p), (b) fast-lane shadow for team totals and periods (W160.4, B-198)

**DRAFT FOR EARL. NOT FROZEN. NO FORWARD ROW IS LOGGED, READ OR SCORED AGAINST IT.** Drafted 2026-12-15. **Last reviewed:** 2026-12-15.
It freezes only when approved by name (the window under the operator's 12-08 22:14 PT delegation for (b); **a change of what serves a cell is Earl's**, so (a) never changes
the serving price: the engine is routed beside it). Serves DOCTRINE §1 "unit of testing" (B-198), HYPOTHESIS_DOCTRINE I.6, COMMON_RULES_W160 (draw spec, fast lane).
Numbers come from committed files only (H-POOLED-1's NHL held-out sd, the 12-05 box rates it cites) and one public Kalshi series listing (Section 0). No ledger, no 2026-27 row, no outcome.

## 0. What exists (counted once, 2026-12-15, public Kalshi API, $0)
`GET /trade-api/v2/series?category=Sports` (4,453 series) then `GET /markets?series_ticker=...&limit=1000`, paged. Counts are markets and events **listed**; no price, volume or outcome was read.
A page that returned exactly 1,000 or 500 may be capped by the endpoint: those counts are **lower bounds**.

| Series | What it is | Events | Markets (active / settled) | Serving price today | Engine prices it from `GameDraws`? |
|---|---|---|---|---|---|
| KXNHLGAME | moneyline (OT/SO included) | 533 | 1,066 (114 / 952) | EXP-036 | yes (a) |
| KXNHLSPREAD | puck line | 500+ | 3,929+ (116 / 3,813) | EXP-036 | yes (a) |
| KXNHLTOTAL | game total | 500+ | 5,144+ (220 / 4,924) | EXP-036 | yes (a) |
| **KXNHLTEAMTOTAL** | **team goals** | **493** | **4,930 (178 active, 2 determined, 4,750 settled)** | **none** | **yes, no measured input missing: fast lane #1** |
| **KXNHLOT** | game goes to overtime | 493 | 493 (18 / 475) | **none** | **yes (the credited tie-break goal exists iff a regulation tie): fast lane #2** |
| KXNHL1PTOTAL / 2PTOTAL / 3PTOTAL | period goal totals | 490 / 189+ / 493 | 2,509 / 1,000+ / 2,726 | none | yes, **after period shares are measured** (lane #3) |
| KXNHL1P / KXNHL2P | period winner | 490 / 493 | 1,470 / 1,479 | none | yes, after shares; a tied-period rule is not read (see Section 6) |
| KXNHL1PSPREAD / 2PSPREAD / 3PSPREAD | period spread | 490 / 493 / 493 | 1,252 / 1,299 / 1,419 | none | yes, after shares |
| KXNHL3P, KXNHL1PBTTS / 2PBTTS / 3PBTTS, KXNHLOVERTIME, KXNHL2OT, KXNHLF10G | queried, **zero markets listed** | 0 | 0 | none | not applicable (no market) |
| KXNHLFIRSTGOAL | first goal (player) | 481 | 17,754 | none | no: needs the player layer (`players` is empty) |

The registry (`market_type_registry.py`) has no `NHL_TEAM_TOTAL`; its comment (T-495, 2026-08-25) says no live series existed then, and GG-217 carries it. **That premise is out of date: the series is listed with 493 events.** Adding the MarketType and a cell is a registry change outside 160.4's file ownership and is a dependency for lane #1 (Section 6).
H-EDGE-5 records "NHL team total has no history" and the listing's earliest close is 2026-10-10, so the fast lane has **no backward corpus**: its first evidence is forward.

## 1. (a) Router(engine p) vs router(serving p), the existing three cells

**H-ENGINE-NHL-1.** On NHL moneyline, puck line and game total rows, routing the tree with the engine's `p` (`board_draws_v1.price_draws`, one `GameDraws` per game) nets more per contract after costs than routing the same
tree with the serving price (EXP-036), pooled across the three families and all leaves, per arm, held to settlement. **Unit: the game.** Per-game statistic = the mean over that game's routed positions of
(net of router(engine p) minus net of router(serving p)), positions that coincide contributing zero. A game where the two routers choose the same arm and side on every market is counted, and carries zero.
Both routers read the same quote, the same fee and the same tree; only `p` differs. The dual-p routing record is 160.1's (`decision_trees/router.py`, additive); this draft assumes it and cannot be scored until it exists.

**Same-rates fixtures, both shown, no verdict** (`fixture_compare.py`, RESULT in Section 5): with identical (lam_h, lam_a), the engine's draws and EXP-036's raw ladder differ by at most 0.06 pt on the moneyline, 0.4 pt on the puck line and 1.3 pt on a total. So any difference a test finds comes mostly from the **rates** (xG cross, rest, goalie) and EXP-036's Platt calibration, not the score distribution's shape.

**Power (nothing here is a measured effect).** sd per game of net per contract, NHL: **0.244** (H-POOLED-1 §1, NHL held-out table, 66 games, W110.5 tables). The sd of a *paired difference* is not measured; it is at most that sd times
sqrt(q), where q is the share of positions on which the two routers differ. q is unknown until the dual-p record has logged; it is **reported at look 1 and the planned n is recomputed from it** (a dated amendment, not a silent change).

| q (routers differ) | sd of the difference | games for +0.03 at 80% (one-sided 0.05, 2.5 sd / sqrt n, x1.03 sequential) | at 51.5 NHL games/week from F = 2026-12-21 |
|---|---|---|---|
| 1.0 (upper bound) | 0.244 | 425 | 8.3 weeks: **~2027-02-18, ~2027-02-25 with the all-star break** |
| 0.3 | 0.134 | 128 | 2.5 weeks: ~2027-01-08 |
| 0.1 | 0.077 | 41 | too few for five looks to mean anything (look 1 would be 8 games); the test would run at n_max >= 150 instead |

Detectable net at the **fixed n_max = 425**: +0.030 (q = 1), +0.017 (q = 0.3). **Decision date: 2027-02-25 (n_max 425 with a position), latest 2027-04-15, else UNDECIDED** with n, sd and the smallest detectable net printed.
Five looks at 20/40/60/80/100% of n_max with O'Brien-Fleming-type spending as in H-POOLED-1 §3 (a(t) = 2(1 - Phi(1.96/sqrt t)); boundaries z = 4.23, 2.89, 2.29, 1.96, 1.74), each read once on the first Tuesday 10:00 UTC on or after n_k; no number between looks (I.6 cadence).
No futility stop. Interval at every look: 90% game-clustered bootstrap, reported, not a boundary. Brier of engine p vs serving p is reported last, never the verdict (ADR-0077).

**Overlap, stated.** The same rows are read by H-POOLED-1 (NHL puck line MODEL_FADE) and by LEAF-MAP-FWD / H-DEPTH-NHL-1 on the shadow ledger. This test reads **no number** from those tests; it needs the dual-p record, which is its own log. Shared games are disclosed in both. One primary test, alpha 0.05, not pooled into LEAF-MAP-FWD's BH.

**Modal outcome (stated before the data):** no boundary crossed at any look (about 7 in 10). The two models share their structure (Poisson goals, a home edge, rest) and differ in inputs; the unmeasured q is probably well below 1, which makes the test sharper but the effect smaller. Judgement, not data.

**Reading it.** *Crossed:* engine p is a candidate to serve the three cells; **swapping what serves them is Earl's decision and its own PREREG**, Kelly stays 0. *Not crossed:* "router(engine p) routed beside router(serving p) in these leaves; hypothesis closed (H-ENGINE-NHL-1, parked for R&D)". Nothing else closes. Never "no edge".

## 2. (b) Fast-lane shadow: KXNHLTEAMTOTAL, KXNHLOT first; periods after their shares are measured

**H-FAST-NHL-1.** For a family with **no serving price**, the engine's `p` from `GameDraws` is the first and only price. On each priced row the tree picks the arm (ride / fade / momentum / no bet); the **fade arm's entry rule** is `model_p > market + vig` and
nothing more. Judged claim: the pooled MODEL_FADE net per contract on team totals is above zero after costs, held to settlement. **Unit: the game** (per-game mean over that game's team-total positions across strikes and both teams). Paper rows at the touch, **not fills** (GG-527). Kelly 0, demo only, no order, no cell promoted.

**Lanes, in order (what each needs):**
1. **KXNHLTEAMTOTAL** (493 events; 178 active markets). Needs: a `NHL_TEAM_TOTAL` MarketType and shadow cell in the registry (not mine to add), and one `price_draws` call. No measured input is missing: team goals are the engine's native output. **First.**
2. **KXNHLOT.** P(overtime) = P(regulation tie) = the mean of the draws' `OT` credit. Rests on the tie-odds tilt (`Fitted.tie_odds`), which is a fit and has its own error; reported, one lane.
3. **Period totals, spreads and winners (1P / 2P / 3P).** **Blocked on a measured input:** the engine has no period shares. `board_draws_v1` ships uniform shares flagged `uniform_unmeasured`; `fit_period_shares` measures them from earlier seasons' goals-by-period counts in the event store (a **box read**, written as a TO RUN line, not filed). Even measured, the thinning treats periods as independent given the game's shared factor: it has no score effect (a trailing team pulls its goalie in the 3rd; a leading team sits) and no period-specific intensity (3rd-period empty-net goals). Period prices are **a shape until a held-out period calibration exists**; they log, they do not route a stake.
4. Not priceable from the engine: first goal, saves, points (the `players` layer is empty).

**Power (sd is a proxy; there is no history for this series).** sd per game 0.30, the proxy H-POOLED-1 §1 uses for an unmeasured conditional population; it is **measured at look 1** and n_max is recomputed from it as a dated amendment.

| Detectable net (80%, one-sided 0.05, x1.03 sequential) | n_max games with a position | at 51.5 games/week from F = 2026-12-21 |
|---|---|---|
| **+0.04 (drafted)** | **363** | 7.1 weeks: **~2027-02-15** (all-star break included) |
| +0.03 | 644 | 12.5 weeks: ~2027-03-25 |

**Decision date at +0.04: 2027-02-15 (look 5), latest 2027-04-15, else UNDECIDED** with n, sd and the smallest net n could see. Looks as in Section 1 (five, spending function, first Tuesday on or after n_k, no number between). A team-total game counts once however many strikes are listed (clustered by game).
**Modal outcome:** no boundary crossed (about 7 in 10): the book is retail-adjacent on team totals, which is where the hunt starts (DOCTRINE §6), but an unmeasured engine on an unmeasured sd has no backward evidence; this is a registration of the first look, not a bet on it.
**Reading it.** *Crossed:* MODEL_FADE is a candidate arm on NHL team totals, Kelly 0, stakes need their own PREREG and ADR-0076. *Not crossed:* "MODEL_FADE routed to ride / no bet in these leaves; hypothesis closed (H-FAST-NHL-1, parked for R&D)". The family keeps logging.

## 3. Costs in memory, switches, surface (COMMON_RULES rule 5, Hard Rule 14)
`board_draws_v1` is a pure function: no runner, no switch, no cron, no file written, no registry entry. One game at n = 20,000 draws is two int64 arrays plus the period arrays (~2-3 MB transient, per game, freed on return). **Memory per slate:** ~15 games x 3 MB = ~45 MB transient if a runner priced the whole slate at once; **a runner prices one game at a time, peak ~3 MB**, below the 280 MB bar's resolution. The runner is 160.1's, default-OFF; this block adds none. `surface_delta: 0`.

## 4. Not in this draft
- The forward scorer, the runner, the registry MarketType and cell: 160.1 / the window (Section 6).
- Any change of what serves a cell (Earl's).
- A name-to-GSAx table for the snapshot's named starter. Until it exists, the snapshot goalie is stamped on every draw but moves no rate (`inputs_stamp.goalie.rate_source` says which).
- Measured period shares and any playoff pricing (the one-credited-goal settlement does not apply to playoff overtime; `emit_game_draws` raises).

## 5. Fixture comparison (same rates in, `fixture_compare.py`; EXP-036 raw ladder, `bivariate_c` = 0.0 in the frozen artifact, so independent Poisson; engine k = 40 fixture, tie tilt 1.0, p_home_ot = pt = 0.52; 400,000 draws)
| lam_h | lam_a | ML eng | ML 036 | PL1.5 eng | PL1.5 036 | PL2.5 eng | PL2.5 036 | T5.5 eng | T5.5 036 | T6.5 eng | T6.5 036 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3.1 | 2.7 | 0.5685 | 0.5679 | 0.3146 | 0.3176 | 0.1836 | 0.1857 | 0.5126 | 0.5217 | 0.4102 | 0.4109 |
| 2.6 | 2.6 | 0.5037 | 0.5036 | 0.2465 | 0.2487 | 0.1297 | 0.1311 | 0.4174 | 0.4191 | 0.3199 | 0.3149 |
| 3.6 | 2.4 | 0.6875 | 0.6879 | 0.4416 | 0.4439 | 0.2867 | 0.2894 | 0.5429 | 0.5543 | 0.4343 | 0.4381 |
| 2.9 | 3.2 | 0.4558 | 0.4559 | 0.2243 | 0.2279 | 0.1220 | 0.1238 | 0.5573 | 0.5702 | 0.4546 | 0.4595 |
| 2.2 | 2.0 | 0.5423 | 0.5417 | 0.2512 | 0.2540 | 0.1238 | 0.1248 | 0.2526 | 0.2469 | 0.1773 | 0.1680 |

Largest gaps: moneyline 0.0006, puck line 0.0036, total 0.0129 (T5.5, lam 2.9/3.2). **Both shown; this is not a comparison of accuracy.** EXP-036's production price also carries Platt calibration and a total-intensity scale fit on its own rates; the fixtures do not.
The engine's real `k` and `tie_odds` are fitted per training window and are not in this repo; 40 is a fixture value.

## 6. Open for Earl and for the window
- **Earl:** approval by name of (a) and (b); F (this draft assumes 2026-12-21); +0.04 as drafted or +0.03 for (b); whether (a) is worth a stake of window time before the dual-p record exists.
- **Window:** (1) a `NHL_TEAM_TOTAL` MarketType + shadow cell (registry, GG-217's premise is out of date); (2) 160.1's dual-p record and runner (this draft cannot start without them); (3) the Kalshi rule text for period markets: **whether a tied period resolves NO, void or a push is not read here**, and period-winner pricing depends on it; (4) the period-share box read (TO RUN in the handoff).

## 7. W160.4-A: NHL player families from the skater / goalie layer (fast-lane PROPOSAL, no PREREG numbers yet)
`nhl_engine/player_layer_v1.py` fills `GameDraws.players` on the same draw index (scorer and up to two assisters per regulation goal, goalie start and saves). Team goals are unchanged (tested: per-side skater goals sum to regulation goals in every draw).
Counted once, 2026-12-15, same public listing method as Section 0 (markets listed, no price or outcome read). Contracts are "N+" thresholds (ticker suffix), e.g. `KXNHLGOAL-26DEC15SEANSH-SEAJEBERLE7-3` = "3+ goals".

| Series | What | Events | Markets (active / settled) | Serving price | Priceable from the draws |
|---|---|---|---|---|---|
| KXNHLGOAL | player goals N+ | 481 | 30,953 (306 / 30,645; 2 inactive) | none | yes (`goals`) |
| KXNHLPTS | player points N+ | 481 | 23,033 (208 / 22,822; 3 inactive) | none | yes (`points` = goals + assists) |
| KXNHLAST | player assists N+ | 481 | 17,665 (165 / 17,497; 3 inactive) | none | yes (`assists`) |
| KXNHLSAVE | goalie saves N+ | 480 | 977 (10 / 967) | none | yes (`saves`, conditional on starting) |
| KXNHLFIRSTGOAL | first goalscorer | 481 | 17,754 (36 determined, 205 inactive) | none | **no**: draws carry counts, not goal order |
| KXNHLSAVES, KXNHLANYGOAL | queried | 0 | 0 | none | no market |

**Lane order for the proposal:** (1) KXNHLSAVE (smallest, ~2 goalies a game, the starter is the snapshot's named goalie, so it exercises the vendored feed); (2) KXNHLPTS and KXNHLGOAL 1+ strikes; (3) assists and 2+/3+ strikes.
**Blocked on, in order:** (i) a point-in-time per-player input table (counts through earlier games, expected-lineup TOI and PP-unit shares) built from the event store: not built; (ii) `LeagueRates` measured on earlier seasons (shooting %, shots and assists per minute, assist split, save %, PP goal share, P(unconfirmed starter starts)): not measured, the layer takes them as REQUIRED arguments, no defaults; (iii) a ticker-to-player join (`SEAJEBERLE7` = team + first initial + surname + jersey) to the roster; (iv) Kalshi rules read for: a skater who does not play (void?), whether an OT or shootout goal counts as the scorer's goal (the layer allocates regulation goals only and does not credit the tie-break goal to a player), and goalie saves in a shootout.
No sd, n_max or decision date is drafted here: with no backward corpus and (i)-(ii) unbuilt a number would be invented. It becomes a PREREG draft (pooled across players, unit = the game, B-198) once (i)-(ii) exist and an sd per game can be read from committed earlier-season tables.
**Memory:** ~40 skaters x 3 stats int64 arrays (160 KB each at n = 20,000) = ~19 MB, plus goalies and allocation temporaries: ~25 MB transient per game, freed on return; a one-game-at-a-time runner peaks ~25 MB (measured only by this arithmetic, not on the box). No runner here.
