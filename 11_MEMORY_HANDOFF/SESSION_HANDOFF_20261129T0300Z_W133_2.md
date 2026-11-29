# Session handoff - W133.2 EXECUTION: fill rate per book (2026-11-29)
vision_pillar: EXECUTION E1 (fill rate per book) + PROOF P3 · gap_measure: E1 258/3,715 = 6.9% · gap_delta: none yet (challenger OFF) · surface_delta: 0 (one allowlisted read-only box task `fill_cause_read`, no cron/service; placement_v2 imported nowhere) · pattern_sweep: arm_orders.py / ride_orders.py / demo_fill_policy / demo_cancel_sweeper read only (W133.1 owns them).

## Verdict
Every book: **lifetime or placement is not the cause; the market is.** Per book n below. Every order rested at its own-side touch (or 1 tick inside, FADE only); none behind it. Fills come in ~0.4-0.5 s or never (hazard 0 after 20 s except one NBA spread MODEL_FADE fill). Moving 1-3 ticks inside meets a print for ~0 of 160+ eligible sampled orders per book. Source: `04_EXECUTION/BOX_TASKS/results/20261129T0212Z_fill_cause_read.md` (3,848 orders, 51 books; trade data sampled best-effort).

## Per-book table (top 10 by orders)
| Book | Placed | Filled | Rate | Cause (sampled) |
|---|---|---|---|---|
| NBA total MODEL_FADE yes | 693 | 6 | 0.9% | market: 0/40 prints at k0..3, queue ~280 |
| NBA spread FADE yes | 393 | 38 | 9.7% | market; rest_inside 9/64 vs rest_touch 25/261 (n too small) |
| NBA spread RIDE no | 339 | 21 | 6.2% | market: 0/22 |
| NBA spread MOMENTUM yes | 235 | 73 | 31.1% | already fills; 1/38 |
| NHL total RIDE yes | 209 | 0 | 0% | market: 0/37 |
| NBA team_total MOMENTUM no | 204 | 0 | 0% | market: 1/33 k0, 1/20 k1 |
| NBA total MOMENTUM no | 184 | 36 | 19.6% | market |
| NBA spread MODEL_FADE yes | 158 | 22 | 13.9% | market: 1/40 |
| NHL total RIDE no | 128 | 0 | 0% | market: 0/38 |
| NBA team_total RIDE no | 112 | 0 | 0% | market: 0/32 |
**Sport totals:** NBA 3,103 placed / 264 filled (8.5%), sampled cause n400: market 385, queue 5, through 3, lifetime 7, placement 0. NHL 682 / 3 (0.44%), n80: market 79, lifetime 1. NFL 63 / 16 (25%), no book_at_submit, no cause read.

## Challenger rule and derivations
`decision_trees/placement_v2.py`, default OFF, imported nowhere (test enforces). Offset 0 on every book (`best_offset`: no k with positive gain, since flow is ~0). Lifetime 20 s (first bin with >= 99% of fills; 60 s buys ~0.5% more). Cross the far touch only for FADE / MODEL_FADE when own-side model p - far-touch price - exact taker fee (`fee_rate`) >= 0; tree-state arms (RIDE, MOMENTUM, POT_OF_GOLD) never cross, enforced in `rule_for`. Every `BOOK_RULES` row carries its derivation.

## Pre-registration
`12_EXPLORATORY/exec_placement/PREREG.md` (H-EXEC-5 row in HYPOTHESIS_DOCTRINE, same PR). Margin delta 0.02/contract. **Judged n:** fill rate 2,108 orders/arm (~24 days at today's volume); net non-inferiority 15,462 filled contracts/arm, not judgeable pooled within a year, so net is reported as an interval until n. **Earliest switch-on: 2026-12-01**, only after `LOOK_1.md` exists (code-checked), operator approval by name, and a separate PR wiring it after W133.1 merges.

## Commits
placement read/fill_cause #620, #624; challenger + prereg #627 (ec7cd9d); Wave 132 close-out #628 (da8c18d). GG-2020 registered.

## Not verified
Venue queue position (not logged); trade tape is a 40-per-book sample of the top 12 books, so the 40-ish books under it are unread; NFL has no cause read (no book_at_submit); rest_inside > rest_touch for FADE (9/64 vs 25/261) is n too small to call; fills-vs-non-fills win-rate difference not re-derived; the n and date estimates assume today's volume and design factor 2; I did not run CI on the box beyond the merged tests; the close-out CLAUDE.md block shows 189 open gaps from the generator, not rechecked by hand.
