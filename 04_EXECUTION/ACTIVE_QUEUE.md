# Active queue — the only prompt file to read

> **SW-10 · Wave 135: four Sonnet blocks, 135.1-135.4, all independent, all runnable now. 135.1 asset registry (cohesion) · 135.2 PAM as a tree split (connector) · 135.3 placement as a tree branch (flag OFF) · 135.4 biggest memory hog. Written 2026-11-30 17:45 PT. Held by the window (time-bound, rule 6): the slate-peak memory read + five installs (after tonight's slate), the H-EXEC-4 look (after 12-01 10:00Z).**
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
red signals: none at 03:15Z. GG-2013 (registry status drift) is the known blind spot.## ▶ NOW — WAVE 135 · SW-10 · four Sonnet blocks, 135.1-135.4 (operator 11-30 17:39 PT: "gimme 4")

**Wave 134 result (verified on GitHub 2026-11-30 17:40 PT):** memory guardrails merged (#638); sampler live (#639/#640); combo RFQ writing again; budget GREEN; slate-peak memory unmeasured, so no installs; D6 17 → 19 (#637: layer 7 reads the fill join); NFL combo pricing 0.2% → 3.2% (#642).

**Pushback:** this wave is the cohesion work the operator has asked for since 10-09 (W74, WINDOW_RULES 25): one registry that shows which assets reach a tree, then the first connector (PAM as a split any cell's tree can test), then order placement moved into the tree as a branch. 135.4 is the one plumbing block: the box is one read from GREEN, and the biggest measured peak (the NBA T3 pre-game shadow, 227 MB) is what threatens that read. Held by the window, not in this wave: tonight's slate-peak read with the five installs, and the H-EXEC-4 first look (12-01 10:00Z). **Surface:** 0 for every block (flags OFF; no install). **Dependencies: none.**

**File owners (no overlap):**
- **135.1:** new `02_ARCHITECTURE_DESIGN/ASSET_REGISTRY.toml`, new `scripts/asset_registry.py` + its test, `12_EXPLORATORY/edge_map/`, `02_ARCHITECTURE_DESIGN/QUAL_ARCHIVE/MUSE_WEB.json`, `scripts/build_visual_dashboard_html.py`.
- **135.2:** new `src/prediction_market_bot/decision_trees/pam_splits.py`, `decision_trees/filter_supply.py`, `decision_trees/filter_splits.json`, new `12_EXPLORATORY/pam_splits/`.
- **135.3:** `decision_trees/router.py`, `decision_trees/placement_v2.py`, `decision_trees/arm_orders.py` (flag-gated hook only).
- **135.4:** `scripts/run_nba_pregame_shadow.py`, the `nba_player_points` T3 runner, and the modules only they import.
- **Shared, append-only:** `GOVERNANCE_GAP_LOG.md` and `HYPOTHESIS_DOCTRINE.md` rows. Rebase before pushing; re-run `scripts/generate_gap_arm_index.py` + `scripts/lib/gg_id_uniqueness_check.py`; take the next free GG id at push time.

**Wave 135 common rules (every block):**
1. Read `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W130.md` and these rules (ACTIVE_QUEUE.md NOW) from origin/main; quote the first line of each. Start immediately; never wait for another block.
2. Box tasks: only 135.4 files box tasks. One request per push; wait for `results/<same stem>.md`; re-file under a new stem if it hasn't appeared 10 minutes after the running job ends.
3. Merge only on fully green CI. Flags ship OFF. Nothing installed, enabled or scheduled.
4. Words: a losing look closes only that hypothesis ("hypothesis closed (ID, parked for R&D)"); never "no edge". Score per arm / leaf, net after costs. A calibration gain is not money.
5. Every claim about code, config or the box in a handoff is read from the whole file or a fresh read, or marked unverified. A previous terminal's diagnosis is "W1xx says" until checked.

### W135.1 — COHESION: THE ASSET REGISTRY (WHAT EVERY STRUCTURAL PIECE FEEDS, AND WHETHER IT REACHES A TREE)

```
W135.1 - COHESION - BUILD THE ASSET REGISTRY: EVERY STRUCTURAL ASSET, ITS PRODUCER, ITS CONSUMERS, ITS FRESHNESS, AND WHETHER IT
REACHES A DECISION TREE; CI FLAGS ORPHANS; RETIRE THE DUPLICATES - MODEL: Sonnet
PURPOSE: DEPTH D6 support + operator cohesion directive (10-09 "forest beyond the trees", 11-10, 11-30; W74). Measure: assets
registered; assets reaching a tree (count) ; orphans (no live consumer) ; stale assets.

0. Session start per CLAUDE.md. Read 04_EXECUTION/WINDOW_RULES.md rule 25, DOCTRINE §1 (layers), RUNTIME_REGISTRY.toml and
   scripts/runtime_registry.py (the model to copy).
1. ASSET_REGISTRY.toml: one entry per structural asset, at least: PAM NBA PIT archetypes, PAM5 factor table, PAM NFL PIT
   archetypes, NFL WR mass tier, the factor seats (SEATS/*.toml), Muse's archive (per family group), the edge map, the
   aggregation web (MUSE_WEB.json), HYPOTHESIS_DOCTRINE registry, the fill join, each sport engine (v1-v4), filter_splits.json,
   leaf_map. Fields: producer (script / source), consumers (code paths that READ it, found with grep, not assumed), freshness
   (last update + expected cadence), layer it feeds (DOCTRINE §1 layer 1-3, or none), reaches_tree (true only if a decision-tree
   split or router path reads it at run time), status, notes.
2. scripts/asset_registry.py: check mode (CI) fails on a NEW asset with no consumer and prints a table: asset, consumers,
   reaches_tree, stale. Existing orphans are listed in an allowlist that may only shrink (same pattern as W134.2's ledger
   allowlist). Wire it into Docs Guard.
3. Retire the duplicates: fold the edge map's 40 rows into HYPOTHESIS_DOCTRINE.md (rows that already exist: link; missing ones:
   add with their committed source) and leave EDGE_MAP.md as a one-line pointer; make the dashboard draw the aggregation web
   from ASSET_REGISTRY.toml instead of a hand-kept MUSE_WEB.json (keep the old file for its history, marked superseded).
4. Tests; merge on green.
5. Handoff: the table (asset, consumers, reaches_tree), counts before / after, allowlist size, what you did NOT verify.
END OF BLOCK W135.1
```

### W135.2 — CONNECTOR: PAM AS A SPLIT ANY CELL'S TREE CAN TEST

```
W135.2 - CONNECTOR - PAM ARCHETYPES BECOME CANDIDATE SPLITS IN THE ROUTER'S FILTER SUPPLY (ONE STANDARD ADAPTER), WIRED FOR NBA
GAME AND PROPS CELLS, PRE-REGISTERED, FLAG OFF - MODEL: Sonnet
PURPOSE: DEPTH D5(b) NBA (PAM applied as a tested split, per leaf) + D6 (layer 3 "factor filters as splits"). Today PAM reaches
3 consumers (NBA props shadow, NFL pass-yards model, PAM5 scorer) and no router split. Operator: PAM is the origin of the
granularity index and "unbelievably valuable"; it is "piped into every engine".

0. Session start per CLAUDE.md. Read decision_trees/filter_supply.py, filter_splits.json, leaf_map.py, router.py (READ ONLY;
   135.3 owns it), pam/ (schema, store, nba_pit_archetype), and HYPOTHESIS_DOCTRINE rows H-DEPTH-PAM-*.
1. decision_trees/pam_splits.py: one adapter that turns any PAM point-in-time record set into split candidates the filter
   supply understands (e.g. "player archetype x opponent archetype", "lineup archetype mix"), point in time: a game only
   ever sees archetypes as of its date. Works for any sport whose PAM records follow pam/schema.py (NBA now; NFL records exist,
   so test it on NFL too).
2. Register the PAM splits in filter_supply / filter_splits.json for NBA game cells (spread, total, team total) and NBA props
   cells, behind PM_PAM_SPLITS default OFF. With the flag off, nothing the router does changes (prove it with a test that
   compares router output on a fixed fixture, flag off vs before your change).
3. Pre-register (12_EXPLORATORY/pam_splits/PREREG.md + HYPOTHESIS_DOCTRINE row, same PR): the splits as tested candidates per
   leaf, per arm, net after costs, forward 2026-27 rows only (every NBA season through 2025-26 has been read), judged n from
   variance. A split that doesn't earn its leaf is routed, not deleted.
4. Tests; merge on green. Don't edit router.py; if the router needs a hook, write it in your handoff for the window.
5. Handoff: split candidates added (per cell), the flag-off proof, PREREG path + judged n, D5(b) NBA before / after, what you did
   NOT verify.
END OF BLOCK W135.2
```

### W135.3 — EXECUTION: ORDER PLACEMENT AS A BRANCH OF THE TREE (FLAG OFF UNTIL AFTER THE H-EXEC-4 LOOK)

```
W135.3 - EXECUTION - MOVE ORDER PLACEMENT INTO THE DECISION TREE: AFTER THE ARM IS CHOSEN, A PER-LEAF BRANCH CHOOSES REST AT THE
TOUCH vs CROSS THE SPREAD vs SKIP, FROM placement_v2's RULE, SCORED NET AFTER FEES; FLAG OFF - MODEL: Sonnet
PURPOSE: EXECUTION E1 / E2 + DEPTH D6 (layer 7 inside the tree). 93% of demo orders never fill because nobody trades at our resting
price (W133.2: cause "market"); every order is placed the same way whatever the leaf. A good pick that never fills earns nothing.

0. Session start per CLAUDE.md. Read decision_trees/router.py, arm_orders.py, ride_orders.py, placement_v2.py, H-EXEC-5's PREREG
   (12_EXPLORATORY/exec_placement/) and H-EXEC-4's (frozen at #554; its first look is 12-01 10:00Z).
1. Add a placement branch to the router's leaf output: for each leaf, rest / cross / skip, from placement_v2's per-book rule:
   cross only when the leaf's expected edge exceeds the taker fee plus half the spread (derive it; cite the fee schedule), else
   rest, else skip. The branch is recorded on every routed row (logged field) even when the flag is off, so H-EXEC-5 can score
   it later without changing what's placed.
2. PM_PLACEMENT_BRANCH default OFF: with it off, orders are placed exactly as today. Prove it with a test on a fixed fixture.
   With it on (later, by the window after the H-EXEC-4 look and the operator's named approval), arm_orders.py places per the branch.
3. Update H-EXEC-5's PREREG only where it's unfrozen (no forward rows yet); if anything is frozen, write a separately
   pre-registered extension instead. HYPOTHESIS_DOCTRINE row, same PR.
4. Tests; merge on green. Nothing switches on.
5. Handoff: the branch rule with derivations, the logged field, the flag-off proof, what switch-on needs (named approval + LOOK_1),
   what you did NOT verify.
END OF BLOCK W135.3
```

### W135.4 — BOX: CUT THE BIGGEST MEASURED PEAK (NBA T3 PRE-GAME SHADOW) BEFORE THE GREEN READ

```
W135.4 - BOX - CUT THE PEAK MEMORY OF THE NBA T3 PRE-GAME SHADOW (227 MB PEAK, PARTLY SWAPPED) AND THE nba_player_points T3 RUNNER
(~210 MB), MEASURED BEFORE AND AFTER, NO ROW OR ORDER CHANGE - MODEL: Sonnet
PURPOSE: PLUMBING (Hard Rule 14). The box is one read from GREEN (budget GREEN, 0 OOM kills since 11-29, combo RFQ writing); the
missing piece is MemAvailable >= 250 MB at a slate peak. These two are the largest measured peaks. Measure: their peak RSS
before / after; mem_sample minimum MemAvailable.

0. Session start per CLAUDE.md. Read SESSION_HANDOFF_20261201T0100Z_W134_6.md, GG-2014, ADR-0079 and tests/ledger_read_allowlist.txt.
1. Measure first (W70): box_memory_read (now), then reproduce each runner's peak locally on its real input sizes (state the input
   files and their sizes). Find what holds the memory (whole-ledger loads, all-games-at-once frames, imports).
2. Fix the bigger one first, then the other: stream / bound / lazy-import; no change to any row, probability or order (prove it:
   rows from a fixed fixture are byte-identical before / after). Each fix removes its entries from the ledger-read allowlist.
3. Tests; merge on green; confirm the box pulled it (deploy_truth_read HEAD).
4. mem_sample_read once after your deploy (one push) and report the minimum MemAvailable since deploy. If a slate hasn't run since,
   say so; don't call it GREEN. The window does the GREEN read and the installs.
5. Handoff: peak before / after per runner with how measured, allowlist entries removed, deploy proof, mem_sample stem, what you
   did NOT verify.
END OF BLOCK W135.4
```


---

`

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

