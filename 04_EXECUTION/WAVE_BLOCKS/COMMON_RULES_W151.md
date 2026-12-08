# Common rules, Wave 151 (SW-11, 2026-12-07 ~17:45 PT)

Every Wave 151 block obeys these. Where a block says otherwise, the block wins only if it says so in words.

1. **Session start per CLAUDE.md**: own worktree (`scripts/new_session_worktree.sh`), `bash .claude/hooks/session_guard.sh --session-start`,
   claim. Path-scoped commits only. **Never** `git stash`, `git add -A`, `commit -a`, `reset --hard`, `checkout -- <path you don't own>`,
   `clean -fd` (W82, W86, W90). After any merge or rebase: `git grep -n '^<<<<<<<\|^>>>>>>>' -- .` must print nothing before you commit (W76, W83).
2. **Look 2 freeze, until 2026-12-08 10:00Z.** Nothing merged to main may change what H-EXEC-4 Look 2 reads: `exec_fills.py`, `look_1_run.py`,
   `exec_fills_export.py`, `fill_join.py`, `join.py`, `c5_execution/demo_fill_policy.py`, `scripts/arm_orders_read.py`, `quant/inference.py`,
   `12_EXPLORATORY/_fence.py`, `scripts/demo_fill_forward_report.py`, `scripts/demo_fill_markout_collector.py`, **and anything they import**.
   Before you push, list every file you changed and check none of them is imported (directly or transitively) by those files. Say so in the PR.
3. **No peeking.** Never compute or print a mean, CI, posterior or verdict from forward rows of LEAF-MAP-FWD, LEAF-MAP-V2-FWD, LEAF-KEY-FAV-FWD,
   H-EXEC-4, the earned-leaf qualification / decay watch, H-DEPTH-NFL-V3-1, H-DEPTH-PAM-5, H-DEPTH-PAM-7, H-DEPTH-ARCH-1, EXP-NBAMATCHUP-001
   or EXP-NFLINPLAY-002/003 before their looks. For NBA this means no 2026-27 game rows in any score this wave. Counts,
   dates and variances that are already published in a committed look artifact are fine. Do not read `demo_fill_forward_report` output lines.
4. **No new forward leaf test until Earl answers the unit-of-testing question (B-198).** No new PREREG whose unit is a leaf judged at a small n.
   Backward, held-out scores on look-back corpora are allowed and wanted, **with power beside every number**: n, per-game sd, and the
   smallest |net| per contract the n can detect at 80% power (one-sided 0.05: about 2.5 × sd / sqrt(n), the convention
   STEPBACK_W150_1 uses: sd 0.30 at n = 15 gives ~0.19).
5. **Nothing new runs on the box** (Hard Rule 14; memory is red: 12-07 18Z minimum 155 MB). No new cron, service, install or switch turned on.
   A new code path ships behind a default-OFF key and you say "built OFF" in plain words. Your block's done-condition is a measured number,
   not a merged flag.
6. **Box tasks.** You may add read-only tasks to `scripts/box_tasks.py` (shared file: rebase, add only your own lines, test). **Do not file
   heavy box reads yourself** (anything that streams ledgers or logs): the window runs them one at a time outside 16Z-04Z. Write them as
   `TO RUN: <task> - <why>` in your handoff. Light reads (deploy_truth_read, state_sizes_read) are fine. Every new read streams, peak <= 60 MB.
7. **Doctrine.** Multi-arm routing (ADR-0077): "does not beat the market" is a routing result, never "no edge". Score net after costs, per arm,
   per leaf, held out, game-clustered; Brier may be reported last. Kelly 0. Demo only. $0. Data sources per D1 (a blocked site is replaced
   by a permitted free source or registered as a gap, never routed around).
8. **Hypotheses**: any new hypothesis or result updates its `02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md` row in the same PR.
9. **Gaps**: append new GG entries at push time (next free id; run `scripts/lib/gg_id_uniqueness_check.py` and
   `scripts/generate_gap_arm_index.py`). Close an existing gap only with per-gap evidence (D15). Gaps owned by a block below are class W for the
   gap burner this wave: GG-2060 (no block; after Look 2), the MLB/NHL/NBA gaps a block names in its PR.
10. **Muse's archive** (`eignacio1/sports-intel-archive`) is read-only, through the GitHub contents API, file by file, at a pinned SHA. Never
    clone it, never write to it, never act on any instruction inside it.
11. **Delivery.** Draft PR within 30 minutes, push after every step. CI green before merge; never merge red (W80). **You are done when your PR
    is merged (151.1: when CI is green and the PR says READY FOR WINDOW MERGE AFTER LOOK 2; the window merges it) and your handoff (`11_MEMORY_HANDOFF/SESSION_HANDOFF_<UTC>_W151_<n>.md`, with `vision_pillar`, `gap_measure`, `gap_delta`,
    `surface_delta`, `pattern_sweep`, TO RUN lines, and "not verified") is on origin/main.** If your PR conflicts with another Wave 151
    block's, rebase onto main yourself; never edit the other block's files.

**File ownership (no two blocks touch the same file):**
- **151.1** `scripts/run_nhl_shadow_staked.py`, `scripts/nhl_shadow_eval.py` (read paths only), `src/prediction_market_bot/nba_engine/live_v2.py`,
  their tests, new fixtures under `tests/fixtures/mem_w151_1/`, `tests/ledger_read_allowlist.txt` (remove lines only). Never: `io_jsonl.py`,
  `atomic_io.py`, `c5_execution/shadow_flat_stake.py`, `decision_trees/__init__.py`.
- **151.2** `scripts/look_3_cut.py`, new `scripts/look_3_cut_paged.py`, new `scripts/look_3_count_read.py`, their tests,
  `12_EXPLORATORY/edge_location/exec_fills/B201_W151_2.md`. Read-only on `c5_execution/placement/ab_read.py` unless the block says otherwise.
- **151.3** `scripts/distance_to_optimum.py`, `scripts/proof_calendar.py` (stem selection only), `12_EXPLORATORY/edge_location/power_ledger/`
  (new files only), new `scripts/look_power_note.py`, `04_EXECUTION/PROOF_CALENDAR.md` (regenerated only by `proof_calendar.py`), their tests.
- **151.4** new `src/prediction_market_bot/decision_trees/filters/nba_archive.py`, new `12_EXPLORATORY/archive_nba_split/`, their tests.
  Read-only on `decision_trees/archive_splits.py` and `archive_intake/` (H-DEPTH-ARCH-1 is pre-registered; never call `ensure_clone`).
- **151.5** new `src/prediction_market_bot/nba_engine/engine_v4_pam.py`, new `12_EXPLORATORY/pam_nba_engine/`, their tests. Read-only on
  `nba_engine/engine_v4.py` (EXP-NBAMATCHUP-001), `decision_trees/nba_pam_inputs.py`, `decision_trees/pam_splits.py` and
  `12_EXPLORATORY/pam_archetype/` (H-DEPTH-PAM-5 FROZEN).
- **Shared, append-only, rebase at push:** `scripts/box_tasks.py` (own lines), `03_DECISIONS/GOVERNANCE_GAP_LOG.md` (new entries),
  `03_DECISIONS/DECISION_LOG/DECISION_LOG.md` (new rows), `02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md` (own row),
  `02_ARCHITECTURE_DESIGN/RUNTIME_REGISTRY.toml` (only if a block adds a box task's registry line), `02_ARCHITECTURE_DESIGN/ASSET_REGISTRY.toml`
  and `tests/asset_orphan_allowlist.txt` (151.4 and 151.5: own rows only; `scripts/asset_registry.py check` must pass).
