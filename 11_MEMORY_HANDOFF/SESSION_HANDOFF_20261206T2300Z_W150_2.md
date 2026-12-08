# Handoff — W150.2 (evidenced gap closures from #737's batch-2 groups)

<!-- session-meta
task_id: W150.2
tier: STANDARD
timestamp: 2026-12-06T23:00:00Z
commit: 3d6ef7c
one_line_summary: W150.2: OPEN gaps 173 -> 165 at close (166 after W150.3 registered GG-2064). 8 closed with evidence from #737's 79; 64 stay OPEN; context stop reached with the rest of the walk listed below.
gg_touched: GG-913, GG-1011, GG-1451, GG-2005, GG-2003, GG-2004, GG-1393, GG-761, GG-674
adr_touched: none
vision_pillar: PLUMBING
gap_measure: OPEN gaps
gap_delta: 173 -> 165 (grep -cE "^\*\*Status:\*\* OPEN\b" GOVERNANCE_GAP_LOG.md, 2026-12-06)
pattern_sweep: none needed (no code changed; log-only)
surface_delta: 0
-->

## Count
Before 173, after 165 (live grep, same command both times). retire_resolved_gaps `--apply`, generate_gap_arm_index, gg_id_uniqueness_check all run; no duplicate ids.

## Closures by class
- **A, resolved by later work (7):** GG-913 (NBA travel: `factors_applied.py:30-41`, W110.2 #475), GG-1011 (NHL travel: `factors_w112.py` schedule_context, tests pass), GG-1451 (availability/lineups v3, usage redistribution, officials crew; tests pass), GG-2005 (W129.4 #593 PAM state tables; 12 tests pass), GG-2003 (EXP-047-C2, box: 31,333 rows, newest 22:41Z), GG-2004 (EXP-047-S, box: 31,178 rows), GG-1393 (box: NBA_EVENTS season 2027, 329 games, as_of 12-06 15:46Z).
- **B, duplicate (1):** GG-761 -> GG-674 (surviving; "See also GG-761 (merged here, W150.2)").
- **Stale / C:** none found.

## Stay OPEN, still real (checked at HEAD / box)
GG-151, 160, 162, 167 (deploy.yml:145 still `--untracked-files=no`), 353 (my own claim with TBD went through), 355, 356, 331 (env var only in closing_line_read.py), 970 (doc_registry still reports STALE docs), 402 (fees.py coefficient still inferred), 404 (scoring.py has no half_spread filter), 759 (comments still stale: t4_fill_status.py:360), 1180 (monitor.py:215 still linspace), 1480 (vps_deploy.sh DOCS_ONLY_ROOTS omits 12_EXPLORATORY), 1032 (local python 3.9.6, no tomllib), 1012 (no right-rail fetch in repo), 1394 (box KALSHI_HISTORY/markets holds only KXNFLGAME), 2044 (no refresh job in RUNTIME_REGISTRY), 914/1014 (PamStore only read by the props archetype forecaster, not the game engines).
- GG-766: `test_default_output_unchanged` PASSES on pandas 2.2.2 / numpy 1.26.4 (the pins), so the off-pin cause is confirmed; stays OPEN because the audit venv still needs to honor the pins.
- GG-1395: archive now has 15 days / 121 NBA events since 10-28 but every row is status "active", so the settlement half still holds; left OPEN.

## Not verified
- 51 of the 72 were read by title and body only, not re-checked at HEAD: GG-342, 1001, 760, 677, 850, 2034, 2029, 1522, 1720, 674, 1191, 409, 1282, 2016, 2019, 2026, 1000, 1063, 756, 137, 1260, 1280, 1283, 1281, 1284, 1331, 1332, 1333, 1420, 1064, 985, 588, 1292, 1300, 408, 416, 1341, 1252, 1390, 261, 1254, plus the groups below. GG-2034 shows a W140.4 detector extension in its body that I did not read to the end; it may be closable.
- GG-326: tried a hours-to-close count on the box archive; `close_time` is a far expiry (all rows land in 24-48h), so the metric does not reproduce the gap's bucket. Inconclusive, not closed.
- GG-1393: whether `study_b.py` was re-run on the 2027 data. GG-2003/2004: only that rows log, not any score.
- GG-1282 (PAM role for rookies) may be closed by the W129.4 backfill; not checked.

## Remainder by #737 group
- **G-TOOLING (35):** closed 1 (GG-761). Walked at HEAD: 151, 160, 162, 167, 353, 355, 356, 331, 970, 402, 759, 1180, 1480, 1032, 766. Not walked: 342, 1001, 760, 677, 850, 2034, 2029, 1522, 1720, 674, 1191, 409.
- **G-DEPTH (18):** closed 913, 1011, 1451, 2005, 2003, 2004. Walked: 914, 1014, 1012. Not walked: 1282, 2016, 2019, 2026, 1000, 1063, 756, 137; 2044 checked (stays).
- **G-DATA (26):** closed 1393. Walked: 1394, 1395, 404, 326. Not walked: the other ~20.

## Operator lines (class O, not touched)
- GG-1254: the 11 W89.2 survivors need a pre-registered forward window (price band, tier, side) before any new row is read. Recommend: register it when ride is next scheduled.
- GG-416: Gate 2 / G7 passed on one family by a float margin on a 0.005 grid. Recommend: re-derive on the tick grid before any later gate cites it.
- GG-408: EXP-027 NFL incumbent has no persisted artifact. Recommend: decide refit-and-persist vs retire the head-to-head.

## #737
Not closed. Comment lists the ids closed here with evidence. #686 untouched.
