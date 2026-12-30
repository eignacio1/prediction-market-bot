# W188.1 parked 2026-12-30 (operator travelling, laptop closing)

Done and committed: SPEC.md (the rule), steps 2-4 (lead switch, late news in both prices, price_race.py and the morning job) with tests.

Step 6, replay (not finished):
- `fetch.py` ran; inputs are in `_raw/` in this worktree (not in git).
- `replay.py` first full run finished in 22 min but the two runs differed: the settlement step stops at 1,500 calls, so run 1
  left 876 markets unsettled. The harness now settles until nothing is capped. The rerun from an empty results cache was
  stopped part way. No REPLAY.json or pages from it yet.

Next: run `replay.py` (about 20 min, `.venv311`), check identical_twice, 20 rows by hand, per-game sd and detectable size,
then commit REPLAY.json and both page_*.md. Then box keys (step 7), RESULT_W188_1.md, ASSET_REGISTRY row, prepush, push once,
PR, handoff.

Seen in the first run: the first price has no price for NHL goals, assists or points, or NBA blocks and steals (counted as
first_unpriced, not dropped).
