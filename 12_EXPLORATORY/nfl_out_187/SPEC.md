# SPEC W187.2: football's list of who is out (written 2026-12-30, before any code, pull or score of this block)

## Expert sheet
- Discipline: NFL availability as a sportsbook's head football trader runs it. Terms: designation (Out, Doubtful, Questionable), usual snap share, reserve list, inactives, news time, close.
- Chosen: one dated file of who is listed out, read by both the margin and the player lines, with an empty or old list shown as a fault. Rejected: "missed the last game" (sorts by state, not value); a value per player (nothing here measures it); a new fitted unit table.
- Evidence: walk forward from 2018, each season's sizes from earlier seasons, squared miss on the margin, 90% interval resampled by season-week, the close beside it.
- Reference class: regular starters listed Out or Doubtful; the pilot puts one at +0.67 points (error 0.19) against a plain rating and +0.22 (0.18) against the close.
- Failure modes: (1) a status published after our price leaks in (2025-26 reports carry no time); (2) the same man counted twice (two terms, or a long absence already in the team's rating); (3) who actually sat used as if known; (4) an empty list read as a healthy team; (5) a playoff week dropped by a regular-season filter.
- Have: injury reports and snap counts 2013-2026. Lack: the hour of each 2025-26 report, the 90-minute inactives, any value of a single man.

## Why the list emptied (step 1)
- The committed ratings file was built 2026-12-25 19:44Z by `nfl_passer_181/weekly.sh`, run by hand. Week 17's reports did not exist yet, week 16's Sunday and Monday designations were not out: 6 of 16 and 0 of 16 games filled.
- Nothing reruns it (no cron or workflow names it) and nothing checks it: `game_rating` reads `{}` as nobody out. Nobody was told.
- Public by the server's runs on a Sunday: Friday's final report is out before both 07:05Z and 14:30Z. Monday games: Saturday's. Thursday: Wednesday's. The 90-minute inactives are public for neither.

## Declared before any score
- **The list** (`who_is_out.py`): a man with a usual snap share of at least 0.40 (mean over the games he played of the team's last 6, at least 3 played, within 400 days: today's term's own rule), listed Out, Doubtful or Questionable in that week's report, quarterbacks excluded. `starter` = at least 60% of snaps in 3 of his last 4 (the pilot's rule). Built from games before the game's day only.
- **Reserve status** is used only if step 1b shows it is public before the game it is stamped on; otherwise the injury report alone.
- **Three margins, same games** (2018 to 2026, playoffs included): A no term; B today's term (four unit sizes) with the list filled; C one size x (away starters Out or Doubtful - home starters Out or Doubtful), REPLACING B. Every size is fitted on seasons before the one scored.
- **What ships:** C only if its squared miss is below B's with the 90% interval of (C - B) below zero and it is no worse than A. Otherwise B, list filled, called unproven unless (B - A)'s interval is below zero. If B is worse than A and C is not, C ships. If both are worse than A, the term is zero.
- **Passer:** where a CONFIRMED dated change is public before the price, the named man takes the passing lines and the benched man has none. No fit.
- **Player lines:** a listed Out or Doubtful receiver, back or tight end passes his share by the shares already measured (W168.4). Questionable stays in. No fit.
- Already read before: 2018-2026 (180.2, 186.1, the 187 pilot). This is not a fresh holdout.

## Sources read (one search)
Trade write-ups give point values by hand, mostly for quarterbacks; ELWAY keeps the quarterback as an adjustment on top of the team rating. None gave a backtest of a non-quarterback out list. Nothing better than the above.

## Step 1b and one amendment (written before any margin was scored)
- Reserve status passes: 2024 to 2026, nobody listed RES played that week (16,164 rows, 1 played; first week on reserve 1,914, 0 played). It is in the list.
- So in B and C "out" means Out, Doubtful or Reserve (C counts starters only). B without the reserve list is shown beside, as a diagnostic that cannot ship.
- B's sizes are refitted on earlier seasons (from 2017) so the comparison is walk forward; today's shipped sizes (fitted on 2018-2021) are shown beside, since they are what would run.

## Amendment after step 6 (no effect on the margin numbers)
The two-game run showed Miami week 16 still pricing McCord: Willis had started week 15 and no new date exists for week 16. The player
lines now take the ratings file's named starter (the man the margin already prices) when he is not the season's attempts leader; a
dated change for the week still wins.
