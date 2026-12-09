# Handoff W156.3 (2026-12-09) — NFL in-play cells: diagnosis, source, gap

vision_pillar: BREADTH (B1H) · gap_measure: GG-2037 · gap_delta: 0 closed, 1 updated (OPEN) · surface_delta: 0 · pattern_sweep: grep PM_NFL_INPLAY_* across src/ scripts/ tests/ deploy/ docs; no other ESPN-scoreboard NFL caller found in the in-play path.

**Cause.** ESPN `site.api.espn.com` scoreboard/summary 403 the box from 12-03/12-04 01:15Z (GG-2037); the runner logs BLIND. Read from repo docs, not the box.
**ARITH x4: no code change needed.** Permitted source already built: API-Sports live scoreboard (W142.6/W149.4), 73 tests pass. Default OFF.
**FLOW x4: gap registered (GG-2037 update).** Identity copy of ARITH; real FLOW needs possession/down/distance; no permitted free source has it; ESPN core host not used. Did not write identity rows on the API-Sports path (would fake freshness).
**Switch the window flips** (install-class, Earl's yes by task name, after a green memory evening): in the crontab line `PM_NFL_INPLAY_SOURCE=apisports PM_NFL_INPLAY_TIMER=<remaining|elapsed> PM_NFL_INPLAY_ARITH_SOURCE=apisports`; set timer after reading `apisports_capture.jsonl`.
**Readback.** After the first game: `data/raw/nfl_apisports/apisports_capture.jsonl` has rows; `data/shadow/nfl_inplay/*_T4NFL-ARITH.jsonl` has rows with `source=apisports`; budget.json calls <= 80/day; B1H counts 4 ARITH, FLOW stays 4 uncounted.
**TO RUN:** none.
**Not verified:** anything on the box; timer unit; API-Sports lag; RSS on the box; 01-10 season end means maybe ~4 game weeks of ARITH rows at best.
