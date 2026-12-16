# Operator digest — W157.2 (2026-12-09)

**Pillar moved:** EXECUTION (built, not yet measuring).

Our demo orders have been priced off Kalshi's real market, then sent to the separate demo exchange. That mismatch is why fills dried up and why the execution numbers can't be trusted yet.

I built the fix and left it switched off. Turned on, orders price off the demo book itself. If a demo book is empty, the order is skipped and counted, and it never falls back to the real market. While it's off, nothing changes: Look 3 on 12-15 reads exactly the orders it was set up to read.

**Your call, by name, after Look 3:** turn on `DEMO_BOOK_PRICING`. The risk is that thin demo books turn many orders into skips. A one-page explainer is in `12_EXPLORATORY/demo_pricing/DECISION_DEMO_PRICING.md`.

Not checked: whether the real demo venue returns prices in the shape the code expects, and nothing was run on the box. Still zero real money at risk.
