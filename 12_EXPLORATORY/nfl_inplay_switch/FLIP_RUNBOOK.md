# W159.5 — NFL in-play switch-on: the flip, the order, the readback

**Last reviewed:** 2026-12-16 (W159.5). **Nothing here is applied.** The patches in `patches/` are prepared, tested against today's files, and never run. For the window.
Order (DECISION_LOG 2026-12-09, "Wave 156 window decisions"): **item 1 = NFL T5** (EXP-NFLINPLAY-002), **item 2 = NFL ARITH** on API-Sports (EXP-NFLINPLAY-003). One stage per green evening
(every hour 00Z-07Z >= 280 MB), a box readback each, rolled back on the first red evening. Box edits happen outside 16Z-04Z.

## Where the env lives (the block said "deploy/*.env"; it is not there)
The in-play runner reads its switches from the **crontab command line**, not an env file: `deploy/cron.nfl_inplay` (the mirror) and the `command` field of the registry entry
`cron|*/2 17-23,0-6 * * *|scripts/run_nfl_inplay_shadow.py` in `RUNTIME_REGISTRY.toml` (must match it up to `nice -n 10`). `deploy/demo_fill.env` and the other `deploy/*.env` files hold no in-play key
(grep: no `PM_NFL_INPLAY` in them). So **the flip is one token on one cron line** plus its registry mirror; `patches/` holds exactly that.

## The chain (each patch is one stage; apply in order, one per evening)
| Stage | Patch | The cron-line change (one token) | What it does | Rows? |
|---|---|---|---|---|
| 1 | `flip_1_capture.patch` | `+ PM_NFL_INPLAY_SOURCE=apisports` | API-Sports scoreboard replaces ESPN; **captures only**, no price (timer undeclared). The installer fix and the named task it needs landed in W172.7 (below). | none; `apisports_capture.jsonl` + pass log |
| 2 | `flip_2_timer_remaining.patch` **or** `flip_2_timer_elapsed.patch` | `+ PM_NFL_INPLAY_TIMER=<unit>` | prices Q4 (T5); promotes the 4 T5 cells to SHADOW in the registry; moves the SHADOW pin 76 -> 80 | T5, 4 cells |
| 3 | `flip_3_arith_<unit>.patch` (same unit as stage 2) | `+ PM_NFL_INPLAY_ARITH_SOURCE=apisports` | ARITH Q1-Q4 on the same `live=all` call, one call per 6 min | T4NFL-ARITH, 4 cells |
`<unit>` is read from the captures, not guessed: **stage 1 first**, then read the raw timers of one game (Q4 polls are 6 min apart: two readings in one quarter show the direction: counting down = `remaining`,
up = `elapsed`) and pick the patch. EXP-NFLINPLAY-002 / -003: a unit contradicted by captures voids the rows. The "declare up front" shortcut W148.5 mentioned is a deviation; shadow only, no money; not recommended.
FLOW (4 cells) is **not** switched by any of this: no permitted source has down / distance / possession (GG-2037, W156.3). B1H stays 0 of 4 for FLOW.

## The installer would have duplicated the line (found here; fixed by W172.7, GG-2080)
`scripts/nfl_inplay_install.py install` matches whole lines. After the cron line changes, "install" saw the new line as missing and **appended it beside the old one**: two runners, one lock; the old line (ESPN, blind)
can win the flock. W172.7 made `install` REPLACE the block when its content differs from `deploy/cron.nfl_inplay` (still gated on a GREEN SURFACE BUDGET, still backs the crontab up first, still touches no
other line, idempotent: "ALREADY INSTALLED" on re-run). `tests/test_w159_5_flip_patches.py` proves all of that on a fake crontab, plus a RED budget still refusing it.
The box task is a **new name, same command**: `nfl_inplay_switch_install`. `nfl_inplay_install` was approved by name on 11-25 for the ESPN line; a different effect gets a different name to approve.
**Whether the 12-08 22:14 PT delegation covers `nfl_inplay_switch_install` or it needs Earl's yes by that name is the window's call** (CLAUDE.md: `*_install` tasks run only on the operator's approval of that exact task by name).

## Per stage, the window does
1. Evening green (>= 280 MB every hour 00Z-07Z; `mem_sample_read`). If not green, stop; apply nothing.
2. In its own worktree: `git apply 12_EXPLORATORY/nfl_inplay_switch/patches/<stage patch>`; then `git grep -n '^<<<<<<<\|^>>>>>>>' -- .` prints nothing.
3. Guard tests (W97), all must pass, locally, before the PR: `tests/test_market_type_registry.py tests/test_nfl_inplay_shadow.py tests/test_nfl_shadow_safety.py tests/test_pregame_shadow_framework.py
   tests/test_silent_arm_windows.py tests/test_w142_6_nfl_apisports.py tests/test_w146_3_b1_honest.py tests/test_w148_5_nfl_t5_dryrun.py tests/test_w149_4_nfl_arith_apisports.py
   tests/test_w156_3_t5_timer_exclusion.py tests/test_execution_bands.py tests/test_runtime_registry.py tests/test_box_tasks.py tests/test_w159_5_nfl_inplay_rows_read.py tests/test_w159_5_flip_patches.py`
   and `python3 scripts/runtime_registry.py check` (the registry `command` must still mirror the cron line). `tests/test_pregame_shadow_framework.py::test_registry_shadow_total_*` is the pin stage 2 moves
   (the patch edits it). Stage 2 only: then `python3 scripts/claude_md_now.py --write` (SHADOW +4).
4. Merge the PR; the box deploys main. File **`nfl_inplay_switch_install`** (one request per push). It prints `REPLACED` (or `INSTALLED` on a crontab with no block) and the new line.
5. Readback, same evening: **`nfl_inplay_readback`** (existing: prints the installed block; confirm the new token is there and there is exactly ONE line running `run_nfl_inplay_shadow.py`).
   Or `nfl_inplay_rows_read` (below), whose first section prints the PM_NFL_INPLAY* values and warns on a duplicate line.
6. DECISION_LOG row naming the task, the stage and the readback result.
**Rollback:** `git revert` the stage's PR and file `nfl_inplay_switch_install` again (it REPLACES back); or `nfl_inplay_uninstall` removes the whole in-play block (stops all in-play polling).

## The readback that proves rows within one game day: `nfl_inplay_rows_read`
Allowlisted, read-only, streams (peak well under 60 MB), counts and schema only, no score (`scripts/nfl_inplay_rows_read.py`; test `tests/test_w159_5_nfl_inplay_rows_read.py`). Run it the morning after the first game of a stage.
For the last 3 game days on disk (game day = UTC date of ts - 12 h, so a Sunday slate ending after 00:00Z is one day) it prints:
the installed PM_NFL_INPLAY* values; rows per cell (4 markets x ARITH / FLOW / T5) split `apisports` vs other (the ESPN-era rows share the ARITH files; EXP-003 forbids pooling), ARITH by quarter, distinct games;
the capture lines, games, statuses and **the distinct raw timer values (the unit is read from these)**; passes by recency and skip reasons (`clock_unverified`, `halftime_abstain`...);
the football API's call counter against 80 / 90 / 100. Last: `T4NFL-ARITH n/4 cells with an apisports row`, same for FLOW (expect 0/4) and T5.
**What each stage should show:** stage 1: capture lines > 0 for a live game, recency `CLOCK_UNVERIFIED` on Q4 polls, 0 rows (that is correct, not a failure; the health check WARNs BLIND). Stage 2: T5 4/4 within one game day if a
Q4 had open two-sided books. Stage 3: ARITH 4/4 within one game day (Q1-Q4 rows, Q4 tagged). Calls <= 60 per UTC day.

## Calendar (kickoffs as the nflverse schedule lists them on 12-16; the season ends 01-10)
| Game day | Kickoffs (UTC) | Calls with ARITH ON |
|---|---|---|
| Thu 12-17 (TNF) | 12-18 01:15Z | 43 |
| Sat 12-19 + Sun 12-20 | 12-19 22:00Z; Sun 18:00Z x8, 21:05Z, 21:25Z x2; MNF 12-21 01:20Z | 20 + 56; 60 + 56 |
| Christmas week, by `nfl_t5_dryrun.py budget` gameday | gameday 12-25: 12-25 01:15Z, 18:00Z, 21:30Z; gameday 12-26: 12-26 21:30Z, 12-27 01:00Z; gameday 12-27: 18:00Z x6, 21:05Z, 21:25Z, 12-28 01:20Z | 60 + 56; 25 + 53; 60 + 56 |
| Sun 01-03, Sun 01-10 | 01-03 18:00Z .. 21:25Z; 01-10 16 games at 18:00Z (as scheduled today; may be flexed) | 60 + 56; 43 |
**A proposed fastest legal order** (the window may rule otherwise): stage 1 after 04Z 12-16 or 12-17 (once an evening is green) so TNF 12-18 01:15Z gives the unit; read it 12-18 morning;
stage 2 the next green evening (T5 rows from Sat 12-19 22:00Z / Sun 12-20); stage 3 the one after (ARITH from Sun 12-20 at the latest). Each evening of delay costs a slate: the season has 5 Sundays left.

## Not verified (carried from the dry run; see DRYRUN_W159_5.md)
The timer unit; API-Sports' lag and live body; the box's RSS and memory in the 17-21Z window with ARITH polling from kickoff (the Mac replay is 64 MB peak); that `API_SPORTS_KEY` is still in the box `.env` and valid;
the box's disk room for ~54 MB per Sunday at the upper bound; the patch chain applied to a main that has moved since 12-16 (the test fails loudly if it no longer applies: regenerate it, do not hand-edit).

## W176.1 (2026-12-23): the Kalshi source, an alternative to the API-Sports chain
`patches/flip_k_kalshi.patch`: `+ PM_NFL_INPLAY_SOURCE=kalshi` on the cron line and its registry mirror, the four NFL T5 cells to SHADOW
(EXP-NFLINPLAY-004), pin +4. No timer declaration, no API-Sports calls. Apply **instead of** stages 1-3 (same steps 1-6 above; also run
`tests/test_w176_1_nfl_kalshi_pass.py tests/test_w176_1_kalshi_live.py`, and `python3 scripts/claude_md_now.py --write`). Register the EXP-NFLINPLAY-004
draft first. Rows: ARITH and FLOW Q1-Q4, T5 in Q4, in the same files, `source = kalshi`. `nfl_inplay_rows_read` splits rows as `apisports` vs other, so
read Kalshi rows from the "other" column. **Install before 17:00Z on a game day**: the pre-game line is read only before kickoff. Rollback is unchanged.
