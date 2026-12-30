# Server backup to the private repo: ready, NOT INSTALLED

2026-12-30, GG-2197, PLUMBING. Install name for the operator's yes: **`server_backup_install`**. Replaces the design note in
`12_EXPLORATORY/second_copy_184/SERVER_TO_GITHUB_DESIGN.md` where they differ (nightly and incremental, not weekly and whole).

## What it does
1. Twice a night (05:23Z and 10:23Z) GitHub starts a job in the PRIVATE repo `eignacio1/prediction-market-data`. The second start stops at once if the first one finished.
2. It connects to the server with a key that can only run `server_backup.py serve`: a read-only reader with two answers, "list" and "send". Any other command is ignored. The server holds no GitHub credential.
3. Only new bytes are sent. The server proves the old part of a file is unchanged (sha256); if it was rewritten, the whole file is sent and the earlier version stays in the uploads.
4. The job uploads, downloads the upload again, compares every byte's sha256, and only then writes it into the index (`server_backup/files.jsonl`).
5. On Sundays, and after the first run, it restores the arm order log and two other files from the uploads alone and compares them with what the server sent.
6. **Alarm:** the health scan reads `last_good.json`. It is red when the last complete backup is over 48 hours old, the last good restore is over 9 days old, or a file was skipped. A failed job also emails the repo owner.

The server is read only from 8 PM to 8 AM Pacific. Both ends check the clock; near 8 AM the job stops and goes on the next night.
What is copied is `ledger_copy.py`'s rule: never secrets, and never anything sealed: any folder or file with "settled" or "sealed" anywhere in its
name (`is_sealed`, the one rule, also used by the Mac data tool). Every run prints how many files it held back and the sealed folders' names. Event feeds and `KALSHI_HISTORY` are not copied (they can be fetched again).

## Tested (nothing touched the real server or GitHub)
- 23 tests on made-up files: growing, rewritten, shortened, half-written and removed files; damaged upload; lost upload; broken connection; key inside a record; 8 AM stop.
- The real installer and job over real SSH on a throwaway server: 963 MB in 2,007 files, 19 s, 210 MB uploaded, 22 MB of memory on the server side. Next night, 4 MB added: 0.8 MB uploaded, 2 s. Order log restored and matched. A wrong server identity was refused.
- **Not tested:** the real server's speed, GitHub's scheduler, real uploads.

## Against GitHub's free limits
| | Use | Limit |
|---|---|---|
| Minutes a month | about 300 (estimate: 8 to 10 a night) | 2,000, shared with every other private repo |
| Worst case, every run cut off at 30 minutes | 1,860 | 2,000 |
| Uploads | first run about 2 GB, then about 2 GB a month (estimates from the 12-29 disk reading and the test's 4.6 to 1) | no total or bandwidth limit; under 2 GiB a file, 1,000 files a release (one release a month) |
| Artifacts and cache | none | 500 MB and 10 GB |

Limits read 2026-12-29: [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases).

## What the operator does himself
1. **$0 check, 2 minutes.** github.com > his picture > Settings > Billing and licensing > Budgets and alerts. If a payment method is on file, the Actions budget must be **$0 with "Stop usage when budget limit is reached" on**. With no payment method GitHub stops by itself.
2. **Say yes to `server_backup_install`** by that name.
3. **Paste one line into a terminal on his Mac**, after this PR is merged: `deploy/server_backup/install.sh check`, and if it shows no NO: `deploy/server_backup/install.sh install`. It makes the key, stores it in the private repo, adds one line on the server and puts the job in place. He types no key and sees none.
   If the check says the login may not write workflows: `gh auth refresh -s workflow`, and approve in the browser.

Then the window: start the first run by hand between 8 PM and 8 AM, read its log, check that the restore test passed. Off again: `install.sh uninstall` (uploads stay).

## For the window to decide before the first run
- H-EXEC-4 is parked; its demo fills are inside the order logs, which are copied whole.
- `*.db` files are copied as they are. One written to at that moment may be torn; the next night has another version.
- Whoever can push to the bot repo's main can change the reader the key runs. That is already true of everything on the server.

## After a restore has passed
- **Price folder:** `python3 scripts/price_keep.py on` (refuses unless the alarm is OK). Every day stays on the Mac as .gz, only the last 3 days plus today stay unpacked: 6.8 GB becomes about 0.8 GB and grows about 5 MB a day (estimates from 12-24 to 12-30). No reader loses a day.
- **Git store:** `python3 scripts/git_pack.py --repo . --pack`, no terminal open. On a throwaway store of 67,989 loose objects: 2,358 MB to 136 MB in 70 s, every object still there, including 260 commits only a copy's log knew and 260 nothing named. Repeat at a wave close every few weeks; the July lock file stays.
