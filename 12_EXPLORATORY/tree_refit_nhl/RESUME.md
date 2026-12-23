# W173.2 parked (12-22 22:20 PT). No real outcome has been joined to any price.
Committed: SPEC, amendment 1 (all judge games for the overs test), expert sheet and review fixes. Code committed as work in progress.
Not pushed: the block's one push is still unused.
State: main pull stopped near its cap (about 400 games in cache/candles/, gitignored). Extra judge-game pull not started.

Resume, from this folder, with S="<main project>/exp_output/NHL_EVENTS":
1. `python3 -u pull.py "$S" >> cache/pull.log 2>&1`      (resumes from cache, ends at cap 3550, a few minutes)
2. `python3 -u pull_extra.py "$S" > cache/pull_extra.log 2>&1`   (cap 1,800, about 25 minutes)
3. `python3 analyze.py "$S" prices` and put the price-only detectable effect in the result BEFORE step 4.
4. `python3 analyze.py "$S" overs`, then `... tree`. One judge look each; no method change after.
5. RESULT_W173_2.md, DESK row in HYPOTHESIS_DOCTRINE.md and research_desk/theses.toml, merge origin/main, prepush_check, one push, PR, /session-end.
Report: judge games are 523 (the block says about 650); all have a total market. Calls outside the counters: about 8.
Order-book size: unmeasured (no open NHL total or goal books until 12-26; book.py is the tool).
