
## W134.2 — memory guardrails (plumbing)
The server nearly running out of memory went unnoticed for days. Now it can't: the health check goes red if free memory drops under 250 MB or anything gets killed for lack of memory, and it names the culprit. A new job also has to prove it fits before it's installed, and a CI test blocks new code that loads whole giant log files. A design for splitting those logs into monthly pieces is written up (ADR-0079) but not built. Moves no pillar: plumbing. No money at risk; the memory problem itself isn't proven fixed until the box shows a green read.
# Operator digest 2026-12-01 — W134.4
The NFL parlay tracker can now price bets on individual players (receptions, touchdowns, rushing attempts and so on), not just game lines. On today's open list it went from pricing 174 parlays to 2,847 (0.2% to 3.2%). Four stat types (receiving, passing and rushing yards, passing TDs) failed our accuracy test, so those stay unpriced rather than guessed. Player-prop parlays are logged but not scored yet, because they carry known caveats (injuries, teammate effects). Nothing is installed, no real money is involved, and the install still needs your approval by name. Moves: BREADTH B4 and DEPTH.
# Operator Digest — 2026-12-01

D6 slipped from 18 to 17 because of how we measured, not because a cell broke: NBA team totals (T2) had hundreds of orders, but the fill lookups timed out. The read now uses the complete fill join, so it should come back to 18. Fix is in PR #637, waiting on merge; I will read the new count after it deploys. Not wired, needs your call: two cells (NBA spread T1, NHL game total T1) need the frozen leaf map changed. Five NFL cells have no demo orders yet, which needs router changes outside this block. Zero real money at risk.
- W135.1 (auto): W135.1 asset registry built (22 core + 39 Muse assets, CI orphan check, shrink-only allowlist); PR #646 awaits merge.

## W135.4 — box memory
We made the two NBA game-night jobs lighter. On my test machine, one went from 94 MB to 28 MB and the other from 157 MB to 89 MB, with identical bets logged. It is live on the box now. We can't call the box healthy yet: no game night has run on the new code, and the last low reading (105 MB free) came before the change. Next step is to check again after the next slate. No real money involved.

## W135.2 — PAM splits
- W135.2 is merged. The bot can now tag each NBA game and prop with the player-type matchup (creators, wings, bigs, role players) as a candidate split.
- It is switched off, and even when on it only logs. It cannot change a bet until a forward-season test earns it a place.
- The test is written down before any result: about 1,000 to 1,700 games per group, judged on 2026-27 data only.
- Nothing changes in the depth score yet, as expected. The real player data and lineups still need to be wired on the box.
- Still zero real money at risk.

## W136.3 — NFL game simulation that reacts to weather and matchup (switched OFF)
We built a new NFL game simulator that plays each game out play by play. Wind, cold, rain and the offence-vs-defence matchup change how the plays go. Before, those factors could only sort bets into groups. It is switched off and places no orders. Nothing about money changed. The test is written down before any data exists. It needs about 595 games per group to judge, which cannot happen this season. The first honest look is the end of the 2027 season. It runs fine on a laptop (78 MB). Not yet connected to anything, so it logs no rows until we wire it and you turn it on.
## W136.2 — NHL player profiles (2026-11-30)
- Built point-in-time style profiles for 853 NHL skaters and goalies from free data, fit on last season only.
- Registered one test: does the pair of starting goalies, with how dangerous the shots are, tell us when to ride, fade or skip NHL totals? Not judged until 2027-28 at the earliest; it needs about 1,073 games per bucket.
- Nothing is wired to the router, no money, Kelly stays 0. Known holes (rush vs cycle, zone starts, power-play time) are logged as GG-2026.
- Pillar: DEPTH (NHL PAM). Not "PAM built".
- W136.4 (auto): W136.4: distance_to_optimum E1/E2/E3 now read the box fill_join_read result per sport and per book; D6 and E rows print STALE after 7 days (PR #652 merged)
