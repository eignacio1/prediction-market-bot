# SESSION HANDOFF — W163.1 — 2026-12-18

<!-- session-meta
task_id: W163.1
tier: STANDARD
timestamp: 2026-12-18T19:00:00Z
commit: see PR
one_line_summary: W163.1: ONE pot-of-gold runner on the shared board (store draws, anchor, price_combo, two shapes, RFQ answer beside the price), paused, parity with the old runners on fixtures, swap plan
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH (B4), DEPTH (D6), EXECUTION (read-only RFQ answers)
gap_measure: B4 pot-of-gold family now has one runner built (0 logging until installed); D6 combos wired to anchor + two shapes + RFQ answer in code, not run; E1 none (the runner never accepts)
gap_delta: B4 0 (built, paused, not installed); D6 0 measured (no box run); surface +1 paused registry entry, -0 until the swap retires three
pattern_sweep: combo_rfq_demo.run consumers: `grep -rn "combo_rfq_demo\|D.run(\|R.run(" src scripts tests` -> only combo_rfq_demo.main and tests/test_w127_3_combo_rfq.py call run(); both unchanged (defaults accept=True, on_answer=None), 14 tests pass
surface_delta: +1 RUNTIME_REGISTRY entry (paused, manual, never scheduled); no cron, no service, no box key
-->

**Base:** the checkout was far behind main (no board_draws, no combo scripts); built in `PM-worktrees/20261218T181928Z-w163-1-pot-of-gold-runner` off origin/main a32ab39. RESULT_W162_2 was read from its PR branch (#811), read-only.

**Built:** `scripts/run_pot_of_gold.py`; `challenger.build_combo_row` + `COMBO_FIELDS` (row_source "combo", ledger v2, FIELDS / build_row untouched); opt-in hook in `combo_rfq_demo.run` (`accept=False`, `on_answer`); registry entry (paused); `tests/test_w163_1_pot_of_gold.py` (19 pass, fixtures only). Full detail, parity table, memory, swap plan, limits: `12_EXPLORATORY/pot_of_gold/RESULT_W163_1.md`.

**Parity table (headline):** NBA same-game and multigame vs `combo_price` / `price_multigame` / `build_rows`: equal at 1e-9. Fee: equal only via `money.fee(series, p, 1)` — `costs.fee_per_contract` differs by up to 0.0001 (100-lot amortisation). NFL: exact board vs sampled draws agree within 4 MC se, **cannot be byte-equal**. Named differences: anchoring (old never anchored), 5% unquoted sample dropped, one window instead of three.

**Memory before / after:** fixture 200 combos x 20,000 draws: new 105 MB vs old pricing path 104 MB (same). The old runner's 327 MB is its engine + fetch; the new one imports no engine. **New runner's box peak is NOT measured** (estimate ~158 MB fetch + <= 4 games of draws); `peak_rss_mb` is on every run line.

**Swap line for the window:** (1) producer writing NBA draws + a `tips.json` map (**nothing writes that map today; without it every combo is a no_tip skip**); (2) install the paused entry, one evening overlap with `nba_combo_shadow`, compare decision columns only; (3) move `pick_arm`, `EDGE_MARGIN`, `POT_OF_GOLD_ASK` into `src/` BEFORE retiring `nfl_combo_shadow` (the new runner imports them from there); (4) retire the three; (5) **keep `combo_rfq_demo`'s cron** — it is the only path that accepts (E1 combo fills); the new runner never does. `box.json` / `tips.json` are written by `run_nba_engine_props_shadow.py` via `refresh()`; the combo runners are co-writers and drop their `writes` entries on retire.

**RFQ answer rate:** fixtures prove nothing (fake client). Real: 11-26 demo run, 3 of 3 RFQs quoted (n 3, no rate claimed). The ledger's `rfq.status` makes it a count from the first box run.

**Findings for the window (route, do not bury):**
1. The block says the entry rule is "the router's arm config" — **the router has no combo rule**; the flat `pick_arm` (0.03, ask <= 0.15) lives copied in `nfl_combo_shadow.py` and `combo_rfq_demo.EDGE_MARGIN`. Imported, not redefined; needs a src home before retire.
2. **H-COMBO-POOLED-1's population changes under the new runner** (price = anchored, shape, NBA same-game stratum, window/sample, new T0). DRAFT amendment written, frozen file untouched: `12_EXPLORATORY/pot_of_gold/AMENDMENT_DRAFT_H_COMBO_POOLED_1_W163_1.md`. Approval by name is the window's / Earl's.
3. Anchor tickers come from the combos' own ml/spread/total legs, not the game's open board: player-only combos get `no_quotes` (raw prices). Flagged, not built.

**Not done / not verified:** no run against Kalshi, the demo or the box; real `quotes_at` anchoring only on a hand-built `AnchoredDraws`; STRETCH cross-sport is code-path only (no cross-sport combo in the evidence; NHL draws are 163.5's). Pre-push check: see the PR body.
