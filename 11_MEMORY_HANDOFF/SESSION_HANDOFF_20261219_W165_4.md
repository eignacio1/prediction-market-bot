<!-- session-meta
task_id: W165.4
tier: STANDARD
timestamp: 2026-12-19T05:00:00Z
one_line_summary: W165.4: run_pregame already under big_lock; lock timeout made memory-aware, thin capture locked, install tonight NO (gate unread); NBA props shape: nothing beats the mid, rebounds engine shape most promising (92 games)
gg_touched: none
adr_touched: none
vision_pillar: PLUMBING (unblocks board producer / challenger installs)
gap_measure: PLUMBING
gap_delta: none (no after-fix evening read yet); D5 NBA props application evidence added (RESULT_W165_4_NBA.md, 92 games, 1-13 Apr 2026)
commit: 6403be6
plan_deliverable_moved: no
surface_delta: 0
pattern_sweep: >=100 MB jobs in 00Z-07Z from the sampler tops: locked = pregame, nhl staked, combo, props shadow, player_points, pregame_shadow, ride_board, nba_pregame_shadow, now thin_market_depth_capture
-->
# W165.4 part 1: evening memory gate

**Premise correction:** `run_pregame.py` (25 1 * * *) is the legacy NBA KXNBAPTS run; NBA is in season, so it is NOT paused. It is already under `big_lock` (163.4, merged 12-18 21:45Z, `run_pregame.py:37`). The 12-19 01Z overlap (run_pregame 214 + NHL staked 160, 218 MB free) is one of: (a) 163.4 not yet on the box at 01Z (last deploy_truth_read is 12-18 17:21Z, before the merge, so unconfirmed); (b) the lock's 240 s "run anyway" timeout. Same night: ride_board+props_shadow (00:46) and nhl+ride_board (02:31) overlapped although all are locked, which points the same way. I could not tell (a) from (b): no box access in this session.

**Changes:** `big_lock.py`: at the timeout, if MemAvailable < `PM_BIG_LOCK_ROOM_MB` (500) the waiter waits up to 300 s more, then runs anyway (never dropped). `thin_market_depth_capture.py` (~150 MB, :51 hourly) now takes the lock, 90 s wait. Registry text for run_pregame / thin capture; RUNTIME_MAP regenerated; 3 new tests.
**Justified unlocked:** `demo_cancel_sweeper` (112-136 MB) is a cancel-safety job and must never wait; NFL/NHL in-play (~50 MB); engine-live (own lock); `vps_deploy` pytest gate (140 MB, owned, fail-closed); window box reads run outside 16Z-04Z.

**Projection (idle MemAvailable ~600 MB per the 12-19 04:15Z mem-wait):** with strictly one big job at a time, the hour minimum is 600 minus the biggest job: pregame 214 -> ~385, NHL 160 -> ~440, combo typical 146-240 -> 360-455, combo outlier 381 -> ~220 (fails). Adding the producer (~155 MB NHL, ~61 idle) concurrently: combo typical -> 205-300, borderline. **Install tonight: NO.** Two reasons: (1) the lock is unproven on the box (read back one evening first); (2) the board producer (~155 MB) and challenger are themselves big jobs and take NO big_lock (`scripts/board_draws_produce.py`, owned by 165.3): they must take it before install, otherwise they land beside combo and break the floor.
**Window:** deploy, confirm box HEAD has big_lock + this change, run `mem_sample_read` after one evening (look for BIG_LOCK_TIMEOUT / BIG_LOCK_WAITED lines in the job logs).
Stretch (gate line in session scan): not done; `mem_sample_read.py --summary` already prints the one MEM GATE line.

# W165.4 part 2 (addendum): NBA props shape — `12_EXPLORATORY/nba_props_shape/RESULT_W165_4_NBA.md`
vision_pillar: DEPTH (D5 application evidence for NBA props; feeds 165.5's route table). surface_delta: 0. Report only, no src edit beyond part 1.
- Method = 163.2's, copied (collect/score/shape + unedited ppl/base_run + W161.4's nba_inputs recipe). Collection hit the 60-min cap: **92 games, all 1-13 Apr 2026** (end of regular season); 46 select / 46 score, 1,665 held-out rungs. #820 not landed, so 163.2's tilt was used for engine_rung. Games after Nov 6 not scoreable (engine inputs end with 2025-26).
- Result: nothing beats the mid on any stat. Points: ride. Rebounds: engine shape at the market's level is the best shape (-0.041, borderline; Brier clear) and the raw engine ties the market. Assists: generic suffices. Threes: ride, engine behind. `w161_4_nba_a` changes nothing for players.
- **Window:** resume collection for the other ~900 games with `12_EXPLORATORY/nba_props_shape/run_collect.sh` (~8 h at the API's pace; shard budget is inside the script) outside 16Z-04Z; then `score.py`. Defect for a GG (outside this block): empty batch candles for markets settled before the historical cutoff (163.2 found it; fallback is in `collect.py`).
