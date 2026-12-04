# W139.2 handoff — GG-2022 answered (D6 layer 5, export_leaf_map)

**Purpose / measure:** DEPTH D6 layer 5. **Surface delta:** 0 (one script refactor, one test). Frozen `leaf_map.json` NOT touched or regenerated.

## Answer
**Yes, the export drops held-out games results.json has.** `export_leaf_map.py` copied held-out fields only when the leaf carried
`test_mean/test_lo/test_hi/test_n_games`, which results.json writes only for scored leaves (non-thin, arm != NO_BET). Every NO_BET or thin leaf
has `test_games` (a count) in results.json that the export threw away: 146 of 365 leaves exported `test: None` while holding games.
Scored leaves are unaffected (0 changed).

## Counts (results.json held-out games -> frozen export `test.test_n_games`)
- NBA_SPREAD T1: 3 leaves, 67 / 67 / 67 games (arm NO_BET, not thin, fit has FADE/RIDE/MODEL_FADE) -> export None on all
- NBA_TEAM_TOTAL T1: 67 / 66 / 66 -> None
- NHL_GAME_TOTAL T1: 11 leaves; the three `na` leaves hold 66 / 66 / 14 games -> None; the other 8 are thin with 0-6 games
- Moneyline T1 (fit `{}`, thin): NBA 30 / 25 / 12, NFL 13 / 11 / 4, NHL 52-game `na` leaf is NOT thin (fit has entries) -> None

## Fix (export only)
`held_out(l)`: scored fields as before; if none and `test_games > 0`, carry `{"test_n_games": test_games}`. `build()` split out for testing.
Proof (tests/test_w139_2_export_held_out.py): every non-`test` field identical on all 365 leaves; no scored leaf's `test` changed;
`LeafMap.decide` (leaf_id, arm, side, reason, thin, known, fit, bh) identical old vs new on >5,000 fixed rows (7 mids x 4 moves x 3 model p x 365 leaves).

## What-if D6 (file rules, new export vs frozen map; layer 5 only)
Cells gaining layer 5: NBA_SPREAD T1 (4->5 layers), NHL_GAME_TOTAL T1 (4->5), NBA_TEAM_TOTAL T1 (3->4, still lacks layer 3), NBA/NFL/NHL
moneyline T1 and NBA moneyline T2/T3 (+1 each, still far short). **Wired (all 7): 0 -> 0 on file rules**; the box D6 figure (4 of 117, `scripts/d6_read.py`) uses
box evidence and was not re-run here. The two one-layer-short cells (NBA_SPREAD T1, NHL_GAME_TOTAL T1) move to 5 of 7 on file rules, so they are not yet "one short" of 7
by this what-if; layers 6 and 7 still absent on file rules.

## Caveat for the operator
Layer 5 reads "held-out net". For NO_BET and thin leaves the fix supplies a game COUNT, not a net. coverage.py's rule (>=10 games) would credit those,
including thin moneyline leaves with empty fit. That is a D6-definition question; I did not touch coverage.py.

## v1 vs v2 brief (GG-2010)
v1 (frozen, LEAF-MAP-FWD collecting): arm chosen on one fit window, pre-registered forward test; leaf routes never change mid-test, so any evidence from now is clean. Changing it now, even only the `test` carry,
restarts or muddies that forward read; this fix is safe for routing (arms identical) but a regenerated file is a new artifact. v2 (pooled + sequential router): arms leaves only on earned evidence, which today arms none and
dates the first earned arm to 2027. Choice: stay on v1 until LEAF-MAP-FWD reads out and take this export fix with the next regeneration (cheap, no risk), or move to v2 now and accept an unarmed board until 2027. Recommendation: wait for v1's read, ship this carry with whatever map comes next.

## Notes
- GG-2022 and GG-2010 text was not findable in `03_DECISIONS/` or the repo outside "Claude outputs/" drafts; the question was answered from the block text. Verify the gap entries exist before closing GG-2022.
- Not merged: working tree is on `w120-2-candidate-arms` with many unrelated modified files; merge to main left to the window.
