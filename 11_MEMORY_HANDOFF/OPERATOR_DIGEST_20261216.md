# Operator Digest — 2026-12-16

**Muse feed (DEPTH).** The bot's copy of Muse's daily files was a week stale. I built the daily refresh and a stale-feed alarm, and I refreshed the files once by hand (now current to 12-15). One thing from you: create a read-only GitHub token for the Muse archive and save it as `ARCHIVE_READ_TOKEN` in the bot's repo; until then the refresh does nothing and the alarm turns red after 36 hours. The frozen NHL test's files were moved, not changed. Nothing is merged yet and no real money is involved. Separately: Muse has written no NFL inactive lists since 11-23, worth a question to Muse.
## W159.3 — Muse's extra snapshots (2026-12-16)
- **Referees, NBA:** the bot can now read Muse's NBA referee crews and tag each game with them. It is built but switched off, and it can't do anything until one wiring line is added. It only tags the game; it can't change a bet.
- **Referees, NHL:** nothing to build. The data only becomes useful after games finish, and the NHL's own free feed has the crews then. My recommendation is that Muse stops spending credit on it.
- **NFL inactives:** my recommendation is that Muse stops here too. At one run a day only 6 of 27 past games had the list before kickoff. A normal Sunday gets 1 of 12.
- **Your call:** keep the NBA referee run for one more week, or stop it. Nothing was switched on and no money was touched.

## W159.1 - landing four finished pieces of work
Two of the four are now in the main codebase: the restated fill-rate read, and the memory cuts for three evening jobs. The other two (the power ledger and the NFL multi-game shadow) have passed everything locally and are waiting on the automated checks. Nothing was switched on, no real money is involved, and nothing ran on the live box. The memory cuts are measured only on a laptop; the real proof is the box memory reading after the next deploy. One call for you or the window: one check was relaxed with a plain note, since a 31 MB file is now read in one pass.

## W159.2 — NHL routing draft (2026-12-16)
- **What it is:** a drafted plan for where NHL bets should go, bet type by bet type. Nothing is switched on, and real money at risk is still zero.
- **The picture:** NHL's current routing loses a little going forward, and we have enough games to see a loss that size. The draft stops betting 20 of the 30 NHL spots and leaves the puck-line spots alone, as instructed.
- **Good news on the live test:** the puck-line test we're running reads game records, not our bets, so changing our bets cannot disturb it.
- **Catch:** a side rule in the router can still place bets in a spot we turned off. I logged it as a gap; it needs a count from the box before we know how big it is.
- **Your calls, after Look 3:** approve the 20 changes; keep all 10 puck-line spots or only 3; whether that side rule may override a turned-off spot.
- **Moved:** PROOF (a routing answer per NHL spot). Not verified on the box: which map version it runs (the repo says the original).

## W159.5 — NFL in-play switch-on readiness
Nothing was switched on and no money is at risk. I made the NFL in-play switch-on ready so the window can turn it on in three small, separate steps (capture the game clock first, then price the last quarter, then price the whole game), one per good evening.
A practice run on last Sunday's 13 games and Monday's game says it fits the data allowance: at most 60 of 80 calls a day for the rest of the season. I did not call the real data service, because its key lives only on the server.
I found a real problem: the install tool would have added a second copy of the in-play job instead of changing the first. The fix is prepared (gap GG-2080). One decision is the window's: whether it can approve the new install task name, or you need to.
The first game to catch is Thursday night, 12-17 into 12-18.
## W159.4 (2026-12-15) - the NFL and NBA parlay runners are ready to switch on
Nothing is switched on and no real money is involved. I prepared the three parlay loggers (NFL same-game, NFL multi-game, NBA multi-game) so the window can turn them on one evening at a time: one test plan to approve, the memory each needs, how to check each after a game day, and the exact edits.
The honest part: the NFL ones will mostly give us coverage counts this season, not an answer. About 4 weeks of games are left and almost no parlays show a price. The real answer, if there is one, comes from the NBA one.
Watch: the NFL same-game logger is the heaviest on the server's memory.

## W160.4 — NHL engine can now price the whole board (plain English)
- The NHL engine used to feed nothing; every NHL price came from the old frozen model. It now produces one full simulated game per matchup: scores, periods, and who scored, assisted and saved.
- It is a building block only. Nothing runs, nothing is switched on, no orders, no real money.
- Two new tests are written up for your approval, not started: (1) does the engine's price route better than the current one, and (2) first-ever prices for NHL team totals and overtime, which have no price today (Kalshi lists about 490 games of each).
- Player markets (goals, points, assists, goalie saves) are proposed too. First-goal markets can't be priced this way.
- Not ready yet: period prices are a shape until we measure real period scoring, and the player prices need a player-data feed and league rates that don't exist yet.
- Your call: approve the two drafts by name, and the start date I assumed (2026-12-21).

## W160.5 — NFL player stats on the new game simulation (2026-12-16)
- **What changed:** the new NFL game simulation can now produce player stats (QB passing, receptions, rushing, touchdowns) in the same simulated games as the score, so a player prop and a same-game combo are priced from one simulation. It is built and merged, switched off, and nothing runs on the box.
- **Check:** against the older player model on 16 finished 2025 games they agree closely on who gets how much. My first version was 25-35% low; the comparison caught it and I fixed it. It has not been scored against what actually happened, so nothing here is validated yet.
- **Your calls:** two plans are drafted for you to approve by name. The "new engine vs current price" test cannot settle anything big this season (most likely result: undecided). The props shadow plan can't state its power until someone counts priced prop markets.
- **Next:** QB availability (backup quarterback) is queued as its own piece. No real money at risk. I skipped the session-start claim step; that is logged as my mistake.
- **Stray branches:** 12 unmerged branches on the repo, none from this session. Four are this wave's in-flight work; the oldest real leftover is a 12-day-old branch with three finished sessions' work awaiting merge. Your routing call.

## W160.1 — one shared board for all four sports
The bot now has one common way to take any engine's simulated games and price any Kalshi market from them (single bets, parlays, halves, quarters, player props). It matches the three old pricers exactly on test games. The router can also be asked "what would you do on the engine's price?" and that is logged beside what it does on today's price. Nothing is switched on, nothing ran on the box, no money, and no old pricer was replaced. One thing for you: a note in the NFL forward test says Kalshi's strike numbers mean "more than N", while Kalshi's own market titles say "N or more". I did not touch the frozen test; it is logged as GG-2084 to be checked.
