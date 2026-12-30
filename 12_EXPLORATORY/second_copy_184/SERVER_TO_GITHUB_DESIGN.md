# Server records to the private GitHub repo: design, NOT INSTALLED

2026-12-29, Mac storage work (GG-2197). PLUMBING. Replaces the Mac as the second copy: operator 12-29, "the evidence backup goes in the Github repo".
**Install name for the operator's approval: `server_backup_install`.** Nothing below exists on the server or in the private repo yet.

## How it works
GitHub pulls. The server gets no GitHub credential and starts nothing.
1. A scheduled workflow in the PRIVATE repo `eignacio1/prediction-market-data` runs Sundays 08:30Z (inside the open window, outside 16Z-04Z).
2. It connects over SSH with a key made only for this and asks `scripts/ledger_copy.py` (W184.1, already built) for `list --json`, then `send` for each file whose size or time changed.
3. Each file is checked on arrival against the sender's sha256 and row count (`ledger_copy.fetch`, unchanged).
4. The week's changed files are packed under 1.9 GB each and uploaded to a release `server-<date>` with that repo's own built-in token.
5. It downloads them again, compares every sha256, and only then writes the manifest and moves the "last good backup" date.
6. The first Sunday of a month also restores one order log to an empty folder and compares rows and sha256.

## What `server_backup_install` would do, exactly
| Where | Change | Undo |
|---|---|---|
| Server | one line in `authorized_keys`: a new public key with `restrict,command="<read-only wrapper>"`. The wrapper accepts only `list --json` and `send <file> [--length N]`; anything else is refused. No shell, no forwarding, no write | remove the line |
| Private repo | the workflow file, the private key as a secret, the server's host key pinned (box_tasks.yml scans it fresh each run, which trusts whoever answers) | delete both |
| Bot repo | a `RUNTIME_REGISTRY.toml` entry, and an alarm in the health scan when the last good backup is over 8 days old | revert |

The wrapper runs `send` in the same 150 MB memory scope as `ledger_copy_one`. The wrapper, workflow and alarm are written in the install PR after approval, not here.

## Cost: $0, if one setting is on
- Private-repo runs draw on the free plan's $12 of compute a month; a standard Linux runner is $0.006 a minute, so 2,000 minutes ([billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [plans](https://docs.github.com/en/billing/reference/product-usage-included)). The job is capped at 60 minutes: at most 300 a month, 15% of it.
- Release files: under 2 GiB each, 1,000 a release; GitHub's page sets no total or bandwidth limit ([releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)). No artifacts are used, so the 500 MB artifact allowance is not touched.
- **Check before install:** with a payment method on file GitHub bills past the allowance unless a $0 budget that stops usage is set. That setting is the operator's and was not readable from here.

## Not settled
- **Size.** 184.1's upper estimate is 9.1 GB raw; `ledger_copy_dry` has to run first. A runner has about 14 GB of disk, so the first pull is done folder by folder.
- **Growing ledgers are sent whole each week.** Release storage grows by about one compressed copy of the live ledgers a week. Nothing is deleted automatically.
- **Seals.** `ledger_copy.py` never sends `settled/` or `exp_output/sealed/`. Whether H-EXEC-4's demo fills in the order logs are held back is still the window's call.
- **Not copied:** event feeds and `KALSHI_HISTORY` (can be fetched again, not proven for every day). The old Mac job did copy them; the 11-19 set is already in the private repo.
- **The gap since 11-19.** Not proven that the server still holds everything. First run: compare its list with `evidence-2026-11-19`'s manifests and report anything missing or shorter.

## Passed when
One full run is proven, one restore matches, and the alarm fires on a made-old date. Only then may the Mac price-archive sync be turned off.
