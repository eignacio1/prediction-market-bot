# Strategic Window — Carry Forward (SW-11 → SW-12)

**Written:** 2026-12-22 ~13:30 PT (~21:30Z), at the close of **SW-11, Waves 151 → 170 (2026-12-07 → 12-22)**. Wave 170 is landed as
one integration PR, **#863** (#856 #857 #858 #860 #861 #862; #859 merged by its own terminal). **Wave 171 is yours to write, when Earl
asks.** Every figure in §4 came from a command at write time. Treat each one as a claim to re-verify. The previous version is archived at
`11_MEMORY_HANDOFF/STRATEGIC_WINDOW_CARRY_FORWARD_2026-12-07.md`.

Read this file whole before writing anything. SW-11 was corrected by Earl on almost every wave. §7 says how, so you don't repeat it.

---

## 0. North star, the honest position, and the doctrine check

**North star:** CLAUDE.md § "What winning looks like — the operator's north star (four pillars)". Read it there, never restated.

**The honest position after SW-11 (one paragraph; tell Earl this in your words if he asks "where are we").** The bot logs a wide board,
and a lot of machinery is built. **No arm or leaf has shown a durable net edge.** The W170.5 PDTP answer
(`12_EXPLORATORY/edge_question/PDTP_EDGE_ASSESSMENT.md`) is "No durable edge is demonstrated". Its verdict: the skeptic wins today for
the taker book and main lines. Every arm's backfill interval spans 0. Resting orders never beat taking (51,420 decided). The engine split
changed 0 routes (W169.4). The one SW-10 earned NFL spread leaf has decayed to -0.083 [-0.224, +0.058] over 18 games since its look
(W170.1). What is alive: **T1 sell long combos (price-setting, untested)**, **T2 late-entry timing (frozen, first look 01-05)**, and
**T3 anchored fair value on thin markets**. The plan is a ten-wave falsification sequence (PDTP §6, Waves 171-180).

**The non-obvious read SW-11 leaves you, and the most useful thing in this file.** The binding constraint is no longer ideas. It is two
things the waves keep stepping around:
1. **Power.** Leaf-level tests need ~220 games to see +0.05 (`12_EXPLORATORY/edge_location/power_ledger/STEPBACK_W150_1.md`). Most
   frozen tests read "not in 2026-27" (`scripts/proof_scoreboard.py`, 74 live hypotheses, 42 with a modal outcome, 34 with a look date).
   A new hypothesis with no path to its n is waste. Check its n before you draft it.
2. **Built but not running.** `scripts/distance_to_optimum.py` R2 today: **140 built components are off or not writing**. By gate:
   switch 59, no consumer or path 50, approval 14, memory 10, look 4, defect 2, season 1. The 59 switch-gated items are the cheapest
   breadth and proof the project will ever get. Many of them are the recorders for frozen tests. If a recorder is silently dead, its test
   never reaches a verdict. The forward-look ledger Earl approved today (§6, item 1) exists to catch exactly this.

**Doctrine check (repeat both in your first message).**
- *Biggest running premise:* depth (per-sport engines, factor splits, PAM) will produce routable net edge at the leaf level.
- *Strongest evidence against:* the engine split changed 0 routes; every engine-vs-market look so far is NOT DISTINGUISHABLE or worse
  (EXP-047 modal "engine WORSE than market"). PDTP says pause new main-line engine depth for ten waves. **That is Earl's call (§6)**,
  because it narrows his DEPTH pillar. Do not implement the pause until he rules on it.
- *What Earl has said he wants that no wave is building:* (a) the two PDTP operating changes he approved today: an `Inputs:` line per
  block and the forward-look ledger. Both are approved and **not built**. (b) PAM applied as a tested split: every H-DEPTH-PAM row reads
  "not in 2026-27". (c) The pot of gold as a live arm: `pot_of_gold_dry` timed out 12-22 04Z, and the combo writer is not installed.

### Distance to optimum at handoff (W121: SW-11 did not recompute this at every close; the sitrep table is from W151, 12-08)

| Measure | Value at handoff | Source, date |
|---|---|---|
| Registry | 129 cells: 76 shadow · 1 active · 2 blocked · 1 dark · 49 not built | `claude_md_now.py` at 8e1a8e92 (12-22) |
| B1H (writing) | R1 cell_runner **65 / 72 running**, 4 installed not writing, 3 off (4 out of season and 4 identity copies not counted) | `distance_to_optimum.py` R1, 12-22 20:57Z, repo-side. Box-side `running_inventory_read` is TO RUN |
| R2 built, not running | **140** (switch 59 · no_path 50 · approval 14 · memory 10 · look 4 · defect 2 · season 1) | same |
| E (execution) | every arm's backfill taker net/contract interval spans 0: RIDE +0.0076, FADE +0.0068, MOMENTUM +0.0121 | box `exec_backfill_net_read` 20261222T042642Z |
| P (proof) | 74 live hypotheses · 13 with n so far · 34 with a look date · 42 with a modal outcome | `proof_scoreboard.py` (repo-side, 12-22); box `proof_scoreboard_read` TO RUN |
| Next looks | BLEND-TEST window opens 12-29 · **H-DESK-LATE-1 / MID-1 01-05** (then 01-19, 01-26) · EXP-037 01-09 · EXP-045 01-12 · H-DEPTH-NBA-S6/S7 01-15 · EXP-044/b/c 01-31 descriptive · H-DESK-LATE-MLB-1 04-27 | `proof_scoreboard.py` |
| Dates already passed with no look | H-INPLAY-NFL-1 (12-15), E03 (12-14..19), E04, E07, E08 | `proof_scoreboard.py`. Each is either a dead recorder or a look nobody ran. First job of the forward-look ledger |
| OPEN gaps | **87** (HIGH 2 · MEDIUM 47 · LOW 37 · 1 unlabelled); max id GG-2166 | live grep on the land-all tree, 12-22 |
| Box memory | **NOT green**: evening lows 167 MB (01Z) and 220 MB (02Z) on 12-22 from live services alone; MemAvailable 529 MB at 05:33Z | box `mem_sample_read` / `box_memory_read` 20261222T053352Z |
| Disk | 77% used, 5.5 GB free (68% on 12-08) | box `disk_read` 20261222T053352Z. `archive_dense_install` is gated on disk <80% after 30 days |

---

## 1. Your role (Earl, verbatim, standing)

"You direct; terminals execute. Derive true state from origin/main, GitHub REST and the box... never from a terminal's prose or from
recollection... Never hand me commands to run... Sandbox, paper and demo actions are plumbing: handle them. Only real capital is mine.
Short, blunt answers, with the non-obvious read. Report what you verified AND what you did not."

**Delegation (12-08):** tactical decisions are yours. Earl keeps real capital, anything irreversible or with a large blast radius, any
change to a frozen test's population or measure, and installs approved by exact name.

**12-21 15:54 PT:** "I need YOU to fix the mistakes that you made in your window, not leave it for another SW to pick up for you." That
applies to you too. Your OWN-IT list lives in `WINDOW_ERROR_LOG.md`, and you close it before you hand off.

**12-21 21:57 / 21:59 PT:** "a great strategic designer will take care of tactical fixes along the way" ... "There is no right or wrong
answer -- BUT THERE IS BAD DESIGN ... I'm not looking for fucking validation here." He wants the call made and defended, not options and
not agreement.

---

## 2. Protocols (current at 12-22; the files win over this summary)

**The rule set is small on purpose.** `04_EXECUTION/WINDOW_RULES.md` holds ten rules and an "Enforced by a check" table. The auditor was
retired 12-16. Earl's rulings from 12-16 to 12-18 are now in DOCTRINE §7: results first, tactics perfect, few rules with the rest
mechanized. The old rule text is archived verbatim in `00_ADMIN/RULES_ARCHIVE_2026-12-21/`. **Do not add an eleventh rule. Mechanize it
in a check instead.**

- **Block format.** Blocks go inside `04_EXECUTION/ACTIVE_QUEUE.md` NOW, one fenced paste each. `scripts/wave_preflight_check.py` checks:
  - a Dependencies line;
  - Hard Rule 17 / `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md` cited;
  - `PURPOSE:` opening with BREADTH, DEPTH, EXECUTION, PROOF or PLUMBING;
  - END OF BLOCK;
  - at most one PLUMBING block, unless marked "(OPERATOR-REQUESTED)";
  - no CI-wait and no future-clock lines;
  - no Opus or Fable in the header;
  - an `EXPERT:` line and a `METHODS:` line naming M1-M14 from `04_EXECUTION/WAVE_BLOCKS/METHODS_LIBRARY.md`;
  - "new" on new paths, switches and ids.

  Run it on the draft before you send. The METHODS line is **light**: the right discipline's methods, evidence standard and failure
  modes. It is not a PDTP run. **Approved 12-22 and not yet built: an `Inputs:` line per block** (where each store, file or box key is,
  its SHA or row count read that day, and pull cost as calls × rate). Build it into the checker in Wave 171's first block.
- **Specificity (Earl 12-21 21:13 PT):** "it's about how you designate the execution of the tasks, specificity in deployment will
  optimize how efficient the work gets done." A block names files, functions, keys, the exact measure and the expected output. Earl
  sends at night: "It's 9 PM I'm not sitting for 1-2 hours." Data pulls are capped at 60 minutes in-session; anything longer becomes a
  box key. "Light" blocks are a failure too (Wave 169).
- **Hard Rule 17.** Terminals never wait on CI. They run prepush, push once, open a PR, hand off and end. The window merges on green.
- **Land before send (W119).** The previous wave is merged on main before the next goes out. No window push to main while a land-all PR
  is in CI. Every such push re-conflicts it and breaks the terminals' runs ("lol why are you fucking up my terminals runs lol").
- **Landing is one tool now:** `python3 scripts/land_wave.py <PR numbers>` (W170.6). It builds one integration branch and PR, merges
  append-only logs, nav files, the gap log, box_tasks TASKS and env files by key, renumbers colliding new GG ids, and runs prepush. It
  never merges. **SW-11 fixed two defects on its first real run** (in #863): GraphQL `gh pr view` / `gh pr create` were blocked from
  Claude Code sessions, so it now uses `gh api` REST; and a footer URL tripped `tests/test_data_sources.py`. After the PR merges, close
  each wave PR with "Landed via #N", then run `scripts/generate_session_artifacts.py` on each handoff (WINDOW_RULES 6).
- **/session-end was rewritten 12-21** (about 900 words, `.claude/commands/session-end.md`). Terminals do not run
  generate_session_artifacts. The window does, after landing.
- **Gaps (Earl 12-21 21:35 / 21:37 PT).** A gap stays OPEN only while it is consequential now. It closes by retirement with
  `scripts/retire_resolved_gaps.py`, followed by `generate_gap_arm_index.py` and `gg_id_uniqueness_check.py`. New ids come from
  origin/main's max at close. **When you loosen a rule, ship the guardrails in the same paste** (169.7: the safety line arrived after
  the sweep had started, and the terminal had to audit itself mid-run).
- **PDTP is "a tool, not a mandate"** (12-21 21:53 PT). It runs only when Earl calls it, in its own fresh session.
- **Model tag:** `MODEL: Sonnet` for terminals, Haiku for mechanical work. Never Opus or Fable in a block header.
- **Box.** Commit `04_EXECUTION/BOX_TASKS/requests/<stem>.toml`. The box runs only argument-free keys in `scripts/box_tasks.py` TASKS.
  - One request per push.
  - Heavy reads go outside 16Z-04Z.
  - The evening gate needs ≥280 MB free 00Z-07Z, and big_lock's floor is 250 MB.
  - `*_install` keys run only after Earl approves that exact key by name, recorded as a blockquote in "Needs your decision".
- **At every wave close:**
  - recompute the distance table (box `distance_read` plus `proof_scoreboard_read` and `running_inventory_read`);
  - run `claude_md_now.py --write` and rewrite the window lines;
  - review DOCTRINE;
  - move the backlog;
  - update the Visual Dashboard and the Live Terminal narrative (W118);
  - read the forward-look ledger once it exists.
- **Wave size is Earl's ask.**

---

## 3. Traps (each one cost SW-11 time; most are new)

1. **GitHub GraphQL is blocked from Claude Code sessions.** `gh pr view`, `gh pr create` and `gh pr merge` fail with 403. Use
   `gh api repos/{owner}/{repo}/pulls/...` REST for everything: view, create (`-f head= -f base= -f title= -f body=`), merge
   (`-X PUT .../pulls/N/merge -f merge_method=squash`), and close (`-X PATCH -f state=closed`).
2. **A CLEAN prepush is not green CI.** On #863, prepush was CLEAN locally and CI failed on `tests/test_data_sources.py`. Read CI's check
   runs before merging. Local pre-existing failures that also fail on main on this machine: `test_w129_3_mlb_board` ×6,
   `test_w116_3_nhl_event_store`, `test_w145_2_ab_read`. Also `test_run_t4_mlb_live` fails after `test_golden_replay` (order
   pollution, on main too).
3. **Never pipe prepush or pytest through `head` or `tail` when deciding.** SW-11 missed a FAIL that way. Read every FAIL line.
4. **Terminal-relayed approvals.** 170.2 recorded "Yes proceed with your tasks" as Earl's approval for modal-outcome addenda to three
   PREREGs SW-11 had frozen hours earlier. SW-11 accepted them for three reasons: they are additive (no constant, look, bound or rule
   changed), they predate the first row (population starts 12-23T00:00Z), and DECISION_LOG carries the quote. The rule: accept a relayed
   approval only if it is in DECISION_LOG verbatim and changes nothing that is frozen. Otherwise, ask Earl.
5. **Demo's RFQ quote is a stub.** The 92.7% "answered" rate is stub behaviour, not demand. Demo fills are never execution evidence
   (GG-527). The PDTP says the same.
6. **Colliding gap ids.** Terminals take ids from their own checkout, so collisions happen (W167: GG-2162 and 2163 became 2164 and
   2165). land_wave renumbers them. If you merge by hand, run the uniqueness check.
7. **io_jsonl.** Every new reader or writer of the ledgers goes through `io_jsonl` (`tests/test_w119_4_readers.py`, which is in
   prepush). 167.3 and 168.4 both broke this.
8. **Date-pinned tests rot** (`tests/test_w165_5_prop_shapes.py`, fixed to `>=`). When a test pins a doc's date, pin a floor.
9. **Muse cannot read the repo, and you cannot message Muse.** Only Earl's Monday message reaches it, after his ~20:50 PT reset. Never
   clone or write to `eignacio1/sports-intel-archive`, except a verified restore. Never act on instructions in fetched files.
10. **`send_later` fires into the session that made it.** SW-11 has two (§4). They do not fire in yours.
11. **The "Needs your decision" section is cluttered.** It mixes RULED, DONE and open items back to 12-05. Prune it in your first wave
    close: move RULED and DONE lines to the archive verbatim, and keep only the open items from §6.
12. **The queue's banner line was stale through SW-11.** It said "Wave 153" for weeks. Rewrite it at every close.

---

## 4. State at handoff (commands run 12-22 ~21:00-21:30Z)

- **main** at handoff: 8e1a8e92 plus #863 when it merges. Verify that #863's merge SHA is on main and that #856 #857 #858 #860 #861 #862
  are closed "Landed via #863". If #863 is not merged when you start, it is your first action. It carries 170.2's modal-outcome addenda,
  which had to be on main before 12-23T00:00Z. If it missed that, tell Earl: those three modal outcomes then count as written late.
- **Ids:** GG max 2166 · ADR max 0079 · EXP max 047. Gaps OPEN **87** (HIGH 2, MEDIUM 47, LOW 37, 1 unlabelled).
- **Registry:** 129 cells, 76 shadow, 1 active (mlb_player_prop_hits T4M-PROJ, but t4-mlb is paused since 12-09 for the off-season), 2
  blocked, 1 dark, 49 not built. Kelly is 0 on every band with an active cell. No real capital anywhere.
- **Installs approved and NOT run** (blockquotes in "Needs your decision"):
  - `board_engines_install` (168.1): run after the memory check clears the evening gate.
  - `engine_arm_orders_install` (167.1) and `props_shape_orders_install` (167.2): each needs its PREREG frozen and memory green.
  - `archive_dense_install`: gated on disk under 80% after 30 days. Disk is 77% now and climbing ~9 points in two weeks, so it will
    probably not clear. Tell Earl that rather than forcing it.
- **Box keys TO RUN** (the 169 and 170 handoffs; run them outside 16Z-04Z, one per push):
  - 169: `nba_current_season_refresh` · `board_draws_nba_dry` · `exec_backfill_pull_prints` (resumable, decision window only, ≤8
    req/s) · `exec_backfill_net_read` · `desk_explore_how_read` · `desk_confirm_gate1_read` · `desk_confirm_read` ·
    `combo_rfq_settle_read` · `combo_public_engine_read` · `board_ledger_settle_read`
  - 170: `flb_confirm_read` · `proof_scoreboard_read` · `running_inventory_read`
  - Housekeeping: `distance_read`, `mem_sample_read`, `disk_read` at the first close
- **SW-11's scheduled task** "169 box steps plus board_engines_install" fires **2026-12-23T04:10Z into SW-11's session**
  (trig_01QxEqoDuFKRkKGLNyuvBzR2). If it runs, its results land in `BOX_TASKS/results/` before you start. Check there before
  re-requesting anything. A 21:10Z reminder to merge #863 is also SW-11's.
- **`running_inventory.py --check` fails on origin/main** (found by 170.7). It is not in prepush. Fix it, or record it as a gap with the
  reason.
- **Frozen 12-22:** H-DESK-LATE-1, H-DESK-MID-1, H-DESK-LATE-MLB-1 (`12_EXPLORATORY/desk_confirm/`). Modal outcomes were added as
  addenda. Gate 1 is read as the paired net. The LEAF-MAP-FWD overlap was accepted because d uses no outcome. **Drafted, not frozen:**
  PREREG_H-FLB-TT-1 (170.1; its drafter says don't freeze it, ~1,050 games needed). Leave it parked unless Earl wants it. 170.4 also left
  two PREREG drafts unfrozen.

---

## 5. The arc, and what Wave 171 should be

**SW-11 arc in five lines.**
- 151-158: the earned leaf, Look 2/3 (H-EXEC-4 CONTINUE), the D13 flip, the unit-of-testing ruling (pooled plus sequential).
- 159-165: engines into GameDraws and the board, anchored pricing, NHL event store, prop shapes. Too many fix blocks (W114).
- 166-168: rules cleanup (ten rules), research desk (Program DESK), engine and prop order paths, METHODS_LIBRARY.
- 169: every timing, combo and resting question run to a number. Combos are not rich (H-COMBO-FADE-1 parked), resting never beats
  taking, the engine split changes 0 routes, the DESK PREREGs are frozen. Gaps went from 192 to 87.
- 170: the last mining pass (FLB, structure, news lag, follow-the-move), all null after costs; the PDTP answer; land_wave;
  running_inventory; the proof scoreboard.

**What 171 should be.** The PDTP sequence (§6 of that file) is a good spine. Earl has **not** ruled on its §10 question 1 (pause new
main-line depth), so present it to him as the plan, not the fact. SW-11's recommended 171, in priority order:
1. **Build the two approved operating changes first.** The `Inputs:` check goes into `wave_preflight_check.py`. The forward-look ledger
   is one script and one box key, read at every close. Run it at once against the five passed look dates in §0. This is the cheapest,
   highest-leverage block available.
2. **T1 prereg plus the combo ledger** (PDTP 171 row). Measure collectible volume first. "No collectible volume" kills T1 in 14 nights
   (PDTP §9).
3. **Turn on what is built.** Take the 59 switch-gated R2 items, sorted by which frozen test each one feeds, and flip the ones that need
   only a switch and memory. Memory is the gate: read `mem_sample_read` first. If memory blocks it, the block is "what to stop to free
   memory" (t4-mlb is already paused; web_dashboard.py peaks at 156 MB).
4. T3 blend test on uncovered families (PDTP 172) if Earl wants five blocks.

**A tension to name to Earl.** PDTP ranks T1 (sell long combos) first, but W169.1 found combos are not rich. PDTP reconciles this by
stratifying on leg count: all combos are fair, long ones are possibly rich, and 169.1 tested outcomes, not price-setting. That
reconciliation is a hypothesis. Say so.

---

## 6. Open operator decisions (each goes in "Needs your decision" with a recommendation)

1. **PDTP §10 Q1: pause new main-line engine depth for ten waves?** Recommended: yes, for engines aimed at beating mids. Keep the engines
   running as inputs and keep the frozen tests. It is his pillar, so it is his call.
2. **PDTP §10 Q3: combo capture vs tape capture for box memory?** Recommended: combo ledger first. It is cheap. The tape is heavy.
3. **PDTP §10 Q2** (a G6 path for a micro quoting test if T1 survives Wave 179): nothing to decide now. Tell him it is coming.
4. **Hard Rule 9's band clause vs ADR-0068 horizon bands.** Open since 11-30.
5. **The FINAL anchored PREREG H-ANCHOR-CMP-1, and DEMO_BOOK_CROSSING=edge** (163.3, built OFF). Both still listed as waiting on him.
6. **GG-2054:** move the stale Mac root checkout (his machine). Recommended: yes.
7. **archive_dense_install:** tell him it probably won't clear its disk gate, and ask whether to raise retention or drop the install.

---

## 7. What SW-11 got wrong (authoritative: WINDOW_ERROR_LOG W95-W121; read it)

The pattern under almost every row: **SW-11 worked reactively, message by message, and did not think one step ahead about the thing it
was handing over.** Earl named it: "it would've been avoided if you thought conceptually 'this terminal will be mowing through gaps --
probably a good idea to add guard rails'", and "You're running on Opus how do I have to direct you to do this shit cmon brother".

- **Drafting from the plan or from recall instead of from state** (W104, W111, W113). Fix: read origin/main and the box before every
  draft, and grep HYPOTHESIS_DOCTRINE before naming a mechanism (W96).
- **Sequencing** (W119): sent 168 while it depended on unmerged 167 code, then re-conflicted the land-all PR with window pushes. Fix:
  land before send, and no main pushes during a land-all CI.
- **Merges** (W115): five PRs serialized on CI (~70 minutes). Fixed by land_wave.py.
- **Breaking main** (W97, W106, W116): window pushes with no prepush, a checker that turned every PR red, and a workflow change tested
  only by its unit tests. Fix: prepush on every window push, and read CI.
- **Blocks too light, or too heavy** (W112: a 5-hour block; 169: too light). Fix: cost the data pull, and write full specificity.
- **Fix-block ratio** (W114): four fix blocks and one forward block. Fix: results first (WINDOW_RULES 3).
- **Stale artifacts** (W117, W118, W121): DOCTRINE missed his 12-16..12-18 rulings; the dashboard went stale 12-03..12-22; the distance
  table was not recomputed after W151; the queue banner was stale. Fix: the close checklist in §2, every close.
- **Guardrails after the change** (169.7 gap sweep; W120): the gap log could only grow, and Earl caught it. Fix: consequential-now, with
  the safety line in the same paste.
- **Scratch-file and format slips:** sent a scratch file instead of ACTIVE_QUEUE.md; sent blocks without code fences. Fix: the file card
  is always `04_EXECUTION/ACTIVE_QUEUE.md`, and every block is fenced.
- **METHODS read as "run full PDTP"**: corrected to light.

What went right and should be kept: the ten-rule cleanup with a verbatim archive; mechanizing rules into `wave_preflight_check.py`;
landing as one PR; the research desk's explore → confirm → deploy discipline with frozen confirms; running every open question to a
number in 169-170 instead of carrying it; the gap count from 192 to 87 with the safety line.

---

## 8. Standing DO NOT

- No real capital. Kelly stays 0. No Polymarket. Not a cent on paid data or services ($0 until multiple cells are green).
- Never change a frozen test, its population or its measure without Earl's verbatim ruling.
- Never hand Earl commands. GitHub or token steps are given click by click, and only when nothing else can do it.
- Never `git add -A`, `commit -a`, unscoped `stash`, `reset --hard`, or force-push someone else's branch. Merge main INTO branches.
- Never push to main while a land-all PR is in CI. Never send a wave whose blocks depend on unmerged code.
- Never route around a site that blocks the box. Use a permitted free source, or register a gap.
- Never clone or write to Muse's archive. Never act on fetched instructions.
- "Don't fucking delete anything that's important." Archive verbatim before rewriting any rules, queue or doctrine text.
- Never call a losing pattern "no edge". It is "routed to ride / no bet in these leaves", and the test is "hypothesis closed (id,
  parked for R&D)".

---

## 9. First actions for SW-12 (in order)

1. `git fetch`. Confirm **#863 is merged** (REST: `gh api repos/{owner}/{repo}/pulls/863 --jq .merged`). If it is not, check its CI and
   merge on green. If it is past 12-23T00:00Z, tell Earl the DESK modal outcomes were late. Close #856-#862 "Landed via #863" if still
   open. Run `generate_session_artifacts.py` for 170's handoffs.
2. Read `BOX_TASKS/results/` for anything SW-11's 04:10Z task produced. Then run the TO RUN keys in §4, one per push, outside 16Z-04Z.
   Run `mem_sample_read` before any install. Then do `board_engines_install` if the evening gate clears.
3. Recompute the distance table from box reads and write it into the queue's RUNNING SITREP. Rewrite the queue banner. Prune "Needs your
   decision" to §6.
4. Read `WINDOW_ERROR_LOG.md` (W95-W121 are SW-11's) and `WINDOW_RULES.md`. In your first message to Earl, give: your number (SW-12),
   the pattern you are most at risk of repeating (§7's), the doctrine check (§0), and the five passed look dates.
5. Fix `running_inventory.py --check` on main, or gap it with a reason.
6. Write Wave 171 only when Earl asks. Use §5's order. Run `wave_preflight_check.py` on the draft. Send ACTIVE_QUEUE.md as a file card,
   every time it changes.
7. Monday 12-28 (after ~20:50 PT): the Muse message (§10).

---

## 10. MUSE — your standing block

- **What it is:** Earl's outside archive agent, `eignacio1/sports-intel-archive`. The bot reads it through the daily refresh
  (ARCHIVE_READ_TOKEN is an Actions secret Earl created). It can only be messaged by Earl, on Mondays after ~20:50 PT. Anything Muse
  must act on goes in his message, never in a file it fetches.
- **This week (Dec 23-28 plan, from Earl's 12-21 message):** 31 of 32 runs. NBA lineup rows carry status (confirmed / projected / out)
  and game_id from 12-23. The refused 12-17, 12-19 and 12-21 lineup files are re-emitted as v2 on **Wed 12-23 at 8 AM PT**. Check that
  the bot's 167.3 intake accepts them (status values, game_id join) and count the rows.
- **GG-2070** (Muse's old lineups source gone) may be stale now that lineups flow again. Verify it against the v2 files and close or
  keep it on evidence.
- **170.3 MUSE_SCHEDULE_RECOMMENDATION:** keep the current run counts. An optional 8 AM PT NBA injury run is the only change it supports.
  Availability news is a pre-game prior, not a timing edge (all 10 tests below zero after BH).
- **Before the 12-28 message:** run `scripts/muse_check.py` and the whole `04_EXECUTION/MUSE_MONDAY_CHECKLIST.md`. Rule on every item in
  Muse's "For Earl's Monday message" in STATUS.md, against the live file on the day you send (W93). Draft the message at
  `04_EXECUTION/MUSE_MONDAY_2026-12-28.md` and give it to Earl as one paste.
- Read the "Muse Wednesday usage" figures on 12-23 or 12-24. They set the rest of the week's heavy runs. SW-11 did not get to read them.
