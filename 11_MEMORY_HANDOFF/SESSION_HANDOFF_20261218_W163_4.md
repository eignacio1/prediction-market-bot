<!-- session-meta
task_id: W163.4
tier: STANDARD
timestamp: 2026-12-18T21:35:00Z
commit: f4348f5
one_line_summary: W163.4: 00Z-07Z memory peaks attributed, 8 big jobs share one lock, deploy gate waits for room; gate not yet read back (PR #816)
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (unblocks the board-draws producer/challenger installs)
gap_delta: none (no after-fix box reading yet; before: 9 of 49 gate hours under 280 MB, 12-11..12-17, mem_sample_read result 20261217T041958Z)
pattern_sweep: two big jobs overlapping under the 280 MB floor: grep of RUNTIME_REGISTRY schedules for >100 MB starts per minute 00Z-07Z -> every minute occupied, so a shared lock (8 jobs) replaced minute-picking; unlocked remainder: engine-live (own lock), NFL/NHL in-play 50 MB runners
surface_delta: 0 (no component added; 5 registry entries gained peak_mb; lock is code, not a cron line)
-->

# W163.4 handoff: evening memory peaks (box gate: >= 280 MB free every hour 00Z-07Z)

**Status: fixes written, gate NOT yet read back.** Attribution done from the sampler's last read (`04_EXECUTION/BOX_TASKS/results/20261217T041958Z_mem_sample_read.md`). The attribution box key is filed. Fixes ship with the code (no crontab install); the gate is unchanged until the window deploys and reads back one evening.
vision_pillar: PLUMBING (it unblocks the board-draws producer / challenger installs). surface_delta: 0 (no component added; 5 registry entries gained peak_mb).

## 1. Attribution (nights 12-11 .. 12-17, hourly minimum at 00Z-07Z, top-2 processes by RSS)
Hours under 280 MB: 9 of 49. Who was in the room:
| hour | MB | processes |
|---|---|---|
| 12-11 01Z / 02Z | 270 / 244 | run_pregame.py 213 + nhl staked 159 / player_points T3 123 + nba_combo_shadow 123 |
| 12-12 00Z | **81** | nba_combo_shadow **381** + run_props_arm_orders 76 |
| 12-16 00Z / 01Z / 03Z / 06Z | 163 / 260 / 183 / 173 | combo 179 + run_pregame_shadow 170 / pregame_shadow 171 + **pytest 139** / combo 233 + ride_board 123 / combo **327** + props_shadow 71 |
| 12-17 00Z / 01Z | 231 / 256 | combo 146 + player_points 126 / **pytest 138** + pregame_shadow 126 |

- **nba_combo_shadow is in 6 of the 9 failing hours.** Its peak is 227-381 MB even when no game is in its window (12-16 06:45Z, 327 MB), so the per-game draws cache is NOT what peaks: it is the forecaster (box.json grows through the season) plus the Kalshi page parse, resident together. The draws cache is ~5 MB a game. I could not measure the split here (the data is on the box); `mem_evening_attrib` does not split it either. See follow-up T-1 below.
- **pytest owner: `scripts/ops/vps_deploy.sh`** (cron `3-58/5 * * * *`). When origin/main moves it runs the approval-path gate, `python -m pytest tests/test_approval_path_invariants.py tests/test_golden_replay.py`, in a scratch worktree, fail-closed (script line ~147). The window merges in the evening Pacific, which is ~01Z. It is not a rogue process; the registry entry just never said so. Now it does (purpose + peak_mb 140).
- 01Z cluster: run_pregame.py (01:25, 213 MB) overlaps NHL staked T3 (:26) on 12-11 and 12-15.
- Unowned system process: `fwupd` 214 MB at 06:23Z on 12-14 (apt firmware refresh, not ours). Masking it is a box write, so it needs an installer and the operator's named approval; I did not build one.
- The sampler keeps names and RSS only, no command lines. The new box key adds a `ps` snapshot with full command lines and the deploy-gate log lines.

## 2. What changed (all inside 163.4's files)
- `scripts/mem_sample_read.py`: `--evenings N` (per night x hour minimum with top-2, per-hour minimum, who is present in under-floor hours) and `--summary` (one `MEM GATE GREEN/RED` line). Tests: `tests/test_w163_4_mem_evenings.py`.
- `scripts/box_tasks.py`: key `mem_evening_attrib`, read-only. Request filed: `04_EXECUTION/BOX_TASKS/requests/20261218T2033Z_mem_evening_attrib.toml`. **The window must run it outside 16Z-04Z** (the file's timestamp is not a run time).
- `RUNTIME_REGISTRY.toml`: peak_mb + peak_source on nba_combo_shadow (381), run_nba_engine_props_shadow (235), run_pregame.py (213), thin_market_depth_capture (147), vps_deploy (140, pytest gate). RUNTIME_MAP.md regenerated.

## 3. Fixes (second commit; all ship with the code through vps_deploy, NO crontab install needed)
1. **Shared big-job lock** `src/prediction_market_bot/big_lock.py`, taken at the top of `nba_combo_shadow`, `run_nba_engine_props_shadow`, `run_nhl_shadow_staked`, `run_pregame_shadow` and `run_pregame` (before their numpy/pandas imports). Two of these never run at once. Now also `run_ride_board` (waits 120 s), `run_nba_player_points_shadow`, `run_nba_pregame_shadow` (added in the third commit: they were the co-residents in 12-16 03Z, 12-17 00Z, 12-13 00Z, 12-15 00Z). Waits up to 240 s, then runs anyway and prints `BIG_LOCK_TIMEOUT` (no logging arm is dropped). Off with `PM_BIG_LOCK=off`. This is the stagger: it removes the overlaps by construction instead of by minute-picking, which cannot work here (every minute of 00Z-07Z has a >100 MB start within 3 min). **Measured here (macOS):** a process waiting on the lock is 8 MB RSS; the same process after numpy+pandas is 71 MB. On the box that is the cost of each queued waiter. It covers the combo-with-another-big-job hours (12-11 02Z, 12-16 00Z, 12-16 06Z partly, 12-17 00Z) and the 01Z run_pregame + NHL overlaps; it does NOT cover the engine-live jobs (they already share their own lock) or the NFL/NHL in-play 50 MB runners.
2. **Deploy gate waits for room** (`vps_deploy.sh`): when MemAvailable < 420 MB (280 floor + 140 pytest) the tick exits, the next 5-minute tick retries, for at most 45 min, then the gate runs anyway (never starves a deploy; still fail-closed). The gate also runs under `nice -n 10`. Tests: `tests/test_vps_deploy_script.py` (defer, run when there is room, cap).
3. **Combo:** the forecaster (box.json) is now built AFTER the Kalshi page fetch and a `gc.collect()`, so the two are not resident together. Output-neutral by construction (closures read `fc` at call time; test checks the order). **Saving: not measured** (box data not available here); the read-back is the box key plus one evening.
4. **fwupd, run_pregame 01:25 move, flock on thin_market_depth_capture:** not done. fwupd needs an installer; the 01:25 job now queues behind the lock instead of being moved; thin capture is hourly and short, self-overlap is not seen in the data.

## 4. Deploy and read-back (the window)
Merge -> vps_deploy pulls (the code gate runs under the new waiting rule only from the NEXT deploy, since the old script performs this one). Run `mem_evening_attrib` after one full evening (outside 16Z-04Z). Expected check: no under-floor hour where two of the five locked jobs are named together; any `BIG_LOCK_TIMEOUT` lines in logs/*cron.log mean the queue is too long (then raise wait or drop a job from the lock).

## 5. Projection and the answer to "can we install tonight"
Per-hour minimum before (12-11..12-17, MB, floor 280): 00Z 81 · 01Z 256 · 02Z 244 · 03Z 183 · 04Z 388 · 05Z 382 · 06Z 173 · 07Z 443. Hours attributable to a pair of locked jobs or to the pytest gate: 12-11 01Z/02Z, 12-12 00Z, 12-16 00Z/01Z/03Z(combo+ride_board: NOT locked)/06Z(combo+props: locked), 12-17 00Z (combo+player_points: NOT locked)/01Z. If the lock and the gate wait remove exactly those pairs, the remaining under-floor hours are 12-16 03Z and 12-17 00Z, both combo with an unlocked job, so I would have projected amber; with ride_board / player_points / nba_pregame_shadow now locked too, every pair seen in the 9 bad hours except engine-live + one other is covered. **Still not a measured green.** Producer and challenger peaks are unmeasured (paused, no peak_mb), so there is no "added on top" number either.
**Answer: not tonight on this evidence.** Tonight's read-back decides it; if combo+ride_board / combo+player_points still fail, add those two to the lock (a one-line guard each) or retire combo through 163.1.

## 6. Follow-ups
- T-1: phase-RSS probe of nba_combo_shadow (imports / forecaster / page / draws) on the box. Without it, fix 3 is a guess.
- T-2: replace-style cron installer (only needed for crontab-level changes like the fwupd mask).
- Stretch (scan line): `python3 scripts/mem_sample_read.py --summary` prints the gate line but is not wired into the session scan (it reads the box's log, which the laptop does not have); the scan would need the box key's result file.

## Strategic Decisions This Session
| Decision | Why |
|---|---|
| Fix memory overlap in code (shared /tmp lock, taken before heavy imports; run-anyway after the wait) instead of editing crontab lines | Installers append only new keys, so a changed line duplicates or never lands; W163 forbids installs |

## One thing pending / resume
Window: merge PR #816, deploy, run box key `mem_evening_attrib` after one full evening (outside 16Z-04Z), compare to section 1. Resume: `git fetch && git checkout w163-4-box-memory-peaks`. Not done: fwupd mask (needs installer, approval by name), session-scan MEM GATE line, combo saving unmeasured.
