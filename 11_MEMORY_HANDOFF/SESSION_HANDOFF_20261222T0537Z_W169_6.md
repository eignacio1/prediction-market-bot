<!-- session-meta
task_id: W169.6
tier: STANDARD
timestamp: 2026-12-22T05:37:38Z
commit: see PR
one_line_summary: W169.6: nine OPEN HIGH gaps worked: seven closed with per-gap evidence, two stay open (GG-2049, GG-2054); OPEN 192 to 185
gg_touched: GG-004, GG-312, GG-333, GG-1010, GG-2014, GG-2046, GG-2049, GG-2054, GG-2073
adr_touched: none (register rows added for ADR-0076, 0077, 0078; no ADR file edited)
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: OPEN gap count
gap_delta: 192 to 185 (anchored grep, GOVERNANCE_GAP_LOG.md)
pattern_sweep: parity checker's addendum false positive fixed for all addenda (one code path, scripts/check_register_parity.py)
surface_delta: 0 (no live component; two read-only box reads)
-->

# W169.6 handoff (PLUMBING)

MERGED: NO until the PR lands (window merges on green).

| Gap | Outcome | Evidence |
|---|---|---|
| GG-004 | Closed, superseded | ADR-0076, APR-0024; no book qualifies under them |
| GG-312 | Resolved | 3 register rows, checker fix and test; parity CLEAN |
| GG-333 | Resolved | no consumer of the VOID candle numbers |
| GG-1010 | Resolved | free goalie feed and point-in-time reader; forward only |
| GG-2014 | Closed, superseded by GG-2030 | 529 MB, 0 OOM kills; the evening floor is still breached |
| GG-2073 | Resolved | cause named, DEMO_BOOK_PRICING on; why demo size left is unknown |
| GG-2046 | Closed, superseded (DOCTRINE §7) | provider wired; switches OFF, box share unmeasured |
| GG-2049 | OPEN | disk 77%, +0.50 pct/day, 90% in 26 days (about 01-16) |
| GG-2054 | OPEN | root checkout 1,873 behind, its guard has no refusal; needs operator OK to move |

**For the window**
- Backlog ticket to add: run scripts/w142_2_nba_pam_probe.py on the box (needs a box_tasks.py key) before PM_FILTER_LEAVES / PM_PAM_SPLITS / PM_ARCHIVE_SPLITS go on. Its old entry required a real flag-on row; DOCTRINE §7 (12-21) closed it.
- GG-2030 is MEDIUM and now carries the evening memory floor (10 of 24 hours under 250 MB, lowest 123 MB). It was written about 12-02 and may need re-grading; not edited here (not this block's entry).
- The block's Muse NBA lineup provider is retired (source page gone, lineups-2026-12-15.jsonl).
- The retire script moved 13 entries to the archive, plus GG-2046 in a second pass; 6 of the 13 were this block's; the rest were already resolved in the live log.
