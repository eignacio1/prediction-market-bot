# ADR-0079: Ledger rotation — monthly segments plus an index, so no reader's input grows forever

**Status:** PROPOSED 2026-11-30 (W134.2, design only; implementation is a later wave and needs its own block)
**Date:** 2026-11-30 **Last reviewed:** 2026-11-30 **Pillar:** PLUMBING **Decisions logged:** false
**Relation:** follows GG-2014 (box memory exhaustion, 35 OOM kills a day). Supersedes nothing. Touches no frozen pre-registration and no
ledger schema.

## Context
Append-only JSONL ledgers grow without bound and most readers load them whole (`read_text().splitlines()`, `json.load`). Memory use per
read is proportional to ledger age, so every reader gets slower and larger every day, and one of them will be the next OOM kill.
Sizes read fresh on the box in W134.1: `logs/arm_orders/orders.jsonl` about 190 MB, `logs/demo_fill_policy.jsonl` about 114 MB, plus the
NBA/NFL/NHL/MLB PREGAME_SHADOW cell files (unmeasured in this block: **unverified**).
W134.2 added `tests/test_no_whole_file_ledger_reads.py`. Its allowlist (`tests/ledger_read_allowlist.txt`, 104 entries / 159 reads in
88 files at the time of writing) is the exact reader inventory this ADR migrates. The allowlist may only shrink.

## Decision
1. **Segments.** A ledger `X.jsonl` becomes a directory-less family: the live segment `X.jsonl` (current UTC month, append target) and
   closed segments `X.YYYY-MM.jsonl`. A segment is closed once, by renaming, after its month ends plus a 24 h grace for late writers.
   A closed segment is immutable (append-only audit, C6); it is never rewritten, compacted or deleted by this scheme.
2. **Index.** `X.index.json` lists, per segment: file name, first and last row timestamp, row count, byte size, sha256 of the closed
   file. Written atomically (tmp + rename) at close. The index is derived data: losing it is repairable by a scan, never a data loss.
3. **One reader library.** `scripts/lib/ledger_segments.py` (new, later wave) exposes `iter_rows(ledger, since=None, until=None)`,
   a streaming generator that opens only the segments the window touches, one line at a time. No reader calls `read_text` on a ledger.
4. **Writers do not change shape.** They keep appending one line to `X.jsonl`; only the rotation job (one cron, owned in
   RUNTIME_REGISTRY with a declared `peak_mb`, per W134.2) closes segments. Writers that cache the path across a month boundary reopen
   per write (already the case for `open(..., "a")` call sites; verified per writer in the migration wave, **not verified here**).
5. **Whole-history readers stay possible but streamed.** A look-back over all months iterates segments in order; memory stays flat.
6. **Cutover is by copy-verify-switch.** The existing monolith is split into segments by row timestamp into a new location, row counts
   and a sha256 over the concatenation are compared to the original, then readers switch, and only then is the monolith moved aside
   (kept, not deleted, until the operator says).

## Migration order (smallest blast radius first; each step is its own PR, green CI, box tasks read-only until the install is approved)
1. Build `ledger_segments.py` with tests (streaming, window selection, torn last line, missing index rebuild). No ledger touched.
2. Migrate **readers** of `logs/demo_fill_policy.jsonl` (about 114 MB) to `iter_rows` while it is still one file (the library treats a
   lone `X.jsonl` as one live segment). Readers: `scripts/demo_fill_forward_report.py`, `fill_cause_read.py`, `markout_book_proof_read.py`,
   `demo_fill_markout_collector.py`, `demo_fill_timing_audit_collect.py`, `build_picks_sheet.py`, `web_dashboard.py`,
   `src/.../c5_execution/placement/fill_cause.py`, `src/.../pregame_shadow/demo_fill_stall.py`. Each removal shrinks the allowlist.
3. Same for `logs/arm_orders/orders.jsonl` (about 190 MB). Readers: `arm_orders_read.py`, `d6_read.py`, `d6_trace_read.py`,
   `placement_fill_read.py`, `fill_join_read.py`, `candidate_arms_read.py`, `capacity_read.py`, `router_error_read.py`,
   `state_of_the_bot.py`, `props_arm_orders_read.py`, `run_props_arm_orders.py::recent_rows`, and src:
   `c4_risk_engine/exposure_gate.py`, `c5_execution/placement/join.py`, `shadow_flat_stake.py`, `decision_trees/arm_orders.py`,
   `placement_v2.py`, `props_arm_orders.py`. The src readers (exposure gate, placement) are on the order path: change them last, behind
   a read-equivalence test against the monolith.
4. PREGAME_SHADOW cell files and the settle scripts (`run_*_pregame_shadow_settle.py`, `run_pregame_shadow_settle.py`,
   `run_nba_engine_props_shadow.py`, `calibration_engine.py::load_manifest`). Settlers need whole-season joins, so they stream.
5. Install the rotation job (an `*_install` box task, operator approves that exact task by name), starting with the demo fill policy
   ledger, then arm orders, then the rest. Cutover per item 6 above.
6. Remaining allowlist entries (one-off read scripts) migrate or are deleted as part of normal work; the allowlist reaching zero ends
   the program.

## Consequences
- Reader memory is bounded by one segment (about a month) or by streaming, not by ledger age.
- The allowlist is the progress meter: this ADR is done when `tests/ledger_read_allowlist.txt` has no entries.
- New cost: a rotation cron (a new RUNTIME_REGISTRY entry, `surface_delta` +1 at install time, installed only on green health and with
  the W134.2 install memory gate).
- Risks: a reader that globs `logs/*.jsonl` would see segments as extra ledgers (the migration wave greps for globs, Hard Rule 13);
  a writer holding a long-lived file handle across rotation (checked per writer); the heuristic scanner has blind spots (reads via
  helper functions in another module that do not name the path), so the allowlist is a floor on the inventory, not a proof.
- Alternatives rejected: gzip-in-place (readers still decompress whole files); SQLite (a new store with its own failure modes and a
  rewrite of every writer); tail-only readers (wrong for settlers and look-backs that need full history).

## Not decided here
Retention beyond the box disk (cold archive of segments older than N months) and any change to ledger row schemas.
