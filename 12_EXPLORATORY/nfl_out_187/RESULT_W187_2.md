# W187.2: football's list of who is out, read by the margin and the player lines

Everything is behind switches, OFF. Shadow only: no order, no install, Kelly 0, $0. Spec and expert sheet: `SPEC.md`.

## Short answer
- **The list was empty** because the ratings file was built once by hand on 12-25, before week 17's reports existed; nothing rebuilt
  or checked it, and an empty list read as a healthy team.
- **It is filled now:** `data/reference/nfl_who_is_out.csv`, 240 of 240 played 2026 games. Week 17 holds reserve-list men only: no
  report designations existed on 12-30, and the row and the scan say so.
- **Margin term:** today's fitted unit sizes, with the list filled, ship. **Not proven** by the declared test.
- **Passer (GG-2214):** the named starter takes the passing lines and the benched man has none, including in later weeks with no new date.
- **Player lines:** a listed receiver, back or tight end leaves and the men behind take the share.

## The margin, three ways (walk forward, 2018 to 2026 week 16, 2,467 games; miss = root mean squared, points)
A = no term. B = unit term, list filled. C = one plain count of missing starters in place of B. "Out" = Out, Doubtful or Reserve.

| games | n | A | B (refitted) | B (today's sizes) | C | close | B - A squared, 90% |
|---|---|---|---|---|---|---|---|
| all | 2467 | 12.956 | 12.917 | 12.907 | 12.947 | 12.669 | -1.01 [-2.18, +0.21] |
| 2024-26 | 810 | 12.643 | 12.558 | 12.577 | 12.624 | 12.306 | -2.15 [-4.04, -0.27] |

| other comparison, all games | squared, 90% |
|---|---|
| C - A | -0.22 [-1.26, +0.80] |
| C - B | +0.79 [-0.36, +1.94] |
| today's sizes - A (2018-21 partly in sample) | -1.27 [-2.42, -0.10] |
| today's sizes - A, 2022-26 only (1,379 games, out of sample) | -1.57 [-2.98, -0.15] |
| injury report only, no reserve - A (cannot ship) | -0.50 [-1.43, +0.50] |

- The plain count does not beat the unit term, so it does not ship.
- The declared interval spans zero, so the term is called unproven. The later-season rows below zero are subsets, not proof.
- Today's sizes (points per man): OL -0.715, SK -1.019, DL 1.357, BK 0.0, CB 1.170. The shipped coefficients are not changed.

## The list against who played (2026, 240 games)
| check | result |
|---|---|
| listed Out, Doubtful or Reserve | 5,380, of which 2 played |
| listed Questionable | 1,102, of which 721 played |
| regulars who sat | 2,304; 1,109 were on no list |
| of those 1,109 | 957 had left the team (941 not on its roster, 16 cut); 152 were on it (82 inactive, 31 active, 31 practice squad, 8 exempt) |

Reserve status, checked first (2024-26): 16,164 same-week reserve rows, 1 played. Not re-run for 2017-2023.

## The bundle and two games (`TWO_GAMES.md`)
Second price only; no order or choice on the server reads it. Centre = closing spread and total.

| game | our margin | prices both ways | moved | choices changed | no longer priced | newly priced |
|---|---|---|---|---|---|---|
| MIA at GB, week 15 (new passer) | no ratings state for week 15 | 84 | 50 | 18, all player | 15 | 15 |
| LAC at MIA, week 16 (lopsided) | +0.45 to -1.79 (close -4.5) | 84 | 42 | 16, all player | 9 | 5 |

A player "choice" is over or under 50% at a line fixed to the before median, so most start near 50 and cross easily.

## What changed in code
| what | switch | where |
|---|---|---|
| The list, its age check and server refresh | `PM_NFL_WHO_IS_OUT` | `nfl_engine/who_is_out.py`, `scripts/nfl_injury_snapshot.py` |
| Margin reads the list; the row says who it assumed out (`game_rating_out`) | `PM_NFL_WHO_IS_OUT` | `nfl_engine/game_rating.py` |
| Listed receivers, backs, tight ends leave the player lines | `PM_NFL_WHO_IS_OUT` | `board_draws/box_sources.py` |
| Named starter takes the passing lines (`named_passer`) | `PM_NFL_NAMED_PASSER` | `nfl_engine/player_layer.py`, `player_usage.py`, `v3_players.py`, `box_sources.py` |
| RED when the list is missing or a week old | none | `scripts/nfl_store_staleness.py`, scan hook shows one more line |

Both switches are in `deploy/board_switches_184.env`, so they act only when `PM_BOARD_SECOND_PRICE` is on (default off).

## Limits
- **Who throws does not change how much is thrown.** The named man's passing lines carry the same distribution the benched man's had
  (237.7 yards in week 15, 245.5 in week 16): passing volume comes from the team's simulated game.
- A later-week change is followed only while the ratings file is fresh (7 days), and that file is still built by hand. Without it only
  a change dated that week counts. `nfl_qb_change_dates.csv` is also not refreshed on a schedule.
- The server's copy of the list refreshes with the injury snapshot; the committed copy goes stale after 7 days, so a Mac scan turns RED.
- Not run on the server. 90-minute inactives are public for neither scheduled run.
