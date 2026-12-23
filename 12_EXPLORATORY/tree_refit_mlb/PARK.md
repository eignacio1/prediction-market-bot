# W173.3 parked 2026-12-22 ~22:20 (operator closing the laptop)
**State:** no fit, no judge look, no result. SPEC, Amendments 1-2 and expert sheet committed. Both pulls stopped by hand; `_raw/` is on disk, not in git.
**Main pull:** 2,651 of 3,600 calls used; resumes from where it stopped. **Extra pull (Amendment 1):** not started.
**Resume, from this folder (V = a Python 3.11 with pandas, pyarrow, numpy, scipy; system 3.9 fails in money.fee):**
1. `python3 pull.py _raw > _raw/pull.log 2>&1`  then  `python3 pull.py _raw extra > _raw/pull_extra.log 2>&1` (about 45 min together)
2. `V run.py build _raw` (settle_disagree must be 0), `V run.py fit`, commit the frozen files, `V run.py judge` once.
3. 2027 list, RESULT_W173_3.md, DESK row (HYPOTHESIS_DOCTRINE.md and theses.toml), /session-end.
**For the handoff:** add-in 1 disclosure: a code test joined real results to prices in a scratch file, outcomes shuffled before computing; the settlement
check printed ticker, result and box score for ten contracts; no price-move number was shown. LIBRARY line still to write.
