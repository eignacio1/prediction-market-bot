# W155.4 SPEC — Muse split candidate 1: MLB home-park run environment on KXMLBTOTAL (2026-12-09)

**Verdict of this SPEC: NOT SCORED. The detectable effect is above 4c on every candidate; stopped at the SPEC per the block's rule.** Nothing wired, nothing switched on, nothing run on the box.

## Candidate chosen (of #773's three)
Candidate 1: prior-season park run factor (Savant / FanGraphs table; Muse group is season-end, so PRIOR-season only) as a split on the MLB game total.
It is the most priced games (735), point-in-time (park is known at listing, prior-season table), and outside every rule-3 population (2026 MLB rows are the look-back corpus; no forward test touches them).
Candidates 2 and 3 were worse: #2 is the same 735 games with an unchecked umpire-assignment feed; #3 is 265 NFL games.

## The split, as it would be run
- **Rule:** tercile of prior-season park run factor (low / mid / high), home park, fixed from the table before any price is read.
- **Arms:** ride the market, fade it, no bet (per-leaf arm, ADR-0077). Total contract is the rung nearest 50%.
- **Rows:** 2026 Aug-Sep Kalshi-archive priced MLB games, last mid at least 10 min before first pitch: **735 games, 58 game dates**, one contract per game (so game-clustered = per game; clustering by date is stricter). Source: `12_EXPLORATORY/mlb_engine/RESULTS_W106_4_MARKET.json` (`total_matched` 735), as published; not recounted.
- **Fit / held-out:** a fit window and a later held-out window by date, roughly half each: held-out about 367 games, about 122 per tercile.

## Power (rule 4 convention: 2.5 x sd / sqrt(n), one-sided 0.05, 80% power)
Per-game sd is bounded from below, not assumed: one contract per game, outcome 0/1, price at the rung nearest 50%, so sd = sqrt(p(1-p)) >= 0.49 for any p in [0.40, 0.60]. I did not measure the realised price spread (not computed here); the 0.49 bound holds if the rung stays in that band, which "nearest 50%" implies.

| Population | n | min detectable net per contract (sd 0.49 / 0.50) |
|---|---|---|
| All 735, pooled (an in-sample ceiling, no held-out) | 735 | 0.045 / 0.046 |
| Held-out half, pooled | ~367 | 0.064 / 0.065 |
| Held-out, per tercile | ~122 | 0.111 / 0.113 |

**Over the 4c bar in every row, including the best case (all 735 games, no held-out).** To detect 4c the held-out set alone needs about 940-980 games; the 2026 archive holds 735 in total.
It also uses Aug-Sep only (58 dates), so a time split puts the held-out window in one stretch of the season.

## Two more blockers
- **No seat:** `SEATS/mlb.toml` is a STUB (v0, `factors = []` on every cell, including `mlb_game_total`). The park table is a model input in `mlb_engine` (W106.4: park +0.0024 Brier alone on totals), but no seat names it, so there is nowhere in the tree for the split to sit.
- **MLB is idle until the 2027 season**, so there is no forward test to propose before the rows to power it exist.

## What would make it scoreable (reopen conditions)
1. Opening Day 2027 onward: 2027 MLB total rows plus the 735 reach about 940-980 held-out-able games after roughly the first third of the season (about 2,430 games a season; the archive prices about 30% of them, so about 730 priced per season: both seasons together clear ~1,460).
2. A filled `mlb.toml` seat with a park factor entry, set only from a file on main (its own stage rule).
3. A forward test would be pooled across terciles and sequentially monitored (B-198), written as a `PREREG_DRAFT_*.md` for Earl, not frozen.

## Not verified
- 735 / 58 are the published W106.4 figures, not recounted. Realised price band of the chosen rung not recomputed. The 2027 priced-game rate (about 30%) is an extrapolation from the 735 of 2,429. No park-table value was read for this SPEC.
