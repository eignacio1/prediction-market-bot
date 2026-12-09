<!-- session-meta
task_id: W155.5
tier: STANDARD
timestamp: 2026-12-09T17:30:00Z
commit: 466f726
one_line_summary: W155.5: t4-mlb paused in the registry and read as paused by every restart path; t4_mlb_stop + activation_read box tasks added (not filed); ARM_BOOK_CAPS gets an evidence path
gg_touched: GG-2074 (updated, 19 -> 18, stays OPEN), GG-2060 (window-owned, not touched)
vision_pillar: PLUMBING (RUNNING R1 / R2; memory gate GG-2060)
gap_measure: R1 / R2 (t4-mlb counted built-OFF, gate season; no_path items)
gap_delta: no_path 19 -> 18; R2 gate season 0 -> 1
pattern_sweep: t4-mlb restart / alive checks swept across scripts/ src/ deploy/ .github/ .claude/: policy, vps_deploy.sh (main + retry), deploy.yml, healthcheck.sh, deploy_truth, project_ops (added, not in the block list). Left unchanged, safe by reading: governance_scan_full cycle-log check (month-gated), silent_arms / runtime_registry budget (skip non-live)
surface_delta: 0 live; 2 allowlisted box tasks added (activation_read read-only, t4_mlb_stop writer), neither filed; one live service goes to paused
-->

# Handoff W155.5 - stop t4-mlb until spring; prove #760 / #765 activation

Nothing new runs on the box. Kelly 0, demo only.

## Built
- Registry `systemd|t4-mlb.service` -> `paused` (`paused_since` 2026-12-09, reason "MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training"). RUNTIME_MAP re-rendered.
- One reader `deploy_restart_policy.t4_mlb_pause` (stdlib, fail-safe = not paused). Used by: the deploy policy (verdict `paused`, restart_t4=false, no schedule lookup, `--pending` too), `vps_deploy.sh` (clears any pending marker, logs PAUSED), `deploy.yml` (prints PAUSED), `healthcheck.sh` (`--check-paused`, prints PAUSED, no failure), `deploy_truth` (`active_services`, no PENDING alarm), `project_ops` (row ok "PAUSED").
- Box task `t4_mlb_stop` (`scripts/t4_mlb_stop.py`): stop + disable the service; REFUSES unless the box checkout's registry says paused (so it must run after this deploys). Task `activation_read` (`scripts/activation_read.py`): read-only.
- GG-2074 light items: `ARM_BOOK_CAPS` now has a path (`book_caps == raised` on arm-order rows; the earlier "no row names it" was wrong). 18 remain; none of them is light.
- Backlog B-205 (spring restart; there is no start task yet). DECISION_LOG row.
- Tests: `tests/test_w155_5_t4_mlb_pause.py` (15). 197 pass across the deploy / healthcheck / registry / inventory / box-task / project_ops guards. One existing test (`test_main_writes_outputs`) now stubs the pause, since it read the live registry.

## R1 before -> after (computed from the inventory on this checkout, no ledgers)
- incident box_install: built 49 -> 49; off 4 -> 5; needs-box 45 -> 44 (t4-mlb moves from needs-box to off). Running is not claimed to move.
- incident order_path: no-readback 3 -> 2, needs-box 5 -> 6 (ARM_BOOK_CAPS).
- R2 by gate: no_path 19 -> 18, season 0 -> 1, others unchanged. **The window confirms on the box.**

## TO RUN (window, in order)
1. After this deploys: `activation_read` (light; streams mem_sample.log and the last 2 MB of the NHL cron log). Answers: commit per cron run, whether `nhl_filters_precomputed.json` is accepted and no fallback lines since deploy, `history_v2_window.parquet` written, service start vs deploy. Merge time of #760 was 04:23Z; the only RSS seen after it is 165 MB at 14:03Z.
2. Then `t4_mlb_stop`. Then `deploy_truth_read` and `mem_sample_read` after the next evening.
3. Before spring training: restart (B-205).

## Not verified
- Anything on the box: that the stop works, that #760 / #765 are active, any RSS.
- `activation_read` has unit tests for its parsers only; its git ancestry and `filter_supply` calls ran nowhere. mem_sample.log records only the top two processes per minute, so a small cron run can be invisible.
- The box's system python3 runs the policy; written stdlib-only for 3.9, tested on 3.11 only.
- `running_inventory.py --write` takes minutes here (one git log per item).
- Shell cwd the session started in was a stale `w120-2-candidate-arms` branch with 28 uncommitted files; I did not touch it.
