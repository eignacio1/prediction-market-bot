
## W162.2 — props and parlays (2026-12-18)
- Checked whether the bot's models can earn their keep on player props and parlays. Player props are well covered for NBA (every game sampled); NFL props have prices an hour before kickoff in only about 4 games in 10.
- A simple generic model, given the market's own price at one point on the ladder, already lands close to the market on NBA props. NFL receiving and rushing yards are where it falls well short, so that is where a real model might add something.
- Parlays have no posted price at all (they trade by request), and most never trade. They can only be judged against last trade prices.
- Not done: the engine's own scores and the parlay scoring. They need a run on the server; the task is written and tested but not run. No real money involved.
