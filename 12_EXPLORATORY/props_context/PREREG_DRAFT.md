# H-PROPS-CONTEXT-1: DRAFT (not frozen; no row exists; the window freezes it)

**Claim.** A cheap player contract pays more, net, when a key teammate is out tonight than when the team is full: the out player's usage moves to teammates and the quote does not fully carry it. Mechanism stated before any scored row; nothing in `rows.csv` could suggest it (no availability file covers it).

**Population.** Player scorer / points contracts, pre-game, mid 20c or less at the decision quote, with `mate_out` known. Pooled across sports (NFL, NBA; NHL joins if a skater availability file exists). One row per contract at its first logged decision time. Rows logged after the freeze only.

**Metric.** Settlement minus a resting price of bid+1c (capped at ask-1c, never below bid) minus the maker fee, per contract, "if filled". Fill share is reported beside it when demo fills are recorded; the metric is not execution evidence.

**Test.** `key_out` minus `full`, one-sided (greater than 0), clustered by game, alpha 0.05. One primary test.

**Sample.** 640 known rows with at least 150 in each value (80% power for 8c at sd 0.34, about 25% of rows `key_out`, design effect 1.07): about 320 games at 2 cheap rows a game. One look, at that count. NFL alone is about 270 games a season; NBA rows need their own row writer.

**Outcomes.** Supported: the window may propose it as a router split, scored per leaf on net per arm. Otherwise: hypothesis closed (H-PROPS-CONTEXT-1, parked for R&D); the leaf stays logged. Modal outcome: interval spans zero.

**Reported, not tested:** the same difference by sport; NFL cheap star and cheap underdog (repeats of earlier cuts, W175.5 candidates).
