# RESULT W177.5: one in-game NBA price, and the recorder ready to install (challenger, Kelly 0, nothing installed)

**Verdict.** The floor did not make our price better on 2025-26. The price in the rows (`p_yes`) is the score-and-clock price
(`rest_of_game.draw_rest`); the floor price is logged beside it (`p_floor`); the frozen W103.3 price stays for comparison. That
closes this test only: **hypothesis closed (W177.5 floor-in-price, parked for R&D)**.

## Judge: 1,321 games of 2025-26, never fitted
Log loss, game-clustered, same seeds. Pass rule (SPEC): floor minus no-floor below zero at 2 or more checkpoints, above zero at none.
**Failed: below zero at 0, above zero at 1.**

| checkpoint | floor minus no-floor [90%] | winner base / floor | spread base / floor | total base / floor |
|---|---|---|---|---|
| end Q1 | +0.00166 [+0.00053, +0.00279] worse | .5589 / .5615 | .6231 / .6252 | .5921 / .5924 |
| half | -0.00012 [-0.00084, +0.00057] | .4740 / .4742 | .5256 / .5249 | .5072 / .5073 |
| end Q3 | +0.00001 [-0.00055, +0.00060] | .3662 / .3664 | .4053 / .4055 | .3679 / .3676 |
| 6:00 left | -0.00013 [-0.00097, +0.00069] | .2758 / .2754 | .3010 / .3010 | .2955 / .2954 |
| 2:00 left | -0.00011 [-0.00070, +0.00042] | .1759 / .1761 | .2052 / .2049 | .2115 / .2112 |

- Mean shift the floor applies, points of margin / total: Q1 .51/.53, half .27/.27, Q3 .20/.21, 6:00 .29/.29, 2:00 .16/.17.
- Calibration gap, base / floor: winner .0128/.0122, spread .0121/.0139, total .0098/.0095.
- Games where a starter had left by half time (165; reporting cut only): end Q1 +0.0017 [-0.0018, +0.0050], half -0.0008
  [-0.0035, +0.0016], Q3 -0.0006 [-0.0029, +0.0015], **6:00 -0.0024 [-0.0048, -0.0002]** (floor better), 2:00 +0.0003 [-0.0013, +0.0019].
  One interval of five, in a secondary cut: a lead for a later test, not a result.
- 48 games skipped (a team with no usual rotation yet), 0 for a missing book.

## How lineups run (2022-23 to 2024-25, 3,960 games, `lineup_table.json`)
- A five lasts a median 60 to 120 seconds to its next change, whatever the period and score.
- The difference from the usual rotation is mostly gone within 5 minutes, except late in Q4: blowout, 0.50 of it is left at 5:00.
- Usual starters on the floor (of 5) in Q4: within 8 points 3.2, 9 to 19 2.9, 20 or more 1.6.
- A fifth foul: 0.77 of usual minutes after it.
- Off the floor 600 seconds in Q4: comes back 28% of the time and plays 0.39 of usual.

## The recorder, replayed (`replay.json`)
| | finished MEM at DET, 03-13 | saved CHA at ORL, 12-23 |
|---|---|---|
| rows / minutes with rows | 3,019 / 130 | 3,287 / 22 |
| minutes with both fives known | 124 (95%) | 22 (100%) |
| rows with the floor price | 3,019 | 0 (no usual rotation yet) |
| compute per pass, max / median s | 0.21 / 0.12 | 0.61 / 0.17 |
| peak memory, MB (Mac, includes the replay harness) | 131 | 186 |

Recorder alone, measured by part on the Mac: about 87 MB for a ten-game pass (45 MB of it is the lineup read's pandas import).
The memory line in `job_memory_fit.py` is 131 MB, the higher figure. Fetch deadlines are 9 s + 12 s periods plus about 1 s of compute.
Pass rate of both fives on the 176.1 live rows was 10,571 of 11,835.

## A defect found and worked around (GG-2176)
The shared lineup reader returned no games from Muse's current file (full team names). The recorder translates them itself; on
`lineups-2026-12-23.jsonl` that gives 15 rows with five starters a side. The shared reader is not changed: the board engine reads it too.

## What the window does, in order
1. Merge the PR.
2. Memory: run box task `mem_sample_read` (outside 16Z to 04Z). Install only if every hour clears the 280 MB gate with this job's
   131 MB counted (`job_memory_fit.py`). The box was not green on 12-23 (low of 185 MB).
3. Ask Earl to approve **one** task by name:
   - `nba_inplay_lineups_install`: recommended. Turns on the two Muse switches for this process only, so there is an opening five and
     listed outs.
   - `nba_inplay_install`: feed only; no opening five, no listed outs.
4. Run `nba_inplay_readback` after the first NBA night. Then flip the registry row from `paused` to `live` and regenerate RUNTIME_MAP.
5. To remove it: `nba_inplay_uninstall`.
6. Cells, optional and separate: apply **both** `w176_1_kalshi_live/patches/nba_t4_subband_cells.patch` and
   `w177_5_nba_inplay/nba_t4_subband_seats.patch`. The first alone fails `test_seat_interface`; both together passed 1,287 tests.
   Then re-run `scripts/claude_md_now.py --write` (the cell count changes).

## Not verified
- Memory and pass time on the box, and on a real ten-game slate.
- The finished-game replay's lineup row is built from that game's box score; it stands in for Muse's pre-game row and is not one.
- The saved night's rotations were fetched after the game and cut to the clock. What the feed showed at each minute is not on file.
- How late Kalshi's feed runs behind the floor. No in-play arm is claimed (ADR-0068).
- `p_floor` stays empty for a team until the recorder has watched 3 of its games finish, about the first week.
- A moved player keeps last season's rating; a rookie gets the league value. Both are counted on every row.
- Ejections are not judged.

## Method and failure modes checked
M2 (score-and-clock possession draw, rotation as a decaying difference), M10 (2025-26 held out), M1 (log loss and calibration by
checkpoint), M9 / M12 (unknown is zero and counted). Checked: lineup effect over the whole time left (decays by `rho`); a fouled-out or
departed player in the baseline (removed); double counting the pre-game margin (only the difference is added); a stale lineup shown as
tonight's (`five_stale`); no lineup leaves the W176.2 output byte-identical (test).

surface_delta: +1 cron line, built and not installed (registry `paused`); +4 box-task keys; 0 running.

pattern_sweep: `lineup_rows` / `games_from_player_rows` callers listed in GG-2176 (`board_draws/box_sources.py`, the recorder).

LIBRARY: M2 - a lineup effect in-game is a difference from the rotation the pre-game price assumed, and it decays within about 5 minutes;
on 2025-26 it did not improve log loss, so do not put it in a price without a new test.
