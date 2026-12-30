# Active queue — the only prompt file to read

> **Wave 183 is landed (#961). No wave is out.**
> **Building is frozen (Earl 12-25 17:49 PT).** From 183 we only join what we own: the shared game, the quant, the trees, the fills, in all four sports. Finished = the bot decides differently. DOCTRINE 7; today's count: `02_ARCHITECTURE_DESIGN/CONNECTION_MAP.md`.
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
> **What we have already built, on or off, and which sport lacks what: `02_ARCHITECTURE_DESIGN/ASSET_BOARD.md`** (also "The board" on the Visual Dashboard).
> **What Earl asked for and where it stands: `04_EXECUTION/EARLS_LIST.md`** · Standing operator directives: `04_EXECUTION/OPERATOR_DIRECTIVES.md` · doctrine: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.

## SW-12 goals (set 12-22; the window finishes at about Wave 190, operator 18:03 PT)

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
| **Decide** | 188-190 | the real-money page, MLB drafts, audit and handoff |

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
- Never touch a folder with w184 or w185 in its name: terminals are working there. Never touch the main folder's checked-out branch.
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
   (`git --no-optional-locks status --porcelain --ignored`, caches excepted), verdict. w184/w185 folders: one row, FAIL, run no git command inside.
   Git does NOT protect ignored files on removal, so this check is the only guard: any `??` or `!!` line that is not a cache is FAIL.
   PASS = commit on GitHub, no leftovers, not in use, nothing points at it, not w184/w185. Anything else = FAIL with the reason.
8. For each FAIL with leftover files (never w184/w185): pack those files with a manifest, upload to release `copy-leftovers`, prove them as in step 4. It stays FAIL.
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

## ▶ NOW — WAVE 185 · SW-12 · five blocks, 185.1-185.5: the first arm that pays goes to work

**What this wave is.** Wave 184 found the first arm that pays after costs on data we could test it on: on NBA points and threes, resting a bid on the under one cent inside the spread, four hours out, instead of paying the ask. +2.00c and +2.54c an order; the window rebuilt the replay from nothing and got the same two numbers. At the minute our server can really act (it looks once an hour, 243 to 291 minutes out) it is +1.88c on the two together, error 0.60. Every tree has said "no bet" since 183 because taking costs more than anything we know. This wave gives waiting to the trees, at the minute our server can really act, lets our own price say where, tries it in every sport and market we already have, prices it with our best NBA player number, and sends each night's fills and results back to it. It joins what we own (DOCTRINE 1c, 7); nothing here is a new model.

| Block | Link | Today, measured | After |
|---|---|---|---|
| 185.1 | **Across:** waiting becomes an arm the NBA prop cells can pick, and is tested on new games | passed on one season already read; reaches no row on the server | the four NBA prop cells at T2 answer "rest here at this price" in shadow (points and threes judged), each night scored on real trades |
| 185.2 | **Down:** our price decides which waits | 0 of 91 cells decide on the shared game; at the real minute rebounds made +1.82c where our price is under the middle and +0.41c where it is over, not clear | a yes or no on whether our own price should steer a bet, and the tree if yes |
| 185.3 | **Across:** football, hockey, and NBA game lines | never tested there with this rule; scorer bids on the YES side lost half a cent a fill (175.4, 176.5) | each kind of bet has its own answer from a past season, or says it is short of games |
| 185.4 | **Down:** the better NBA player and the better NBA game, run as one | two passed gains never run together; the player gain is not in the switch file; the board can lose a whole series when Kalshi says slow down | one NBA price with both, end to end, read by the choices |
| 185.5 | **Back up:** every night's fills and results move the numbers the trees read | the worth in every choices file is frozen the day it is written; 0 of 5 order streams change a tree | settled shadow rows change tomorrow's answer, inside bounds that stop a bad week from flipping it |

**What it moves:** EXECUTION (185.1, 185.3, 185.5), DEPTH (185.2, 185.4). **What it leaves out, on purpose:** parlays (184.5: market legs price them best and no kind returned anything clear after fees; the log that would teach us more needs an install, put to Earl on its own); the second copy (built in 184.1, its first pull is the window's); baseball.
**Pushback:** (1) One season, read twice. The replay can be right and next month still be zero, so nothing here is called proven until new games say so; 185.1 states how many nights that takes. (2) The fills are the worse bets: unfilled orders would have made more. A real bid also moves the price, and nobody can replay that. (3) The demo market has almost no real NBA prop buyers (655 skips for an empty book), so demo fills would teach us nothing: 185.1 scores against real trades and sends no order. (4) Resting on about 33 props a night is one opinion: over-buyers cross a wide spread and pay us for waiting. On points the market's middle itself is fair (off by 0.09c); on threes it leans 1.7c to the over. The window's replay says the nights behave (worst of 183: -$6.00 at $1 a contract, average +$0.72, 39% lose; at exactly 240 minutes), and 185.1 must check it again on new nights.
**Connector:** all five. At landing the window switches the shadow arm on in the NBA, shows Earl one real night with every answer that changed, and turns on the second price where the server has room.
**Directives:** D-01, D-04, D-08, D-28, D-34 to D-40.
**Earl's list:** EL-09 (we wait for the people buying overs off their phones: 185.1 to 185.3), EL-10 (pipes feeding each other, all five), EL-12 (profit by kind of bet, 185.3, 185.5), EL-13 (185.1 step 5).
**Audit:** read-only audit agent, 12-28, all five blocks: could not break the resting result; 185.4 sent with small edits, four blocks corrected. The one that mattered: 185.1 would have tested a bid the server can never place (it looks at :39, not at minute 240) on every strike every hour, when the replay tested one order a player. The window then replayed the season at the real minute. Also: 185.2's file would have made every NBA choice unreadable on merge; 185.3 had a fee wrong and missed our own scorer-bid result; 185.5 had no evidence to learn from but demo fills. Twelve cells became four.
**Run by the window:** an independent replay of 184.3 (`12_EXPLORATORY/connection_185/PILOTS.md`): exact on all four stats; bad nights; our price against the under; 184's five results read in full.
**Already ours:** used: 184.3's replay and lessons, `with_rest`, `prop_decision`, `props_v2`, 184.2's second price and switch file, 184.4's `PM_NBA_TRIES`, 183.6's cost lessons, 183.4's results job, `slate_exposure`, 182.1's `pull.py`. Not used, on purpose: `leaf_map.json` as proof (173.7), refitted parlay links (184.5: not accepted), a refit of the tries terms (184.4: they add on points only; on the other stats they come with the switch and do nothing measurable).
**If it works / if it fails:** one line in each block.

**Pillars:** EXECUTION (185.1, 185.3, 185.5) · DEPTH (185.2, 185.4).

**Dependencies:** none. Every block starts now. Where a block would read another's output it reads the shared file if it is there and says "none yet" if not; tests use a made-up file in the shared format.

**Rules for all five.** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md`, `/session-end`. Start with the START line. Expert sheet before code. One declared version is judged; every other version tried is listed. Shadow only: no order of any kind, demo included, no install, Kelly 0, $0 spent. Terminals do not touch the server: prepare the box key, the window runs it.
**The shared format is fixed.** The window added the REST arm to `one_machine.py` before this wave: `net` is dollars per ORDER SENT (an unfilled order is 0), with `se`, `games`, `offer`, `start`, `cancel`, `fill`. It is optional in a choices file. Nobody edits `one_machine.py`; if it cannot hold what you need, write one line under OPEN FOR THE WINDOW. Every other arm's `net` is still bought at the ask after the taker fee.
**Nothing live moves when you merge.** A file a running job reads changes only behind a new switch, default OFF, with a test that OFF is byte-identical. No test touches the network.
**Finished = decisions change.** Your handoff has a `travelled:` line and one real game showing before and after. "Better but nothing changed" is reported as not finished.
**A fill.** Filled means a real trade printed strictly THROUGH our price after we would have been in line. A touch is reported beside it, never judged. Worth is per order sent.
**Kalshi.** Reads go to the read host or `api.elections.kalshi.com` (GG-2206). From Earl's Mac at most 4 requests a second in all; an answer of 429 means wait and ask again, never drop the series (GG-2208).
**Last season's lines.** Through 2025-26, NBA and NFL suffix N means over N.5; this season over N-0.5 (GG-2199). Use the `strike` column or `legs.parse_ticker`, never the digits in the ticker. Hockey's old numbering has not been read: check it first.
**Seals.** No outcome of a frozen test's own population is read: H-POOLED-1 (`12_EXPLORATORY/exec_backfill/sealed.py`), H-EXEC-4's fill outcomes, router-v2 / LEAF-MAP-FWD arms. Nothing is fitted on, or looked at from, games from 2026-11-01 on: 185.1 needs them untouched. EXP-037, 038, 039, 047, `live_v3.py`, `v3_params.json` and `leaf_map.json` are not edited.
**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `job_memory_fit.py`, `box_tasks.py` (one literal key a line, never built in a loop), `HYPOTHESIS_DOCTRINE.md`, `ASSET_REGISTRY.toml`: your own rows only. A new switch needs a row in `running_inventory.py` and `job_memory_fit.py`. `*.jsonl` is ignored by git: `git add -f` your own lessons file. `CONNECTION_MAP.*` and `ASSET_BOARD.md` are generated: regenerate them in your PR, never hand-merge. Older waves' worktrees may still be on this Mac with their caches: read, never write.

| Block | Owns |
|---|---|
| 185.1 | `scripts/run_nba_engine_props_shadow.py` (one new function and its call, own ledger), `prop_decision` in `src/prediction_market_bot/board_draws/challenger.py`, `src/prediction_market_bot/decision_trees/arm_costs/resting.py`, new `scripts/resting_forward.py`, new `05_RESEARCH_EXPERIMENTS/EXP_NBAREST_001.md`, new `12_EXPLORATORY/resting_forward_185/` |
| 185.2 | new `src/prediction_market_bot/decision_trees/rest_choices/nba.json` (NOT in `choices/`: a cell in two files makes `load_choices` refuse the whole sport), new `src/prediction_market_bot/decision_trees/rest_answers.py`, new `12_EXPLORATORY/rest_choices_185/` |
| 185.3 | new `src/prediction_market_bot/decision_trees/lessons/resting_other.jsonl`, new `12_EXPLORATORY/resting_everywhere_185/` |
| 185.4 | `scripts/run_board_engines.py`, `scripts/run_board_challenger.py`, `deploy/board_switches_184.env`, `src/prediction_market_bot/board_draws/box_sources.py`, new `12_EXPLORATORY/nba_as_one_185/` |
| 185.5 | new switch `PM_FRESH_WORTH`, new `src/prediction_market_bot/decision_trees/arm_costs/fresh.py`, `scripts/run_fills_back_nightly.py`, `scripts/results_back.py`, `src/prediction_market_bot/decision_trees/arm_costs/choice_cost.py`, `_choices` and `cell_choice` in `src/prediction_market_bot/board_draws/challenger.py`, new `12_EXPLORATORY/learn_nightly_185/` |

---

### W185.1 — ACROSS: WAITING BECOMES AN ARM, TESTED ON NEW GAMES

```
W185.1 - EXECUTION - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w185-1-rest-live", cd into it, then: python3 scripts/session_start.py W185.1
SUBJECT: NBA prop cells that can answer "rest here", scored each night on real trades
BACKLOG: S-22, S-25
BET TEST: routing
PURPOSE: EXECUTION E2 (NBA). 184.3 found that a NO bid one cent inside, placed 240 minutes out and pulled 30 minutes before tip, was worth +2.00c an order on points and +2.54c on threes. It is wired to nothing, and the server never looks at minute 240: the hourly props run is at :39, so its last look at 4 hours or more is 243 to 291 minutes out. The window replayed last season at that real minute: +1.94c on points, +1.77c on threes, +1.88c together (error 0.60), regular season +1.91c, first half +2.93c, second +1.00c. That is the size this test is planned on. Put it on the cells and find out on games nobody has read whether it is real.
EXPERT: the head of market making at an electronic trading firm; would reject a test whose rules were written after the first night, a fill counted on a touch, and an order "placed" at a price saved after the fact.
IF IT WORKS: NBA points and threes have an arm with a forward record, the first in the project, and it is the candidate for the first orders. If it fails, waiting on NBA props is closed as tested (parked for R&D). A full-size effect shows in about 80 nights; half of it does not finish this season.
DECIDES DIFFERENTLY: NBA points and threes at T2, two cells judged, rebounds and assists at T2 logged: from no bet to a resting NO; shown on one real night, every market before and after. T1 and T3 cannot hold this rule.
TRAVELS: down to every NBA prop row the board writes · across: the same row fields and scorer take any sport the moment 185.3 hands it a kind · back up: each night's fills and results land in the resting lesson 185.5 reads
ASSETS: cost_in_choice, player_parlay_choices_183, order_permit
TRUTH: none - new games; settlement is Kalshi's own result, checked each night against box scores
Power: at the real minute the window's replay gives +1.88c with an error near 0.6c on about 183 nights. At one-sided 10% and 80% power that is about 80 nights if the effect is the same size, about 310 if it is half. The effect was picked on this data, so plan on less. Recompute it by night, at the real minute, before the first row, and write the judged number into the pre-registration.
METHODS: M3 (execution), M4 (sequential evidence), M8 (risk), M10. Work as the leading expert in market making.
Inputs:
- `12_EXPLORATORY/resting_184/` (`RESULT_W184_3.md`, `SPEC.md`, `resting.py`), `src/prediction_market_bot/decision_trees/lessons/resting.jsonl`, `src/prediction_market_bot/decision_trees/arm_costs/resting.py` (`rest_answer`, `with_rest`). In git.
- `src/prediction_market_bot/board_draws/challenger.py` (`prop_decision`), `scripts/run_nba_engine_props_shadow.py` (hourly, T2 and T3), `src/prediction_market_bot/c4_risk_engine/slate_exposure.py`. Repo read.
- `12_EXPLORATORY/nba_props_tree_182/pull.py`: how to read one-minute prices and trades for a finished game (about 60 calls at 4 calls a second, about 1 min).

Known limits: the season was read by 182.1, 184.3, the window and this wave: only new games confirm. Demo has almost no NBA prop buyers, so no demo order is sent. The board prices at 07:05Z and 14:30Z, so only the hourly props run can declare this order; its rows come from `run_once` in `pregame_shadow/runner.py`, which never calls `prop_decision`. EXP-047's rows are pre-registered: write a separate ledger, as `_run_v2` in that script does. `with_rest` takes no strike and no hours, so on its own it would answer on every strike every hour, which nobody has tested. `prop_decision` already logs a "rest" candidate that joins the best price; that is a different offer. No queue or depth data. `challenger.py` says a row's result is absent until the market settles, never inferred: keep it so. GG-2204 (open): the server's memory gate, so the scorer runs under 100 MB.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M4; RESULT_W184_3.md; `12_EXPLORATORY/connection_185/PILOTS.md`; HYPOTHESIS_DOCTRINE scaffold; `one_machine.py` top to bottom.

1. Expert sheet and SPEC (~20 min). What must be saved at the minute of the order for the test to be honest: both sides of the book, the time, the rule version, our price.
2. The pre-registration (~30 min), new `EXP_NBAREST_001.md`, committed before any row. Points and threes unders, one rule, no choice left open: one order per player and stat, declared once, on the last :39 run at 4 hours or more, on the one strike `pull.py`'s rule picks from earlier games (GG-2199), one cent inside, spread 2c or more, pulled at 30 minutes; and what happens on a late scratch. The judged number of nights, one early stop for harm, and the most likely outcome in plain words.
3. The row (~40 min). One new function in the hourly props run, behind `PM_RESTING_ARM`, OFF, writes the declared orders to `exp_output/PREGAME_SHADOW_NBAREST/`: side, price, both sides of the book, our price, when placed and pulled, rule version. `prop_decision` carries the same answer on board rows. Off is byte-identical and EXP-047's files do not change.
4. The nightly scorer (~45 min), new `scripts/resting_forward.py`: the morning after, for yesterday's declared orders only, read the real one-minute trades, mark filled (through) and touched, settle, write one line an order and one a night. An order not declared before the game cannot be scored. Beside it, reported and not judged: each order as if pulled at the first injury-report change after it was placed. New box keys `resting_forward_run` and `resting_forward_read`; an install prepared, NOT run.
5. The night as one position (~20 min). The declared orders of a night together: what the worst 1% looks like through `slate_exposure`, and the most contracts a night the rule should ever hold. A number, with its derivation, for the day this becomes an order.
6. Dress rehearsal (~20 min). One night from last season, end to end, as if live: declared rows, then scored; the total must match a replay of that night at the same minute.

The bar: the rehearsal matches the replay order by order; one order per player and stat a night, never more; the pre-registration is committed before any row exists; off is byte-identical; the scorer stays under 100 MB on a night of 60 orders. If time runs short: cut step 5 to the worst night only.

Output: RESULT_W185_1.md, SPEC, `EXP_NBAREST_001.md`, the wiring with tests, `resting_forward.py` with tests, the box keys, one night before and after.

Handoff (/session-end): judged nights and the date that lands on, cells that would answer differently, rehearsal match, peak memory, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W185.2 — DOWN: OUR PRICE DECIDES WHICH WAITS

```
W185.2 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w185-2-our-price", cd into it, then: python3 scripts/session_start.py W185.2
SUBJECT: A tree for the resting arm that asks our own price where to wait
BACKLOG: S-21, S-25
BET TEST: routing
PURPOSE: DEPTH D6 (NBA). Not one of 91 cells decides on our price: 0 of 200 answers change when it moves 3 points, because taking always loses. At the resting price that is no longer true. The window's look at exactly 240 minutes: rebounds unders made +2.16c where our price put the over below the market's middle and lost 1.00c where it did not. At the minute our server can act that shrinks to +1.82c (error 0.94) against +0.41c (0.98), which is not clear. So this is a question, not a finding: does our price help choose, and if it does, build the tree that reads it.
EXPERT: the head of a systematic options desk; would reject a tree cut fine enough to find its own noise, and a signal credited to our price that is really the spread or the hour.
IF IT WORKS: the first cells in the project whose choice turns on our own model, and every better NBA price from now on moves real decisions. If our price adds nothing once spread and stat are known, the simple rule of 184.3 stands and the tree says so.
DECIDES DIFFERENTLY: the four NBA prop cells at T2 (points, rebounds, assists, threes): which markets rest and which stay at no bet; shown on one real night beside the simple rule.
TRAVELS: down to all four stats' cells · across: the same questions, in the same order, are what 185.3's kinds will be asked · back up: 185.5 updates each leaf's worth
ASSETS: nba_player_price, player_parlay_choices_183, cost_in_choice
PILOT: rebounds at the real minute only where our price is under the middle, 1.82 cents an order against 1.17 for all of them, not clear `12_EXPLORATORY/connection_185/PILOTS.md`
CHAIN: load M3 > diagnose M4 > build M4 > calibrate M1 > judge M10
TRUTH: NBA prop settlements checked against box scores: 3 of 16,178 differ (window, Wave 184)
METHODS: M3 (execution), M4 (pooling, many cuts), M1, M10. Work as the leading expert in conditional execution.
Inputs:
- One-minute NBA prop prices and trades: `exp_output/NBA_PROPS_W182_1/raw/` in the Mac's main folder; `12_EXPLORATORY/nba_props_tree_182/quotes.json.gz` (our price as `v2`, made without that season, minutes, stars out, back-to-back). If the raw folder is missing, use the one-hour columns in the quotes file and say so.
- `12_EXPLORATORY/resting_184/resting.py` (replay, held-out blocks), `src/prediction_market_bot/quant/` (`partial_pool` and friends in the Toolbox). In git.

Known limits: this is the season that found the arm, so the tree is a candidate and 185.1's simple rule stays the judged one; the tree logs beside it. The window's cut of our price was a look at the same rows. `v2` in the quotes file is the price at four hours, without 184.4's tries term. Few leaves: with 11,500 orders, a leaf under 400 orders cannot show 2c. The rebounds cut may live in one half of the season: the auditor's one-hour version made -0.81c in the first half and +1.72c in the second. "Star out" is not one of the shared questions: test it in step 2, it cannot be a leaf. The rule's minute on the server is 243 to 291 out, not 240: use that minute. A better price at the middle can still be a worse bid if we are only filled when we are wrong: judge per order sent.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M4; RESULT_W184_3.md; RESULT_W183_2.md (how sharing was judged); `one_machine.py` top to bottom; PILOTS.md.

1. Expert sheet and SPEC (~25 min). The questions, in order, and at most how many leaves: stat, spread, our gap to the middle, how sure we are, star out, hours. Declared before any score.
2. Does our price add anything (~40 min). Per LISTED market (no order = 0), paired by game, held out by date: the simple rule; plus spread; plus our gap; plus the rest. Each step only counts if it beats the step before it, and both halves of the season are shown for every cut. State the smallest gain the sample can show before scoring. Shuffle our price within a night and stat and run it again: the gain must go away.
3. The tree (~45 min). Leaves with REST's worth, error and games, each starting from its neighbour and moving with its own games. All four stats, so rebounds and assists can earn it where 184.3's blunt rule could not.
4. Both sides (~20 min). Overs never paid blunt (3 to 7% filled). Do they where our price is well above the market? Say it either way.
5. Write and read (~35 min). New `rest_choices/nba.json`, `check_choices` clean; new `rest_answers.py` answers a row from it behind a new switch `PM_REST_TREE`, OFF; beside the simple rule, never instead of it.
6. How much it listens (~15 min). Move our price 3 points on 200 markets and count the answers that change; one real night, simple rule and tree side by side.

The bar: per listed market, paired by game, held out, the tree beats the simple rule with the 80% interval of the difference above zero (the window's gap is small and not clear, so this can honestly fail, and a fail is an answer: the simple rule stands), the shuffled version does not, and at least 10% of answers change when our price moves 3 points. If only the last fails or the first is not clear, ship the simple rule in the choices format and say our price is not yet needed. If time runs short: cut step 4.

Output: RESULT_W185_2.md, SPEC, `rest_choices/nba.json`, `rest_answers.py` with tests, the step table, the shuffle, one night.

Handoff (/session-end): what our price adds in cents, the shuffle, leaves, answers that move, `travelled:`, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W185.3 — ACROSS: DOES WAITING PAY IN FOOTBALL, HOCKEY AND ON GAME LINES

```
W185.3 - EXECUTION - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w185-3-everywhere", cd into it, then: python3 scripts/session_start.py W185.3
SUBJECT: The resting arm in football props, hockey props, and NBA totals and team totals
BACKLOG: S-22, S-19
BET TEST: routing
PURPOSE: EXECUTION E2 (NFL, NHL, NBA). 184.3's arm works where people like to buy one side. They like overs and touchdowns in every sport, and the only place we have looked is NBA props. Carry the same test, unchanged, to the kinds of bet we already price.
EXPERT: the head of cross-market execution at a trading firm; would reject a new rule tuned for each sport until one passes, and a sport called dead on a sample that could not have shown it alive.
IF IT WORKS: each kind that passes joins the same shadow arm the day it lands, and the arm is no longer one sport's luck. If it fails everywhere else, waiting is an NBA prop habit and we stop looking for it elsewhere.
DECIDES DIFFERENTLY: the four NFL player cells at T2 (anytime touchdown, receiving yards, receptions, rushing yards) and the NBA total and team-total cells at T2: each gets a REST answer from its own games, or "short of games" with the number it needs. Hockey gets lesson rows only: its player cells do not log yet.
TRAVELS: down to every kind that passes · across: this is that link · back up: the shared lessons file 185.5 keeps current
ASSETS: nfl_player_price, nhl_player_price, cost_in_choice, near_start_look
TRUTH: football results checked against final scores: 0 of 2,754 differ (Wave 183); prop settlements are checked against player box scores in step 2, before anything is scored
Power: state it by kind before scoring. The NBA's 977 games gave an error of 0.68c on points. A football season is 285 games: expect an error near 1.3c, so only an effect of 3c or more would show there.
METHODS: M3 (execution), M4 (many kinds), M9 (polite pulls), M10. Work as the leading expert in cross-market microstructure.
Inputs:
- `12_EXPLORATORY/nba_props_tree_182/pull.py`, `12_EXPLORATORY/resting_184/resting.py`: the pull and the replay to reuse (expect 15,000 to 25,000 calls at 4 a second, 60 to 100 minutes, in the background). In git.
- Kalshi's public past markets and one-minute prices for 2025-26 (public reads, no key): football `KXNFLRECYDS`, `KXNFLRSHYDS`, `KXNFLPASSYDS`, `KXNFLREC`, `KXNFLANYTD`; hockey `KXNHLPTS`, `KXNHLGOAL`, `KXNHLAST`; NBA `KXNBATOTAL`, `KXNBATEAMTOTAL`. Step 1 checks which existed and how far back prices go.
- `src/prediction_market_bot/quant/money.py` (`fee_rate`): `KXNFLANYTD` and `KXNBATOTAL` charge resting orders a fee: call `fee_rate(..., side="maker", at=<game day>)`. The others listed do not. `kalshi_fees_w92.json` is dated and is not a source.

Known limits: `12_EXPLORATORY/scorer_rest/` already rested one-cent-inside YES bids on hockey goals and football touchdowns (720 bids, -0.5c a fill at worst place, stream OFF): the NO side and the four-hour wait are what is new. `pull.py` is written for the NBA (series, columns, season): football and hockey need their own reader with the same earlier-games rule. This Mac had 19 GB free on 12-28. `kalshi_fees_w92.json` is dated and is not a source. "Football has no past season of prop quotes" (183.3) means nobody pulled one, not that none exists: check first. Another block may be pulling from this Mac: 4 requests a second in all, 429 means wait. GG-2199: last season's numbering; hockey's unread. Which strike a player gets must be chosen by a rule that uses only earlier games, as in `pull.py`. Games from 2026-11-01 on are not touched. H-POOLED-1 covers game lines of this season only.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M4, M9; RESULT_W184_3.md; `resting_184/SPEC.md`; RESULT_W175_4.md; RESULT_W176_5.md; GG-2199, GG-2208.

1. What exists (~25 min). For each series: listed last season or not, first and last game, whether one-minute prices still come back, median spread, trades a market. One table. Kinds with nothing are named and dropped here.
2. Pull (~60 min, runs while step 3 is written). Count the markets first: over 25,000 calls, take a fixed random sample of games a sport, declared before any score. Raw saved per game so it resumes. Check settlements against box scores on 200 markets a sport.
3. The declared test (~20 min), before any score: 184.3's rule exactly (one cent inside, 240 to 30 minutes, spread 2c or more, worst place in line), both sides, one row a kind. No re-tuning. Any second setting is listed, not judged.
4. Judge once (~35 min). Per order sent, by kind and side, held out by date, corrected for every kind tried across all sports together; both halves; at the ask beside it.
5. Why there (~20 min). Is it the overs? Hit rate against the middle, by kind, on the side people like to buy. One paragraph a sport.
6. Hand it over (~20 min). New `lessons/resting_other.jsonl` in 184.3's row format, `check_lesson` clean; a kind that failed or is short is a row too, marked.

The bar: every listed kind has a row with its worth, error, games and verdict; the correction covers all kinds together; the rule judged is 184.3's, unchanged. If time runs short: cut NBA team totals, then hockey assists.

Output: RESULT_W185_3.md, SPEC, the table of what exists, `resting_other.jsonl`, the pull script with a resume, one football and one hockey game before and after.

Handoff (/session-end): kinds that passed, kinds short and by how many games, where people overpay, `travelled:`, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W185.4 — DOWN: THE BETTER NBA PLAYER AND THE BETTER NBA GAME, RUN AS ONE

```
W185.4 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w185-4-nba-one", cd into it, then: python3 scripts/session_start.py W185.4
SUBJECT: One NBA price with 184.2's game and 184.4's players together, end to end
BACKLOG: S-18, S-20, S-01
BET TEST: none
PURPOSE: DEPTH D4 (NBA). 184.2 put the better game in the second price (total miss 18.895 to 18.321). 184.4 put the better player means in the shared game (points squared error 47.20 to 40.81, most of it the v2 player price reaching the board at last). Neither knows about the other: the player switch is not in the switch file, the two were never run together, and the full NBA board path was not run at all in 184.4. 185.2's trees will lean on this price. Make it one.
EXPERT: the release lead at a pricing desk; would reject two gains assumed to add up, and a missing market reported as "no bet".
IF IT WORKS: every NBA total, team total, player and parlay prices off one best game, old price beside it, and one switch turns it on. If the two clash, the pair is named and the weaker stays off.
DECIDES DIFFERENTLY: the 26 NBA cells that read the shared game at T1 to T3; shown on one real game, every price and choice before and after, and which switch moved it.
TRAVELS: down to every NBA cell and parlay leg · across: the lost-series fix serves football and hockey on the same run · back up: each saved price names its switches, so a result finds its cause
ASSETS: nba_total, nba_players_follow_pace, nba_morning_price, nba_player_price, board_second_price, board_low_mem
PILOT: better player means in the shared game, points squared error 40.81 against 47.20 today, never run beside 184.2's bundle `12_EXPLORATORY/per_minute_184/RESULT_W184_4.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M1 > judge M10
TRUTH: NBA margin and total checked against team box scores, 0 of 4,855 differ; player points against team scores, 0 of 15,552 differ (window, Wave 184)
METHODS: M1 (calibration), M2 (engines, player layers), M9, M10. Work as the leading expert in simulation release.
Inputs:
- `12_EXPLORATORY/switch_on_184/` (`together_nba.py`, `attribute.py`, `RESULT_W184_2.md`), `12_EXPLORATORY/per_minute_184/` (`joint_check.py`, `follow_check.py`, `RESULT_W184_4.md`). In git.
- `src/prediction_market_bot/board_draws/box_sources.py` (`_tries`, `nba()`), `src/prediction_market_bot/nba_engine/` (`shot_volume.py`, `follow_game.py`, `total_v2.py`), `scripts/run_board_engines.py`. Repo read.
- NBA box files: `exp_output/NBA_EVENTS/raw/` in the main folder or an older worktree on this Mac.

Known limits: the server prices the NBA with no injury report, which is why `PM_NBA_NO_REPORT_PRICE` must be on for the rest to act. Points were cut to fit the team on 21% of rows. GG-2192 (players follow the game), GG-2200 to GG-2203, GG-2176 (Muse's lineup file) and GG-2188 (hockey's goalie input) are open: name any you touch. `box_sources.py` says of itself that it was not verified on the server when written. GG-2208: when Kalshi answers an error the first pass drops the whole series and says nothing; the second pass reads the first's market list, so both lose it. Memory is measured on a Mac only. `PM_NFL_OWN_CENTRE` stays a second number, never the price.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2, M9; RESULT_W184_2.md; RESULT_W184_4.md; GG-2208; DOCTRINE 1c.

1. Expert sheet and SPEC (~15 min). What each of the five NBA switches changes, in the order the code applies them, and the two places they could count the same thing twice (pace, minutes).
2. Together (~50 min). Held-out seasons, none on, 184.2's three, the player switch alone, all on: margin and total, each stat, and players summed against their team. One declared bundle.
3. End to end (~40 min). The whole NBA path on the server's own runner, dry, on this Mac with today's inputs: draws, prices, choices, both passes. What 184.4 could not run. Fix what breaks.
4. No market lost in silence (~35 min). The first pass (`fetch_board_markets` in `run_board_challenger.py`) waits and asks again on 429 and on a server error, then writes how many series it asked for, got and lost; a lost series is an ALARM line, not a shorter list. All three sports.
5. The switch file (~10 min). `PM_NBA_TRIES` into `deploy/board_switches_184.env` if the bar is met, with its result file; box key `bundle_nba_dry` still under 300 MB.
6. One real game (~20 min). Every line, player and choice before and after, with the switch that moved it.

The bar: all on beats 184.2's three on player points and on at least one other stat, and is no worse on margin, total or any stat (interval not wholly worse); the full path runs end to end; a made-up 429 loses no series and a made-up outage raises the alarm. If time runs short: cut the "player switch alone" run.

Output: RESULT_W185_4.md, SPEC, the together table, the end-to-end log, the retry with tests, the switch file, one game.

Handoff (/session-end): the bundle, miss before and after, clashes, series lost before and after, peak memory, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W185.5 — BACK UP: LAST NIGHT CHANGES TONIGHT

```
W185.5 - EXECUTION - MODEL: Sonnet - ~2.5 h
START: scripts/new_session_worktree.sh "w185-5-learn", cd into it, then: python3 scripts/session_start.py W185.5
SUBJECT: Each night's fills, costs and results move the worth the trees read
BACKLOG: S-22, S-24
BET TEST: none
PURPOSE: EXECUTION E1 and PROOF P1 (NBA, NFL, NHL). The worth in a choices file is frozen the day it is written. Every night settled shadow rows say what each arm would have made at the price it logged, and no tree hears it; the 1,011 cost and 104 result lessons are read by nothing live. Make it move with what happens, slowly and visibly.
EXPERT: the head of model risk at a market maker; would reject a number that chases last week, and an update nobody can trace back to the nights that caused it.
IF IT WORKS: a kind of bet that stops filling, or starts losing, loses its place by itself, and one that keeps paying gains it. If a season's prior swamps every update, the block says how many nights it takes to move one answer.
DECIDES DIFFERENTLY: every cell with choices and enough settled rows (name them and count them), through the worth of each arm; shown on one replayed fortnight: which answers changed, on which morning, and why.
TRAVELS: down to every arm in every cell · across: an update in one kind moves its neighbours a little, by the shared pooling · back up: this is that link
ASSETS: results_back, cost_in_choice, line_choices_shared, player_parlay_choices_183
TRUTH: none - the block predicts nothing; its replay is checked by hand on three orders from log to lesson to answer
METHODS: M4 (sequential evidence, pooling), M5, M8, M11 (model risk). Work as the leading expert in online updating under a safety floor.
Inputs:
- `scripts/results_back.py`, `scripts/run_fills_back_nightly.py`, `src/prediction_market_bot/decision_trees/lessons/` (`execution.jsonl`, `resting.jsonl`), `src/prediction_market_bot/decision_trees/arm_costs/choice_cost.py`, `one_machine.py` (`lesson`, `load_lessons`). Repo read.
- `12_EXPLORATORY/resting_184/resting.py` and the quotes file: a past season to replay night by night. In git; raw prices in the Mac's main folder.
- `12_EXPLORATORY/results_back_183/`, `12_EXPLORATORY/fills_back_183/`. In git.

Known limits: Hard Rule 4: no automatic retraining of a model in production. This updates the worth of an arm from its own results, inside bounds written in advance, and never a model, a frozen test or its books; say so in the file. Demo fills are not real fills and are never pooled with real trades. H-POOLED-1, H-EXEC-4 and LEAF-MAP-FWD rows are sealed and are not read. 185.1's judged rule is frozen: its worth is updated for display and never changes what that test logs. `results_back` is approved and waits on the server's memory; `fills_back` is not installed.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M4, M5, M11; RESULT_W183_4.md; RESULT_W183_6.md; RESULT_W184_3.md; `one_machine.py` top to bottom.

1. Expert sheet and SPEC (~20 min). The rule on one page. Evidence is the board ledger's settled shadow rows, each arm at the price it logged, sealed rows out, plus 185.1's scored orders when they exist. The five order streams (all demo) report how often they fill and never move a worth. What counts as one night of evidence, how much a season's prior weighs against it, how far a worth may move in a week, when an arm may be switched off by results (easy) and when on (hard). Fixed before the replay.
2. The update (~45 min), new `fresh.py`, pure: a choices file plus the lessons since, gives today's worth and error for each arm, with the nights behind it. Same inputs, same answer.
3. The replay (~40 min). Last season's NBA props, night by night, as if live: the frozen worth against the moving one. Did moving help, hurt or do nothing, per order? Plant an arm that dies in February, once to -2c and once to zero: how many nights until it is off? Plant one that is only unlucky: is it left alone?
4. Read it (~30 min). `_choices` and `cell_choice` in `challenger.py` are the only place a live row reads its choice: today's worth goes in there behind the new `PM_FRESH_WORTH`, OFF; off is byte-identical. `results_back.py` writes the nightly evidence; the order streams write their fill line in the one format; name any that cannot and why.
5. One fortnight (~15 min). Every answer that changed, the morning it changed, and the orders that caused it.

The bar: a planted arm that falls to -2c is off within 30 nights (at 7.4c of noise a night, a fall to zero would be caught only about 60% of the time in 30: report the nights that takes), the unlucky one stays on in at least 90 of 100 runs, the moving worth is no worse than the frozen one per order, and any answer traces to its orders in one step. If time runs short: cut the neighbours' share of the update.

Output: RESULT_W185_5.md, SPEC, new `fresh.py` with tests, the switch, the replay, the fortnight.

Handoff (/session-end): nights to switch an arm off, false alarms, streams that now write back, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

---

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

> **Nothing open.** Four switches from Wave 181 were put to Earl too early on 12-25 and withdrawn (15:54 PT: "Stop bringing me shit for approvals if the sequencing doesn't make sense for the deployment of them"). The window holds each until it can go live the same day:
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

