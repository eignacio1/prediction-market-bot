# W149.3 handoff — PROOF P1: arm contamination (2026-12-06)

**Status: PARTIAL.** Readers fixed and merged (#746, `a622c63`). The real deliverable (cause counts) is **NOT read yet**: the box task is
merged and allowlisted but must run outside 16Z-04Z, and it was 21:58Z when the code merged. Next window: push
`04_EXECUTION/BOX_TASKS/requests/<UTC>_map_leaf_cause_read.toml` (`task = "map_leaf_cause_read"`) after 04:00Z, once `deploy_truth_read`
shows the box HEAD at or past `a622c63`. Do not run it inside the window (streams every shadow row; box floor is 250 MB).

## Readers fixed (descriptive only)
`candidate_arm.reader_arm(name, rec)` → (arm, status): new row = `map_arm`; legacy map-pure candidate = the frozen artifact's arm by leaf id
(what the frozen scorer does); legacy `nba_depth` / `nba_props` = excluded and counted (`excluded_own_override_unknown`), never rescored;
legacy row whose leaf the artifact lacks = excluded (`excluded_leaf_not_in_artifact`). Applied in `weekly._slim` (report key
`candidate_rows_excluded_own_arm_unknown`, present only when non-empty so the W137.1 / W138.3 goldens stay byte-identical),
`candidate_arms_read.count` (`rows_excluded_own_arm_unknown`), `web_dashboard._candidate_tally` (`excluded_own_arm_unknown`).
**Frozen scorers untouched** (`leaf_map_v2_forward`, `leaf_map_forward`, `leaf_key_fav`; a test diffs them against origin/main).

## Cause table — from CODE and the frozen maps only, NOT from a box read
Verified locally: key format is identical in every map (`sport|market_type|band|price_bin|move`, 5 parts). Router v2 holds 900 leaves
(bins 0-4), v1 holds 365 (bins 2-4 only). **Router v2 has zero non-NO_BET, non-thin leaves**, so "arm contamination" there is entirely a
split override on a NO_BET leaf. By construction (`LeafMap.decide`) the logged `leaf_id` is the computed key even when the map never held
it (`leaf_not_in_map`), so a missing leaf is a logged NO_BET, not a mismatch. Not yet counted:
| candidate | hypothesis (UNVERIFIED) | check |
|---|---|---|
| NBA router_v2 38,294 | NBA_PLAYER_* props rows: game maps never hold props (NBA props rows in window: 36,457; leaves 1,837 unexplained) | `player_prop_market_type` vs other causes |
| NBA nba_depth 56,801 | the same 38,294 plus ~18.5k game leaves v1 dropped (it resolves to **v1**, `map_path` strips `+nba_depth`) | `leaf_in_v2_not_in_this_map` |
| pot_of_gold (NBA 2,694 / NFL 5,107 / NHL 369) | its leaf id is `series/tier/bucket` from the longshot table; no map holds it, and the W147.2 reader counts it as not-in-artifact because `map_version="pot_of_gold"` resolves to no map | `own_table_leaf_id` |
| NBA leaf_challenger_w141 1,403 | props rows (challenger map is v2's 900 game keys) | same |
If these hold there is **no key mismatch in a frozen scorer's population**; the scorer already drops such rows by reason
(`challenger_leaf_not_in_frozen_map`). Whether NBA props rows *should* sit outside LEAF-MAP-V2-FWD is a pre-registration matter; it needs the box counts first.

## Operator line
None yet. Becomes one only if the read shows `key_not_5_parts` / `bin_or_move_not_in_vocab` on a candidate a frozen scorer reads.

## What I did NOT verify
The box counts above; whether the weekly series' observations change for past looks (legacy rows now recovered/excluded; only looks after the
carried state are recomputed, but I did not check the pre-registered weekly series spec); `tests/test_w145_3_nfl_pam_wr_splits.py` fails on
this Mac (env) and CI is green; the Mac's Python 3.9 lacks `tomllib`, so the wider suite ran on 3.11 with 12 collection errors (numpy), baseline-identical.
