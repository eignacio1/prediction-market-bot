# W190.5 - from a story about a game to the strings that tell it (SPEC, committed before any code)

## Expert sheet
- Discipline: a portfolio manager with one idea and many instruments (M8), joint results (M6), depth (M3), tests that can fail (M10).
- Terms: story (a set of the game's own draws); string (one line, arm, side, way in, price); tells (wins more inside the story); toll (paid over the middle).
- Method: among small sets that keep most of the story, the cheapest toll. Rejected: Kelly or scenario CVaR weights (our price is not good enough to size on).
- Search: scenario and CVaR selection (https://optimization-online.org/wp-content/uploads/2016/05/5460.pdf), bad-model sizing (https://arxiv.org/pdf/2010.12508). Nothing on same-game redundancy; none better claimed.
- Evidence standard: no result is read. Chances are counts of draws. An arm's record is what the record stage hands us, with games and error.
- Reference class: a choice scored on the draws that made it looks better than it is; 183.5's set missed its bar.
- Failure modes here: (1) one bet bought twice under two names; (2) legs leaning one way read as spread risk; (3) an unmeasured link read as unrelated.
- Data: have draws and quotes (one saved night a sport; NFL and NHL nights hold no players). Lack: arm records and fills on main, combo quotes. Proxy: push_test's made-up games.

## The lean question, first (why 183.5's set may have missed)
A set for one story leans one way by construction. So: (a) a game is ONE paper unit, split over its distinct strings, so more
same-way strings never add money at risk; (b) a second or third string is taken only if it wins in at least 5% of draws where
the ones already in all lose; (c) the page prints, per set, how often every string loses at once, beside the best single string;
(d) 183.5's rule (least chance of losing everything, instead of least toll) is run on the same candidates and shown beside it.

## Stories (a rule on each draw; margin = home - away, total = home + away)
| story | NBA | NFL | NHL |
|---|---|---|---|
| home runs away / away runs away | by 12+ | by 14+ | by 3+ goals |
| close at the end | within 5 | within 3 | within 1 goal |
| slow game | total <= 217 | total <= 37 | total <= 4 |
| fast game | total >= 241 | total >= 52 | total >= 8 |
| the home / away man goes off | top scorer >= 1.3 x own middle draw | top receiver by yards, same rule | top point-getter has 2+ |

A man story exists only if the draws hold players. A story in under 2% of draws is not opened. NFL slow and fast are Kalshi's total,
and the page says so. Chance = share of draws; a string's chance = share of the same draws, inside and outside the story.

## Which strings (declared, version 1)
1. Same quote in several bands counts once. Only `can` strings with a leg the draws can settle. Cost = entry + fee, kept in [0.05, 0.95].
2. A string **tells** a story if its chance inside is at least 0.15 above its chance overall.
3. **Evidence, per arm.** RIDE, FADE, MOMENTUM, POT_OF_GOLD: a record with net > 0 over >= 10 games (paper_stake.MIN_GAMES). MODEL_FADE: our edge
   after cost > 0, and no losing record. REST: a record with net > 0 and at least one fill. No record: "open to explore", listed, not chosen.
4. **Our price alone** (MODEL_FADE with no record): where any string telling the story has a record, a set must hold a record-backed string.
5. **Same bet:** phi of the two win patterns >= 0.8 (183.5's line: 90% of the variance of one bet twice). Counted once. phi <= -0.8, or the other
   side of one line: never together.
6. **Link:** two game lines are linked by the draws. Any pair with a player needs an accepted measured link (`board_draws/pairs.py`) or is refused
   together; the same man, same stat, another line is settled by the draws. NFL receiver pairs take phi from the measured link, not the draws (GG-2189).
7. Candidates: per story, the 20 backed tellers that win most often inside the story per unit of cost. Sets of 1 to 3.
   kept = correlation over draws of the set's profit (unit split evenly) with the story. Best kept < 0.3: none.
   Among sets with kept >= 0.8 x best: the least toll per unit ((cost - middle) / cost), then fewer strings, then more kept.
8. **The game's route:** the story sets together; a same-bet repeat is dropped (cheaper toll stays) and it is listed under both stories;
   the one unit is split over what is left.

## Parlays, size, way out
- A chosen pair is also shown as a parlay: our joint chance beside the product. No combo quote exists, so a parlay is never chosen. No string is added.
- Paper size: flat (the game's $1 unit split evenly) beside size-by-reason (`paper_stake.size`'s dollars over the number of chosen
  strings), both logged, Kelly 0, no order.
- Way out: `exit_rules.RULE_MAP` (hold). Measured only on NBA winners (W177.3); everywhere else "hold - not measured".

## The bar
No chosen set holds two same-bet strings; each story's chance equals a direct count; no set from our price alone where another arm has a
record; a game with nothing behind any string returns none. One story, five strings, their overlap and cost are checked by hand a sport.
No constant above is fitted on results. Anything else run is listed in the RESULT.

## Amendment 2, 2026-12-31: options are routed, never removed (window addendum, after the first pages; no result read)
Where this differs from the sections above, this wins.
- **Every string that can act gets a place in one order for the game.** Nothing is cut for lack of our price, lack of a record, its cost, or because the
  draws cannot settle it. A string that cannot act keeps its reason and has no place (the trade does not exist now).
- **Order:** chosen; then own record positive (`backed`), a view's price alone (`view`), `open to explore`, **no bet** (one option in the order),
  then a losing record (net <= 0 over >= 10 games). Inside a step: tells a story first, how much more often it wins inside the story per dollar,
  edge, toll. A record under 10 games is `open`, not losing. A waiting way in is `backed` only with a positive record and a fill.
- **Choosing:** from `backed` and `view`; where a story has neither, from `open`. No bet for a story only when no string tells it, every string that
  tells it has a losing record, or nothing keeps 0.3 of it. The 0.05 to 0.95 cost band is gone (the toll already charges a longshot).
  "Tells" is inside minus overall >= 0.15, **or** inside >= 0.05 and twice the overall (so a longshot can tell a story). The 20 searched are
  those that alone keep most of the story. A waiting way in with no fill record is searched only where taking the same quote is not.
- **Link not known** (a player pair nothing measured, or a line the draws cannot settle): kept and marked. Paper size assumes the worst, that the
  two are one bet: they share one slice. Chance both or all lose is printed at its worst case. Draws phi >= 0.8 still counts them once.
- **A story may start from the market's ladder** (where the draws hold no such man, or no draws): chance = that line's middle price, and only rungs
  of that ladder tell it (nested, so exact). NFL slow and fast are the market's total. **Or from news** (`ctx["news"]` items
  `{"text", "tickers"}`; no runner fills it yet): no chance is given, and the strings on those lines are listed under it.
- **New bar:** take our price away (draws kept) and the only strings that leave the order are MODEL_FADE's "our game" strings.

## Amendment 3, 2026-12-31: declared after reading the second set of pages (design only; no result exists or was read)
- **Seen:** under amendment 2 any positive edge, even +0.0c, shut the open strings out of the choice, so "BOS runs away" (40% of draws) was told
  by a team total keeping 0.32 of it while the spread keeps nearly all. That is our price acting as a gate.
- **Now:** choosing is from `backed` first; otherwise from `view` and `open` **together**. Among the sets keeping >= 0.8 of the best, the least
  net toll: toll minus our positive edge per dollar. Our price enters there and nowhere else in the choice. The listed order is unchanged.
- **Ladder stories** (player, no draws) use the same keep-then-net-toll rule, the correlation worked from the two chances (nested ladder).
- **Paper size:** the game is one unit whatever the links, so even "all one bet" puts at most one unit at risk; strings with a link not known
  share one slice beside the others.
