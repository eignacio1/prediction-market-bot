# W161.2 — market-anchored draws: acceptance (REPORT ONLY, no verdict)

Code: `board_draws/quotes.py`, `board_draws/anchor.py`, weighted `board_draws/price.py` + `quant/sgp.py`. Tests: `tests/test_w161_2_anchor.py` (16, incl. golden `w=None` == pre-change output to 1e-12, NFL identity on main spread + total).
Scripts: `coverage.py`, `acceptance.py`; numbers `result_w161_2_standin.json`. Admissible only: tip before 2026-11-06T01:03Z; decision = tip - 1 h; quotes from PRICE_ARCHIVE (max age 5400 s); outcomes = Kalshi's own settlement of each held-out market, read for these 99 games only.

## DRAWS SOURCE — read this first
The engine draws (NBA v4_pam `BoardDrawsCache`, NFL `nfl_game_draws`) need the 2026-27 feature stores that live on the box; they are not in a cloud checkout, so **this table is NOT the engine acceptance**. It uses a generic-shape stand-in (`--draws standin`: margin ~ N(0, 13 / 13.5), total ~ N(225 / 45, 18 / 10.5), independent, integer, constants fixed a priori, never fitted on outcomes). Its raw p is the league prior, so "anchored vs raw" mostly measures the market levels the anchor transplants; the number that matters for the engine is anchored vs mid (the bar). `acceptance.py --draws module:function` plugs the engine in; nothing else changes.

## Coverage (step 1: counted before scoring)
| sport | scheduled pre-floor | any archive ticker | quotes at tip-1h on ML + main spread + main total | + >= 1 held-out leg (admissible) |
|---|---|---|---|---|
| NBA | 121 | 66 | 65 | **65** (< 100) |
| NFL | 121 | 106 | 34 | **34** |
| NHL | 64 events with an archive ticker | 64 | 61 | **61** (tip PROXY: 7 pm ET = 23:00Z of the ticker's date; no local NHL start times, so this count is approximate and NHL is not scored) |
Held-out families present in all 99: alt spread, alt total, team total. **No player-prop quotes exist in the archive** (NBA / NFL / NHL series archived: GAME, SPREAD, TOTAL, TEAMTOTAL only), so props are not scored. NBA < 100 so NFL was added per the block (NBA 65 + NFL 34 = 99 scored; NHL's 61 counted only).

## Anchor behaviour (99 games)
status: NBA ok 64 / infeasible 1; NFL ok 33 / infeasible 1. fallback_raw 0% at ESS floors 5 / 10 / 25% of n. ESS share of n (attempted weights): NBA p5 0.43, median 0.75, p95 0.97; NFL p5 0.48, median 0.72, p95 0.87. The 2 infeasible games are stand-in shape artifacts, not anchor faults: NBA 26NOV02OKCCLE (market puts only ~5% of mass on margins 1-2: CLE ML 0.61-0.62 vs CLE -3 at 0.56-0.57, which a normal margin shape cannot meet together; ML residual 0.041); NFL 26SEP13GBMIN (the stand-in's rounded scores tie 3% of the time vs ~0.3% real, so the two ML bands, which sum to ~0.99, cannot both hold; residual 0.007). Both returned uniform weights and were priced raw.
Time / memory: anchor() on 20,000 draws, 4 legs: **0.04 s, 2.7 MB peak** (tracemalloc; first call 0.4 s with the scipy import). The acceptance process itself peaked at 466 MB RSS because it caches archive days.

## Held-out legs, scored on settlement (8,688 legs, 99 games). Differences are anchored minus comparator; game-clustered 90% interval.
| set | legs / games | log loss anchored / raw / mid | anchored - mid [90%] | anchored - raw [90%] | Brier anchored / raw / mid |
|---|---|---|---|---|---|
| all | 8,688 / 99 | 0.4792 / 0.5303 / 0.4756 | +0.0037 [-0.0060, +0.0132] | -0.0511 [-0.0728, -0.0283] | 0.1572 / 0.1749 / 0.1556 |
| NBA | 6,334 / 65 | 0.4821 / 0.5380 / 0.4822 | -0.0001 [-0.0119, +0.0118] | -0.0559 [-0.0830, -0.0283] | 0.1575 / 0.1765 / 0.1575 |
| NFL | 2,354 / 34 | 0.4716 / 0.5098 / 0.4578 | +0.0138 [-0.0018, +0.0301] | -0.0382 [-0.0742, -0.0040] | 0.1566 / 0.1707 / 0.1506 |
| spread | 2,879 / 99 | 0.4751 / 0.5425 / 0.4740 | +0.0011 [-0.0077, +0.0098] | -0.0674 | 0.1556 / 0.1807 / 0.1553 |
| total | 2,432 / 99 | 0.5013 / 0.5395 / 0.4908 | +0.0105 [-0.0058, +0.0264] | -0.0382 | 0.1644 / 0.1771 / 0.1604 |
| team total | 3,377 / 99 | 0.4669 / 0.5133 / 0.4660 | +0.0009 [-0.0102, +0.0121] | -0.0464 | 0.1535 / 0.1683 / 0.1525 |
NFL total is the one cell whose anchored - mid interval excludes zero (log loss +0.0405 [+0.0119, +0.0717], 34 games): a generic normal total shape priced from the main total alone misses the alt-total ladder by that much. Per-family intervals for every row are in the json.
Reading, without a verdict: with a generic shape the anchored p lands within noise of each held-out leg's own mid on NBA (spread, total, team total all within +-0.002 log loss) and is 0.05 log loss better than the unanchored prior on every family; NFL totals show the shape cost. That is the baseline an engine's joint shape has to beat; the engine run is the acceptance.

## Not verified / limits
- Engine draws not run (above). Props not scored (no archive quotes). Stretch (historically quoted same-game combos): count = 0. PRICE_ARCHIVE holds no KXMVE / combo series before the floor (or at all), so there is nothing to price anchored vs raw.
- Anchoring uses main-line quotes only (held-out quotes withheld from `anchor()`, so no leak); in production `anchor()` also projects with every quote it is handed.
- Kalshi settlement rules (OT, ties) are taken from `result`, not read from contract terms.
