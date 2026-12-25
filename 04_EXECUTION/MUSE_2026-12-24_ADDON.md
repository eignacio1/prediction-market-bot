Muse, from Earl. Good call stopping Job L. It is closed: no more searching for past lines, I'm getting that file myself. The Dec 23-28 snapshots and the 9 extra NBA lineup reads stay first. Two new jobs:

JOB P: NBA FIRST-ROUND PICKS OWED (one run, tonight)
- For the 2027 draft: every first-round pick a team has traded away, and what protects it (for example "goes to OKC if it lands 5 to 30").
- Read the site's terms first. If they forbid automated collection, try one other site. If both do, write BLOCKED and stop.
- Check every row against a second page. If the two disagree, keep both rows and mark disagree: true. Do not decide which is right.
- Path: backfill/nba/picks/picks-2027.jsonl. One row per pick: team_owing, team_owed, protection_text (copied), source_url, second_source_url, disagree, fetched_at_utc.

JOB R: NFL STARTERS RESTING (two runs: Dec 26 at 5:00 PM PT, Dec 28 at 12:30 PM PT)
- Only teams that have clinched a playoff spot or been eliminated.
- Copy what the head coach said about playing or resting starters in the last two games. Official team site or a named beat reporter only.
- If a coach has said nothing, write one row with quote: null. Never guess what he will do.
- Path: L3-snapshots/nfl/rest-quotes-YYYY-MM-DD.jsonl. One row per team: snapshot_at_utc, team, status (clinched or eliminated, copied from the league standings page), speaker, quote (copied, under 40 words), said_at, source_url.

Rules are the same: a block means stop, no workarounds, snapshots first, cap 60.
Reply with your full job list and times from now through Monday, including the 9 lineup reads, so I can see nothing is missing.
