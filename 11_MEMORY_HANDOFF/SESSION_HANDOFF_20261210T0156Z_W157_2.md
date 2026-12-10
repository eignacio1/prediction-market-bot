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

## What changed
- `kalshi_client.py`: new `get_demo_market_book` (signed GET on the order host; refuses unless BOT_ENV resolves to the demo host; no fallback; returns `(False, {"error"})` on failure). Parsing moved into one shared `_book_from_market`, so both getters parse identically. `get_market_book` is unchanged in behaviour and still unauthenticated (the W156.5 pinned test passes).
- `demo_fill_policy.py`: switch **`DEMO_BOOK_PRICING`**, ON only for the exact value `demo_book` (`book_pricing_on()`, override file beats env like every switch here). `decide` reads the demo getter when ON. New skip reasons: `demo_book_read_failed`, `demo_book_empty` (a side with no price, or a reported size of 0). Meta gains `book_source: "demo"` only when ON.
- `arm_orders.py` (outside 157.2's listed files, one conditional line, flagged): `submit_context` copies `book_source` into `book_at_submit` only when present, so ON rows are tagged and OFF rows keep their exact keys. Props rows use the same function.
- `props_arm_orders.py` is **not edited**: it prices through `pol.decide`, so the one switch covers it.
- `12_EXPLORATORY/demo_pricing/DECISION_DEMO_PRICING.md`: the one page for Earl.
- Tests: `tests/test_w157_2_demo_book_pricing.py` (32). 438 pass across demo_fill_policy, kalshi_client, props, arm_orders, placement, running_inventory and the GG-2073 readers.

## Golden tests (OFF is byte-identical)
- Five `decide` cases (YES/NO submit, one-sided, crossed, read failed) compared to values **produced by the git-HEAD `decide`**, float noise included; the demo getter is asserted never called.
- Real client with `_get` replaced: OFF `get_market_book` calls `_get("/markets/T")` with `authenticated=False` and parses to the same dict.
- Props path: OFF row prices the production touch (0.69), ON prices the demo bid (0.64) and carries `book_source`; ON with an empty or failed demo book places nothing and never reads production.

## Same-defect sweep (Hard Rule 13): every order path that reads a book
| Path | Where | Reads a book via | Behind the switch? |
|---|---|---|---|
| Router arm orders | `arm_orders.py:323` | `pol.decide` | YES |
| NBA prop orders | `props_arm_orders.py:264` | `pol.decide` | YES |
| Shadow flat-stake orders | `shadow_flat_stake.py:113` | `pol.decide` | YES |
| Paper-trader demo orders | `paper_trader.py:717` | `_fill_policy.decide` | YES |
| Earned-leaf taker, placement rules | `arm_orders.py` (`elt.plan`, `plc.place*`) | `dec.meta` bid/ask | YES (inherit the book `decide` read) |
| Ride-board orders | `ride_orders.py:150,161` | price = `d["yes_ask"]` / `d["yes_bid"]` of the router row, from the production board snapshot (`run_ride_board.py:118`); no getter call | **NO.** Not an unauthenticated getter call; it crosses the production ask at order time. Its own switch (`RIDE`) is not in demo_fill.env. Needs its own decision: re-price at submit from the demo book. Not done. |
| Cancel canary | `w65_2_cancel_canary.py:82` | fixed 0.01 price, no book | n/a |
| Reads that are not pricing a demo order | `paper_trader.py:389` (production `status`, paper), `arm_orders_read.py:190`, `demo_fill_forward_report.py:235,243`, `demo_fill_timing_audit_collect.py:47` (production result / status, reports) | unauthenticated `_get` | NO: frozen readers or one-off; listed in GG-2073 W155.1 |

## Not verified
- That the demo `/markets/{ticker}` payload carries `yes_bid_dollars` / `yes_ask_dollars` / sizes in production's shape (same endpoint `is_listed_on_demo` already calls; fields never read). If absent, every order becomes `demo_book_empty` (fails safe).
- Anything on the box: nothing was deployed or run. CI not yet seen.
- How many demo books are non-empty today (`demo_liquidity_read` has no result).

## At flip time (window, Earl's word by name, after Look 3)
Update `scripts/props_arm_orders_read.py` `PRICE_SOURCE` (static "production" label), add the two new reasons to `scripts/arm_funnel_read.py` (until then: class "x unknown"), and file a `PREREG_DRAFT` for the demo-priced population.

## Strategic decisions this session
| Decision | Note |
|---|---|
| None | build only; switch OFF (rule 5) |

- **Resume:** `gh pr checks` on the W157.2 draft PR.
