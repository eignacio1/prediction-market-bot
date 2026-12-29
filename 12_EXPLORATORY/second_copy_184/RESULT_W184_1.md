# W184.1 RESULT: a second copy of the records, and alarms with their own eyes

PLUMBING (S-27, GG-2197, GG-2194). No bet changes, no install, nothing deleted, $0. Spec: `SPEC.md`.

## Where S-27 stands
**Built and drilled on made-up data. No real record has a second copy yet.** S-27 stays open until the window pulls the
real records and restores one off the server.

## The bar
| Bar | Result | Where measured |
|---|---|---|
| Made-up ledger restored matches in rows and checksum | PASS: 12,275,000 rows, sha256 equal, byte-identical | this Mac |
| Copier under 100 MB on a 1 GB made-up folder (961 MB) | PASS: 17-18 MB peak, 31 s; restore 9 s | this Mac, not the box |
| December's broken NBA schedule replayed, alarm fires | PASS: with the second file `nba_shadow` reads silent; without it, idle (the old miss) | test |

## What cannot be made again
**At most about 9.1 GB** (estimate from `disk_read`, 12-26): `exp_output` 7.0 less 1.33 that can be fetched again, `logs`
3.2 less 0.42 of job text, `data` 0.6. `settled/` and `sealed/` folders come off too; their size was not read.
`ledger_copy_dry` gives the real figure. Compressed size on real data is not measured.

## Where the copy should live
**Earl's Mac, weekly pull, into `~/PMBackup`.** No new key on the server and no archive on its disk. Two weaknesses:
one Mac is one more copy, not two; and **this Mac showed 12 GiB free (99% full) on 12-28**, so the copy fits only if it
compresses well, and it grows with the server (10.7 MB a day for the whole disk).
First pull: run outside 16Z-04Z. Before it, the window decides whether H-EXEC-4's demo fill records are withheld from the
order logs (they are copied whole today).

## Alarm table
Shared source = the alarm learns what should happen from the same input as the job it watches.

| Alarm | Reads to know what should happen | The job reads | Verdict |
|---|---|---|---|
| Silent arms: NBA game, props, engine | runner's schedule **plus** `nba_schedule_2026_27.json` | ESPN / vendored schedule | **Was shared (GG-2194). Fixed.** The NBA pre-game runner also fills from the second file since 12-26; the alarm parses it separately |
| Silent arms: NFL | runner's loader **plus** `data/schedules/nfl_2026.json` | nflverse games | **Was shared. Fixed, partly:** the second file is an Oct-7 snapshot of the same upstream |
| Silent arms: NHL | runner's loader **plus** `nhl_schedule_2026_27.json` (new) | NHL schedule API | **Was shared. Fixed, partly:** same upstream, fetched separately; regular season only |
| Silent arms: MLB (`mlb_shadow`, `t1_mlb`, `t4_mlb`), NBA preseason | runner's loader | same | **BLIND**, named in `silent_arms.BLIND`; MLB is idle until 2027 |
| Silent arms: all, playoffs | second files hold the regular season | | **BLIND** |
| Silent arms: job switched off or folder missing | switches, crontab, install folder | same | **Still shared:** a missing folder reads idle |
| `distance_to_optimum.py` B1H row check; `forward_look_ledger.py` | call the runners' loaders directly | same | **Shared, not fixed** (files not in this block) |
| SURFACE BUDGET staleness | each job's own log time (registry `alarm =` lines) | | **Asks the patient:** a job that logs and writes no rows reads fresh |
| `demo_fill_stall.py` (health check 11) | `PREGAME_SHADOW` rows against order logs | arm order scripts | Separate files. **Blind:** props orders are shown, never alarmed alone; NHL rows live elsewhere and are not a witness |
| `muse_freshness.py` news check | committed NBA / NFL schedules | NBA runner fills from the NBA file | NBA file partly shared |
| `assert_ledger_invariants.py` | the books' own rows | | Integrity, not presence. Now also NBA, NFL, NHL shadow rows; alarm only |
| Ledger copy age (new) | the Mac's manifest of verified files | | Independent: judged on the last pull where every file arrived |

Header or registry line read only, **not traced for shared sources:** `healthcheck.sh` items 1-10, 13-15, `disk_guard.py`,
`disk_retention`, `muse_check.py`, `doctrine_freshness.py`, `check_epoch_activation.py`, `check_feature_column_health.py`,
`check_future_timestamps.sh`, `check_memory_bank_snapshots.sh`, `finals_lag`, data prerequisites.
Scheduled GitHub job failures are GG-2196.

`tests/test_alarms_do_not_share_a_source.py` covers **silent-arm entries only**: a new one must see starts from a second
source or be listed in `BLIND`. It does not police the other scripts above.

## Built
- `scripts/ledger_copy.py`: list, check, send, pull, restore, status. Streams; never deletes; refuses secrets and symlinks
  (tested); a rewritten source keeps the old copy as `*.kept`.
- `silent_arms.py`: second sources and `BLIND`.
- `data/reference/nhl_schedule_2026_27.json`: 1,344 regular-season games. A snapshot: it does not follow reschedules.
- `assert_ledger_invariants.py`: `--shadow-only`; the window's scan also prints the copy's age (ALARM until the first pull).

## TO RUN (window, after merge)
1. `ledger_copy_dry`: bytes by class on the box.
2. `ledger_copy_one`: the biggest order log through compress and decompress in box memory.
3. `shadow_ledger_check` (a third key, for step 6).
4. `silent_arms_read` (existing key): the second sources on the box.
5. From the Mac: `python3 scripts/ledger_copy.py pull --host prediction-market-vps --dest ~/PMBackup`, then `restore` one
   order log to a new folder. That closes S-27. No schedule is installed.

## Not verified
Nothing ran on the box. Box memory and time for `send` (the pull's remote side has no memory cap). A pull over SSH.
Real compression ratio. That each provider still serves every past day. That every `settled/` writer can rebuild its
rows. The shadow check on real ledgers, including price units.

`travelled:` the second-source rule reaches the NBA, NFL and NHL silent-arm entries, and the row check reaches their
shadow books. Not MLB, not the order streams, not the other alarm scripts.

LIBRARY: M12 - an alarm's own source test is "make every loader the job uses fail: does the alarm still know what was due?"
