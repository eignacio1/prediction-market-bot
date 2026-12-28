# Window pilots and re-runs for Wave 184 (2026-12-26, SW-12)

**Re-run by the window.** 183.1 NBA (`fit_nba.py`): exact, points -0.0559 [-0.0869, -0.0249], rebounds -0.0112. 183.3 (`parlay_gap.py`): wrote back the filed file with no difference. 183.5 (`replay.py`): see the last line.

**184.4, what a player does per minute** (`pilot_rate.py`, 80,792 player games, 20+ minutes a game, real minutes given).
- Squared miss on points 34.51. If his shot volume that night were also known, 17.15: **about half of the miss is whether shots went in**, which nobody can price. "80% of our miss is per minute" is true and is not 80% to win.
- Shot volume over the last five games at weight .30, fitted 2021-24, read 2025-26: 34.574 to 34.300, -0.274 (se 0.049). Small and real. Not checked: whether `props_v2` already carries it; the game's own order is by game id, no date in the files.

**184.5, parlays.** The window told Earl the legs' market prices miss by .26c against our 11.1c. Not a fair pair: the first are 1,635 tickets of 8+ legs that hit 2.6% of the time (interval -1.1 to +1.9c), the second 125 tickets that hit 37%. No ticket was priced both ways, and the 125 keep no leg list.
- What the same tickets do say (`player_choices_183/parlay_gap.json`, `pairs`): 2,277 same-game pairs with an accepted link hit 4.7c [2.1, 7.4] more than multiplying, and still 4.2c [1.5, 6.9] more than our linked price. Our links recover about half a cent of it. NBA two teammates' points: 7.1c, and the link recovers none.

**184.3, a cheaper way in.** Two of our own results disagree: a bid one cent inside, four hours out, one hour to fill, NBA props (182.1): 19% filled, +1.6c a fill [0.2, 3.1] over 862 games, unfilled ones would have made 3.9c; not pre-registered. 183.6: a 30-minute bid at the best price fills 2-10% at worst place in line and adds .04-.06c. The time in the book and the place in line differ; nobody has compared them.

**184.4 again, against our own rate** (`pilot_rate_ours.py`, 12-28): 5,260 player games, 1,054 games, 2025-26, weight .30 fixed from earlier seasons. Real minutes 40.399 to 40.121, -0.278 (se 0.132). Our expected minutes 51.126 to 50.953, -0.173 (se 0.139): not clear of zero.
**183.5 re-run:** .436 / .399 / .315 again; single nights move by up to 2% (number library), no verdict changes.
