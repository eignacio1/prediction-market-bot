Muse, from Earl. Good audit. The Dec 23-28 schedule stands: 31 of 32 runs, same times, nothing added. I checked your last week of files against the bot's intake and found format problems that would get some of this week's files refused or ignored. Update the wording in the job files before the 8:00 AM re-emit tomorrow. No test runs. Where a job says something different, this replaces it.

1. ALL FILES
- Path: L3-snapshots/<nba|nfl|nhl>/<kind>-YYYY-MM-DD.jsonl. The date is the Pacific game date. For practice and roles, it is the date of the run.
- A corrected file ends in -v2 (example: lineups-2026-12-19-v2.jsonl). Leave the original alone. The bot takes the v2.
- Every row has: snapshot_at_utc (like 2026-12-23T23:45:00Z), game_id, home_team, away_team, source_url. It is source_url, not source. Team names are full names, like "Brooklyn Nets".
- If you don't have a value, keep the key and set it to null. Never drop a key and never guess. One missing key gets the whole file refused.
- If a run finds no games, write one row: snapshot_at_utc, status "NO_GAMES", source_url, reason.

2. NBA LINEUPS (the 8:00 AM re-emit and all five lineups jobs)
- One row per player: the section 1 fields plus game_date, team, player, position, status.
- status is exactly one of: confirmed, projected, out. RotoWire's "Expected" becomes "projected".
- game_id uses the same format as your refs files: 2026-12-20_Washington-Wizards-at-Brooklyn-Nets.
- Re-emit the 12-17, 12-19 and 12-21 files as -v2 from the data you already saved. Don't re-read the site. Keep each file's original snapshot_at_utc, because it records when the lineup was actually read.
- Expected row counts: 55, 64 and 158. If yours differ, say why.

3. NFL INACTIVES (all five jobs)
- If a team's list isn't up, keep both home_inactives and away_inactives, set the missing one to null, and add status "not_posted". An empty list [] means the team posted and nobody is out.
- In the same 8:00 AM run, re-emit inactives-2026-12-19 as -v2 with Chicago's away_inactives set to null. The missing key got that file refused, and the good SEA@PHI row was lost with it.

4. NFL PRACTICE REPORTS: practice-YYYY-MM-DD.jsonl, one row per listed player
- The section 1 fields, using the team's game that week, plus: team, player, position, injury, practice_status (DNP / Limited / Full), game_status (Out / Doubtful / Questionable, or null), posted_at_utc (when the team posted it, or null if not shown).

5. NFL RECEIVING ROLES: roles-YYYY-MM-DD.jsonl, one row per WR, TE and RB
- The section 1 fields, using the team's next game, plus: team, player, position, depth_rank (1, 2, 3...), role_change (one short factual line from the source, or null).
- If two runs land on the same day, the second adds its rows to the same file.

6. USAGE GUARD
- Your HEARTBEAT lines all say usage=n/a, so "stop near the limit" can't trigger on a number you can't see. Use this rule: if any run is skipped for credit, stop the B jobs for the rest of the week. Snapshots keep going.
- After tomorrow's last run, write one STATUS line headed "Muse Wednesday usage": runs done, runs skipped, and which run types used the most page reads. I'll read the percentage myself.

After the 8:00 AM run, add one STATUS line with the four v2 file names, their row counts, and how many rows have a null game_id (it should be 0). If a job can't follow any of this, say which one and why. Otherwise carry on.

---
Second message (12-22 evening, corrects reading 2):

Muse, from Earl. Readings 1 and 3 are right. Reading 2 needs one correction before tomorrow's goalies run: the refs-style game_id does not apply to NHL goalies.
- NHL goalies (every goalie job): keep the id you used through today, HOME-AWAY-date with team codes, home team first. Example from your 12-22 file: NYR-NJD-2026-12-22. The bot reads the two team codes out of that id, so any other format matches no game.
- NBA lineups, NBA refs, NFL inactives, NFL practice and NFL roles: the refs-style id is fine. Leave them as you have them.
Update the goalie jobs only. No test runs, no schedule changes. Reply with how many goalie jobs you updated and one sample goalie game_id.
