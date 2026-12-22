<!-- session-meta
task_id: W166.2
tier: STANDARD
timestamp: 2026-12-19T09:30:00Z
commit: see PR
one_line_summary: W166.2: NFL same-game dependence atlas (2025 + 2026 wk1-15) and versioned correction w166_2_nfl_a (marginals held fixed; held-out lift error better on 5 of 10 pairs, worse on 1); the box / RFQ half (item 1) NOT run because the runner is not on main
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH B4 / DEPTH D5(b) (NFL joint structure measured; correction published, not wired)
gap_measure: D5(b) NFL same-game pairs with a measured, versioned correction: 0 -> 4 (same-player, QB x receiver, RB rush x margin; one pair worse); B4 unchanged (nothing installed)
gap_delta: 0 GG opened or closed
pattern_sweep: factor variance added on top of a NegBin's own overdispersion (inflated marginals) -> grep PASS_FACTOR_VERSIONS / factor_nodes: w161_4_nfl_a multiplies mu by z with alpha unchanged, so it inflates the marginal variance of REC / PASS stats; NOT changed (W161.4's file section, unwired), flagged below
surface_delta: 0 (no cron, service, box key)
-->

# W166.2 handoff: NFL same-game structure, correction `w166_2_nfl_a`

**Status: items 2-4 done (report only, nothing wired, default `base` bit-identical). Item 1 (box RFQ read + dry run) NOT run: TO RUN. Stretch (NBA) not started.** Full numbers: `12_EXPLORATORY/nfl_joint_structure/RESULT_W166_2.md`.

## What moved
- Same-game pairs the layer under-prices (2026 held-out lift error, cents): same-player catches x yards -13.8, QB yds x WR yds -9.9, QB x WR catches -6.5, RB rush yds x margin -2.5. After `w166_2_nfl_a`: -5.9, -3.0, -3.6 / -4.0, 0.0. Still under-priced by 3-6c on the first three.
- **One pair got worse:** WR1 rec yds x team total, -0.2 -> +3.2c (the 0.5 script loading overshoots 2026). Left as fitted on 2025; drop it in a v-next on fresh weeks.
- The first fit inflated marginal variance (~2x on receptions); caught by the new test, fixed with a per-stat log-variance cap, refit. Only the capped version is published.

## Open / for the window
1. **Item 1 is the block's point and is undone:** `run_pot_of_gold.py` and the two box keys exist only in open #817 / #827. After #827 lands: commit `BOX_TASKS/requests/pot_of_gold_rfq_answers_read.toml`, read `results/`, then one `pot_of_gold_dry`. Then fill the RFQ table and the "our joint p vs their answer" table in RESULT section 1. Install line for the runner: not produced (nothing on main to install; it is #817's `scripts/run_pot_of_gold.py`, paused, nothing installed).
2. Wiring: no pricer integrates over `joint_v2_nodes` (one team node + one node per receiver). Until it does, no price changes.
3. `w161_4_nfl_a` (published, unwired) inflates marginal variance as noted in pattern_sweep; if it is ever wired, use the capped v2 form.
4. Environment: the repo `.venv` symlink is broken on this Mac; ran with `/usr/bin/python3` (pandas 2.2, numpy 1.26, pyarrow 21). Data: the 12-18 NFL cache in the w162-3 worktree (2026 through week 15); not committed.
5. Checkout `w120-2-candidate-arms` in the main folder is ~8,000 commits behind main with uncommitted files; I left it untouched and worked in a worktree.

## Pushback / Surface / Dependencies
Pushback: the block's step 1 cannot be done from main; the Wave 166 set should have sequenced #827 first. Surface: 0. Dependencies: #827 (runner, keys) for item 1; a pricer that integrates the factor nodes for any effect.
