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

**Where the 189 code is still narrower than that (read 12-30 21:30 PT; the next wave answers these):**
- `game_path` gives each row one `pick` and one `lean`. It does not score every arm that applies, each at its own price.
- Before the game, T1, T2 and T3 read the newest saved game; it can be up to 9 to 12 hours old for lines and 36 for players.
- During the game, football and hockey re-price from the score and clock. An injury or a hot or cold stretch is not an input. The NBA has no in-game part in `game_path`.
- No horizon has a measured limit on how much tree it can run in time.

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

## ▶ NOW — WAVE 189 · SW-12 · five blocks, 189.1-189.5: the pathway from the game to every bet

**What this wave is.** Layer 1 of the wiring program: down. Each sport has one simulated game, and not one of our live cells decides from it. The pathway was never built. The window built the socket today (`src/prediction_market_bot/decision_trees/game_path/`, switch `PM_GAME_PATH`, off): one place every row passes, one shape every answer takes, one file per kind of bet. Three blocks plug in the bets, one fixes the thing at the bottom that every NBA player hangs from, and one proves it by pushing the game and watching what moves.

| Block | Link | Today, measured | After |
|---|---|---|---|
| 189.1 | **Down:** game lines, three sports | 33 cells have choices that ask the game, off, and 0 of 200 decisions move with it | every line row logs what the game says to do; 30 cells joined, 3 football totals named with the reason |
| 189.2 | **Down:** players and hockey team totals | 23 cells ask only Kalshi's price | their trees ask the game first, then the price |
| 189.3 | **Down:** bets during the game | 18 cells start from the market's line and an older model | 15 start from our game and play it on from the score; 3 football totals named with the reason |
| 189.4 | **The bottom:** NBA minutes | a team's expected minutes run from 193 to 275; a game has 240 | every team adds to 240, and every NBA player price moves with it |
| 189.5 | **Proof:** the push | the map counts a note in the registry | the map counts rows that move when the game moves, sport by sport; the NBA combo cell joins |

**Two rules that make it real.** (1) *Joined means it moves.* Wave 183 joined 33 cells whose every pick was fixed at no bet: nothing could ever change. So every answer carries a `lean`: what the game alone says to do after the fee. On 41,810 past rows a 3-cent move of our price changes the lean on 41% (NBA), 48% (NFL spreads) and 67% (NHL). (2) *Joined is not trusted.* `pick` stays what a cell has earned, which today is no bet. The lean leads nothing. Judging it is the next window's work.

**What it moves:** the connection map's first number, cells deciding from the game, 0 of 91 toward 69 of 91 (75 live cells in the three sports in season; 16 are baseball, last by Earl's order). **What it leaves out, on purpose:** any new test, model or bet kind; baseball's plugs (its rows already pass the same socket, so a baseball part is one file later); which decision leads (Earl's).
**Pushback:** (1) A lean on three rows in four is not three good bets in four. Mostly it says our price and Kalshi's differ by more than the fee, and so far Kalshi is closer. Nobody reports a lean as a pick. (2) The saved games are made once a day at 07:05Z, plus the late passes. A bet logged an hour before the start may read a game that is twelve hours old: every row says how old, and past the limit it says so instead of answering. (3) Football's saved game sits on Kalshi's total, so six football total cells, before and during the game, have no price of ours. Named, not faked. (4) The server has about 380 MB free. Reading a saved game inside a running job was never measured: the window reads it before anything goes on.
**Connector:** 189.5. At landing the window turns the parts on one at a time as memory allows, and shows Earl one real game a sport.
**Directives:** D-01, D-04, D-28, D-34 to D-43.
**Earl's list:** EL-10 (pipes feeding each other: all five), EL-11 (one game a sport: 189.1 to 189.3).
**Audit:** read-only audit agent, 12-30: all five sent back and fixed, and the socket with them. The ones that mattered: the socket failed on every board row (no mid) and one broken part silenced the rest; fixing NBA minutes alone moves no price, the means must move with them; the combo cell would have been joined with nothing calling it; three football in-game totals hold nothing of ours, so 18 became 15 and the wave's reach 69 of 91, not 72; a map number that expires would have turned the tests red by itself.
**Run by the window:** `12_EXPLORATORY/connection_189/PILOTS.md`: the lean on 41,810 past rows; NBA prices at the minutes really played add to 109.9 against 109.1 real. The socket and its tests (`tests/test_game_path_189.py`).
**Already ours:** used: `line_choices_shared`, `player_parlay_choices_183`, `board_second_price`, `nba_rest_of_game`, `nhl_endgame`, `nfl_own_centre`, `game_structures`, `parlay_pairs`, `nba_solve_points`. Not used, on purpose: `leaf_map.json` (173.7: cannot be told from luck; it keeps serving, untouched); `fresh_worth` (its line switch-off bar failed); `nba_settled_form` (missed its bar).
**If it works / if it fails:** one line in each block.

**Pillars:** DEPTH D6 (all five).

**Dependencies:** none. The socket is on main. Each block fills its own part file; 189.5 tests whatever parts exist and reruns at landing.

**Rules for all five.** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md`, `/session-end`. Start with the START line. Expert sheet before code. One declared version; every other version tried is listed. Shadow only: no order of any kind, no install, Kelly 0, $0. Terminals do not touch the server: prepare the box key, the window runs it.
**The socket.** Read `src/prediction_market_bot/decision_trees/game_path/__init__.py` first. Your part returns its dict, nothing else. Do not edit `__init__.py`, another part, or `shadow_route.py`: a real need goes in your handoff. Today's fields on a row stay byte-identical with the switch on and off (tested). A cell enters `COVERS` only when real saved rows answer through it.
**Moves or not joined.** Your handoff gives, on real rows: how many answered, why the rest did not, and how many leans change when our price moves 3 cents and when the game itself is pushed. Under 10% on a market is explained, not hidden.
**The Mac.** Use the START line, never a hand-made copy. `df -h ~` first: under 14 GB free, stop and say so. New raw data at most 300 MB a block, only in your own exploratory folder under `_raw/`. Delete nothing outside your own copy, and never touch `~/PredictionMarketEvidence`, `~/mlb_store`, `~/PMBackup`, `~/PMOffloadTmp`, `~/04_EXECUTION`, PM-data or an old copy; reading them is fine. No `git gc`, `prune`, `repack` or `worktree prune`.
**Load.** Five terminals share it: at most 3 parallel processes, none during your prepush. Run tests in the foreground, only for files you changed.
**Strike numbers.** Through 2025-26, NBA and NFL suffix N means over N.5; this season over N-0.5 (GG-2199). Use `legs.parse_ticker` or the listing's `floor_strike`.
**Seals.** No outcome of a frozen test's own population is read: H-POOLED-1, H-EXEC-4's fill outcomes, router-v2 / LEAF-MAP-FWD arms, the in-game tests (EXP-NFLINPLAY-004, EXP-NHLINPLAY-002 and 003). No price path, fill or settlement of an NBA player prop from 2026-11-01 on. Logging a new decision on those rows is fine; scoring it is not. EXP-036 to 039, 047, `live_v3.py`, `v3_params.json`, `leaf_map.json`, `frozen.py` and `inplay_nfl.py`, `inplay_nhl.py`, `inplay_nba.py` in `src/prediction_market_bot/quant/` are read, never edited.
**Data sources.** No new source and no new pull from a league's site. Everything here runs on files we hold.
**The repo is public.** Muse's quotes and page text never go into it.
**Shared files, by section.** `RUNTIME_REGISTRY.toml`, `running_inventory.py`, `job_memory_fit.py`, `box_tasks.py` (one literal key a line), `ASSET_REGISTRY.toml`, `deploy/board_switches_184.env`: your own rows only. `*.jsonl` and `*.csv` need `git add -f`. `CONNECTION_MAP.*` and `ASSET_BOARD.md` are generated: regenerate, never hand-merge.

| Block | Owns |
|---|---|
| 189.1 | `src/prediction_market_bot/decision_trees/game_path/lines.py`, `src/prediction_market_bot/decision_trees/line_answers.py`, new `12_EXPLORATORY/path_lines_189/` |
| 189.2 | `src/prediction_market_bot/decision_trees/game_path/players.py`, `src/prediction_market_bot/board_draws/challenger.py`, `scripts/build_player_choices.py`, the player and team-total files in `src/prediction_market_bot/decision_trees/choices/`, new `12_EXPLORATORY/path_players_189/` |
| 189.3 | `src/prediction_market_bot/decision_trees/game_path/inplay.py`, `scripts/run_nfl_inplay_shadow.py`, `scripts/nhl_inplay_shadow.py`, new `12_EXPLORATORY/path_inplay_189/` |
| 189.4 | `src/prediction_market_bot/nba_engine/who_plays.py`, `src/prediction_market_bot/nba_engine/joint.py`, `nba`, `_who_plays` and `_tries` in `src/prediction_market_bot/board_draws/box_sources.py`, new `12_EXPLORATORY/nba_minutes_189/` |
| 189.5 | `src/prediction_market_bot/decision_trees/game_path/combos.py`, `scripts/nba_combo_shadow.py`, `scripts/connection_map.py`, `tests/test_connection_map.py`, new `scripts/push_test.py`, new `12_EXPLORATORY/push_189/` |

---

### W189.1 — DOWN: EVERY GAME LINE DECIDES FROM THE GAME

```
W189.1 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w189-1-path-lines", cd into it, then: python3 scripts/session_start.py W189.1
SUBJECT: Winner, spread, total and team total in three sports log what the shared game says to do, on every row
BACKLOG: S-21, S-15
BET TEST: none
MAP: cells 0 to 30
PRIOR: `12_EXPLORATORY/line_choices_183/RESULT_W183_2.md` joined these 33 cells and nothing moved; `12_EXPLORATORY/lines_learn_187/RESULT_W187_4.md` made them learn, off
PURPOSE: DEPTH D6. These 33 cells are the oldest part of the bot and each decides on its own old model. Wave 183 gave them choices that ask the shared game, then left them off, and because 327 of 330 leaves are fixed at no bet, a move in the game could not change one decision. The path is there; nothing travels on it.
EXPERT: the head of a sportsbook's trading floor; would reject a line whose moneyline and spread come from two different games, and an answer from a game twelve hours old that does not say so.
IF IT WORKS: every line row in three sports carries the game's lean and its age, and a better NBA, football or hockey game changes 30 cells the same day. If a market cannot answer (football totals), it says why on the row and the map counts it as not joined.
DECIDES DIFFERENTLY: 30 cells log a decision that moves with the game; shown on one saved night a sport, before and after a push. No order reads it.
TRAVELS: down to every line cell at T1 to T3 · across: the same answer in three sports, baseball's rows pass the same door and say "no part yet" · back up: rows carry which game answered, so the nightly race can score the lean later
ASSETS: line_choices_shared, board_second_price, nfl_own_centre, nba_game_price, nhl_game_price
PILOT: a 3-cent move of our price changes the lean on 41% of 14,195 NBA rows, 48% of 3,139 NFL spread rows and 67% of 21,452 NHL, against 0 of 200 picks before; NFL winners and team totals not measured `12_EXPLORATORY/connection_189/PILOTS.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M9 > judge M10
TRUTH: none - nothing is graded on results here; 20 rows a sport by hand instead: our price from the saved game, the fee, the lean by arithmetic
METHODS: M2, M9, M10. Work as the leading expert in pricing one book from one model.
Inputs:
- `src/prediction_market_bot/decision_trees/game_path/` (the socket and a first `lines.py`), `line_answers.py` (`live`, `our_price`, `_game`). In git.
- `12_EXPLORATORY/line_choices_183/rows.csv.gz` (45,546 past rows). In git.
- Saved nights to rebuild games from: `12_EXPLORATORY/nba_live_187/`, `12_EXPLORATORY/nhl_goalie_187/`, `12_EXPLORATORY/nfl_out_187/`. In git; no download.

Known limits: football's saved game sits on Kalshi's line and is re-centred on our margin; the total stays Kalshi's, so football totals answer "the total is still the market's" and stay out of COVERS. Football team totals can answer: `own_centre.reweight` sets our margin and keeps Kalshi's total, and only the refusal of `team_total` in `our_price` blocks them. Remove it there, and the row says "total from Kalshi, margin ours". The first `lines.py` takes the fee at the price each side pays, at one rate: some series pay a different one, use `quant.money.fee_rate`. A game's age limit is not set anywhere: propose one a band from how fast lines move, and past it say so. `line_answers.py` holds one game at a time so a job never holds two: keep that. Which saved game is read (first or second price) is `_default_root`'s job, on 188.1's lead switch: do not change its rule. H-POOLED-1 owns spread outcomes: log, never score.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M10; the socket; RESULT_W183_2.md; RESULT_W187_4.md; `12_EXPLORATORY/connection_189/PILOTS.md`; DOCTRINE 1c.

1. Expert sheet and SPEC (~25 min). Which cells can answer, which cannot and why; the age limit a band.
2. The part (~50 min). `lines.py` finished: fee by series, age, reason; COVERS filled only with cells that answer on a real saved night.
3. One game, one voice (~30 min). On one saved night a sport: winner, spread, total and team total of a game come from the same draws, and no lean on one line contradicts another (an arbitrage between our own prices is a bug).
4. The push (~25 min). Two, reported apart: our price by 3 cents (the pilot's), and the game by 1 point (NBA, NFL) or 0.25 goals (NHL). Leans that change, by market and band.
5. Untouched (~20 min). With the part on, today's fields are byte-identical on a full replay; memory of the runner with and without it.
6. The key (~10 min). A dry-run read for the server: rows answered, reasons, peak memory.

The bar: every cell in COVERS answers on real saved rows, with 95% or more answered where a saved game exists; the 3-cent push moves 25% or more of leans in each sport; no contradiction inside a game; today's fields identical. If time runs short: cut the age study to one limit for all bands.

Output: RESULT_W189_1.md, SPEC, the finished part, tests, one night a sport before and after the push.

Handoff (/session-end): cells joined and named out, answered and reasons, leans moved, peak memory, `travelled:`, TO RUN key, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W189.2 — DOWN: EVERY PLAYER BET DECIDES FROM THE GAME

```
W189.2 - DEPTH - MODEL: Sonnet - ~3.5 h
START: scripts/new_session_worktree.sh "w189-2-path-players", cd into it, then: python3 scripts/session_start.py W189.2
SUBJECT: NBA and football player cells and hockey team totals ask the shared game first, then the price
BACKLOG: S-21, S-18
BET TEST: none
MAP: cells 0 to 23
PRIOR: `12_EXPLORATORY/player_choices_183/RESULT_W183_3.md` gave these cells choices that ask only the price; `12_EXPLORATORY/nba_as_one_185/RESULT_W185_4.md` joined players to the game's draws
PURPOSE: DEPTH D6. We spent waves making the player prices better: NBA misses 34.1 squared points now, football has its passer and its absences. The 23 player and team-total cells never see any of it. Their choices ask one question, "what does Kalshi charge", and the NBA's twelve run beside that on EXP-039 and 047's old models. A better player price today changes no player decision.
EXPERT: the head of player props at a sportsbook; would reject a player whose points tree and team tree read two different games, and a tree that leans on a man who is out.
IF IT WORKS: a teammate ruled out changes the game, the player's price and his cell's lean in one step, in the NBA and football. If a stat's price cannot be read at a band (too old, not drawn), the row says so and the cell stays off the map.
DECIDES DIFFERENTLY: 23 cells log a lean from the game; shown on one saved night with a star out and in. No order reads it.
TRAVELS: down to every player cell and hockey team total · across: NBA and football use one part, and hockey's goals, assists and points plug into it the day they get a cell · back up: each row says which game and which minutes answered
ASSETS: nba_player_price, nba_players_follow_game, nfl_player_price, nfl_who_is_out, player_parlay_choices_183, nba_late_reprice
PILOT: on game lines the lean moves on 41% to 67% of rows for a 3-cent move against 0 of 200 before; players not measured, this block's step 1 `12_EXPLORATORY/connection_189/PILOTS.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M9 > judge M10
TRUTH: NBA box scores checked against Kalshi settlements in 187.1: 0 of 100 differ; here also 20 rows a sport by hand, price and lean by arithmetic
METHODS: M2 (engines, availability), M9, M10. Work as the leading expert in player prop pricing.
Inputs:
- `src/prediction_market_bot/decision_trees/game_path/` and `one_machine.py`. In git.
- `src/prediction_market_bot/board_draws/price.py` (`price_leg`), `challenger.py` (`cell_choice`, `prop_decision`), `scripts/build_player_choices.py`, `decision_trees/choices/`. In git.
- A season of past NBA prop quotes, used by 182 and 183 (2025-26), on the Mac at the place RESULT_W183_3 names. No download.
- `12_EXPLORATORY/nba_live_187/` (12-28 night) and `12_EXPLORATORY/nfl_out_187/two_games.py`. In git.

Known limits: two writers log player rows: the older shadow runner (NBA T1 to T3, through `shadow_route`) and the board run (`challenger.py`, all sports). Both must answer the same for one ticker and minute: test it. The board run does not pass the socket yet: call `game_path.decide` in `challenger.run` for player rows, hockey team totals and game lines alike (the socket fills a missing `mid`), and pass the draws already in hand as `ctx["draws"]`: never load the saved game twice. Where there are none, load through `line_answers._game`, so a job never holds two games. Do not refit worth: past NBA quotes may size the gap's leaves, but every leaf still picks no bet until it is earned, and football's worths are borrowed: keep the mark. NBA prop outcomes from 2026-11-01 are sealed; 2025-26 are fine. `quant/` old models keep their fields. Football anytime touchdown counts a man's own scores only: check the leg kind. Points, rebounds and assists together price from the joint, never a sum of separate prices. Open gaps that touch you: GG-2212 (a side from float noise: the lean uses the fee, so check ties), GG-2174 (past injury reports are thin), GG-2220 (`two_games.py` compares on unweighted draws: re-centre first), GG-2083 (ties). 189.4 changes the minutes under these prices behind its own switch: your test must not depend on it.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M9; the socket; RESULT_W183_3.md; RESULT_W185_4.md; RESULT_W187_1.md; `12_EXPLORATORY/connection_189/PILOTS.md`; DOCTRINE 1c.

1. Expert sheet and SPEC (~25 min). For the 23 cells: which draw answers, at which band, from which writer; which cannot.
2. The part (~50 min). `players.py`: price from the saved game, lean, the cell's choice asked with the gap as well as the price.
3. The trees ask the game (~45 min). Leaves by gap and price from 2025-26, sized with their error, fitted before the split date 183 used; every pick no bet; borrowed cells marked.
4. Both writers (~25 min). One answer for one ticker and minute.
5. A star out (~25 min). One NBA and one football game: he is ruled out, then in. Which teammates' leans change, and the team lines with them.
6. Untouched (~15 min). Today's fields byte-identical; memory of the board run with the part on.

The bar: every cell in COVERS answers on real saved rows, 95% or more where a saved game holds the man; both writers agree on every shared ticker; the star's absence changes at least one lean in each game; today's fields identical. If time runs short: cut step 3's football half (keep borrowed leaves).

Output: RESULT_W189_2.md, SPEC, the finished part, new choices files, tests, the star-out pages.

Handoff (/session-end): cells joined and named out, answered and reasons, leans moved, peak memory, `travelled:`, TO RUN key, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W189.3 — DOWN: BETS DURING THE GAME START FROM OUR GAME

```
W189.3 - DEPTH - MODEL: Sonnet - ~3.5 h
START: scripts/new_session_worktree.sh "w189-3-path-inplay", cd into it, then: python3 scripts/session_start.py W189.3
SUBJECT: Football and hockey in-game cells play our own pre-game forward from the score and clock, beside the frozen price
BACKLOG: S-21, S-19
BET TEST: none
MAP: cells 0 to 15
PRIOR: `12_EXPLORATORY/nba_rest_of_game/RESULT_W176_2.md` plays an NBA game on from any score (beats the plain walk, not the market); the frozen in-game tests score the older price, not this one
PURPOSE: DEPTH D6. Eighteen live cells bet during the game: twelve football, six hockey; fifteen can start from our game. Each starts from the market's pre-game line or an older goal rate, so everything our game knows (the passer, who is out, the goalie) is thrown away at kickoff. The pre-game and the in-game bot are two bots.
EXPERT: the head of live trading at a sportsbook; would reject an in-game price that forgets who is in goal, and a lean on a quote older than the last score.
IF IT WORKS: each in-game row carries a second price that starts from our saved game, and its lean. If our start adds nothing to how the game unfolds, the rows show it night by night and the frozen price stays the only one read.
DECIDES DIFFERENTLY: 15 cells log a lean that starts from our game; shown minute by minute on one past game a sport. No order reads it.
TRAVELS: down to every football and hockey in-game cell · across: one part for both, and the NBA's in-game recorder can use it when it has cells · back up: rows name the saved game they started from, so a pre-game improvement shows in play
ASSETS: nfl_in_play, nhl_in_play, nba_rest_of_game, nhl_endgame, nfl_own_centre, nhl_game_price
PILOT: the NBA's rest-of-game price beats the plain walk at 5 checkpoints against 0 lost, 2025-26 held out; football and hockey not measured `12_EXPLORATORY/nba_rest_of_game/RESULT_W176_2.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M1 > judge M10
TRUTH: football results checked against final scores in Wave 183: 0 of 2,754 differ; the first-minute price must sit within 1 cent of the pre-game one on the winner and 3 cents on other lines, and the last must be the result, 20 games a sport
METHODS: M1, M2 (engines), M10. Work as the leading expert in live game models.
Inputs:
- `src/prediction_market_bot/quant/inplay_nfl.py` (`p_margin_gt`, `p_total_gt`, which take a pre-game margin and total) and `src/prediction_market_bot/quant/inplay_nhl.py` (`outcome_probs`, which takes goal rates). Imported, never edited. In git.
- `scripts/run_nfl_inplay_shadow.py`, `scripts/nhl_inplay_shadow.py`; `src/prediction_market_bot/nba_engine/rest_of_game.py` for the pattern. In git.
- Past games: the football event store (nflverse) and the hockey event store already on the Mac. No new pull.

Known limits: the frozen tests own the current price and its rows: EXP-NFLINPLAY-004, EXP-NHLINPLAY-002 and 003. The new price is a new field; the old one stays byte-identical, and no outcome of a live row is scored. `p_total_gt` takes a pre-game total and no margin, so nothing of ours is in a football in-game total: its three cells stay out and say so. The saved game is a simulation, football's in-game price a normal curve and hockey's a Poisson: one margin or two goal rates cannot match every line, so report the first-minute gap by line. Football builds rows at five call sites: call the socket inside `make_rows`. In hockey, call it on the finished ARITH row and again for the T5 copy, because `t5_row` copies every field. The FLOW cells add a market-move term to ARITH: for them the lean is ARITH's price from our start plus that same term. These jobs run every 2 minutes on a small server: load the saved game once a game, not once a pass, and measure it. Overtime and shootouts follow each script's own rule. A quote older than the last score change is no quote. The T5 cells are a tagged slice of the same rows: one price, not two. Hockey data is fetched, never used to train. Open gaps: GG-2173 (Rams and Jaguars cannot be priced on the ESPN and API-Sports paths), GG-2056 (the hockey state file is never pruned: do not add to it), GG-2037 and GG-2080 and GG-2013 (feeds and installs: not yours).

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2; the socket; RESULT_W176_2.md; the two scripts' headers; the three tests' registry lines in HYPOTHESIS_DOCTRINE; DOCTRINE 1c.

1. Expert sheet and SPEC (~25 min). What each cell starts from today, and what our game gives instead.
2. The start (~40 min). Our margin (football) and goal rates (hockey) read from the saved game, so the first-minute price meets the pre-game one (1 cent on the winner, 3 on other lines).
3. The part (~45 min). `inplay.py`: state in, our price and lean out, for winner, spread or puck line, total, team total.
4. The two scripts (~30 min). One call each behind the switch; the old row unchanged.
5. How it unfolds (~30 min). 100 past games a sport: log loss at five checkpoints, our start against the market-line start. A report, not a verdict on a bet.
6. One game a sport (~15 min). Minute by minute: old price, new price, lean, and what a better pre-game changes at half time.

The bar: the first-minute limits and final-minute truth on 20 games a sport; every cell in COVERS answers on replayed rows; old rows byte-identical; a pass takes no more than 1 second and 20 MB extra on the Mac. If time runs short: cut team totals and name them.

Output: RESULT_W189_3.md, SPEC, the finished part, tests, the checkpoint table, two games.

Handoff (/session-end): cells joined and named out, checkpoints, leans moved, time and memory a pass, `travelled:`, TO RUN key, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W189.4 — THE BOTTOM: NBA MINUTES ADD TO 240

```
W189.4 - DEPTH - MODEL: Sonnet - ~3.5 h
START: scripts/new_session_worktree.sh "w189-4-nba-minutes", cd into it, then: python3 scripts/session_start.py W189.4
SUBJECT: A team's expected minutes add to 240 before anything is priced, and every NBA player price moves with them
BACKLOG: S-18
BET TEST: none
MAP: push one fix at the bottom of the NBA reaches every player price, pair, parlay and team row above it
PRIOR: `12_EXPLORATORY/nba_stars_188/RESULT_W188_4.md` found the cause and fixed only the draw; `12_EXPLORATORY/nba_live_187/RESULT_W187_1.md` centred minutes inside the draw, not across a team
PURPOSE: DEPTH D4 (NBA), GG-2221. A game has 240 minutes a team. We hand out from 193 to 275, because each man's minutes are guessed alone. With too many, everyone is overpriced and the draw cuts the star by 3 points; with too few, stars are priced 1.4 under what they score. It is one input under every NBA player cell, pair and parlay.
EXPERT: an NBA rotation analyst on a coaching staff; would reject minutes scaled by one number for everyone (a star does not lose eight minutes because the tenth man is listed), and a man counted who will not play.
IF IT WORKS: points, rebounds, assists and threes improve together, the star's big nights come back, and 189.2's leans move on real reasons. If minutes cannot be shared out better than one scale factor, the scale factor ships and the rotation is named as the next thing to learn.
DECIDES DIFFERENTLY: every NBA player lean in 189.2 and every two-man pair; counted on the 12-28 slate, minutes fixed against not.
TRAVELS: down to every NBA player row, pair, parlay and team row · across: football's carries, where 16 of 32 teams hand out more than their share: one table saying if the same rule fits, not built here · back up: each row carries his minutes and the team's sum, so the nightly race can blame minutes
ASSETS: nba_player_price, nba_solve_points, nba_trim_centre, nba_star_out_shares, nba_shot_volume
PILOT: priced at the minutes really played, a team's players add to 109.9 points against 109.1 real; at our expected minutes they add to 86% to 111% `12_EXPLORATORY/connection_189/PILOTS.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M1 > judge M10
TRUTH: NBA box scores checked against Kalshi settlements in 187.1: 0 of 100 differ; minutes also checked against 240 a team (265 with one overtime) on every game before any fit
METHODS: M1, M2 (engines, availability), M9, M10. Work as the leading expert in basketball rotations.
Inputs:
- `src/prediction_market_bot/nba_engine/who_plays.py` (`rotation`, `ruled_out`, `apply_absences`), `joint.py`, and where production builds expected minutes (find it: start from the NBA function in `box_sources.py`). In git.
- `12_EXPLORATORY/nba_stars_188/` (`INPUT.txt`, its judge and cause scripts), `12_EXPLORATORY/nba_live_187/judge187.py`. In git.
- NBA player boxes 2021-22 to 2026-27 to 12-27, the store those blocks used, on the Mac. No download.

Known limits: MINUTES ALONE CHANGE NO PRICE: `joint._rates` divides a man's mean by his minutes and the draw multiplies it back (the auditor cut minutes 13% and points stayed at 24.7). Move his means with his minutes at a fixed rate a minute, and test that a price moves. Apply it once, after `apply_absences` in `compose`, so the late pass gets it, and once in the no-report path of `nba`. Minutes are born in `team_means` (`nba_engine_props_c2_forecaster.py`), which feeds the frozen props tests: read it, never edit it. Two causes hide in one number: men listed who will not play (over 240), and men who play but are not listed (under 240). Separate them before fixing: over 240 is mostly who, under 240 is mostly missing names. Research rosters are men who played; production lists more (6 of 8 teams over on 12-28): judge on production's own list for at least one night. The live forecaster and the research walk differ (GG-2221, and 187.1's Jokic note): fix the live path, and say which one the judge used. With minutes at 240, `nba_solve_points` and `nba_trim_centre` may correct what is no longer wrong: test all four combinations once, declare which ships. An injury replacement already moves minutes through `apply_absences`: do not count it twice. This season to 12-27 has been judged three times (187.1, 188.4): fit on 2021-22 to 2024-25, choose on 2025-26, report this season as a check, not a proof. No Kalshi price or settlement is read. Open gaps: GG-2192 (points do not follow pace) and GG-2083 (ties) are not yours; GG-2176 and GG-2188 sit in `box_sources.py` outside your function.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M1, M2; RESULT_W188_4.md; RESULT_W187_1.md; RESULT_W177_1.md; GG-2221, GG-2200; `12_EXPLORATORY/connection_189/PILOTS.md`; DOCTRINE 1c.

1. Expert sheet and SPEC (~25 min). Declare the two versions: one scale factor, and a rule that moves the bench first and the star last. Declare the judge.
2. The cause, split (~30 min). For over and under teams: extra men, missing men, or wrong minutes. One table, research and production lists.
3. The rule (~50 min). Who gives up minutes and who takes them, learned from games where a rotation man was out or came back.
4. With the other switches (~20 min). Four combinations with the solve and the trim; one ships.
5. Judge once (~25 min). 2025-26: minutes and four stats, all men and stars, 90% interval by game; then the star's 20+, 25+, 30+.
6. One slate (~20 min). 12-28, bundle on: every row that moves, pairs too, memory on 12 games.

The bar: every team's expected minutes add to 240 within 1 on the live path; points miss for all men no worse and for stars better, interval below zero; no stat worse; memory within 10 MB. The 25+ rate is reported, not a bar. If time runs short: ship the scale factor and cut the football table.

Output: RESULT_W189_4.md, SPEC, the cause table, the score table, tests, one slate, GG-2221 closed or narrowed.

Handoff (/session-end): the cause by share, minutes and four stats before and after, stars' tails, which switches ship together, rows moved, peak memory, `travelled:`, TO RUN keys, what was not verified, the LIBRARY: line.
END OF BLOCK
```

### W189.5 — PROOF: PUSH THE GAME, WATCH EVERYTHING MOVE

```
W189.5 - DEPTH - MODEL: Sonnet - ~3 h
START: scripts/new_session_worktree.sh "w189-5-push-test", cd into it, then: python3 scripts/session_start.py W189.5
SUBJECT: One push at the bottom of a sport, and a list of every price and decision that moved and every one that stood still
BACKLOG: S-21, S-24
BET TEST: none
MAP: push the map counts a cell only when its decision moves with the game, and the NBA combo cell joins
PRIOR: `scripts/connection_map.py` counts a cell from a note in the registry; `12_EXPLORATORY/one_game_183/RESULT_W183_1.md` pushed prices, not decisions
PURPOSE: DEPTH D6. Our map says 0 of 91, but it says it from a sentence somebody types in the registry. The day somebody types it, the map says joined, whatever the code does. Earl's test is simple: something improves at the bottom, does everything above it move? Nothing in the repo asks that.
EXPERT: a systems test engineer at an exchange; would reject a test that passes because nothing answered, and a map that can be raised by editing text.
IF IT WORKS: every later wave is judged by one command that names the cells still standing still. If a cell moves only on paper (it answers but its row never reaches the server), the page says "built, not running" and it does not count.
DECIDES DIFFERENTLY: what we call joined; and the NBA same-game combo cell logs a lean from the joint.
TRAVELS: down: it checks every cell in every sport, baseball included, listed as "no part yet" · across: the same push in all sports · back up: the page is what the window plans the next layer from
ASSETS: game_structures, parlay_pairs, line_choices_shared, results_back
PILOT: a 3-cent move of our price changes the lean on 41% (NBA), 48% (NFL spreads) and 67% (NHL) of past line rows against 0 of 200 picks in Wave 183 `12_EXPLORATORY/connection_189/PILOTS.md`
CHAIN: load M2 > diagnose M10 > build M2 > calibrate M9 > judge M10
TRUTH: none - nothing is graded on results; a planted dead cell (answers a constant) must be caught and a planted live one passed, in each sport
METHODS: M2, M9, M10. Work as the leading expert in testing connected systems.
Inputs:
- `scripts/connection_map.py`, `tests/test_connection_map.py`, `src/prediction_market_bot/decision_trees/game_path/`. In git.
- `src/prediction_market_bot/board_draws/` (`store.py`, `price.py` with `price_joint`), `12_EXPLORATORY/connection_189/lean_moves.py`. In git.
- Small saved games made by your own script from the engines' made-up teams (no download), one a sport.

Known limits: 189.1 to 189.4 land with you, not before: test the parts that exist on your branch with your own stand-in part, and write the test so a new COVERS cell is picked up without an edit. The map test refuses any number that falls: today's cells number is 0, so changing how it is counted is safe now and not later. Two numbers from today on: built (moves in the push test) and running (a server read shows its rows with `game_decision`); only running counts as finished. Running is printed with its read date and kept out of `numbers` and out of the equality check, or the test turns red by itself. `push_test.py` writes a committed result and the map reads that: the test reruns the push, the map does not (it runs at every session start). The read must come from a committed box result, never a registry status (GG-2013). The combo cell: its rows come from `scripts/nba_combo_shadow.py`, which never calls the socket: one call in `build_rows`, today's fields byte-identical. NBA same-game combos price from the joint (`price_joint`), refuse pairs nothing measured (`refused_together`), and the frozen EXP-NBACOMBO-002 keeps its own fields. A push must go in at the bottom (a team's margin, a player's minutes, a goalie), not at the price. The test runs in prepush: under 60 seconds. Open gaps near your files: GG-2174, GG-2083; not yours.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY Toolbox, M2, M10; the socket; RESULT_W183_1.md; `12_EXPLORATORY/connection_189/PILOTS.md`; GG-2013; DOCTRINE 1c.

1. Expert sheet and SPEC (~20 min). What a push is in each sport, what must move, what may stand still and why.
2. The push (~50 min). `push_test.py`: one small game a sport, pushed at the bottom, every cell's row before and after; moved, stood still, no answer.
3. The plants (~20 min). A dead and a live cell a sport; both caught.
4. The map (~40 min). Built and running from the push and the server read; the registry note no longer counts. Page and test updated.
5. The combo cell (~30 min). `combos.py`: the NBA same-game combo's joint price and lean.
6. The page (~15 min). In plain words, by sport: what moves, what does not, and the one missing link for each.

The bar: 6 of 6 plants right; the map cannot be raised by text (tested); every cell of 91 is on the page with moved, still or no part; the combo cell answers on a saved game; under 60 seconds in prepush. If time runs short: cut the running half's reader to a stub that says "not read".

Output: RESULT_W189_5.md, SPEC, `push_test.py`, the new map and page, the combo part, tests.

Handoff (/session-end): cells moved, still and without a part, by sport; the map's two numbers; seconds; `travelled:`, TO RUN key for the server read, what was not verified, the LIBRARY: line.
END OF BLOCK
```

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

