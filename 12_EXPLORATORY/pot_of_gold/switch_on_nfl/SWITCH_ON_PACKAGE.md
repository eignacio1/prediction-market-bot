# W159.4 switch-on package: NFL same-game combo, NFL multigame, NBA multigame (all OFF; nothing here is applied)

**Last reviewed:** 2026-12-15. For the window. Measures: BREADTH **B4** (+3 parlay families logging once all three are on) and **B1** (`multigame_combo` T3 becomes SHADOW on its first row). **Switch nothing on from a block** (Wave 159 rule 5): this file prepares the flips, the window makes them.
The pooled PREREG the three share: `../PREREG_DRAFT_POT_OF_GOLD_NFL_POOLED.md` (modal outcome first, section 0). **Read its section 0 and 4 before flipping anything for the test's sake: the NFL strata are expected to add ~0 (same-game) and ~3-7 (multigame) scored slate-days by 01-10;
the pooled verdict lives in the NBA stratum.** The NFL flips are worth doing for coverage and for next season, and they are cheap; they decide nothing this year.

## 1. Order (the window's; one per green evening: >= 280 MB every hour 00Z-07Z; a box readback each; roll back on the first red; one DECISION_LOG row per named install)
Recommended: **S1 -> S2 -> S3.** The Wave 156 window order has `nfl_combo_shadow_install` first and `PM_MULTIGAME_COMBO` later; S2 (the NFL multigame cron) had no install task until this package, so it slots right after S1 because the NFL regular season ends **Sun 2027-01-10**
(about 3.5 weeks of NFL game days left; every evening skipped is a game day lost for coverage), while S3 runs nightly to mid-April. If the window would rather start S3 first (it carries the n), nothing below depends on the order.
The NHL in-play and other items between them in the window's list are outside this block.

| # | stratum | what flips | who/what | approval needed first |
|---|---|---|---|---|
| S1 | NFL same-game combo | install the cron line `23 */2 * * 0,1,4,6` (`PM_NFL_COMBO_SHADOW=on` sits on the line) | box task `nfl_combo_shadow_install` (exists, tested, never run); then patch 01 (registry paused -> live) | the pooled PREREG, by name |
| S2 | NFL multigame combo | install the cron line `41 0,17,20 * * 0,1,2,5,6` (`PM_NFL_MULTIGAME_COMBO=on` on the line) | box task `nfl_multigame_combo_shadow_install` **(new: patch 02 adds it; PR #786 must be merged first)**; then the registry flip, also in patch 02 | same |
| S3 | NBA multigame combo | `PM_MULTIGAME_COMBO=on` in `deploy/demo_fill.env` (the live `:41` cron reads it through `load_logging_switches`; no new component) | patch 03, then the box deploy of that file | same, and it is the condition the Wave 156 window set for this flip |

**Two things about S2 the window should know before it installs:** (a) the install task and installer do not exist on main (#786 built the writer with "no install task"); patch 02 is the installer, copied from the same-game one, with its own test. (b) #786 must be on main first (159.1 lands it); `git apply --check` below says so.

## 2. The prepared diffs (never applied by this block)
`patches/01..03` are three sequential commits (`git format-patch`) made on **origin/main (12-15) + PR #786 merged**; each regenerates `RUNTIME_MAP.md` (`runtime_registry.py render`, else `test_runtime_map_is_current` goes red). Apply in this order, each only after its box step reads back green:
```
git apply --check 12_EXPLORATORY/pot_of_gold/switch_on_nfl/patches/01_nfl_same_game_registry_live.patch      # then: git apply, run the guard tests, commit, push
```
| patch | files | the exact lines |
|---|---|---|
| 01 (after S1's `nfl_combo_shadow_install` + readback green) | `02_ARCHITECTURE_DESIGN/RUNTIME_REGISTRY.toml`, `RUNTIME_MAP.md`, `tests/test_w133_4_nfl_combo_install.py` | entry `cron\|23 */2 * * 0,1,4,6\|scripts/nfl_combo_shadow.py`: `status = "paused"` -> `"live"`. **The W97 guard that would have gone red:** that test asserted `status == "paused"`; it now accepts `("paused", "live")`. |
| 02 (S2) | new `scripts/nfl_multigame_combo_shadow_install.py`, new `tests/test_w159_4_nfl_multigame_install.py`, `scripts/box_tasks.py` (+3 task lines), `tests/test_box_tasks.py` (the writers set), `RUNTIME_REGISTRY.toml` + `RUNTIME_MAP.md` | tasks `nfl_multigame_combo_shadow_install / _readback / _uninstall`; entry `cron\|41 0,17,20 * * 0,1,2,5,6\|scripts/nfl_multigame_combo_shadow.py` `paused` -> `live`. **Guard:** `test_only_capture_install_can_change_the_box` lists every box-changing task by name; the two new ones are added there. **Run order:** apply 02 -> run `nfl_multigame_combo_shadow_install` (the installer accepts the entry while it is `paused` **or** `live`) -> readback -> keep. If the registry is flipped before the install, the surface budget counts a component that is not there. |
| 03 (S3) | `deploy/demo_fill.env`, `tests/test_w142_2_nba_pam_inputs.py`, `tests/test_demo_fill_policy.py`, `tests/test_w144_4_multigame_combo.py` | `#PM_MULTIGAME_COMBO=on` -> `PM_MULTIGAME_COMBO=on`. The file is also `export`-ed whole by the other routing crons (`export $(grep -sv '^#' deploy/demo_fill.env \| xargs)`); the key is read only by `nba_combo_shadow.py`, so the extra export is inert there. |

**Guard tests (W97: every test that names the file or key I would change; all run with the three patches applied on origin/main + #786).** **Result on the first full run: 3 failures out of 1,190, all caused by patch 03 (the env line), all fixed inside patch 03 and re-run green (107 passed in the three files):** `test_w142_2_nba_pam_inputs::test_shipped_demo_fill_env_parses_...` (expected the loader to return only `PM_NBA_BOX_SOURCE`; now also `PM_MULTIGAME_COMBO`), `test_demo_fill_policy::test_repo_mirrored_config_carries_registered_parameters` (now pops that key, as it does for the other non-ADR-0072 switches), and `test_w144_4_multigame_combo::test_main_off_uses_the_old_fetch_call...` (it read the shipped env file by accident; it now points `DEFAULT_PATH` at a missing file, so it tests the OFF path, not the file). Patches 01 and 02 produced no failure. **Not re-run as one full set after the fix** (the fixed files only).
`tests/test_box_tasks.py`, `test_runtime_registry.py`, `test_w133_4_nfl_combo_install.py`, `test_w159_4_nfl_multigame_install.py`, `test_nfl_combo_shadow.py`, `test_w142_1_nfl_combo_bands.py`, `test_w156_4_nfl_multigame.py`, `test_nba_combo_shadow.py`,
`test_w144_4_multigame_combo.py` (its golden test pins the OFF byte-for-byte path), `test_w143_2_nba_combo_bands.py`, `test_w142_2_nba_pam_inputs.py` (pins `LOGGING_KEYS`, which includes `PM_MULTIGAME_COMBO`), and every other test that mentions `demo_fill.env`, `RUNTIME_REGISTRY`, `box_tasks` or a combo writer (86 files collected; two could not be collected locally).
`PM_MULTIGAME_COMBO` is **not** in `logging_switches.py`'s edit set: it is already a `WAVE144_KEYS` member, so patch 03 changes data, not code.

## 3. Memory cost per runner, on fixtures (`scripts/measure_nfl_pot_of_gold_memory.py`; local macOS, Python 3.9; the box is Linux: the shape transfers, the absolute numbers do not)
Fixture: 13 NFL games on one Sunday, `--now` 40 min before the early kickoffs, synthetic Kalshi pages of 250 through the writers' own paging, `keep`, pricing and ledger append; seed 7; `--no-players`; results in `memory_fixture.json`.
List sizes: **100,000** (what the 12-09 count saw) and **400,000** (the writers' page cap, 1,600 pages x 250). RSS includes ~79 MB of pandas / numpy / engine imports alone.

| runner | list | RSS peak | Python peak (tracemalloc) | rows written | ledger bytes | seconds |
|---|---|---|---|---|---|---|
| S1 `nfl_combo_shadow.py` | 100k | **100.6 MB** | 7.7 MB | 197 | 374,228 | 213 |
| S1 | 400k | **109.6 MB** | 11.9 MB | 803 | 1,542,669 (**one run; S1 has no cap**) | 315 |
| S2 `nfl_multigame_combo_shadow.py` | 100k | **100.9 MB** | 7.6 MB | 168 | 249,500 (**the 250,000 B run cap bound**) | 188 |
| S2 | 400k | **98.6 MB** | 10.5 MB | 173 | 249,404 (cap bound) | 388 |
| S3 `nba_combo_shadow.py` multigame retention only | 100k | 71.6 MB (this child alone) | 14.9 MB; **13.8 MB held after paging** (3,222 compact combos) | n/a | n/a | 40 |
| S3 | 400k | 148.8 MB (this child alone) | 55.4 MB; **54.2 MB held** (12,885 compact combos) | n/a | n/a | 122 |

**What this says**
- **Paging is not the cost** (both NFL writers filter while paging; Python peak 8-12 MB). **Pricing the player layer is:** S1 as it will run on the box loads the player layer, and W142.1 measured that writer at **~363 MB RSS** (committed number, `--no-players` here is ~100 MB). Against the box's 12-09 low of 252 MB and the 280 MB bar, **S1 is the memory risk of the three**; the window should read the evening's headroom with that number in mind, not the 100 MB above. `--no-players` is a flag the cron line does not carry (not built, not recommended: ~95% of NFL combos carry a player leg, so it would price almost nothing).
- **S2** shares S1's code path and board cache, so the player layer applies to it too (the PR #786 draft expected the same-game writer's ~363 MB footprint). Its run cap (250 KB) bounds the ledger, not memory.
- **S3 adds retention to a run that is already live every hour:** at the 12-04 list size (100k seen) ~14 MB; if the list grows to the page cap, ~54 MB held for the whole run. This is **on top of** the NBA run's forecaster and draws, which this laptop cannot measure (no NBA box store): **the total S3 peak is unmeasured.** The NBA run line carries no RSS (GG-2081), so the box number can only come from `mem_sample.log`.
- The fixture's multigame share and in-window share are assumptions; S2's run cap bound on both list sizes, so the row count it shows (168-173) is the cap, not the population.


## 4. Readback per runner (one task, three runners: `nfl_pot_of_gold_readback`, read-only, counts and memory only)
Added in this PR to `scripts/box_tasks.py` (`systemd-run ... MemoryMax=120M`, streams; no `engine_p`, edge, arm or price is read: Wave 159 rule 3). Run after one NFL game day with `nfl_combo_shadow_readback` / `nfl_multigame_combo_shadow_readback` (crontab block, ledger mtimes, log tail) beside it. **TO RUN lines are in the handoff; I did not file them.**

| runner | task(s) | **row count it must show after one NFL game day** | pass = |
|---|---|---|---|
| S1 NFL same-game | `nfl_combo_shadow_readback` + `nfl_pot_of_gold_readback` | **about 1,000 - 2,500 ledger rows on a Sunday** (derived: ~5% of the ~3,000 same-game combos of the slate plus the quoted ones, re-logged on each of 12 two-hourly runs while a game is inside 0-48 h; **not a pass criterion, an order of magnitude**; ~1.6 KB a row on the fixture, so ~2-4 MB a game day) | `runs` >= 10 of 12; `ledger_rows` = `run_lines_claim_rows` **[AGREE]**; `truncated_runs` 0; `tracebacks` 0; `rss_peak_max_mb` under the memory section's number plus the player layer's ~363 MB (W142.1) and the box's 280 MB floor |
| S2 NFL multigame | `nfl_multigame_combo_shadow_readback` + `nfl_pot_of_gold_readback` | **about 60 - 110 rows on a Sunday** (5% hash share of ~1,606 combos whose earliest game is that date, plus ~3 quoted: the 12-13 count of 12-09; a floor of the list, so a floor of the rows), **never more than ~590 or 1,000,000 bytes** | `runs` = 3 on a Sunday (00Z, 17Z, 20Z; 17Z and 20Z are the ones with a game 15-60 min out); [AGREE]; `ledger_bytes` <= 1,000,000; `capped` is the cap binding, report it; `truncated_runs` 0 |
| S3 NBA multigame | `nba_combo_shadow_readback` + `nfl_pot_of_gold_readback` | **nightly: between 1 and ~590 rows** (the day cap; quoted combos first; the 12-04 estimate is ~3,200 candidates/day against a 590-row cap, so `capped` > 0 is expected on a full slate) and `eligible` > 0 on most nights | `runs` > 0 with a `multigame` dict in the run line (absent = the flag did not reach the process); [AGREE]; `ledger_bytes` <= 1,000,000 a UTC day; `undrawn` is the share of combos with a game not drawn this run |

**What the readback cannot tell, said plainly:** the NBA run line carries **no `rss_peak_mb`** (the same-game and NFL multigame writers print one), so S3's memory is read only from `logs/mem_sample.log` (W134.6) and the window's green rule, not per run. Registered as a gap (GG-2081).
The readback counts `eligible` = priced AND quoted AND flags empty, an upper bound on scoreable rows (the NBA `mc_se <= 0.01` gate is a value and is not read). That column is what the pooled PREREG's look trigger counts.

## 5. Costs the window should weigh (surface, disk, cadence)
- **Surface (Rule 14):** S1 +1 cron, S2 +1 cron, S3 +0. The box is not green yet on memory at the last reading in the rules (12-09 04Z low 252 MB < 280 MB); the window reads the latest evening itself.
- **Disk, S1:** the same-game ledger has **no per-day cap** (the multigame ledgers have 1 MB/day). Estimated 2-4 MB per game day, ~40 MB to 01-10 (derived from the fixture row size and the 12-09 combo counts; unmeasured on the box). Read `state_sizes_read` before flipping S1.
- **Cadence, S1:** the 2-hourly :23 cron hits a game's T3 band (15-60 min) only when a run lands in it (PREREG_BANDS caveat); the run line's `bands` counts show the shortfall as a number. Not changed here.
- **Cadence, S2:** :41 of 00Z, 17Z, 20Z on Sun, Mon, Tue, Fri, Sat UTC covers the 01:15Z, 18:00Z and 21:05/21:25Z kickoffs only; a Saturday 21:30Z or a Thursday-night 00:20Z start is outside. Counted in `outside_window`.

## 6. Not verified (said plainly)
- Nothing ran on the box and no Kalshi request was made. Every memory number is a fixture on a laptop; the player layer (`--no-players`) and the NBA game draws are **not** in them.
- The fixture's list shape (class mix, leg counts, quote shares, filler text) is an assumption copied from the 12-09 and 12-04 counts; the real list is not held here.
- The expected scored slate-days (PREREG section 4) multiply two marginal shares assuming independence; both marginals are from one day's count.
- Patches were generated and tested on a scratch tree = origin/main (12-15) + PR #786 merged; if #786 changes before it lands, `git apply --check` is the first line to run.
- Two tests that read the registry TOML (`test_silent_arms_coverage.py`, `test_w143_5_disk_rate.py`) import `tomllib` and could not be collected on this laptop's Python 3.9; they were not run anywhere by me; CI is where they should run (not verified).
