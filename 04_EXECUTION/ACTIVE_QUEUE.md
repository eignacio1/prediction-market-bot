# Active queue — the only prompt file to read

> **Wave 186 is landed (#979). Wave 187 is ready: four blocks.**
> **Building is frozen (Earl 12-25 17:49 PT).** From 183 we only join what we own: the shared game, the quant, the trees, the fills, in all four sports. Finished = the bot decides differently. DOCTRINE 7; today's count: `02_ARCHITECTURE_DESIGN/CONNECTION_MAP.md`.
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
> **What we have already built, on or off, and which sport lacks what: `02_ARCHITECTURE_DESIGN/ASSET_BOARD.md`** (also "The board" on the Visual Dashboard).
> **What Earl asked for and where it stands: `04_EXECUTION/EARLS_LIST.md`** · Standing operator directives: `04_EXECUTION/OPERATOR_DIRECTIVES.md` · doctrine: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.

## SW-12 goals (set 12-22; since 12-30 the window runs until the wiring program below is met)

> Operator, 12-22 18:03 PT: "You'll finish your wave around 190 -- giving you large enough of a runway to take advantage of the valuable context that
> you'll inevitably build, while pulling the cord before you face severe rot."

| # | Goal | Done when |
|---|---|---|
| 1 | Find who overpays, and why they would pay us | the pools are mapped and at least 5 ideas got a real test; each names the payer, the dollars and what kills it |
| 2 | Spend evidence on few questions | every live test reaches a date, is answered from history, or is parked; 1-2 pooled questions chosen |
| 3 | One NBA path end to end | one decision is traced through all seven layers, and we know which inputs can change a bet |
| 4 | Execution truth without real money | posting is replayed on real trades with best and worst fill bounds; one-page case to the operator |
| 5 | MLB questions ready before opening day | 2-3 questions pre-tested on 2026 history, sized and drafted |

| Phase | Waves | Exit: what must be true to move on |
|---|---|---|
| **Map** | 172-175 | we know where money is lost and whether posting can reach it; every live test is sorted |
| **Test** | 176-181 | the ideas from the map are judged on held-out history; survivors named, the rest parked |
| **Confirm** | 182-187 | survivors run forward on the box; the NBA path runs in shadow; the 01-05 and 01-19 looks are read if they have landed |
| **Wire** | 189 to handoff | the wiring program (below); replaces "Decide 188-190" on Earl's 12-30 direction |

### 🔌 THE WIRING PROGRAM — Wave 189 until handoff (decided by SW-12 on Earl's direction, 12-30)

> Operator, 12-30 15:14 PT: "I like the conceptual direction - you're doing better with aligning project vision with strategic design, but I fear you might be falling back into tunnel visioning your blocks to find temporary solutions. I think it might be better for you to close the block on wiring E2E the entire mapping of our assets (vertical and horizontal -- and cross sectional/auxiliary asset relationships) - so that the next window can go into testing with a fully wired architecture."
>
> 15:20 PT: "Two waves is small for it -- I'll give you a runway to complete a substantial amount until it's suitable for handoff. Listen you're still the architect for the waves -- I as simply helping you with the design. You should be able to make decisions for that open question yourself"

**The window ends when the table below is met, not at a wave number.** It is read from the code (`scripts/connection_map.py`) at every close. Two closes in a row where it does not move: the plan changes, unprompted. The window hands off early if its mistakes per wave climb.

| Measure | 12-30 | Handoff when |
|---|---|---|
| Cells whose tree decides on the sport's one game | 0 of 91 | every cell that has a game behind it, logged beside today's decision; the rest named with the reason |
| Tree choices that look at our price | 20 of 365 | every choice where we have a price |
| Order streams whose fills change what a tree reads | 0 of 5 | 5 of 5 |
| Quant modules something running reaches | 14 of 36 | each of the 36 reached, or parked with its reason |
| Proven gains switched on | 7 of 22 | every one that fits on the server; the rest listed with their size |
| Skills one sport has and another lacks (ASSET_BOARD) | 7 holes | each filled, or closed with the reason |
| Auxiliary assets with a reader: PAM, Muse, parlays, sizing, exits, costs | partly; counted in 189 | each changes a row, or is parked with its reason |
| One push at the bottom of each sport moves everything above it | scoring only, in a test | a test per sport that fails when any price or decision stands still |

**Where layer 1 starts.** Earl, 12-30 17:12 PT, on why no cell reads the shared game: "we never built the pathways for it. Nor did any SWs care enough to even consider that maybe that's what I've been intending since day 1". One stretch exists: `line_answers.py` and `challenger.py` ask the shared game and log a second choice (Wave 183), behind `PM_ONE_MACHINE` and `PM_ONE_MACHINE_PLAYERS`, never switched on. 189 turns those on and builds the rest from them.

**Order: each layer needs the one before it.**
1. **Down (189).** The shared game reaches every cell's decision in each sport.
2. **Back up (190).** Results and fills change what the trees read: worth, cost, size.
3. **Across (191).** The holes between sports, and one shared version of each skill.
4. **Cross-links (192).** PAM, Muse, parlays, sizing, exits and costs as inputs of the trees.
5. **Proof and handoff (193).** The push test in every sport, everything that fits running together on the server, and the list of tests for the next window.

One layer may take two waves. Contents are written from the last wave's results.

**Rules of the program.** Wired is not trusted: a new decision is logged beside the old one and leads nothing until it is judged. An idea that failed its test is parked, not wired. Frozen tests and the fields they read are untouched; which decision leads is Earl's. No new test, model or bet type is drawn; tests already running keep collecting nights. **Baseball stays in the program and goes last** (Earl, 12-30 17:19 and 17:30 PT: "we didn't literally need to erase MLB from all of our future work, maybe just be more cognizant of the fact that we have a long runway for it since we have 3 active leagues going on right now"). Each layer is built for the NBA, NFL and NHL first, in a form baseball can plug into; its cells stay in the counts, shown apart. Runway: opening day is March 24. Its data sources are a research item before then. The 1 GB server is a real limit ($0): what cannot run together is a named list.
**Moved to the next window:** S-05 cost study, S-08 in-game facts, new market tests, the real-money page.

### 🌲 Whole-project view (SW-12; read BEFORE drafting a wave, rewritten at every close)

> Operator, 12-22 18:29 PT: "you have to ensure you're also keeping it aligned with "distance to optimum", my north star, and the rest of the structural
> components of the project so you're not just putting on blinders and keeping the full project in scope. ... Other waves have done well tactically ...
> They've done very bad with strategic design -- which if done well, will LEAD TO GREAT TACTICAL DECISIONS IN THE WAVE BLOCKS."

**How the money question feeds the whole bot.** Each answer decides what gets built, in what order, everywhere else:
- **where money is lost (172.1)** orders the 91 unbuilt cells by dollars, not by sport;
- **posted prices (172.2)** decides whether the tree gets a new arm and a different execution layer;
- **in-game overshoot (172.3)** decides how much the in-play bands (T4 / T5) are worth, 35 of the 91 unbuilt cells;
- **what can change a bet (172.5)** decides which engine, PAM and Muse inputs get wired next and which wait.

| Part of the project | Now (12-25, after Wave 181) | What SW-12 does with it | Last wave that moved it |
|---|---|---|---|
| **BREADTH** | 90 of 180 cells registered as logging; 10 of them new and not yet seen writing. T3 (17 cells) unreachable until something runs close to game time | the window checks the ten on the server | 180.6 |
| **DEPTH** engines, factors | distance to Kalshi: NBA 3.47 points (not proven part included), NBA props 10.0c, NHL .354 goals, NHL goals 1.7c and points 3.4c, MLB .87 runs. NFL margin misses by 12.73 against the close's 12.41 | quarterback changes; the baseball lineup feed; hitter rates | 180.1 to 180.5 |
| **DEPTH** PAM | no leaf on game lines or scorers; types carried no weight in the reason score (177.2). PAM and matchup filters never reach a props row (GG-2175) | 179.2 takes them to a props row | 177.2 |
| **DEPTH** Muse, qualitative | inactives, lineups and the NBA injury report have readers; hockey injuries have a contract, no reader | 178.5 reads them | 177.1 |
| **EXECUTION** | NBA and NHL map orders stopped 12-23; the NBA props stream never placed an order until its fault was fixed 12-24 (GG-2175; first chance 12-25); exits: hold (177.3); order permit and exit manager built, OFF | the window checks the first props orders and moves the job earlier | 177.3 |
| **PROOF** | game lines at the ask pay in no wide leaf (174.1); no map leaf passes luck (173.7) | no new test block in 175 | 174 |
| **RUNNING** | about 150 components off or not writing (box 12-23) | 178.4: who-plays, the late pass and a nightly score against Kalshi | #909 |
| **Risk and sizing** | Kelly 0; order permit, game limit and paper size built, OFF; the $1 floor on unproven picks is the loss (177.4) | nothing this wave | 177.4 |
| **MLB** | engine closed against 2026 prices; three 2027 questions drafted | 179.5: yardstick, the lean, form | 173.3 |

**The scaffolding itself (last commit per area, 12-23; added after operator 19:08 PT named all of it).** A wave draws on these; it is not only the pillars above.

| Area | Last touched | Why SW-12 needs it |
|---|---|---|
| 00 admin, 02 architecture, 03 decisions, 04 execution, 11 handoff, 12 exploratory | 12-22 | in daily use |
| 05 pre-registered experiments | 12-06 | survivors of the Test phase are registered here before they run forward |
| 01 spec | 12-04 | says what each layer must do; 172.8 checks the code against it |
| 08 model risk and governance | **11-18** | `G6_GATE_CHECKLIST.md` and `MODEL_CARD.md` must be current before the real-money page (188) |
| 10 infrastructure and operations | **10-30** | the box has changed since; runbooks are read when something breaks |
| 06 code, execution, reproducibility | **10-27** | a result we act on must be re-runnable by someone else |
| 07 test, validation, evidence | **10-19** | where a confirmed idea's proof belongs |
| 09 security, privacy, compliance | **10-19** | the repo is public and holds the path to a trading account; must be re-checked before real money |

172.8 reports what is stale in them; the window places the work across the Test and Confirm phases, not at the end.

**How it is used.** A wave is designed from this table down: which rows it moves, which it leaves on purpose, and why. A row untouched for three waves gets a block
or a stated reason. A close reports the rows that moved, with the number.

**Every wave** starts from `EARLS_LIST.md`; at least 3 of 5 blocks serve goals 1, 2 or 4. Contents come from the last wave's results, never drafted ahead. **Every close:** which goal moved
and by what number; two closes with none = the plan changes, unprompted. **Rot check at 180 and 185:** mistakes per wave from the error log against the
first five waves. **When a mistake repeats** (operator 12-22 22:11 PT: "You need to learn
from your mistakes"): the window stays, finds the shared cause of the repeats, and changes how it drafts. Handing off is not a fix.

## 🔥 GAP BURNER — standing block, always here (paste into its own terminal any time, alongside any wave)

Status: OPEN gaps **87 on 2026-12-22 (192 on 12-21; 214 peak 12-05) — under 100 reached.** A gap stays OPEN only while it is consequential now (operator 12-21 21:35 / 21:37 PT); closures carry evidence or a retirement reason (D15) (operator 12-05 00:23 PT: "I want to get it to less than 100 eventually since we're in
the midst of a large institutional build portion of the project"; earlier 11-17 21:17 PT: "250+ gaps is ridiculously high"). Inflow runs
~2-3 a day from the waves, so the burner runs alongside every wave until the count is under 100.
It owns the status lines of existing gaps; wave blocks only append new ones. The window keeps this section at the top of the file.

```
GAP BURNER - STANDING - BURN OPEN GOVERNANCE GAPS TOWARD UNDER 100 - MODEL: Sonnet

FIRST: run `git fetch origin && git show origin/main:.claude/commands/gap-agent.md` and follow it (it binds this block: the never-list,
the classes, the state files 03_DECISIONS/GG_BURNDOWN.md and GG_AGENT_STATE.md, the stop rule). Read it from origin/main; do not
assume the local copy is current. Then read the newest 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W*.md for which files the running wave
owns - never edit those files.

TARGET: OPEN gaps (`grep -cE "^\*\*Status:\*\* OPEN\b" 03_DECISIONS/GOVERNANCE_GAP_LOG.md`) down by 60 a session, toward under 100.
Start with the HIGH, then MEDIUM, then LOW (live 2026-12-08 04:20Z: 166 OPEN = 0 CRITICAL, 8 HIGH, 78 MEDIUM, 79 LOW, 1 unlabelled;
re-grep before you start - never trust a count written here). D15: close only with per-gap evidence, never by regrouping or archiving.
BULK MODE (operator 2026-11-17 21:47 PT: 2 a tick is far too slow). For this session these pace rules replace gap-agent.md's; its
never-list still binds.
1) Bucket ALL OPEN gaps in one scripted pass: for every gap, extract the files, scripts, PRs, tasks and GG ids it names, and check them
   mechanically (exists, merged, an ancestor of box HEAD, duplicate). Write one table in GG_BURNDOWN.md: id, severity, age, class,
   one-line evidence. Classes: A fixed + evidence / B duplicate / D premise gone (names something that no longer exists, superseded by
   a later ADR or by the doctrine, or a one-season item the season has passed) / C small fix / L large / W owned by the running wave /
   O watch.
2) Close every A, B and D in batches of 20 per commit, each with its evidence line.
3) Then class C: up to 10 per tick.
4) L goes on the "Large (for waves)" list with a size; never start one.
If you stall, report the count per class so the window can route the rest.

COEXISTENCE: a wave runs alongside. You own the status lines of EXISTING gaps; blocks append new ones. `git pull --rebase` right before
every push of the gap log; never rewrite another session's text; run scripts/lib/gg_id_uniqueness_check.py before pushing.

Run as `/loop` ticks if the terminal has it; otherwise tick back to back. Stop per the stop rule. Report each tick: OPEN before -> after,
closed by class, and the Large list.
END OF GAP BURNER
```

> **RULE: prompt text here is ONLY for blocks firing now.** Closed prompts move verbatim to
> `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md`; closed waves keep their ROWS in the Sequencing track below.

**Verified against:** `origin/main` 6cbdeb6c, GitHub REST and box results, 2026-12-22 ~22:00Z (SW-12). Each row carries the date of the read under it.

| Fact | Value | Read |
|---|---|---|
| Wave 173 | #886 merged 12-23 (173.4 earlier as #879) | GitHub REST 12-23 |
| Wave 172 | #878 merged 12-23; #870-#877 closed; #800 and #824 closed | GitHub REST 12-23 |
| Wave 171 | #869 merged 12-23 02:20Z; #864-#868 closed | GitHub REST 12-23 |
| Wave 170 | #863 merged 21:20Z (before 12-23T00:00Z); #856-#862 closed or merged | GitHub REST 12-22 |
| Highest GG / ADR / EXP | GG-2169 · ADR-0079 · EXP-047 (never pre-assigned here) | gap log at the Wave 172 landing |
| Gap log | **82 OPEN** | live count at the Wave 172 landing |
| Registry | **171 cells: 76 shadow · 1 active · 2 blocked · 1 dark · 91 not built** | registry code 12-22 |
| Box code | HEAD = origin/main; Wave 172 code is live | `deploy_truth_read` 20261223T063718Z |
| Capital | **$0 real.** Kelly 0 on every live band; flat demo stakes only | code 12-22 |
| Open PRs | #686 (parked draft) | GitHub REST 12-23 |

---

## 🌲 RUNNING SITREP — the forest (kept by every strategic window; **SW-12 from Wave 171, 2026-12-22 →**; SW-11 ran Waves 151 → 170. Register: `04_EXECUTION/WINDOW_REGISTER.md`)

*The previous sitrep and table are archived verbatim in ACTIVE_QUEUE_ARCHIVE.md ("SW-12 prune, 2026-12-22").*

### 📏 DISTANCE TO OPTIMUM — SW-12 opening read, 2026-12-22 (**repo side fresh; box side still to come after 04Z**)

| Measure | Value | Box or code read it rests on |
|---|---|---|
| B1 | **77 / 171** (was 77 / 129: the board grew 12-16, the running count did not) | code 12-22 |
| B1H | 65 writing | **box 12-09, 13 days old** |
| B2 · B3 · B4 | 22 / 40 · 5 of 5 bands · 6 props families, 1 parlay family | code 12-22 |
| D5b applied | NFL 18 of 27 · NBA 11 of 17 · NHL 8 of 12 · MLB none | seats, 12-17 |
| D6 | 14 / 129 loose | **box 12-04, 18 days old** |
| E1 · E2 · E3 | 6.5% of 6,931 filled · +$0.049 a contract · fills 52.1% vs non-fills 48.4% | **box 12-03, 19 days old** |
| E, history replay | taker net spans 0 on every arm: RIDE +0.0076, FADE +0.0068, MOMENTUM +0.0121 | box 20261222T042642Z |
| P2 | **13 second looks read today: 9 hypotheses closed, 4 unresolved, 0 passed** | box 20261222T215033Z |
| P3 | H-DESK-LATE-1 / MID-1 **01-05**; EXP-045 01-12 | pre-registrations |
| R2 built, not running | **150**: switch 65 (35 of them Muse files with no reader) · no path 50 · approval 18 · memory 10 · look 4 · defect 2 · season 1 | code 12-22 |
| Demo fills by timing | 12-02 to 12-23: 9,242 orders. Placed 2 hours or less before start: 76 of 1,583 filled (4.8%). Placed earlier: 26 of 7,659 (0.3%) | `order_attribution_read` 20261223T071129Z |
| Live tests | 66: 40 on track, 10 cannot reach their sample this season, 14 not started, 1 per leaf, 1 silent (H-INPLAY-NFL-1, known) | `forward_look_ledger_read` 20261223T074246Z, after the GG-2169 fix |
| Serving map, cell by cell | 0 of 153 cells pass multiple-testing control on settled, unsealed rows | `desk_confirm_gate1_read` 20261223T065943Z |
| Box keys that failed 12-23 | `exec_backfill_net_read` hit its time limit; `nba_current_season_refresh` was killed at its 300 MB cap (whether its daily cron run also fails is NOT checked); `exec_backfill_pull_prints` stopped after 500 of 66,338 and is dropped (W173.4 answered most of it from real prints) | results 12-23 07Z |
| Box memory | NOT green: 185 MB at 00Z on 12-23 against 280; 01Z-04Z were 335 / 390 / 453 / 369 | box 20261223T042319Z |
| Disk | 77% (12-22); a dry run could free about 1.2 GB by compressing old files whose readers are verified; not run | `disk_retention_dryrun` 20261223T071040Z |

### The five look dates that had passed

| Look | What happened |
|---|---|
| E03, E04 (NFL cells) | Scored by the box, never read. Read today, above. |
| E07, E08 (NBA engines) | Never missed. The registry carried a superseded date; the frozen pre-registrations say 01-31 and 04-20. Corrected. |
| H-INPLAY-NFL-1 | **Dead recorder.** Blind since ESPN blocked the box on 12-04 (GG-2037). It cannot reach 40 games this season. |

---

## OFFLOAD - project data and old copies off Earl's Mac (operator 2026-12-29 01:13 PT; runs beside Wave 185, removal waits for his words)

```
OFFLOAD - GET THE PROJECT'S DATA AND OLD COPIES OFF EARL'S MAC. Repo: eignacio1/prediction-market-bot. Run ON THE MAC. PLUMBING.
Earl, 2026-12-29 01:13 PT: "we're fucking offloading this shit". No external drive. $0. By pasting this he approves: one new PRIVATE GitHub repo
named eignacio1/prediction-market-data, and uploads to it. He does NOT approve any deletion yet: Part C waits for his words in this terminal.
The bot repo is PUBLIC. Nothing in this job is ever uploaded, pushed or attached to it, except the docs-only handoff.

NEVER, IN ANY PART
- Never rm, never --force, never `git worktree prune`, `git gc`, `git clean`, `git stash`, `git reset --hard`. Never move or change an original file.
- Never touch a folder with w185 or w186 in its name, or any folder changed in the last 24 hours: terminals are working there (w184 is finished and is checked like the rest). Never touch the main folder's checked-out branch.
- Every `gh release` command carries `-R eignacio1/prediction-market-data`. Before each upload,
  `gh repo view eignacio1/prediction-market-data --json visibility -q .visibility` must print PRIVATE. Anything else: STOP.
- Never upload .env files, keys, tokens, ~/.ssh or anything a secret scan flags. List what you left out.
- Never open, print, count or score record contents (sealed frozen-test rows are in there). Copy bytes and hash them, nothing else.
- Server reads only outside 16Z-04Z (8 AM to 8 PM Pacific). Never write to or delete on the server.
- Keep at least 12 GB free on the Mac at all times. Pack one part, upload it, prove it, then remove ONLY that temporary pack that you made
  yourself in ~/PMOffloadTmp (the one place you may delete, by exact file name).

PART A - THE DATA GETS A SECOND HOME (start now; safe while Wave 185 runs)
0. Compare this Mac's UTC clock with GitHub's (`gh api -i /rate_limit`, Date line). More than 5 minutes apart: use GitHub's time and say so.
1. `gh repo create eignacio1/prediction-market-data --private --add-readme`. If it already exists, is PRIVATE and holds only this job's files, you are
   resuming: continue. Otherwise STOP.
2. Pull the server's records first: they have had no good copy since 2026-11-19. From a checkout of current main, not the main folder:
   `python3 scripts/ledger_copy.py pull --host prediction-market-vps --dest ~/PMBackup`. Check `df` every minute; under 12 GB free, stop it. A rerun
   resumes. If a file fails, run the same full command once more, then `python3 scripts/ledger_copy.py status --dest ~/PMBackup`. Then `restore` one
   file into ~/PMOffloadTmp: it must say it matches.
   Window decision (SW-12, 2026-12-29): the parked H-EXEC-4 demo fills ARE copied. Copying is not looking: nobody opens them.
3. Pack and upload as release assets, each part under 1.5 GB, gzip tar, grouped by folder. Every part gets a manifest: path, size, sha256 of
   every file inside, hashed from the ORIGINAL before packing. Before uploading EVERY pack, stream it back out of the tar and match path, size,
   sha256 and file count to its manifest. Any path with a `sealed` or `settled` folder goes in its own pack named SEALED-DO-NOT-OPEN.
   Order, most irreplaceable first:
   a. ~/PMBackup (step 2)                                  release: server-records
   b. main folder exp_output/PRICE_ARCHIVE                 release: mac-price-archive
   c. ~/PredictionMarketEvidence                           release: evidence-2026-11-19
   d. everything else in the main folder that git does not hold: `git ls-files -z --others --exclude-standard`, the same again with --ignored, and
      every tracked file with unsaved edits (`git diff HEAD --name-only -z`), leaving out
      .venv*, node_modules, caches, PRICE_ARCHIVE (done in b), .claude/worktrees and secrets               release: mac-untracked
   e. ~/mlb_store, ~/04_EXECUTION, PM-scratch              release: mac-other
   f. The full git history, also what was never pushed: `git clone --mirror --shared` the main folder into ~/PMOffloadTmp; in THAT clone add one
      refs/offload/ name for every commit in the main folder's `git stash list` and for the HEAD of every worktree; `git bundle create --all`; split
      into 1.4 GB parts and record the sha256 of the whole file                                                    release: git-everything
   A file that changes while it is being packed: pack it again; if it still changes, record it as live.
4. Prove it. For every asset: GitHub's sha256 digest for the asset equals the local one. For releases a to e: download one asset, unpack
   it in ~/PMOffloadTmp and match EVERY file in it to the manifest. For the bundle: download ALL parts, join them, match the
   whole-file sha256, `git bundle verify`, and a bare clone that holds these commits: 21e0da6e5257 5d0cb3e0b030 885911e2fabe 8a7e716e993d.
   If space is too short for that, say "uploaded, NOT proven". Never report it as proven.
5. Put README.md and the manifests in the data repo: what is where, how to get one file back.

PART B - CHECK EVERY OLD COPY (read-only; safe while Wave 185 runs)
6. Find every scheduled job, script or dashboard on this Mac that points into a copy (launchd, crontab, running processes, symlinks). Known one:
   com.predictionmarket.evidence-pull points into PM-worktrees/20261120T145656Z-w121-4-dashboards, which is gone. Do not change them; list them.
7. For every entry in `git worktree list`, and every PM folder beside the project that is not in that list, write one CSV row: folder, size, last
   commit, commit on GitHub yes/no (`gh api repos/eignacio1/prediction-market-bot/commits/<full sha>` succeeds now; an error is no; never judge from
   local origin/* refs), in use yes/no (open process, or changed in the last 24 h), leftover files
   (`git --no-optional-locks status --porcelain --ignored`, caches excepted), verdict. w185/w186 folders: one row, FAIL, run no git command inside.
   Git does NOT protect ignored files on removal, so this check is the only guard: any `??` or `!!` line that is not a cache is FAIL.
   PASS = commit on GitHub, no leftovers, not in use, nothing points at it, not w185/w186. Anything else = FAIL with the reason.
8. For each FAIL with leftover files (never w185/w186): pack those files with a manifest, upload to release `copy-leftovers`, prove them as in step 4. It stays FAIL.
9. Upload the CSV to the data repo. Report to Earl in plain English, ten lines at most: what is safe and proven, what is not, how many copies PASS
   and the space they would free, how many FAIL and the three biggest reasons. Then STOP and wait.

PART C - REMOVE THE PASS COPIES (only after Earl types in this terminal that Wave 185 is done AND to remove them)
10. Run step 7's check again on each PASS copy right before removing it. Then `git worktree remove <folder>`, one at a time, no --force. If git refuses,
    it becomes FAIL. A folder git does not list is never removed; it goes on Earl's list.
11. Report the space freed, measured with df before and after, and the FAIL list. The main folder, PRICE_ARCHIVE, ~/PredictionMarketEvidence, ~/PMBackup
    and ~/mlb_store are NOT removed in this job. That is a separate yes from Earl.

IF IT WORKS: the records have a proven second copy for the first time since 11-19 and the Mac can be emptied. IF IT FAILS: nothing was lost; name the step.
HANDOFF: 11_MEMORY_HANDOFF/SESSION_HANDOFF_<UTC>_OFFLOAD.md, docs-only, straight to main: no file contents, no secrets. Stop after 3 hours of work or at 60%
context; uploads resume by checking which assets already exist. Never wait on CI.
END OF OFFLOAD. If you cannot see this line, the paste was cut off: stop and say so.
```

## ▶ NOW — WAVE 188 · SW-12 · five blocks, 188.1-188.5: the better prices run every night and get scored

**What this wave is.** The first of this window's last three. For seven waves we built better prices and left them off, and nothing on the server can say whether the new one beats the old one. After 188 that ends: hockey, football and the NBA run both prices every night, late news reaches both, and each morning one page says which was closer, old, new or Kalshi. Three blocks fix what those prices still get wrong or are about to lose (football's who-is-out list goes stale on January 1 and its ratings on January 2; NBA stars; baseball cannot price a future game). One goes back to the only thing that has paid, waiting for our price, on games nobody has looked at.

| Block | Link | Today, measured | After |
|---|---|---|---|
| 188.1 | **Back up:** old price against new, every night | the second price is off; the nightly score reads the NBA only; late passes skip the second price | three sports, both prices, one morning score, and a written rule for when the new one leads |
| 188.2 | **Across:** waiting, the second look | NBA unders passed; baseball unders +3.69c and +2.71c, football +1.1c to +2.1c, none proven | two questions judged once on games never scored under this rule |
| 188.3 | **Down:** football through the playoffs | ratings built by hand 12-25, unusable from 01-03 00:00Z; quarterback dates typed by hand | the files rebuild themselves twice a week and refuse a broken input; dome and cold tried in our total |
| 188.4 | **Up:** NBA stars | drawn stars score 1.20 under the price that feeds them; 25+ said 29.0%, happened 36.5% | every man's drawn average is his price, tails judged |
| 188.5 | **Down:** baseball, a dress rehearsal | the server's runner answers "idle"; 6 of 10 March items open | one past day priced as if it were that morning, start to end, in server memory |

**What follows it.** Changed after sending (Earl 12-30 15:14 and 15:20 PT): 189 onward is the wiring program above, not costs, in-game or parlay tests. 188.1, 188.3 and 188.5 already serve it. 188.2 and 188.4 are a test and a price fix; they finish because they had started, and no more of that kind are drawn until the program is met.

**What it moves:** RUNNING and PROOF (188.1), EXECUTION (188.2), DEPTH (188.3 to 188.5). **What it leaves out, on purpose:** college stats for rookies and a backup's pass count (tested first, neither helps); hockey's goalie on results (187.3: not clear, wait for nights); sizing (nothing earns a size); new bet kinds (building freeze).
**Pushback:** (1) The new prices may well lose to Kalshi still. The point of 188.1 is new against OLD; Kalshi is shown beside. (2) Ten nights is short: NBA props will show a difference, football will not (one round a week), and the page must say "too early" instead of guessing. (3) Football's half of 188.2 will most likely come back "short": about 200 games with an order show +2c to +3.7c, and it has leaned +1.1c to +2.1c. It rides along because the pull is cheap; short changes nothing and is not asked again this season. Baseball can answer. 188.2 looks again at things that nearly passed, which is how people fool themselves: so it is two questions, not ten, only on games never scored under this rule, and never pooled with the old games. (4) Baseball is three months away; it is here because the backlog date-binds it to 188 and it is the one sport not joined to the shared path. It adds two connectors between parts we own and no new model; Earl's building freeze stands.
**Connector:** 188.1. At landing the window runs each sport's second price dry, turns on those that fit in memory, and shows Earl one real game a sport.
**Directives:** D-01, D-04, D-08, D-28, D-34 to D-41.
**Earl's list:** EL-10 (pipes feeding each other: 188.1, 188.3), EL-11 (one game a sport: 188.3 to 188.5).
**Audit:** read-only audit agent, 12-30, all five blocks: all five sent back and fixed. The ones that mattered: 188.3 would have re-judged a football total Wave 180 already judged (13.17 against 12.91 for the close, adds nothing) and counted the wind twice, so that part is cut to one small step and the block is now the weekly rebuild; 188.1 would have let the new price lead the moment it ran, so running and leading are now two switches; 188.2 named the wrong file for the games already used, and its pull would have lost every recent football game without saying so; 188.4 promised what cannot be done when a team's prices overfill its score; 188.5 would have written lessons from a rehearsal.
**Run by the window:** `12_EXPLORATORY/connection_188/PILOTS.md`: why the draw sells stars short, a football total, two ideas dropped, the size of the second look at waiting, and the season dates. The second price's switch now takes a list of sports, so one that does not fit never holds back the rest.
**Already ours:** used: `board_second_price`, `results_back`, both late passes, `resting_choice` and 186.4's pull and score, `nfl_game_rating`, `nfl_who_is_out`, the weather forecast reader, `joint.py` with 187.1's trim, `mlb_expected_lineup`, `mlb_game_price`. Not used, on purpose: `leaf_map.json` as proof (173.7); `nba_settled_form` (186.3 missed its bar); `fresh_worth` for lines (187.4's switch-off bar failed).
**If it works / if it fails:** one line in each block.

**Pillars:** PROOF (188.1) · EXECUTION (188.2) · DEPTH (188.3, 188.4, 188.5).

**Dependencies:** none. Every block starts now. No block reads another's output.

**Rules for all five.** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md`, `/session-end`. Start with the START line. Expert sheet before code. One declared version is judged; every other version tried is listed. Shadow only: no order of any kind, demo included, no install, Kelly 0, $0 spent. Terminals do not touch the server: prepare the box key, the window runs it.
**The Mac.** Use the START line, never a hand-made copy. `df -h ~` first: under 14 GB free, stop and say so. New raw data at most 300 MB a block, only in your own exploratory folder under `_raw/`; report its size. Delete nothing outside your own copy, and never touch `~/PredictionMarketEvidence`, `~/mlb_store`, `~/PMBackup`, `~/PMOffloadTmp`, `~/04_EXECUTION`, PM-data or an old copy; reading them is fine. No `git gc`, `prune`, `repack` or `worktree prune`.
**Load.** Five terminals share it: at most 3 parallel processes, none during your prepush. Run tests in the foreground, only for files you changed.
**Nothing live moves when you merge.** A file a running job reads changes only behind a switch, default OFF, with a test that OFF is byte-identical. No test touches the network. Exploratory scripts write only through `safe_out`.
**Finished = decisions change.** Your handoff has a `travelled:` line and one real game showing before and after: every price that moved, and the choices re-run with the count that changed, zero included. "Better but nothing changed" is reported as not finished.
**Strike numbers.** Through 2025-26, NBA and NFL suffix N means over N.5; this season over N-0.5 (GG-2199). Use the `floor_strike` of the listing or `legs.parse_ticker`, never the digits in the ticker.
**Seals.** No outcome of a frozen test's own population is read: H-POOLED-1 (`12_EXPLORATORY/exec_backfill/sealed.py`), H-EXEC-4's fill outcomes, router-v2 / LEAF-MAP-FWD arms. No price path, fill or settlement of an NBA player prop from 2026-11-01 on is read by anyone: 185.1's test needs them. Box scores of any date are fine. The one rule in code is `is_sealed` in `scripts/ledger_copy.py`. EXP-037, 038, 039, 047, `live_v3.py`, `v3_params.json`, `leaf_map.json`, `frozen.py` and the `NHL_MUSE_DIR` setting are not edited.
**The repo is public.** Muse's quotes and page text never go into it: dates, names and verdicts only.
**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `job_memory_fit.py`, `box_tasks.py` (one literal key a line), `HYPOTHESIS_DOCTRINE.md`, `ASSET_REGISTRY.toml`, `deploy/board_switches_184.env`: your own rows only. `src/prediction_market_bot/board_draws/box_sources.py`: your own sport's function only. A new switch needs a row in `running_inventory.py` and `job_memory_fit.py`, and in the key list its test compares. `*.jsonl` and `*.csv` are ignored by git: `git add -f` your own small file. `CONNECTION_MAP.*` and `ASSET_BOARD.md` are generated: regenerate, never hand-merge.

| Block | Owns |
|---|---|
| 188.1 | `scripts/run_board_engines.py`, `scripts/run_nba_late_reprice.py`, `scripts/run_nhl_late_reprice.py`, `scripts/results_back.py`, `scripts/engine_vs_kalshi_nightly.py`, `src/prediction_market_bot/decision_trees/line_answers.py`, new `scripts/price_race.py`, new `12_EXPLORATORY/price_race_188/` |
| 188.2 | new `12_EXPLORATORY/resting_second_look_188/` |
| 188.3 | `12_EXPLORATORY/nfl_passer_181/`, `src/prediction_market_bot/nfl_engine/game_rating.py`, `scripts/nfl_store_staleness.py`, new `.github/workflows/nfl_ratings_weekly.yml`, new `12_EXPLORATORY/nfl_weekly_188/` |
| 188.4 | `src/prediction_market_bot/nba_engine/joint.py`, `src/prediction_market_bot/nba_engine/who_plays.py`, new `12_EXPLORATORY/nba_stars_188/` |
| 188.5 | `scripts/run_mlb_challenger_2027.py`, `src/prediction_market_bot/mlb_engine/`, `src/prediction_market_bot/board_draws/producers.py`, `scripts/board_draws_produce.py`, `scripts/board_ledger_settle.py`, new `12_EXPLORATORY/mlb_rehearsal_188/` |

---

### W188.1 — BACK UP: OLD PRICE AGAINST NEW, EVERY NIGHT

```
W188.1 - PROOF - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w188-1-price-race", cd into it, then: python3 scripts/session_start.py W188.1
SUBJECT: Both prices reach every game in three sports, late news included, and one morning score says which was closer
BACKLOG: S-24, S-15, S-01
BET TEST: none
PURPOSE: PROOF. Fourteen of our 21 proven gains are off, and most sit in one bundle: the second price. It has never run on the server. If it did, nobody would score it: the nightly score reads the NBA's first price only and the second ledger has no reader. And when a goalie or an injury report lands, only the first price is redone, so the better price would be the staler one by game time.
EXPERT: the head of model risk at a market maker; would reject a race where one side saw later news, a winner called on ten games, and a miss averaged over markets instead of games.
IF IT WORKS: from the first night both prices of every NBA, NFL and NHL game are scored on the same quote minute, and when the new one meets the rule written here it leads its cells. If a sport's new price is worse, the page names the piece (game, players, tails) and the old one stays.
DECIDES DIFFERENTLY: which price the sport's cells read, by a new switch of its own. The rule for changing it is written in this block before the first night is scored; Wave 189 applies it.
TRAVELS: down to every cell that reads a saved game · across: the same score for all three sports, baseball's rows accepted when they come · back up: each miss is filed by sport, kind of bet and piece, where the lessons job already writes
ASSETS: board_second_price, results_back, nba_late_reprice, nhl_late_reprice, nba_trim_centre
PILOT: hockey's second price prices 328 of 328 markets at 209 MB on the server, football's 246 MB, limit 300 `12_EXPLORATORY/connection_187/PILOTS.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M1 > judge M9
Power: about 8 NBA games a night, so ten nights is about 75; 187.1's error of 0.09 squared points on 533 games is about 0.25 on 75, which detects 0.6 squared points; expected 1.07 squared points (187.1's own gain); hockey is sized in step 1; football cannot speak before the playoffs end
TRUTH: final scores against Kalshi's settlements checked against Kalshi settlements by the results job on 12-30: 0 of 3,378 NBA and NHL markets differ; 20 scored rows by hand
METHODS: M1, M9, M10, M2 (engines). Work as the leading expert in forecast comparison.
Inputs:
- `scripts/run_board_engines.py` (`run_second`, `second_sports`), `deploy/board_switches_184.env`, `scripts/run_nba_late_reprice.py`, `scripts/run_nhl_late_reprice.py`. In git.
- `scripts/results_back.py`, `scripts/engine_vs_kalshi_nightly.py`, `scripts/board_ledger_settle.py`. In git.
- Two saved nights to replay: 187.1's 12-28 NBA night (`12_EXPLORATORY/nba_live_187/night.sh`) and 187.3's hockey evenings (`12_EXPLORATORY/nhl_goalie_187/`). In git; rebuild the draws, nothing to download.

Known limits: the second pass stamps its rows with the first pass's time by design, so pair on (ticker, ts); a late pass makes a new pair of its own. RUN and LEAD are one switch today: `_default_root` in `line_answers.py` reads the second price as soon as it exists. Football's new margin is probably NOT in the second ledger: `own_centre.py` writes its rows to `BOARD_OWN_CENTRE.jsonl`; prove which file holds it in step 1, or football races the market against itself. The results job has no football scores: use nflverse `games.csv`. The late passes write to the first ledger only; memory for a second late price was never measured. NBA player props from 11-01 on: score them on box scores only, never on Kalshi's settlement, price path or fills (sealed), so no Kalshi column for them. Spread and puck-line contracts are sealed too: no result of one is read or shown, and you say how many were left out. The game number that is scored is our margin, total or goals against the final score, never a spread contract. Rows of one game move together: average inside a game first, then across games. The switch takes "on" or a list ("nhl,nfl"); the window decides which sports go on. "PM_ONE_MACHINE is on at the server" was never checked: do not assume the choices read any of this.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M9; RESULT_W187_1.md; RESULT_W187_3.md; RESULT_W187_4.md; `12_EXPLORATORY/connection_188/PILOTS.md`; DOCTRINE 1c.

1. Expert sheet and SPEC (~25 min). Which rows pair (same market, both prices, one quote). The miss: squared error in chance for yes/no markets, points or goals for the game. The promotion rule for a sport: how many games, what interval, and what "too early" looks like, sized from the replayed nights and past seasons' noise before any new night is scored.
2. Run and lead apart (~15 min). A new switch, default OFF, for `_default_root`; `PM_BOARD_SECOND_PRICE` alone never changes a choice (tested).
3. Late news in both (~45 min). When the NBA or hockey late pass redoes a game, the second price is redone from the same news with its own switches, after the first and in its own memory cap. If it cannot fit, the first is never at risk.
4. The race (~50 min). `price_race.py`: one line a game a night, old, new and Kalshi; one line a sport running; games with only one price are counted, never dropped silently. Called by the morning results job; a night with no second price says so.
5. Read it in one page (~20 min). A new page, `latest.md`, in plain words: closer, further or too early, by sport, and the three worst misses with the piece that caused each.
6. Replay (~30 min). Both saved nights end to end, twice: the same answer to the last digit. 20 rows by hand.
7. The key (~10 min). A dry-run key and a read key for the window; memory on the Mac.

The bar: both replayed nights score with every row paired or counted as unpaired; the late pass moves both prices from one piece of news (tested, one hockey and one NBA game); switch off, today's jobs are byte-identical; the promotion rule is in the SPEC with its size worked out. If time runs short: cut the three worst misses.

Output: RESULT_W188_1.md, SPEC with the rule, `price_race.py`, tests, both replayed pages.

Handoff (/session-end): rows paired and not, peak memory of the late second price, the promotion rule in one line a sport and the night it can first speak, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W188.2 — ACROSS: WAITING, THE SECOND LOOK

```
W188.2 - EXECUTION - MODEL: Sonnet - ~4.5 h (about 2.5 h of it is the pull, unattended)
START: scripts/new_session_worktree.sh "w188-2-second-look", cd into it, then: python3 scripts/session_start.py W188.2
SUBJECT: Waiting for our price on unders: two questions, judged once, on games this rule has never been scored on
BACKLOG: S-22, S-12, S-19
BET TEST: without our price - the rule reads only the market: does a resting NO on the under earn money per order sent, on baseball power props and on football receiving, receptions and rushing props
PURPOSE: EXECUTION. Waiting is the only arm that has paid after costs, on NBA points and threes unders. Everywhere else we looked, unders leaned the same way and too few games could say: baseball total bases +3.69c and home runs +2.71c, football receptions +2.08c and yards +1.1c to +1.4c. Asked as ten separate questions they all fell short. 1,404 baseball games were never pulled, and most of this season's football was never scored under this rule. Two questions, one look.
EXPERT: the head of cross-market execution at a trading firm; would reject a "confirmation" that mixes in the games that gave the idea, and a third question added after the first two are read.
IF IT WORKS: that sport's under gets the same forward record the NBA has, football in time for the playoffs, baseball from Opening Day. If it does not pay, waiting stays an NBA arm, those choices stay "no bet", and we stop asking.
DECIDES DIFFERENTLY: the wait arm on football receptions and yards rows and on baseball total bases and home run rows; counted on one past slate each, before and after.
TRAVELS: down to those cells' choices files · across: one line on whether "retail overpays for the over" holds in three sports · back up: the cost lessons file gets every kind, pass or fail
ASSETS: resting_choice, rest_choices, cost_in_choice
PILOT: baseball total bases unders +3.69c an order on 384 games, home runs +2.71c on 226; football receptions unders +2.08c (error 0.78) on 145 games `12_EXPLORATORY/connection_188/PILOTS.md`
CHAIN: load M2 > diagnose M10 > build M3 > calibrate M9 > judge M3
TRUTH: Kalshi settlements checked against box scores in 186.4: 0 of 392 differ; 200 more a sport before this score
METHODS: M3, M4, M9, M10. Work as the leading expert in execution research.
Inputs:
- `12_EXPLORATORY/resting_baseball_186/` (SPEC and its scripts). In git. Its raw files are gone. The order is seeded (20261229, `mlb_plan`), so rebuild it from the listing and the box scores: the first 1,043 games are the used ones.
- Kalshi's public one-minute quotes and settlements, no key: baseball 1,404 games, two kinds, at most 4 players a kind; football games from 2026-09-01 (yards) and from 2026-11-01 (receptions) to 2026-12-28. At most 20,000 calls at 4 a second, about 85 minutes, under 200 MB kept (baseball needs about 11,300, football about 5,000).
- MLB stats service box scores for the season, about 2,450 calls, 25 minutes, and nflverse player weeks, as 186.4 used them. Public.

Known limits: THE GATE FOR BASEBALL: the rebuilt order must match 2,447 games and give 186.4's sample counts on the first 1,043 (1,027 total bases, 1,026 home runs); commit the list of used games before any quote is pulled; if it does not match, baseball stops there. The old pull reads only Kalshi's `historical/` routes, turns a 404 into an empty list, and drops every game from 11-01: read historical before Kalshi's cutoff and the live route after it (`scripts/board_survey_sports_store.py` does), and count a 404 as a miss. Football: W171.4 scored some of these games at the touch with another rule; say so, do not drop them. H-PROPS-SHAPE-1 is frozen on demo fills of receptions and yards and has none: name it. September and October hold yards only, November on holds all three kinds: cut the halves inside each kind. Only the UNDER is judged; overs are written beside and not read as a result. The rule is 184.3's, unchanged: best bid + 1c, spread 2c or more, placed 240 minutes before, pulled 30 minutes before, filled only when a print trades through. Football receptions from 09-01 to 10-31 were scored by 186.4 and are out; receiving and rushing yards for 2026 were not. The frozen passing-yards tests (THIN-MARKET, H-DEPTH-PAM-6) own KXNFLPASSYDS: do not pull it. If step 1 finds any frozen test on the other football series, its games leave the sample before the pull. Total bases and home runs of one game move together, and so do a game's receptions and yards: one number a game. A power count made on listed games was twice too hopeful in 186.4: use games with an order. Python 3.11 for the score.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M9; `12_EXPLORATORY/resting_baseball_186/SPEC.md`; RESULT_W186_4.md; RESULT_W185_3.md; `12_EXPLORATORY/connection_188/PILOTS.md`; HYPOTHESIS_DOCTRINE.

1. Expert sheet, seals and SPEC (~35 min). List every frozen test that touches these series and what leaves because of it. Declare: Q1 baseball (total bases and home runs unders, one average a game), Q2 football (receptions, receiving and rushing yards unders, one average a game). Holm over two. Pass = 90% lower bound above zero after Holm and both date halves above zero. The size each can show: the auditor's figures are +2.1c to +3.3c for baseball and +1.7c to +3.7c for football; rework them from games with an order. Commit it before the first call.
2. The pull (~100 min, unattended). Football first, then baseball in the seeded order after 186.4's stop. Log refused and empty calls; a missing game is counted.
3. Checks (~20 min). Settlements, names, strikes; power restated from games with an order; a dated amendment before the score.
4. The score (~25 min). Once. Then beside it, never judged: each kind alone, the overs, at the ask, players who did not play, price ranges.
5. If it passes (~30 min). The choices file for those rows, OFF, and the declaration text for a forward record like 185.1's. No install.
6. One slate a sport (~10 min). Choices before and after.

The bar: the two questions are answered pass, fail or short by the declared rule, with the SPEC committed before the first call and nothing pooled with older games. If time runs short: cut home runs' share of the pull last-in-first-out, and say so.

Output: SPEC, RESULT_W188_2.md, the score table, lessons rows, `HYPOTHESIS_DOCTRINE.md` lines, a choices file only on a pass.

Handoff (/session-end): both verdicts with worth, error, games and halves, what left for seals, calls used, choices moved, `travelled:`, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W188.3 — DOWN: FOOTBALL THROUGH THE PLAYOFFS

```
W188.3 - DEPTH - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w188-3-nfl-playoffs", cd into it, then: python3 scripts/session_start.py W188.3
SUBJECT: Football's ratings, starters and quarterback dates rebuild themselves every week through the Super Bowl
BACKLOG: S-20, S-28
BET TEST: none
PURPOSE: DEPTH D4 (NFL). Our football price reads a ratings file somebody built by hand on 12-25. The code refuses ratings older than 9 days, so from January 3, before that Sunday's games, the margin, the passer and the starters-out term all go quiet. Week 18 is January 10 and the playoffs follow. Quarterback dates are typed by hand from Muse's list. A price that needs a person every week is one that stops.
EXPERT: the head football trader at a sportsbook; would reject a weekly job that commits a half-built file, and a date nobody published.
IF IT WORKS: ratings, passers and the list are fresh on every football day without anyone, and a broken source turns the scan red and keeps the last good file. If a piece cannot be automated for free, it is named with the day of the week it needs a hand.
DECIDES DIFFERENTLY: every football game line and player row in the second price from week 18 on, which would otherwise fall back to the market's margin; shown on one week 18 game with a stale file and a fresh one.
TRAVELS: down to every football side, total, team total, player and pair · across: one weekly rebuild that fails closed, a pattern for any sport's hand-built file (baseball needs one in March) · back up: each row says how old its ratings are
ASSETS: nfl_game_rating, nfl_who_is_out, nfl_who_starts, nfl_rested_starters, nfl_player_price
PILOT: our own margin misses by 12.73 against 13.07 for the rating it falls back from, close 12.41 `12_EXPLORATORY/nfl_rating_180/RESULT_W180_2.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M1 > judge M10
TRUTH: football results checked against final scores in Wave 183: 0 of 2,754 differ; the rebuilt file is compared with the hand-built one on week 17
METHODS: M1, M2 (engines, availability), M9, M10. Work as the leading expert in football rating models.
Inputs:
- `12_EXPLORATORY/nfl_passer_181/weekly.sh` and `weekly.py` (the hand rebuild; it already reads the wind forecast), `data/reference/nfl_game_ratings.json`, `data/reference/nfl_qb_change_dates.csv`, `scripts/nfl_injury_snapshot.py` (refreshes the who-is-out list). In git.
- `.github/workflows/nfl_event_store.yml` (a weekly job that already fails closed: copy its shape). In git.
- nflverse public releases, the history `weekly.sh` needs: about 60 files, under 250 MB, 10 minutes.
- Muse's quarterback changes, through the reader Wave 186 used for `nfl_qb_change_dates.csv`: names, dates and verdicts only.

Known limits: the history folder is outside git, so a GitHub job must fetch it each time or keep a small committed state: choose by minutes, free runners only. The window rebuilds the file once by hand before January 3; your job starts from that one. GG-2029 (OPEN): sums change with the run's hash seed: set `PYTHONHASHSEED=0`. GG-2037 (OPEN): football has no permitted live scoreboard, so nothing here may need one. Our football total is already judged and closed (180.2: 13.17 against 13.11 for a plain rating and 12.91 for the close; it adds nothing to the close), and wind over 10 mph is already in it: do not re-judge either. Only dome and cold are new. The market's total stays in the price whatever step 4 says, unless ours adds to the close. Resting starters in week 18 has its own term: do not count them twice. EXP-037 to 039 read the matchup book: do not touch it.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2; RESULT_W187_2.md; RESULT_W186_1.md; RESULT_W180_2.md; `12_EXPLORATORY/connection_188/PILOTS.md`; DOCTRINE 1c.

1. Expert sheet and SPEC (~20 min). What the rebuild needs, when each piece is public, and the age limit of every football file against every game day through the Super Bowl, in one table.
2. The weekly job (~60 min). A GitHub workflow, Tuesday and Friday: fetch, rebuild, check (all games there, ratings within a sane step of last week's, list filled), then commit only the finished file. Any failure leaves the old file and turns the scan red. Prove it by rebuilding week 17 and comparing with the file in git. The window switches it on.
3. Quarterback dates (~30 min). New changes flow from Muse's list into the dates file by the same job: a change with no published date stays out and is listed.
4. Dome and cold (~25 min). Added to the wind term, sizes from earlier seasons only, judged once against 180.2's total and the close, 90% by week. Reported; the market's total stays unless ours adds to the close.
5. One week 18 game (~15 min). Priced with a stale file and a fresh one: every price and choice before and after.

The bar: the job rebuilds week 17 to the same ratings (differences explained), refuses three kinds of broken input (tested), and no football file is past its age limit on any game day through the Super Bowl. If time runs short: cut step 4.

Output: RESULT_W188_3.md, SPEC, the workflow (off by default), the age table, tests, the before-and-after game.

Handoff (/session-end): next build times, what still needs a hand, choices moved, `travelled:`, what the window must switch on and when, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W188.4 — UP: NBA, THE STARS' REAL SHARE

```
W188.4 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w188-4-nba-stars", cd into it, then: python3 scripts/session_start.py W188.4
SUBJECT: Every NBA player's drawn average equals the price that feeds it where the team has room, and stars' big nights happen as often as they really do
BACKLOG: S-18, S-20, S-23
BET TEST: none
PURPOSE: DEPTH D4 (NBA). 187.1 gave stars their minutes back and they still score 1.20 points less in the drawn game than the price says, and 25-point nights come out at 29.0% when they happen 36.5% of the time. The window's pilot points at the cause: the draw shares out a fixed team total, and when the players' prices nearly fill it the star is cut most (1.34 short in the full case, 0.3 to 0.4 otherwise). Star overs, two-man pairs and parlays all read that tail.
EXPERT: the head of NBA player props at a sportsbook; would reject stars raised by hand, and a team whose players no longer add up to its score.
IF IT WORKS: the drawn game and the player price agree on every man, and the tails carry into pairs and parlays. If only the average can be fixed, that ships, and the tail gap is reported as the next thing to find.
DECIDES DIFFERENTLY: NBA two-leg pairs, parlays, team totals' player rows and the rest-of-game price in the second price; counted on the 12-28 slate. A single prop's side still follows the market's ladder (187.1): say so.
TRAVELS: down to every NBA player row, pair and parlay · across: one line on whether hockey's and football's draws share out a fixed total the same way, measured on one team each · back up: each row carries priced and drawn mean, so the nightly score can say which was wrong
ASSETS: nba_player_price, nba_trim_centre, nba_three_floor, nba_shot_volume, parlay_pairs
PILOT: shares solved to the price draw a 27-point star at 26.97 against 26.57 today; 25+ goes .564 to .582; a 32-point star on a full team 30.66 to 31.38 `12_EXPLORATORY/connection_188/PILOTS.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M1 > judge M10
TRUTH: NBA box scores checked against Kalshi settlements in 186.3 (14,507 of 14,661 matched) and 100 of 100 in 187.1
METHODS: M1, M2 (engines), M9, M10. Work as the leading expert in basketball simulation.
Inputs:
- `src/prediction_market_bot/nba_engine/joint.py` (`simulate_team`, `_split`), `12_EXPLORATORY/nba_live_187/` (`judge187.py`, `draw_diag.py`, `slate187.py`, and the SPEC that names the box store). In git.
- `12_EXPLORATORY/connection_188/nba_star_draw.py`, the pilot, runs in a minute. In git.
- NBA player boxes 2021-22 to 2026-27 to date, from the store 187.1 used, on the Mac. No download.

Known limits: when the players' prices plus the bench's floor add to more than the team's score, nothing can give every man his price and still add up: do not solve that game, log it, and find which input is wrong. A solved full team still leaves the star 0.6 to 1.3 short (auditor's re-run). A new switch in `JointParams`, default off; `VERSIONS["w167_5_nba_a"]` is not edited; threes follow points when `three_floor` is on, so judge threes again. 187.1 already judged this season to 12-27: this is a second look, so show games after 12-27 apart. The pilot is a made-up team; the cause is NOT confirmed on real games: do that first. If players' prices add to more than the team total, something upstream is wrong (absent men still priced, or the total too low): find which before solving anything, because solving hides it. The judge's team draws are stand-ins, and it draws margins from point differences (187.1's note). Raising the star takes points from someone: judge every man, not just stars. Form noise (`s_use` 0.283) sets the width: refit only on seasons to 2024-25. The research walk and the live forecaster differ on Jokic (19.86 against 19.40, the opponent term): explain it in one line or list it. GG-2200 (OPEN) is probably the same fault seen from the other side: the bench bucket takes the starters' share in blowouts, players add to 1.6 to 3% under their expected total, and a better shooting night barely reaches them; close it here if your fix does. GG-2083 (OPEN, ties) is not yours. Memory must not grow: 217 MB on 12 games is the number to keep. The trim is wired in three places (`joint.py`, the NBA function in `box_sources.py`, `who_plays.py`): a new switch must reach all three.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2; RESULT_W187_1.md; `12_EXPLORATORY/connection_188/PILOTS.md`; GG-2200, GG-2192; DOCTRINE 1c.

1. Expert sheet and SPEC (~20 min). Declare the two versions (average only; average and width) and the judge, before any score.
2. The cause on real games (~35 min). For 2024-25: the sum of players' prices against the drawn team total, and the star's shortfall by how full the team is. Confirm or reject the pilot in one table.
3. The average (~40 min). Shares solved so each man's drawn mean is his price, points still adding to the team's score. Same for rebounds, assists and threes if they show the same loss.
4. The width (~35 min). Stars' 20+, 25+ and 30+ against what happened; refit the form term for high-usage men only if the average alone leaves a gap.
5. Judge (~20 min; the second look at this season, said so). 2026-27 to date, box scores: squared miss on four stats, all players and stars, 90% interval by game; the tails.
6. One slate (~20 min). 12-28, bundle on: every pair, parlay and player row before and after, Jokic by hand, memory on 12 games.

The bar: stars' drawn average within 0.3 of the price in games with room, full games counted and shown apart; stars' 25+ within 3 points of what happened; no stat worse for all players; memory within 10 MB of today. If time runs short: cut the across line, not step 4, which the tail bar needs.

Output: RESULT_W188_4.md, SPEC, the cause table, the score table, tests, one slate.

Handoff (/session-end): the cause confirmed or not, stars' average and tails before and after, pairs moved, peak memory, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W188.5 — DOWN: BASEBALL, THE DRESS REHEARSAL

```
W188.5 - DEPTH - MODEL: Sonnet - ~3.5 h
START: scripts/new_session_worktree.sh "w188-5-mlb-rehearsal", cd into it, then: python3 scripts/session_start.py W188.5
SUBJECT: Baseball prices a day it has not seen, from that morning's facts, through the same path as the other three sports
BACKLOG: S-19, S-21, S-12
BET TEST: none
PURPOSE: DEPTH D4 (MLB). Two new connectors (the day's slate and a small daily file), no new model and no new kind of bet. The first real games are March 24 and our baseball engine cannot price one: the shared runner answers "idle", the slate comes from a saved file of past games, and the morning game price is not wired. Six of ten items on the March list are open, and this window ends at Wave 190. A rehearsal on one past day finds what breaks while there is still time to fix it.
EXPERT: the head of baseball at a sportsbook, on the morning of Opening Day; would reject a rehearsal that reads that day's lineup before it was posted.
IF IT WORKS: on the day we switch it on, baseball writes the same rows as the NBA, NFL and NHL: winner, run line, total, hitters, strikeouts. If a piece cannot work from the server, it is named with the free route that could replace it.
DECIDES DIFFERENTLY: the 15 baseball shadow cells, from the first spring game the window switches on; today shown as every row and choice of the rehearsal day against "idle".
TRAVELS: down to every baseball cell · across: the same saved-game format, settle job and morning score as the other sports, no baseball-only path · back up: baseball rows can settle and file lessons like the rest, proved in a temporary folder
ASSETS: mlb_game_price, mlb_expected_lineup, results_back
PILOT: the expected lineup names 7.41 of 9 hitters against 9 of 9 once posted; the morning runner is built and never timed on the server `12_EXPLORATORY/mlb_181/RESULT_W181_8.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M1 > judge M10
TRUTH: 2026 baseball settlements checked against box scores in 186.4: 0 of 199 differ; the rehearsal's rows against that day's box scores, 20 by hand
METHODS: M1, M2 (engines), M10. Work as the leading expert in getting a model into production.
Inputs:
- `scripts/run_mlb_challenger_2027.py` (`price`, `morning`, `posted`), `src/prediction_market_bot/mlb_engine/`, `src/prediction_market_bot/board_draws/producers.py` (`produce_mlb`), `src/prediction_market_bot/mlb_engine/board_draws_v1.py` (`emit_game_draws`). In git.
- `12_EXPLORATORY/mlb_181/RESULT_W181_8.md` (the March list), `12_EXPLORATORY/mlb_180/` (the saved schedule). In git.
- `~/mlb_store/tables` on the Mac, read only: never written, moved or deleted.
- MLB's stats service, public: one day's schedule, probable starters and lineups, about 40 calls. Single dates only: the server gets a 406 on ranges (GG-470).

Known limits: today's code reads the slate and the lineups from the store, which holds the answer: the rehearsal's inputs must be cut at 14:30Z of the chosen day, and a test must fail if anything later is read. The engine's tables come from about 9 GB of raw pitches that will never fit the server: what goes there is a small daily file (ratings, rates, rosters), so say its size and who builds it. MLB's data terms are marked "not read" in `02_ARCHITECTURE_DESIGN/DATA_SOURCES.toml`: read them, quote nothing, write one line on what they allow; if they do not allow our use, stop and say so. The as-played option in `board_draws_v1.py` (`lineup_source="as_played"`) is a backtest shortcut and must not be used here. Baseball strikes: use `floor_strike`. Our engine does not beat 2026 prices and this block does not try. EXP-MLBCH27 is a draft: do not freeze or edit it. Rehearsal prices are never scored against Kalshi's, and nothing from the rehearsal enters the real lessons files or ledger: it is a test of the path, not of the price. `SPORTS` in `scripts/run_board_engines.py` has no baseball and belongs to 188.1: leave it, the window adds it when baseball starts.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2; RESULT_W181_8.md; RESULT_W180_4.md; GG-470; DOCTRINE 1c.

1. Data terms first (~5 min): read MLB's, write the line, stop if they forbid our use. Then expert sheet and SPEC (~20 min). Pick one September 2026 day with 12 or more games by a stated rule. List every input, when it was public, and where it comes from today.
2. The slate (~30 min). Any future or past date from the stats service: games, day or night, park, probable starters, posted lineups when there are any.
3. The daily file (~45 min). Team ratings, starter change, hitter rates and rosters as of a morning, small enough for the server; the builder runs off it.
4. The morning price (~40 min). `produce_mlb` gives one saved game like the other sports': winner, run line and totals through version 1's equations, hitters and strikeouts on the expected lineup; `posted` redoes it when the lineup lands.
5. The rehearsal (~40 min). That day end to end: 14:30Z morning price, lineup re-price, rows, choices, settle into a temporary folder; the lessons step runs on made-up outcomes. Memory and time at each step.
6. The March list, rewritten (~10 min). Done, open, date, owner, and the one install that will need Earl.

The bar: every game that day prices at both times with nothing read from after its cut (tested by planting a later file); rows settle through the shared job; peak under 270 MB and under 10 minutes for 15 games. If time runs short: cut strikeouts, then the lineup re-price, and name them.

Output: RESULT_W188_5.md, SPEC, the daily file and its builder, tests, the rehearsal's page, the March list.

Handoff (/session-end): games and rows priced, what broke, memory and time, the terms line, the March list, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

## ✅ Wave 187, closed 2026-12-30 (landed as #987; every switch off; nothing bets differently yet)

| Block | Result | Changed tonight's answers? |
|---|---|---|
| 187.1 | NBA points miss 35.18 to 34.11 squared; a 12-game night fits (217 MB on a Mac). Stars still draw 1.20 low and 25+ nights come out 29.0% against 36.5%: bar missed there. Threes no longer high | no: `PM_NBA_TRIM_CENTRE`, `PM_NBA_THREE_FLOOR`, `PM_PROP_TIE_TOL` off |
| 187.2 | Football's who-is-out list filled for 240 of 240 games; the named passer takes the throws. Margin 12.956 to 12.907, not proven | no: `PM_NFL_WHO_IS_OUT`, `PM_NFL_NAMED_PASSER` in the second price only |
| 187.3 | Lineups and goalies reach the repo in minutes, not hours. A hockey pass re-prices once the goalie is known. What a goalie is worth on results: not clear | not yet: `nhl_late_reprice_install` approved 12-30 11:48 PT, goes in when the server's budget is green |
| 187.4 | 24 game-line cells can learn from last night. A bad line is not switched off fast enough: that bar failed | no: `PM_FRESH_WORTH` off |

**Held by the window:** `nhl_late_reprice_install` (approved, after the 12-31 15:32Z scorer run) · the second price, sport by sport, hockey and football first (`PM_BOARD_SECOND_PRICE=nhl,nfl`), the NBA after its server read · `PM_NFL_PLAYOFF_INPUTS=on` as a GitHub repository variable before Wild Card weekend · football's ratings file, rebuilt by hand before 01-03 00:00Z, until 188.3 automates it.

## ✅ Wave 186, closed 2026-12-30 (landed as #979; every switch off; nothing bets differently yet)

| Block | Result | Changed tonight's answers? |
|---|---|---|
| 186.1 | Football knows a new quarterback from the day it is public: 524 change games miss by 13.74 instead of 13.98 (close 13.30), clear of chance. The date does the work, not the fitted size. All 13 of last season's playoff games price | no: `PM_NFL_QB_KNOWN`, `PM_NFL_PLAYOFF_INPUTS` in the second price only |
| 186.2 | "Out last game" does not help hockey's price: that hypothesis is closed (parked for R&D) and absences stay "unknown". Player pairs are allowed again. No scheduled run ever has the day's goalie (0 of 9 at 14:30Z, 6 of 6 at 22:30Z) | no: `PM_NHL_SOURCE_STAMP`, `PM_NHL_ENDGAME` off |
| 186.3 | The new form rule for stars missed its bar. It found the real fault: the blowout trim takes about 1.5 points off a star. And a player prop's side never reads our engine | no: `PM_NBA_SETTLED_FORM` off |
| 186.4 | Waiting on baseball props: 0 of 10 pass, 4 fail, 6 short of games. Closest is total bases unders, +3.69c on 384 games. This season's football: 0 of 2 | no: lessons only |

**Held by the window:** `resting_forward_install` with `PM_RESTING_ARM` (put to Earl 12-30) · the second price: hockey fits (peak 209 MB, 328 of 328 markets), football's dry run next, the NBA waits for 187.1 · `PM_NFL_PLAYOFF_INPUTS=on` as a GitHub repository variable before Wild Card weekend, and the weekly quarterback file · total bases unders on the 1,404 baseball games never priced, written down first, before Opening Day.

## ✅ Wave 185, closed 2026-12-29 (landed as #973; every switch off; nothing bets differently yet)

| Block | Result | Changed tonight's answers? |
|---|---|---|
| 185.1 | The resting NO on NBA points and threes has a forward record ready: declared before the game, scored on real trades the morning after. Rehearsal: 124 declared, 124 scored, 0 differ. Judged at 92 game nights | no: `PM_RESTING_ARM` off, `resting_forward_install` not installed |
| 185.2 | Our price adds 0.00c to where we wait; the simple rule ships as a choices file. Overs do not pay | no: same answer on 133 of 133 markets |
| 185.3 | The same rule on ten more kinds of bet, both sides: 0 pass, 13 fail, 7 short of games. Closest: football receptions unders +2.08c (145 games, 169 needed) | no: lessons only |
| 185.4 | One NBA price with the better game and the better players: points squared miss 47.77 to 41.18, rebounds and assists better. A star's cold week is overread (Jokic 18.4 expected, scored 32): 186.3. Lost Kalshi series now retried and alarmed | no: every row still no bet; second price off |
| 185.5 | A worth in the trees can now move with results, at most 1c a week, with its own running count to switch an arm off; reaches 23 cells | no: `PM_FRESH_WORTH` off |

**Held by the window:** `PM_RESTING_ARM` with `resting_forward_install` (an install: to Earl when the server read says it can go live the same day) · `bundle_nba_dry` · `PM_FRESH_WORTH` stays off while 185.1 needs its games · game lines do not learn yet (185.5).

## ✅ Wave 184, closed 2026-12-28 (landed as #967; every switch off; nothing bets differently yet)

| Block | Came back | Re-run by the window |
|---|---|---|
| 184.1 Second copy | Copier, restore and alarms with their own source, proven on made-up data. **No real record is copied yet**: the first pull is the window's, and the Mac had 19 GB free | file read only |
| 184.2 Switch on | One bundle a sport, old price beside new, one file turns it on. NBA total miss 18.895 to 18.321 with no injury report. Server memory not measured | file read only |
| 184.3 Waiting | **First arm that pays:** resting a bid on NBA points and threes unders, +2.00c and +2.54c an order at exactly four hours out | rebuilt from nothing, exact; at the minute the server can act, +1.88c on both together (error 0.60) |
| 184.4 Player rate | Points error in the shared game 47.20 to 40.81, mostly our better player price reaching the board; recent form and opponent add on points only | file read only |
| 184.5 Parlays | On the same tickets the legs' market prices beat our simulated game; links add nothing visible; no kind pays clearly after fees | file read only |

## ✅ Wave 183, closed 2026-12-26 (landed as #961; every switch off; **no decision changed**)

| Block | Came back | Re-run by the window |
|---|---|---|
| 183.1 Down | NBA points and rebounds, football rushing, passing yards and passing touchdowns more accurate held out | file read only |
| 183.2 Game lines | 33 cells have shared choices; 0 of 200 answer to our price; NBA and football all "no bet" | picks counted, yes |
| 183.3 Props, parlays | 24 cells have choices, none picks a bet; parlays priced from the legs' market prices are close, ours was 11 cents low | file read only |
| 183.4 Results | 4,787 rows settled. First server run crashed, fixed by the window, then 104 lessons from 9 games | run on the server, yes |
| 183.5 One budget | Bar missed: worse on bad nights than today | file read only |
| 183.6 Costs | 1,011 cost and fill lessons; nothing live reads them | loads, yes |

**What it means:** the pipes fit. At the typical choice the best arm loses about 1.4 cents after costs, so better joining alone moves nothing: price and cost of entry are next.

## ✅ Wave 182, closed 2026-12-26 (landed as #954; nothing new is switched on by the merge)

| Block | Came back | Re-run by the window |
|---|---|---|
| 182.1 NBA props | A season of real quotes (13,665). **Kalshi is still ahead of our price; 80% of the miss is how much a player does per minute, not how long he plays.** Threes and star-out are the two small gains | file read only |
| 182.2 NBA terms | Did not help: margin and total both slightly worse. It named the month and team where we miss | file read only |
| 182.3 NFL | Links between players right on 8 of 8. Football can price the board from our own number beside the market's | file read only |
| 182.4 NHL | The last five minutes by score makes goal spreads better. Star assists not clearly | file read only |
| 182.5 Parlays | Pairs beat multiplying in all three sports (NFL 8, NBA 4, NHL 4). Nightly log built, not installed | file read only |
| 182.6 Server room | A low-memory way to run the board, built and off. Not measured on the server | file read only |
| 182.7 NBA total | **Our first total to pass: misses by 18.31 points against 18.48 on 3,642 games.** Finished on the Mac at 21:51 PT; the terminal closed before it pushed, the window pushed it (#953) | yes, exact (18.312 v 18.479) |

**What it means:** the parts got better and none of them reaches a decision. That is Wave 183.

## ✅ Wave 181, closed 2026-12-25 (landed as #946; nothing new is switched on by the merge)

| Block | Came back | Re-run by the window |
|---|---|---|
| 181.1 NBA, second half | **A morning price that needs no injury report, clearly better than what runs** (13.58 v 13.90 points on 3,642 games). 543 of 546 prop quotes priced, 403 before. From February: better with player worth in, on a plain 95% only. Late-season minutes add nothing | saved results read, not re-run |
| 181.2 NFL quarterbacks | **Starter named wrong 6.8% of the time, 12.2% today.** The margin barely moved (12.73 to 12.68): most of the gap is not the name. Passing yards not clear | yes, exact |
| 181.3 NHL | Rookies were priced too high, fixed. **Points still 3.4c from Kalshi.** Stars are short on assists. Two legs can be priced for the pairs that passed | file read only |
| 181.4 Compound splits | **No branches from this.** NBA could not be judged, NFL's pass does not hold up. Facts stay in the price one at a time | file read only |
| 181.5 Last hours | Second and third look built and replayed for NBA (football and hockey not replayed). Waits on an install | file read only |
| 181.6 Parlays | 12 of the 20 most bought pairs priced. Three and four legs unproven. Buyers pay about our price, then the fee. **Our simulated games link receivers wrongly** (GG-2189) | file read only |
| 181.7 News | Four broken links: old goalie folder, lineups reach one path, football inactives late, copy job 2 to 6 times a day | file read only |
| 181.8 Baseball | 7.41 of 9 starters named against 6.82. Morning price works. New hit rates missed their bar | lineups yes, exact |

**What it means:** two clear gains (the NBA morning price, baseball's expected lineup), one honest no (compound splits), and the plumbing between news and price is now known link by link. No bet passed anything.

## ✅ Wave 180, closed 2026-12-25 (landed as #937; everything OFF or logging only)

| Block | Came back | Re-run by the window |
|---|---|---|
| 180.1 NBA, game and players | **Player price passes on 3 of 4 stats** (points, rebounds, assists; threes do not): 12.4c to 10.0c from Kalshi on 1,464 quotes. **Team side: 3.78 to 3.47 points from Kalshi, not proven** (-0.54 [-1.13, +0.04]); weight 0 | team side yes, exact; the season left out of the fit also points the right way (-1.22). Players: file read only |
| 180.2 Our football number | **Misses margins by 12.73**; today's rating 13.07, the closing line 12.41. Passes on margin, not on totals. Same quarterbacks: 12.07 against 11.96. **After a quarterback change: 14.84 against 13.90. That is the gap** | yes, exact |
| 180.3 Football simulation | 3-point wins 9.5% to 14.0% (life 14.8%) by a fitted correction; the play rules did not get there. Catches better, carries 0.4% worse. Totals under 40 still need 179.4's patch | real rates yes; the rest file read only |
| 180.4 Baseball | Hitters 3 points too high to 1; **misses its bar**, and a plain level shift does as well. Home field in. Ballparks: totals .96 to .87 runs from Kalshi. Priced a slate end to end. **No feed of lineups and starters before the game, so it cannot log a forward row yet** | file read only |
| 180.5 Hockey players | **All four measures better.** Goals 3.6c to 1.7c from Kalshi and level on results; points 5.1c to 3.4c, still behind. Cause: every skater shrunk to one league average | no: no rows saved |
| 180.6 The whole board | One decision path for football, NBA and hockey, lines and props. 10 cells turned on (the block allowed up to 17). Facts are empty on the server until `PM_BOARD_FACTS` is on. Nothing has run on the server yet | no |

**What it means:** four of the five models got closer to life. Three things now stand between them and a bet: the better prices are switched off, nothing on the board carries its facts, and no leaf has been earned on the new prices. **Window's error:** block 180.3 said our draws do not link a quarterback to his receivers (.03); they do, too strongly (.41 to .50 against .36). The .03 was the parlay layer.

## ✅ Wave 179, closed 2026-12-25 (landed as #930; everything OFF)

| Block | Came back | Re-run by the window |
|---|---|---|
| 179.1 NBA game price | **4.60 to 3.78 points from Kalshi.** Form + stakes + back-to-back pass (-4.04 [-5.74, -2.39]); totals pass (-15.5); server and test numbers now agree | yes, exact |
| 179.2 NBA players | Label leak closed (0 to 68 matchup filters a row). Tonight's minutes and opponent earned on props; player type and crew did not. Order job moved to :42 (561 of 778 games were missed at :47) | no: the box score store run was not repeated |
| 179.3 Hockey | **0.388 to 0.354 goals.** Form + absences pass 4 of 4 seasons. The price faded because the league got even. Winners now score level with Kalshi (.6796 v .6819, not beyond chance) | yes, on regulation goals: -.067 [-.106, -.030] |
| 179.4 Football | Playoff games now price (every one would have failed). Totals under 40 too narrow, patch built. Found: 3-point wins 9.5% on our board, 14.8% in life (GG-2185). Week 18 hooks in | no: result files read only |
| 179.5 Baseball | **The under-lean was base-running** (about 0.9 runs). 0.60 to 0.44 runs on margin, 1.30 to 0.96 on totals. Missing: home field, ballpark | yes: run levels and home wins |
| 179.6 Football players | Model better on 7 of 8 stats held out; receptions .77 to .55 from Kalshi. The simulated game keeps only part of it: 2 of 4, **bar not met**, stays OFF | yes: catches, yards, carries, touchdowns |

**What it means:** in all three team prices the largest thing left is the same teams missed night after night. Wave 180 starts there. **Waiting on Earl:** the switch list (Needs your decision).

## ✅ Wave 178, closed 2026-12-24 (landed as #923)

| Block | Came back |
|---|---|
| 178.1 team form | **Works.** Margin squared error -2.11 [-3.65, -0.64]; totals -16.5. Built, OFF |
| 178.2 season stakes | Just missed alone (-2.23 [-4.67, +0.007]); helps in the joint fit. No team flips before about 2027-02-12 |
| 178.3 player value | No gain alone (+0.24). The switch that drops traded players from props is built, OFF |
| 178.4 join, late pass, nightly score | Built, OFF. Server total runs 1.9 points under the tested one; memory on Linux not measured |
| 178.5 hockey absences | Winner too small to prove (-.0009); totals pass (-.0018 [-.0032, -.0003]). Form helps hockey margins: a side finding, now 179.3 |
| 178.6 football last week | Passes in Week 18, nothing in Week 17. Built, two hooks not wired (179.4) |

**Joined by the window** (`12_EXPLORATORY/nba_season_shifts/JOINT_FIT.md`): form + stakes + value pass together, -2.22 [-3.84, -0.69]. **What went wrong:** one subject was split over four terminals; the answer existed only after the window added them up. Wave 179 is cut one subject per terminal.

## ✅ Wave 177, closed 2026-12-24 (landed as #916)

| Block | Came back |
|---|---|
| 177.1 who is playing | **Works.** Spread Brier -.0067 and team total -.0025 against today's engine on 1,130 unseen games; the window reproduced it. OFF until the box run (178.4) |
| 177.2 one reason score | Failed held out (-4.0c, wrong way round). Hypothesis closed (W177.2, parked for R&D); reasons are written on rows, no arm changes |
| 177.3 exits | Hold for every kind of bet: no exit rule beats betting less. Exit manager and exact close built, OFF |
| 177.4 paper size | Loses less than flat, still loses: the $1 floor on unproven picks is the loss. OFF |
| 177.5 live price | Knowing the five on the floor did not improve the price. Recorder and installer ready, waiting for Earl by name |
| 177.6 shot matchup | Rebounds a little better (-.013), points and threes no change. OFF |

**The joined run** (`12_EXPLORATORY/nba_joined_run/README.md`): who is playing closes about 40% of the engine's gap to Kalshi. The rest opens in February, when the engine stops recognising teams. That is Wave 178.

## ✅ Wave 176, closed 2026-12-24 (landed as #908)

| Block | Result |
|---|---|
| 176.1 | One Kalshi live reader for NFL, NBA, NHL; period scores match on 60 of 60 finished games. NFL source and NBA recorder built, OFF. Speed of the feed not shown |
| 176.2 | The NBA engine prices the rest of a game, halves and quarters; beats the plain walk at all five checkpoints on 1,321 unseen games; not ahead of Kalshi's price |
| 176.3 | Any ten players get a value; better than team averages on unseen possessions, small. The in-game bet on it: hypothesis closed (T4-LINEUP, parked for R&D) |
| 176.4 | Who takes a missing star's points: error 40.4 against 45.8 for the old rule. Price test underpowered (H-PROPS-OUT-1, parked for R&D); can be rerun, the reports it lacked are in git |
| 176.5 | Scorer bid stays OFF: filled bids lose, unfilled ones ran up; no pull rule helped |
| 176.6 | One permit for every routed order, default off; the scorer stream was connected at the landing. Two older paths are outside it (GG-2171) |

## ✅ Wave 175, closed 2026-12-23 (landed as #896 and #899)

| Block | Result |
|---|---|
| 175.1 | NFL player props run from price to settled row: 6,144 rows from one saved slate on a Mac. Our touchdown price is worse than the market's (log loss +.0305), so the arm is no bet. 12 cells move to SHADOW when the box writes its first rows. |
| 175.2 | NHL player price fixed: goals +0.08c, points -1.05c from the mid (bar 1.5c). Nine cells registered (171 to 180). Switch OFF; next NHL slate 12-27. |
| 175.3 | Three jobs shrunk (719 to 149 MB, 235 to 155, about 31 saved); **bar not met**, evenings still under 280 MB. "What fits, by hour" table: `MEMORY_FIT_W175_3.md`. |
| 175.4 | Resting scorer bid built, OFF. Worst place -0.5c [-5.3, +4.4], best +2.4c [-1.2, +6.0]: not answered. Next: 176.5. Not asked for install yet. |
| 175.5 | PAM and Muse leaves on props rows: none separates on 2,016 scorer rows; "who is out" not scored. Next: 176.4. |

## ✅ Wave 174, closed 2026-12-23 (landed as #891 and #895; 174.3 with this commit)

| Block | Result |
|---|---|
| 174.1 | Twelve wide leaves on 2,725 NBA, MLB and NFL games: none pays at the ask, at a resting price or at the mid. It could miss 2c. The evidence gate is built, wired to nothing. |
| 174.2 | Buying scorers at the ask: -1.75c [-3.13, -0.37], hypothesis closed, parked for R&D. At the mid +1.48c [+0.10, +2.86]; best between 10c and 20c. Next: 175.4. |
| 174.3 | Selling whole first-scorer boards: last in line +10.5c a dollar [-35, +52], not shown. Boards can pay more than $1 (did-not-play settles at a price). |
| 174.4 | Resting seller in live NHL overs: judge +6.1c, fit -15.7c, both -4.9c [-13.2, +3.0]. Not shown; parked. |
| 174.5 | NFL player props first: about $5.6M a day, 12 cells, no runner. NHL props now price (OFF). 18 cells off the plan. Next: 175.1, 175.2. |
| 174.6 | Seven folders brought up to date; superseded pages bannered; two dead switches marked. |

**Same day, outside the wave:** NBA and NHL map demo orders stopped, H-EXEC-4 parked, H-POOLED-1 counts hockey and its Look 1 read (-4.35c, continues), the wave auditor back on.

## Needs your decision

> **Approved 2026-12-30 08:10 PT ("Yes I approve"):** `resting_forward_install` with `PM_RESTING_ARM`, `server_backup_install` (after the $0 budget check), and the four Mac removals (16.7 GB). Nothing is open.
>
> `resting_forward_install`: The one arm that paid on a past season (waiting on NBA points and threes unders, +1.88c an order) starts its forward record: it writes each order down before the game and scores it on real trades the next morning. No order is sent, Kelly 0, no money. Peak 51 MB on a Mac. Each day without it is a night the test does not count (92 needed). A yes also turns on `PM_RESTING_ARM`, which only writes the rows.
>
> **Before that, nothing else was open.** Four switches from Wave 181 were put to Earl too early on 12-25 and withdrawn (15:54 PT: "Stop bringing me shit for approvals if the sequencing doesn't make sense for the deployment of them"). The window holds each until it can go live the same day:
> - `board_near_start_install`: after 182.6 lands (it rewrites that runner's memory) and the server read clears; football and hockey replayed first.
> - `PM_NBA_NO_REPORT_PRICE`: after 182.2 lands (it refits the same weights). One change, not two.
> - Muse "out" rows as NBA injury news: after the news copy job is on and seen working, and the reader is built.
> - `PM_NFL_AVAILABILITY`: after inactives reach the server before kickoff (181.7: today they usually arrive after it) and 182.6 makes room.

> **Ruled 2026-12-25 11:13 PT: "Yes to both"** (the window proposed item 0 as one question and items 1 to 5 as the other; he approved). Logging only: no orders, Kelly 0. Memory first, one at a time; a switch counts as on only when a server read shows it used on a row.
> 0. `nba_late_reprice_install` (an install, so by name): prices each NBA game again when its injury report changes, 9 AM to 7 PM Pacific. Without it the better NBA price you approved is not used at all, because both daily runs come before the first report. The window reads memory first (Mac 46 MB for the pricing step; server not measured).
> 1. `PM_NBA_PROPS_V2`: the better NBA player price, logged beside today's.
> 2. `PM_NHL_PLAYER_DRAWS` with `PM_NHL_PLAYER_USAGE`: hockey player props start logging, on the better price.
> 3. `PM_NFL_PLAYER_USAGE` with `PM_NFL_SIM_V4`: better football players and the right winning margins.
> 4. `PM_NFL_GAME_RATING`: our own football number stamped beside the market's.
> 5. `PM_BOARD_FACTS` with `PM_PROPS_CONTEXT`: every row carries its facts (today they are empty).

> **Ruled 2026-12-25 02:06 PT: "And yes -- proceed with recommendations."** The window proposed, he approved. All fake money or logging only.
> 1. `props_arm_orders_install` (:47 to :42): approved. INSTALLED 13:58Z (first try 10:09Z refused by Hard Rule 14, GG-2187, fixed since).
> 2. **Better NBA price** (`PM_NBA_WHO_PLAYS`, `PM_NBA_SEASON_SHIFTS`): ON from the 14:30Z run, **but not used yet**: no injury report existed at either run (181.1 step 1b, and item 0 above). Memory peak 238 MB of 300. No orders follow it.
> 3. **Better hockey price** (`PM_NHL_TEAM_FORM`): ON from the 14:30Z run. Memory peak 172 MB. No orders follow it.

> **Ruled 2026-12-23 09:12 PT: "Yes count hockey."** H-POOLED-1 Amendment 1, written before any look (GG-2169). Look 1 READ 2026-12-23 (due since 12-22 10:00Z once hockey counted, Amendment 1): -0.0435 net per contract [-0.0866, -0.0014], 118 games, z -1.70 against 4.23, not crossed, UNDECIDED, the test continues; Look 2 at 235 games (`looks/LOOK_1.json`).

> **Ruled 2026-12-23 10:00 PT: "Yes proceed with recommendations."** NBA and NHL map demo orders stopped (`PM_MAP_ORDERS_OFF=nhl,nba`); H-EXEC-4 parked, undecided.

> **Ruled 2026-12-23 11:05 PT: "Yes proceed with the install."** `board_engines_install`: the 07:05Z and 14:30Z lines, judged on free memory in the hours they run; 11:00Z is held until 175.3. Rows only, no orders, Kelly 0. **Installed 20:19Z** (box readback), after the leftover `.env.bak_w153_5` was compared (11 of 11 settings match) and deleted on his 12:00 PT approval; it had kept the health check RED and refused the install at 19:16Z. First run 12-24 07:05Z: rows not yet seen.

Ruled 2026-12-22 14:25 PT (operator: "Proceed with recommendations for those tactical matters that require operating decisions"), as recommended:

1. **WITHDRAWN 2026-12-24 (the window's proposal, never his words):** main-line engine depth paused for Waves 171-180, only for work whose sole goal is to beat the mid. Engines keep running, frozen tests keep running, PAM and factor splits continue. DOCTRINE §7.
2. **Combo work before trade tape** for box memory and disk.
3. **`archive_dense_install` shelved.** Both approvals below stand unused; it is not run.
4. **Earned NFL spread leaf's closing line** is the last archived mid before kickoff (`12_EXPLORATORY/earned_leaf/AMENDMENT_2026-12-22_CLV_CLOSE.md`).
5. **Hard Rule 9** reworded to match ADR-0068.
6. **The stale Mac checkout (GG-2054)** is the window's to move; nothing is deleted.
7. SW-11's 04:10Z scheduled task is switched off; SW-12 runs its box reads.

**Coming, nothing to decide now:** if selling combos survives 171.2 and its forward test, whether to build a G6 path for a very small real quoting test.

**Housekeeping:** Muse's GitHub token (`muse-archive`) expires about 2026-12-30; Earl renews it.

**Standing approvals not yet run (verbatim):**

> **APPROVED 2026-12-21 21:09 PT (operator: "Yes I approve"):** `archive_dense_install`, run by the window only after 169.5 shows that disk
> use and request rate fit the install's gates (disk under 80% after 30 days, request rate under half the documented limit).

> **APPROVED 2026-12-21 18:36 PT (operator: "Yes I approve the install"):** `board_engines_install` (168.1), demo only, kelly 0. The window
> runs it after 168.1 lands, with its memory numbers clearing the evening gate.

> **APPROVED 2026-12-21 16:56 PT (operator: "Yes I approve the two installs."):** `engine_arm_orders_install` (167.1) and
> `props_shape_orders_install` (167.2), demo only, kelly 0. The window runs each after its block lands, with the PREREG frozen and memory green.

> **Approved 12-04 11:04 PT (operator: "Yes approved"):** `nfl_combo_shadow_install` (NFL same-game combos T1-T3, pot of gold; W142.1;
> SW-10 D7). Not filed yet: the disk gate (GG-2049) refuses installs today. The window files it once, after 143.5 merges and a fresh
> disk_read shows the gate's projection within 80%, and reports the result.

> **APPROVED BY NAME 2026-11-25 20:42 PT (approval stands, 0 of 5 installed; 12-01 GREEN read failed on two new peaks, W137.4 fixes them):** `props_arm_orders_install` · `nhl_inplay_install` · `data_offload_install` (accepts MoneyPuck's terms) · `archive_dense_install` · `mlb_board_install` (must run by 2027-03-18).
> *(SW-12 12-22: of these five, `props_arm_orders_install` and `nhl_inplay_install` are installed; `data_offload_install`, `archive_dense_install` and `mlb_board_install` were refused by the disk gate 12-04.)*

---

## DO NOT — standing

- **Never bypass, disable, or work around a permission control.** Record the exact command and the exact refusal text, then hand back. An approval authorizes a CHANGE, never a bypass.
- **Submit no order against the production Kalshi account or with real funds. Demo only, always.**
- Touch sizing or any `kelly_fraction` without an ADR, including T1.
- Push code to main while an MLB game is live (until GG-432 is decided).
- Promote `assert_ledger_invariants.py` to `--strict`.
- Repair or backfill a DERIVED field without establishing provenance first (GG-228).
- Land red work to clear a backlog.
- Relabel a pre-registered verdict, or change a pre-registered parameter, after seeing results.
- Recommend against a sport, band or market family on one finding.
- Modify or re-time an existing price-capture window. Additive sibling writers only.
- Rotate, truncate or clear a VPS log or journal.
- Restart a production service without a scoped, written authorization. Do not hand-pull on the VPS.
- Add or edit a cron entry without explicit operator authorization.
- Pre-assign T-/GG-/ADR- numbers. Claim at run time; verify uniqueness across `git log --all`.
- Report a live fix RESOLVED without proving the RUNNING process contains it.
- Manufacture a position, a row, a cohort member, a price, a fill, or a final score.
- Delete, truncate or rewrite a live pool file. Work on copies.
- Weaken a predicate, or widen an allowlist without citation, to raise a count.
- Modify `p_hits_gte_threshold` — 1,694 rows' provenance citation rests on its source hash.

