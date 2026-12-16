# Session Handoff — 2026-12-09 (W156.5)

<!-- session-meta
task_id: W156.5
tier: STANDARD
timestamp: 2026-12-09T22:15:00Z
commit: 67b8af4
one_line_summary: W156.5: prop order rows now carry mid_yes so D6 layer 2 can credit skips (cause: price_yes only on placed rows); props_arm_orders_read --counts built (counts only), prop orders are production-priced (GG-2073 line); PR #783 draft, CI pending, NOT run on box
gg_touched: GG-2073 (one line appended; stays OPEN)
adr_touched: none
vision_pillar: DEPTH
gap_measure: D6 layer 2 (NBA, 12 prop cells), B-148
gap_delta: none measured; projected NBA layer 2 above 12 after deploy plus one NBA evening (not verified)
pattern_sweep: price_yes-only readers grepped in src/ scripts/ tests/: coverage.price_evidence and d6_read ORDER_KEYS (both fixed); unauthenticated-getter-for-demo-order pattern already swept under GG-2073 (this adds props)
surface_delta: 0 (one log field, one read-only box task, off the schedule)
-->

## What changed
- **B-148 cause (code-read, not box-confirmed):** `price_yes` is written only on placed / would-be prop orders; earlier skips carry no price, so D6 layer 2 got no credit from 1,252 rows. Fix: `props_arm_orders.py` writes `mid_yes` after the field check; `coverage.price_evidence` and `d6_read.ORDER_KEYS` read it. Nothing ordered, sized or priced changes. Projected: NBA layer 2 above 12 after deploy plus one NBA evening (not measured).
- **Counts reader:** `props_arm_orders_read.py --counts`, box task `props_arm_orders_counts_read`: per day per prop cell placed / filled / cancelled, taker share, price source. No settlement, no P&L (rule 3).
- **Price source:** prop orders are production-priced (unauthenticated getter, T-114), pinned by a test; one line added to GG-2073. Order path unchanged.
- Tests: 60 pass locally (props, route coverage, d6_read, box tasks). `scripts/d6_read.py` touched outside 156.5's listed files (one key).

## Strategic decisions this session
| Decision | Note |
|---|---|
| None | implementation-only |

- **Not verified:** box rows, skip mix, any prop order placed / filled, the projected d6 layer.
- **TO RUN after 04Z, outside 16Z-04Z:** `props_arm_orders_counts_read`, then `d6_read`.
- **One thing pending:** PR #783 merged, window deploys.
- **Resume:** `gh pr checks 783`
