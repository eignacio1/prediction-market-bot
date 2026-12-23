# W174.6 hygiene: every scaffolding folder up to date (2026-12-23)

*PLUMBING (operator 12-23). Methods M11, M10, M13, M14. No frozen test or scorer touched, nothing deleted, ADRs not edited.*

## Expert sheet
- Discipline: records and controls audit (M11), with repo security (M13).
- Terms: true = matches code or a dated source today; wrong = contradicts one; superseded = a named newer record replaces it; history = a dated record that should not change.
- Method: trace each live claim to code, registry or a dated record. Rejected: age-based re-dating (a date is not a check).
- Evidence standard: a second person finds the same source from the line (M10).
- Reference class: a small desk's go-live file (`G6_GATE_CHECKLIST.md`); public repos with deploy access.
- Failures likely here: checklist signed from documents, not the running system; two pages that disagree unranked; a date refreshed unchecked.
- Data: repo and git history. Lack: box readback (none taken). Proxy: committed `BOX_TASKS/results/`.
- Web: one search ([Ideagen document control](https://www.ideagen.com/thought-leadership/blog/document-control-best-practices-for-audit-readiness): log the review even when nothing changed). Nothing better than M11.
