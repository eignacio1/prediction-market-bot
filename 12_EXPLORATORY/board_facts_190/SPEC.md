# W190.2 SPEC: the state of a game as of one moment

Written before any code. BET TEST: none. No result is read. Shadow only: no order, Kelly 0, $0.

## Expert sheet

Working as a live trader. The trader's four checks on every fact:
1. **When did we know it?** Nothing is used before its `known_at`. No time = "time not known", used in a reconstruction only and said so.
2. **Does a model of ours respond to it, and was that response measured?** Measured: it moves the price. Not measured: it is written on the string
   as a fact with no effect. No hot-hand bonus, no run bonus.
3. **Is it already in the price?** Score and banked points carry runs, streaks and cold spells. Adding them again counts them twice.
4. **Is silence news?** A feed we do not have, or an empty or old list, is BLIND, never "no change" and never "everybody healthy" (lesson 187.2).

Current practice (web search, 2026-12-30): sportsbooks do not publish how they price an injury in-game. The public descriptions say the same
shape: lower the team's strength by the player's measured value, then play the rest of the game from the score and clock. That is what is built
here (recompute the start, keep the in-game maths). Nothing found that measures a part-game injury; neither do we, so it is labelled.

Method (chain): load M2 (event time and time-known stored apart, M14) > diagnose M10 > build M2 > calibrate M1 (no new number is fitted) >
judge M10 (tests that can fail: a planted dead fact must move nothing, a planted live one must move; a lean moved and a price moved are
counted apart, lessons 189.1 and 189.5). Failure modes checked: look-ahead on the time of a fact; an injury counted twice (already out in the
saved game); the random draw mistaken for the effect of a fact (same seed with and without); minutes not adding to 240.

## The fact list

Delay = how long after it happens we hold it. "Moves" = a model of ours re-prices on it with a measured number. "Written" = on the string, no effect.

### NBA
| Fact | From | Delay | Responds | Status |
|---|---|---|---|---|
| score, clock | Kalshi live feed (`kalshi_live`) | one recorder pass (a minute) | `rest_of_game.draw_rest` | moves |
| players' points, rebounds, assists, threes so far | the feed's play descriptions | same | banked on player strings | moves (rest of line unmeasured) |
| fouled out (6) | feed descriptions, counted | same | rebuild without him | moves (whole-game numbers) |
| ruled out before the game | lineup / report snapshots (`who_plays`) | snapshot cadence | `who_plays.compose` | moves |
| left the game (hurt, ejected) | a dated news line; the feed has no injury field | as the line arrives | rebuild without him | moves (whole-game numbers) |
| five on the floor, minutes on floor | feed rotations | not measured minute by minute | floor table | written (did not improve the price, W176.3) |
| fouls (under 6), team fouls | feed | a pass | none | written |
| run, streak, cold spell | score and plays | a pass | already in score and banked points | written (a first-half surprise gives 0.21 back, W176.2: inside `draw_rest`) |
| rest days, Muse reads, PAM types | what we hold with a date before the game | before tip | none measured in-game | written / listed |

### NFL
| Fact | From | Delay | Responds | Status |
|---|---|---|---|---|
| score, clock, down, distance, field position, possession | Kalshi live feed | a pass | frozen in-game maths | moves (already) |
| quarterback leaves or is ruled out | dated news line; play descriptions | as it arrives | rating's quarterback worth, start margin shifted | moves (whole-game number; dated starter only, the fitted extra drop is not proven) |
| another starter ruled out before the game | who-is-out list | weekly build | game rating units (pre-game) | written in-game |
| another player hurt in-game | news / descriptions | as it arrives | none | written: no effect measured |
| drives, momentum, streaks | feed | a pass | score and field position carry them | written |
| weather | forecast | before kickoff | rating wind (pre-game) | written in-game |

### NHL
| Fact | From | Delay | Responds | Status |
|---|---|---|---|---|
| score, clock | Kalshi live feed | a pass | frozen in-game maths | moves (already) |
| power play, goalie pulled (extra attacker) | feed strength / `empty_net` | a pass | fitted state multipliers in the frozen maths | moves (already) |
| starting goalie replaced | dated news line | as it arrives | late goalie re-price rebuild, if the game's inputs are saved | moves (whole-game number) |
| goalie named before the game | goalie snapshots | snapshot cadence | late re-price saves a new game | moves |
| skater hurt or leaves | news | as it arrives | absences pass on totals only, weight off | written: no effect measured |
| runs, shot pressure | feed | a pass | none measured | written |
| Recorder gap | no hockey saved feed on file to check the play text | | | not verified |

### MLB (written, not filled)
score, inning, outs, bases, count; starting pitcher pulled; bullpen used last three days; lineup scratch; player leaves; pitch count and
velocity drop; weather and wind; umpire; rain delay.

## What is built
- `game_board/facts.py`: facts built once a game at one moment, then every string of the game reads the same answer. `update` returns
  `our_p`, `price_as_of`, `facts`, before the arms choose. Plan depth is kept.
- A man out is one mechanism: rebuild the saved game without him with the sport's own pre-game machinery and the same seed, written beside the
  saved games, and let the in-game part scale it by the time left.
- NBA in-game: four game-line families in three T4 sub-bands (registered, not live), priced by `draw_rest` from our saved game.
