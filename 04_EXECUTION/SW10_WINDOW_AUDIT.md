# SW-10 window audit (independent, read-only) — 2026-12-07 16:50 PT

Scope: SW-10, Waves 131-150, 11-26 to 12-07. Repo /home/claude/qwt at a1cf7f4; origin/main fetched (f937ab3, 12-08 00:45Z). I edited nothing in the repo.

## Verdict

SW-10 sent a lot of waves (20 in 11 days, 12 of them in the last 4 days) and kept every capital guardrail intact. Over the whole window it moved one pillar a little, BREADTH. PROOF did not move at all. DEPTH moved only where it was redefined or switched on. The power problem was visible by 12-02 and was named only in the last wave. In the meantime the window added more 15-game leaf tests that statistically cannot decide anything.

The tactical failures repeat:
- Audits returned 5-15 must-fixes on every wave.
- Blocks were stranded.
- Conflict markers reached main.
- Three `git stash` incidents happened even though a written rule bans it.
- Six of SW-10's own error rules were never written into WINDOW_RULES.

The handoff is the weakest part. Look 2 and the earned-leaf flip depend on scheduled tasks bound to this session. One of them was delivered at 12-07 04:30Z and produced nothing.

## 1. STRATEGY — Grade C-

**Pillar movement.** Box distance_read 11-29 05:49Z (`04_EXECUTION/BOX_TASKS/results/20261129T0549Z_distance_read.md`) compared with 12-06 20:51Z (`.../20261206T2055Z_distance_read.md`):

| Measure | 11-29 | 12-06 | Real? |
|---|---|---|---|
| B1 | 72/129 | 77/129 | yes; honest B1H 65 writing, and 4 T4NFL-ARITH stale |
| B2 | 20/26 | 22/26 | yes |
| B3 | 4/5 | 5/5 (T5) | yes |
| B4 | 5·0 | 6·1 | yes |
| D1 | — | unchanged | source dated **2026-10-13** (L26); NFL v3 adds matchup and weather only via the switch (W148.3 handoff) |
| D2 | 18 | 18 | source dated **2026-06-24** (L28) |
| D3 | 6 | 6 | source 11-29 |
| D4, D5a | — | unchanged | source 11-25 |
| D6 | 18 | 14 | redefined to count by profit (D6). Strict end = 1. W145.1 showed the loose count was winner's curse (DECISION_LOG:3868: raw fit +0.019, held-out -0.013) |
| E1-E3 | — | rebuilt on the real fill join | good measurement. E1 6.5% fill rate; E2 +$0.049/contract after fees, but the Look 1 interval [-0.089, +0.202] spans 0; PRIZE $163/day [-213, 539] spans 0 |
| P1 · P2 | 25/49 · 25 verdicts | 25/49 · 25 verdicts | **no change across the whole window** (L78-80 vs L39-42) |
| P3 | UNAVAILABLE | UNAVAILABLE | no change |

**Handoffs.** 85 handoffs from 11-30 to 12-06. 44 report gap_delta "none", "not measured", "fixture" or "what-if". 18 are PLUMBING. At least 11 are "built OFF". The window optimised for things shipped, not for measures moved.

**Drift.** Waves 139-140 drifted; the operator caught it (W81, `WINDOW_ERROR_LOG.md:425`). The gap burner ran as a standing parallel lane with no pillar.

**Operator asks met.** D1-D15 were all executed or scheduled. D8/D10 (regression-backed, banded profit) was built the next day (W145.1), which was good. But D8 itself was an operator catch (W88).

**Biggest strategic miss: statistical power.**
- On 12-02, W137.1 already said "the evidence rate binds" (`ACTIVE_QUEUE.md:102`). On 12-04, W141.5 dated the earned-arm calendar to 2027-02/05.
- After that, the window still added LEAF-MAP-V2-FWD (442 leaf-arm tests) and LEAF-KEY-FAV-FWD, which splits v1 leaves finer. Both judge at 15 games.
- The window's own brief (`12_EXPLORATORY/edge_location/power_ledger/STEPBACK_W150_1.md` §1) says a 15-game leaf can only detect a net of about ±0.19 per contract. Seeing +0.05 needs ~220 games. NFL v3 tercile leaves judge in 2031-2046.
- That brief arrived in the last wave. There is **no backlog ticket** for its three recommendations (start the stopped clocks, re-register NFL v3 with the measured sd, report power beside every 15-game test). I checked ROLLING_BACKLOG.json and none exists.

**Is the premise still sound? The strongest evidence against it:**
- Cross-leaf spread of true net is tau = 0.023 against a per-game sd of 0.30 (STEPBACK §1/§(a)). Leaves barely differ in truth. Per-leaf routing at this granularity is mostly fitting noise.
- 1 BH-rejected out of 83 scored LEAF-MAP-FWD tests (W145.4 handoff). That is roughly what BH q=0.10 lets through under a global null.
- The one earned leaf (RIDE +7.5c, 39 games, taker paper) has archive CLV of about 0 at mid and -0.5c at the ask (SW-10 handoff L33). Its return comes from settlement, not price drift. That is consistent with luck.
- W145.1's held-out check reversed sign.

Taken together, the per-leaf multi-arm architecture has not yet produced any edge it can tell apart from zero, and at current rates it cannot until 2027 or later. The architecture can stand, but the unit of testing has to change: coarser leaves, pooled or sequential tests, and fill-based execution tests, which are the only ones that decide this season. This is a decision for Earl and should be put to him plainly.

## 2. TACTICS — Grade C-

**Audit catch rate.** Every wave from 138 to 150 came back SEND WITH FIXES, REWORK or HOLD. None was clean. Must-fixes per wave:

| Wave | Must-fixes | Notes |
|---|---|---|
| 138 | 5 | |
| 139 | 6 | plus rework of 139.2 |
| 140 | 7 | |
| 141 | 9 | |
| 143 | 8 | |
| 144 | 10 | plus rework |
| 145 | 15 | |
| 146 | 8 | plus rework |
| 147 | 7 | HOLD |
| 148 | 7 | |
| 149 | 7 | |
| 150 | 8 | |

Sources: `ACTIVE_QUEUE_ARCHIVE.md:29757, 29955, 30129, 30276, 30730, 30903, 31082, 31277, 31501, 31870, 31896`; `DECISION_LOG.md:3885, 3891, 3904`.

Recurring defect classes:
- stale premise (147.1; 149.3's "scoring the wrong thing", W91)
- ownership and dependency collisions
- frozen-test boundary errors

The auditor is doing the drafting quality control the window should do before it drafts.

**Stranded blocks.** W91 (`WINDOW_ERROR_LOG.md:491`): 147.1, 147.4 and 147.5 sat as conflicting drafts for a day; OPEN gaps went 177 to 182. W150 itself landed: the only open PR is #686 (parked draft, 12-04), checked through the REST API.

**Git hygiene.**
- Conflict markers pushed four times: W76 twice, W83, and the W142.3 close-out, which reached **main** (`WINDOW_ERROR_LOG.md:460`).
- `git stash` used three times: W82 terminal, W86 (popped another session's stash), W90 terminal.

**Rules not written down** (the rule is that a new error changes WINDOW_RULES in the same commit, `WINDOW_RULES.md:7`):
- W82 (search before saying "no source") and W84 (check a SILENT reading against the job's schedule) are not in WINDOW_RULES. W82 is only in DOCTRINE:109.
- W91 (list every open PR at close) and W86/W90 (never stash) are also missing. W91's entry claims "WINDOW_RULES 26 (close check)", but grep finds no such text.

**WINDOW_RULES file.**
- Cap broken: "does not grow past 25" (L7), but there are 26. Rule 26 is a run-on paragraph with five sub-rules appended.
- Duplicate error IDs: W82 twice (L434, L439) and W90 twice (L473, L487).
- The pattern tally (L62) was last updated at W69. SW-10 never tagged its own entries.

**Frozen-test discipline: mostly sound.**
- Look 2's closure is golden-tested byte-identical (W150.3 handoff).
- D14 is a dated amendment; the PREREG was not edited.
- exec_fills_count_read is counts only, with no outcome column.
- Caveat: every distance_read tails `demo_fill_forward_report.log`, which prints daily s-p outcome lines for the forward population. It is a descriptive leak in the same window as H-EXEC-4. Those lines are byte-identical from 12-02 to 12-06 (results/20261206T2055Z_distance_read.md:140-144). Either the report is frozen by design or it is stuck. **Not verified.**

**Governance: good.**
- Kelly 0. No real capital.
- Installs only by name. The disk and budget gates refused data_offload, archive_dense and mlb_board on 12-04 (results/20261204T18{4932,5016,5100}Z_*_install.md), and the window did not route around them.
- D1 was honoured: no ESPN rerouting.
- $0 held.

**Memory: still RED after the root-cause cut.** mem_sample_read 12-08 00:45Z (origin/main f937ab3), post-148.2 deploy: 12-07 17Z-20Z minima 249/155/240/237 MB, under the 250 floor, from nba_engine.live_v2 plus the NHL staked runner. B-149 is not met, so the NFL T5 source, ARITH and split-key flips stay blocked. Eight memory blocks before W79 treated symptoms; the root cause was scheduled late.

**Disk: drifting toward its own ceiling.**
- Last disk_read was 12-04 23:05Z: 75%, +0.50 pct/day.
- A retention dry-run on 12-05 showed ~2.3 GB freeable (`20261205T074557Z_disk_retention_dryrun.md`). **It was never applied**, and there has been no disk read since.
- At that rate the box crosses the 80% ceiling around 12-14.

**Gap count.** 215 (CLAUDE.md, 12-04) to **166 live** (grep, this session). But GA-7..9's 40 closures were about 20 class B and 9 class D, i.e. re-routed or premise-gone, not fixed (`SESSION_HANDOFF_20261205T0841Z_GA7-9.md`). D15 later refused exactly that kind of "grouped" closing. The standard is inconsistent. Also, the gap-burner block still says to "start with GG-166, GG-170" (`ACTIVE_QUEUE.md`, burner text), and GG-166 is already closed.

**Backlog.**
- 94 tickets: 66 DONE, 9 NOW, 5 NEXT, 9 LATER, 5 PARKED.
- Header `as_of` 2026-12-01 is stale.
- B-119 and B-128 are NOW but gate-blocked.
- No ticket for test power (above).
- B-184 portfolio risk is LATER, which is fine.

**Doctrine and CLAUDE.md freshness.**
- doctrine_freshness: 14 ok, 0 RED.
- **OPERATOR_DIRECTIVES.md last reviewed 11-11 (26 days), with 0 SW-10 directives in it.** GG-2052 is open. CLAUDE.md and WINDOW_RULES 26 say to read it before every wave. It is outside the freshness check, so the check misses the file that matters most.
- **CLAUDE.md is RED.** `claude_md_now.py --strict` says gaps are 166 in the code and 177 in the file. (There is no `--check` flag; `--strict` is the equivalent.)
- The window-maintained lines say "Last wave closed: 146", but 149 is closed. The header "Last reviewed 2026-11-26" is stale.
- ACTIVE_QUEUE's "Verified against" facts table is still the 11-26 SW-9 table (GG-2013 highest, 185 OPEN).
- The sitrep distance table was last recomputed at the W137 close (`ACTIVE_QUEUE.md:102`). This repeats W69 for Waves 138-150, and breaks rule 12.

## 3. OPERATOR SERVICE — Grade D+

Strategic catches Earl had to make himself in SW-10:
- W74 (cohesion, a third raise)
- W75 (stale doctrine quoted to him as his own)
- W77 (the fourth catch in one day)
- W79 ("How many fucking blocks...")
- W81 (drift)
- W82 ("Be fucking real")
- W88 (profit not regression-backed: "how this wasn't the case after our first like 3 months")
- W89 (desk functions)
- W90 (35-minute wave)

That is at least 9 against the rule that the window exists so he does not make these catches (CLAUDE.md, capability boundary).

Claims made and then corrected:
- W84: an arm "has stopped", which held installs on two mornings.
- W91: two contradictory recommendations on D3 scope.
- W91: "forward tests scoring the wrong thing", which the 149 audit disproved.
- W78: Muse called "set", then it went dark for six days.

What went right: decisions were routed tightly, operator quotes were logged verbatim (DECISION_LOG:3822-3905), recommendations came with the alternatives, and Earl was asked only about real decisions.

## 4. OPEN RISKS the next window inherits

1. **Look 2 (12-08 10:00Z) and the flip.**
   - Both run from scheduled tasks bound to session_01MWhC2iFkpsCEmBbq7iannB: trig_01QKhuBd74u4fJ7H21nL9vtq at 11:00Z and trig_01SDF1zmC31Q1YJqFAnJU61S at 11:40Z.
   - Proof the binding is fragile: trig_017kgozN (stress read) was **delivered** at 12-07 04:30Z ("SUCCEEDED"), but no earned_leaf_stress_read request and no STRESS_W148_4.md exist on origin/main. The wake landed and nothing was done.
   - The Look 2 prompt was last edited 12-03. It does **not** include W150.3's size check (export over 52,000 bytes means the bridge cuts the middle; paged twin is page 1 only).
   - The paged and count scripts were not on the box as of deploy_truth 12-07 01:02Z (HEAD 8a47f8a). Whether an auto-deploy reaches them before 10:00Z is **not verified**.
2. **Look 3 (12-15).** look_3_cut.py has the same 52 KB cap and no paged twin. The projection is about 62 KB by 12-15. It needs fixing before ~12-13 or Look 3 gets cut (W150.3 handoff).
3. **Memory gate red** in the evening (above). Every depth flip stays held.
4. **Disk** about 80% around 12-14. The retention apply is unrun.
5. **Muse.**
   - Dark until 12-07 20:52 PT. Earl sends the 12-07 message (`MUSE_MONDAY_2026-12-07_DRAFT.md`, about 80 runs a week against a budget of about 100 estimated from one period).
   - The check task trig_01HvPwiF at 12-08 17:00Z is bound to the old session too.
   - The "7 open items" count was **not verified**.
6. **Open for Earl:** W147.3 CLV amendment (unanswered); GG-2054; B-134; the gated installs.
7. **Stale or open docs:** CLAUDE.md (RED); OPERATOR_DIRECTIVES (26 d); WINDOW_REGISTER (SW-10 still "current, 131 →", no closing row); the queue facts table; the backlog header; the error-log tally; GG-2064 consumers "not traced".
8. **Parked PR #686**, demo_fill_forward_report cache. It may explain the identical forward-report lines.

## 5. Grades

| Area | Grade | Reason |
|---|---|---|
| Strategy | C- | Breadth up; PROOF flat all window; power named in the last wave after adding more underpowered tests |
| Tactics / block quality | C- | 5-15 must-fixes every wave; stranded blocks; markers on main; stash x3 |
| Governance (capital, installs, $0, D1) | A- | No breach found; gates honoured |
| Frozen-test discipline | B | Golden tests, dated amendment; forward-report outcome leak, export-size risk late |
| Measurement and doctrine hygiene | D | CLAUDE.md RED, directives 26 d stale, distance table not recomputed 138-150, rule cap and IDs broken |
| Operator service | D+ | At least 9 operator catches; fast decision routing |
| Handoff / continuity | D | Minimal handoff, session-bound scheduled tasks already failed once, register not closed |

## TOP 5 for the next window, first

1. **Before 10:00Z 12-08:**
   - Re-create the Look 2, flip and Muse-check scheduled tasks in your own session and disable the old ones.
   - Run deploy_truth_read to confirm the box has exec_fills_count_read and the paged twin.
   - Run exec_fills_count_read after 04Z. Score Look 2 only from an export under 52 KB, or from complete pages.
2. Run the 148.4 stress read the dead wake skipped, before the 11:40Z flip, so the leaf goes live knowing what +7.5c rests on.
3. Take the power step-back to Earl right after Look 2 as one decision:
   - coarser leaves or pooled/sequential tests versus "one earned leaf a year";
   - put it in the backlog as NOW, with the three STEPBACK recommendations as tickets;
   - **freeze new 15-game leaf tests until he answers**.
4. Bring docs back into line:
   - `claude_md_now.py --write` plus the window-maintained lines;
   - recompute the queue distance table from 20261206T2055Z;
   - update OPERATOR_DIRECTIVES (GG-2052) and add it to doctrine_freshness;
   - write W82, W84, W86/90 and W91 into WINDOW_RULES within 25 by merging;
   - give the duplicate error IDs new numbers;
   - close SW-10 in WINDOW_REGISTER.
5. Box: run a disk_read and file the retention apply (plumbing); fix the evening memory peak caused by nba_engine.live_v2 plus the NHL staked runner overlap, which blocks every flip.

## Habits: keep 5 / stop 5

**Keep**
1. Operator decisions logged verbatim with the exact ask (D1-D15).
2. Gates refuse and nobody routes around them; installs only by name.
3. An independent audit on every wave, with fixes applied before sending.
4. Distance measures come only from box reads, with their source and date.
5. Dated amendments; never editing a frozen PREREG.

**Stop**
1. Shipping "built OFF" as progress. Score a wave by measures moved, not PRs merged (44 of 85 handoffs moved nothing measurable).
2. Adding tests without power arithmetic. No PREREG without an earliest-decision date at the measured sd.
3. Logging an error without writing its rule into WINDOW_RULES the same commit.
4. Relying on scheduled tasks bound to a session that is about to end, or on wakes whose result nobody checks.
5. Closing gaps by reclassifying them while refusing it elsewhere. Use one standard: evidence per gap.

## Not verified

- Whether the auto-deploy reaches the box before Look 2.
- Why the forward-report lines are identical from 12-02 to 12-06.
- Muse's open-item count.
- Must-fix counts for Wave 142 (the audit said "all acted on" with no number).
- Exact per-wave pillar counts for 131-137.
- Kelly values: only through claude_md_now (no RED on that line), not by reading execution_bands.py.
- The remaining scheduled tasks past page 1 of list_triggers.
