# Muse schedule from the price data (W170.3 add-on, EXPLORATORY, 2026-12-22)

**Bottom line.** Do not buy more snapshot runs for timing. No schedule here captures a move worth more than it costs to trade (about 2 to 3¢).
Availability snapshots feed **pre-game priors**: one run per game day, taken when the information is most complete, not earliest.
The one open question is an NBA morning injury-report run.

## Recommendation per job

| Job | Latest time that keeps most of the move | Verdict | Runs / week for this job | Current |
|---|---|---|---|---|
| NHL goalies | 8 h before puck drop (keeps 72%), but only 23% of goalies are confirmed by then. By 6 h (64% confirmed) none is left | **No feasible snapshot catches the move. Priors only** | 7 (one per day) | 7, at 3:30 PM PT |
| NBA lineups (starter out) | **8 h before tip** (keeps 77% of game-line move). At 6 h: 32%. At 2 h: 19% | Priors only as scheduled. 3:45 PM PT is after the move | 7 (keep) | 7, at 3:45 PM PT |
| NFL inactives | No move to catch (-0.07¢, interval spans zero). The list publishes 90 min before kickoff | **Priors only** | about 7 for every start window; 4 for one per game day | 5 |

- **NHL:** keep 7. A later run sees more confirmations (74% at 2 h, 83% at 30 min before puck drop). The median first game of the day starts 4:00 PM PT,
  so 3:30 PM is already about as late as one daily run can go. Some days start earlier (as early as 5 AM PT); one daily run misses those.
  Covering every start window would take about 18 runs a week and buys no trade.
- **NBA:** keep the 3:45 PM run. It is what the props producer reads for availability. Some tips are earlier than it (first tip as early as
  12:00 PT). Covering every start window would take about 17 runs a week.
- **NFL:** keep the 5. Move them for completeness only: after the list posts (90 min before kickoff) and before kickoff.

## Optional: one test, 7 extra runs a week
An **NBA official injury report run at 8:00 AM PT daily** for two weeks (14 runs). It answers one thing not measured here: does the 8 AM report
already list the starters who are later out? If it does, the bot's prior and resting orders could use it 8 hours early. It is **not** a trade
on its own: the move still ahead then is +1.2¢ against about 2 to 3¢ of cost. Last week Muse used 26% of its weekly limit; the snapshots already
scheduled still come first.

## Move still ahead, by minutes before start
Cents per contract toward the news, moneyline, spread and total pooled, measured from the price 12 h before start. Intervals are 95%, resampled by game.

| Minutes before start | NBA (48 games) | NHL (95 games) | NFL (33 games) |
|---|---|---|---|
| total move | +1.53 [+0.65, +2.52] | +0.34 [+0.06, +0.62] | -0.07 [-0.44, +0.30] |
| 600 | +1.40 [+0.53, +2.36] | +0.36 [+0.10, +0.61] | -0.04 |
| 480 | +1.18 [+0.37, +2.05] | +0.25 [-0.02, +0.50] | -0.06 |
| 360 | +0.48 [-0.30, +1.38] | 0.00 [-0.21, +0.19] | -0.08 |
| 240 | +0.33 [-0.38, +1.11] | -0.03 | -0.15 |
| 120 | +0.28 [-0.40, +1.03] | +0.04 | -0.11 |
| 60 | -0.27 [-0.70, +0.17] | -0.01 | -0.13 |

NHL at the moment the source publishes the goalie (median 7 h before start): 25% of an already small move is left (+0.08¢ [-0.16, +0.32]).
NBA player points props (19 games): no move detectable (+1.00¢ [-1.09, +3.35]).

## Method and limits
M7 event study, M4 game-clustered bootstrap. Code `muse_schedule.py`, full output `RUN_OUTPUT_MUSE_SCHEDULE.txt`. "Most of the move" means at
least half of the move from 12 h before start to start. Grid points are 600, 480, 360, 300, 240, 180, 150, 120, 90, 75, 60 and 30 minutes.

**Not verified:**
- That the price move from 8 h to 6 h before an NBA tip is the injury news. The events were picked from lineup snapshots taken hours later.
- What an 8 AM PT NBA report lists. No morning snapshot exists to check.
- Moves earlier than 12 h before start (news from the day before) are outside the window.
- NFL practice / injury reports (Wed to Fri), referee crews and receiving-role runs were not studied. NHL and NFL player props: no usable data.
- Slate counts come from the last four weeks and will differ on holidays and late in the season.
