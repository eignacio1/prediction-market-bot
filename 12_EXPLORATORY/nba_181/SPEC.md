# W181.1 SPEC: a price before the report, late-season minutes, every quote priced

**Last reviewed:** 2026-12-25. Written after reproducing the gap by month and before any new code, pull or score.
Measure: DEPTH D4 (NBA). Ruler: results pass or fail; Kalshi's last pre-game price is reported beside, never the verdict, never an input.
Reproduced (`wave181_leads/leads.py`, 896 games of 2025-26): gap to Kalshi Dec 2.58, Jan 2.76, Feb 3.98, Mar 3.59, Apr 4.91 points.

## Expert sheet
- Discipline: NBA March sides and props from one minutes table. Terms: rotation share; rest / shutdown; play-in line; eliminated; locked seed.
- Method: M2 (a late-season multiplier on starters' minutes, shrunk hard), M10 (leave one season out, fit never sees the judged season), M3 (gap by cause), M12 (live replay equals offline). Rejected: a per-player shutdown classifier (a few hundred shutdowns, too many settings).
- Evidence: change in squared margin error, 95% by date, smallest visible gain printed first (window's estimate 0.75 all games, 1.25 from February).
- Reference class: who-plays closed 40% of the NBA gap; a "bottom eight" flag was real lately and did not hold; player worth is -0.54 [-1.13, +.04].
- Likely failures: tonight's minutes or later news leaking in; standings computed with tonight's result; a factor that only restates the injury report (double count).
- Have: player box, official reports 2023-2026 (Jan-Apr 2026 partly missing, GG-2174), schedule with scores, Kalshi 896 margins and 1,464 quotes. Lack: dated transaction log, rest / shutdown announcements not on the report.

Web search 12-25 (one query set): industry commentary only (late scratches, cut starter minutes, motivation gaps; books expect March-April lineup churn); no published minutes formula.

## Declared versions (one judged each; every other one tried is listed with its number)

**1b. Price before the report**, switch `PM_NBA_NO_REPORT_PRICE`, OFF. When neither feed covers a side: official = empty, so every rotation player is
"Unreported" at the fitted rate (nobody ruled out), then the same compose, season coefficients and form / stakes / back-to-back. The row is stamped NO_REPORT_YET
and a later report re-prices it. Judge: 2022-23 to 2024-25, margin, new morning price against the old switch-off price (no lineup factors, no season pieces),
with the shipped weights (form .842, stakes .831, b2b as committed; they were fitted on these seasons, said in the result). Worse = keep the fallback (switch stays off and the result says so).

**2. Causes.** The 300 games of 2025-26 with the largest |our price - Kalshi's|. Per cause, using only facts dated before the game: share of the squared gap a
least-squares fit on that cause's columns accounts for. Causes: who sat against his season average; who returned; starters' minutes down lately; team eliminated /
locked (standings before the date); traded players. Descriptive, no pass rule.

**3. Late-season minutes**, switch `PM_NBA_LATE_SEASON`, OFF. For players averaging 24+ minutes: multiply expected minutes by actual / expected, from games of
other seasons, in cells period (February-March, April) x team win share before the date (under .35, .35-.60, over .60) x back-to-back. Shrunk toward 1 with
a prior weight of 200 player-games. Before February and for everyone else the factor is exactly 1. Team minutes are not re-scaled inside the piece beyond the
existing share normalisation. Also listed, not judged: factors learned from earlier seasons only.

**4. Judge once.** Leave one season out, 2022-23 to 2025-26. Fitted together: form, stakes, home / away back-to-back, player worth, late-season (the change
in player worth the factor makes). Against what runs today (shipped weights). All games, and games from February 1. The piece's own contribution = refit with it minus
refit without it. Holm over three looks: all, February on, the piece alone.

**5. Quotes.** The replay of `nba_180/parity.py` (50 games, tip - 4 h). Count excludes the 33 old-format tickers. Bar: 95% of 546 priced or given a written
reason; live within 2c of offline on 95%. All new behaviour is inside the v2 prop path or behind a new switch.
