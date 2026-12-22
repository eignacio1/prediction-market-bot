# Wave pre-flight (WINDOW_RULES 1, 3, 4)

**Last reviewed:** 2026-12-21 (SW-11 rules cleanup). The 2026-12-15 version is archived verbatim in `00_ADMIN/RULES_ARCHIVE_2026-12-21/`.
This lists only what a script cannot check. `python3 scripts/wave_preflight_check.py --text <draft>` covers the rest: names exist, wave
structure, delivery line, PLUMBING count. It must print CLEAN before the wave is sent.

- [ ] **End state:** each block moves one part of it (one engine per sport pricing the whole board; factors point-in-time; trees routing on
      engine prices; execution measured). The finished system will still contain the block as built.
- [ ] **Prior wave read in full:** each handoff's findings, decisions and TO RUN lines, not its one-line summary. Rulings Earl gave a
      terminal directly are in DECISION_LOG.
- [ ] **Facts traced:** every file, function, switch, box key, test, ruling and number in a block comes from a fresh read (origin/main SHA,
      GitHub API, box result stem).
- [ ] **Sized:** about 3 hours per block. Every data pull is costed; over 60 minutes means a box key.
- [ ] **Frozen tests:** `HYPOTHESIS_DOCTRINE.md` grep for every measure and family the wave touches; no frozen population is used.
