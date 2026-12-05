# Favoured-side leaf key challenger (LEAF-KEY-FAV-FWD): pre-registration (W146.6)

**Written:** 2026-12-05 (W146.6), committed before the key's code, before the look-back and before any forward row is scored.
**Last reviewed:** 2026-12-05. **Status:** PRE-REGISTERED, rule only. The commit that adds the code appends the "Freeze record" at the bottom
(the forward start time = this file's commit time). After the freeze record this file is never edited; a change starts a new pre-registration.
**Serves:** DEPTH D3 (a pre-registered challenger), D5(b) (leaves that mean one thing each, so a tree split routes a situation, not a mixture).
Brief: operator block W146.6. DOCTRINE §1: a "does not beat the market" is a routing result; a losing look closes only that test.

## The defect
`quant/retro_route.leaf_key` bins the FAVOURED side's price (`fav_price`, always >= 0.5) but takes the move on the YES mid (`move`, the ticker's mid
minus its previous mid). So v1's "down" means the favourite FIRMED when NO is favoured and WEAKENED when YES is favoured: one leaf holds two opposite
situations. The first earned leaf, `L|NFL|NFL_SPREAD|T3|4|down` (LEAF-MAP-FWD, RIDE, +0.075 [+0.045, +0.104], 39 games), is one of them: in the v1 fit
(117 rows) every row was NO-favoured (RIDE = MOMENTUM net, `leaf_map.json`), so there "down" meant "favourite firmed". The forward rows' mix is
unverified. The same key is in every map built so far (v1, challenger_w141, leaf_map_v2, nhl_v2, nba_props_v2, mlb_2026_lookback). All are left as they are.

## What the challenger is
`quant/leaf_key_fav.py`. The same sport / market type / band / favoured-price bins (`FAV_BINS`, 0.35 / 0.5 / 0.65 / 0.8) and the same flat band
(`FLAT_BAND` 0.005), with the move signed on the favoured side: `fav_move = +move` when YES is favoured, `-move` when NO is.
`firmed` (>= +band) / `flat` / `weakened` (<= -band) / `na` (no previous row for the ticker). Leaf id `sport|market_type|band|bin|fav_move`.
Moneyline must come out unchanged (`retro_route.dedupe` keeps the higher-mid ticker, so it is YES-favoured): up -> firmed, down -> weakened; this is
checked on data in the look-back, not assumed. The arms (`retro_route.arm_nets`, `extra_nets`) are not changed: RIDE and FADE take the favoured side
and its opposite, MOMENTUM follows the YES-mid move, MODEL_FADE and POT_OF_GOLD as defined there. **It switches nothing**: no order, no size,
no `kelly_fraction`, no `PM_LEAF_MAP_VERSION`, no map. The operator decides any map.

## Population (forward)
Settled shadow rows (`PREGAME_SHADOW/settled` and `data/shadow/nhl` joined to `data/shadow/nhl/settled` on market_ticker + run_id, the sources
LEAF-MAP-FWD reads) with `start_time_utc >=` the freeze time below (a game whose start is earlier is not forward, however late its rows), deduped as
`retro_route.dedupe`, moves as `retro_route.add_moves`. Every sport with rows (NFL, NBA, NHL now; MLB is idle until 2027). Paper rows, not fills (GG-527).
The rows between v1's forward start (2026-11-12T00:25Z) and this freeze belong to LEAF-MAP-FWD only and are not read here.

## What is scored, per leaf and arm
Test unit: a (leaf, arm) pair, arms RIDE, FADE, MODEL_FADE, MOMENTUM, and POT_OF_GOLD where priced (`extra_nets`: the mid is in a pot bucket).
Net per contract after the exact Kalshi taker fee at the taker price, held to settlement (`retro_route.side_net`), over the rows on which the arm
takes a position; mean pooled over rows; 90% game-clustered bootstrap (2000 resamples, seed 146), one-sided.
- **Judged n:** 15 forward games on which the arm took a position in that leaf (the LEAF-MAP-FWD number for a leaf, counted on the arm because an arm with
  no position in a game has nothing to score). Scored once, when its n is reached. Nets are accumulated in memory while the stream is read; only a
  pair at its judged n is ever summarized, printed or recorded. No peeking below n. **A later look needs a new pre-registration.**
- **Multiplicity:** Benjamini-Hochberg q = 0.10 over every (leaf, arm) test that has been scored (recorded looks + this run, as LEAF-MAP-FWD does).
- **Earns:** one-sided lower bound above 0 AND BH-rejected. An earned pair is a candidate arm for that leaf in a *later* map under its own pre-registration.
- **No test is a verdict on a market.** A pair that does not earn is "routed to ride / no bet in this leaf"; the hypothesis "this arm clears zero after costs
  in this leaf at this n" is closed for that look only and parked for R&D (DOCTRINE §1; HYPOTHESIS_DOCTRINE registry line LEAF-KEY-FAV-FWD).

## Descriptive look-back (excluded from every verdict)
On the pre-2026-11-12T00:25Z corpus only, which is the data v1 was fit and tested on, so everything it shows is in-sample for v1: the split table
(each v1 leaf's rows and games under the new key; the favoured side mix of each v1 leaf), the moneyline check, and the per-arm table of the earned leaf's
cell (NFL spread T3) under both keys. It answers one question: does splitting by favoured-side move separate winners from losers in the earned leaf's
neighbours? It informs which leaves to watch; it earns nothing and enters no BH family. No forward row's outcome is read by it.

## Pre-registered expectation (stated before any data)
Modal outcome: the split moves a minority of v1's rows (spreads, totals and props mix sides; moneyline is unchanged); most (leaf, arm) pairs do not reach
15 position-games before the NFL regular season ends in January and the NBA / NHL seasons thin them; at the first looks no pair is both BH-rejected and
above 0. In the look-back, the earned leaf's "down" rows are mostly NO-favoured (as the fit showed) and the favoured-side split leaves it nearly intact;
its YES-favoured twin ("weakened" with a YES favourite) is where a mixture would hide, and I expect it thin. Router v2's power calendar dates the first
earned arm to 2027. Stated before the data.

## Reading the result
Doctrine words only: "earned", "routed to ride / no bet in this leaf", "hypothesis closed (LEAF-KEY-FAV-FWD, parked for R&D)". Never "no edge".

## Out of scope
Orders, sizing, any switch of a map or of `PM_LEAF_MAP_VERSION`, factor filters as splits, model changes, rebuilding any frozen map, MLB 2027, the D6 definition.
Changing a frozen map's key is a new map under its own pre-registration; this one only measures the challenger key beside them.

## Freeze record (appended 2026-12-05, W146.6, by the commit that adds the code; nothing above is edited after this)
- **Forward start:** 2026-12-05T16:42:15Z, the commit time of this file (commit `ae42024`). `quant/leaf_key_fav.py` `FORWARD_FREEZE`; a game with
  `start_time_utc` before it is not forward. The look-back stops at 2026-11-12T00:25Z (`CORPUS_CUT`, v1's forward start).
- **Code:** `src/prediction_market_bot/quant/leaf_key_fav.py` (key, scorer; pure functions), `scripts/leaf_key_fav_read.py` (read-only box task
  `leaf_key_fav_read`; writes only `exp_output/LEAF_KEY_FAV/result.json`). Looks are recorded in `12_EXPLORATORY/leaf_key_fav/LOOKS.json` by the
  operator window the session a look is printed (the script never writes it), and a recorded test is never re-scored.
- **Seed 146, 2000 resamples, q 0.10, judged n 15 position-games per (leaf, arm):** as above, in code (`BOOT_SEED`, `BOOT_N`, `BH_Q`, `N_LEAF_ARM`).
- **Corpus caveat for the look-back (the rule is unchanged by it):** the W110.5 corpus is not on this machine. The look-back runs on the Mac
  evidence copy (`~/PredictionMarketEvidence`, copied 2026-11-19): the raw PREGAME_SHADOW ledgers joined to the settled outcome by ticker, plus the
  NHL store joined on (ticker, run_id). It has 279,345 deduped pre-cut rows over 547 games, against v1's 106,430 over 536, because the evidence
  copy keeps every snapshot; a move is measured between consecutive snapshots, so the row counts per leaf differ from v1's `fit_rows`. Qualitative
  facts (which favoured side a leaf holds) transfer; row counts do not.
- **Memory (measured, macOS `ru_maxrss`, full look-back over 45 ledger files):** peak RSS 50.3 MB; the box task caps the scope at 120 MB.
