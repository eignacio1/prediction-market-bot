
## W144.5 — disk and the box's memory (plumbing)
- Built a way to shrink the biggest disk eater (the four NBA props logs) by packing days older than 3 into compressed files, with every row and its order proven identical. The loggers themselves were not touched.
- Made the box's read jobs wait up to 40 seconds if the box is short on memory, and say so in their result. This part is already working.
- The disk-saving part is merged but NOT on the box yet, so nothing has shrunk. The "disk growth falls from about 0.33 to about 0.02 percent a day" figure is my projection, not a measurement; please don't treat the four approved installs as unblocked until a 24-hour before/after is read.
- Two slips of mine, both fixed: I first wrote "all tests pass" when the full run had unrelated failures (MLB, a library mismatch on this Mac), and I briefly pushed merge-conflict junk into the decision log. No real money involved.
- Pillar moved: plumbing only.
## W144.1 — NFL defence matchup splits (depth)
- Built, switched OFF: the bot can now tag each NFL game bet with how hard the two defences rush the passer and how often they play man coverage, using the weekly tables it already captures itself.
- It only logs this. It cannot change a bet or an order, and no real money is involved.
- Honest limit: the free data has no "how does this QB do against man or zone", so the coverage part is defence-only. Your "cover 6 against 3 wide-outs" bar is not reached.
- A first look at the 2026 games shows nothing to act on. One pattern (totals, man-heavy defences, momentum arm) is worth watching, but 54 looks were taken, so some chance hits are expected.
- Enough games to judge this properly is years away at NFL volumes, so expect "not yet judged" through this season.
- Your call: switch it on? Only flagged games count toward the test, so the clock starts when you do.
- Process misses: I opened the claim and the draft PR late.
# Operator digest — 2026-12-05

- Built the test that lets us tell whether paying the spread to get filled actually helps: half the games (picked by a fixed hash) would pay it, the other half keep waiting as today.
- Fixed a trap in the old switch that would have cut every order's wait from 60 s to 20 s, including the momentum orders that make money waiting.
- Both are OFF. With the switch off, orders are identical to before; I proved it on a 32-order replay.
- Nothing is switched and no real money is involved. The brief expects more fills but worse profit per fill.
- Your call after Tuesday's Look 2 (12-08): approve the switch, with a start time. Request text is in the handoff.
- Before any switch: wire the Look 3 exclusion and build the A/B reader (not done).
# Operator Digest — 2026-12-05

- W144.2 (auto): W144.2 PARTIAL: slate_gap_read reader merged (#712); 11-06..11-18 gap is the pre-router-log window (NBA 47/47, NFL 14/14, NHL 37/38); 11-19..12-03 box count not run
- Three unmerged branches sit on the server that are not from this session (NBA injury-report data, a parked cache job, an older candidate-arms branch). Left alone; they need your routing call.
# Operator digest 2026-12-05 — W145.5 (plumbing)
- The job that measures price moves after our demo fills was eating the most memory on the box at the worst hours. I cut its memory use roughly five-fold on a box-size test and got byte-identical results.
- I could not run it on the real box (the permission check blocked it), so the real saving is not measured yet. Nothing is deployed.
- That job has produced nothing new since Nov 19 (no shadow orders since Nov 18). Retire it or keep it is your call; it is in your queue with a better run-minute.
- No real money at risk; no pillar moved (plumbing).

## Gap burner, 12-05
The open-problem list went from 212 to 172. Every one closed has a written reason: 2026 baseball data problems (season is over), baseball code problems moved onto the 2027 readiness ticket (B-187), duplicates, and a few real fixes. No money, no code, nothing running changed. The rest are real work: small code fixes, things waiting on the weekend's wave, and 16 items that are yours to decide (one-line recommendations in the burn-down file). One new minor problem: the baseball data refresh job fails every day now that the season is over; it needs a pause.

## W145.4 — first scored results for the routing trees
We built the scorer that finally counts games played since the trees were frozen, and ran it once. Far more of the trees had enough games than we expected. Of the 83 results I could read, one NFL spread pattern held up after costs and corrections. The three headline leads (NFL moneyline, NHL moneyline, NHL puck line) did not, so those hypotheses are parked for later research. The rest are routed away. 29 results were cut off by a size limit on the box's report and will be scored on the next run. That needs a fresh test run after 15:00 UTC, because one unrelated test fails during those hours. No real money is involved.
**W145.2 (execution):** Built the two tools the placement test needs before it's switched on: one that keeps the first test's numbers clean once the switch happens, and one that reads the split between the two halves of games. Nothing is switched, nothing places differently, no real money. Not merged yet: an unrelated time-of-day check fails CI until 15:00 UTC. After Look 2 on Tue 12-08, your one decision is approving the switch time.
## W145.3 — NFL receiver mix, wired and logging-ready (still OFF)
We had a record of what kind of receiver each NFL wideout is (volume, mid-range, deep, after-the-catch) with nothing using it. It now feeds a pre-registered test: each team's receiver mix against how soft or tough the opposing pass defence is, logged on team-total markets and on quarterback passing-yards lines. It only watches. It cannot move a bet, a size, or the passing-yards forecast, and the switch is off. There are too few NFL games to judge it for years on its own, so the verdict path is the pooled test. Nothing is on the live box yet. Decision for you: turn the switch on (plus the leaf-logging switch). Still zero real money at risk. Process note: I ran two forbidden git commands in my own scratch folder, nothing lost, logged as W90.

## W145.1 — profit is now a range, backed by the bet's mechanics
- Built what you asked on 12-04: "profitable" is now a banded claim. Loose = positive on at least 10 held-out games. Middle = loose plus the pooled model is 90% sure. Strict = a confidence interval clear of zero at 15+ games. Every cutoff was already on file; none picked by hand.
- First read, on the Mac's data copy: zero cells in every band. The earlier "14 cells" was the old rule picking noise: it predicted +1.9 cents per bet and the held-out games paid -1.3 cents.
- Most armed leaves are MLB, which has no held-out games yet, so that part is "no power yet", not "no profit".
- Not done: the code is not merged and the box read has not run. All tests pass; one CI gate fails only between 09:00 and 15:00 UTC because of a clock-dependent test in another block (logged as GG-2055). Re-run after 15:00Z and it should clear.
- No real money touched; no arm, order or switch changed.

**W146.6 (depth).** Our leaf labels mixed two opposite situations: "down" meant the favourite got stronger when the other side was favoured and weaker otherwise. I built and pre-registered a corrected version beside the old one. It switches nothing and touches no frozen map. Looking back at pre-11-12 data: your first earned leaf is unaffected (every row in it had the same favourite side), but about a fifth of all rows get a different label, and the lower-priced spread leaves do mix. No winners-vs-losers separation shown yet. Moneyline is almost, not exactly, unchanged (9 of 7,018 rows). Still zero real money at risk. Next: merge, then the box runs the forward counts.
- W146.4 (auto): W146.4: demo_fill_markout_retire task built (cron line only, refuses before 12-08 10:00Z, not run); session guard refuses a stale base at session start; the handoff is gated on the session's commits being on origin/main (squash-aware). PRs #724, #728 merged.

## W146.2: the scorer for the next map
- **Pillar:** PROOF and DEPTH. The tool that will tell us which arm each leaf should get on the next map now exists and ran on the box. Pot of gold can now be routed from a leaf map.
- **Result so far:** nothing to read yet. The biggest leaf has 4 games and needs 15, so no arm has earned anything. That is what we expected this early.
- **One thing it caught:** the live filter rules were quietly changing the arm that the shadow map logs. I made the scorer ignore that and registered the problem for a fix (it affects the other shadow maps too).
- **Your call, only if you disagree:** how I grouped the multiple-test correction, and the 18:00Z start for pot of gold.
- No money, no orders, no switch. Any switch still needs your approval.

**W146.5 — NBA now has a second way to settle (plain English).** If the free score feed dies again, the bot can read Kalshi's own result instead, so a two-day silent stall can't repeat. It is built but switched OFF. On the box, Kalshi agreed with our settled NBA rows 1,500 of 1,500 times so far (that is 1,500 of 33,337, about 4%); the rest needs about 21 more runs. A new alarm now flags any game more than a day past its end with no settled result: NBA and NFL are clean, MLB shows 32 old October rows. No money, no orders. Pillar: PROOF.
- **Unmerged branches I did not touch (not mine):** data/nba-injury-reports (150 commits), w120-2-candidate-arms (5, the stale Mac checkout, GG-2054), session/w141-6-kv-cache-parked (3), session/w146-3-b1h-unmapped (1), rescue/mac-w120-2-20261205 (1). Your routing call.
- W146.6-ADD (auto): W146.6 addendum: stray-branch sweep after Wave 146 (158->109 worktrees) and first box read of leaf_key_fav_read, no forward looks yet

## W147.2 — challenger evidence fix (PROOF)
Each challenger map now records its own pick separately from the pick a live filter later swapped in, so a look at a challenger can't be contaminated by that swap. Betting, orders and old rows are unchanged; still no real money. Merged on local tests only (no automated checks run on that branch). Still to do: a box read to count how many past rows were affected (the known one is 93 of 1,052 on the challenger map).
