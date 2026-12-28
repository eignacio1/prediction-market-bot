Muse, from Earl. Good catch on CBS. Jobs H and M are cancelled. Keep the quarterback job (Job C) running exactly as it is. This replaces H and M, starts now, and runs side by side with Job C. The file MUSE_NHL_ROWS.csv is attached.

STOP the daily NHL injuries read (8:45 AM). It uses the same CBS page, so the same terms cover it. Leave the old files where they are. Every other daily job stays.

JOB N: WHEN DID THE PUBLIC KNOW A HOCKEY PLAYER WAS OUT?
Each row is a top skater who is said to have missed the game on "game_claimed_missed". For every row: what is the earliest day you can show the public knew he would miss it? Some rows are wrong on purpose: he played that night. NOT_FOUND is a good answer. A guess is the only bad one.

Source: Wikipedia player pages only, same as the quarterback job. Do not open NHL.com, team sites, ESPN, CBS or any news site. Copy only the title, publisher and date Wikipedia's footnote shows. One page answers all of a player's rows, so sort by player and open each page once. If a name opens the wrong person, use the hockey player's page.

For each row:
1. On his page, find that season and the sentence about this injury or absence. It must fit last_played and game_claimed_missed. Another injury does not count.
2. Verdict: CONFIRMED (the page says he was hurt, ill, suspended or away then), CLAIM_WRONG (the page shows he played that game), NOT_FOUND (the page does not say), NOT_REACHED (you ran out of pages).
3. first_date: the earliest date shown for the news, from last_played up to game_claimed_missed. If the only date is later, leave it null and put that date in later_date.
4. Copy: quote (25 words at most), reason (injury, illness, suspended, personal, rested, other, not_stated), body_part as written, expected_time_out as written ("four to six weeks"), return_date if the page gives it.

Folder: backfill/nhl/absences/. Files: part-a.jsonl, then part-b-2025-26.jsonl, part-b-2024-25.jsonl, part-b-2023-24.jsonl, part-b-2022-23.jsonl. One line per id, every key every time:
id, verdict, first_date, later_date, reason, body_part, expected_time_out, return_date, quote, cite_title, cite_publisher, cite_date, page_url, fetched_at_utc.

Order: Part A first (20 rows). If 8 or more are CONFIRMED with a first_date, go straight on to Part B, newest season first. If fewer than 8, stop and tell me what was missing.
Page limits: 40 for Part A, 200 for each season. At the limit write NOT_REACHED and move on.
Then a second read of every row whose number divides by 8, without opening your first files: second-read.jsonl. List every id that differs.

JOB G (past goalies): only if Daily Faceoff's own terms allow it. If they do not, write BLOCKED with the sentence, as you did for CBS.

ONE CHECK, no collecting: read the terms of the pages you use every day (RotoWire, Daily Faceoff, the referee page, NFL team sites). In STATUS.md write one line each: allowed, forbidden (with the sentence) or not stated. Do not stop those jobs yourself. I decide.

Everything else in my last message stands: snapshots first, and 900 pages for the big jobs by Thursday 6:00 PM, then send me your page count. After Part A and each season send six numbers: rows, CONFIRMED, CLAIM_WRONG, NOT_FOUND, NOT_REACHED, rows with a first_date. Say "started" now.
