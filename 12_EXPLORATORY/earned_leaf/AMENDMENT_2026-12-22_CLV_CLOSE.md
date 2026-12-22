# Amendment to PREREG_DECAY_WATCH_W146_1, section 2 (closing-line value)

**Dated:** 2026-12-22, SW-12. **Approved:** operator 2026-12-22 14:25 PT ("Proceed with recommendations for those tactical matters that require
operating decisions"), on the window's recommendation (first asked by W147.3, 2026-12-05). The frozen file is not edited.

**Was:** the close is the ticker's last shadow row. W147.3 found that can never be measured for this leaf.
**Now:** the close is the last price-archive mid after the row and before kickoff for the same ticker (`quant/closing_line.py`, W147.3: covers 95.7% of rows). NO side = 1 - mid. The archive
polls about every 20 minutes, so it is the last poll before kickoff, not the exact close; a row with no archived mid scores nothing and is counted.

**Unchanged:** the population, the e-process, both watches, the alarm level, capacity, and section 2's status: closing-line value is descriptive, triggers
nothing and is never an alarm. It applies to every read after this date.
