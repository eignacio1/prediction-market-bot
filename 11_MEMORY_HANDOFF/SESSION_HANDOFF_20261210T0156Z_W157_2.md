# Session Handoff — 2026-12-09 (W157.2)

<!-- session-meta
task_id: W157.2
tier: STANDARD
timestamp: 2026-12-10T01:56:28Z
commit: PR draft (see Resume)
one_line_summary: W157.2: demo orders can be priced off the authenticated DEMO book behind DEMO_BOOK_PRICING=demo_book (default OFF, byte-identical when OFF, golden tests); empty / failed demo book = counted skip, never a production fallback; DECISION_DEMO_PRICING.md for Earl; NOT run on the box
gg_touched: GG-2073 (read only; owned by 157.3, no edit)
adr_touched: none
vision_pillar: EXECUTION
gap_measure: E1-E3 (cannot accrue on a production-priced order stream); T-114
gap_delta: none measured; E1-E3 can measure demo-book placement only after Earl flips the switch (not before Look 3, 12-15)
pattern_sweep: every submit_order caller and every unauthenticated /markets read in src/ scripts/ listed below
surface_delta: 0 (one default-OFF switch, one getter; no cron, no service, no box task)
-->

# Session Handoff — 2026-12-09 (W157.2)

## What changed
- `kalshi_client.py`: `get_demo_market_book` (signed, demo host only, no fallback); shared `_book_from_market`. `get_market_book` unchanged (still production).
- `demo_fill_policy.py`: switch `DEMO_BOOK_PRICING=demo_book` (default OFF; exact value only). New skips `demo_book_empty`, `demo_book_read_failed`; `book_source: "demo"` in meta only when ON.
- `arm_orders.py` (outside listed files, one conditional line): `book_at_submit.book_source` only when present.
- `props_arm_orders.py` not edited; `decide` covers it. Tests: 32 new, 438 pass; PR #788 CI green.
- Page for Earl: `12_EXPLORATORY/demo_pricing/DECISION_DEMO_PRICING.md`.

## Sweep (Hard Rule 13)
Behind the switch (all via `decide`): `arm_orders.py:323`, `props_arm_orders.py:264`, `shadow_flat_stake.py:113`, `paper_trader.py:717`. NOT behind it: `ride_orders.py:150,161` prices off the router row's production-board `yes_ask`/`yes_bid` (no getter; own switch, needs its own decision). Report-only unauthenticated reads left as GG-2073 lists them.

## Not verified
Demo `/markets/{ticker}` field shape on the real venue (else all orders skip `demo_book_empty`, fail-safe); anything on the box; how many demo books are non-empty.

## Strategic decisions this session
| Decision | Note |
|---|---|
| None | build only, switch OFF |

- **Pending:** Earl's flip, by name, after Look 3 (12-15). At flip: update `props_arm_orders_read.PRICE_SOURCE`, add two reasons to `arm_funnel_read`, draft a PREREG for the demo-priced population.
- **Resume:** `gh pr view 788`
