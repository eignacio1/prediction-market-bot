# Where our facts come from, and what replaces the league sites

**Last reviewed:** 2026-12-30 (SW-12). Terms read by the window at the source that day unless said. Not legal advice. Earl 12-30: baseball has a long runway; the NBA, NFL and NHL come first; feeds in use keep running until replaced.

| Sport | What we need | Today | Can it stay? | Replacement we already have or can reach | What is missing |
|---|---|---|---|---|---|
| NFL | plays, rosters, injuries, results | nflverse releases | yes (licensed release data) | - | nothing |
| NFL | forecast | Open-Meteo | yes: non-commercial, under 10,000 calls a day, credit | - | a paid plan if this ever becomes a product |
| NBA | plays and boxes (history) | sportsdataverse releases | licence of the release not read yet | API-Sports (free plan, 100 calls a day) for tonight's boxes | read the release licence |
| NBA | official injury report | NBA.com PDF | no: NBA.com bars its statistics for any gambling use and regular databases | Muse's lineups (Pivotal DFS) every 30 minutes before tip | who is doubtful the night before |
| NBA | score, clock, five on the floor | Kalshi's live feed | yes, our venue | - | nothing |
| NHL | schedule, scores, live state | league feed (api-web.nhle.com) | no: bars unauthorized automated collection; personal, non-commercial | Kalshi's live feed and listings (reader exists, W176.1) | goalie pulled, power play state |
| NHL | shots, skaters, goalies, history | league feed | same | MoneyPuck downloads: every shot since 2007-08, game-by-game skaters, goalies, teams, this season nightly; non-commercial, credit MoneyPuck | shifts, faceoffs; betting use not mentioned: ask by email |
| NHL | tonight's goalies | Fantasy Hockey Lab through Muse | not forbidden (Muse job F) | - | nothing |
| MLB | everything | league feed | no | Retrosheet for past games | lineups, pitch detail; before March |

**All of them say non-commercial or are silent on betting.** That is fine to know now and must be settled before real money or other users (G6).

**Order.** 1. NHL scores and schedule from Kalshi (small: the reader exists). 2. NHL team, skater and goalie tables from MoneyPuck, compared with ours on a past month before anything switches. 3. NBA injury report: measure what is lost with Muse's lineups alone. 4. The rest of the table's gaps.
These are swaps under the engines, not new models. They go into the wiring program's "across" wave (191), one block, unless a feed breaks sooner.
