<!-- session-meta
task_id: W134.4
tier: STANDARD
timestamp: 2026-12-01T00:50:00Z
commit: see PR
one_line_summary: W134.4: NFL combo shadow now prices player legs from the board's joint draw; priced 174 -> 2,847 of 87,938 live same-game combos (0.2% -> 3.2%); 4 yardage/TD stats failed the frozen 2025 gate and stay unpriced
gg_touched: none
adr_touched: none
plan_deliverable_moved: yes
vision_pillar: BREADTH B4 (priced share of the NFL parlay family; family still not installed) + DEPTH (joint pricing of player legs)
gap_measure: B4 priced share
gap_delta: priced combos 174 -> 2,847 of 87,938 (one local replay of the live list); B4 itself unchanged until install
pattern_sweep: filter-while-paging (#617) kept: eligibility test inside the paging keep. Cache-key sweep: PlayerPricer cached by ticker and leaked the YES vector to the NO side (caught by a test, fixed, regression test added); no other side-keyed cache found in nfl_engine/
surface_delta: 0 (no registry entry, cron, install or box task added; writer still NOT installed)
-->
# Handoff W134.4 - NFL combo shadow prices player legs (EXP-NFLCOMBO-002), NOT installed

**Priced share, before -> after (same live list, 87,939 same-game-capable combos, replay `--no-window`, read only, no orders, no box):** fully priced **174 -> 2,847** (0.2% -> 3.2%); partially priced 34,440 -> 64,568. (The W133.4 "62 / 4,024" was an in-schedule subset; this run uses the whole paged list and only 1 game had a board at run time, 1,090 combos `no_board`.)
**Priced legs by type, after:** TD 66,756 · REC 53,139 · RSHATT 19,623 · RRYDS 7,211 · PASSATT 6,352 · PASSCOMP 5,316 · PASSINT 4,746 (game legs unchanged: GAME 16,551, TOTAL 12,361, SPREAD 10,027, TEAMTOTAL 6,243, WINMARGIN 347).
**Still unpriced (counted, never guessed):** RECYDS 112,867 · PASSYDS 57,109 · RSHYDS 62,846 · PASSTDS 22,247 (all `player_stat_gate_failed_<stat>`) · `...PROT` 172,570 · half 5,494 · quarter 2,106 · first TD 2,345 · player_unparseable 2,221 · precise 618.

**How each is drawn:** per board support point, `y | (own pts, opp pts) ~ NegBin(mu, alpha)`, `log mu = b0 + b1 log(rate+eps) + b2 log((own+3)/25) + b3 log((opp+3)/25)`; rate = point-in-time, recency-weighted, shrunk per-game rate from nflverse. Combo p = sum over support of p(point) * prod P(leg | point); correlation comes from the shared game draw. Code: `nfl_engine/player_layer.py`, `combo_price.py`, `scripts/fit_nfl_player_layer.py`, `scripts/nfl_combo_shadow.py` (`--no-players` = the before). Frozen `models/nfl_player_layer_v1.json` + `.sha256` (force-added; `models/` is gitignored), hash verified on load, failure degrades to game legs only with `NFL_PLAYER_LAYER_UNAVAILABLE`.

**Gate result (rule fixed before the first fit):** PASSATT, PASSCOMP, PASSINT, RSHATT, REC, RRYDS, TD pass; **PASSYDS, PASSTDS, RSHYDS, RECYDS fail** and stay unpriced. These four are the top blockers, so the gain is smaller than it could have been. Hypothesis closed (EXP-NFLCOMBO-002 yardage / passing-TD v1, parked for R&D); a v2 needs a fresh holdout (2026 weeks).

**PREREG handling:** `PREREG.md` untouched. New `12_EXPLORATORY/nfl_combos/PREREG_EXT_PLAYER_LEGS.md` + HYPOTHESIS_DOCTRINE row EXP-NFLCOMBO-002, same PR. Rows with player legs carry 4 flags, so the frozen "no flags" scored-row filter excludes them; they count for coverage only. Judged n unchanged.

**Bug caught by tests:** the player-leg cache was keyed by ticker, so a NO leg got the YES vector. Fixed (cache the YES vector, apply the side after), regression test added.

**Memory:** replay of the full list loads the JSON: py peak 1,401 MB, RSS peak 2,331 MB (before 1,329 / 2,495). That is replay mode, NOT the paged live run; the paged path with the filter inside `keep` was not re-measured live here. Not measured on a full Sunday slate.
**Install:** unchanged; `nfl_combo_shadow_install` awaits the operator's approval by name. Nothing installed, no box task run.

**Not verified:** calibration by actual board draws (no stored 2025 boards; the gate marginalises over a Gaussian); teammate residual correlation, same-player cross-stat, availability / injuries, opponent defence (all flagged); anytime-TD scope (rush+rec) vs Kalshi rules; jersey not used, ambiguous names stay unpriced; Kalshi combo fee multiplier; moneyline tie rule; `...PROT` semantics; `tests/test_silent_arms_coverage.py` not runnable locally (Python 3.9, no tomllib; CI covers it); live paged memory.

**Pushback:** four stats failing the gate means player-yardage combos (the largest blocker) stay unpriced; I kept the gate as written rather than loosen it to raise the share.
**Surface:** 0 added.
**Dependencies:** operator approval to install; a 2026-weeks holdout for a yardage v2; GG-2018 (strike convention) unchanged.
