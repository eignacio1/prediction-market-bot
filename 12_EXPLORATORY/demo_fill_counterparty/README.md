# demo_fill_counterparty (W154.1)

Reader: `scripts/demo_fill_counterparty_read.py` (box task `demo_fill_counterparty_read`, read-only, counts only). No fetch cache: the box
task prints its tables and writes nothing; results land in `04_EXECUTION/BOX_TASKS/results/`.

Method note that matters: the client's unauthenticated GET goes to PRODUCTION, authenticated GET to the DEMO base. `fill_cause.py` used the
unauthenticated path for `/markets/trades`, so its tape was production (GG-2073). This reader uses `authenticated=True` for the demo tape and a
separately named production getter for the labelled counterfactual sample (GG-527: no E1-E3 or H-EXEC-4 row).

What the public API cannot give: the counterparty's identity. The reader separates what can be separated: our own crossing orders and paired fills,
other (non-arm) orders on the same account, then "a print at our price with no own-order signature" (demo market maker and real flow are
indistinguishable there).
