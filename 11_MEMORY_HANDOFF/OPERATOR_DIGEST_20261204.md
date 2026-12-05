# Operator digest — 2026-12-04
The tool that hunts for programs that load whole log files into memory (the likely cause of the box running out of memory) was blind to a whole class of them. It now sees them: 309 found, 94 of which run repeatedly. Two real log readers now read line by line, and 31 harmless ones (tiny fixed files) are marked. Repeat offenders went from 94 to 61. The biggest left is the MLB portfolio file (about 10 MB), which only matters in season. Nothing was run on the box yet, so memory is not declared fixed. Still zero real money at risk.
# Operator Digest — 2026-12-04

- B-153 (auto): W139.4: botanical drill-down tree of the whole bot at the bottom of /visual (129 cells, 10 roots, 7 layers); merged #673, +5 MB RSS

## W139.3 — the box's memory dips: named and fixed, not yet proven (plain English)
Since last night's read, 9 of 20 hours still dipped under the memory floor. One cause is named: the daily calibration report (13:49 UTC) loaded every cell's whole log to take a row count and two timestamps. The rest show only as "python"; they line up with the NBA engine jobs that run every 10 minutes in game hours, and those jobs held two days of price quotes in memory at once. I made both read a line at a time, and made the memory sampler name those jobs (and the second-biggest process) from now on. On test data the output is identical before and after, and peak memory fell from about 1.2 GB to 0.13 GB and from 0.75 GB to 0.15 GB. It is deployed. Nothing has been read on the box since, so memory is NOT green, and the "line up with the NBA jobs" part is a match, not a measurement. No stagger of job times prepared (nothing to base it on yet), so nothing for you to decide. Pillar: plumbing. No real money touched.

**W139.1 — NBA tip times back, ESPN block respected.** Five NBA arms were silent because ESPN stopped answering the box. I restored game start times from a stored season schedule (no ESPN workaround) and found the real reason three props arms died: a shared data file was being read while another job rewrote it. Both are fixed and live; rows should resume with the 02:39Z run, which I have not yet seen. Still stale: NBA box scores (14 games behind). The 12-04 01:15Z NFL game lost its injury snapshot and in-play feed for good. One line for you in the queue: confirm the schedule source. Still zero real money at risk.
- W140.3 (auto): W140.3 answered GG-2022 (export dropped held-out games on 146 of 251 leaves), fix + --out flag, V2 brief; arms byte-identical, frozen map untouched.

**W140.1 (NFL data integrity), plain English.** The one manual tool that settles NFL paper bets now asks Kalshi what actually happened instead of a sports site that has blocked us. I checked it against our own game results on all 9,527 NFL markets we have logged: they agree on every one. The injury-report capture also stopped depending on the blocked site; it now uses a free public dataset. One thing needs you: the live in-game NFL pricer is running but cannot see which games are live, because that list only comes from the blocked site. It now says so ("blind") instead of looking idle. Pick a source in "Needs your decision". No real money was touched. Next real test: Sunday 12-06 kickoffs.

## W141.4 - NFL weather-and-matchup engine now has a place to log (switched off)
The deeper NFL engine (it simulates plays with the weather forecast and team matchups built in) can now write its own side-by-side forecasts next to the current ones, for every NFL game, without placing anything. It ships OFF, and turning it on is your call. I replayed this Sunday's slate (12 games, 839 forecasts): it ran clean and used about 16 MB more memory. Two things to know: its matchup data is three weeks old (nothing refreshes it, now logged as a gap), and its forecasts sit noticeably further from the market than the plain engine's. Whether that is signal or overreach is what the pre-registered test judges, not me. Sunday's games are 12-06; 12-07 is Monday night. Still zero real money at risk.
## W141.1 — built depth splits start logging (switch built, still OFF)
The switch that makes every built split record its result is in place but not turned on. I proved that turning it on changes no order: same side, size and price on every test row. One catch: the NBA lineup and defender splits can't know their answer yet (no NBA lineup feed), so they would log "unknown" only; that is logged as a gap. The server's memory is also not healthy right now, and the NBA jobs would each grow by about 27 MB, so the window waits for a green memory read. No real money, no order change. This moves DEPTH and PROOF only once the switch is on.
## W141.3 — NBA rest and back-to-back as a tree split
- Added rest (back-to-back) and 3-in-4 schedule density as logged NBA tree splits, from the schedule file already in the repo. They record on every NBA game row and cannot change any bet. Still zero real money at risk.
- Pre-registered before any result, with the calendar: no leaf is expected to earn a verdict this season.
- The headline depth count for NBA did not move (2 / 3 / 11 of 17). Reason: the seat file already calls rest and travel "applied" because the engine uses them as inputs, but by your own definition (a tested split in the tree) they are not applied yet.
- Your call: should rest, travel and refs drop to "interpreted" so the count matches your definition?
- Not yet checked on the live box: that the new leaves appear on real rows after deploy.
- W141.2 (auto): W141.2 built the leaf map challenger (900 leaves, 0 armed) as a pre-registered shadow candidate beside frozen v1; orders follow v1 only; D6 layer 5 what-if 23 -> 31 cells by game count, 23 -> 0 by net.

## Placement decision brief for Look 2 (W141.5)
- **Bottom line: don't switch order placement on, now or at Look 2 as built.** No real money, nothing switched.
- Waiting at our price rarely fills because nobody trades there (97% of sampled NBA orders saw no trade at all). Paying 1-2 cents more buys almost nothing.
- Paying the full spread does get fills, but the extra ones lose about 9 cents per contract (range 4 to 14). It would not bring the first earned bet any sooner once that cost is counted (still about May 2027).
- Two things must be fixed before any switch: there is no A/B split by game, and the switch changes every arm's order lifetime.
- Slip on my side: I briefly pushed a file with merge-conflict markers to the PR branch; fixed in minutes, never reached main, logged.
- Brief: `12_EXPLORATORY/placement_decision/BRIEF.md`.

## NBA box scores: a new source is built, not switched on (W141.7)
We now have a legal, free source for NBA box scores (API-Sports) wired in and tested. Your key is installed on the server. I checked it against 10 games ESPN already gave us: 200 players, and minutes, points and threes matched exactly. Rebounds and assists differed by one in 4 of 1,000 numbers. I did not load the 14 games we missed into the live data. The data is saved and ready, but you or the window should decide whether a one-off difference is acceptable. I never read their terms (their site blocks automated reading), and your key is visible in this chat, so replace it if you like. No money at risk. Pillar: breadth (props inputs).

**W142.1 (NFL parlays + passing yards).** Passing yards is now counted as logging: it was already recording data on the server, it just wasn't registered. The NFL parlay arm is built and pre-registered but not switched on, because it needs a server cron you have to approve: `nfl_combo_shadow_install`. I also cut its memory use roughly in half; the server is small, so I'd like a memory read before you approve. Expect coverage numbers only this season, not a verdict. Pillar moved: BREADTH (one cell now, three more once approved). No real money involved.
## W142.6 — NFL in-play from a permitted scoreboard
- Built the in-play feed for the last quarter of NFL games using the API-Sports account you already have. It uses about 56 of the 100 daily calls on a full Sunday.
- It cannot do the earlier quarters: the feed has no possession or down, and the free plan is too slow for minute-by-minute.
- It is merged and on the server but switched off. Nothing logs and no money is involved.
- Open question for Sunday: nobody has seen the feed's clock during a live game, so the window will read the first games and then turn the prices on.
- Pillar: BREADTH (NFL last-quarter cells). Zero cells logging yet; they count once the switch is flipped.
# Operator digest — W142.3 (2026-12-04)

**Pillar moved:** DEPTH (NFL matchup input is current for the new challenger model).
- The NFL challenger model was reading matchup data that stopped at 11-10, three weeks stale for Sunday. It now reads a separate, dated book that runs through week 12. Replay on Sunday's 12-game slate ran clean.
- Your live NFL book and the router were not touched, so Monday's 12-08 look is not contaminated.
- One surprise: the data provider quietly re-scored old seasons after 11-10, so a rebuild doesn't match the old snapshot exactly. The shift is small (about 15% of normal spread).
- Challenger is still switched off. Turning it on is your call, and it needs a deploy.
- **Your call after 12-08 10:00Z:** switch the live NFL book to the new one. It restarts NFL's per-leaf record, so it isn't free.
- Not proven until a live game: the box run, and the new weekly build step (first real run 12-08).
No real money touched.

## W142.4 — false "silent" alarms fixed, and a list of what we depend on
The alarm that said the combo-order job had gone quiet was wrong: that job only runs once a day, and the alarm assumed it ran all day. It blocked two installs yesterday. Fixed and checked live on the server: at 18:17Z it read healthy, a day after its last run. The same flaw was in two other alarms, also fixed.
New: a register of every outside website the bot calls. CI now fails if a new one is added without an entry. Where we have no backup: Kalshi (the only venue), ESPN and the NBA's own sites (both blocking the server), the NHL feed, GitHub (NFL data, injuries, NBA schedule), and a few smaller ones. Nobody has read most providers' terms yet; the register says so.
Nothing changed on money: still zero real capital at risk.

## W142.2 — NBA depth: the matrix can now see NBA lineups (switches still OFF)
- Built the missing piece that lets the NBA player-type and defense-tier splits actually read a team's rotation. Before, every NBA row would have logged "unknown".
- Found and fixed a hidden bug: half the defense-tier splits could never have worked (a one-day date gap in the vendored table dropped one category).
- Tested on 280 real past NBA rows on the box: 268 carry full real leaves; memory cost is about 20 MB per NBA job.
- Nothing is switched on and no orders changed. Next step for the window: turn the three lines on once the box memory read is green, then check the first live rows.
- No real money involved.

**W143.5 — the box disk (plain English).** The disk is 74% full and grows about 0.6% a day. Nearly all of that is the NBA shadow logs. I cut about a quarter of the growth safely: closed-day depth captures are now compressed (nothing deleted) and one runaway log line is gone. That is not enough to pass the install gate (needs 0.2%/day; now about 0.33). The rest means changing how ~35 readers open the NBA logs, which I won't do before the 12-08 Look 2. Alternative that needs no code: retire one of three challenger runs (~20 MB/day each) — your call. Heads-up: the gate reads a 7-day slope, so the one-time cleanup will flatter it for a week. No real money touched; Kelly 0.
**W143.4 (NBA depth + data source).** The bot now records, for every NBA game, whether one of a team's top five rotation players is listed Out tonight versus who has been playing lately. It only records it; no bet changes. The test of whether it helps is written down in advance. It stays blank until two logging switches are turned on, which waits on the box memory check. Separately, the switch that lets the player-stats job use the second data source is wired in but off. Nothing was run on the live box yet. No real money involved.
**W143.3 — NHL final-5-minutes cells (plain English).** The NHL in-play pricer is now live on the box and, for the last five minutes of each game, also saves a separate copy of its prices labelled "T5". Nothing else about it changed, and no money or orders are involved. The three T5 cells are not counted as logging yet: they flip on the moment a real T5 row exists, likely tonight a little after 02:15Z. Two other NHL cells (the coarse in-play one and the "flow" one) were not built, because they would only have been copies and would have made the coverage count look better than it is. Expect weeks, not days, before there is enough data to judge it. Separately, a monitor for the older NHL in-play logger can't go silent even when it should; logged as a gap, not fixed tonight.

## W143.2 — NBA parlay logging counted (BREADTH)

**What changed:** The bot already records NBA same-game parlays every hour. We now label each one by how close to tip-off it was, and the 15-60 minute group counts as a logging cell. That is one more cell logging. Nothing is scored yet; the first look is whether prices show up at all.
**Money:** No change. Still zero real money at risk, no orders placed.
**Your decision:** No. I priced logging parlays 4-8 and 12-48 hours out and did not build it: the server disk is already on track for 89% in 30 days against an 80% limit, so any addition is refused.
**Worried me:** The server hasn't picked up the new labels yet, so the new cell rests on parlays already recorded. Disk growth (GG-2049) is what blocks the rest.

## W144.4 - parlays across several NBA games
Kalshi has tens of thousands of open parlays that span two or more NBA games, the kind regular bettors build on their phones. I built the recorder that logs and prices them, with its own file, and committed the test plan before any data. It is switched off, and it only watches: no orders, no money. I did not mark the cell as logging yet, because it will not log a single row until the switch is on. Next: the switch is turned on after the box has the new code. Real money at risk: none.
