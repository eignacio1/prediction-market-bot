# Muse message, week of 2026-12-15 (SW-11 draft; Earl sends; Muse acts only on what Earl sends)

## Window review (not for Muse)

| Check (MUSE_MONDAY_CHECKLIST) | Finding | Source |
|---|---|---|
| Usage, measured | The 83-run plan started 12-08 05:00Z. Muse made 35 commits (about 22 runs) through 12-10 01:58Z, then **none 12-11 .. 12-14**; it resumed 12-15 (11 commits by 19:13Z), so the credit is weekly. The real budget is about 20 runs a week, not 83. HEARTBEAT still logs `usage=n/a`: Muse cannot see its own usage. | archive commits per day (gh api); HEARTBEAT.md |
| Open rulings | One: `SNAPSHOT DOWN nba-lineups` (parlae.io lineups page removed, 2026-12-09). | live STATUS.md, "For Earl's Monday message" |
| Bot consumers | Only NHL goalie snapshots reach the bot (vendored, W153.5). NBA / NHL refs have no run-time reader on the box (GG-2071). NFL inactives have no reader in src/. NHL closes duplicate the bot's own price archive. | MUSE_CONSUMERS.toml; grep src/ scripts/; 155.4 handoff |
| Supply | Unclaimed 4,152 >> 500 floor. Backfill pauses under this budget, so supply is not a constraint. | muse_check 12-08 |
| Capacity | Archive 2.14 GB (2.07 GB on 12-08) vs 4 GB. STATUS.md 343 KB. | gh api repos/…/sports-intel-archive .size; STATUS.md bytes |
| Calendar | Every snapshot job already checks the day's schedule and writes NO SLATE on dark days (Nov 30 reply, item 9), so holiday and odd-day slates are handled by the jobs. | STATUS.md Dec 1 reply |
| Not checked | Muse's live job list and times (in its reply); whether vendored NHL goalie files reach today's NHL shadow rows (box read); checklist 5 (snapshot timing vs data) and 9 (nightly check ran: the window's daily checks went unread 12-11 .. 12-14 while Earl had no usage). | — |

## Paste for Muse (one message)

> Muse, this week's plan, for **Wed 2026-12-16 00:00Z through Tue 2026-12-22 23:59Z**. Credit is the limit now. Last week's credit covered about 22 runs
> (Dec 8 05:00Z to Dec 10 02:00Z), and then nothing ran until the reset. So this week is **18 runs at most**. A run that writes NO SLATE still counts.
>
> 1. **Jobs enabled this week. Disable everything else; do not delete any job definition.**
>    - **NHL goalies snapshot:** 1 run a day, at its current time, Dec 16 through Dec 22: **7 runs**. The bot reads this one.
>    - **NFL inactives snapshot:** 1 run on each NFL game day in the window, after inactives post (your schedule check decides the days): **at most 4 runs**.
>      On a day with several kickoff windows, run once, after the last window's inactives post.
>    - **NBA refs + NHL refs:** one combined run on **Dec 16, Dec 18 and Dec 20**: **3 runs**. This is a one-week trial while the bot builds a reader;
>      next week's message keeps or drops it.
>    - **Queue backfill:** **3 runs**, on **Dec 17, Dec 19 and Dec 21**, late evening PT, one chunk each. No family is needed by a bot test this week,
>      so keep the claim order as it is.
>    - **Ticket (rulings):** **1 run**, Tue Dec 22 03:00 PT, only if "For Earl's Monday message" has an open item.
>    - **Total: 7 + 4 + 3 + 3 + 1 = 18.**
> 2. **Retired, with today's date in STATUS.md:**
>    - **NBA lineups:** the parlae.io page was removed on Dec 9. RULED: retire. In your reply, name one permitted, free replacement source if you know one;
>      do not spend a run testing it.
>    - **NHL closes:** the bot keeps its own prices.
> 3. **If credit runs short, keep in this order:** goalies, inactives, refs, queue, ticket. Drop queue first.
> 4. **Logging:** every run's HEARTBEAT line adds `run_n=<k>/18`. A run skipped for credit writes one line: the slot and `skipped=credit`.
> 5. **Everything else stands:** no file over 45 MB; never delete more than 5 files in a commit; never force-push; STATUS.md rolls weekly.
> 6. **Reply in STATUS.md with:**
>    - the enabled jobs with exact times (UTC and PT);
>    - the NFL game days you found for Dec 16-22;
>    - the two retirements;
>    - any replacement source for lineups.

## Window notes
- Strategic audit 12-15 ~14:10 PT: SEND WITH CHANGES, applied: exact dates, counts summing to 18, refs as a one-week trial, NO SLATE counts as a run, replacement-source ask, unchecked items listed.
- **The bot side changes too (Wave 159.3):** extend the vendoring that reaches the box to the refs and inactives files, but only where a named caller reads them. If a family keeps having no consumer by next Monday, drop it from Muse's plan.
- **Ask Earl:** if he can see Muse's credit % on his side, a single number each Monday replaces guessing.
- **Next Monday's message (agreed with Earl 12-15 17:18 PT):** if this week's 18 fit inside the credit, switch Muse from one-off runs to recurring jobs with a hard weekly counter: each job reads its run_n and skips once the week reaches the plan, so the schedule repeats without a weekly re-arm and still cannot overrun the credit.
