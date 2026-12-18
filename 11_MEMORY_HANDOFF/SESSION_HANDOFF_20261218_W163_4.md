# W163.4 handoff: evening memory peaks (box gate: >= 280 MB free every hour 00Z-07Z)

**Status: PARTIAL, not green.** Attribution done from the sampler's last read (`04_EXECUTION/BOX_TASKS/results/20261217T041958Z_mem_sample_read.md`). The attribution box key is filed. No fix has reached the live crontab, so the gate is unchanged.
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

## 3. What I did NOT do, and why (no number below is measured)
- **No cron, stagger or flock change.** The installers only append lines whose key is new, so a changed minute would leave the old line running beside the new one, and a changed command under the same key never reaches the live crontab. A live change needs a replace-style installer approved by name; W163 forbids installs. Edits to `deploy/cron.*` alone would be inert and would make the repo disagree with the box.
- **No code edits to `nba_combo_shadow.py` or `vps_deploy.sh`** (not in 163.4's file list). 163.1 builds the runner meant to replace combo; its swap plan retires it.
- So the "before / after per hour" table has no "after". Before = section 1.

## 4. Proposed fixes, each needing an owner and a read-back (not applied)
1. **Shared big-job lock** (`flock -w 240 /tmp/pm_big.lock` around the >150 MB jobs: combo, props_shadow, run_pregame, NHL staked, NFL pregame_shadow T3). It stops them from overlapping each other, which is 7 of the 9 bad hours (combo + another 120-170 MB job). Queue cost is about 25 busy minutes an hour by my estimate; unmeasured.
2. **Deploy gate waits for room:** `vps_deploy.sh` defers the gate while MemAvailable < 280 + 140 (re-checked every 5-minute tick, capped at 45 min, then runs). Covers the 01Z pytest hours (12-16 01Z, 12-17 01Z).
3. **Combo:** build the forecaster after the page fetch, so the two are not resident together (guess: saves 50-170 MB, unmeasured), or retire it through 163.1's swap.
4. **run_pregame 01:25 / paper 01:30:** move off the NHL :26 slot, keeping the 5-minute gap between them.
5. **fwupd:** mask the refresh timer (needs an installer and approval).

## 5. Projection and the answer to "can we install tonight"
Per-hour minimum over 12-11..12-17 (MB, floor 280): 00Z 81 · 01Z 256 · 02Z 244 · 03Z 183 · 04Z 388 · 05Z 382 · 06Z 173 · 07Z 443. Five hours are under the floor **before** any fix and before adding the producer or challenger peaks (not measured; both registry entries are paused with no peak_mb).
**Answer: no.** Nothing changed on the box, so tonight's gate is expected red at 00Z-03Z and 06Z. After fixes 1-2 land I cannot project a number honestly, because I do not know how much 1 queues rather than saves. The window's read-back after one evening settles it.

## 6. Follow-ups
- T-1: phase-RSS probe of nba_combo_shadow (imports / forecaster / page / draws) on the box. Without it, fix 3 is a guess.
- T-2: replace-style cron installer, so a schedule or lock change can reach the live crontab without duplicating lines.
- Stretch (scan line): `python3 scripts/mem_sample_read.py --summary` prints the gate line but is not wired into the session scan (it reads the box's log, which the laptop does not have); the scan would need the box key's result file.
