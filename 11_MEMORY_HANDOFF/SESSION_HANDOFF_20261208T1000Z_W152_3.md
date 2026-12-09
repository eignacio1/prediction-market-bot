# W152.3 handoff: NHL game-level xG as a tree split (D5b)

vision_pillar: DEPTH (D5b NHL: xG factor class now a tested split, scored per leaf, net after costs, held out, per arm; Muse families reaching a tree 1 -> 4)
gap_measure: open governance gaps | gap_delta: +1 (GG-2065 opened, none closed)
surface_delta: 0 live. Built OFF: `filters/nhl_archive_xg.py` (`PM_NHL_ARCHIVE_XG`, default off, no router call). Nothing on the box, no cron / service / install.
pattern_sweep: swept `src/ scripts/ tests/` for readers of Muse snapshot files (`goalies-`, `refs-`, `lineups-`, `snapshots(`): only nhl_depth reads goalies; nothing reads NHL refs or NBA lineups / refs snapshots (GG-2065).

## Result (full: `12_EXPLORATORY/archive_nhl_xg/RESULT.md`, every number `RESULT_TABLE.md`)
- Where the xG game rows live: Muse chunks C-1378..C-1751, `L3-split/nhl/splits/C-<id>[-<situation>].claims.jsonl` (374 team-season chunks 2014-15..2025-26, ~35 GB); date and opponent only inside the `claim` text, `game_id` field null. COVERAGE.md.
- Features: not xG share (the engine carries 5v5 xG rates; W112.4 tested shot quality). `xg_luck@side` (goals-vs-xG residual, last 20) and `xg_trend@side` (xG share last 5 minus last 20), favourite minus underdog, point-in-time (test proves it).
- n: 1,309 priced 2025-26 KXNHLGAME games, 1,142 with features, 685 train / 457 held out. Pooled held out: ride -0.035 [-0.073, +0.003], fade -0.009 [-0.047, +0.029]; ride all-known -0.043 reproduces H-EDGE-5.
- Per leaf: 12 held-out leaf-arm cells, none above zero, BH min q 0.964; per-leaf MDE80 0.09-0.11. Routed no better than fade-everything (luck -0.006, trend -0.0005 vs single). Puck line (book close, gross, descriptive): one nominal cell, same games as the moneyline ride loss.
- Routing in words: nothing routed; ride loses / fade flat in these leaves; the splits add nothing. Hypothesis closed (EXP-W152.3-NHLXG-1, parked for R&D). H-DEPTH-NHL-XG-1 row added.

## Registry before -> after (by import path, not the block's count)
Muse groups reaching a tree 1 -> 4 (consumers 1 -> 4). Corrected: `muse_nhl_goalie_starts_workload` (read by nhl_depth), `muse_nba_referees` (register read by nba_depth.build_profiles; S5 leaf unknown in the default supply). New: `muse_nhl_xg_lines_edge_sources` + own row `nhl_xg_team_games` (built OFF). NOT read by any code, left as orphans and documented: NHL `refs-*`, NBA `lineups-*` / `refs-*` snapshots (the block's premise was wrong for these). Allowlist shrank by 3. `asset_registry.py check` GREEN.

## Look 2 freeze (rule 2)
Changed files: new `12_EXPLORATORY/archive_nhl_xg/*`, `filters/nhl_archive_xg.py`, `tests/test_nhl_archive_xg.py`, ASSET_REGISTRY.toml, allowlist, HYPOTHESIS_DOCTRINE, GAP_LOG (+ arm index), DECISION_LOG, this handoff. None is in the freeze list or imported by it; `score.py` imports `quant/costs`, `quant/variance`, `quant/multiplicity`, `closing_lines` read-only.

## Credit and data
xG data: MoneyPuck.com (non-commercial, credit MoneyPuck), via Muse's archive at SHA feab5346. Research only; install B-128 still pending Earl. No 2026-27 NHL row read (420 such Kalshi markets dropped unread).

## TO RUN
None. (The per-season coverage pull was done locally, one file at a time; nothing for the box.)

## Not verified
Eleven seasons other than 2025-26 verified by one sample chunk each, not parsed in full. MoneyPuck xG vintage not point-in-time. The Kalshi store is the local w84-3 worktree copy (40 MB, not on main); `priced_games_2025_26.csv.gz` is the committed extract. Totals not scored. CI not yet seen at write time.
