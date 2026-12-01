# EXP-NFLD1-001 — sanity checks (not the verdict; the judged test is forward, PREREG.md §3)

Source: `validate_shift.py`, `slate_memory.py`, 2026-12-01.
- History, regression of (final total − closing total) on realised exposure, 2013-2025 REG, n=3,407: wind −2.08 (se 0.88), cold +0.03 (se 0.37),
  precipitation −2.16 (se 0.97) points per unit.
- Simulated, 20,000 draws, same seed: +10 mph over the knee −2.40; −10 F under the knee −0.60; precipitation flag −1.05. Per unit of forecast-scaled
  exposure that is wind about −3.2 (about 1.3 se from history), cold about −0.7 (about 2 se from history, too strong), precipitation about −2.8 (inside 1 se).
- Neutral game: total 45.2, margin SD 13.3, tie rate 0.35%, home points 22.6.
- Full 16-game slate, 20,000 draws, neutral plus conditioned: **78 MB peak RSS, 125 s** wall time (`/usr/bin/time -l`, local Mac).
