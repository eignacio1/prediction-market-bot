# Operator Digest — 2026-12-04

- B-153 (auto): W139.4: botanical drill-down tree of the whole bot at the bottom of /visual (129 cells, 10 roots, 7 layers); merged #673, +5 MB RSS

## W139.3 — the box's memory dips: named and fixed, not yet proven (plain English)
Since last night's read, 9 of 20 hours still dipped under the memory floor. One cause is named: the daily calibration report (13:49 UTC) loaded every cell's whole log to take a row count and two timestamps. The rest show only as "python"; they line up with the NBA engine jobs that run every 10 minutes in game hours, and those jobs held two days of price quotes in memory at once. I made both read a line at a time, and made the memory sampler name those jobs (and the second-biggest process) from now on. On test data the output is identical before and after, and peak memory fell from about 1.2 GB to 0.13 GB and from 0.75 GB to 0.15 GB. It is deployed. Nothing has been read on the box since, so memory is NOT green, and the "line up with the NBA jobs" part is a match, not a measurement. No stagger of job times prepared (nothing to base it on yet), so nothing for you to decide. Pillar: plumbing. No real money touched.
