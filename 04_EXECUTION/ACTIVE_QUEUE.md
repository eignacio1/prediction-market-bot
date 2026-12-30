# Active queue — the only prompt file to read

> **Wave 185 is landed (#973). Wave 186 is out: four blocks.**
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

## ▶ NOW — WAVE 186 · SW-12 · four blocks, 186.1-186.4: the price each sport needs in January, and waiting tried on a full season of baseball

**What this wave is.** Wave 185 put waiting into the trees and joined the better NBA game to the better NBA players. It also showed the two things in the way. First, the price itself is still wrong in places we can name: the NBA price drops a star far too low after a cold week, football misses most when the quarterback changes, and hockey lost its injury page on 12-29 because the site forbids copying. Second, waiting has one passing sport and seven answers that ran out of games. This wave fixes the three prices for the games that are coming (football's playoffs start in under three weeks) and takes the waiting rule, unchanged, to a whole season of baseball props and to this season's football games, where it has never been run.

| Block | Link | Today, measured | After |
|---|---|---|---|
| 186.1 | **Down:** football, ready for the playoffs | misses change games by 14.39 (the close 13.70, same games); player rates and matchups drop playoff games; the weekly build stopped for three weeks unnoticed | one football price that knows who starts from the day it is public and keeps learning through the Super Bowl |
| 186.2 | **Down:** hockey, one price without an injury page | the injury file stopped 12-29; the goalie read never reaches the price; player pairs refused | who is out from the last game played, the goalie of the day, every hockey line and pair off one game |
| 186.3 | **Down:** NBA players, form weighed right | a star in a cold week priced at his cold week; game and prop use different minutes | one set of minutes, one form rule for stars and one for the rest, distance to Kalshi before and after |
| 186.4 | **Across:** waiting, in baseball and in this season's football | NBA points and threes only; football receptions 24 games short; baseball never tried | an answer for five kinds of baseball prop on a full season, and football's best two decided on new games |

**What it moves:** DEPTH (186.1 to 186.3), EXECUTION (186.4). **What it leaves out, on purpose:** game-line choices that learn each night (185.5: they need results that only build up from now); parlay ticket log and the resting arm's install (each put to Earl on its own when it can go live that day); the second copy of the records (the OFFLOAD job does it); baseball's own price before March.
**Pushback:** (1) Three of four blocks improve a price, and a better price alone has not turned one answer from "no bet" yet. They are here because each fixes a fault a real game showed, and two have a date on them. Each re-runs its cells' choices at the end and says how many moved. (2) The close is already fair on quarterback changes (lean -0.39 points, error 0.59), so 186.1 closes our own gap, it is not a bet, and on this many games even a real gain may read as short. (3) 186.4 may find nothing: receptions unders at half their size would not show on about 100 games. Baseball can answer: about nine times as many. (4) 14 of 21 proven gains are still off, waiting on server memory. That is the window's to do this week, not a terminal's.
**Connector:** all four. At landing the window runs each sport's second price on the server (dry first), turns it on where memory allows, and shows Earl one real game a sport with what changed.
**Directives:** D-01, D-04, D-08, D-28, D-34 to D-41.
**Earl's list:** EL-09 (people buying overs off their phones: 186.4), EL-10 (pipes feeding each other, all four), EL-12 (profit by kind of bet, 186.4).
**Audit:** read-only audit agent, 12-29, all four blocks: all four sent back and fixed. The ones that mattered: 186.1 would have re-run a quarterback prior that Wave 181 already failed, against a bar its sample could not meet (the playoffs now come first); 186.2's bar would have thrown away a good rule, and it scored a season its weights were fitted on; 186.3 judged on the season that suggested the fault (now 2023-24 and 2024-25); 186.4 counted twice the football games its strike rule allows, and called them unread when Wave 109 sampled some.
**Run by the window:** the four pilots in `12_EXPLORATORY/connection_186/PILOTS.md`, code beside them; Wave 185's five results read in full; 185 landed as #973.
**Already ours:** used: 185.4's bundle and end-to-end replay, 185.3's replay and football reader, 184.3's rule, `who_plays_nhl`, `passer.py`, `v3_players.py`, `with_rest`, Muse's 591 quarterback rows (now a file). Not used, on purpose: `leaf_map.json` as proof (173.7); refitted parlay links (184.5: not accepted); our NBA price to steer a waiting bid (185.2: adds 0.00c); star assists by concentration (182.4: hypothesis closed, parked for R&D).
**If it works / if it fails:** one line in each block.

**Pillars:** DEPTH (186.1, 186.2, 186.3) · EXECUTION (186.4).

**Dependencies:** none. Every block starts now. No block reads another's output.

**Rules for all four.** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md`, `/session-end`. Start with the START line. Expert sheet before code. One declared version is judged; every other version tried is listed. Shadow only: no order of any kind, demo included, no install, Kelly 0, $0 spent. Terminals do not touch the server: prepare the box key, the window runs it.
**Earl's Mac is nearly full and another job is uploading the project's data.** Check `df -h ~` before any pull: under 14 GB free, stop and say so. New raw data goes only in your own exploratory folder under `_raw/` (git-ignored), at most 1.5 GB a block; report its size. Delete no file outside your own worktree. Do not touch ~/PMBackup, ~/PMOffloadTmp or ~/PredictionMarketEvidence. New copies of the project leave out two old survey folders on purpose; nothing here needs them.
**Load on the Mac.** Four terminals and an upload share it. In 185 two full check runs timed out at a load near 125. Run at most 4 parallel processes, and not during your prepush.
**Nothing live moves when you merge.** A file a running job reads changes only behind a switch, default OFF, with a test that OFF is byte-identical. No test touches the network. Exploratory scripts write only through `safe_out` (three 185 checks failed on this).
**Finished = decisions change.** Your handoff has a `travelled:` line and one real game showing before and after: every price that moved, and the choices re-run with the count that changed, zero included. "Better but nothing changed" is reported as not finished.
**Kalshi.** Reads go to the read host or `api.elections.kalshi.com` (GG-2206). At most 4 requests a second in all from this Mac; 429 means wait and ask again, never drop the series (GG-2208). Only 186.4 pulls prices; the others use quotes already saved.
**Strike numbers.** Through 2025-26, NBA and NFL suffix N means over N.5; this season over N-0.5 (GG-2199). Use the `floor_strike` of the listing or `legs.parse_ticker`, never the digits in the ticker.
**Seals.** No outcome of a frozen test's own population is read: H-POOLED-1 (`12_EXPLORATORY/exec_backfill/sealed.py`), H-EXEC-4's fill outcomes, router-v2 / LEAF-MAP-FWD arms. No price path, fill or settlement of an NBA player prop from 2026-11-01 on is read by anyone: 185.1's test needs them. Box scores of any date are fine. EXP-037, 038, 039, 047, `live_v3.py`, `v3_params.json`, `leaf_map.json`, `frozen.py` and the `NHL_MUSE_DIR` setting are not edited.
**The repo is public.** Muse's quotes and page text never go into it: dates, names and verdicts only.
**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `job_memory_fit.py`, `box_tasks.py` (one literal key a line, never built in a loop), `HYPOTHESIS_DOCTRINE.md`, `ASSET_REGISTRY.toml`, `deploy/board_switches_184.env`: your own rows only. `src/prediction_market_bot/board_draws/box_sources.py`: your own sport's function only. A new switch needs a row in `running_inventory.py` and `job_memory_fit.py`, and in the key list its test compares. `*.jsonl` and `*.csv` are ignored by git: `git add -f` your own small file. `CONNECTION_MAP.*` and `ASSET_BOARD.md` are generated: regenerate, never hand-merge.

| Block | Owns |
|---|---|
| 186.1 | `src/prediction_market_bot/nfl_engine/passer.py`, `game_rating.py`, `matchup_cross.py`, `matchup_book_v3.py`, the season filter in `player_layer.py`, `scripts/nfl_prekickoff_capture.py`, `data/reference/nfl_qb_change_dates.csv`, new `12_EXPLORATORY/nfl_playoffs_186/` |
| 186.2 | `src/prediction_market_bot/nhl_engine/who_plays_nhl.py`, `team_form_nhl.py`, `player_layer_v1.py`, `board_draws_v1.py`, the hockey rule in `src/prediction_market_bot/board_draws/price.py` (`refused_together` and its constants), new `12_EXPLORATORY/nhl_whole_186/` |
| 186.3 | `src/prediction_market_bot/nba_engine/shot_volume.py`, new `src/prediction_market_bot/nba_engine/player_form.py`, new `12_EXPLORATORY/nba_form_186/` |
| 186.4 | new `src/prediction_market_bot/decision_trees/lessons/resting_mlb.jsonl`, new `src/prediction_market_bot/decision_trees/lessons/resting_nfl_new.jsonl`, new `12_EXPLORATORY/resting_baseball_186/` |

---

### W186.1 — DOWN: FOOTBALL, READY FOR THE PLAYOFFS

```
W186.1 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w186-1-nfl-playoffs", cd into it, then: python3 scripts/session_start.py W186.1
SUBJECT: One football price that knows who starts, and that keeps working and learning through the Super Bowl
BACKLOG: S-28, S-19, S-20
BET TEST: none
PURPOSE: DEPTH D4 (NFL). On the same games with a new quarterback (2024 to 2026) our own margin misses by 14.39 points and the closing line by 13.70. That is most of our gap on football (12.73 against 12.41 on all games). Muse has now dated 467 changes since 2016, and 410 were public at least a day before the game. Separately, code that keeps only regular-season games will go blind in January (GG-2184), and the build that feeds matchups once failed three weeks running with nobody told (GG-2196).
EXPERT: the head football trader at a sportsbook; would reject a quarterback's worth fitted on games where the news came after our price, a failed prior tried again, and a model nobody has run on a playoff week.
IF IT WORKS: the football second price moves the day a change is public, by the size history supports, and prices all 13 playoff games with rates that include the round before. If the quarterback part fails, the playoff part still ships and the change stays priced as today.
DECIDES DIFFERENTLY: the football game-line and player cells on any game with a new starter, and every football cell from Wild Card weekend on; shown on one change game and one past playoff game, before and after.
TRAVELS: down to every football line, player and pair · across: the "known since" date is the format the other sports' news uses · back up: each price row says which starter it assumed and since when, so a miss finds its cause
ASSETS: nfl_game_rating, nfl_who_starts, nfl_true_starters, nfl_player_price, nfl_winning_margins, nfl_rested_starters, nfl_players_follow_team, nfl_own_centre
PILOT: closing line misses change games by 13.70 against 14.39 for our own margin, same games 2024-26; on all 513 changes since 2016 the close leans -0.39 points (error 0.59) `12_EXPLORATORY/connection_186/PILOTS.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M1 > judge M10
TRUTH: football results checked against final scores, 0 of 2,754 differ (Wave 183); starters are checked against `12_EXPLORATORY/muse_qb_182/true_starters.csv` in step 1
METHODS: M1 (calibration), M2 (engines, availability), M9, M10. Work as the leading expert in football rating models.
Inputs:
- `data/reference/nfl_qb_change_dates.csv` (591 rows: change, verdict, who started, first public date, reason). In git. New, made by the window from Muse's files; CLAIM_WRONG rows are false on purpose.
- `src/prediction_market_bot/nfl_engine/` (`passer.py`, `game_rating.py`, `player_layer.py`, `matchup_cross.py`, `matchup_book_v3.py`), `12_EXPLORATORY/nfl_rating_180/`, `12_EXPLORATORY/nfl_passer_181/`, `12_EXPLORATORY/nfl_182/` (results and code). In git.
- nflverse games, rosters, player weeks and play-by-play: main folder `exp_output/NFL/` or an older worktree on this Mac. If missing, the public nflverse releases (about 10 files, 5 minutes).

Known limits: 46 confirmed changes have no date: they count as unknown, never as known. GG-2191: the public games list names the wrong starter in 61 team-games. GG-2184 lists every file that drops playoff games: fix the live inputs, leave the training filters and the player-attribute builds as they are and say so. GG-2185 (margins of 3, 6 and 10) is fixed only in the v4 shape. GG-2189 and GG-2202 (pairs, carries): name them if you touch them. GG-2196: the store build is a GitHub job. Power: a change game misses by about 14 points, so about 400 walk-forward games can show only a large move; closing the whole gap to the close moves a game about 4.4 points. `matchup_book_v3.py` is read by a frozen challenger (EXP-037 to 039): any change to what that reads goes behind a switch. `PM_NFL_OWN_CENTRE` stays a second number, never the price.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2; RESULT_W180_2.md; RESULT_W181_2.md; RESULT_W182_3.md; `12_EXPLORATORY/connection_186/PILOTS.md`; GG-2184, GG-2191, GG-2196; DOCTRINE 1c.

1. Expert sheet and SPEC (~20 min). How football prices a change today: where the starter comes from, what he is worth, what the server knows at its 07:05Z and 14:30Z runs. Check 50 of Muse's rows against the true-starter file.
2. Playoffs first (~40 min). Every live football input that drops playoff games takes WC, DIV, CON and SB, behind one switch. Replay the 2025 season's 13 playoff games round by round as if live: each prices, and rates after each round include it.
3. No silent stop (~15 min). A check the session scan can print: the newest finished week inside the matchup book and the player store against the schedule; older than one week in season is RED.
4. Diagnose (~30 min). Split our miss on change games: wrong man named, right man worth wrong, or team around him. By days since public, reason (injury, benched, returned), and the new man's experience.
5. Build and judge (~55 min). Wave 181's prior (draft round, experience, age) already failed: do not re-run it. One declared version built on what step 4 finds: the starter as known that day from the dates file, and one fitted size for the drop from old man to new. Walk forward: each season 2018 to 2026 (through week 16) priced from earlier seasons only. Beside it, today's margin and the close on the same games. Say that 2024-26 has been read before.
6. The bundle and one game (~20 min). Keys into the football lines of `deploy/board_switches_184.env`, `bundle_nfl_dry` still valid; one change game and one playoff game, every price and choice before and after.

The bar: on all walk-forward change games the squared miss is lower than today's with the 90% interval below zero, and all games are no worse; if it is lower but not clear, report "short", leave it off, and ship the playoff part. All 13 past playoff games price with rates that include the round before; the stale-week check goes red on December's real stop. If time runs short: cut "reason" from step 4; never steps 2 and 3, which have a date.

Output: RESULT_W186_1.md, SPEC, the change table, the playoff replay log, tests, two games.

Handoff (/session-end): miss on change games before, after and at the close; which files now keep playoff games; choices moved; `travelled:`; TO RUN keys; what was not verified; the LIBRARY: line.
END OF BLOCK
```

### W186.2 — DOWN: HOCKEY, ONE PRICE WITHOUT AN INJURY PAGE

```
W186.2 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w186-2-nhl-whole", cd into it, then: python3 scripts/session_start.py W186.2
SUBJECT: One hockey game that knows who is out from the league's own data, and prices every line and pair
BACKLOG: S-19, S-20, S-01
BET TEST: none
PURPOSE: DEPTH D4 (NHL). Hockey's price reads a daily injury file that stopped on 12-29: the page it came from forbids copying (GG-2205). With no file the price treats every team as unknown and drops the gain Wave 179 proved. The window's pilot: a regular who missed the last game plays tonight 27% of the time after one miss and 15% after two or more, and 80% of all missed games are by a man already out the game before. The league's own game data carries most of the answer. Two more holes in the same price: the day's goalie never reaches it (GG-2188), and since the better last five minutes went in, pairs of hockey players are refused.
EXPERT: the head of hockey pricing at a sportsbook; would reject an "out" list that calls a team healthy because a file is missing, and a gain measured with who really played.
IF IT WORKS: hockey keeps its best price with a source nobody can take away, and every hockey line, player and pair comes from one game. If the last-game rule is worse than "unknown", or keeps under half of what knowing who really played gives, the price says unknown on every row and we wait for a permitted page.
DECIDES DIFFERENTLY: the 16 hockey cells that log at T1 to T3: every game with a regular out, every player pair, every game with a named goalie; shown on one real slate before and after.
TRAVELS: down to every hockey line, player and pair · across: "out last game" is tested in one line for the NBA as well · back up: every row names its absence source and goalie source
ASSETS: nhl_game_price, nhl_player_price, nhl_endgame, nhl_game_shape, parlay_pairs, board_second_price, board_low_mem
PILOT: chance of playing tonight after missing the last game 27% (one missed) and 15% (two or more) against 98% for a man who played it, 80% of missed games already visible the game before `12_EXPLORATORY/connection_186/PILOTS.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M1 > judge M10
TRUTH: hockey results checked against box scores, 5 of 13,986 team sides differ, 0 of 2,788 in 2025-26 (`12_EXPLORATORY/switch_on_184/TRUTH_NHL.json`)
METHODS: M1, M2 (availability), M6 (pairs), M9, M10. Work as the leading expert in hockey simulation.
Inputs:
- `src/prediction_market_bot/nhl_engine/` (`who_plays_nhl.py`, `team_form_nhl.py`, `player_layer_v1.py`, `player_usage_nhl.py`, `late_game.py`, `board_draws_v1.py`), `12_EXPLORATORY/nhl_who_plays/`, `12_EXPLORATORY/nhl_price_179/`, `12_EXPLORATORY/nhl_182/`, `12_EXPLORATORY/nhl_player_180/`. In git.
- The hockey event store: main folder `exp_output/NHL_EVENTS/` (games, rosters, box players and events, 2022 to 2026). Read only.
- `12_EXPLORATORY/connection_186/nhl_out.py` (the pilot). In git. The league's public API for this season's logs if the store is behind (about 900 calls, one every half second, 8 minutes; same user agent as `src/prediction_market_bot/c1_signal_ingestion/nhl_ingest.py`).

Known limits: Wave 179's gain was measured on who did not play, not on who was known to be out: the honest number is lower, and even that gain was small (margin -0.0146 [-0.0324, +0.0032] over four seasons). The pilot covers 225 regular scorers of one team each, this season only; goalies and traded men are not in it. GG-2188: the goalie fix reads the day's vendored file; do not move `NHL_MUSE_DIR`, a frozen test reads it. The daily goalie file has a new source since 12-29 with the same columns: accept both names. GG-2201 (players follow the game too much), GG-2155 (period links) are open: name them if you touch them. `who_plays_nhl.py` says a team read from scratches alone can look healthier than usual: the same trap waits here. Memory: 281 to 290 MB on a Mac for hockey players without the low-memory switch, 159 with it. `spread_shrink.py` is off under the end game. (Baseball has a file of the same name as hockey's `board_draws_v1.py`; it warns about itself and is not this block's.)

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M6; RESULT_W178_5.md; RESULT_W179_3.md; RESULT_W181_3.md; RESULT_W182_4.md; RESULT_W184_2.md; `12_EXPLORATORY/connection_186/PILOTS.md`; GG-2188, GG-2205; DOCTRINE 1c.

1. Expert sheet and SPEC (~20 min). Who is out, as a chance and not a list: played last game, missed one, missed two or more, not yet dressed this season, traded. What the price does with a chance.
2. Fit and check the chance (~35 min). 2022-23 to 2024-25 fits, 2025-26 judges; this season is shown only (the pilot read it): does "15% plays" mean 15%? Goalies apart. One line for the NBA from its box files, reported only.
3. The price with it (~50 min). Goals, spreads and winners, 2022-23 to 2025-26, each season scored with weights and chances fitted on the other three (never the shipped `LIVE` weights in `team_form_nhl.py`: they were fitted on all four), four ways: unknown (today since 12-29), last-game chance, the old injury file on the days it exists, and who really played as the ceiling.
4. The goalie (~20 min). The board reads the day's goalie file; a row says which goalie, from which file, how old. A game with none says so.
5. Pairs under the new last five minutes (~40 min). Measure 184.2's refused hockey pairs on the end-game draws the way 181.3 did (link in the draws against history, in cents); the kinds that hold are allowed, the rest stay refused with the reason on the row.
6. One slate (~15 min). A real December slate end to end on the server's own runner, dry, low-memory switch on: every line, player and pair before and after, peak memory.

The bar: the last-game chance is no worse than "unknown" on any family and keeps at least half of the gain that knowing who really played gives, both with intervals; stated chances are within 3 points or two standard errors, whichever is wider, in every group of 200 or more; at least one kind of player pair is allowed again; under 300 MB. If time runs short: cut the NBA line in step 2.

Output: RESULT_W186_2.md, SPEC, the four-way table, the pair table, tests, one slate.

Handoff (/session-end): what the price loses without the injury page and how much comes back, pairs allowed and refused, peak memory, choices moved, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W186.3 — DOWN: NBA PLAYERS, FORM WEIGHED RIGHT AND ONE SET OF MINUTES

```
W186.3 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w186-3-nba-form", cd into it, then: python3 scripts/session_start.py W186.3
SUBJECT: The NBA player price: how much a cold or hot stretch counts, and the same minutes in the game and the prop
BACKLOG: S-18, S-20
BET TEST: none
PURPOSE: DEPTH D4 (NBA). Turning on the better player price (185.4) moved Jokic's 20+ points from 62% to 39% while the market said 76%; he scored 32. It read five quiet games as the new Jokic. The window's pilot says that is a fault, not one night: when a star's last five sit four or more points under his season, his next game lands near his season (23.24 scored; season 26.33, last five 19.43). For everyone else recent games do help. One rule is being used for both. The game and the prop also still use different minutes (GG-2203).
EXPERT: the head of NBA player props at a sportsbook; would reject a form weight fitted on all players and used on stars, and a mean that improves while the tails the market sells get worse.
IF IT WORKS: the second NBA price can go live without mispricing the players people bet on most, and every points line, pair and team total built from players moves with it. If no form rule beats the season average for stars, stars get the season average and we say so.
DECIDES DIFFERENTLY: the 13 NBA player cells and every NBA pair at T1 to T3 for any player in a cold or hot stretch; shown on 12-28's slate, Jokic first, before and after.
TRAVELS: down to every NBA player line, pair and team total · across: the same star check run once on football and hockey player means, reported · back up: each row carries its season part, its form part and its minutes, so a miss names its cause
ASSETS: nba_player_price, nba_shot_volume, nba_players_follow_pace, nba_star_out_shares, nba_total, board_second_price
PILOT: stars after a cold week, plain season average squared miss 96.9 against 110.4 for the last five games `12_EXPLORATORY/connection_186/PILOTS.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M1 > judge M10
TRUTH: NBA player points checked against team scores, 0 of 15,552 differ (window, Wave 184)
METHODS: M1 (calibration by group), M2 (player layers), M10. Work as the leading expert in player projection.
Inputs:
- `src/prediction_market_bot/nba_engine/` (`shot_volume.py`, `props_v2.py`, `shrunk_means.py`, `prop_minutes.py`, `follow_game.py`), `src/prediction_market_bot/board_draws/box_sources.py` (`_tries`, `nba()`). Repo read.
- `12_EXPLORATORY/per_minute_184/` and `12_EXPLORATORY/nba_as_one_185/` (`together.py`, `one_game.py`, results), `12_EXPLORATORY/one_game_183/minutes_ten.py`, `12_EXPLORATORY/connection_186/nba_form.py`. In git.
- NBA box files: main folder `exp_output/NBA_EVENTS/raw/` or `data/raw/nba_props/` in an older worktree on this Mac. Saved 2025-26 prop quotes as used by 184.4 (13,550 quotes).

Known limits: the pilot uses points only and season averages, not `props_v2`; whether the fault sits in the form factor or in the season part is step 2's question. The factor is held to 0.85 to 1.15, so it cannot alone take 22.6 to 18.4: `_tries` also replaces minutes and means with `props_v2`'s. `PM_NBA_TRIES` was fitted on 2021-22 to 2023-24, so the comparison favours the old version. The star line of 22 points and the gap of 4 came from 2025-26 and 2026-27: declare your own on the fit seasons. 184.4: form terms on rebounds, assists and threes add nothing measurable; do not re-open them. `props_v2.py` is read by a live logging arm and by EXP-047's neighbours: do not edit it, build beside it. GG-2181 and GG-2203 (roster keeps traded men, misses players), GG-2210 (17 games saved twice in the refreshed box file), GG-2211 (steals and blocks), GG-2190 (accented names, a frozen arm: leave it), GG-2176 (lineup reader), GG-2192, GG-2200: name any you touch. No NBA prop price, fill or settlement from 2026-11-01 on is read, except the quotes already printed in 185.4's own 12-28 replay log. Points were cut to fit the team on about a quarter of rows. `box_sources.py` says of itself that it was not verified on the server when written; GG-2188 (hockey's goalie input, same file) is 186.2's.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2; RESULT_W184_4.md; RESULT_W185_4.md; RESULT_W180_1.md; `12_EXPLORATORY/connection_186/PILOTS.md`; GG-2203; DOCTRINE 1c.

1. Expert sheet and SPEC (~15 min). Trace Jokic 12-28 through the code: every step from his box lines to 18.4, with the number after each step.
2. Diagnose (~35 min). On 2021-22 and 2022-23: our mean against what happened, by star or not, cold, level or hot stretch, minutes steady or changed. Which step makes the miss.
3. Build (~50 min). One declared rule in `player_form.py`: how far form may move a mean depends on how settled the player is (minutes, usage, games) and on whether his minutes changed or only his shooting. Behind a new switch, on top of `PM_NBA_TRIES`.
4. One set of minutes (~30 min). The prop's minutes inside the game draw as the one version; keep it if the shared game's player means are no worse on every stat, else write why two.
5. Judge once (~30 min) on 2023-24 and 2024-25 together; fit on 2021-22 and 2022-23. 2025-26 is shown beside, marked already seen (the pilot used it). Squared miss on each stat for all, for stars, for stars in a cold week; the chance of 20+, 25+ and 30+ against what happened; distance to Kalshi on 184.4's 2025-26 quotes. Margin and total unchanged.
6. The slate (~20 min). 12-28 through 185.4's end-to-end replay with the new switch: Jokic and the ten biggest movers, the 13 cells' choices, peak memory (283.5 MB on a Mac; 296.8 on the server on 12-30 with six games, cap 300: add nothing, and save some if you can).

The bar: stars in a cold week miss by less than with `PM_NBA_TRIES` alone, 90% interval below zero; all players no worse on any stat; 20+ and 25+ for stars within 2 points of what happened; margin and total identical; under 300 MB. If time runs short: cut the football and hockey star check.

Output: RESULT_W186_3.md, SPEC, the Jokic trace, the group table, the switch with tests, the slate.

Handoff (/session-end): where the fault was, miss for stars and for all before and after, minutes verdict, distance to Kalshi, choices moved, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W186.4 — ACROSS: DOES WAITING PAY IN BASEBALL, AND IN THIS SEASON'S FOOTBALL

```
W186.4 - EXECUTION - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w186-4-rest-baseball", cd into it, then: python3 scripts/session_start.py W186.4
SUBJECT: The resting arm on a full season of baseball props, and on football's September and October games
BACKLOG: S-22, S-19, S-12
BET TEST: routing
PURPOSE: EXECUTION E2 (MLB, NFL). Waiting is the only arm that has paid on a past season, and only on NBA points and threes. 185.3 ran the same rule on ten more kinds: none passed, seven ran out of games. Baseball has about 2,400 games a season and five kinds of player prop people buy off their phones, and nobody has tried it there. Football's closest (receptions unders, +2.08c, error 1.02) was 24 games short, and Kalshi lists 108 games of this September and October on which this rule has never been run (W109.4 scored a small sample at the ask: name any overlap).
EXPERT: the head of cross-market execution at a trading firm; would reject a rule tuned until baseball passes, and a "confirmation" that mixes the games that suggested the idea with the new ones.
IF IT WORKS: a kind that passes joins the resting arm in the choices the day it lands; baseball's is ready for Opening Day. If baseball fails on this many games, waiting is closed there as tested (parked for R&D) and the arm stays an NBA habit.
DECIDES DIFFERENTLY: five baseball prop kinds at T2 and football receptions and passing yards at T2: each gets a REST answer, a no, or "short" with the number it needs.
TRAVELS: down to every kind that passes · across: this is that link · back up: two lessons files the trees and the nightly update already know how to read
ASSETS: resting_choice, rest_choices, cost_in_choice, mlb_game_price, nfl_player_price
TRUTH: football prop settlements checked against box scores, 0 of 194 differ (185.3); baseball's check is step 2, before anything is scored
Power: baseball, 900 games, error like the NBA's (0.68c on 977): 1.5c shows at 80% before the correction, about 2.2c after it. Football: early weeks use last season's games to choose the strike (declared here, before any pull; the offer rule is unchanged), so about 97 games, error near 1.25c: 2.7c shows before the correction, about 3.1c after. Weeks 4 on are shown apart. Restate both from quoted games before scoring.
METHODS: M3 (execution), M4 (many kinds), M9 (polite pulls), M10. Work as the leading expert in cross-market microstructure.
Inputs:
- `12_EXPLORATORY/resting_everywhere_185/` and `12_EXPLORATORY/resting_184/resting.py`: 185.3's code to reuse. In git. Copy both scripts into your folder (the calls they make are costed on the next line, 85 minutes): the originals stop at 2026-08-01, read season 2025 and skip baseball. Baseball: both starters for `KXMLBKS`, and at most 5 players a kind a game, drawn by seed.
- Kalshi's public past markets and one-minute prices, listed at `historical/markets?series_ticker=...` and priced at `historical/markets/<ticker>/candlesticks` (no key): `KXMLBHIT`, `KXMLBHR`, `KXMLBTB`, `KXMLBKS`, `KXMLBHRR` for 2026; `KXNFLREC`, `KXNFLPASSYDS` from 2026-09-01 to 2026-10-31. At most 20,000 calls at 4 a second, about 85 minutes in the background, saved per game so it resumes.
- Baseball box scores: the main folder's `exp_output/MLB/` if it holds 2026; if not, the free MLB stats service already registered as `mlb_statsapi` (one call a game, 1 a second, 15 minutes for 900 games). It also gives the posted nine and the first pitch.
- `src/prediction_market_bot/quant/money.py` (`fee_rate(..., side="maker", at=<game day>)`): baseball's fee changed on 2026-08-07 and again on 2026-12-14. `kalshi_fees_w92.json` is dated and is not a source.

Known limits: which strike a player gets must come from earlier games only, as in `pull.py`. A baseball lineup is posted 2 to 4 hours before the game, so a bid placed at 240 minutes can sit on a man who does not play: report how such bets settled and how many there were, do not drop them. Many baseball games start in the afternoon: 240 minutes before is morning, so check the book is two-sided and state power from quoted games, not listed ones (185.3's lesson). `12_EXPLORATORY/scorer_rest/` already rested YES bids on scorers (-0.5c a fill at worst place). Football's two hypotheses come from 2025-26: the new games are judged alone first, and only then shown pooled. 185.3's football numbers used games from 2025-10-06 on. `12_EXPLORATORY/who_pays/pull.py` sampled `KXMLBHIT` from September for another question: name any overlap. GG-2199: strike numbering. GG-2208: 429 means wait. `kalshi_fees_w92.json` is undated and never read. No game from 2026-11-01 on is touched.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M3, M4, M9; RESULT_W184_3.md; RESULT_W185_3.md; `resting_everywhere_185/SPEC.md`; `12_EXPLORATORY/connection_186/PILOTS.md`; GG-2199, GG-2208.

1. SPEC, committed before any price is pulled (~25 min). The rule is 184.3's, unchanged (one cent inside, 240 to 30 minutes, spread 2c or more, worst place in line). Baseball: five kinds, both sides, one correction over all ten; a fixed random sample of games drawn before any score. Football: two one-sided hypotheses (receptions under, passing yards over) on this season's games only, their own correction; strike choice in weeks 1 to 3 from last season's games.
2. What exists, then the pull (~80 min, runs while step 3 is written). One table: games listed, two-sided at 240 minutes, median spread, trades. Settlements against box scores on 200 markets a sport.
3. Judge once (~35 min). Worth per order sent, by kind and side; errors by game; both halves; at the ask beside it; before and after the August fee change apart.
4. Who overpays (~20 min). How often the side people like to buy wins against the middle price, by kind. One paragraph a sport.
5. Hand it over (~20 min). `resting_mlb.jsonl` and `resting_nfl_new.jsonl` in 184.3's row format, `check_lesson` clean; fails and shorts are rows too, marked `passed: false`.

The bar: every kind has worth, error, games and verdict; the correction covers all baseball kinds together; football's verdict is from this season's games alone; the rule is unchanged. If time runs short: cut `KXMLBHRR`, then `KXMLBTB`.

Output: RESULT_W186_4.md, SPEC, the table of what exists, two lessons files, the pull with a resume, one baseball and one football game before and after.

Handoff (/session-end): kinds that passed, failed, or are short and by how many games; football's new-games verdict; bets on men who did not play; `travelled:`; size of `_raw/`; what was not verified; the LIBRARY: line.
END OF BLOCK
```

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

