# W171.4 parked 2026-12-22 (operator closing laptop). NOT finished

**Done:** SPEC.md committed before any score; `run.py` run once on the judge set; `results.json`.
**Headline (not yet written up):** nothing survives the bar. Primary view: 17 cells tested, 0 pass BH at q 0.10.
Side view 2h+30m: KXNBATEAMTOTAL tt_cross passes BH but has no qualifying trades, so it fails too. Do not rerun or retune.

**Left:**
1. Hand read, 40 trades: `run.hand(cell)` (slow, rebuilds each call). The SPEC rule picks `KXNBAPRA|pra_parts` (14 trades) as best
   and `KXNFLPASSYDS|ladder` (1 trade) as worst, too few to read 40. Plan: read `KXNBAAST|ladder` and `KXNFLREC|ladder`
   (best / worst with >= 20 trades), and label it a deviation from SPEC.
2. RESULT_W171_4.md (first line: nothing survives; "hypothesis closed (T3 on this family, parked for R&D)"); say steals and most
   thin player-prop rows went unfilled for lack of liquid neighbours; MLB has no judge set.
3. DESK row in HYPOTHESIS_DOCTRINE II.10; prepush_check; push once; PR; /session-end.
   Flag at close: CLAUDE.md Right-now block and doctrine freshness are RED in the session scan (outside this block).
