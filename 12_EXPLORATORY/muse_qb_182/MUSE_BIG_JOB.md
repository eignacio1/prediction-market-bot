Muse, from Earl. This is the biggest job I've given you, and it's a test of what your new processing can do. The file MUSE_QB_ROWS.csv is attached: 591 NFL starts, 2016 to now, where a team is said to have started a different quarterback than in its last game.

**The question for every row: what is the earliest day you can show the public knew this man would start?**

Some rows are wrong on purpose: the man named did not start that game. Finding those is part of the test. A row that says NOT_FOUND is a good answer. A guess is the only bad one.

## Order of work
Your snapshots always come first. Never start a run within 45 minutes of one. If one comes due while you work, save and pause. One part = one run (Part B and Part C = one run per season).

| Part | Rows | When |
|---|---|---|
| A. Proof | 20 rows marked A | now |
| B. Recent seasons | 288 rows marked B: 2026, 2025, 2024, 2023, 2022, in that order | right after A passes its gate |
| S. Second read | the rows from A and B that Step 5 names, about 40 | after B |
| C. Older seasons | 283 rows marked C: 2021 back to 2016 | after the reset on Dec 28, 8:50 PM PT |
| T. Exact times | only rows Step 6 names | after C |

Work through them without waiting for me. Stop only for a gate or a rule below.

## The columns you get
id, part, season, week, game_date, kickoff_et, team, opponent, team_last_game_date, qb_before (started the last game), qb_claimed (said to have started this one).

## Sources
- Use Wikipedia PLAYER pages: https://en.wikipedia.org/wiki/Drew_Lock. Team season pages do not have this, I checked. Open the page of qb_claimed first, then qb_before if you need it.
- One player's page answers many rows. Sort each part by player, open each page once, and answer all his rows from it.
- Do NOT open NFL.com, team sites, ESPN or any news site for this job. Their terms don't allow collecting. You only copy the title, publisher and date that Wikipedia's footnote already shows.
- If a name opens a list of people or a different person, use the page for the NFL quarterback, for example https://en.wikipedia.org/wiki/Matt_Moore_(American_football). Redirects are fine. Jr., II, III and short names are the same man (Mitch = Mitchell Trubisky).
- Read long pages to the end. The footnotes with the dates are at the bottom.
- If Wikipedia blocks you or fails twice, stop and tell me.

## Steps, in order, for each row
**Step 1. Find the game.** On qb_claimed's page, find the season and the sentence about this game. Match the opponent AND the week or date. A sentence about another game does not count.

**Step 2. Did he start it?** Pick one verdict:
- CONFIRMED: the page says he started this game or was named the starter for it.
- CLAIM_WRONG: a page says somebody else started this game, or that he came in off the bench in it, was out that week, or made his first start for this team later.
- NOT_FOUND: the pages don't say. Before you write this, open qb_before's page and look for this game there too.
- NOT_REACHED: you ran out of pages before you looked.
He started if he took the first snap, even if he left early. Coming in later is not a start.

**Step 3. Get the date (CONFIRMED and NOT_FOUND rows).** Use the first of these that works. For a NOT_FOUND row go straight to number 3:
1. The sentence itself gives the day he was named, or the day the other man was ruled out. date_basis = body_text.
2. The footnote is an article whose TITLE says he will start, or that the other man is out, benched or resting. Use the article's date. date_basis = citation_date.
3. One web search: "[qb_claimed] to start [opponent] [month year]". If a result's title says he will start, or that the other man is ruled out or benched for this game, AND its date shows in the list or inside the link (like /2025/09/27/), use it. Don't open it. date_basis = search_result, page_url = that result's link. For a NOT_FOUND row, this changes the verdict to CONFIRMED. If a title says another man will start this game, change it to CLAIM_WRONG and put that man in who_started.
4. None of these: first_date = null, date_basis = none.

Check the date you found:
- An article about the finished game (a score, a win, a loss) never counts, whatever its date.
- first_date must be on or after team_last_game_date and on or before game_date. If it isn't, use null.
- If the only date you have is game_date, do the one search in number 3 and use an earlier date if a title shows one. If it is still game_date, set same_day = true.
- If the sentence and the footnote give different days, use the earlier one and set dates_conflict = true.

**Step 4. Copy, don't interpret.**
- quote: the exact sentence or title you used, 25 words at most. Every CONFIRMED and CLAIM_WRONG row needs one, even without a date. No quote, no date.
- reason: one word from this list, only if the source says it: injury, illness, benched, returned, rested, suspended, traded, other, not_stated. It is why the change happened. "returned" = the usual starter came back. Use not_stated when the source gives none, never null.

## What to write
Folder: backfill/nfl/qb-changes/. Files: part-a.jsonl, part-b-2026.jsonl and so on, part-c-2021.jsonl and so on. One JSON object per line, one line per id, every id in the part, every key every time:

{"id":"Q000","verdict":"CONFIRMED","who_started":"Mac Jones","first_date":"2025-09-12","date_basis":"body_text","same_day":false,"reason":"injury","quote":"On September 12, Purdy was ruled out and Jones was named the starter","cite_title":"49ers QB Brock Purdy ruled out; Mac Jones to start vs. Saints","cite_publisher":"ESPN","cite_date":"2025-09-12","page_url":"https://en.wikipedia.org/wiki/Mac_Jones","dates_conflict":false,"fetched_at_utc":"2026-12-26T01:10:00Z"}

- who_started: the name the page gives. null if NOT_FOUND.
- first_date, quote, cite_title, cite_publisher, cite_date, page_url: null when you have none. same_day and dates_conflict are always true or false.
- The example only shows the shape. Don't copy its values.

## Check your own file before you save it
Count these, fix what fails, and put the counts in STATUS.md:
1. Lines = rows in that part, and no id twice.
2. Every first_date has a quote, and falls between team_last_game_date and game_date.
3. At the end, every CLAIM_WRONG, NOT_FOUND and NOT_REACHED row has first_date null.
4. No quote is over 25 words.

## Gate after Part A
Count the CONFIRMED rows that have a first_date.
- 8 or more of the 20: go on to Part B.
- Fewer than 8: stop, and tell me what was missing. Don't try another site.

**Step 5. Second read (Part S).** Take every row in A and B whose id number divides by 8 (Q008, Q016, Q024 and so on), every one of them. Do them again from Step 1 in a new run, WITHOUT opening your first files. Save as second-read.jsonl. Then compare, and list every id that differs in STATUS.md. Don't change the first files. I decide who is right.

**Step 6. Exact times (Part T, the hard one).** Only for rows that are CONFIRMED and either same_day = true or first_date = null.
- Use Wikipedia's official API, which is made for programs: https://en.wikipedia.org/w/api.php (action=query, prop=revisions). Read its usage rules first and follow them. One request at a time, with a pause between. If it says Too Many Requests, wait as long as it says and try once more. If it fails again, stop Part T.
- Find the first edit to qb_claimed's page, between team_last_game_date and kickoff, whose text says he will start this game.
- Save edit-times.jsonl: id, edit_time_utc, revision_id, words_added (25 words at most), fetched_at_utc. No such edit: edit_time_utc = null.
- An edit made after kickoff never counts. Try 5 rows first. If you can't reach the API, stop Part T and tell me.

## Limits
- Pages plus searches: 60 for A, 130 for each season in B, 80 for S, 125 for each season in C, 200 for T. Open every qb_claimed page first, then qb_before pages, then do the searches. At the limit, write NOT_REACHED for rows you did not look at, save, and move on.
- This job doesn't count toward the 60-run cap. If any snapshot is skipped or late, stop this job until the reset and tell me.
- Never put any of this in L3-snapshots. Never change an earlier file.

## Reply
Now: say "started", with the time of your next snapshot. After Part A and after each season, send me six numbers only: rows, CONFIRMED, CLAIM_WRONG, NOT_FOUND, NOT_REACHED, rows with a date. Then keep going.
