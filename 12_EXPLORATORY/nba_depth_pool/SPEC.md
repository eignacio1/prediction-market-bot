# SPEC — W171.5 pooled NBA depth routing (EXPLORATORY look-back, not a PREREG)

Committed before any outcome is joined. 2025-26 only; no 2026-27 row is read (H-DEPTH-PAM-7 is untouched). Challenger only, Kelly 0.

## Question
Pooled over all leaves, does routing on PAM lineup mix and S6 rest / density beat routing on market state alone, on the same rows?

## Population
- Games dated 2026-02-11 .. 2026-06-30. **Fit:** to 2026-03-17 inclusive. **Judge:** after. Date = the Kalshi ticker (ET) date.
- Cells: **moneyline** (the games in `nba_arch_w109/applied_path_out_rows.csv.gz`, home team's market; ends 2026-04-12), **spread** and **total** (Kalshi `KXNBASPREAD` / `KXNBATOTAL`, all rungs, playoffs included).
- Quote: last 1-minute candle at or before start − 60 min (window start − 24 h). Kept rows: 0 < bid < ask < 1 and ask − bid ≤ 0.10; spread and total rungs also need mid in [0.25, 0.75] (moneyline is not mid-filtered, as in SPEC_W153_6).
- Outcome: the Kalshi market result (moneyline cross-checked against the file's `y`).

## Arms and net (per contract, taker fee 0.07·q·(1−q) at the touch)
RIDE = buy the side priced ≥ 0.50 at its ask. FADE = the complement. NO BET = 0.

## Market state (the base router)
Cell = (family, price tier). Tier on the RIDE side's mid p* = max(mid, 1−mid): **T1** < 0.60, **T2** 0.60–0.75, **T3** ≥ 0.75 (in practice moneyline only).
Per game and cell, net of an arm = mean over that game's rows in the cell. Base arm = the arm with the larger fit-set mean over games, if > 0; else NO BET.

## Depth router
- **PAM** leaf: `pam_splits.PamSplits`, NBA families. Side cells (moneyline, spread): `lineup_leaf` home family `>` away family. Total: `lineup_leaf` of both lists pooled. "mixed" is a known leaf; "unknown" is not.
- **Rest** leaf: `nba_depth.rest_leaves` on a 2025-26 schedule. Side cells: `rest@side`; total: `density@total`.
- **Point in time:** rotation = `nba_pam_inputs.rotation` (last 10 team games before the tip, current season). A PAM record counts only if `effective_from` ≤ game date < `effective_until` (open end = still in force). The records were written in November 2026, so `recorded_at` is ignored; this is why the result is EXPLORATORY.
- **Estimate:** within each (family, tier) and each arm, `partial_pool` over the factor's leaves (per-game means, fit set; a leaf needs ≥ 10 fit games and positive se, and there must be ≥ 2 such leaves). A leaf's deviation is `shrunk − mu`; otherwise 0.
  Depth estimate of an arm = base fit mean + PAM deviation + rest deviation (the two factors are added, not crossed: crossed leaves are too thin). Unknown leaf → deviation 0. When the pooled between-leaf variance is 0 the depth router equals the base router.
- Depth arm = the arm with the larger estimate, if > 0; else NO BET. **Secondary:** PAM deviation alone; rest deviation alone.

## The one number (judge set)
Per game: mean over its families of (mean over the family's rows of the net of the routed arm). d = depth − base. Report mean d, 95% game-bootstrap interval (4,000 resamples, seed 7), and the smallest difference detectable at 80% power, two-sided 5% (2.8·sd/√G).
Also: depth net and base net with intervals; cells (family, tier, PAM leaf, rest leaf) present in the judge set whose arm differs from base, and how many of those moved to a real bet rather than NO BET.

## Gate
Share of population games with a known PAM leaf (side and total, each). Under 60% on either: stop and report why, no router is run.

## Left out
The shot-zone split (W153.6 already read these games for it). Resting orders, fills, sizing.

## Reading rule
Interval above zero **and** at least one arm changed to a real bet → write a DRAFT forward pre-registration. Otherwise this hypothesis is closed on this look (parked for R&D); PAM stays a factor in the tree and in the engines.
