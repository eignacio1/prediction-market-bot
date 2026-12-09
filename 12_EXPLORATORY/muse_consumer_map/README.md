# Muse consumer map (W154.3, 2026-12-09)

Table: `02_ARCHITECTURE_DESIGN/MUSE_CONSUMERS.toml` (39 rows, one per `muse_group` asset). Archive read at SHA `e2035c42`, contents API only,
one directory listing or one small file's first record at a time. Nothing cloned, nothing written to the archive. **This is a mapping count, not
a running count**: a path on a row says where a group could be used, not that a row was written or a split applied.

## Counts, before -> after (mapping)

| | Before (registry on main, 12-09 AM) | After (this block, with #771) |
|---|---|---|
| Groups with a run-time consumer (code opens the files or a copy, even built OFF / shadow) | 1 (`nba_defense_tracking_hustle`) | **5**: + NBA referees, NHL xG, NHL goalies (#771's registry rows) + Kalshi venue data (fee multipliers copied from the R-068 cards into `quant/kalshi_fees.json`) |
| Groups with an exploratory-only reader (a script under 12_EXPLORATORY or a test; no tree path) | not recorded | **3**: NFL coordinators, NFL crews, NHL closing lines (the registry said "No bot code reads its records": wrong by import path) |
| Readers built OFF this block | n/a | **0** (see below: no row met the rule) |
| R&D, no consumer planned | 38 | **34** |

The ASSET_REGISTRY was corrected as notes only for the three exploratory readers and the fee copy: they are not added as `consumers`, because
`asset_registry.py` ties a declared consumer in `decision_trees/` to `reaches_tree`, and a cost input or a scoring join is not a tree split. The
registry's orphan count therefore does not move on those four; this file is where they are counted.

What the 34 R&D rows are: 13 hold **source cards only** (markdown, no values), 4 are archetype **definitions** (no code opens `L4-interpret/`; the
bot's own PAM is built from its own stores), 4 are **concept / future** rows with no records, and the other 13 hold season tables (three of them have an exploratory-only reader, above); where the bot computes the same factor
point-in-time from its own data, the Muse copy would only grade it. The point-in-time column is the reason: of the groups holding
values, almost every file is a **season-end aggregate** (`asof` = season end, 2026-06-30 or the November dump date), usable only as a PRIOR-season
table for the next season. Only the daily snapshots (`L3-snapshots`) and the OC-of-record table are point-in-time by construction.

## Readers: none built, and why (rule 2)

A reader is built OFF only where the files can reach the box **and** something will call it. The only call site for a new depth leaf is
`filter_supply._default_depth_inputs` / `default_supply`, which this block does not own (read-only), and nothing runs on the box this wave
(Hard Rule 14). So the readers below are **proposals**, each with its caller, to be approved by name:

- **P-1 NHL / NBA referee crews** (GG-2072; NBA refs are also in GG-2070). Reader: parse `refs-<date>.jsonl` (stamped `source_time`) into a
  crew list, strictly-before join to the game. Files: NHL refs are vendored on the box (since 12-09); NBA refs are not (add `("nba","refs")`, already in
  `archive_intake/snapshots.FAMILIES`, to the vendor run; the box has no token, so the vendor step stays a window action). Caller change: one
  `crew` key in `filter_supply._default_depth_inputs` (NBA) and one in the NHL branch, behind the existing depth key. Switch: Earl, after memory.
  Not backward-scorable: crews exist per game only from Nov 2026 (frozen seasons).
- **P-2 NBA lineups**: no reader: Muse's source (parlae.io) is gone and both 12-08 runs wrote MISSED. Muse picks a source first (GG-2070).
- **P-3 MLB prior-season tables** (park factors, umpires, catcher framing, pitch arsenals): a loader plus a game join, for the 2027 season. Caller:
  the MLB branch of `filter_supply`, which does not exist yet. Build it with the MLB tree, not before.

## Best split candidates for a later PROOF block (counts only; nothing scored here)

Priced-game counts are the ones already published in committed results, not re-derived. Minimum detectable net is 2.5 x sd / sqrt(n)
(one-sided 0.05, 80% power) with **sd assumed 0.5 per contract** until the PROOF block measures it; the assumption is the weak point.

| # | Split | Market | Priced games | Min detectable, pooled (assumed sd) | PIT | Why this one / caution |
|---|---|---|---|---|---|---|
| 1 | Home-park run environment (prior-season Savant or FanGraphs factor), 3 leaves | KXMLBTOTAL | 735 (W106.4, 2026) | ~0.046 (per leaf ~245 games: ~0.080) | yes: park known at listing, prior-season table | Cleanest join (one key, no assignment feed). The bot already has a 2022-24 park table as a feature input; this tests it as a split. MLB is idle until 2027, so backward-only now |
| 2 | Home-plate umpire prior-season run rate (UmpScorecards), 3 leaves | KXMLBTOTAL | 735 (same population) | ~0.046 pooled | prior-season yes; per-game assignment feed **unknown**: the bot's MLB ingestion carries no umpire (`board.py`: "Does not apply: umpire"), and when MLB posts the plate umpire relative to the listing is unchecked | Count join coverage first (rule 12). Same games as #1, so #1 and #2 would not add power together |
| 3 | NFL crew prior-season penalty rate tercile | NFL spread / total | 265 (2025 spread, W153.4) | ~0.077 | prior-season yes (reader exists) | Weak: underpowered, and W99.1's Brier null (n=1,871) already says the crew term moves a model total by nothing. Listed because it is the one with a finished reader |

Not on the list: NBA play-type / matchup splits (EXP-NBAMATCHUP-001 is a frozen forward test), NBA defense tiers (H-DEPTH-ARCH-1), NHL goalies
(H-DEPTH-NHL-1), NHL xG (closed), NHL refs (no per-game crew history), hits-prop arsenal splits (priced-prop count not made: count before any claim).

## TO RUN (window, not me)
- `TO RUN: count of goalie values on new NHL shadow rows` (shadow ledger, light read). The vendored files moved to pin `8243720d` with #770, so a
  non-zero count is now possible; the 12-09 morning handoff expected 0 before the bump. Not a finding until run.
- `TO RUN: MLB plate-umpire assignment coverage` (free MLB statsapi, 2026 priced games): needed before candidate 2.

## Not verified
- `asof` / `source_time` come from each file's first record only; a file whose first record differs is not caught.
- The 2026-27 NBA files are single 10-31 dumps; whether later dumps are written daily was not checked.
- "No code opens L4-interpret" is a grep of `src/` and `scripts/` for the path string, not a trace of every dynamic path.
- Priced-game counts are as published in their result files at the commits named; not recounted.
