# V2 shadow challenger leaf map — brief for B-152

**Written:** 2026-12-04 (W140.3). **Last reviewed:** 2026-12-04. **Serves:** DEPTH D6 layers 4-5; operator decision SW-10 D2 (v1 frozen until
LEAF-MAP-FWD's judged n; v2 built as a pre-registered shadow challenger, routes nothing until it earns it). **Status:** brief only, nothing built.

## What the export check found (GG-2022's question: answered)
`export_leaf_map.py` did drop held-out games `results.json` has. 251 of 365 leaves have held-out games in results.json; 146 of those exported
`test: None` in the frozen `leaf_map.json` (144 are NO_BET leaves, 2 are routed arms that were never scored, e.g. NHL_GAME_TOTAL T1 `4|na` MODEL_FADE, 14 games).
The fix (W139.2, `held_out()`) carries `{"test_n_games": n}` for those; `--out DIR` (W140.3) keeps exploration off the frozen path.

| Leaf (held-out games in results.json) | frozen map `test` | new export `test_n_games` |
|---|---|---|
| NBA_SPREAD T1 `2,3,4 · na` | None | 67 / 67 / 67 |
| NBA_TEAM_TOTAL T1 `2,3,4 · na` | None | 67 / 66 / 66 |
| NHL_GAME_TOTAL T1 `2·na`, `3·na`, `4·na` | None | 66 / 66 / 14 (the other 8 leaves 0-6, thin) |
| Moneyline T1: NBA 3 leaves, NFL 3, NHL 7 (all `fit {}`) | None | 3 NBA leaves >= 10 games; NFL 2 of 3; NHL 2 of 7 |

Moneyline leaves: 81 in results.json, 74 with empty `fit` (thin: fit rows 10-45, so no arm fit), 66 with held-out games.
Frozen sha256 `14cb271e...73ec` (matches the LEAF-MAP-FWD pre-registration) is unchanged; a new export has sha `a1c6dc81...ab6e`. **A map with
`test_n_games` filled in is a different artifact: it can never replace v1 in the router while LEAF-MAP-FWD collects** (the prereg says any change starts a new one).

## What a regenerated map would give D6 (what-if, not run on the box)
Box `d6_read` 2026-12-03T03:20Z: 19 of 129 wired (NBA 7, NFL 5, NHL 7). Two cells are exactly one layer short, and it is layer 5: NBA_SPREAD T1 and
NHL_GAME_TOTAL T1. With the carried counts they get layer 5, so **19 -> 21 (NBA 7 -> 8, NHL 7 -> 8)**. NBA_TEAM_TOTAL T1 also gets layer 5 but lacks others
(not in the one-layer-short list), so it stays unwired. File-rule layer 5 per sport (no box evidence): NBA 7 -> 12, NFL 9 -> 10, NHL 7 -> 9. The extra NBA/NFL/NHL
moneyline T1-T3 credits sit on cells that lack layer 4 (and more), so they wire nothing.
**Caveat that matters:** `coverage.d6_layers` credits layer 5 on `test_n_games >= 10` only. The two cells it would wire have NO_BET leaves (NBA_SPREAD T1) or an
unscored arm (NHL `4|na`). That is a game count, not a held-out net per arm (the layer's stated meaning). Decide before counting 21 as earned.

## What v2 is today, and what a challenger changes
Exists already: `leaf_maps/leaf_map_v2.json` (W115.1), logged beside v1 as candidate `router_v2` with map sha. 900 leaves = v1's 365 + 535 v1 never saw; **all 900 NO_BET**.
Its leaves carry `arm, games, posterior, rows, seen, source` and **no `thin`, `fit` or `test`**, so `coverage.d6_layers` raises `KeyError: 'thin'` on it and layers 4-5 can
never be read from it. It also uses all rows through 2026-11-11 (sequential e-process), so it has no held-out window at all.
The challenger therefore changes three things, none of which changes an arm today:
1. **Key set:** the 900 v2 keys, so a live row finds its leaf (GG-2010 `leaf_not_in_map`: NBA/NFL moneyline T1-T3, six cells).
2. **Record shape:** v1's (`arm, thin, fit, fit_rows, fit_games, test, bh`) so D6 and `stump_root` read it. Arms come from the v2 rule (pooled P(net>0) >= 0.9 and e-process >= 1/alpha), so every arm is NO_BET at freeze.
3. **Fit for thin leaves:** moneyline cells stay layer-4 empty even with leaves present, because their leaves are thin, `fit` is `{}`, and `stump_root` needs 30 pooled fit rows.
   Compute per-arm fit means for thin leaves (fit fields only, never the arm) so the stump can decide. This is the part that moves moneyline D6 past layer 4.
Also: `test_n_games` carried per leaf from the same results.json fit/held-out split, exactly as `held_out()` does.

## PREREG outline (to be committed before the first forward row; not frozen here)
- **Population:** forward shadow rows (`PREGAME_SHADOW` ledgers) with `start_time_utc` after the freeze, NBA / NHL / NFL game cells, deduped as `quant/retro_route.dedupe`, settled. No orders, no kelly change.
- **Test, per leaf:** the challenger's arm vs v1's arm on the same rows. Net per contract after the exact Kalshi taker fee at the taker price, held to settlement (`retro_route.side_net`). Paired difference, 90% game-clustered bootstrap (2000 resamples, fixed seed), one-sided.
  With all challenger arms NO_BET at freeze, this reads v1's arm net against zero on those leaves (the same data as LEAF-MAP-FWD), so the **new information is the 535 uncovered leaves and any arm the e-process later earns**, not a rerun of v1's 113.
- **Judged n:** per leaf 15 forward games (same as LEAF-MAP-FWD, for comparability); pooled 60 forward games per sport; once per test, no early peek. BH q = 0.10 across tests that reach n.
- **Modal outcome (stated before data):** the challenger stays NO_BET on nearly every leaf; at most a handful earn an arm by the first look; most leaves never reach 15 games before NFL (January) and the NBA/NHL seasons thin them; moneyline cells reach layer 4 as stumps (NO_BET), not as earned arms. Router v2's own power calendar dates the first earned arm to 2027 (CLAUDE.md, window-maintained line).
- **Layer 5 rule for the challenger:** count a leaf only on forward games after freeze, and say in the PREREG whether a NO_BET leaf's games count. This brief recommends they do not.

## Memory cost (measured here, Python heap via tracemalloc, `LeafMap.load`)
| Map | Leaves | File | Heap |
|---|---|---|---|
| v1 | 365 | 78 KB | 356 KB |
| v2 / nhl_v2 | 900 | 354 / 356 KB | 1297 / 1281 KB |
| nba_props | 143 | 321 KB | 878 KB |
| challenger (v1 shape, 900 leaves, built synthetically) | 900 | ~151 KB | ~695 KB (peak 888 KB) |
Cost: **about +0.7 MB heap per process that loads candidates** (cached once per process by `_cand_ev`), +~0.15 MB on disk, plus a transient sha read of the file at first load. Smaller than the v2 map it sits beside.
Not measured: how many box processes load candidates, and the box's free memory now (GG-2014 reported ~39 MB free and OOM kills on 11-30; I did not re-read it). Check `box_memory` before B-152 adds a candidate.

## Not decided here (operator or B-152)
Whether v2 arms or a re-fit on 2026-27 rows choose the challenger's arms; whether D6 layer 5 should require a net, not a count; the freeze date.
