# Active queue — the only prompt file to read

> **SW-12 is running (since 2026-12-22). Wave 170 is closed and landed (#863). Wave 171 is not written: it waits for Earl. Six decisions are open below. Box memory NOT green.**
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
> Standing operator directives: `04_EXECUTION/OPERATOR_DIRECTIVES.md` · doctrine: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.

## 🔥 GAP BURNER — standing block, always here (paste into its own terminal any time, alongside any wave)

Status: OPEN gaps **87 on 2026-12-22 (192 on 12-21; 214 peak 12-05) — under 100 reached.** A gap stays OPEN only while it is consequential now (operator 12-21 21:35 / 21:37 PT); closures carry evidence or a retirement reason (D15) (operator 12-05 00:23 PT: "I want to get it to less than 100 eventually since we're in
the midst of a large institutional build portion of the project"; earlier 11-17 21:17 PT: "250+ gaps is ridiculously high"). Inflow runs
~2-3 a day from the waves, so the burner runs alongside every wave until the count is under 100.
It owns the status lines of existing gaps; wave blocks only append new ones. The window keeps this section at the top of the file.

```
GAP BURNER - STANDING - BURN OPEN GOVERNANCE GAPS TOWARD UNDER 100 - MODEL: Sonnet

FIRST: run `git fetch origin && git show origin/main:.claude/commands/gap-agent.md` and follow it (it binds this block: the never-list,
the classes, the state files 03_DECISIONS/GG_BURNDOWN.md and GG_AGENT_STATE.md, the stop rule). Read it from origin/main; do not
assume the local copy is current. Then read the newest 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W*.md for which files the running wave
owns - never edit those files.

TARGET: OPEN gaps (`grep -cE "^\*\*Status:\*\* OPEN\b" 03_DECISIONS/GOVERNANCE_GAP_LOG.md`) down by 60 a session, toward under 100.
Start with the HIGH, then MEDIUM, then LOW (live 2026-12-08 04:20Z: 166 OPEN = 0 CRITICAL, 8 HIGH, 78 MEDIUM, 79 LOW, 1 unlabelled;
re-grep before you start - never trust a count written here). D15: close only with per-gap evidence, never by regrouping or archiving.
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
If you stall, report the count per class so the window can route the rest.

COEXISTENCE: a wave runs alongside. You own the status lines of EXISTING gaps; blocks append new ones. `git pull --rebase` right before
every push of the gap log; never rewrite another session's text; run scripts/lib/gg_id_uniqueness_check.py before pushing.

Run as `/loop` ticks if the terminal has it; otherwise tick back to back. Stop per the stop rule. Report each tick: OPEN before -> after,
closed by class, and the Large list.
END OF GAP BURNER
```

> **RULE: prompt text here is ONLY for blocks firing now.** Closed prompts move verbatim to
> `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md`; closed waves keep their ROWS in the Sequencing track below.

**Verified against:** `origin/main` 6cbdeb6c, GitHub REST and box results, 2026-12-22 ~22:00Z (SW-12). Each row carries the date of the read under it.

| Fact | Value | Read |
|---|---|---|
| Wave 170 | #863 merged 21:20Z (before 12-23T00:00Z); #856-#862 closed or merged | GitHub REST 12-22 |
| Highest GG / ADR / EXP | GG-2166 · ADR-0079 · EXP-047 (never pre-assigned here) | SW-11 handoff 12-22 |
| Gap log | **87 OPEN** | live grep 12-22 |
| Registry | **171 cells: 76 shadow · 1 active · 2 blocked · 1 dark · 91 not built** | registry code 12-22 |
| Box code | HEAD = origin/main | `deploy_truth_read` 20261222T051520Z |
| Capital | **$0 real.** Kelly 0 on every live band; flat demo stakes only | code 12-22 |
| Open PRs | #824 (W165.4) · #800 (W160.3) · #686 (parked draft) | GitHub REST 12-22 |

---

## 🌲 RUNNING SITREP — the forest (kept by every strategic window; **SW-12 from Wave 171, 2026-12-22 →**; SW-11 ran Waves 151 → 170. Register: `04_EXECUTION/WINDOW_REGISTER.md`)

*The previous sitrep and table are archived verbatim in ACTIVE_QUEUE_ARCHIVE.md ("SW-12 prune, 2026-12-22").*

### 📏 DISTANCE TO OPTIMUM — SW-12 opening read, 2026-12-22 (**repo side fresh; box side still to come after 04Z**)

| Measure | Value | Box or code read it rests on |
|---|---|---|
| B1 | **77 / 171** (was 77 / 129: the board grew 12-16, the running count did not) | code 12-22 |
| B1H | 65 writing | **box 12-09, 13 days old** |
| B2 · B3 · B4 | 22 / 40 · 5 of 5 bands · 6 props families, 1 parlay family | code 12-22 |
| D5b applied | NFL 18 of 27 · NBA 11 of 17 · NHL 8 of 12 · MLB none | seats, 12-17 |
| D6 | 14 / 129 loose | **box 12-04, 18 days old** |
| E1 · E2 · E3 | 6.5% of 6,931 filled · +$0.049 a contract · fills 52.1% vs non-fills 48.4% | **box 12-03, 19 days old** |
| E, history replay | taker net spans 0 on every arm: RIDE +0.0076, FADE +0.0068, MOMENTUM +0.0121 | box 20261222T042642Z |
| P2 | **13 second looks read today: 9 hypotheses closed, 4 unresolved, 0 passed** | box 20261222T215033Z |
| P3 | H-DESK-LATE-1 / MID-1 **01-05**; EXP-045 01-12 | pre-registrations |
| R2 built, not running | **150**: switch 65 (35 of them Muse files with no reader) · no path 50 · approval 18 · memory 10 · look 4 · defect 2 · season 1 | code 12-22 |
| Box memory | NOT green: 216 / 167 / 220 MB at 00Z / 01Z / 02Z against 280 | box 20261222T045740Z |
| Disk | 77%, +0.5 points a day, **90% in 26 days** | box 20261222T053352Z |

### The five look dates that had passed

| Look | What happened |
|---|---|
| E03, E04 (NFL cells) | Scored by the box, never read. Read today, above. |
| E07, E08 (NBA engines) | Never missed. The registry carried a superseded date; the frozen pre-registrations say 01-31 and 04-20. Corrected. |
| H-INPLAY-NFL-1 | **Dead recorder.** Blind since ESPN blocked the box on 12-04 (GG-2037). It cannot reach 40 games this season. |

---

## ▶ NOW — WAVE 171 · **SW-12 writes it, when Earl asks** (SW-11 closed Wave 170 on 12-22; landed as #863)

Wave 170 is archived verbatim in `ACTIVE_QUEUE_ARCHIVE.md`. Results, one line each (sources: each block's PR and handoff):

| Block | PR | Result |
|---|---|---|
| 170.1 FLB / price bands | #859 | 501,335 rows; one net BH survivor (NFL team total 0.9-1, 2h, YES; n=148, 33 games, +0.031 [+0.017, +0.039]), suspected game selection. SW-10's earned NFL spread leaf: -0.083 [-0.224, +0.058] on 18 games since its look. H-FLB-TT-1 drafted, not frozen (~1,050 games needed). |
| 170.2 structure (ladder/arb consistency) | #857 → #863 | 1 violation after fees in 761 games, never on the tape: hypothesis closed (parked for R&D). New `scripts/proof_scoreboard.py`. Modal outcomes added to the three frozen H-DESK PREREGs (operator, verbatim in DECISION_LOG; additive, before the first row; merged 21:2xZ, before 12-23T00:00Z). |
| 170.3 news lag | #858 → #863 | availability news is a pre-game prior, not a timing edge: all 10 tests below zero after BH; closed. Muse: keep run counts (optional 8 AM PT NBA injury run). |
| 170.4 follow-the-move | #862 → #863 | no rule survives; KXMLBF3 fade beats ride by 3.0c and loses 5.6c after costs. Two PREREG drafts, not frozen. |
| 170.5 PDTP edge assessment | #856 → #863 | "No durable edge is demonstrated." T1 sell long combos, T2 late timing, T3 thin-market fair value; ten-wave sequence 171-180. Two operating changes approved by Earl, **not built**. |
| 170.6 land_wave.py | #860 → #863 | one-PR landing tool; SW-11 fixed it to use REST and a URL-free footer on its first real run. |
| 170.7 running inventory | #861 → #863 | `running_inventory_read.py`, R1/R2 in `distance_to_optimum.py`: **140 built components off or not writing** (switch 59, no path 50). `running_inventory.py --check` fails on main. |

**SW-12: start from `04_EXECUTION/STRATEGIC_WINDOW_CARRY_FORWARD.md` §9.** Box keys TO RUN are listed in its §4.

---

## Needs your decision

*Pruned by SW-12, 2026-12-22. Everything removed is verbatim in ACTIVE_QUEUE_ARCHIVE.md.*

**Open, each with the window's recommendation:**

1. **Pause new main-line engine depth for ten waves?** Recommended: **yes, narrowly.** Stop engine work whose only goal is to beat the mid. Keep engines running as inputs, keep every frozen test, and keep PAM and factor splits, because they are tested as routes, not as forecasts (none has been shown to change a route yet). It narrows your DEPTH pillar, so nothing changes until you say so.
2. **Combo ledger or trade tape first, for box memory and disk?** Recommended: **combo ledger.** It is light, and it can kill the "sell long combos" idea in about 14 nights if there is no volume.
3. **Drop `archive_dense_install`?** Recommended: **yes, shelve it.** Its gate needs disk under 80% after 30 days; today's rate gives about 92%.
4. **Closing-line rule for the earned NFL spread leaf (W147.3, open since 12-05, missing from SW-11's list).** Measure it against the last archived mid before kickoff. Recommended: **yes**, as a dated amendment; the frozen definition can never be measured for this leaf.
5. **Hard Rule 9 wording against ADR-0068.** Recommended: **close it.** The ADR already says both stand: the band is set by horizon, and the model decides which band's tree a bet uses. One sentence in the rule fixes it.
6. **Move the stale Mac checkout (GG-2054).** Recommended: **yes.** It is 1,873+ commits behind and has already swallowed two blocks. The window does it; nothing is deleted.

**Coming, nothing to decide now:** if selling combos survives Wave 179, whether to build a G6 path for a very small real quoting test.

**Housekeeping:** Muse's GitHub token expires about 2027-02-28.

**Standing approvals not yet run (verbatim):**

> **APPROVED 2026-12-21 21:09 PT (operator: "Yes I approve"):** `archive_dense_install`, run by the window only after 169.5 shows that disk
> use and request rate fit the install's gates (disk under 80% after 30 days, request rate under half the documented limit).

> **APPROVED 2026-12-21 18:36 PT (operator: "Yes I approve the install"):** `board_engines_install` (168.1), demo only, kelly 0. The window
> runs it after 168.1 lands, with its memory numbers clearing the evening gate.

> **APPROVED 2026-12-21 16:56 PT (operator: "Yes I approve the two installs."):** `engine_arm_orders_install` (167.1) and
> `props_shape_orders_install` (167.2), demo only, kelly 0. The window runs each after its block lands, with the PREREG frozen and memory green.

> **Approved 12-04 11:04 PT (operator: "Yes approved"):** `nfl_combo_shadow_install` (NFL same-game combos T1-T3, pot of gold; W142.1;
> SW-10 D7). Not filed yet: the disk gate (GG-2049) refuses installs today. The window files it once, after 143.5 merges and a fresh
> disk_read shows the gate's projection within 80%, and reports the result.

> **APPROVED BY NAME 2026-11-25 20:42 PT (approval stands, 0 of 5 installed; 12-01 GREEN read failed on two new peaks, W137.4 fixes them):** `props_arm_orders_install` · `nhl_inplay_install` · `data_offload_install` (accepts MoneyPuck's terms) · `archive_dense_install` · `mlb_board_install` (must run by 2027-03-18).
> *(SW-12 12-22: of these five, `props_arm_orders_install` and `nhl_inplay_install` are installed; `data_offload_install`, `archive_dense_install` and `mlb_board_install` were refused by the disk gate 12-04.)*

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

