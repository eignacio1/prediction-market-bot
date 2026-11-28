<!-- session-meta
task_id: W131.4
tier: STANDARD
timestamp: 2026-11-28T23:55:00Z
commit: 8505aad
one_line_summary: W131.4: H-DEPTH-PAM-5 factor table built from PIT archetypes (seasons <=2025-26), frozen with sha256 in PREREG and HYPOTHESIS_DOCTRINE (PR #610); PAM5 arm has written zero rows so far.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D3 challenger ready (H-DEPTH-PAM-5 factor frozen)
gap_delta: factor table 0 -> 4 stats x 28 cells (26 fitted), sha256 b7e51d99a53a60ebe2232903b771ad5a5c632fd54bb1cabd81190002117570cc @ 8505aad
pattern_sweep: n/a (no defect fixed; one harness bug fixed in new code: empty early-season PIT snapshots -> skipped in pit_records)
surface_delta: 0 (one read-only box task request filed)
-->
# Handoff W131.4 — H-DEPTH-PAM-5 factor table frozen
**Branch:** session/20261128T232722Z-w131-4-pam5-table · **Model:** Sonnet 5.5 · one frozen factor for one forward test; not money, not "PAM built".

## Result
- `scripts/pam_pit_factor_table.py` → `12_EXPLORATORY/pam_archetype/factors_frozen.json`, merged in PR #610 (`8505aad`). sha256 `b7e51d99a53a60ebe2232903b771ad5a5c632fd54bb1cabd81190002117570cc`, recorded in PREREG freeze line and HYPOTHESIS_DOCTRINE row (test checks both).
- Training: seasons 2023-2026 (end-year labels), games 2022-10-26..2026-04-12, 67,150 player-games, PIT archetypes. Test fails any row dated after 2026-06-30.
- Cells: 4 stats (points, rebounds, assists, threes) x 28 cells; 26 fitted, 2 pooled to S only. Factor ranges: pts 0.898-1.0, reb 0.928-1.042, ast 0.936-1.03, 3s 0.937-1.097.
- Judged n 1,100 games (MDE 0.000538). First judgement: end of 2026-27. No PREREG parameter changed; only the freeze line added.
- Step 1: nothing scored a 2026-27 PAM5 row (table did not exist; box ledger below is empty).

## PAM5 arm on the box (result stem `20261128T2350Z_nba_engine_props_shadow_readback`)
- Last run 20261128T233920Z: `PREGAME_SHADOW_EXP047_PAM5 written: {}`. No PAM5 ledger file appears in the listing. Rows logging: **NO** as of this read. The base arm also wrote `{}` that run (all skips `outside_band_windows`/`raw_filter`), so this may be timing, not a fault.
- The readback does not show whether `qualitative_data/pam_pit/nba/records.jsonl` exists on the box. `.gitignore:96` (`*.jsonl`) ignores it; only `name_map.json` is tracked. If absent, the arm logs everything unclassified.
- No forward-arm code path was needed: the table is applied at judging time; the arm logs S's p_yes unchanged plus the cell.

## Conservative choices (PREREG left unedited)
- Mixture params fit on 2022-25, so archetypes for training seasons are in-sample (no 2026-27 outcome enters).
- Empty early-season snapshots leave players unclassified until the next snapshot.
- 166 team-games with no pre-tip report dropped, as in the S harness.
- Thin cell (<200) pools to archetype row, then to S (f=1.0).

## NOT verified
- CI on PR #610 was red: guard "Gaps-by-arm index is current" plus 2 of 6,454 tests (NBA-T10 seat assertion, NBA tensions render). My diff touched none of those files; main's Docs Guard and sibling PRs W131.2/W131.3 were also red. Not reproduced locally (Python 3.9, no tomllib); not confirmed they fail on main. Admin-merged on operator's "failures aren't yours, proceed".
- Box presence of pam_pit `records.jsonl`; whether PAM5 rows appear once a game window opens.
- The judging scorer that applies the table does not exist yet.
- Session-start claim/guard not confirmed in this stretch.

directive_conflicts: none
## Strategic Decisions This Session
| Decision | Note |
|---|---|
| None | Implementation-only; operator OK'd merging despite unrelated red CI. |

## One thing pending
Next window: check a PAM5 row exists after a game window, and fix the `records.jsonl` gitignore/box gap if absent.
Resume: `git fetch && git show origin/main:12_EXPLORATORY/pam_archetype/PREREG.md | tail -20`
