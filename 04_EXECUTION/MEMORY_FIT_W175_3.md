# W175.3 memory fit

## Expert sheet

- Discipline: capacity planning on a small fixed server (site reliability). Terms: peak RSS, MemAvailable floor, headroom, co-residency, serialize (flock), deadline / band.
- Method: read less first, then one-at-a-time through the existing `big_lock`, then move the minute. Rejected: cgroup / `timeout` caps (they kill a job halfway) and a bigger limit.
- Evidence: identical output on a fixture before and after; peak on the box beats a Mac figure; every Mac figure is marked "Mac".
- Reference class: W172.7 (same box, same method): Mac savings of 20-60 MB per job; the bar was still not met.
- Failure modes here: (1) a Mac peak trusted on the box; (2) a job moved past the games it exists for; (3) a lock waiter times out and runs anyway, so two big jobs still meet.
- Data: per-minute sampler minima with the top two processes. Lack: each job's own box peak and the third-largest process. Proxy: largest RSS seen at a low.

## Plan

1. List every hour under 280 MB since 12-15 with its two processes; count the pairs.
2. Fix `run_evidence_weekly.py`, `demo_fill_forward_report.py`, `run_pregame_shadow.py`; diagnose the other three.
3. Replay the sampler record with the new sizes (an estimate: only two processes per low are known).
4. `scripts/job_memory_fit.py`: peak and hours in, fits / does not fit out, 200 MB spare, last 7 days.
