# Operator digest — 2026-12-04
The tool that hunts for programs that load whole log files into memory (the likely cause of the box running out of memory) was blind to a whole class of them. It now sees them: 309 found, 94 of which run repeatedly. Two real log readers now read line by line, and 31 harmless ones (tiny fixed files) are marked. Repeat offenders went from 94 to 61. The biggest left is the MLB portfolio file (about 10 MB), which only matters in season. Nothing was run on the box yet, so memory is not declared fixed. Still zero real money at risk.
# Operator Digest — 2026-12-04

- B-153 (auto): W139.4: botanical drill-down tree of the whole bot at the bottom of /visual (129 cells, 10 roots, 7 layers); merged #673, +5 MB RSS

## W139.3 — the box's memory dips: named and fixed, not yet proven (plain English)
Since last night's read, 9 of 20 hours still dipped under the memory floor. One cause is named: the daily calibration report (13:49 UTC) loaded every cell's whole log to take a row count and two timestamps. The rest show only as "python"; they line up with the NBA engine jobs that run every 10 minutes in game hours, and those jobs held two days of price quotes in memory at once. I made both read a line at a time, and made the memory sampler name those jobs (and the second-biggest process) from now on. On test data the output is identical before and after, and peak memory fell from about 1.2 GB to 0.13 GB and from 0.75 GB to 0.15 GB. It is deployed. Nothing has been read on the box since, so memory is NOT green, and the "line up with the NBA jobs" part is a match, not a measurement. No stagger of job times prepared (nothing to base it on yet), so nothing for you to decide. Pillar: plumbing. No real money touched.

**W139.1 — NBA tip times back, ESPN block respected.** Five NBA arms were silent because ESPN stopped answering the box. I restored game start times from a stored season schedule (no ESPN workaround) and found the real reason three props arms died: a shared data file was being read while another job rewrote it. Both are fixed and live; rows should resume with the 02:39Z run, which I have not yet seen. Still stale: NBA box scores (14 games behind). The 12-04 01:15Z NFL game lost its injury snapshot and in-play feed for good. One line for you in the queue: confirm the schedule source. Still zero real money at risk.
- W140.3 (auto): W140.3 answered GG-2022 (export dropped held-out games on 146 of 251 leaves), fix + --out flag, V2 brief; arms byte-identical, frozen map untouched.

**W140.1 (NFL data integrity), plain English.** The one manual tool that settles NFL paper bets now asks Kalshi what actually happened instead of a sports site that has blocked us. I checked it against our own game results on all 9,527 NFL markets we have logged: they agree on every one. The injury-report capture also stopped depending on the blocked site; it now uses a free public dataset. One thing needs you: the live in-game NFL pricer is running but cannot see which games are live, because that list only comes from the blocked site. It now says so ("blind") instead of looking idle. Pick a source in "Needs your decision". No real money was touched. Next real test: Sunday 12-06 kickoffs.

## W141.3 — NBA rest and back-to-back as a tree split
- Added rest (back-to-back) and 3-in-4 schedule density as logged NBA tree splits, from the schedule file already in the repo. They record on every NBA game row and cannot change any bet. Still zero real money at risk.
- Pre-registered before any result, with the calendar: no leaf is expected to earn a verdict this season.
- The headline depth count for NBA did not move (2 / 3 / 11 of 17). Reason: the seat file already calls rest and travel "applied" because the engine uses them as inputs, but by your own definition (a tested split in the tree) they are not applied yet.
- Your call: should rest, travel and refs drop to "interpreted" so the count matches your definition?
- Not yet checked on the live box: that the new leaves appear on real rows after deploy.

**W141.6 (box memory).** No real money at risk; nothing changed on the box from this work yet.
- Measured real file sizes on the box. The depth-capture state file is 30.7 MB and probably grows without limit (GG-2043 — needs your call on how fast it should clear).
- Fixed the biggest memory user I could tie to the low-memory hours: the daily fill report's 30.7 MB cache, about an eighth of the memory on a test.
- That fix is parked as a draft (PR #686), tests green, not merged. It needs your go; the first run after deploy migrates the old file once.
- Box memory is still NOT green. The "61 recurring readers" count did not drop (61 → 61): the one fixed wasn't on that list.
