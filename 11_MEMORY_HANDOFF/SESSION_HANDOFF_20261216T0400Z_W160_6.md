# Session Handoff — 2026-12-16T04:00Z (W160.6)

<!-- session-meta
task_id: W160.6
tier: STANDARD
timestamp: 2026-12-16T04:00:00Z
commit: 1099d13
one_line_summary: W160.6: daily Muse refresh into snapshots/live/, frozen pins in snapshots/pinned/, row contract, freshness alarm; needs Earl's ARCHIVE_READ_TOKEN
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D1 (qualitative + availability inputs reaching the bot)
gap_delta: Muse files on the box's repo copy 12-08 -> 12-15 (seeded live/, 83 files, 12-16 03:35Z, archive head 4388e703); daily refresh built but not yet running (no token)
pattern_sweep: old snapshots/nhl path: grepped src/ scripts/ tests/ deploy/ .claude/ and docs; fixed ASSET_REGISTRY, test_w153_5 (it skipped silently on a missing dir, now asserts), README; box .env still old (shim in nhl_depth.muse_dir)
surface_delta: +1 workflow (muse_live_refresh.yml, registry entry, inert until the secret exists); +0 box services; +0 env keys
-->

**Built:** `snapshots/live/<sport>/` (twice-daily refresh by `muse_live_refresh.yml`, `muse_snapshot_vendor.py --live`) and `pinned/H-DEPTH-NHL-1/` (old `nhl/`, byte-identical, pin 8243720d). Row contract, `muse_freshness.py` in the scan, `live/` added to docs-only deploy roots, `.jsonl` un-ignored for the snapshot dir, `nhl_depth.muse_dir()` shim for the box's old `NHL_MUSE_DIR`. live/ seeded (83 files, archive head 4388e703).

## Strategic Decisions This Session
Logged in DECISION_LOG (W160.6): live/pinned split, path shim instead of a box edit, data-only deploy allowance.

**Earl must:** create a fine-grained token (repo `eignacio1/sports-intel-archive` only, Contents: Read) and save it as Actions secret `ARCHIVE_READ_TOKEN` in `eignacio1/prediction-market-bot`. Without it the workflow skips with one line; the alarm goes RED after 36 h.

**Muse side:** no `nfl/inactives` after 11-23 although NFL played 12-14/12-15.

**Not verified:** the workflow has never run on GitHub (bot push to main, token scope); box `.env` untouched (shim only); no family enabled for live reads; alarm's "Muse ran" = any snapshot job.

**Pending:** review and merge the branch PR; paper bets vs G6 gate not re-checked this close-out. Resume: `gh pr list --head session/20261216T032611Z-w160-6-muse-live-feed`.
