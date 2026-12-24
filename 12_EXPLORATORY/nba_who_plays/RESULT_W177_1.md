# W177.1: the engine knows who is playing tonight (2026-12-24)

**Built, switch OFF.** `PM_NBA_WHO_PLAYS` feeds this season's rotation and tonight's report into the whole board from one set of draws.
Nothing changes on the box until the switch is set. Challenger only: no order, sizing or kelly.

## Does the study's gain come back (2025-26, 1,130 games, coefficients fitted before the season)

Brier, lower is better. Intervals are 95%, clustered by game date (`reproduce.json`). Pass rule: `SPEC.md`, written before the run.

| Line | Study, against the plain engine | This port, against the plain engine | Share recovered | Port on today's engine (v4), against v4 alone |
|---|---|---|---|---|
| Spread | -0.00943 | -0.00781 [-0.01127, -0.00414] | 83% | -0.00668 [-0.01007, -0.00321] |
| Team total | -0.00339 | -0.00297 [-0.00420, -0.00175] | 88% | -0.00253 [-0.00376, -0.00130] |
| Total | flat | flat (0.24114 against 0.24100) | | 0.23837 against 0.23824 |
| Winner | | 0.20650 against 0.20490 (worse) | | -0.0027 (v4 0.20693, v4 + port 0.20422) |

**The pass rule passed** on spread and team total, and the number against today's v4 is better on both. The switch is recommended.

## What went into it
- Minutes covered: players with a rating hold 90.4% of rotation minutes on average (10th percentile 72.4%). 6 of 1,130 games had no
  factors and kept the engine's price.
- Double counting (the check `engine_v4.py` said was never run): the missing-minutes margin coefficient does not move when the matchup
  shifts are fitted with it (-20.84 alone, -21.02 together). The lineup rating coefficient drops from 3.79 to 2.73, so it partly overlaps.
- **Part of the study's gain was look-ahead.** Its lineup rating counted a rotation player who did not play as zero, which is only known
  after the game. That is about 0.0009 of the 0.0094 spread gain (GG-2180). The live path rates everyone listed.

## Five games (`FIVE_GAMES.md`)
- Against Kalshi's winner price the news moved us closer in two games (Flagg, Randle), farther in two (Leonard, Ingram: .758 to .657
  against .845) and not at all in one (Mathurin). Five games measure nothing about accuracy.
- **Totals barely move** (0.3 to 1.1 points). The absence coefficients are almost all on the margin.
- **Minutes only:** a star and a role player with equal minutes move the margin the same.
- Some games shift with nobody ruled out, because the lineup rating level is new information by itself.
- With several players out the teammate gains are large (Edwards 22.8 to 32.9 points). **Not scored against results.**

## Found while building
- The props roster kept traded players on their old team (Harden still on the Clippers in March) and players gone for months (Davis on
  Dallas). The new path drops both. The live props path still has it with the switch off (GG-2181).

## Late pass (`scripts/run_nba_late_reprice.py`)
Re-simulates only the game whose report changed, same seed; a test shows the price equals a full rebuild.
Memory on the Mac, one step at a time: pricing **46 MB** (12 games, 4,000 draws, no pandas), quote archive about 47 MB, challenger rows about
84 MB, parent about 15 MB. **With the challenger step the total is about 99 MB, over the block's 90 MB bar.** The box task caps it at 150 MB.

## Switch order for the window
1. Merge. Nothing changes: the switch is off.
2. Read the box: the props box file is under 14 days old and injury reports are cached for today. Neither was checked from here.
3. Set `PM_NBA_WHO_PLAYS=on` in the box's `.env`, so the 07:05Z and 14:30Z board runs build with it. Read one row for `who_out`.
4. Run `board_nba_late_reprice_run` once by hand and read its status line and memory.
5. Only then, and only with the operator's approval by name, install `deploy/cron.nba_late_reprice`.

## Not verified
Nothing on the box. Linux memory. The producer's memory with the switch on. The late pass against a real changing report. Teammate point
gains against results. EXP-044c and `live_v3.py` are untouched, so the live v3 rows still use last season's rosters (GG-2172).
