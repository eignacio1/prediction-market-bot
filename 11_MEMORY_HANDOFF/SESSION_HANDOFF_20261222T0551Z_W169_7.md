<!-- session-meta
task_id: W169.7
tier: STANDARD
timestamp: 2026-12-22T06:01:00Z
commit: 6b740c9
one_line_summary: W169.7 gap sweep: OPEN governance gaps 192 -> 95; PR 851 open, not merged
gg_touched: GG status tokens for 97 closures (archive)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING
gap_delta: none on pillar measures; OPEN gaps 192 -> 95 (GOVERNANCE_GAP_LOG.md)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

# W169.7 handoff (gap sweep, PLUMBING)

**OPEN 192 -> 95.** Target was under 100.

| Class | Closed |
|---|---|
| CLOSED-AS-ARTIFACT | 47 |
| RESOLVED (already fixed, shown on main) | 35 |
| CLOSED-AS-SUPERSEDED | 11 |
| CLOSED-AS-DUPLICATE | 4 |
| Quick-fixed in this block | 0 (CORRECTION: none this run) |

Severity, titles and bodies untouched. Audit list of every ARTIFACT / SUPERSEDED closure with its reason:
end of `12_EXPLORATORY/gap_sweep/progress.md`. Verdicts came from 8 read-only subagents, applied by one writer.

The safety line arrived after six batches: 25 closures were reopened, GG-257 relabelled RESOLVED.

## Look at these first
- **GG-2084:** `forward_test.py:157-171` scores strike N as "> N" while live is ">= N". It touches frozen EXP-045 (look 1 2027-01-12). GG-2018 and GG-2152 closed as duplicates of it.
- **GG-2079:** `router.py:194` a kept filter split re-arms a NO_BET leaf, on live demo arms.

## Remaining 95, by blocker
**HIGH, block 169.6's (not this block) plus excluded 2166:** 004 312 333 1010 2014 2046 2049 2054 2073 2166

**Held only by the safety line** (not claimed consequential-now; closable only by a fix or code removal):
045 134 151 187 192 206 298 299 326 327 340 341 402 408 409 416 620 755 763 850 885 1063 1191 1192 1280 1281
1282 1284 1394 1395 1472 1930 2008 2075 2076 2077 2081

**Not assessed** (in no subagent slice): 2027 2029 2030

**Install / operator or window ruling:** 971 2037 2044 2066 2080
**Data:** 2058 2070
**Season:** 405
**Real work:**
- Live path and box: 749 752 990 1480 1522 1720 1773 1774 2013 2034
- Tests, looks, scoring: 404 529 675 1180 1291 1521 1750 2067 2084
- Engine and arms: 1897 2071 2078 2079 2083 2091 2155
- Jobs, feeds, docs: 275 1231 1958 2024 2038 2052 2053 2056 2059 2065 2161

## Other
- 45 idea tickets added to `ROLLING_BACKLOG.json` (status LATER, source "W169.7 / GG-xxx"), as the rule change asks.
- Triage script is `scripts/gap_sweep_triage.py`, not under `12_EXPLORATORY/` (isolation fence test).
- Seen, not touched: the session scan shows doctrine freshness RED on 13 of 13 files and the CLAUDE.md Right-now block RED.
- Box reads: none. Nothing to run or install.

## Strategic decisions
| Decision | Reference |
|---|---|
| Operator safety line on the gap rule, verbatim | DECISION_LOG 2026-12-22 |

**One thing pending:** merge PR #851 (T-1753; the block said PR then end). Merging main can restart t4-mlb (GG-432).
**Resume:** `gh pr view 851`
