# Active queue — the only prompt file to read

> **Wave 189 is landed. Wave 190, this window's last, is ready: six blocks.**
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

**Changed 12-30 21:38 PT, Earl: "You have 1 more wave to go -- I'll give you a 6 block runway to wrap up."** Wave 190 is the last; what the table below still lacks after it is handed over by name in `NEXT_WINDOW.md`. Before that: the window ends when the table is met, not at a wave number. It is read from the code (`scripts/connection_map.py`) at every close. Two closes in a row where it does not move: the plan changes, unprompted. The window hands off early if its mistakes per wave climb.

| Measure | 12-30 | Handoff when |
|---|---|---|
| Cells whose tree decides on the sport's one game | 69 of 91 built (189), 0 read running | every cell that has a game behind it, logged beside today's decision; the rest named with the reason |
| Tree choices that look at our price | 20 of 365 | every choice where we have a price |
| Order streams whose fills change what a tree reads | 0 of 5 | 5 of 5 |
| Quant modules something running reaches | 14 of 36 | each of the 36 reached, or parked with its reason |
| Proven gains switched on | 7 of 22 | every one that fits on the server; the rest listed with their size |
| Skills one sport has and another lacks (ASSET_BOARD) | 7 holes | each filled, or closed with the reason |
| Auxiliary assets with a reader: PAM, Muse, parlays, sizing, exits, costs | partly; counted in 189 | each changes a row, or is parked with its reason |
| One push at the bottom of each sport moves everything above it | scoring only, in a test | a test per sport that fails when any price or decision stands still |

**Where layer 1 starts.** Earl, 12-30 17:12 PT, on why no cell reads the shared game: "we never built the pathways for it. Nor did any SWs care enough to even consider that maybe that's what I've been intending since day 1". One stretch exists: `line_answers.py` and `challenger.py` ask the shared game and log a second choice (Wave 183), behind `PM_ONE_MACHINE` and `PM_ONE_MACHINE_PLAYERS`, never switched on. 189 turns those on and builds the rest from them.

**The foundation comes before any test on it** (DOCTRINE 1d, Earl 12-30 21:04 PT: "'one shared test' is a really bad dilution of my vision. That can't possibly account for 100s of 1000s of different exploratory betting possibilities. It's about building the foundation and developing from there"). The next wave builds the ground every exploration stands on: the whole board of a game, every route through it, and a place where each result is kept by route, so the next idea starts from what is known. Different ideas keep different methods.

**Composition, then routing** (Earl, 12-30 21:03 PT: one game's bets winning and losing together "is a routing problem, which is a much easier problem to solve as opposed to a composition problem, which we are in the process of trying to develop by building out every asset with alignment"). Composition = the game and every asset that describes it, kept current as it changes (189 began it). Routing = every line on that game, explored through the trees arm by arm, each arm at its own price and on its own time horizon; one game can hit every arm that applies (Earl, 21:23 PT; DOCTRINE 1d). Exploration starts from the story (close, blowout, slow, star out) and compares every bet that tells it, not each cell alone.

**Where the 189 code is still narrower than that (read 12-30 21:30 PT; Wave 190 answers these):**
- `game_path` gives each row one `pick` and one `lean`. It does not score every arm that applies, each at its own price.
- Before the game, T1, T2 and T3 read the newest saved game; it can be up to 9 to 12 hours old for lines and 36 for players.
- During the game, football and hockey re-price from the score and clock. An injury or a hot or cold stretch is not an input. The NBA has no in-game part in `game_path`.
- No horizon has a measured limit on how much tree it can run in time.

**Order, as it stands after 12-30 21:38 PT.** 189 brought the game down to the cells. 190 opens the whole board of a game, lets the game move, gives each horizon its time, brings results back to the string, routes by story, and runs whole games through all of it. Left for the next window by name: the holes between sports, baseball's facts, the parts that do not fit on the server.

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

## ▶ NOW — WAVE 190 · SW-12's last · six blocks, 190.1-190.6: one game, every line, every arm, each at its own price and time

**What this wave is.** Earl, 12-30 21:23 PT: "We have one game -- it takes every possible betting line available for that environment, then it explores through our decision trees and routing mechanisms each arm accordingly, meaning it could hit every single applicable arm but with different pricing points in each string." And: "Teams get hot, they go on runs, teams get cold and the game slows down - players go on streaks, players get injured." Wave 189 tied 69 bet types to the game, but each line logs one pick at one price, from a saved game that can be hours old. This wave builds the first joined version of what he described; no arm leads a bet yet. The window built the frame tonight: `src/prediction_market_bot/decision_trees/game_board/` (switch `PM_GAME_BOARD`, off). A **string** is one line x one arm x one side x one time horizon x one way in, with its own price. For each line the frame asks the clock what there is time for, brings the game's facts up to date, and only then lets every arm choose its side and price: a fact can turn a trade around, not only change its number. Five blocks each build one stage; the sixth runs whole games through all of them and packs it for the next window.

| Block | Stage | Today, measured | After |
|---|---|---|---|
| 190.1 | **Arms:** open the whole board, every way in | one pick at one price a line | every arm on every line at its own price; about 690 usable strings in one NBA game at one moment, before players |
| 190.2 | **Facts:** the game moves | before the start it waits for the next saved game; during it only score and clock; NBA has no in-game part | news, injuries, runs and streaks reach the game, and every string re-prices |
| 190.3 | **Clock:** thinking time by horizon | nobody measured it; one age limit of 9 to 36 hours | each horizon has a measured budget, a depth that fits, and a freshness it needs |
| 190.4 | **Record:** results come back to the string | 0 of 5 order streams change what a tree reads | 5 of 5, kept by string with wider neighbours behind it |
| 190.5 | **Routes:** the stories | each cell decides alone | the story of the game, every string that tells it, each arm on its own evidence, then which to use together, with paper size and a way out, or none |
| 190.6 | **Proof and handoff** | pushes one line at a time | whole games in three sports run start to end; parked ideas sorted; the next window's list |

**What is shared and what is not (DOCTRINE 1d).** Shared: the facts of the game, as of one moment. Not shared: price, arm, tree, timing. Never one price for a game, never one test for all ideas.

**Options are routed, never removed** (Earl, 12-30 22:09 PT: "stop eliminating options lol that's literally the purpose of having decision trees is just to optimally route options"). Our price is one view among several: the market's own ladder and the books are others. Only the model arm needs a view; ride, fade, momentum and longshot stand without one. Every arm has two ways in, taking the price or waiting for a better one. A string is marked "cannot act" only when the trade does not exist at that moment (no book, no move, no longshot side). Little evidence, no evidence or a bad past is information on the string for the tree to route with, never a reason to leave it out.
**What it leaves out, on purpose:** any bet test, any new pre-registration, any new source, which decision leads (Earl's). A string is not a good bet: it is a place to look. Nothing here is graded on results. Baseball: its rows open every arm; its facts come later (runway to March 24).
**Pushback:** (1) More strings means more that look good by luck. So no stage may rank strings by past profit without its games and its error beside it, and 190.4 falls back to the wider group when a string has few games. (2) Fewer than one string in thousands can be judged this season; the frame is what lets the next window explore, not a promise about any arm. (3) The server has 1 GB and 73% of its disk used: hundreds of strings a game cannot be written as full rows every hour. 190.1 stores a line once, with its arms inside, and only when something changed. (4) A streak is a fact, not proof of a hot hand: it is recorded and the price moves by what the game model already gives it (points already scored, minutes left), no more.
**Connector:** 190.6. Switches go on one at a time by the window after a server read; none by a terminal.
**Directives:** D-01, D-04, D-28, D-34 to D-45.
**Earl's list:** EL-10 (every pipe feeding the others: all six), EL-07 (bets decided mid-game from granular facts: 190.2), EL-02 (a way out of every bet: 190.5), EL-13 (size to the reason, on paper: 190.5), EL-06 (PAM in the sports: 190.2).
**Audit:** read-only audit agent, 12-30: all six sent back and fixed, and the frame with them. The ones that mattered: the arms chose their side before the facts arrived, so an injury could change a number and never the trade; the routes could choose only on our own price, which shrank Earl's description again; orders that wait were filed as trades that pay the ask; NBA props fills were both sealed and requested; the NBA's in-game rows had no cell to belong to; the string count took one moment three times (447 an NBA game then, not 1,338); the saved games the blocks were told to rebuild are not in git.
**Run by the window:** `12_EXPLORATORY/game_board_190/PILOTS.md` (strings a game, own prices a line, time per decision). The frame and its tests (`tests/test_game_board_190.py`).
**Already ours:** used: `nba_rest_of_game`, `nba_floor_table`, `nhl_endgame`, `nba_late_reprice`, `nhl_late_reprice`, `nba_star_out_shares`, `game_structures`, `parlay_pairs`, `results_back`, `resting_choice`, `cost_in_choice`. Not used, on purpose: `leaf_map.json` (cannot be told from luck, W173.7; it keeps serving, untouched); `fresh_worth` (missed its bar).
**If it works / if it fails:** one line in each block.

**Pillars:** DEPTH D6 (190.1 to 190.3), EXECUTION E1 (190.4, 190.5), BREADTH B1 (190.6).

**Dependencies:** none. The frame is on main. Each block fills its own stage; a stage that is missing costs only itself. 190.6 runs whatever stages exist and reruns at landing.

**Rules for all six.** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md`, `/session-end`. Start with the START line. Expert sheet before code. Shadow only: no order of any kind, no install, Kelly 0, $0. Terminals do not touch the server: prepare the box key, the window runs it.
**The frame.** Read `src/prediction_market_bot/decision_trees/game_board/__init__.py` first. It says what each stage returns, what `ctx` holds, and what a stage may set. `clock.plan` and `facts.update` work before the arms choose; `record` and `routes` after, on their own fields only. Nothing sends anything. Do not edit `__init__.py` or another stage: a real need goes in your handoff. Today's fields on every row stay byte-identical with the switch on and off (tested). `pick` stays what a cell has earned.
**The Mac.** Use the START line, never a hand-made copy. `df -h ~` first: under 14 GB free, stop and say so. New raw data at most 300 MB a block, only in your own exploratory folder under `_raw/`. Delete nothing outside your own copy, and never touch `~/PredictionMarketEvidence`, `~/mlb_store`, `~/PMBackup`, `~/PMOffloadTmp`, `~/04_EXECUTION`, PM-data or an old copy; reading them is fine. No `git gc`, `prune`, `repack` or `worktree prune`.
**Load.** Six terminals share it: at most 2 parallel processes, none during your prepush. Run tests in the foreground, only for files you changed.
**Strike numbers.** Through 2025-26, NBA and NFL suffix N means over N.5; this season over N-0.5 (GG-2199). Use `legs.parse_ticker` or the listing's `floor_strike`.
**Seals.** No outcome of a frozen test's own population is read: H-POOLED-1, H-EXEC-4's fill outcomes, router-v2 / LEAF-MAP-FWD arms, the in-game tests (EXP-NFLINPLAY-004, EXP-NHLINPLAY-002 and 003). No outcome, price or profit of a demo-book order from 12-17 on (H-DEMO-BOOK-EXEC-1, a draft that says none was read). No price path, fill or settlement of an NBA player prop from 2026-11-01 on. Logging a string on those rows is fine; scoring it is not. EXP-036 to 039, 047, `live_v3.py`, `v3_params.json`, `leaf_map.json`, `frozen.py`, and `inplay_nfl.py`, `inplay_nhl.py`, `inplay_nba.py` in `src/prediction_market_bot/quant/` are read, never edited.
**Data sources.** No new source and no new pull from a league's site. Everything runs on files we hold and Kalshi's public feed.
**The repo is public.** Muse's quotes and page text never go into it.
**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `job_memory_fit.py`, `box_tasks.py` (one literal key a line), `ASSET_REGISTRY.toml`: your own rows only. `*.jsonl` and `*.csv` need `git add -f`. `CONNECTION_MAP.*` and `ASSET_BOARD.md` are generated: regenerate, never hand-merge.

| Block | Owns |
|---|---|
| 190.1 | `src/prediction_market_bot/decision_trees/game_board/arms.py`, new `scripts/run_game_board.py`, new `12_EXPLORATORY/board_arms_190/` |
| 190.2 | new `src/prediction_market_bot/decision_trees/game_board/facts.py`, `src/prediction_market_bot/decision_trees/game_path/inplay.py`, `src/prediction_market_bot/c5_execution/market_type_registry.py`, `02_ARCHITECTURE_DESIGN/SEATS/nba.toml`, `02_ARCHITECTURE_DESIGN/SEATS/NBA_SEAT.md`, `scripts/run_nba_inplay_shadow.py`, new `12_EXPLORATORY/board_facts_190/` |
| 190.3 | new `src/prediction_market_bot/decision_trees/game_board/clock.py`, `src/prediction_market_bot/decision_trees/game_path/lines.py`, `src/prediction_market_bot/decision_trees/game_path/players.py`, new `12_EXPLORATORY/board_clock_190/` |
| 190.4 | new `src/prediction_market_bot/decision_trees/game_board/record.py`, new `scripts/fills_back.py`, new `12_EXPLORATORY/board_record_190/` |
| 190.5 | new `src/prediction_market_bot/decision_trees/game_board/routes.py`, `src/prediction_market_bot/decision_trees/structures.py`, new `12_EXPLORATORY/board_routes_190/` |
| 190.6 | `scripts/push_test.py`, `scripts/connection_map.py`, `tests/test_connection_map.py`, new `12_EXPLORATORY/board_proof_190/` |

---

### W190.1 — ARMS: OPEN THE WHOLE BOARD OF A GAME

```
W190.1 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w190-1-board-arms", cd into it, then: python3 scripts/session_start.py W190.1
SUBJECT: Every line on a game, every arm that applies to it, each at its own side and price
BACKLOG: S-21, S-25
BET TEST: none
MAP: aux every arm on every line gets its own price: 1 price a line today, 3 in the pilot
PRIOR: `12_EXPLORATORY/line_choices_183/RESULT_W183_2.md` priced five arms at 330 leaves and logged one pick; `12_EXPLORATORY/path_lines_189/RESULT_W189_1.md` tied the lines to the game
PURPOSE: DEPTH D6. Our choices files already hold a worth for each arm, yet a row leaves with one pick at one price, so nobody can explore the others. An arm is not a label on a line: riding pays the ask, fading pays the other side, a waiting bid pays less and may not fill, a longshot pays cents. Those are different trades.
EXPERT: the head of a market-making desk; would reject two arms quoted at one price, an arm silently missing, and a waiting bid that forgets it may never fill.
IF IT WORKS: one call opens a game and lists every trade we could make on it, with the reason where an arm does not apply. If an arm has no clear rule on a market, it says so there and stays off the count.
DECIDES DIFFERENTLY: every line cell and player cell in three sports logs all its arms instead of one; shown on one full saved game a sport.
TRAVELS: down to every line, player bet and parlay leg of the game · across: the same arms in every sport; baseball and football totals open every arm; the model arm there reads the ladder and the books · back up: the string's id is the key 190.4 stores results under
ASSETS: line_choices_shared, resting_choice, cost_in_choice, player_parlay_choices_183
PILOT: 4.0 own prices a line and 690 usable strings an NBA game at one moment against 1 price a line logged today `12_EXPLORATORY/game_board_190/PILOTS.md`
CHAIN: load M3 > diagnose M10 > build M3 > calibrate M9 > judge M10
TRUTH: none - nothing is graded on results; 20 strings a sport by hand: side, price, fee, edge by arithmetic
METHODS: M3, M9, M10. Work as the leading expert in how one contract becomes several different trades.
Inputs:
- `src/prediction_market_bot/decision_trees/game_board/arms.py` (the window's plain version), `src/prediction_market_bot/quant/retro_route.py` (`arm_nets`: how each arm picks its side), `src/prediction_market_bot/quant/longshot_bias.py`, `src/prediction_market_bot/decision_trees/rest_answers.py`. In git.
- Saved nights of rows (quotes and our price): `12_EXPLORATORY/path_lines_189/`. In git.
- Games: `python3 scripts/push_test.py` makes one a sport from code in git, always there. Real saved nights: `_raw/draws` and `_raw/quotes` in the 189.1 copy, else in `PM-data/blocks/` under that copy's name (COMMON_RULES 4); not in git, not checked by the window. If neither is there, use the made-up games and say so. No download.

Known limits: the sides already follow the rules our worths were measured with, except that the model arm is listed even when neither side clears its cost: its old worth applies only where `edge` is above zero, and the string says so. The model arm needs a view, not our view: fill `views` with what we already hold (our game; the ladder's own neighbours, `ladder_gap`; the books, `book_gap` in `one_machine.QUESTIONS`), one string a view, and say which exist on which market. Waiting is a way in for every arm: `rest_answers.py` has a measured rule only for NBA points, rebounds, assists and threes at T2, one cent inside the spread; use it there, and everywhere else keep the plain bid marked "no measured rule". Several waiting prices or several longshots on a ladder are several strings (`how` and the ticker tell them apart). Momentum needs an earlier price: the writers have `prev_mid`; the saved nights do not. A parlay enters as its own row with its legs and says it has no book. A 2025-26 replay reads strikes by GG-2199.
`run_game_board.py` is the only caller. It reads the newest rows of a game, before and during it, fills `ctx` as the frame describes, asks the game itself (`game_path.decide(row, ctx, env={"PM_GAME_PATH": "on"})`, because saved rows carry no answer while that switch is off), builds once, and writes a line once with its arms inside, only when a price, a fact or a side changed. The NBA recorder's rows have no sport prefix and no band: map them to the registry's cell in the caller, the row itself unchanged. Say how often it should run a band, from 190.3's budgets if they are there, else from today's jobs. Size it: under 20 MB a night at a full slate. Do not touch the row writers.

READ FIRST: COMMON_RULES.md; the frame; PILOTS.md; `retro_route.py` lines 100 to 135; RESULT_W183_2.md; DOCTRINE 1, 1d.

1. Expert sheet and SPEC (~25 min). For each arm and market: the rule for the side, the way in, the price it pays, when it does not apply, and whether its rule was ever measured.
2. The arms (~55 min). `arms.py` finished on lines, player bets and combo legs.
3. The caller (~40 min). `scripts/run_game_board.py`: one game or a slate, from saved rows, with a compact file and a reader that restores it exactly.
4. One game a sport on a page (~20 min). Every string of one game: count by market, arm and band, and the reasons for those that cannot act.
5. Untouched and size (~20 min). Today's rows byte-identical; peak memory and bytes a night.
6. The key (~10 min). A dry run for the server: strings, reasons, memory, bytes.

The bar: every line of a game has all five arms, both ways in, each with its own price, and "cannot act" only where the trade does not exist; every rule that differs from the one its worth was measured with is named on the string; a full slate under 20 MB and 150 MB of memory. If time runs short: cut combos, then the page.

Output: RESULT_W190_1.md, SPEC, `arms.py`, `run_game_board.py`, tests, one page a sport.

Handoff (/session-end): strings a game by sport, arms refused and why, bytes and memory, `travelled:`, TO RUN key, what was not verified, the LIBRARY: line.
END OF BLOCK W190.1
```

### W190.2 — FACTS: THE GAME MOVES, AND EVERY STRING MOVES WITH IT

```
W190.2 - DEPTH - MODEL: Sonnet - ~3.5 h
START: scripts/new_session_worktree.sh "w190-2-board-facts", cd into it, then: python3 scripts/session_start.py W190.2
SUBJECT: The state of a game as of one moment: news, injuries, runs, streaks and cold spells, before and during it
BACKLOG: S-21, S-28
BET TEST: none
MAP: holes the NBA gets an in-game part, and in-game prices read more than score and clock
PRIOR: `12_EXPLORATORY/path_inplay_189/RESULT_W189_3.md` 15 football and hockey in-game cells play on from score and clock; `12_EXPLORATORY/w177_5_nba_inplay/RESULT_W177_5.md` the NBA recorder reads the five on the floor, off
PURPOSE: DEPTH D6. Earl: "'one' price throughout would not be able to account for those". Today a star hurt in the second quarter changes nothing we price, and the NBA plays no part in-game. The pieces exist and are not joined: the rest-of-game draw, who is on the floor, the star's shares when he is out, hockey's last minutes, the late passes on lineups and goalies.
EXPERT: a live trader at a sportsbook; would reject a price that ignores the injury everyone just saw, and a "hot hand" bonus nobody measured.
IF IT WORKS: a fact enters the game once, with its time, and every string on that game re-prices. If a fact has no measured effect, it is written on the string as a fact with no effect, so the next window can explore it.
DECIDES DIFFERENTLY: in-game rows in three sports: when a rotation player leaves, a goalie is pulled or a team goes on a run, the strings after it differ from the strings before it; shown on one replayed game a sport.
TRAVELS: down to every string on the game · across: one list of fact names for all sports, each filled where we have the feed; baseball's list written, not filled · back up: facts are stored beside each string, so 190.4 can group results by them
ASSETS: nba_rest_of_game, nba_floor_table, nba_star_out_shares, nhl_endgame, nba_late_reprice, nhl_late_reprice
PILOT: 0 NBA in-game parts and 2 live facts (score, clock) against 5 held by our own recorders: score, clock, the five on the floor, who left, fouls or strength `12_EXPLORATORY/game_board_190/PILOTS.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M1 > judge M10
TRUTH: none - no result is read; the facts of one game a sport are checked by hand against its saved feed, moment by moment
METHODS: M1, M2, M10, M14. Work as the leading expert in pricing a game while it is being played.
Inputs:
- `src/prediction_market_bot/nba_engine/rest_of_game.py` (`draw_rest`), `floor_live.py`, `floor_path.py`; `scripts/run_nba_inplay_shadow.py`; `src/prediction_market_bot/c1_signal_ingestion/kalshi_live.py` (`game_stats`). In git.
- NBA in-game cells, written and never applied: `12_EXPLORATORY/w176_1_kalshi_live/patches/nba_t4_subband_cells.patch`, `12_EXPLORATORY/w177_5_nba_inplay/nba_t4_subband_seats.patch`. In git.
- `src/prediction_market_bot/decision_trees/game_path/inplay.py`; `12_EXPLORATORY/w177_5_nba_inplay/replay.json`; `12_EXPLORATORY/path_inplay_189/replay.py`. In git; no download.

Known limits: the NBA's game lines have no in-game cell for their rows to belong to. Two patches wait for that and only work together; the seats one no longer applies cleanly, so merge it by hand. Register them as the patch says (not live); the window turns a cell on after its first rows. What `game_stats` holds for a player during a game was not read by the window: open one saved answer first, and if it has no player lines, player strings in-game say so. A run needs no bonus: the score already carries it, and measured, a first-half surprise gives a fifth of itself back in the second half (RESULT_W176_2.md). A streak moves a player's line because his points are banked and his minutes are left; nothing extra without a measured effect. An injury: move his minutes to his teammates with `nba_star_out_shares`; its numbers come from whole games, so say "used for part of a game, not measured there". The floor table did not improve the in-game price (W176.3): log it, do not price with it. Muse reads and PAM types are facts too: fill the ones we hold with a date before the game, and list the rest. Football's start price is worse than the market's line (189.3): the row keeps saying so. A game that has no feed is BLIND, never "no change". This autumn's saved NBA line-ups carry no clock time and what the feed showed minute by minute was not kept (RESULT_W177_5.md): where a fact has no time, the string says "time not known" and the replay is called a reconstruction. Frozen in-game fields stay as they are. Open gap near your files: GG-2037, not yours.

READ FIRST: COMMON_RULES.md; the frame; RESULT_W189_3.md; RESULT_W177_5.md; RESULT_W176_2.md; DOCTRINE 1d, 5.

1. Expert sheet and SPEC (~30 min). The fact list a sport: name, where it comes from, how late it arrives, what in our models already responds to it, or "no effect measured".
2. The stage (~50 min). `facts.update`: the game's answer again when something changed (`our_p`, `price_as_of`, `facts`), before the arms choose. It keeps the plan's depth.
3. The NBA in-game (~50 min). The cells, then an NBA part in `inplay.py`: our saved game as the start, `draw_rest` from there, players' banked points where the feed has them.
4. Injury and news (~30 min). A man leaves during a game; a man is ruled out before it. Both reach every string of that game.
5. One game a sport, minute by minute (~30 min). A replay: each change of fact, which strings moved, by how much, and those that did not and why.
6. Untouched (~15 min). Today's in-game rows byte-identical; time and memory for one pass.

The bar: in each sport's replay every fact that has a measured effect moves the strings it should and no others; one injury in each sport's replay turns at least one string to the other side, or the page says why none could; no fact is used before it was known; frozen fields identical. If time runs short: cut PAM and Muse facts to the list.

Output: RESULT_W190_2.md, SPEC with the fact list, `facts.py`, the NBA part, one replay a sport.

Handoff (/session-end): facts filled by sport, facts with no measured effect, strings moved per change, delays, `travelled:`, TO RUN key, what was not verified, the LIBRARY: line.
END OF BLOCK W190.2
```

### W190.3 — CLOCK: HOW MUCH THINKING FITS EACH TIME HORIZON

```
W190.3 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w190-3-board-clock", cd into it, then: python3 scripts/session_start.py W190.3
SUBJECT: The time each horizon has, the depth of tree that fits in it, and how fresh its facts must be
BACKLOG: S-21, S-23
BET TEST: none
MAP: aux time budgets by horizon: none today, one measured budget for each band after
PRIOR: `12_EXPLORATORY/path_lines_189/RESULT_W189_1.md` one age limit a band from ten days of prices; `03_DECISIONS/ADR-0068_execution-band-horizon-doctrine.md` the horizon rule
PURPOSE: DEPTH D6. Earl: "asking our bot to execute a 10 second trade with a comprehensive decision tree quantitative assessment is just not possible -- but it could be with a 5 minute time horizon -- again I'm just using examples". The rule is ours since June (ADR-0068) and nobody ever measured it. The pilot says the thinking takes under a millisecond a line once the game is loaded; making the game again takes about a second, and getting the fact takes longer. So the clock is set by the facts, not the tree.
EXPERT: the engineer who runs a trading firm's latency budget; would reject a guess in place of a measurement, and an average where the slow tenth decides.
IF IT WORKS: each string says how long it had, what it used and how deep it went; a short horizon answers from a table made ahead of time, a long one runs the full tree on a fresh game. If a horizon cannot be served, it says so and we stop pretending it is.
DECIDES DIFFERENTLY: strings past their freshness say so instead of answering on hours-old facts, and short horizons answer from the prepared table; shown on one saved night a sport.
TRAVELS: down to every band's strings · across: the same method in all sports, budgets measured for each · back up: which horizons miss their budget tells us which feed or job to speed up first
ASSETS: line_choices_shared, nba_late_reprice, nhl_late_reprice
PILOT: 0.07 to 0.22 ms to decide a line against 1,200 ms to make its game again `12_EXPLORATORY/game_board_190/PILOTS.md`
CHAIN: load M9 > diagnose M12 > build M9 > calibrate M3 > judge M10
TRUTH: none - no result is read; each time is measured twice, on a real saved game, and the two agree within a fifth
METHODS: M3, M9, M10, M12. Work as the leading expert in fitting decisions to a time budget.
Inputs:
- `src/prediction_market_bot/execution_bands.py`, `src/prediction_market_bot/pregame_shadow/bands.py`, `03_DECISIONS/ADR-0068_execution-band-horizon-doctrine.md`. In git.
- `12_EXPLORATORY/path_lines_189/age.py` and the price archive it reads (data folder).
- Games: `python3 scripts/push_test.py` makes one a sport from code in git, always there. Real saved nights: `_raw/draws` and `_raw/quotes` in the 189.1 copy, else in `PM-data/blocks/` under that copy's name (COMMON_RULES 4); not in git, not checked by the window. If neither is there, use the made-up games and say so. No download.

Known limits: his ten seconds and five minutes are examples, not thresholds: every number here is measured and cites its derivation. A chain has five parts, each timed apart: the fact happens, it reaches us, the game is made again, the tree answers, an order could be placed. The first two can be read only from stamps we already log; where there is no stamp, say so. Our jobs run by the minute, the quarter hour or the hour: a band shorter than its job's rhythm cannot be served today, whatever the tree costs. How long a price stays good: from our own quote archives, by sport, market and hours to the start, not one number for all. The 36 hour limit on players and 9 to 12 on lines are yours to change: a limit follows the string's horizon, and news about that game ends it at once. News that ends a limit is 190.2's fact in `ctx`, not a second list of your own. The prepared table is for football and hockey; the NBA's comes after 190.2: our chance on a grid of score, clock and line, made before it is needed, read in microseconds; its error against the full answer is reported. Your computer is not the server: give times as ratios too, and a key that repeats them there. Open gap near your files: GG-134, not yours.

READ FIRST: COMMON_RULES.md; the frame; PILOTS.md; ADR-0068; RESULT_W189_1.md; DOCTRINE 1d, 5.

1. Expert sheet and SPEC (~25 min). The five parts of the chain, what is stamped and what is not.
2. Measure (~45 min). Each part's median and slowest tenth, by sport and kind of bet; how long a price stays good.
3. The stage (~45 min). `clock.plan`: before the game is asked, the budget, the depth that fits and the oldest facts this horizon accepts. The frame refuses an older answer by itself. The depth steps down when the budget is short and says so.
4. The prepared table (~35 min). One in-game market in football and one in hockey, made ahead; its error and its speed against the full answer.
5. Freshness (~25 min). The limits in `lines.py` and `players.py` by horizon, ended by news.
6. The key (~10 min). The same timings on the server, dry.

The bar: every band has a budget with a derivation, or "cannot be served today" with the part that stops it; no string answers on facts older than its limit; the table's error is under half a cent on nine tenths of its grid. If time runs short: cut the table to one sport.

Output: RESULT_W190_3.md, SPEC, `clock.py`, the budget table, the prepared table, tests.

Handoff (/session-end): budget and use by band, bands that cannot be served and why, how many strings lost their answer to freshness, `travelled:`, TO RUN key, what was not verified, the LIBRARY: line.
END OF BLOCK W190.3
```

### W190.4 — RECORD: WHAT EACH STRING DID COMES BACK TO IT

```
W190.4 - EXECUTION - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w190-4-board-record", cd into it, then: python3 scripts/session_start.py W190.4
SUBJECT: Results, fills and costs filed under the string that caused them, and read by it the next day
BACKLOG: S-22, S-24
BET TEST: none
MAP: fills 0 to 5
PRIOR: `12_EXPLORATORY/results_back_183/RESULT_W183_4.md` lessons by layer each morning; `12_EXPLORATORY/resting_everywhere_185/RESULT_W185_3.md` waiting bids' worth by kind
PURPOSE: EXECUTION E1. Five kinds of demo orders run and not one fill changes anything a tree reads. 1,259 lessons sit on file by layer, but nothing says "this arm, on this line, at this price, this far out, did this". Without that every new idea starts from zero, which is Earl's "1000s of individual betting bots".
EXPERT: the head of performance attribution at a fund; would reject a worth with no error beside it, a rare string shown as a winner, and forty bets on one game counted as forty.
IF IT WORKS: a string opens with what it did before, or what its wider group did when it has few games, and tonight's fills change tomorrow's. If a stream has nothing usable, it is joined and says "0 usable, because".
DECIDES DIFFERENTLY: the fill record on a string changes the morning after a night of orders, and its worth after a night of unsealed results; shown on one saved night before and after.
TRAVELS: down to every string · across: a string with nothing of its own starts from the same arm in its market, then sport, then all sports · back up: a miss names its cause: price, choice, fill or size
ASSETS: results_back, resting_choice, cost_in_choice
TRUTH: none - no sealed result is read; 20 orders a stream by hand: the order, its fill, its fee and the string it lands on
METHODS: M3, M4, M5, M10. Work as the leading expert in learning from few, linked outcomes.
Inputs:
- `src/prediction_market_bot/decision_trees/one_machine.py` (`lesson`, `load_lessons`), `src/prediction_market_bot/decision_trees/lessons/`, `scripts/results_back.py`. In git.
- `src/prediction_market_bot/decision_trees/arm_orders.py`, `engine_arm_orders.py`, `props_arm_orders.py`, `props_shape_orders.py`, `scripts/combo_rfq_demo.py` (each writes its own order log). In git.
- `src/prediction_market_bot/quant/fills.py`, `fill_decomposition.py`, `costs.py`, `calibration.py`, `scoring.py`, `multiplicity.py`, `inference.py`. In git. Order logs live on the server: work on the saved copies in the data folder, or on made-up orders in the same shape, and say which.

Known limits: the seals decide what may come back. Game-line order logs: only what an order did (sent, filled or not, how long), never its price against the market, its profit or whether it won. The two NBA props streams from 11-01: the count of orders sent and nothing else; their join is proved with planted orders and real rows say "0 usable, sealed". An order lands only on the string that is the same trade: our ride and fade orders wait at the touch, so they belong to a waiting way in (`how`), never to the string that pays the ask. The shape orders' arm and the combo quotes are not arms of the frame: give each a named "no matching string" bucket and count it. Demo fills are not real fills: scope them as demo, and never let them raise a worth above what taking the ask showed. `fills` holds what orders did; a fill alone never writes a `worth`. A worth is always net, error, games and the scope it came from; count games, not orders. A thin string leans on its group by a stated rule, not a cut-off. Ranking thousands of strings by profit finds luck: `record.py` ranks nothing. The unused quant modules are here for a reason: many of the 22 measure exactly this. Join each that fits; for each that does not, one line why. In `connection_map.py`, `STREAMS_FED_BACK` is 190.6's file: put the five rows it needs in your handoff. `costs.py` overstates some fees with its old rule: use `quant.money.fee`. A very wide quote is not a price (GG-404).

READ FIRST: COMMON_RULES.md; the frame; RESULT_W183_4.md; `one_machine.py`; `HYPOTHESIS_DOCTRINE.md` II.3; DOCTRINE 1c, 1d.

1. Expert sheet and SPEC (~30 min). What each stream may give back, what is sealed; the rule for leaning on a group.
2. Fills back (~50 min). `scripts/fills_back.py`: five order logs in, one line a string out; a rerun gives the same file.
3. The stage (~40 min). `record.py`: a string's own record, else its group's, with where it came from.
4. Before and after (~20 min). One night added: which strings' `fills` and `worth` changed, by how much.
5. Unused quant (~25 min). Each of the 22: joined here, belongs to another stage, or parked with the reason.
6. The key (~10 min). A dry read on the server: orders read a stream, strings touched, memory.

The bar: five of five streams change a string's record in a test with a planted fill; no sealed outcome is readable from the output (tested); every worth carries games and error. If time runs short: cut step 5 to a table.

Output: RESULT_W190_4.md, SPEC, `record.py`, `fills_back.py`, tests, the quant table.

Handoff (/session-end): streams joined, usable orders a stream, strings with their own record and with a group's, quant modules joined, `travelled:`, TO RUN key, what was not verified, the LIBRARY: line.
END OF BLOCK W190.4
```

### W190.5 — ROUTES: THE STORY OF THE GAME AND THE BEST WAYS TO SAY IT

```
W190.5 - EXECUTION - MODEL: Sonnet - ~3.5 h
START: scripts/new_session_worktree.sh "w190-5-board-routes", cd into it, then: python3 scripts/session_start.py W190.5
SUBJECT: From a story about a game to every string that tells it, then which to use together, each arm on its own evidence, with a paper size and a way out, or none
BACKLOG: S-26, S-23
BET TEST: none
MAP: aux parlays, sizing, exits and costs read by one route for each game
PRIOR: `12_EXPLORATORY/structures_183/RESULT_W183_5.md` one view to its best structures, missed its bar; `12_EXPLORATORY/exit_rules/RESULT_W177_3.md` holding beat every way out tried
PURPOSE: EXECUTION E1. Earl on one game's bets winning and losing together: "that is a routing problem, which is a much easier problem to solve as opposed to a composition problem". A blowout can be said with the favourite's spread, the under on a resting star, a big-margin longshot or a parlay, at very different prices. Today each cell decides alone, so we could say one thing five times and call it five bets.
EXPERT: a portfolio manager with one idea and thirty instruments; would reject the same bet bought twice under two names, a story with no price, and a position with no exit.
IF IT WORKS: a game opens as a few stories; under each, every string that tells it, side by side at its own price; then the ones to use together, or none and why; every other string stays on the page, ranked behind, with what is known about it. If nothing has a record yet, the route still orders the strings by what is known and marks them "open to explore"; no bet is one option the tree can route to, not a default for missing evidence.
DECIDES DIFFERENTLY: each game logs one route across all its cells instead of each cell alone; shown on one full game a sport, stories and strings on a page.
TRAVELS: down to every string on the game and to parlays · across: one list of stories, each sport with its own measure of it · back up: a result is filed under the story and the string, so a right story said badly is told apart from a wrong one
ASSETS: game_structures, parlay_pairs, cost_in_choice, resting_choice
TRUTH: none - no result is read; one game a sport by hand: the story's chance, five strings, their overlap and their cost
METHODS: M3, M6, M8, M10. Work as the leading expert in saying one view with the right instrument.
Inputs:
- `src/prediction_market_bot/decision_trees/structures.py`, `src/prediction_market_bot/board_draws/` (`price.py`, `pairs.py`), `src/prediction_market_bot/c4_risk_engine/slate_exposure.py`. In git.
- `src/prediction_market_bot/decision_trees/row_sizing.py`, `exit_rules.py`. In git.
- Games: `python3 scripts/push_test.py` makes one a sport from code in git, always there. Real saved nights: `_raw/draws` and `_raw/quotes` in the 189.1 copy, else in `PM-data/blocks/` under that copy's name (COMMON_RULES 4); not in git, not checked by the window. If neither is there, use the made-up games and say so. No download.

Known limits: a story is a set of the game's own draws (won by 12 or more, close at the end, slow, a man well over his usual), so its chance and every string's chance inside it come from the same draws. Nobody reads its size from a label. Football's saved total is Kalshi's: slow and fast stories there are the market's, and say so. A pair nothing measured is kept and marked "link not known"; it is never treated as unrelated, and its size on paper assumes the worst (`parlay_pairs`). Our price is one input, never a gate: ride, fade, momentum and longshot strings stand on the market and their own record (net, error, games); the model arm on its view; a waiting way in on its fills as well. No evidence yet means "open to explore" and it is still routed. One game may use several arms, even on one line, at different prices. A story may also start from the market's own ladder or from news, where our draws cannot tell it (football totals, baseball): say which. Only strings with `can` true. Choosing: the most of the story for the least cost, with two strings that win and lose together counted once; 183.5's rule missed its bar, and the likely reason, never tested, was a set of legs that all leaned one way: say how yours handles that, state it first, and keep 183.5's as the comparison. Paper size: flat beside size-by-reason, both logged, Kelly 0. The way out: each chosen string carries its exit rule; holding is measured only on NBA winners (550 games, old prices); everywhere else the default is hold and says "not measured". Football receiver pairs from the simulation are linked far too strongly (GG-2189): use the measured pairs. GG-2174 is not yours. One line of unwelcome truth on the page: how many of the chosen strings rest on our price alone.

READ FIRST: COMMON_RULES.md; the frame; RESULT_W183_5.md; RESULT_W177_3.md; DOCTRINE 1, 1d, 6.

1. Expert sheet and SPEC (~30 min). The stories a sport, each as a rule on the draws; the choosing rule, declared.
2. Stories (~45 min). `routes.py`: each story's chance and every string's chance inside it and outside it.
3. Choose (~50 min). Which strings to use together across lines, players, parlays and arms, or no bet, with the reason for each and the order of all the others.
4. Size and exit (~30 min). Flat and by reason on paper; the exit on each.
5. One game a sport on a page (~25 min). Stories, strings, prices, the choice, in words Earl can read.
6. Untouched (~10 min). Time and memory for a full slate; today's rows identical.

The bar: every chosen set holds no two strings that are the same bet (SPEC says at what overlap); each story's chance matches a direct count of the draws; no string is left out for lack of our price or lack of evidence (tested by taking our price away: only the model arm's "our game" string goes); the page shows the whole order, not only the chosen. If time runs short: cut the stories to four a sport.

Output: RESULT_W190_5.md, SPEC, `routes.py`, one page a sport, tests.

Handoff (/session-end): stories a sport, strings a story, sets chosen and none, overlap found, `travelled:`, TO RUN key, what was not verified, the LIBRARY: line.
END OF BLOCK W190.5
```

### W190.6 — PROOF AND HANDOFF: WHOLE GAMES, START TO END

```
W190.6 - BREADTH - MODEL: Sonnet - ~3.5 h
START: scripts/new_session_worktree.sh "w190-6-board-proof", cd into it, then: python3 scripts/session_start.py W190.6
SUBJECT: One whole game a sport through all five stages, the parked ideas sorted, and the next window's starting page
BACKLOG: S-21, S-15
BET TEST: none
MAP: push whole games pushed by news, injury and score in three sports, with every string that stands still named
PRIOR: `12_EXPLORATORY/push_189/RESULT_W189_5.md` one push a sport, 69 of 91 cells moved; `02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md` every idea tested so far
PURPOSE: BREADTH B1. The next window tests on what this one leaves. It needs to know that the machine works as a whole, not piece by piece, and which of our old "no effect" answers were given by a bot that could not have shown one. Earl: "we have been shooting ourselves in the foot and haven't even given ourselves a fighting chance."
EXPERT: the person who signs off an aircraft after the parts pass; would reject a pass that never ran the parts together, and a parked idea blamed on the idea when the wire was cut.
IF IT WORKS: one command runs a game from first news to last minute and says what moved, what did not and why; the next window opens with a sorted list. If a stage breaks the whole, the block says which and the switch for it stays off.
DECIDES DIFFERENTLY: the map counts strings and stages, not only cells: which arms, horizons and facts can change a decision in each sport; shown on one full game a sport.
TRAVELS: down to every stage · across: the same script for three sports, baseball counted apart · back up: a string that stands still names the stage that dropped the change
ASSETS: results_back, parlay_log, price_race
TRUTH: none - no result is read; each push has a planted dead wire and a planted live one, and the test must tell them apart
METHODS: M4, M10, M11, M14. Work as the leading expert in testing a system as one thing.
Inputs:
- `scripts/push_test.py`, `scripts/connection_map.py`, `src/prediction_market_bot/decision_trees/game_board/`, `src/prediction_market_bot/decision_trees/game_path/`. In git.
- `02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md` Part II, `02_ARCHITECTURE_DESIGN/ASSET_REGISTRY.toml`, the RESULT files each row names. In git.

Known limits: 190.1 to 190.5 land with you, not before: run the stages that exist, use your own stand-ins, and write it so a finished stage is picked up without an edit. The made-up games of `push_test.py` are fast; one real saved game a sport is the page. Five pushes: a fact that crosses the price, which must turn a side around; a man ruled out before the start; a run of points; a man hurt during the game; a fill added to the record. The whole test under 90 seconds in prepush. New numbers for the map: strings a game, arms that can act, stages on, streams joined (from 190.4's handoff). Keep today's numbers and never lower one. Sorting the ideas: about 78 of 217 rows are parked. Three groups, each with the line in its result that puts it there: NOT CONNECTED (what it changed could not reach a decision then), AVERAGE ONLY (judged on one overall number, no branches), FAIR (reached the decision and lost there). Unsure is a fourth group, not a guess. You sort; you reopen nothing and change no status: frozen tests and their verdicts stand. A slice that looked good after the fact is an idea to test, not a finding.

READ FIRST: COMMON_RULES.md; the frame; RESULT_W189_5.md; HYPOTHESIS_DOCTRINE.md Part I; DOCTRINE 1c, 1d, 7.

1. Expert sheet and SPEC (~20 min). The pushes, the plants, the three groups' rules.
2. The whole-game run (~55 min). `push_test.py` on the frame: five pushes, three sports, every still string named with its stage.
3. The map (~30 min). The new numbers in `connection_map.py`; 190.4's five streams: the window adds them at landing from its handoff.
4. The ideas sorted (~60 min). Every parked row, its group, its line of proof.
5. The next window's page (~25 min). new `NEXT_WINDOW.md` in your folder: what works as a whole, what is off and what each switch needs, the ideas in the first two groups by how many games could answer them, the dates coming (01-05, 01-12, 01-19), and this window's mistakes that repeated and the check that now stops each.
6. All stages together (~15 min). Time and peak memory for a full slate, all five on; the key for the server.

The bar: the plants are told apart in all three sports; every parked row is in a group with a line of proof or in "unsure"; the next window's page reads in five minutes. If time runs short: cut the baseball count, never the sort.

Output: RESULT_W190_6.md, SPEC, `push_test.py`, the map, `IDEAS_SORTED.md`, `NEXT_WINDOW.md`.

Handoff (/session-end): strings moved and still by push and sport, the four groups' counts, memory with all stages, `travelled:`, TO RUN key, what was not verified, the LIBRARY: line.
END OF BLOCK W190.6
```

## ✅ Wave 189, closed 2026-12-30 (landed as #997 to #1001; every switch off; nothing bets differently yet)

| Block | Result | Changed tonight's answers? |
|---|---|---|
| 189.1 | 30 game-line cells log what the shared game says to do; a 3-cent push of our price moves 41 to 81% of leans; no contradiction inside a game | no: `PM_GAME_PATH` off |
| 189.2 | All 23 player and team-total cells answer from the game; a star ruled out moves his teammates | no |
| 189.3 | 15 in-game football and hockey cells start from our game. Football's start price is worse than the market's line | no |
| 189.4 | NBA minutes: nothing measurable on this season's average; on 2025-26 the whole change was worth most when five or more are out | no: `PM_NBA_TEAM_MINUTES` off; one night on production's own lists first |
| 189.5 | One command pushes each game: 69 of 91 cells move, 0 stand still, 22 have no part (16 baseball, 6 football totals) | no |

**Still narrower than Earl's description** (one pick and one price a line, facts hours old, no injuries or runs in-game, no time budgets): Wave 190.

## ✅ Wave 188, closed 2026-12-30 (every switch off; nothing bets differently yet)

| Block | Result | Changed tonight's answers? |
|---|---|---|
| 188.1 | Old price against new, scored every morning on one quote; late news moves both; running and leading are two switches. The rule can speak after 75 games, about ten nights | no: starts the first night the second price is on |
| 188.2 | Football unders, waiting: +0.29c an order on 224 games, needs about 722: too few. Baseball not run (data terms) | no |
| 188.3 | Football's ratings, starters and quarterback dates rebuild themselves twice a week. Dome and cold add nothing | no: `PM_NFL_WEEKLY_REBUILD` off |
| 188.4 | NBA draws match the player price where a team has room. The real cause sits under it: expected minutes do not add to 240 | no: `PM_NBA_SOLVE_POINTS` off; 189.4 goes to the cause |
| 188.5 | Stopped at MLB's terms, which bar scripted collection. Baseball goes last, not dropped | no |

**Held by the window:** `nhl_late_reprice_install` (approved, after the 12-31 15:32Z scorer run) · the second price, sport by sport, hockey and football first (`PM_BOARD_SECOND_PRICE=nhl,nfl`), the NBA after its server read; the race starts that night · football's ratings rebuilt before 01-03 00:00Z · `PM_NFL_PLAYOFF_INPUTS=on` before Wild Card weekend · replacements for the NBA and NHL league feeds, listed for Earl.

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

