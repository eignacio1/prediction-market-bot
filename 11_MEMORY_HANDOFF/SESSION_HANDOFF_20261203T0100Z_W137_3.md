<!-- session-meta
task_id: W137.3
tier: STANDARD
timestamp: 2026-12-03T01:00:00Z
commit: PR #657 squash-merged to main 2026-12-03T01:43Z
one_line_summary: W137.3: NHL branch of filter_supply offers the one H-DEPTH-PAM-8 candidate leaf on KXNHLTOTAL behind PM_PAM_SPLITS (off); flag-off NHL routing byte-identical; registry note made true
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH D5(b) NHL (PAM wired to the tree as an untested candidate; not applied until judged)
gap_measure: D5(b)
gap_delta: none measured (distance_to_optimum.py not run)
pattern_sweep: grep PAM_CELLS / FAMILIES_BY_SPORT / pam_lineup_mix across src tests scripts: only pam_splits.py, filter_supply.py and tests reference them
surface_delta: 0
-->
# Handoff W137.3 — NHL PAM candidate in filter_supply (2026-12-03)

**What now reaches the NHL tree.** With `PM_PAM_SPLITS` on, an NHL row on series `KXNHLTOTAL` gets one extra filter, `pam_goalie_danger@total`,
leaf `<STRONG|NEUTRAL|WEAK>|<mix_low|mix_mid|mix_high>` (9 leaves) or `unknown`. It is not in `filter_splits.json`, so `FilterSplits.lookup` returns
it `untested`: logged, cannot change an arm. KXNHLGAME / KXNHLSPREAD and every other NHL series get nothing. `PM_PAM_SPLITS` is unset on the box
(default OFF); this PR does not turn it on.
**It is `unknown` on every row today.** The leaf needs two inputs from an injected provider (`pam_inputs(row) -> {"goalies": [home_id, away_id],
"danger_mix": float}`): confirmed starters mapped to NHL ids, and the game's mean top-12-forward danger share. No such provider exists yet;
without one the leaf is the explicit string `unknown` (a reported count, never scored). That provider is the next block.

**Code.** `pam_splits.py`: `PAM_CELLS["NHL"]`, `goalie_class` (primary archetype: G-HD / G-CTRL = STOP, G-LEAK = LEAK, else NEUTRAL; ties by id),
`goalie_danger_leaf`, frozen cuts `NHL_DANGER_CUTS = (0.4946, 0.5110)` (test pins them to `danger_cuts.json`). `filter_supply.py`: NHL branch
wraps `self.nhl(row)` in `_with_pam` only when the flag is on. `FAMILIES_BY_SPORT` has no NHL entry (identity families; the goalie class does not use it).
No skater archetype is used by any tree. Existing NHL splits in `filters/nhl_depth.py` (goalie@game etc.) untouched, not duplicated.

**Flag-off proof.** `tests/test_w137_3_nhl_pam.py::test_flag_off_nhl_routing_is_byte_identical`: for flag unset / `0` / `off` / empty, `for_row` JSON equals the
adapter's own output, and `router_fields` JSON is identical, on a fixed NHL fixture. Flag-on test: only the `pam_` key is added, existing filters unchanged, router arm and branch unchanged.

**Registry diff.** `ASSET_REGISTRY.toml` `pam_nhl_pit_archetypes`: `notes` rewritten (says what reaches the tree, that it is flag-off and `unknown` until a provider exists), `updated` 2026-12-03.
`consumers` unchanged: `filter_supply.py` was tried and the registry check correctly rejected it (it reaches the files only via `pam_splits.load_pit`). `reaches_tree = true` is now accurate in code but the leaf is inert until the provider lands.

**Not verified.** (1) Against real data: no real NHL row was run through the flag-on path on the box; `load_pit('nhl')` reading `records.jsonl` under flag-on was only exercised with an injected engine in tests. (2) The starter-name -> NHL id mapping (PREREG: untested at scale). (3) That `KXNHLTOTAL` rows on the box carry `sport == "NHL"` (assumed from the existing NHL branch). (4) Full CI: the 178 related tests plus the asset-registry check pass locally; whole suite left to CI.

## Close-out addendum
- PR #657 merged 2026-12-03T01:43Z. CI first read red on `test_join_fill_partial_and_void_known_answer` (fixed-date clock bomb); main already carried the fix (GG-2028), so the branch took main's version.
- After the fix, CI did not start for ~40 min: the PR conflicted with main (34 commits behind) and GitHub does not run PR workflows on a conflicted PR. Lesson: if checks do not register, test mergeability first (`git merge-tree`).
- Decision: operator approved fixing the test and merging ("Yes fix now"). Strategic decisions otherwise: none.
- NOT verified: no real NHL row through the flag-on path on the box; starter-name to NHL-id mapping at scale.
- Resume: next block wires the NHL provider (`pam_inputs`: confirmed starters as NHL ids + game danger mix).
