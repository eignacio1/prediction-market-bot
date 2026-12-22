# W171.5 parked 2026-12-22 (operator closing the laptop)

Done: SPEC.md (d38d816, before any outcome join); fetch.py; run.py; box file downloaded; coverage gate passed
(known leaf 100% side and total, 503 games, 294 judge); box store matches players_2026.json on 2,455 of 2,462 team-games.
No outcome has been joined and no router has been run.

Resume, from this folder:
1. `/usr/bin/python3 fetch.py candles 1500`  (resumes from data/, git-ignored; ~1,800 markets left, ~11 min of the 60 min cap)
2. `/usr/bin/python3 run.py score`           (writes result_w171_5.json)
3. RESULT_W171_5.md, the HYPOTHESIS_DOCTRINE row (H-DEPTH-NBAPOOL-1, unused when checked), DRAFT prereg only if SPEC's reading rule is met.
4. /session-end, prepush_check, merge main into branch, one push, PR. Delete this file first.

State in the result: ESPN refused this machine, so the sportsdataverse box file was used; moneyline quote is from 1-minute
candles; recorded_at is ignored (EXPLORATORY); pull coverage.
