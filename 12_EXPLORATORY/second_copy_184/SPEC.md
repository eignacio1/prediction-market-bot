# W184.1 SPEC: a second copy of the records, and alarms with their own eyes

Committed before any code. PLUMBING (S-27, GG-2197). No bet changes. Methods M9 (one-gigabyte box) and M12 (reliability).

## Expert sheet
1. Discipline: data reliability (backup, restore, monitoring) on a 1 GB, 77%-full server.
2. Terms: recovery point (how old the copy is), restore drill, pull backup, snapshot length, dead-man check, independent witness.
3. Method: a PULL from the Mac over the SSH it already has, one gzip stream per file, sha256 and row count made by the sender and re-checked by the receiver, restore compared. Rejected: an archive built on the server (no room beside the original), and a push to GitHub release files (needs a repository write key on the server, and every terminal's `gh` login can read them).
4. Evidence: a restore that matches in sha256 and rows; measured peak memory; an alarm that fires on the replayed December fault. A heartbeat or a job's own log time is not evidence.
5. Reference class: restic/borg-style verified copies; 3-2-1 (one off-site copy is the minimum we lack today). Toolbox: `io_jsonl.py` reads rows; this copier needs raw bytes so the checksum is of the file as stored, and uses stdlib `gzip`/`hashlib` only.
6. Failure modes: (a) a ledger growing while it is read: copy exactly the length seen at the start, cut at the last full line; (b) a later, shorter source overwriting a good copy: keep the old version unless the new one begins with it; (c) a copy nobody runs or restores: age alarm plus restore command.
7. Data: have `disk_read` and `b1h_ledger_listing` readbacks (12-26, 12-28). Lack a file-by-file server listing (`ledger_copy_dry` gives it). Proxy: folder sizes from `disk_read`.
8. Web check (12-28): GitHub release files, under 2 GiB each, 1,000 per release, no total or bandwidth cap ([docs](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)); restore testing and verification as the test of a backup ([3-2-1 overview](https://www.veeam.com/blog/321-backup-rule.html)). `man launchd.plist`: a calendar job missed while the Mac sleeps runs at wake (not if powered off). Nothing better found for one host and $0.

## The three lists (rule: when unsure, it is copied)

**1. Cannot be made again: COPIED**
- Pre-game and in-play rows: `exp_output/PREGAME_SHADOW*`, `exp_output/COMBO_SHADOW`, `data/shadow/**`.
- Order logs and demo records: `logs/arm_orders/`, `logs/props_arm_orders/`, `logs/demo_fill_policy.jsonl`, staged-order databases.
- Books and decisions: `logs/ride_board/`, `logs/paper_portfolio_*.json`, audit logs, outcome stores.
- Quotes as they stood: `exp_output/PRICE_ARCHIVE` (a later fetch does not give the same book).
- Frozen-test definitions and every other folder under `exp_output/`, `logs/` or `data/` not named in lists 2 or 3.

**2. Can be fetched again: not copied**
- `exp_output/KALSHI_HISTORY/` (candles from Kalshi), `exp_output/{NBA,NHL,NFL}_EVENTS/` (public event feeds). Not verified: that each provider will still serve every past day.

**3. Can be computed again, or is not a record: not copied**
- Any folder or file with "settled" or "sealed" anywhere in its name, upper or lower case (`ledger_copy.is_sealed`, widened 2026-12-30): results joined to rows we copy, from public
  final scores, and Kalshi result caches that can be fetched again.
- `exp_output/sealed/`: frozen tests' blind tables, recomputed from the same rows.
- `logs/*.log`: job console text; the rows it speaks of are in the ledgers.

**Never copied:** `.env*`, `*.pem`, `*.key`, anything named like a token, secret or credential, `secrets/`, `vault/`, any file that begins with a private-key block, symlinks.

**Seals.** No settled outcome and no sealed table leaves the server, so nothing a terminal can read on the Mac gains an outcome. The order logs are copied whole (they cannot be made again); whether H-EXEC-4's demo fill records should be withheld from them is the window's call before the first full pull.

## Where the copy lives (at $0)
| | Weekly pull to Earl's Mac | Files on our private GitHub repository |
|---|---|---|
| Size limit | the Mac's free disk | under 2 GiB a file, 1,000 a release |
| Mac asleep | launchd runs it at wake; off = missed, and the age alarm says so | no effect |
| Who can read | whoever uses the Mac, terminals included | every collaborator and every `gh` login, terminals included |
| New key on server | none | a write key to our code |
| Missed copy noticed | age of the last complete pull | a check of the newest release date |

**Recommendation: the Mac.** No new key on the server, no archive on its disk. Its weakness: one Mac is one more copy, not two; a theft or fire takes it with no third copy. The window puts this to Earl. No schedule is installed by this block.
