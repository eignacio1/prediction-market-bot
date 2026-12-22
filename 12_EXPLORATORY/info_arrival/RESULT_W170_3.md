# W170.3 — does availability news arrive before the price moves? (EXPLORATORY, 2026-12-22)

**Answer: no, not at the time we hold it.** At Muse's current timing availability is a **pre-game prior, not a timing edge**. All 10
takeable-net tests are below zero after BH (q=0.05). Hypothesis closed (EXP-W170-3, parked for R&D). Nothing goes to the DESK registry.

Events (team-game): NHL 113 (goalie confirmed who is not the season starts leader), NBA 67 (current starter listed out), NFL 51 (inactive
who is a current starter); 2026-11-10 to 12-21. Cents per contract, signed toward the news, 95% intervals from a bootstrap by game.
Full output: `RUN_OUTPUT_W170_3.txt`. Code: `run_w170_3.py`. Muse run timing: `MUSE_SCHEDULE_RECOMMENDATION.md`.

## Price path (snapshot−6 h → start) and what was takeable

Entry at the touch at snapshot+2 min, after the taker fee, marked at the start mid.

| News / market | n (games) | total move | before snapshot | after snapshot | share before | net |
|---|---|---|---|---|---|---|
| NBA moneyline | 55 (48) | +1.16 [+0.25, +2.26] | +1.41 [+0.79, +2.11] | −0.25 [−0.98, +0.62] | 1.21 [0.70, 3.63] | −2.15 [−2.94, −1.32] |
| NBA spread | 55 (48) | +1.56 [+0.55, +2.72] | +1.91 [+1.16, +2.76] | −0.35 [−1.12, +0.50] | 1.22 [0.78, 2.80] | −2.65 [−3.47, −1.82] |
| NBA total | 55 (48) | +0.78 [−0.55, +1.99] | +1.33 [+0.24, +2.46] | −0.55 [−1.38, +0.26] | 1.70 [0.77, 14.2] | −2.90 [−3.70, −2.10] |
| NBA out player's points | 29 (23) | −0.19 [−1.76, +1.56] | −0.72 [−2.05, +0.52] | +0.53 [−0.41, +2.14] | n/a | −2.58 [−3.52, −0.91] |
| NHL moneyline | 78 (75) | +0.03 [−0.41, +0.49] | +0.33 [+0.03, +0.66] | −0.30 [−0.59, −0.02] | n/a | −2.48 [−2.78, −2.21] |
| NHL spread | 79 (76) | +0.24 [−0.11, +0.60] | +0.37 [+0.13, +0.61] | −0.13 [−0.36, +0.11] | 1.53 [0.77, 12.0] | −2.25 [−2.49, −2.02] |
| NHL total | 79 (76) | +0.65 [+0.20, +1.09] | +0.44 [+0.18, +0.72] | +0.20 [−0.13, +0.53] | 0.69 [0.38, 1.46] | −2.04 [−2.38, −1.71] |
| NFL moneyline | 36 (24) | −0.06 [−0.38, +0.32] | +0.06 [−0.18, +0.38] | −0.11 [−0.30, +0.05] | n/a | −2.01 [−2.27, −1.76] |
| NFL spread | 36 (24) | +0.11 [−0.42, +0.71] | +0.22 [−0.06, +0.64] | −0.11 [−0.45, +0.21] | 2.00 [0.50, 6.50] | −2.41 [−2.76, −2.12] |
| NFL total | 36 (24) | −0.36 [−1.03, +0.34] | −0.14 [−0.68, +0.41] | −0.22 [−0.56, +0.08] | n/a | −2.50 [−2.80, −2.24] |

- A share above 1 means the price had gone further by the snapshot than it ended at. Where the total move is about zero the share means
  nothing (n/a, and read NFL spread the same way).
- Dropping games where both teams had news: NBA total moves get larger (moneyline +1.83, spread +2.33) and the after-snapshot part stays
  at zero (+0.11, −0.05).
- Single NBA games still moved up to 14¢ after the snapshot, in no consistent direction.
- Snapshot at or after start (no entry possible): NHL moneyline 34 of 112, NBA 12 of 67, NFL 14 of 50.

## Latency: how early a snapshot would have to arrive

| News | half of a ≥2¢ move was done, median before our snapshot | snapshot behind the source's own publish time |
|---|---|---|
| NHL goalie | 101 min moneyline / 91 spread / 61 total (n 16 / 14 / 19) | 94–98 min |
| NBA starter out | 98 min moneyline / 105 spread / 200 total (n 18 / 23 / 24) | no publish time in the feed |
| NFL inactive | 81–143 min (n 5–7) | 38–43 min |

- **NHL: a faster schedule alone does not fix it.** From the publish time to 60 min later the moneyline gains about 0.4¢ and the total
  about 0.1¢. The cost to take is about 2¢ or more. To catch the earlier part we would need a source that knows before the confirmation
  is published.
- **NFL: nothing to catch on game lines** at any speed: the mean path is flat (within about 0.2¢) around the team's announcement.
- **NBA: the move is real and it is finished before we hold it.** Median lead at our snapshot is 4 h before tip. Capturing half of it
  needs the news at least 1.5 to 3.5 h earlier than that. Without a publish time we cannot say the move was caused by this item.

## METHODS
- **M7 event study** around `snapshot_at_utc`, and around the source publish time where the feed has one. Prices are Kalshi 1-minute
  candlesticks (bid and ask closes); a quote wider than 10¢ is not a price. The local archive only picks the main rung, as of snapshot−1 h.
- **M2 which news matters:** NHL goalie other than the season starts leader; NBA out + started the last game and ≥3 of the last 5; NFL
  inactive with ≥50% of snaps over the last 3 weeks and played the latest one. All use earlier games only.
- **M4:** bootstrap by game (4,000 draws), BH across the 10 news × market tests, one event per team-game for game lines.
- **Failure modes checked:** look-ahead (rung and starter status use earlier data); two-sided games (cut above); rows lost to a team-name
  mapping bug (found and fixed, 52 snapshot rows). Fail to pay is mostly fee plus half spread, not a wrong-way move.
- Outside reading: soccer absences show slow then lagged price reaction
  ([Fischer & Schmal 2025](https://ideas.repec.org/a/bla/ecinqu/v63y2025i1p236-264.html)); news-to-line gaps in US books are reported as
  seconds ([Action Network](https://www.actionnetwork.com/education/how-injuries-affect-betting-lines-a-guide-to-market-movement)).

## NOT VERIFIED
- "Not the season starter" is not the market's expectation; a planned backup on a back-to-back counts as news here.
- NFL player props: not measured. Only 14 of 72 starter inactives were QB/RB/WR/TE and none of their markets stayed tight from
  snapshot−6 h to start. Kalshi lists no NHL goalie prop.
- How Kalshi settles a prop for a player who does not play was not checked; the NBA prop row is a price mark only. It also drops players
  whose market went wide or closed (survivorship).
- Trade prints were not used: the pulled set ends 11-08, before these events. No depth or fill size was checked.
- NBA events are mostly 11-10 to 11-24 (Muse lineup source down since 12-08, GG-2070).
- Spread price paths include games from 12-14. No arm P&L from H-POOLED-1's sealed population was computed.
