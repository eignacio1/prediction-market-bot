# Session Handoff — 2026-12-23T03:40Z (W172.8)

<!-- session-meta
task_id: W172.8
tier: STANDARD
timestamp: 2026-12-23T03:40:00Z
commit: 91f9769
one_line_summary: W172.8 hygiene: 8 missing test rows added, 10 stale files re-reviewed, ranked list for the window
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING
gap_delta: none
pattern_sweep: dead file refs in live docs (guard added); 'or True' asserts in tests/*.py (4 listed, guard added); "closes the FADE arm" (live text fixed, ADR/addenda listed)
surface_delta: 0
-->

## RESULT
Full list: `04_EXECUTION/HYGIENE_W172_8.md`.
- Pre-registration files without a registry row: 8 to 0 of 126 (`hypothesis_registry_check.py`).
- Doctrine stack: 10 RED to 1 (ADR-0077; ADRs not edited) (`doctrine_freshness.py`).
- Fixed: 24 broken handoff links, a few other paths, `LOOK_DAY.md` (13 looks shown as due were already read), stale comments.
- Fixed a test leak: 20 tests failed only in a combined run (also on origin/main). `tests/conftest.py` now restores `BOT_*` after every test.
- Handed over: 10 top-tier items plus a lower tier.

Three that matter most:
1. Most engine / PAM / depth work never reaches a bet.
2. ADR-0078 and four frozen addenda say a lost look closes the FADE arm; DOCTRINE says no arm closes.
3. EXP-NHLINPLAY-002 had collected since 12-05 without anyone tracking it. It is tracked now.

## METHODS
Scripted checks first, then reading; four read-only helpers. I re-ran the main helper claims; rows marked (helper) I did not.

## TO RUN
No box keys.

## OPEN FOR THE WINDOW
Superseding ADR and addendum for the FADE-arm wording; ADR-0068 is still PROPOSED; ADR-0077 review date; the rest is ranked in the file.

## NOT VERIFIED
No box read. Full test suite not run here (numpy / pyarrow mismatch). `gap_sweep_triage.py` not run. No full prose-count sweep. The block's 20 / 101 dead-module counts did not reproduce. One Hypothesis too-slow failure appeared once in a run on origin/main and in no run on this branch.
