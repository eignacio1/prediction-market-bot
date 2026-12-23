# Parked 2026-12-22 night (PT), operator closed the laptop. Resume in this worktree.
- Done: SPEC + Amendments 1-2 + expert sheet, code, tip-time check (1315/1319 matched, none after tip), origin/main merged.
- Pull stopped by hand: 2999 tickers saved in data/raw/candles.jsonl (gitignored, on disk only). Calls used ~3015 of 3,600. About 50 of the 60 pulling minutes used; `python3 -W ignore pull.py 10` resumes.
- NOT run: fit, judge. No outcome has been looked at. rows_w173_1.csv.gz on disk is from a partial pull: rebuild it.
- Next, in order: pull.py 10 -> run.py rows -> check_tips.py -> run.py fit -> commit map + rows -> run.py judge (ONE look) ->
  RESULT_W173_1.md (methods line "LIBRARY: ..."), DESK row in HYPOTHESIS_DOCTRINE.md and theses.toml, merge main, prepush, one push, PR, /session-end.
- Report as limits: rung choice can use a game after the 24 h quote; check whether the serving map's fit window overlaps the judge games.
