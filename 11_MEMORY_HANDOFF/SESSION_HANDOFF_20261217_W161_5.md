# SESSION HANDOFF: W161.5 (2026-12-17): family registry, strike rule (GG-2084), anchored-delta split, two PREREG drafts
Branch `session/20261217T013320Z-w161-5-family-registry` (worktree off origin/main 8138ccd). Details: `12_EXPLORATORY/anchored_delta/RESULT_W161_5.md`.

**vision_pillar:** BREADTH B1 (+42 registered cells, NOT_IMPLEMENTED: registered, not logging, so B1 logging is unchanged), B4 (props families registered), PROOF P3 (two modal outcomes written before any row), DEPTH D5(b) (the delta as a candidate split, measured, not applied).
**gap_measure / gap_delta (source 2026-12-17, this tree):** registry cells 171 vs 129 before (14 new MarketTypes x 3 bands); unregistered game-scoped NBA families the draws can price: 2 -> 0 (win margin, PRA); NFL 11 -> 0; NHL 1 -> 0. Families the draws cannot price are 60+ series, each with one named missing piece (`legs.missing_piece`). GG: +3 opened (2150-2152, own range to avoid the 2083 collision), 0 closed (GG-2084's evidence is in; its close condition names frozen EXP-045 code and is the window's).

## Done
1. **GG-2084 settled from settled markets** (games before 2026-11-06T01:03Z; public Kalshi API + public nflverse): YES iff value >= N in 33 series, 0 contradictions, 3,000+ equality rows; win-margin buckets inclusive at both ends. PASSYDS undecided by data (steps of 25). Titles are right, `forward_test.py:6` is wrong. Parse used by priced paths UNCHANGED (`nba_combo_shadow` untouched). Rule table + `settles_yes` in `legs.py`, tested on 300+ real settled tickers.
2. `legs.py`: `PRICEABLE_NOW`, `missing_piece`, `rule_status`, KXNHLSAVE alias. 3. Registry: 14 types / 42 cells (see result). 4. Split: 397 NBA ML games, report only. 5. Two PREREG drafts + two HYPOTHESIS_DOCTRINE rows.
**Surprises for the window:** (a) the per-game contrast sd is **0.391**, above the 0.189-0.30 that `PREREG_DRAFT_NBA_BOARD_1` assumed, so its MDE table understates (0.037 at ~686 games, not 0.025); (b) both routes lose after costs on ML (-0.054 / -0.058 per game), outer delta bins net -0.082 / -0.057; (c) of 1,740 sports-only settled combos only 17 are fully priceable today: coverage, not liquidity, is the limit; (d) NHL periods cannot price at all (GG-2150).

## pattern_sweep (GG-2084): wrong or hedged: `nfl_engine/forward_test.py:6`, `nfl_engine/combo_price.py:17` (GG-2152). Right already: `nba_engine/live.py:6`, `ml_team_total.py:4`, `legs.py`.
## surface_delta: +0 services / crons / writers; +14 MarketType members, 42 NOT_IMPLEMENTED cells; +5 scripts under `12_EXPLORATORY/anchored_delta/` (hand-run, no RUNTIME_REGISTRY entry needed).
## TO RUN (window): commit the two PREREG drafts only after 161.2 / 161.3 land (preconditions in each); merge the two drafts with `PREREG_DRAFT_NFL_PROPS_FASTLANE_1`; re-run `delta_split.py` with 161.2's quote cache for spread / total; fix GG-2150 before any NHL period cell.
## Not verified
Season end 2027-04-12 and NFL games left (assumed); Kalshi `expiration_value` semantics on YES markets (inferred from rows, not documentation); tie / overtime settlement rules per series; market p = quote mid (no further devig); RIDE arm not scored (table-driven, no table read);  spread / total quotes (none cached); the STRETCH (PRECISE / PROT) was not started: only their missing-piece lines exist.

## Tests
Full suite on this tree (Python 3.9, local): 8,478 passed; after fixes my files pass (600 in the three affected test files). Not mine: `test_generate_project_state` (network timeout), `test_silent_arms_coverage` and `test_w143_5_disk_rate` (no `tomllib` on local 3.9). Seat toml + rendered md updated for the 42 cells; exploratory isolation fence satisfied (the `exec` wrapper was removed; `ml_rows.json` is committed input, recipe in RESULT).
