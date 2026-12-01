# Active queue — the only prompt file to read

> **SW-10 · Wave 136: four Sonnet blocks, 136.1-136.4, all independent, all runnable now. 136.1 Muse's archive into a tree (connector) · 136.2 PAM into NHL · 136.3 NFL pre-game engine conditions on weather + matchup (D1, flag OFF) · 136.4 the distance table computes EXECUTION from the fill join. Written 2026-11-30 22:00 PT. Window-held tonight: box GREEN read + five installs (23:20 PT), H-EXEC-4 look (02:30 PT).**
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
> Standing operator directives: `04_EXECUTION/OPERATOR_DIRECTIVES.md` · doctrine: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.

## 🔥 GAP BURNER — standing block, always here (paste into its own terminal any time, alongside any wave)

Target: OPEN gaps **174 (2026-11-19) → 150** (operator 11-17 21:17 PT: "250+ gaps is ridiculously high and we need to get it to 150").
It owns the status lines of existing gaps; wave blocks only append new ones. The window keeps this section at the top of the file.

```
GAP BURNER - STANDING - BURN OPEN GOVERNANCE GAPS TOWARD 150 - MODEL: Sonnet

FIRST: run `git fetch origin && git show origin/main:.claude/commands/gap-agent.md` and follow it (it binds this block: the never-list,
the classes, the state files 03_DECISIONS/GG_BURNDOWN.md and GG_AGENT_STATE.md, the stop rule). Read it from origin/main; do not
assume the local copy is current. Then read the newest 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W*.md for which files the running wave
owns - never edit those files.

TARGET: OPEN gaps (`grep -cE "^\*\*Status:\*\* OPEN\b" 03_DECISIONS/GOVERNANCE_GAP_LOG.md`) down to 150 in this session.
BULK MODE (operator 2026-11-17 21:47 PT: 2 a tick is far too slow). For this session these pace rules replace gap-agent.md's; its
never-list still binds.
1) Bucket ALL OPEN gaps in one scripted pass: for every gap, extract the files, scripts, PRs, tasks and GG ids it names, and check them
   mechanically (exists, merged, an ancestor of box HEAD, duplicate). Write one table in GG_BURNDOWN.md: id, severity, age, class,
   one-line evidence. Classes: A fixed + evidence / B duplicate / D premise gone (names something that no longer exists, superseded by
   a later ADR or by the doctrine, or a one-season item the season has passed) / C small fix / L large / W owned by the running wave /
   O watch.
2) Close every A, B and D in batches of 20 per commit, each with its evidence line.
3) Then class C: up to 10 per tick.
4) L goes on the "Large (for waves)" list with a size; never start one.
If you stall above 150, report the count per class so the window can route the rest.

COEXISTENCE: a wave runs alongside. You own the status lines of EXISTING gaps; blocks append new ones. `git pull --rebase` right before
every push of the gap log; never rewrite another session's text; run scripts/lib/gg_id_uniqueness_check.py before pushing.

Run as `/loop` ticks if the terminal has it; otherwise tick back to back. Stop per the stop rule. Report each tick: OPEN before -> after,
closed by class, and the Large list.
END OF GAP BURNER
```

> **RULE: prompt text here is ONLY for blocks firing now.** Closed prompts move verbatim to
> `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md`; closed waves keep their ROWS in the Sequencing track below.

**Verified against:** `origin/main` at the SW-9 handoff (2026-11-26 ~04:30 UTC, after the Wave 130 close commit 675a2366). Box facts
come from the box bridge: `STATE_OF_THE_BOT.md` (box read 2026-11-26T03:15Z), `DISTANCE_TABLE_W129.md`, and the install results of
11-26 02:52Z / 02:53Z.

| Fact | Value |
|---|---|
| Highest GG / T / ADR / EXP | **GG-2013** · **T-1752** · **ADR-0078** · EXP ids in 05_RESEARCH_EXPERIMENTS and 12_EXPLORATORY (newest: EXP-NBAPROPS-002, EXP-COMBOORD-001, H-DEPTH-PAM-5) |
| Gap log | **185 OPEN** · 349 headers = 349 status lines · no duplicate ids (live + archive) |
| Registry | **129 cells: 71 shadow · 1 active · 2 blocked · 1 dark · 54 not built** (CLAUDE.md Right-now, generated 11-26) |
| Surface (ADR-0074) | 97 registry-live · 0 unreviewed · 9 no-alarm with reasons · budget **GREEN** (02:53Z) · **GG-2013: registry "paused" is not proof a job is not installed** (evidence_weekly and nfl_inplay are installed but still marked paused) |
| Capital | **$0 real.** `kelly_fraction = 0.0` on every live band; flat demo stakes only (ADR-0050 / 0072). Kill switch ENFORCING |
| Installed this window's last day | `nfl_inplay_install` (02:52Z) and `nba_combo_shadow_install` (02:53Z, shadow + daily demo RFQ line), both approved by the operator by name in a terminal |
| Open PRs | #149 only (stale, from Wave 34) |

---


## 🌲 RUNNING SITREP — the forest (kept by every strategic window; **SW-10 from Wave 131, 2026-11-25 →**; SW-9 ran Waves 101 → 130. Register: `04_EXECUTION/WINDOW_REGISTER.md`)

*Last update: **SW-9 handoff, 2026-11-26, Wave 130 CLOSED** (SW-10 recomputes at the Wave 131 close). The table below was stale from 11-11 to this handoff; it was not recomputed
at the Wave 111-129 closes (window error W69). SW-10 recomputes it at every wave close.*

**Wave 132 close (SW-10, 2026-11-28 17:40 PT):** EXECUTION E1 / E2 / E3 now come from the complete fill join (`20261128T235303Z_fill_join_read`, all 3,715 post-epoch orders resolved): **E1 258 / 3,715 filled (6.9%)**: NBA 239 / 2,998, NFL 16 / 63, NHL 3 / 654 · **E2 +0.085 before / +0.075 after fees per filled contract (n 706 contracts)** · **E3 fills won 54.5% (n 253) vs non-fills 47.9% (n 3,362)**. Descriptive only; no frozen test reads this. H-EXEC-4 is the look (12-01). DEPTH: H-DEPTH-PAM-5 scorer built, 2,413 PIT archetypes shipped (`c1349b9`); NBA engine v4 matchup class merged flag OFF, EXP-NBAMATCHUP-001 pre-registered (#614). PLUMBING: main CI green (GG-2015 resolved); memory fixes #612 / #616 on the box, #617 NOT (deploy gap); box at 00:17Z 72 MB free, 35 OOM kills / 24 h, still RED. Distance table still not recomputed (no distance_read since 11-26); W133.1 runs it.

**Wave 131 close (SW-10, 2026-11-28):** the distance table below was NOT recomputed. This window can't run box reads, and W131's blocks ran no distance_read after their changes. W132.1 runs distance_read, d6_read and state_of_the_bot_read after tonight's slate; SW-10 recomputes the table from those results at the W132 close. Moved in W131: DEPTH D3, H-DEPTH-PAM-5 factor table frozen (`8505aad`, sha256 b7e51d99…70cc) · PLUMBING: memory fix merged (#609), not yet verified · EXECUTION: fill join merged (#608), first read pending. Box at 23:29Z 11-28: 131 MB free, 39 OOM kills / 24 h, budget RED.

### 📏 DISTANCE TO OPTIMUM — read this first (SW-10, Wave 133 close 11-28 22:40 PT; D6, B4 and box rows updated at the Wave 134 close 11-30 17:45 PT from box reads 12-01 00:22-01:33Z)

| Pillar | Measure | Now (source, date) | Moved since 11-26 (SW-10 start) |
|---|---|---|---|
| **BREADTH** | B1 cells logging / registered | **72 / 129** (registry; distance_read 11-29 05:49Z) | — |
| | B2 families logging / registered | **20 / 26** | — |
| | B3 bands logging | **4 of 5** (no T5) · T4NFL in-play installed 11-26 | — |
| | B4 props · parlays logging | **5 · 1**: NBA combo shadow writes (88 / 156 / 263 rows on 11-28). distance_read prints 0 because the registry lags (GG-2013 pattern). NFL combo shadow built, not installed (62 of 4,024 combos priced, 1.5%) | parlays 0 → 1 |
| **DEPTH** | D1 factor classes per pre-game model | personnel, team, venue. **NBA engine v4 adds matchup, merged flag OFF** (#614); counts once on | built, not on |
| | D3 challengers pre-registered | script 6. This window: H-DEPTH-PAM-5 table frozen + scorer; EXP-NBAMATCHUP-001; H-DEPTH-PAM-6 (NFL); EXP-NFLCOMBO-001; H-EXEC-5 (placement) | +4 |
| | D5 (b) applied | NFL 18 / 26 · NBA 11 / 17 · NHL 8 / 12 (SEATS 11-26) | — |
| | PAM | NBA 469 PIT archetypes + 2,413 PAM5 records on the box · **NFL 3,058 PIT records (QB / RB / WR / TE), logging flag OFF** · MLB / NHL none | NFL 0 → 3,058 |
| | **D6 wired end to end** | **19 / 129** (d6_read 12-01 01:33Z): NBA 7 · NHL 7 · NFL 5 · MLB 0 · multi 0. Layer 7 now reads the complete fill join (#637) | **17 → 19** |
| **EXECUTION** | E1 demo orders filled / placed | **258 / 3,715 = 6.9%**: NBA 239 / 2,998 · NFL 16 / 63 · NHL 3 / 654 (fill join 11-28 23:53Z, all resolved). Cause (W133.2, sampled): almost all "market": orders sit at the touch and nobody trades there | 41 looked up → all 3,715 |
| | E2 P&L per filled contract | **+0.085 before / +0.075 after fees** (n 706 contracts). Descriptive | first full number |
| | E3 fills vs non-fills win rate | **54.5% (n 253) vs 47.9% (n 3,362)**: no adverse selection visible | first number |
| **PROOF** | P1 · P2 | **25 / 49 · 25 verdicts routed** (12 hypotheses closed, 0 arms, 0 cells; engine JSON 11-28) | — |
| | P3 next looks | **H-EXEC-4 first look Tue 12-01 10:00Z** · H-EXEC-5 earliest switch-on after LOOK_1 + operator approval · EXP-045 2027-01-12 · H-DEPTH-PAM-6 end of 2027 season | — |

**Box (W134.6, 12-01 00:22-00:45Z):** SURFACE BUDGET **GREEN** (97 live); 0 OOM kills since #633 (11-29 06:53Z); combo RFQ writing again (11-29 and 11-30: 12 quoted, 6 executed each). Slate-peak memory **not yet measured**: the 1/min sampler went live 12-01 00:44Z (first sample 105 MB, mid-slate). GREEN needs tonight's slate read. Five installs wait on it. NFL combo shadow prices 2,847 of 87,938 live combos (3.2%, was 0.2%), still not installed. Memory guardrails live (#638: alarm, install gate, ledger-read CI test, ADR-0079).

**Pillar tally, Waves 101-130:** every wave moved at least one pillar; no drift flag. DEPTH and PROOF moved most; EXECUTION moved
only in the last two waves (props and combo order paths built, combo shadow + RFQ installed). **Weakest pillar at handoff:
EXECUTION.**

**Surface:** 97 live (registry) plus the 11-26 installs · budget GREEN · silent arms: every live writer probed or exempt (130.5) ·
red signals: none at 03:15Z. GG-2013 (registry status drift) is the known blind spo## ▶ NOW — WAVE 136 · SW-10 · four Sonnet blocks, 136.1-136.4 (operator 11-30 21:51 PT: "still 4")

**Wave 135 result (verified on GitHub 2026-11-30 21:55 PT):** 135.2 PAM splits merged flag OFF + H-DEPTH-PAM-7 (#649); 135.3 placement branch merged flag OFF (#648); 135.4 NBA T3 peaks cut (pregame 94 → 28 MB, points 157 → 89 MB local), deployed, box memory unmeasured; **135.1 asset registry: PR #646 green but had merge conflicts and no handoff.** The window resolved the conflicts (append-only files, both sides kept); it merges on green.

**Pushback:** WINDOW_RULES 25 needs a connector each wave. 136.1 is it: Muse's archive reaches no tree today, and this makes the first Muse tables feed one. 136.2 and 136.3 are the depth gaps no wave was building (PAM in every engine; D1 is empty for every sport). 136.4 fixes the forest view itself: the distance table's EXECUTION rows are still computed from an old MLB source, not the fill join. The box GREEN read, the five installs and the H-EXEC-4 look stay with the window tonight (time-bound, rule 6). **Surface:** 0 for every block (flags OFF, nothing installed). **Dependencies: none.**

**File owners (no overlap):**
- **136.1:** new `scripts/archive_intake.py`, new `qualitative_data/archive_vendor/`, new `12_EXPLORATORY/archive_intake/`.
- **136.2:** new `src/prediction_market_bot/pam/nhl_*.py`, new `qualitative_data/pam_pit/nhl/`, new `12_EXPLORATORY/pam_nhl/`.
- **136.3:** `src/prediction_market_bot/nfl_engine/` (`board_v2.py`, `weather_factor.py`, `matchup_cross.py` and a new challenger module), new `12_EXPLORATORY/nfl_d1_engine/`.
- **136.4:** `scripts/distance_to_optimum.py`, `scripts/distance_read.py` and their tests.
- **Shared, append-only:** `GOVERNANCE_GAP_LOG.md`, `HYPOTHESIS_DOCTRINE.md`, `DECISION_LOG.md`, `ASSET_REGISTRY.toml` (once #646 lands; until then, list your asset in your handoff). Rebase before pushing; re-run `scripts/generate_gap_arm_index.py` + `scripts/lib/gg_id_uniqueness_check.py`; take the next free GG id at push time. On a merge conflict in an append-only file, keep both sides and check that no conflict markers are left before you commit.

**Wave 136 common rules (every block):**
1. Read `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W130.md` and these rules (ACTIVE_QUEUE.md NOW) from origin/main; quote the first line of each. Start immediately; never wait for another block.
2. No block files box tasks this wave (the window holds the box tonight). Work from repo data and local measurement.
3. Merge only on fully green CI. Flags ship OFF. Nothing installed, enabled or scheduled.
4. Words: a losing look closes only that hypothesis ("hypothesis closed (ID, parked for R&D)"); never "no edge". Score per arm / leaf, net after costs. A calibration gain is not money.
5. Every claim about code, data or the box in a handoff is read from the whole file or a fresh read, or marked unverified.

### W136.1 — CONNECTOR: MUSE'S ARCHIVE FEEDS A TREE FOR THE FIRST TIME

```
W136.1 - CONNECTOR - VENDOR SELECTED MUSE ARCHIVE TABLES AT A PINNED SHA, POINT IN TIME, AND OFFER THEM AS CANDIDATE SPLITS TO THE
NBA ROUTER (FLAG OFF), SO MUSE'S WORK REACHES A DECISION TREE - MODEL: Sonnet
PURPOSE: DEPTH D5(b) NBA (a qualitative / scraped factor applied as a tested split) + cohesion (WINDOW_RULES 25: Muse's archive
reaches no tree today; only old experiment scripts read it). Operator: Muse should feed the bot directly, not sit in an archive.

0. Session start per CLAUDE.md. Read the archive (eignacio1/sports-intel-archive) through the gh API only, never clone it whole.
   Read the open decision in the queue's Needs your decision (W129.1: (b) vendor small files at a pinned SHA is the window's
   recommendation), decision_trees/pam_splits.py (W135.2, the adapter pattern to copy) and filter_supply.py.
1. Pick the DONE archive families that a current NBA tree can use: NBA league matchups / defense and the defense-dashboard
   tables (and the shot-zone family C-5800..C-6129 as its chunks land; skip any not DONE). Check each family's validator status.
2. scripts/archive_intake.py: copy those families' claims files at a pinned archive SHA into qualitative_data/archive_vendor/
   (total under 20 MB, no file over 5 MB: split by season), with a manifest (SHA, files, sizes, sha256). Point in time: each
   record carries the date it describes and a game may only see records dated before it.
3. Offer them as candidate splits through the same adapter path PAM uses (decision_trees/pam_splits.py pattern, a new
   archive_splits.py), behind PM_ARCHIVE_SPLITS default OFF; prove flag-off changes nothing (fixed-fixture test).
4. Pre-register (12_EXPLORATORY/archive_intake/PREREG.md + HYPOTHESIS_DOCTRINE row, same PR): forward 2026-27 rows only, per leaf,
   per arm, net after costs, judged n from variance. Tests; merge on green.
5. Handoff: families vendored (SHA, size), splits offered per cell, PREREG + judged n, the asset entry for ASSET_REGISTRY, what you did
   NOT verify.
END OF BLOCK W136.1
```

### W136.2 — DEPTH / PAM: POINT-IN-TIME NHL PLAYER ARCHETYPES

```
W136.2 - DEPTH / PAM - POINT-IN-TIME NHL ARCHETYPES (SKATERS AND GOALIES) FROM DATA THE BOT ALREADY HAS, AND ONE PRE-REGISTERED NHL
SPLIT THAT USES THEM - MODEL: Sonnet
PURPOSE: DEPTH D5(b) NHL + PAM in every engine (operator: "obviously Zubac's 10 rebounds aren't the same as Wembys 10 rebounds").
PAM has NBA and NFL archetypes; NHL and MLB have none.

0. Session start per CLAUDE.md. Read pam/ (nba_pit_archetype.py and nfl_pit_archetype.py are the templates, schema.py, store.py),
   the NHL engine's inputs (nhl_depth / NHL event store readers), and GRANULARITY_INDEX.md's PAM section.
1. From NHL data already in the repo or the bot's free sources ($0; anything missing is a registered gap): skater archetypes
   (e.g. shot volume and location mix, rush vs cycle share, PP usage, defensive-zone starts) and goalie archetypes (e.g.
   save % by shot danger, rebound control, workload). Signed, fixed features. Fit on seasons <= 2025-26 only, snapshots as of
   each game date. A test fails on any fit row dated after 2026-06-30. Records to qualitative_data/pam_pit/nhl/ (measure size;
   public stats only).
2. Pre-register ONE split that uses them (e.g. goalie archetype x opponent shot-danger mix on NHL totals / team totals), per leaf,
   per arm, net after costs, forward 2026-27 rows only, judged n from variance; HYPOTHESIS_DOCTRINE row in the same PR.
3. Make the records loadable by the W135.2 adapter (pam/schema.py), so the NHL router can take them as candidate splits later
   with no new code. Don't wire the router in this block. Tests; merge on green.
4. Handoff: players / goalies classified, features, records size + path, PREREG + judged n, D5(b) NHL before / after, the asset entry,
   what you did NOT verify. Never call this money or "PAM built".
END OF BLOCK W136.2
```

### W136.3 — DEPTH D1: THE NFL PRE-GAME ENGINE CONDITIONS ON WEATHER AND MATCHUP (CHALLENGER, FLAG OFF)

```
W136.3 - DEPTH D1 - AN NFL PRE-GAME CHALLENGER WHOSE GAME SIMULATION CONDITIONS ON WEATHER AND MATCHUP INSIDE THE DRAWS, NOT ONLY AS
TREE SPLITS; PRE-REGISTERED, FLAG OFF - MODEL: Sonnet
PURPOSE: DEPTH D1 (factor classes a pre-game model conditions on: NFL weather 0 -> 1, matchup 0 -> 1, once on) + D3 (+1). D1 is
empty for every sport. NFL already has weather_factor.py, weather_forecast.py and matchup_cross.py. Find out whether they change the
simulation or only feed splits.

0. Session start per CLAUDE.md. Read nfl_engine/ in full (board_v2.py draws the game), weather_factor.py, weather_forecast.py,
   matchup_cross.py, player_layer.py, and the H-* rows for NFL in HYPOTHESIS_DOCTRINE.md. Report what each does today, from code.
1. Build a challenger draw (new module, e.g. nfl_engine/board_v3.py) where weather (wind, precipitation, temperature, roof; as
   forecast at decision time, never observed after) changes pass / run rates and efficiency inside each drive, and matchup
   (offense pass rate x defense pass-defense quality, from the existing matchup_cross inputs, point in time) changes play
   success. Every input is as of the decision time. $0 data only.
2. Pre-register (12_EXPLORATORY/nfl_d1_engine/PREREG.md + HYPOTHESIS_DOCTRINE row, same PR): v3 vs v2 as an INPUT to the trees, per
   cell / leaf, net after costs, calibration last; forward 2026 rows only; judged n from variance. If it can't reach n this
   season, say so and give the 2027 look date.
3. Behind PM_NFL_ENGINE_V3 default OFF; flag-off proof (fixed fixture: v2 output byte-identical). Measure v3's peak memory on a
   full Sunday slate locally (the box is near its memory limit). Tests; merge on green.
4. Handoff: what the existing modules did (from code), what v3 changes, inputs + as-of rules, PREREG + judged n + first look, peak
   memory, D1 NFL before / after (once on), what you did NOT verify.
END OF BLOCK W136.3
```

### W136.4 — THE FOREST VIEW: THE DISTANCE TABLE COMPUTES EXECUTION FROM THE FILL JOIN

```
W136.4 - QUANT / COHESION - MAKE scripts/distance_to_optimum.py COMPUTE E1 / E2 / E3 FROM THE COMPLETE FILL JOIN PER BOOK, AND D6
FROM d6_read, SO THE NORTH-STAR TABLE IS NEVER HAND-PATCHED AGAIN - MODEL: Sonnet
PURPOSE: PROOF / EXECUTION measurement (the operator's 10-22 quant directive: measurement synchronicity). distance_read still
reports EXECUTION from an old MLB source (10-29), so the window hand-patches the table at every close. One number, one source.

0. Session start per CLAUDE.md. Read scripts/distance_to_optimum.py (E rows ~ lines 330-360), scripts/distance_read.py,
   scripts/fill_join_read.py (#608) and scripts/d6_read.py.
1. E1 / E2 / E3 read the fill join: per sport and per book (sport x family x arm x side), placed, filled, fill rate; P&L per filled
   contract before and after fees; win rate fills vs non-fills. n on every number; source = the fill join's latest result stem.
2. D6 reads d6_read's wired count per sport (same definition as the d6 read; no second definition).
3. Every row prints its source and as-of date; a row whose source is older than 7 days prints STALE in its value.
4. Tests on fixtures; merge on green. distance_read output on the box changes only in those rows. Report the before / after table
   from a local run on fixtures.
5. Handoff: rows changed, sources, the STALE rule, tests, what you did NOT verify.
END OF BLOCK W136.4
```


---



## Needs your decision

> **APPROVED BY NAME 2026-11-25 20:42 PT (approval stands, 0 of 5 installed):** `props_arm_orders_install` · `nhl_inplay_install` · `data_offload_install` (accepts MoneyPuck's terms) · `archive_dense_install` · `mlb_board_install` (must run by 2027-03-18).
> **W131.1 STOPPED at the pre-check, 2026-11-26 04:52Z (GG-2014):** box free memory 39 MB (< 250 MB floor), 20 OOM kills / 24 h, SURFACE BUDGET RED (two silent NBA combo arms). Result stems `20261126T0452Z_box_memory_read`, `20261126T0452Z_budget_read`, `20261126T0501Z_silent_arms_read`. Next: a box memory/overlap fix wave, then re-run the pre-check and the five installs. Nothing to decide from the operator.
>
> **W134.6 (2026-12-01): combo RFQ writing rows, 0 OOM kills since #633, budget GREEN, but slate-peak memory unmeasured, so NOT GREEN; 0 of 5 installed.** `mem_sample_install` approved and DONE 00:44Z (logger live, once a minute, read-only, removable with `mem_sample_uninstall`). Next: after one full slate run `mem_sample_read` + `box_memory_read_w134`; GREEN gates the five installs. No yes needed from you now.
>
> **OPEN:**
> - **Muse's GitHub token expires ~2027-02-28** (fine-grained, sports-intel-archive only, made 11-30). Renew it before then: same steps, paste the new one into Muse's Settings → Secure store.
> - **Muse's git transport (Muse, 11-27):** Muse's runtime strips the SSH setting from its git config on every call, so Muse can't pull its queue or push snapshots. Fix it on Muse's side before runs resume Mon 11-30: allowlist that setting there, or give Muse HTTPS access with a token scoped to the archive repo only. Window recommends the scoped HTTPS token; never disable the safety wrapper.
> - ~~SW-9's Monday check-in~~ DONE 2026-11-25 20:49 PT: cancelled (operator); re-scheduled into SW-10's chat for Mon 11-30 21:00 PT (`trig_01F9qqN998ufNNN7w9Vo1WXU`).
> - Muse goalie / referee files on the box (W129.1): (a) read-only token in box .env, or (b) vendor small files at a pinned SHA. Window recommends (b), pinned past 11-24 after Muse resumes.
> - Long-carried: GG-529 (EXP-038 second look before January) · leaf map v2 promotion (GG-2010) · PM_LEAF_MAP_VERSION is yours.

---

## DO NOT — standing

- **Never bypass, disable, or work around a permission control.** Record the exact command and the exact refusal text, then hand back. An approval authorizes a CHANGE, never a bypass.
- **Submit no order against the production Kalshi account or with real funds. Demo only, always.**
- Touch sizing or any `kelly_fraction` without an ADR, including T1.
- Push code to main while an MLB game is live (until GG-432 is decided).
- Promote `assert_ledger_invariants.py` to `--strict`.
- Repair or backfill a DERIVED field without establishing provenance first (GG-228).
- Land red work to clear a backlog.
- Relabel a pre-registered verdict, or change a pre-registered parameter, after seeing results.
- Recommend against a sport, band or market family on one finding.
- Modify or re-time an existing price-capture window. Additive sibling writers only.
- Rotate, truncate or clear a VPS log or journal.
- Restart a production service without a scoped, written authorization. Do not hand-pull on the VPS.
- Add or edit a cron entry without explicit operator authorization.
- Pre-assign T-/GG-/ADR- numbers. Claim at run time; verify uniqueness across `git log --all`.
- Report a live fix RESOLVED without proving the RUNNING process contains it.
- Manufacture a position, a row, a cohort member, a price, a fill, or a final score.
- Delete, truncate or rewrite a live pool file. Work on copies.
- Weaken a predicate, or widen an allowlist without citation, to raise a count.
- Modify `p_hits_gte_threshold` — 1,694 rows' provenance citation rests on its source hash.

