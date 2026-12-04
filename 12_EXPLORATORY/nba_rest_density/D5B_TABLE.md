# W141.3 — D5(b) NBA table before / after, build notes, what was NOT verified (detail behind the short handoff)

**Purpose / measure:** DEPTH D5(b) NBA. **Result: the seat count did NOT move** (see table). What moved: one more NBA factor class now has a pre-registered tree split that logs its leaf on every NBA game row.
**Branch:** `session/20261204T070821Z-w141-3-nba-rest-split` (from origin/main 73bed56). Not merged until the checks at the bottom are green.

## 1. D5(b) NBA table — before (factor class x stage, file that proves it)

"Seat stage" = `SEATS/nba.toml` (what `distance_to_optimum.py` counts). "As a tree split" = DOCTRINE's meaning of applied (scored per leaf, net per arm, in the router).

| Class | Seat stage | As a tree split, before | Proof |
|---|---|---|---|
| Matchup (shot zones, pace, net rating, home/road) | applied | S1, S2, S4 are splits; 12 leaves kept, 0 BH | `leaf_maps/nba_depth_v2.json`, `filters/nba_depth.py` |
| Personnel / availability (lineup, who is out) | B5 / B6 interpreted, B7 / B10 applied | S3 logged only, hypothesis closed 11-18 (thin) | `DEPTH_SPLIT_LOGGED` in `filter_supply.py:93`; usage waits on box scores (GG-2036) |
| Rest / back-to-back / 3-in-4 | B2 applied | **none** (engine feature only) | `nba_pregame_features.py` |
| Travel / zones / altitude | B12 applied | **none**; engine path tested null W110.2 | `nba_schedule_geometry.py`, `RESULT_W110_2.md` |
| Venue | covered by B12 altitude | none | same |
| Refs | B13 applied | S5 logged only, closed 11-18 (thin) | `DEPTH_SPLIT_LOGGED` |
| Qualitative | B8 none | none | seat B8 |
| PAM | P1 / P2 applied, P3 / P4 aggregated | PAM splits logged, `PM_PAM_SPLITS` default off | `pam_splits.py` |

**After:** the Rest row changes: **S6 `rest@side` + `density@total`, pre-registered, logged in `depth_leaves`, kept:false, 0 scored rows.** `distance_to_optimum.py` D5b NBA before and after: **2 aggregated / 3 interpreted / 11 applied of 17 — identical.**

**For you (Earl) — one definitional finding, not changed by me:** the seat file already calls B2 (rest) and B12 (travel) "applied", but "applied" there means an engine feature. By DOCTRINE ("a tested split in the tree, scored per leaf on net per arm") neither is applied yet. If you want D5(b) to follow DOCTRINE strictly, those two (and likely B13 refs, S5 closed thin) drop to "interpreted" and the NBA applied count falls. I did not downgrade a headline measure on my own call.

## 2. What was built
- `nba_depth.py`: S6 (`rest_leaves`, `schedule_game`, `team_rest`, `_schedule_index`); `depth_filters` gains optional `schedule=`. Reads only the vendored 2026-27 file + runtime amendments from their `known_at`. Never raises (leaf `unknown`); a prior-game-not-before violation raises `PITViolation`.
- Leaves: `rest@side` = both_b2b / home_b2b_only / away_b2b_only / neither_b2b; `density@total` = both_dense / home_dense / away_dense / normal_density.
- Untouched, as told: `filter_supply.py`, `nba_depth_v2.json`, `filter_splits.json` (no entry written; nothing here is `kept`), `score_depth.py`. Edited: `test_nba_depth_wiring.py` (leaf-set assertion grew by the two S6 names), `HYPOTHESIS_DOCTRINE.md` (H-DEPTH-NBA-S6 row), `SEATS/nba.toml` (comment only on B2, stage unchanged).
- Orders byte-identical: `test_s6_cannot_move_an_arm` — `DepthSplits.lookup` returns the same kept arm and logged list with and without the S6 leaves, for all four series x T1-T3, and the shipped v2 file has no S6 entry.

## 3. PREREG
`12_EXPLORATORY/nba_rest_density/PREREG.md` (EXP-NBADEPTH-002). Forward-only; no look-back test named, so no 2025-26 retro look was run. Frozen before any scored row; only schedule dates were read.

## 4. Calendar (`calendar_out.txt`, `leaf_shares.json`)
Leaf shares on the vendored schedule: away b2b 14.7%, home 11.8%, both 4.2%; away dense 17.4%, home 16.0%, both 9.1%; 16 of 1,226 games `unknown` (the openers). Judged alone: no leaf earns within 104 weeks at +0.05; at +0.10 only away_dense, at 104 weeks. Pooled: +0.10 earns at 23 weeks (2027-05-14, after the regular season, so 2027-28). Held-out bar ~33 games per leaf = ~27 weeks for the largest leaves. **Modal outcome: no S6 leaf is kept in 2026-27.**

## 5. What I did NOT verify
- Nothing ran on the box. I did not check that live NBA rows now carry `rest@side` / `density@total` in `depth_leaves` after deploy. That is the first thing to check after merge.
- Full test suite: I ran the NBA / depth / router / leaf-map / schedule subset (757 passed, 1 skipped, 1 collection error: `test_silent_arms_coverage.py`, `tomllib`, pre-existing), not all of `tests/`. This machine's python is 3.9, so every test importing `tomllib` fails at collection with or without my change (e.g. `test_silent_arms_coverage.py`, confirmed against a stash).
- The game lookup (earliest meeting of the ordered pair whose tip is <= 4 h before the row) is tested on synthetic data and on all 1,226 real games with a row 1 h before tip; it was not checked against real shadow rows.
- Postponements and Cup knockout / play-in games count only once they are amendments; before that rest and density can be understated for those teams (stated in the PREREG).
- Travel (B12) is not in S6.
- Runtime-amendment path (`known_at` gating inside `_schedule_index`) is exercised only by the underlying `_view` tests from W139.1 / W140.2, not by a new S6 test.
