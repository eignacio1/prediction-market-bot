# /status — Quick Project Status Check

**Last reviewed:** 2026-12-22 (W172.8 hygiene: review line moved out of the report shape; sitrep pointers corrected). Previously 2026-12-04 (SW-10 doctrine review: consistent with DOCTRINE.md; audited). Previously 2026-11-24 (SW-9)

Read the RUNNING SITREP in `04_EXECUTION/ACTIVE_QUEUE.md`, the NOW section under it, and the "Where we are" box of
`11_MEMORY_HANDOFF/MEMORY_BANK.md`. Run `.claude/hooks/governance_scan.sh` for live counts. Then report, in this shape and no longer:

**BOTTOM LINE:** one sentence — how many cells are wired end to end through the multi-arm tree (D6), and which arm is winning where, net after costs? (DOCTRINE.md; "does the model beat the market" is not the question, ADR-0077)

**DISTANCE TO OPTIMUM** (CLAUDE.md § "What winning looks like"): BREADTH · DEPTH · EXECUTION · PROOF — one line each with the
headline measure's value and what moved since the last wave close, from the DISTANCE TO OPTIMUM table in the sitrep.
**IN FLIGHT:** the current wave's blocks and their status (queue NOW table).
**HEALTH:** governance-scan headline — OPEN gaps (+ parity), SILENT ARMS, any kill-switch proximity.
**NEXT DATES:** the sitrep calendar's next two entries.
**OPERATOR'S OPEN CALLS:** from "Your open calls" / "Needs your decision".

Every figure must come from a file or command you just read, with its date. (Previous body, which read May-2026 files and
asked for NBA-era band fields: `11_MEMORY_HANDOFF/STATUS_COMMAND_SNAPSHOT_2026-05-31.md`.)
