# W177.5 SPEC: one in-game NBA price that knows the floor (challenger, nothing installed, Kelly 0)

**Vision pillar:** BREADTH (B1H) and DEPTH (D4). Written 2026-12-24 before any code, pull or score.

## Expert sheet
1. **Discipline:** in-running basketball pricing (M2 possession model with rotation as a process, M1, M10, M9, M12). **Terms:** *usual share* = a player's share of the team's minutes over its last 10 games before tonight; *persistence* rho(x) = how much of "on the floor now, minus usual share" is still there x game seconds later.
2. **Chosen:** W176.2 `draw_rest` means shifted by floor value x possessions x rho(x), plus the usual rotation without players who are gone. **Rejected:** a substitution-by-substitution coach simulator (too many free parameters for a 0.00153 table gain); and "current five for all time left" (false, and what the expert rejects).
3. **No double counting:** the W176.2 table already holds average benching and closing behaviour by score state, so only *who* is different is added: V(current) - V(usual), decayed, and V(usual without gone) - V(usual).
4. **Evidence:** 2025-26 only, never fitted; rho and foul / exit rules from 2022-23..2024-25; player values from the daily book fit on games before each date. Paired log loss, game-clustered, same seeds. Coefficient on the floor value fixed at 1 before looking.
5. **Reference class:** the score-and-clock model (W176.2) is the floor to beat; the market mid is not judged here (W176.3 closed the price-move question). Search: nothing found that does rotation-aware in-game pricing better; shift-level WPA ([arXiv 1604.03186](https://arxiv.org/pdf/1604.03186)) and rating-prior lineups ([arXiv 2601.15000](https://arxiv.org/pdf/2601.15000)) support additive player values; FiveThirtyEight used a score model with a late tree.
6. **Failure modes here:** (a) lineup effect applied to the whole time left; (b) a fouled-out or departed player still in the baseline; (c) stale 2025-26 rosters read as tonight's (count unknown and baseline source on every row).
7. **Expected result:** small. Floor sd is about 4.4 points per 100; over a few minutes that is under half a point of margin. "Adds nothing" is the likely outcome.
8. **Have:** lineups, possessions, box, pbp 2022-23..2025-26. **Lack:** 2026-27 event store, injury times, inactive list in the live feed. **Proxy:** exits from time off the floor; rosters from the recorder's own earlier games, then a 2025-26 file.

## Price
- Per second of game time x after now: delta(x) = rho_state(x) * [V(five now) - V(usual available)] + [V(usual available) - V(usual)].
  V is linear in players (offence and defence effect plus role effects, book of the date). Unknown name = league value (0), counted.
- Points = delta / 100 * possessions; possessions per team per 48 min = pre-game total / (2 * book intercept).
- Margin takes home minus away; total takes both sides' scoring. No shift in overtime.
- **Usual** = shares over players who dress. **Available** = fouled out (6) and ejected removed; 5 fouls and a long absence scaled by the factor measured in 2022-23..2024-25; freed share to teammates in proportion to their share, none above 0.9.
- No five known on a side, or no usual rotation: that side adds nothing. No lineup at all: output byte-identical to W176.2 (test).

## Table to measure (fit seasons)
rho(x) by period and score state (within 8, 9 to 19, 20+); share of the usual minutes played after a 5th foul; chance to return after k seconds off, for players with usual share at least 0.5; minutes to the next change of a five (reported only).

## Judge (2025-26)
Checkpoints end Q1, half, end Q3, 6:00, 2:00; winner, spread at round(m)+0.5, total at round(t)+0.5; 20,000 draws, seed i*8+j, clip 0.001; `cluster_bootstrap` 90%.
**Pass (W176.2's rule):** floor minus no-floor, three markets averaged by game, interval below zero at 2 or more checkpoints and above zero at none.
**Pass:** the price written to rows is the floor price. **Fail:** the price is score-and-clock; the floor price is logged beside it.
Also shown: games where an opening-five player had left by half time (played none of the second half; a cut made after the fact, for reporting only), calibration gap by market, names unknown.

## Amendments, 2026-12-24 (after the lineup table, before any score)

1. **Books.** The daily 2025-26 books already cached (`exp_output/NBA_FLOOR/books_2026.pkl`, each fit from earlier days only) replace
   the monthly books: more current, same point-in-time rule.
2. **Who never appeared.** From the end of Q1 (720 s played) a player not yet seen on the floor is treated like a pre-game out:
   removed from the usual rotation and from the available one. Pre-game outs are removed from both at all times.
3. **rho has two forms**, measured separately: `live` (the side has a lineup entry in the current period) and `break` (the five that
   ended a period, used at a break). Mid-Q1 with no entry takes the opening five from the lineup rows. Mid-period in Q2-Q4 with no
   entry this period, the five is unknown: the five-now part is zero and the row says `five_stale`. The five at a time t is the sample
   that ended at t (never the one that starts at t).
4. **The usual rotation on a live night.** There is no 2026-27 event store and the lineup rows list only five and the outs. The
   recorder therefore learns each team's usual shares from the games it has itself seen finish (last 10). A team with fewer than 3
   has no usual rotation: its floor part is zero, so the price is the score-and-clock price, and the row says so. Last season's
   rotations are not used: a stale rotation is the thing this block must not show.
5. **Fouls.** The factor for five fouls is 0.77 of usual, for a long absence the measured one; a player with both takes the smaller.
   Ejections cannot be seen in the judging grid and are not judged.
