<!-- session-meta
task_id: W133.4
tier: STANDARD
timestamp: 2026-11-29T02:00:00Z
commit: see PR
one_line_summary: W133.4: NFL same-game combo shadow script built, pre-registered (EXP-NFLCOMBO-001), registered as paused, install task stub NOT run; 62 of 4,024 in-schedule NFL same-game combos fully priced (1.5%)
gg_touched: GG-2018 (new, OPEN: forward_test.py strike convention "> N" vs live ">= N")
adr_touched: none
plan_deliverable_moved: yes
vision_pillar: BREADTH B4 (1 -> 2 parlay families once installed), DEPTH D3 (+1 pre-registered challenger); neither moves until installed
gap_measure: B4, D3
gap_delta: 0 now (not installed); +1 each on install
pattern_sweep: filter-while-paging, never hold the full list (same as #617 for combo_rfq_demo); not swept into combo_rfq_demo.py (W133.1 owns it)
surface_delta: 0 (registry entry status paused, cron file not deployed, install task not run)
-->
# Handoff W133.4 - NFL same-game combo shadow, pre-registered, NOT installed

**Built:** `scripts/nfl_combo_shadow.py` + `src/prediction_market_bot/nfl_engine/combo_price.py`. Pages Kalshi open combos (`mve_filter=only`), filters to NFL same-game while paging, prices each leg set exactly from board_v2's joint (home margin, total) pmf (enumeration over the support; mc_se 0; dependence carried by the joint). Legs priced: moneyline, spread, game total, team total, win-margin buckets. Anything else is logged `unpriced: <reason>`, counted, never guessed. One row per combo per run: combo id, legs, model p, market p, edge after fee, arm (ride / fade_yes / fade_no / pot_of_gold / no_bet). Output `exp_output/COMBO_SHADOW/NFL_SAME_GAME_COMBO.jsonl`.

**Live read (one local run, read only, no orders, no box):** 400 pages hit the page cap (400,000 combos fetched; the list is larger than the old "80,000" assumption, so the run reports `truncated`). 4,024 in-schedule NFL same-game combos; **62 fully priced (1.5%)**. About 95% contain a player-prop leg the engine does not draw; only 5 combos had a quote. Unpriced by leg type: player props (yards, receptions, TDs, `...PROT` variants), first-half and quarter markets, precise totals. Priced share is the whole story: the scored-row filter starves, so PREREG says so.
**Memory:** Python peak 83.8 MB, RSS peak 252.4 MB, about 4m16s for the 400-page run. Measured on the live list locally, NOT on a full Sunday slate under the cron cadence.

**Pre-registration:** `12_EXPLORATORY/nfl_combos/PREREG.md` (EXP-NFLCOMBO-001) + HYPOTHESIS_DOCTRINE row, same PR. 8 leaves (legs 2-3 / 4+ x team-side leg yes/no x T-120 / T-30), net after costs per arm, forward rows only. Judged n 250 scored rows per leaf from >= 40 games. **Not reachable in 2026.** First look with a chance of judged n: after Week 10 of 2027 (Tue 2027-11-16). This season is a coverage measurement.

**Install:** task `nfl_combo_shadow_install` (plus `_readback`, `_uninstall`) in `scripts/box_tasks.py`, NOT run. Cron file `deploy/cron.nfl_combo_shadow` (`23 */2 * * 0,1,4,6`). Registry entry status paused. Operator approves the install by name after the box is GREEN (see W132.1).

**Open for decision:** list is over 400k combos and hits the cap; a narrower server-side filter is needed. `series_ticker=KXMVECROSSCATEGORY` is accepted by the API but no NFL-specific filter was found. Board lines come from the nflverse schedule, not live Kalshi ladders.

**Not verified:** Kalshi combo fee multiplier (fee is 0.07p(1-p) single-market formula); NFL moneyline tie rule (flag `ml_tie_rule_unverified`); semantics of the `...PROT` series; strike convention conflict with forward_test.py (GG-2018); a full Sunday slate under cron; pot_of_gold ask threshold 0.15 is a design choice, not derived; `tests/test_silent_arms_coverage.py` not runnable locally (Python 3.9, no tomllib; CI covers it); `test_runtime_registry` live-background test flaked once in a broad run and passes alone.
