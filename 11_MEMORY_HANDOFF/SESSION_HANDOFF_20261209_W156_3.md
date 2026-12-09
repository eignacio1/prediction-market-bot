# Handoff W156.3 (2026-12-09) — NFL in-play cells: diagnosis, source, gap

vision_pillar: BREADTH (B1H) · gap_measure: GG-2037 · gap_delta: 0 closed, 1 updated (OPEN) · surface_delta: 0 · pattern_sweep: grep PM_NFL_INPLAY_* across src/ scripts/ tests/ deploy/ docs; no other ESPN-scoreboard NFL caller found in the in-play path.

**Cause.** ESPN `site.api.espn.com` scoreboard/summary 403 the box from 12-03/12-04 01:15Z (GG-2037); the runner logs BLIND. Read from repo docs, not the box.
**ARITH x4: no code change needed.** Permitted source already built: API-Sports live scoreboard (W142.6/W149.4), 73 tests pass. Default OFF.
**FLOW x4: gap registered (GG-2037 update).** Identity copy of ARITH; real FLOW needs possession/down/distance; no permitted free source has it; ESPN core host not used. Did not write identity rows on the API-Sports path (would fake freshness).
**Switch the window flips** (install-class, Earl's yes by task name, after a green memory evening): in the crontab line `PM_NFL_INPLAY_SOURCE=apisports PM_NFL_INPLAY_TIMER=<remaining|elapsed> PM_NFL_INPLAY_ARITH_SOURCE=apisports`; set timer after reading `apisports_capture.jsonl`.
**Readback.** After the first game: `data/raw/nfl_apisports/apisports_capture.jsonl` has rows; `data/shadow/nfl_inplay/*_T4NFL-ARITH.jsonl` has rows with `source=apisports`; budget.json calls <= 80/day; B1H counts 4 ARITH, FLOW stays 4 uncounted.
**TO RUN:** none.
**Not verified:** anything on the box; timer unit; API-Sports lag; RSS on the box; 01-10 season end means maybe ~4 game weeks of ARITH rows at best.

## Follow-up (same session, second message)
**Up front: API-Sports cannot restore the 4 T4NFL-FLOW cells** (score, quarter, minute timer; no down, distance or possession).
**FLOW source search: none found** (DATA_SOURCES.toml + one web search). nflverse has the fields but only after the game; ESPN blocked (D1); Sportradar / SportsDataIO need keys (not $0). Registered per cell in GG-2037 (what each loses). Nothing wired.
**T5 timer:** not fetched (no key off the box, no live game on a Wednesday). Instead `tests/test_w156_3_t5_timer_exclusion.py` (34 cases) encodes the PREREG's exclusion. It found a real bug: `"7:75"` parsed as 495 s; fixed in `nfl_apisports._quarter_remaining` (seconds must be 0-59). Valid inputs unchanged; 107 tests pass across the three NFL in-play files.
**Switch the window flips:** unchanged (see above). **Readback for the unit:** first live game, read `data/raw/nfl_apisports/apisports_capture.jsonl` timer_raw per poll within a quarter; then set `PM_NFL_INPLAY_TIMER`.
**TO RUN:** none. **Not verified:** unit of the timer; no search beyond one web query, so a free source I did not find may exist.
