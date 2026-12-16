# Session Handoff — 2026-12-16 (W159.2)

<!-- session-meta
task_id: W159.2
tier: STANDARD
timestamp: 2026-12-16T01:30:00Z
commit: see PR (branch w159-2-nhl-routing-v2)
one_line_summary: W159.2: NHL routing v2 DRAFT, leaf by leaf, from recorded looks and committed backward tables only: 20 of the 30 live NHL leaves to NO_BET (5 with a forward interval below 0, 15 by default at low power), 10 puck-line leaves hold; H-POOLED-1 is not fed by router orders so its sample cannot move; one judged H-EXEC-4 NHL cell stops growing; NHL orders sent 1,640 -> 262 as an upper bound (kept filter splits can re-arm a NO_BET leaf, GG-2079). Router untouched, nothing wired.
gg_touched: GG-2079 (opened); GG-2075, GG-2077 (cited, unchanged)
adr_touched: none
vision_pillar: PROOF
gap_measure: P2 (a routing result per NHL leaf, drafted) / D6 (the route that orders is the route the looks support)
gap_delta: GG +1 (GG-2079); NHL leaves with a drafted route 0 -> 30 of 30 live; nothing scored, nothing wired
pattern_sweep: consumers of the router arm on NHL rows grepped in src/ scripts/ (d6_read, d6_trace_read, evidence/weekly, candidate_arms_read, web_dashboard, visual_tree_data, arm_sizing_replay, slate_gap_read, placement_brief_read): they will read the 20 leaves as NO_BET after a switch; none read individually. Same split-re-arm defect checked in router.py / leaf_map.py only (all sports share it); counts for NBA and NFL not taken.
surface_delta: +1 read-only box task (`nhl_order_stream_by_leaf`, 120 MB cap, not run), +1 script; no cron, no service, no switch, no env change
-->

## What changed
- **`12_EXPLORATORY/nhl_routing_v2/`** (new, DRAFT): `NHL_ROUTING_V2_DRAFT.md` (the proposal, the leaf table with n / sd / detectable beside every number, the rulings Earl is asked for), `nhl_routing_v2_draft_map.json` (the v1 map with the 20 NHL leaves re-routed; every other key byte-identical, loads in the router's own `LeafMap`), `leaf_table.md` and `build_draft.py` (rebuilds both from committed files; `--check` is the golden check).
- **`scripts/nhl_order_stream_by_leaf.py` + one `box_tasks.py` line** (`nhl_order_stream_by_leaf`): read-only counts per leaf × arm × event, with the v1 arm, the draft arm and whether the order's arm came from the map or a filter split. Tested on a synthetic log only; not run on the box.
- **GG-2079** (open): a kept filter split can re-arm a NO_BET leaf (`router.py` `_route_leaf` + `LeafMap.decide` take the override before the NO_BET check), so a map change alone does not stop orders.
- Router, `leaf_map.py` `MAP_VERSIONS`, `deploy/`, every PREREG, `LEAF_MAP_FORWARD_LOOKS.json`: untouched (`git diff -- src deploy` empty).

## Answers to the block
1. **Per leaf:** 30 NHL leaves have a live arm in v1 (of 94 keys). Rule: puck line keeps its arm (H, the block's hold, 10 leaves); a leaf whose forward interval is entirely below 0 goes NO_BET (N1, 5); every other leaf goes NO_BET because nothing recorded supports an arm (N2, 15). The 20 changed leaves: n 19 to 148 games, detectable 0.041 to 0.297 (median 0.11). **POOLED|NHL −0.0265 [−0.0446, −0.0090], 167 games, detectable about 0.027.**
2. **H-POOLED-1:** its positions do **not** come from router orders (`pooled_1_look.py` scores settled shadow rows from `p_yes`, never reads `router` / `leaf_id` / `arm`). No version of this draft, including releasing the hold, changes its games or positions. **H-EXEC-4:** the one judged NHL cell (RIDE × KXNHLGAME × 6-24h, 10 fills / 9 games, net −0.100 [−0.584, +0.408]) and two small moneyline / total cells (13 of the 18 NHL fills in Look 2) stop growing; puck-line cells unchanged.
3. **Order stream (12-08 10:35Z committed read, family × arm, counts):** NHL orders sent 1,640 → 262 (−84%), fills 21 → 5; RIDE 1,034 → 17, FADE 163 → 51, MODEL_FADE 303 → 87, MOMENTUM 140 → 107. An upper bound (GG-2079; family level, a week old).
4. **What the box runs:** nothing in `deploy/` sets `PM_LEAF_MAP_VERSION`; the code default is v1; DECISION_LOG 11-18 and the queue record no flip. So the repo says v1. **Not verified on the box.**

## Strategic decisions this session
| Decision | Note |
|---|---|
| None | a draft; no router, PREREG, registry or Kelly change. Earl's rulings are asked in the draft §4 and §9: R1 approve the 20 → NO_BET (after Look 3), R2 hold scope (all 10 puck-line leaves as drafted, or only the 3 MODEL_FADE ones), R3 whether splits may re-arm a NO_BET leaf |

## Found, not fixed
- **GG-2079** above. No router change here; it needs the per-leaf count first, for every sport.
- **The hold is not needed to protect H-POOLED-1** (it scores shadow rows). It protects only the puck-line demo-order stream. The block's premise ("check whether H-POOLED-1's positions come from the router's orders") is answered no; Earl may want to relax it.
- **Backward tables:** the W110.5 corpus is the only committed one and its admissibility is open (GG-2075 / GG-2077). Transcribed, not re-scored; N1 and N2 do not depend on it.
- **LOOK_3.md is not on origin/main** at the base I branched from (05f49f2, then eeef3a0); I did not check whether Look 3 has been read.

## TO RUN (window; none filed by this block)
- **`nhl_order_stream_by_leaf`** — light, streams `orders.jsonl`, counts only, outside 16Z-04Z, one at a time. Why: per-leaf "before" for the NHL order stream, and the count of split-armed orders on NO_BET leaves (GG-2079). Again after any switch (`--until <switch day>`).
- **A one-line read of the router's environment on the box** (`PM_LEAF_MAP_VERSION` for the shadow cron and `t4-mlb`): `deploy_truth_read` does not print it; no allowlist entry exists.

## Not verified
- What `PM_LEAF_MAP_VERSION` the box runs (repo evidence only).
- Per-leaf order counts (family × arm only, from the 12-08 read), and whether any NHL order is split-armed on a NO_BET leaf today.
- That NHL filters actually fire on shadow rows on the box (the splits are kept in the file; the event store is on the box since 11-18).
- The look dates and whether Look 3 (12-15) has been read; `scripts/nhl_order_stream_by_leaf.py` on a real log (synthetic fixture only).
- The full suite: ran `test_exploratory_isolation`, `test_box_tasks`, `test_asset_registry`, `test_gg1460_no_doubled_exploratory_prefix` (322 passed); CI is the rest.

## Resume
Earl's rulings R1 to R3 after Look 3; then the window runs the two TO RUN lines, rebuilds with `build_draft.py` if the hold changes, and wires the draft (draft §9).
