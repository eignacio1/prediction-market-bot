# W175.1 RESULT: NFL player props, from price to a settled row (2026-12-23)

**State:** the four stats now write rows with a quote, a shape price (where one exists), an arm (NO_BET) and priced candidate arms, and settle
at the value paid. Proven on this Mac on a saved slate. **Not yet seen on the box**, and the 12 cells are still `not_implemented`.

## Touchdowns against the market (2025 NFL, `td_score.py` / `td_score.json`)
846 contracts, 267 games; 544 priced, 302 missed (player not in the draws). Alternate games fit / judge; judged on 133 games, 274 rows.

| Price | Log loss | Against the mid (positive = worse), 95%, clustered by game | Mean P (base rate .237) |
|---|---|---|---|
| mid | .5085 | | .227 |
| raw engine | .5389 | +.0305 (.0060 to .0535) | .235 |
| anchored on game lines | .5391 | +.0306 (.0081 to .0521) | .232 |
| raw, calibrated | .5437 | +.0352 (.0104 to .0582) | ~.271 |
| anchored, calibrated | .5421 | +.0336 (.0104 to .0549) | ~.271 |

The engine's touchdown price is **worse than the market**. Anchoring on the game lines and calibrating did not help, so the ROUTES row is
`("nfl","TD") = engine_raw`, status provisional. It is a logged price, not a reason to bet. The anchored leg used closing spread and total
(slight look-ahead in its favour; it still did not beat raw). Every other ROUTES row hashes the same as before (pinned test).

## Saved slate, end to end (7,111 open markets, saved 20:23Z, 34 calls)
14 games built; 6,144 rows, 0 errors; 967 markets had no draws (two flexed games on stale schedule dates: 935; the rest are 2-market stubs
for later weeks). Every contract is a row or a counted reason.

| Stat | Rows (contracts seen with draws) | Priced by the engine | Shape price present | Missed by the engine |
|---|---|---|---|---|
| Anytime TD | 540 | 328 | 328 | 212 |
| Receiving yards | 1,215 | 1,037 | 1,215 | 178 |
| Receptions | 281 | 246 | 281 | 35 |
| Rushing yards | 524 | 340 | 524 | 184 |

- **"Shape price present" above "priced by the engine" is not the engine pricing the player.** Those rows carry a fallback built from the
  market's own anchor, flagged `fallback:*` in `prop_shape_status`. A later test must split on that field.
- About 134 distinct names are missed across all prop stats (defence/special teams TD contracts, some quarterbacks' rushing yards, backups,
  rookies). Names are in the run's `players_missed` line.
- Bands on the 3,023 player prop rows (all stats): T1 644, no band 2,379 (outside a window at the save time). All NO_BET / `no_tested_rule`.
- Peak memory: challenger 121.5 MB (cap 200). **Producer 289.8 MB on the Mac against the chain's 300 MB MemoryMax**; 633 s for 14 games.
- One command: `python3 scripts/run_nfl_slate.py 12_EXPLORATORY/nfl_props_live/slate.json --out DIR` (re-checked at `--horizon-h 40`:
  513 rows, 78 MB).

## Why games dropped (GG-2161)
- `no_tip`: Jacksonville is `JAX` in the schedule and `JAC` at Kalshi (fixed); the tip lookup was regular season only (fixed).
- A game with no player rates crashed the draw step (fixed: it draws with empty player slots).
- Flexed games keep their old date in the local schedule (not fixed; the box's schedule freshness is not checked).
- `no_ladder`: the chain's own quote pass covers chain runs. GG-2161 stays open for any other producer.

## What the window must do
1. Merge. The box runs the chain at **07:05Z and 14:30Z** (installed 12-23 20:19Z); it needs this code on the box.
2. After the first run, read the NFL counts (`board_engines_read`): rows by stat, `players_missed`, the producer's status (a
   `failed:killed_memory_max` is the risk above) and whether `exp_output/NFL/passyds_cache` exists there (without it, no player prices).
3. When T1 and T2 rows exist: `git apply registry_t1_t2.patch` (8 cells), then `python3 scripts/claude_md_now.py --write`. Apply
   `registry_t3.patch` only after a T3 row exists.
4. **Either patch breaks `test_w159_5_flip_patches`** (4 tests): the prepared NFL in-play `flip_2` patches move the same shadow-count pin.
   Regenerate that chain in the same change. Every other registry and seat test passes with the patch applied.
5. Freeze or reject `PREREG_DRAFT.md` (first look 2027-11-15; this season has too few games left).

## Which kickoffs get a band with today's two run times
- Sunday 17:00Z games: **T1 only** (from the day before at 14:30Z). 07:05Z is 9.9 h out and 14:30Z is 2.5 h out, both between windows. The
  held 11:00Z line would give them T2.
- Sunday 20:25Z games: T2 from 14:30Z. Sunday night: T1 from 07:05Z.
- **T3 (15 to 60 minutes before kickoff): no scheduled run reaches it.** Its 4 cells should stay unbuilt until something runs then.

## Not verified
- Nothing on the box; no NFL row has been written there.
- Settlement on a live market: the value-paid path is covered by tests with stubbed values, not by a settled NFL contract.
- The model-side candidate on TD uses a price measured worse than the mid; it is logged so a test can score it.
- `12_EXPLORATORY/board_forward/forward_score.py` keeps only outcomes 0 or 1, so it silently drops did-not-play rows. Not my file.
- No outcome of a game on or after 2026-11-01 was read.
