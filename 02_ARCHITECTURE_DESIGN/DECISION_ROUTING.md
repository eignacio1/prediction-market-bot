# Decision Routing — how the router picks the arm for each leaf

> **Binding text: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.** Where this file disagrees with it, DOCTRINE.md wins. This file describes the
> router as built; it does not restate the doctrine. State (counts, what is running) lives in the RUNNING SITREP in
> `04_EXECUTION/ACTIVE_QUEUE.md` and the CLAUDE.md Right-now block, never here.

**Last reviewed:** 2026-12-22 (W172.8 hygiene: POT_OF_GOLD reader and NFL withholding rows corrected to the code). Previously 2026-12-04 (SW-10 doctrine review: body rewritten to the router as built — leaf map, router v2, pot of gold arm, arm orders)
**Owner:** the strategic window · **Pillar:** DEPTH — D5(a) `decision_trees` and `filtering_mechanisms`; D6 layers 2–5 and 7
**Code:** `src/prediction_market_bot/decision_trees/` · **Doctrine:** DOCTRINE.md §1, §1b, §7; ADR-0077
**Operator, 2026-10-26 22:08 PT:** "that's the meaning of having filtering mechs appropriately identifying the correct decision trees and
routing mechanisms for execution"
**History:** the 2026-10-27 body (W90.2, accepted that day) is archived verbatim at `00_ADMIN/DECISION_ROUTING_ARCHIVE_2026-12-04.md`. It
made model-vs-market Brier skill the gate for FADE; DOCTRINE §1 (2026-11-10) replaced that: Brier may be reported, never the verdict.

---

## 1. In plain English

For every market the bot logs, the router answers one question: **which arm does this leaf get?**

| Arm | What it backs |
|---|---|
| **RIDE** | The market's favoured side (mid ≥ 0.5 → YES). |
| **FADE** | The other side. |
| **MODEL_FADE** | The side with the larger net edge from the engine's price (`model_p > market + vig` is its entry rule, nothing more). |
| **MOMENTUM** | The last move's side (follow). The leaf maps carry follow only; momentum-fade exists only in the legacy router and needs a transition table. |
| **POT_OF_GOLD** | The longshot side (DOCTRINE §6: an arm of the same tree now). |
| **NO_BET** | Nothing. This is the default. |

An arm gets a leaf only by **earning** it with a measured number, net after costs. An arm that loses in a leaf is a routing result
("routed to ride / no bet in these leaves"), never a stop, and a losing look closes only that hypothesis (DOCTRINE §1, §1b).

## 2. What a leaf is

A leaf is (sport, market type, band, favoured-side price bin, last move), split further by the **filters** that fired. Filters are the
depth factors (layer 2: matchup, lineup / usage, rest / travel, refs, weather, PAM, qualitative), supplied point-in-time per sport by
`filter_supply.py`; a source newer than the row is refused (PITViolation), never used.

A filter is **applied** only when it is a tested split: scored per leaf, per arm, net after costs, held out (DOCTRINE §1). Every filter
is logged on every row that carries it (`filters_fired`, the split leaves). A split marked `kept: false` in `filter_splits.json` **cannot
change an arm**. A split marked `kept: true` (not thin, arm not NO_BET, >= 10 held-out games, held-out mean net > 0; 36 of 411 on
12-04) **replaces v1's leaf arm** whenever the row carries that filter (`router.py` ~179-185, `leaf_map.py` ~138-173).

## 3. What chooses the arm

| Map | How it chooses | Role | Source |
|---|---|---|---|
| **Leaf map v1** (`leaf_map.json`, `leaf_map.py`) | One arm per leaf, fixed on the fit window only (earliest 70% of games). Thin leaves (fit rows < 60 or fit games < 20) and unseen leaves are NO_BET, with the reason. | The frozen forward test (LEAF-MAP-FWD). Its arm sides the demo arm orders. Not replaced before its judged n (SW-10 D2). | W110.5, W111.3 |
| **Router v2** (`evidence/`) | Weekly looks → a pooled posterior plus an always-valid e-process per node per arm. A leaf takes arm *a* only when P(net of *a* > 0) ≥ 0.90 **and** the e-processes on the leaf's path, averaged, reach 1/alpha (Ville: P(ever reached \| net ≤ 0) ≤ alpha, at any number of looks). | The arm logged beside v1 on pregame shadow rows comes from the committed `leaf_maps/leaf_map_v2.json` (W115.1, rows through 11-11; all 900 leaves NO_BET today), not from each weekly look. Orders follow v1 (operator approval, W120.2). | W116.1, GG-1954 |
| **POT_OF_GOLD in router v2** (`evidence/betting.py`) | The same two keys, with a betting-martingale e-process built for a bounded, heavily skewed payoff (mostly zeros, rare large wins), where the Gaussian one is near-powerless. Routes only at a node with ≥ 30 games and ≥ 5 winners. | Behind `PM_POT_OF_GOLD_ARM`, ON in the weekly look: `evidence_weekly_install` ran 12-04 23:30Z (SW-10 D4; first run Tue 12-08 10:00Z). The leaf-map reader sides POT_OF_GOLD since 12-22 (W169.7; GG-2051 resolved). | W138.3, EXP-POTEVID-001 |
| **Leaf map challenger** (`leaf_challenger_w141`) | Router v2's arm on v2 leaves; a row the map did not decide is NO_BET. | Pre-registered shadow challenger to v1 (LEAF-MAP-V2-FWD). It routes only after LEAF-MAP-FWD reads out, T-E finds an earned pair, and the operator approves in DECISION_LOG (`leaf_map_v2/PREREG.md`). 724 of its 900 leaves are thin. | W141.2, SW-10 D2 |

**The fallback.** `router.route()` (W90.2) still runs underneath. Where the leaf map applies, the leaf decides. Where it does not (for
example a row with no band), the legacy tables decide, in this precedence (`router.py`; `12_EXPLORATORY/pot_of_gold/ROUTER_PRECEDENCE.md`):
1. Disqualifiers first → NO_BET: no two-sided book, in-play, NFL date-only tickers on game day, mid outside [0.01, 0.99].
2. Arms on the **same side** → RIDE, then POT_OF_GOLD, then FADE. Arms on **opposite sides** → NO_BET (`conflict`).
3. MOMENTUM routes only alone, and only with a supplied transition table.
4. The T3 overlay (ADR-0014) touches FADE only: a T3 FADE verdict holds it (`t3_hold`).

The legacy FADE gate on Brier skill is still in `router.py`, but the shadow path supplies no skill record, so legacy FADE never routes;
FADE reaches a row only through a leaf map, chosen on net. Removing that gate from the code is backlog B-176.

## 4. From arm to order

`arm_orders.py` (D6 layer 7; `props_arm_orders.py` for props) turns a routed shadow row into an order **in the ADR-0072 demo forward test
only**: flat demo stake, `kelly_fraction` 0, real fills measured (operator 2026-11-11 16:51 PT, ADR-0072-ADDENDUM-W112-3). For RIDE and
FADE the side is derived from the row and must equal the router's side, or the order is skipped and counted. NO_BET places nothing.
Three things beyond v1 change an order's side or stop it: a kept filter split (§2), the props orders following the `nba_props`
candidate's kept prop leaves rather than v1 (`props_arm_orders.py`), and the NFL per-leaf withholding, which forces NO_BET by default
(`arm_orders.py` ~220, SW-10 D3; its scope switch cannot lift it before H-EXEC-4 Look 2's NOT_BEFORE, 2026-12-08T10:00Z). No real-money order exists before G6 (ADR-0076).

## 5. How an arm earns a leaf (the verdict)

- Per leaf, per arm: **net after costs, held out, counted by game**, with its lower bound shown.
- No score is read below the look's pre-registered judged n (DOCTRINE §8); a pre-registration is committed before a cell's first row.
- D6 layer 5 counts a cell only on that **profit** — theoretical, from shadow rows at the price they would have paid, until fills replace
  it — never on games logged (DOCTRINE §7, SW-10 D6). As built (W143.1): a non-NO_BET v1 leaf with >= 10 held-out games and a held-out
  mean net > 0, lower bound shown. Interim: the operator wants profit regression-backed on the bet's mechanics (type, market, size;
  SW-10 D8, B-179), not either simple bar,
  and acceptance is banded: D6 is reported as a range (SW-10 D10).
- Model-vs-market Brier may be reported, last; it never gates an arm.

## 6. What this file does not cover

Sizing and risk (C4, `execution_bands.py`, `risk.py`), placement and fills (C5, `placement_branch.py`, ADR-0072), and the per-sport factor
seats (`SEATS/<sport>.toml`). Hypotheses about any of these are stated, tested and parked under `HYPOTHESIS_DOCTRINE.md`.
