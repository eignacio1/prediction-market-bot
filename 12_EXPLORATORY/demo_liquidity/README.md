# demo_liquidity (W155.1, GG-2073)

Reader: `scripts/demo_liquidity_read.py` (box task `demo_liquidity_read`, read-only, built, NOT yet run: TO RUN).
Counts only: no settlement, outcome or P&L (COMMON_RULES_W155 rule 3). Production numbers are counterfactual (GG-527).

Why this exists: W154.1 showed the demo fills were our orders TAKING resting demo orders, and demo flow at our prices went to ~0 by 12-02.
This reader separates three causes: production-priced crossing, venue-wide withdrawal, we depleted it. See the script docstring for what each
predicts, and GG-2073 for the result once the read is run.

Venue rule (the defect this block fixed): `KalshiMarketClient._get(..., authenticated=False)` goes to PRODUCTION (T-114); `authenticated=True`
goes to the demo base URL. Anything that measures the demo venue must pass `authenticated=True`.
