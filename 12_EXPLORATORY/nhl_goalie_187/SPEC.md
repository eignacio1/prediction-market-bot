# W187.3 SPEC: news on time, then hockey re-priced once its goalie is known

## Expert sheet
- Discipline: data operations for a sportsbook (M9, M12), with point-in-time replay (M10). Terms: arrival time, freshness, coverage, idempotent pass, content fingerprint.
- Method: measure and replay with ARRIVAL time (when our repo had the file), per game. Rejected: Muse's read stamp or the publish time, which credit us with news we did not have.
- Evidence standard: an output row per game per change, peak memory measured (labelled Mac), OFF / not-run is byte-identical for the NBA.
- Reference class: our NBA late pass (W181) for the runner; the W181 finding that a daily file only counts if a run starts after it lands.
- Failure mode 1 here: a new file shape or name is refused or skipped silently (row contract, `-v2` names), and the board reads "not named" for weeks.
- Failure mode 2 here: yesterday's goalie, or an earlier file's, is read as tonight's.
- Failure mode 3 here: the new job starves the NBA pass on the shared lock, or loops / re-prices the same news every tick.
- Have: git history of the live files, the NHL store, saved draws code. Lack: a live file from the new goalie page. Proxy: the 12-29 file and Muse's order (same columns, new source).

## Declared version
One runner, `scripts/run_nhl_late_reprice.py`: games not started, a goalie pair that differs from the one in the saved draws, same seed, one game in memory, at most one pass per change.
Search (one, 12-30): treat GitHub schedules as best effort, poll off the hour, one concurrency group, commit only on change, alarm on stale data
(https://dev.to/krissv/monitoring-github-actions-scheduled-workflows-a-practical-guide-31h7, https://hackernoon.com/your-github-actions-cron-job-can-disappear-without-failing).

## Steps
1 on-time table · 2 poller ready, alarm, tests · 3 hockey pass · 4 the 2026-12-19 evening replayed twice · 5 worth of the right goalie (reported, not a gate) · 6 cron and keys, paused.
