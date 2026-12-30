# Active queue — the only prompt file to read

> **Wave 186 is landed (#979). Wave 187 is ready: four blocks.**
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

## ▶ NOW — WAVE 187 · SW-12 · four blocks, 187.1-187.4: the better prices get their facts on time and go live

**What this wave is.** Wave 186 fixed prices and moved no pick. Look at what is in the way and it is mostly not the model. The better NBA price trims its own stars and is almost too big for the server. Football already has a term for missing starters, and its list is empty: 0 of 16 games filled in week 17. Hockey's goalie and the lineups reach the server hours after they are published, often after the puck drops. And the game-line cells cannot learn from last night's results. This wave fixes those four. It builds no new model: each block gives something we own the last thing it needs.

| Block | Link | Today, measured | After |
|---|---|---|---|
| 187.1 | **Down:** the better NBA price, fixed and live | stars lose about 1.5 points to a trim; 296.8 MB of 300 on six games | stars priced on their real minutes, a 12-game night under 270 MB, on beside the old price |
| 187.2 | **Down:** football, the missing starters | the margin has a starters-out term with an empty list; the benched passer is still priced | the list is fresh every week and feeds both the margin and the player lines, through the playoffs |
| 187.3 | **Across:** news on time, then hockey priced with its goalie | goalie and lineup files reach the server at 03Z to 05Z, after most games start | files there within 15 minutes of landing; hockey re-priced once its goalie is known |
| 187.4 | **Back up:** game lines learn from last night | 23 player cells can learn; no game-line cell can | 24 game-line cells read their own results each morning, inside fixed limits |

**What it moves:** DEPTH (187.1 to 187.3), PROOF (187.4). **What it leaves out, on purpose:** a second look at baseball total bases (+3.69c, a near miss on 384 games: it needs a season of price pulls on a Mac that is being emptied, and baseball is months away); parlays (184.5: no kind pays yet); sizing (nothing earns a size); anything that needs a lot of new data, because storage comes first this week.
**Pushback:** (1) The window tested first whether our NBA number should pick a prop's side, on about 9,900 of last season's quotes. It should not: mixed into Kalshi's price it gains nothing. So 187.1 does not try; it fixes the price for the game, the pairs and the totals, and better player averages stop being sold as a way to pick props. (2) Football's starters-out term was borderline when it was fitted (180.2: -2.0 [-4.1, +0.0]), and the closing line already knows who is out, so 187.2 repairs our price and is not a bet. (3) 187.4 will change few answers this month: 327 of 330 line choices are "no bet", and an arm needs 30 good nights to switch on. It is here because every night without it is a night of results thrown away. (4) Almost every arm is "no bet" today, so few picks will move even if all four work. The one arm that has paid, waiting on NBA points and threes, is ready and needs Earl's yes, not a terminal.
**Connector:** all four. At landing the window runs each sport's second price on the server, dry first, and shows Earl one real game a sport.
**Directives:** D-01, D-04, D-08, D-28, D-34 to D-41.
**Earl's list:** EL-10 (pipes feeding each other, all four), EL-11 (one game a sport: 187.1 to 187.3).
**Audit:** read-only audit agent, 12-30, all four blocks: all four sent back and fixed. The ones that mattered: 187.2 would have rebuilt a starters-out term Wave 180 already fitted and counted the same men twice (the real fault is an empty list); 187.3's pass would have run before the goalie file ever reached the server, so getting news there on time is now its first job; 187.4 would have replayed a season its choices were fitted on, and claimed 33 cells when 9 are sealed; 187.1 aimed its memory cut at the wrong place.
**Run by the window:** `12_EXPLORATORY/connection_187/PILOTS.md`, three pilots (two on 2,974 football games, one on last season's NBA quotes), code beside them; Wave 186's four results read in full; the second hockey price run dry on the server (328 of 328 markets, peak 209 MB) and football's (379 markets, peak 237 MB on one game).
**Already ours:** used: `blow_center` and the judge of 186.3, 185.4's bundle, `nfl_game_rating` with 186.1's dated starters, the NBA late pass, 184.2's end game, Wave 180's starters-out term, `apply_inactives`, the news poller built in 181.7, `fresh.py` and the nightly results job. Not used, on purpose: `leaf_map.json` as proof (173.7); the "out last game" chance for hockey (186.2: hypothesis closed, parked for R&D); a new form rule for stars (186.3: missed its bar).
**If it works / if it fails:** one line in each block.

**Pillars:** DEPTH (187.1, 187.2, 187.3) · PROOF (187.4).

**Dependencies:** none. Every block starts now. No block reads another's output.

**Rules for all four.** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md`, `/session-end`. Start with the START line. Expert sheet before code. One declared version is judged; every other version tried is listed. Shadow only: no order of any kind, demo included, no install, Kelly 0, $0 spent. Terminals do not touch the server: prepare the box key, the window runs it.
**Storage comes first (Earl 12-29).** Copies are now capped and cleaned by the launcher: use the START line, never a hand-made copy. Check `df -h ~` first: under 14 GB free, stop and say so. New raw data at most 200 MB a block, only in your own exploratory folder under `_raw/`; report its size. Delete nothing outside your own copy. Do not touch PM-data, PM-moved-aside, ~/PMBackup, ~/PMOffloadTmp or ~/PredictionMarketEvidence, or any old copy.
**Load on the Mac.** Four terminals and the storage jobs share it. At most 4 parallel processes, and none during your prepush. Run tests in the foreground, only for files you changed.
**Known failures.** 15 tests in `tests/test_copies.py` may fail on this Mac on main too (GG-2215). Report them; do not fix them here.
**Nothing live moves when you merge.** A file a running job reads changes only behind a switch, default OFF, with a test that OFF is byte-identical. No test touches the network. Exploratory scripts write only through `safe_out`.
**Finished = decisions change.** Your handoff has a `travelled:` line and one real game showing before and after: every price that moved, and the choices re-run with the count that changed, zero included. "Better but nothing changed" is reported as not finished.
**Strike numbers.** Through 2025-26, NBA and NFL suffix N means over N.5; this season over N-0.5 (GG-2199). Use the `floor_strike` of the listing or `legs.parse_ticker`, never the digits in the ticker.
**Seals.** No outcome of a frozen test's own population is read: H-POOLED-1 (`12_EXPLORATORY/exec_backfill/sealed.py`), H-EXEC-4's fill outcomes, router-v2 / LEAF-MAP-FWD arms. No price path, fill or settlement of an NBA player prop from 2026-11-01 on is read by anyone: 185.1's test needs them. Box scores of any date are fine. EXP-037, 038, 039, 047, `live_v3.py`, `v3_params.json`, `leaf_map.json`, `frozen.py` and the `NHL_MUSE_DIR` setting are not edited.
**The repo is public.** Muse's quotes and page text never go into it: dates, names and verdicts only.
**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `job_memory_fit.py`, `box_tasks.py` (one literal key a line), `HYPOTHESIS_DOCTRINE.md`, `ASSET_REGISTRY.toml`, `deploy/board_switches_184.env`: your own rows only. `src/prediction_market_bot/board_draws/box_sources.py`: your own sport's function only. A new switch needs a row in `running_inventory.py` and `job_memory_fit.py`, and in the key list its test compares. `*.jsonl` and `*.csv` are ignored by git: `git add -f` your own small file. `CONNECTION_MAP.*` and `ASSET_BOARD.md` are generated: regenerate, never hand-merge.

| Block | Owns |
|---|---|
| 187.1 | `src/prediction_market_bot/nba_engine/joint.py`, `src/prediction_market_bot/nba_engine/who_plays.py`, `src/prediction_market_bot/nba_engine/shot_volume.py`, `src/prediction_market_bot/nba_engine/player_form.py`, `scripts/board_draws_produce.py`, `prop_decision` in `src/prediction_market_bot/board_draws/challenger.py`, new `12_EXPLORATORY/nba_live_187/` |
| 187.2 | new `src/prediction_market_bot/nfl_engine/who_is_out.py`, `src/prediction_market_bot/nfl_engine/game_rating.py`, `src/prediction_market_bot/nfl_engine/player_layer.py`, `src/prediction_market_bot/nfl_engine/player_usage.py`, new `12_EXPLORATORY/nfl_out_187/` |
| 187.3 | `.github/workflows/muse_live_refresh.yml`, `src/prediction_market_bot/nhl_engine/board_draws_v1.py`, new `scripts/run_nhl_late_reprice.py`, new `deploy/cron.nhl_late_reprice`, new `12_EXPLORATORY/nhl_goalie_187/` |
| 187.4 | `src/prediction_market_bot/decision_trees/line_answers.py`, `src/prediction_market_bot/decision_trees/arm_costs/fresh.py`, `scripts/results_back.py`, new `12_EXPLORATORY/lines_learn_187/` |

---

### W187.1 — UP: NBA, THE BETTER PRICE FIXED AND SMALL ENOUGH TO GO LIVE

```
W187.1 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w187-1-nba-live", cd into it, then: python3 scripts/session_start.py W187.1
SUBJECT: The NBA second price: stars no longer trimmed, threes no longer high, and a 12-game night that fits on the server
BACKLOG: S-18, S-01
BET TEST: none
PURPOSE: DEPTH D4 (NBA). The better NBA price has been ready since Wave 184 and has never run live, for two reasons. It is wrong on stars: the game draw trims expected minutes for blowouts and takes about 1.5 points off each of them (186.3 found it; with the trim centred our price stands 6.85c from Kalshi's instead of 8.70c). And it is too big: 296.8 MB of a 300 MB limit on a six-game night. Fix both and it runs every night beside the old one, which is the last step before it can lead.
EXPERT: the head of NBA player props at a sportsbook; would reject a trim removed for everyone because stars were wrong, and a memory cut that changes a price.
IF IT WORKS: the second NBA price goes on the night the window sees it fit, and team totals, spreads, pairs and the player rows all come from one game with the right minutes. If the trim fix fails on any stat, that stat keeps today's version and the memory cut still ships.
DECIDES DIFFERENTLY: the 26 NBA cells' second price, their two-leg pairs and team totals, on every night from the day it is on; counted on the 12-28 slate, before and after. A player prop's own side will NOT move: it follows the market's ladder, and the window's pilot says our number should not change that (weight +0.074, no gain).
TRAVELS: down to every NBA game line, player row and pair · across: football and hockey draws also trim for blowouts: one line each, reported only · back up: rows carry the minutes used in the game and in the prop, so a miss names which one
ASSETS: nba_player_price, nba_shot_volume, nba_settled_form, board_second_price, board_low_mem, parlay_pairs
PILOT: centred trim stands 6.85c from Kalshi against 8.70c today; points squared miss -0.70 [-0.86, -0.54], stars -1.96 [-2.64, -1.27], threes +0.005 worse `12_EXPLORATORY/nba_form_186/RESULT_W186_3.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M1 > judge M10
TRUTH: NBA box scores checked against Kalshi settlements in 186.3: 14,507 of 14,661 quotes matched; step 1 re-checks 100 by hand against the listing's `floor_strike`
METHODS: M1, M2 (engines), M9, M10. Work as the leading expert in basketball simulation on a small machine.
Inputs:
- `12_EXPLORATORY/nba_form_186/` (the judge, the trim approximation, the walk) and `12_EXPLORATORY/nba_as_one_185/` (the bundle end to end). In git.
- `src/prediction_market_bot/nba_engine/shot_volume.py`, `src/prediction_market_bot/nba_engine/player_form.py`, `scripts/run_board_engines.py`. In git.
- NBA player boxes for 2021-22 to 2026-27 to date, from the store 186.3 used (its SPEC names it). Box scores of this season are allowed; this season's prop prices are not.

Known limits: the trim-only version was not judged on its own in 186.3: the centred trim lives inside `PM_NBA_SETTLED_FORM`, whose form rule failed, so it needs its own switch. The trim's maths is in `src/prediction_market_bot/nba_engine/joint.py` and it is wired in two more places: the NBA function in `box_sources.py` and `src/prediction_market_bot/nba_engine/who_plays.py`, which the late pass uses. Miss the last one and the old trim comes back every evening. 186.3's judge approximated the trim with one game's blowout share (0.37): use the draw itself here. Threes got worse without the trim because our threes average already runs 0.03 to 0.06 high: fix that first or the same bar fails again. GG-2212: `prop_decision` in `src/prediction_market_bot/board_draws/challenger.py` compares floats exactly, so a side can come from rounding (32 of 63 changed sides on 12-28). GG-2192 is open: players follow the game's pace only behind a switch. A long star who is on a minutes limit was never checked.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2; RESULT_W186_3.md; RESULT_W185_4.md; `12_EXPLORATORY/connection_187/PILOTS.md`; GG-2203, GG-2212; DOCTRINE 1c.

1. Expert sheet and SPEC (~20 min). Trace one star from expected minutes to the drawn minutes to the price. Declare the trim's new form and the threes correction, the fit seasons (2021-22 to 2024-25) and the judge (2026-27 to date, box scores), before any score.
2. Threes (~25 min). Why the average runs high (attempts or makes), corrected at its source, not with a flat cut.
3. The trim (~45 min). Its own switch: blowouts still move minutes from starters to the bench, but a player's average stays what the prop was priced on. Judge once: squared miss on points, rebounds, assists and threes, all players and stars, 90% interval by game; stars' 20+, 25+ and 30+ against what happened.
4. Memory (~50 min). The build loop already frees each game, and four games cost nearly what nine do (283.5 against 286.6 MB on a Mac): the cost is what is loaded before game one. Measure that (team history, player boxes, the second forecaster) and load less of it. Every row identical to the last digit, on 6 and on 12 games.
5. Rounding (~10 min). GG-2212 fixed with a stated tolerance, behind a switch, off byte-identical.
6. One slate (~20 min). 12-28 end to end, bundle on: every price, pair and team total before and after, Jokic's row by hand, choices re-run.

The bar: points better with the interval below zero and no stat worse, stars' 25+ within 3 points of what happened and 20+ nearer than today's 11.5-point gap (49.9 said, 61.4 happened); the late pass carries the same trim (tested); a 12-game night under 270 MB with identical rows, 230 is the hope. If time runs short: cut the 30+ tail and the across line.

Output: RESULT_W187_1.md, SPEC, the score table, the memory table, tests, one slate.

Handoff (/session-end): stars' miss and tails before and after, peak memory on 6 and 12 games, prices and choices moved, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W187.2 — DOWN: FOOTBALL, THE MISSING STARTERS

```
W187.2 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w187-2-nfl-out", cd into it, then: python3 scripts/session_start.py W187.2
SUBJECT: Football's list of who is out, filled every week and read by the margin and the player lines
BACKLOG: S-20, S-28, S-19
BET TEST: none
PURPOSE: DEPTH D4 (NFL). Our football margin has had a term for missing starters since Wave 180, and it runs on nothing: in the live ratings file week 16 has absences for 6 of 16 games and week 17 for 0 of 16. The player lines have the same hole twice over: the inactives feed was retired with the team sites, and a quarterback change moves the game while the benched man keeps his passing lines (GG-2214). The public injury file is alive (week 17 is in). The playoffs start in about ten days, when missing men matter most.
EXPERT: the head football trader at a sportsbook; would reject counting the same man twice, using who actually sat, and a term nobody noticed was empty.
IF IT WORKS: every football line and player row is priced off the men who will play, and an empty list turns the scan red instead of passing as a healthy team. If the size of the margin term is not clear on fresh lists, today's fitted term ships as it is with its list filled, and we say it is unproven.
DECIDES DIFFERENTLY: the football game-line and player cells in the second price on every game with a listed starter out or a new passer; shown on one of each, before and after.
TRAVELS: down to every football side, total, player and pair · across: one small file, "listed out before the game", that any sport can fill, and one check that says when a factor's input is empty · back up: each price row says who it assumed out and from which list
ASSETS: nfl_game_rating, nfl_who_starts, nfl_player_price, nfl_inactives_shares, nfl_players_follow_team
PILOT: listed-out count misses by 12.955 against 12.988 today (a plain rating with no such term), squared -0.86, 90% [-1.95, +0.18], close 12.489; +0.67 points a starter (error 0.19) `12_EXPLORATORY/connection_187/PILOTS.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M1 > judge M10
TRUTH: football results checked against final scores, 0 of 2,754 differ (Wave 183); the list is checked against snap counts in step 2
METHODS: M1, M2 (engines, availability), M9, M10. Work as the leading expert in football rating models.
Inputs:
- `src/prediction_market_bot/nfl_engine/game_rating.py` (the `starters_out` term), `12_EXPLORATORY/nfl_rating_180/build.py` (`units_out`, how it was filled), `data/reference/nfl_game_ratings.json` (the live file), `12_EXPLORATORY/nfl_passer_181/weekly.sh` (the weekly rebuild). In git.
- `src/prediction_market_bot/nfl_engine/player_layer.py` (`apply_inactives` takes any {team: [names]}). In git.
- nflverse public releases: `injuries_<year>` (2013 to 2026), `snap_counts_<year>`, `roster_weekly_<year>`, `players`, `schedules/games.csv`. About 45 files, under 60 MB, 5 minutes.
- `12_EXPLORATORY/nfl_playoffs_186/` (the walk-forward miss with dated starters) and `data/reference/nfl_qb_change_dates.csv`. In git.

Known limits: men on injured reserve are not on the injury report; whether `roster_weekly` carries a reserve status, and from which day it is public, was NOT checked: check it first, and use the injury list alone if it does not. The 2025 and 2026 reports have no time stamp: a listing counts as known from the team's last report before game day, whatever the weekday, never earlier. A man out for weeks is partly in the team's rating already. The pilot scored against a rating without this term, so expect less than -0.86. "Missed the last game" alone is weak: do not use it in place of the list. GG-2184 (playoff games dropped) was fixed for live inputs in 186.1: keep it so. EXP-037 to 039 read the matchup book: do not touch it.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2; RESULT_W186_1.md; RESULT_W180_2.md; `12_EXPLORATORY/connection_187/PILOTS.md`; GG-2214, GG-2189; DOCTRINE 1c.

1. Expert sheet and SPEC (~20 min). Why the list emptied (which step, which week, who should have been told). What is public by the 07:05Z and 14:30Z runs on a game day. Whether reserve status exists.
2. The passer (~35 min). A named starter takes the passing lines and the benched man leaves, from 186.1's dates. This closes GG-2214 and waits for nothing else here.
3. The list (~40 min). A new file, `who_is_out.py`: team, week, man, unit, usual share of snaps, status, known since. Against snap counts: how many listed Out played, how many who sat were on no list. It feeds `starters_out` and `apply_inactives` both; an empty or week-old list is RED in the scan and says so on the row.
4. The margin (~45 min). Three ways on the same games, walk forward from 2018, each season with sizes from earlier seasons: no term, today's term with the list filled, and one plain count REPLACING today's term, never added to it. Against the close.
5. The player lines (~25 min). A listed-out receiver, back or tight end passes his share to the men behind him.
6. The bundle and two games (~20 min). One game with a new passer and one with lopsided absences, every price and choice before and after.

The bar: in a replayed change game the named starter carries the passing lines and the benched man none; weeks 1 to 17 of this season have a filled list for every game; the term that ships is no worse than no term, and is called proven only if its 90% interval is below zero. If time runs short: cut the plain count in step 4.

Output: RESULT_W187_2.md, SPEC, the list check, the three-way table, tests, two games.

Handoff (/session-end): games with a filled list before and after, the term's size and interval, sat but on no list, choices moved, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W187.3 — ACROSS: NEWS ON TIME, THEN HOCKEY PRICED WITH ITS GOALIE

```
W187.3 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w187-3-news-goalie", cd into it, then: python3 scripts/session_start.py W187.3
SUBJECT: Lineups and goalies reach the server before the game, and hockey is re-priced when its goalie is known
BACKLOG: S-19, S-01
BET TEST: none
PURPOSE: DEPTH D4 (NHL, NBA). The goalie is the biggest single fact in a hockey price and we never have it in time. Two reasons, one behind the other. The copy from Muse's archive to our repo runs on GitHub's own timer and lands at 03Z to 05Z most nights, after most games have started; the poller that fixes this was built in Wave 181 and is off. And our scheduled board runs are at 07:05Z and 14:30Z, so even a prompt file would find nobody awake: 0 of 9 games had a named goalie at 14:30Z, 6 of 6 open games had one at 22:30Z. The NBA already has a pass that re-prices a game when its news changes. Hockey has none.
EXPERT: the head of trading operations at a sportsbook; would reject a replay that uses when news was published instead of when we had it, and a goalie read that quietly uses last night's man.
IF IT WORKS: every sport's daily news is on the server within about 15 minutes of landing, and every hockey game gets a second price with the right goalie before it starts. If the goalie page is late or missing, the row says "not named" and nothing is overwritten.
DECIDES DIFFERENTLY: the 16 hockey cells that log at T1 to T3 on every game whose goalie is not the one assumed, and the NBA's late pass on every slate whose lineups now arrive in time; shown on a replayed December evening.
TRAVELS: down to every hockey line, player and pair · across: the same poller carries NBA lineups and anything Muse adds later · back up: each row says who the goalie was, from which file and how old, so results split by named and not named
ASSETS: nba_late_reprice, nhl_game_price, nhl_endgame, nhl_player_price, parlay_pairs, near_start_look
PILOT: goalies named on 6 of 6 open games at 22:30Z against 0 of 9 at 14:30Z today on the same slate; with the name, lines move 0.63c on average, 2.8c at most `12_EXPLORATORY/nhl_whole_186/RESULT_W186_2.md`
CHAIN: load M9 > diagnose M10 > build M9 > calibrate M1 > judge M10
TRUTH: hockey results checked against box scores, 0 of 2,788 team sides differ in 2025-26 (`12_EXPLORATORY/switch_on_184/TRUTH_NHL.json`); the goalie who really started is in the same store
METHODS: M2 (availability), M9, M12, M10. Work as the leading expert in getting late news into a price on a small machine.
Inputs:
- `.github/workflows/muse_live_refresh.yml` (the poller: its four marked lines) and the notes at its top on why it is off. In git. The commit times of its past copies are in git log.
- `scripts/run_nba_late_reprice.py` and `deploy/cron.nba_late_reprice` (the pattern): import its helpers, do not edit it. In git.
- `src/prediction_market_bot/nhl_engine/board_draws_v1.py` and hockey's function in `src/prediction_market_bot/board_draws/box_sources.py`; `12_EXPLORATORY/nhl_whole_186/` (the two-run slate, the source stamp). In git.
- The hockey event store: main folder `exp_output/NHL_EVENTS/`. Read only.

Known limits: the new goalie source's first run is 12-30 at 3:00 PM Pacific (23:00Z) and no live file has been seen: accept both source names. The NBA pass works from a saved inputs file that is written for the NBA only: hockey must save its own beside its draws; a full rebuild took 172 seconds for six games. The NBA line runs at :00, :15, :30 and :45 and skips when `/tmp/board_engines.lock` is held: hockey takes other minutes and waits for the lock, so neither starves the other. The goalie's worth was partly measured: -0.0006 [-0.0015, +0.0002] on 2025-26 (182.4), not clear, so expect a small number. 186.2's "played last .457" counts relief men too and is not how often a starter starts again: measure that. GG-2176 and GG-2192 are the NBA's and stay as they are. `NHL_MUSE_DIR` is not moved. `box_sources.py` still says it was not verified on the server when written; hockey's dry run there on 12-30 read it fine (328 of 328 markets). The poller changes a live workflow: prepare it, the window turns it on.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M9, M12; RESULT_W186_2.md; RESULT_W182_4.md; GG-2188; `scripts/run_nba_late_reprice.py`; DOCTRINE 1c.

1. Expert sheet and SPEC (~25 min). For the last ten evenings: when each lineup and goalie file was read by Muse, when it was committed to our repo, when each game started. The share of games whose news was on time, NBA and NHL. This table is the "today" number.
2. The copy (~40 min). The poller ready to turn on: what it costs in runs a day, what happens when it fails, one alarm if a game starts with no file newer than that morning. Tested without the network. Prove it cannot loop, pile up or commit an empty change.
3. Hockey's pass (~55 min). Its own runner: only games not started, only when a goalie was just named or changed, same seed, one game in memory at a time, inputs saved beside the draws. Rows carry the goalie, file, age and pass.
4. A replayed evening (~30 min). 2026-12-19, pass by pass, twice: with files at the time they really LANDED here, and at the time the poller would have landed them. Games caught, prices before and after, seconds and peak memory.
5. What the right goalie is worth (~25 min). 2022-23 to 2025-26: the assumed goalie against the one who started, each season with weights from the others. Reported, not a gate.
6. Ready to install, not installed (~15 min). Cron, install and readback keys, registry rows marked paused.

The bar: with the poller's timing, every game with a goalie named at least 20 minutes before its start is re-priced before it starts, once per change; the NBA pass is byte-identical and never skipped because of hockey in the replay; peak under 220 MB. If time runs short: cut step 5.

Output: RESULT_W187_3.md, SPEC, the on-time table, the evening log, tests.

Handoff (/session-end): news on time before and after, games caught, prices and choices moved, peak memory, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W187.4 — BACK UP: GAME LINES LEARN FROM LAST NIGHT

```
W187.4 - PROOF - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w187-4-lines-learn", cd into it, then: python3 scripts/session_start.py W187.4
SUBJECT: 24 game-line cells whose arms move with their own results, each morning, inside fixed limits
BACKLOG: S-21, S-24, S-22
BET TEST: routing
PURPOSE: PROOF P1. The morning results job went live on 12-29 and settles every shadow row. Wave 185 built the piece that lets a result change what an arm is worth, for 23 player cells. No game-line cell is reached, and that is our biggest board: they ask two questions the player cells do not (our gap to the market, and the gap to the game's other lines), and `line_answers.py` reads the frozen file only. Until this is joined, a night of results on sides and totals teaches nothing.
EXPERT: the head of a trading desk's performance group; would reject worths that chase a week's luck, and a replay that knows how the season ended.
IF IT WORKS: 47 cells learn the same way, from one job, every morning, and an arm on winners or totals can earn its way on or lose its place by its own results. The 9 spread and puck-line cells stay frozen until H-POOLED-1 opens. If the replay is worse than the frozen file, the lines keep the frozen worths and we say which sport or price range did the damage.
DECIDES DIFFERENTLY: 24 game-line cells: replayed night by night over the second half of 2025-26, the count of answers that changed and what the changed ones paid. A rough run by the auditor says about 2 NBA and 4 NHL arms would have earned their way on by the season's end, and no football arm.
TRAVELS: down to every game-line row · across: what a cell learns is shared inside its family by the same pooling the player cells use; one job, one format, four sports · back up: this is that link
ASSETS: fresh_worth, line_choices_shared, results_back, cost_in_choice
TRUTH: Kalshi's settlements checked against final scores by the results job on 12-29: 0 of 2,526 differ
Power: 45,546 past line rows on file (NHL 23,145, NBA 16,229, NFL 6,172). A line arm's miss was about 5c a leaf (183.2); over a season of 1,000 games the replay detects 1.5c a bet; expected 0.7c, as on the props (185.5). UNDERPOWERED ON PURPOSE: the bar is "no worse", not "better"; the point is that these cells can learn at all, and the gain is judged forward.
METHODS: M4 (many cells), M5 (sequential evidence), M10. Work as the leading expert in online learning with noisy payoffs.
Inputs:
- `src/prediction_market_bot/decision_trees/arm_costs/fresh.py`, `line_answers.py`, `one_machine.py`, `scripts/results_back.py`, and the choices files `nba_lines.json`, `nfl_lines.json`, `nhl_lines.json` in `src/prediction_market_bot/decision_trees/choices/`. In git.
- `12_EXPLORATORY/learn_nightly_185/` (SPEC, replay, calibration). In git: reuse it, do not rewrite it.
- `12_EXPLORATORY/line_choices_183/` (`rows.csv.gz`: every past line row with its gap, ladder gap, arms and what they paid; SPEC and RESULT). In git.

Known limits: rows logged on the server before `PM_ONE_MACHINE` was on carry no gap answers, so they must be answered again from the saved game and the logged ladder, as known at that minute, or counted as unanswered; never filled with today's answer. `ladder_gap` needs the other lines' prices within 90 minutes. The frozen tests read `leaf_map.json`: untouched. This is not retraining (Hard Rule 4): no model, split or price moves, only an arm's worth, at most 1c a week. A night on or before a file's `as_of` date is already inside it and never counts twice. Parlay cells stay out. 327 of the 330 line leaves are "no bet" today (183.2), so most of what can change is an arm earning its way on after 30 good nights. The other three are hockey totals leaves used when we have no price of our own, and their rows are playoff games: a leaf with no price never carries a bet, fix that here. `board_ledger_settle.is_sealed` holds back every spread and puck-line row from 12-14 on (9 cells): they stay out. Six football cells have no past rows. If the history behind the 2025-26 choices lacks one-minute prices for a sport, say which and replay the rest.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M4, M5; RESULT_W185_5.md and its SPEC; RESULT_W183_4.md; DOCTRINE 1c; Hard Rule 4 in CLAUDE.md.

1. Expert sheet and SPEC (~20 min). What a night's lesson must hold for a line cell: cell, price range, gap, ladder gap, arm, paid, games. The same limits as 185.5, declared unchanged. Any limit that must differ for lines is written here, with the reason, before the replay.
2. The lesson (~50 min). `results_back.py` writes line cells in the same nightly file, answered as of the row's own time. A count of rows it could not answer, by reason. Under 250 MB on the server's ledger size.
3. The noise (~25 min). 185.5's planted arm that loses 2c went off in a median 22 nights: repeat it with the lines' own noise, do not assume it holds. The per-game noise of a line arm, by sport, and the planted-arm test on it: how long until a 2c loser goes off, and how often an honest 2c winner is switched off by luck.
4. The replay (~50 min). The committed choices were fitted on this same season, so they know how it ended: refit the starting worths on nights before 2026-01-01 only, with `12_EXPLORATORY/line_choices_183/learn.py`, then go night by night from there. NBA and NHL. Football has 64 nights on file and the rule needs 30 per arm: not replayed, say so.
5. Join it (~30 min). `fresh.py` today drops any cell that asks more than price: that is the line to change. `line_answers.live` reads today's worth behind `PM_FRESH_WORTH`; off is byte-identical; the row says the frozen worth, today's worth and the nights behind it.
6. Three by hand (~15 min). Three changed answers followed from the bet to the lesson to the new answer.

The bar: a planted 2c loser is off within 60 nights nine times in ten and a planted 2c winner stays on nine times in ten; the job stays under 250 MB; in the replay the moving worths pay no worse than the starting ones. Report how many answers changed beside what they paid: under 20 changed bets in a sport is "not tested", never "no worse". If time runs short: replay the NBA alone.

Output: RESULT_W187_4.md, SPEC, the replay table, the noise table, tests, three hand checks.

Handoff (/session-end): cells that now learn, answers changed and what they paid, rows that could not be answered, peak memory, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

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

