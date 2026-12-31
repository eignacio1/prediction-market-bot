# W188.4: every NBA player's drawn average equals the price that feeds it (written 2026-12-30, before any code, pull or score)

## Expert sheet
- Discipline: basketball game simulation and player prop pricing (allocating a team score to players).
- Terms: usage share, team total, multinomial split, Jensen gap on a ratio of random weights, biproportional fitting, calibration of tails.
- Method: solve one weight per player on the draws' own weights until E[share x team points] is his price (the fixed point of iterative proportional fitting). Rejected: adding the shortfall to drawn points afterwards (breaks "players add to the team" and integer counts).
- Evidence: 2024-25 for the cause and any fit; 2026-27 to date judged once, 90% interval clustered by game; a second look at this season (187.1 was the first).
- Reference class: biproportional scaling of shares to fixed totals (Pukelsheim 2014, https://opus.bibliothek.uni-augsburg.de/opus4/files/50780/50780.pdf); searched, found no published method for prop shares under a drawn team total.
- Likely failures: prices that cannot fit under the total get hidden by the solve; the star's points are taken from others who then miss; a width term tuned to the judged season.
- Have: NBA box scores 2021-22 on. Lack: the live engine's totals and injury reports for past games. Proxy: 187.1's stand-in team draws (margin N(spread,13.5), total N(league mean,17)).

## Cause (step 2, before any version is scored)
2024-25. Per team-game: load = sum of the players' priced points / mean of the drawn team points. Table by load band
(<=0.90, 0.90-0.97, >0.97): team-games, stars, stars' drawn minus priced, everyone else's. The pilot is confirmed if the stars'
shortfall grows with load. Above 0.97 (prices plus the bench floor exceed the score) nothing is solved: the game is left as
today, counted, and the input at fault is looked for (absent men priced, or the total too low), with the total also taken as
the team's mean to date as a second proxy.

## Two versions, declared now (baseline = 187.1's draw: blowout trim centred, three floor on)
- A, average only: player weights solved so drawn mean points = price on every man in a game with room. Rebounds and assists
  get the same one-factor correction only if step 2 shows they lose 0.1 or more for stars. Threes are a share of drawn points and are re-judged.
- B, average and width: A, plus a second form-noise value for high-usage men only (priced points >= 17% of the team's mean and
  24+ minutes), fitted on 2022-23 to 2024-25 by the stars' 20+/25+/30+ counts. Built only if A misses the 25+ bar on 2024-25.
Both sit behind one new switch each, default off; off is byte-identical.

## Judge
2026-27 to date, box scores, players who played, the price of 187.1's judge (no injury report). Squared miss on points,
rebounds, assists, threes; all players and stars (8+ games, usage 24+, 24+ minutes); 90% interval by game. Stars' 20+, 25+,
30+ said against happened. Games after 12-27 shown apart.
Bar: stars' drawn points within 0.3 of the price in games with room (full games counted and shown apart); stars' 25+ within 3
points of what happened; no stat worse for all players (worse = the 90% interval wholly above zero); memory on 12 games within
10 MB of 217 MB. If only A passes, A ships and the tail gap is reported.
