# Branch sweep 2026-12-21 (operator 15:26 PT)

Deleted remote branches. Restore any with `git push origin <sha>:refs/heads/<name>`. Rules: (a) PR merged; (b) PR closed with "Landed via #<n>", #<n> merged (#827 verified MERGED 2026-12-19T06:52Z, comments read); (c) no PR and `git diff origin/main...<branch> --stat` empty.

| branch | head sha (full) | PR | rule |
|---|---|---|---|
| `session/20261205T223324Z-w148-1-earned-leaf-taker` | `ffa67c89816671cc65c48578d3c32f12c465f33d` | #739 | a |
| `session/20261218T181928Z-w163-1-pot-of-gold-runner` | `dcb9276ecf638c1c63be6158ee5d8b73c7fe477a` | #817 | b |
| `session/20261218T181948Z-w163-3-demo-crossing` | `51e14caea1b4d772148e51271e923aa7b20bc7d4` | #815 | b |
| `session/20261218T225937Z-w164-2-player-rung-anchor` | `9cd73f42d64fa6eef3285816f3354e5d82ce519b` | #820 | b |
| `session/20261218T225950Z-w164-4-nhl-props-shape` | `0025e1f5769741a4b3c812a1cc3ff9f5eb96de05` | #823 | b |
| `session/20261218T225957Z-w164-3-props-collect` | `44ca7ed5c377ad2533001c57bc313a5043380a25` | #822 | b |
| `session/20261218T230110Z-w164-5-exec-backfill` | `7f4f0af586be43026ed8f3d2c8095df0d74fb9d1` | #821 | b |
| `data/nhl-goalie-probe` | `f98bdca9dde1f757296931b3327deb535cc6f43c` | none | c |

## Kept (not deleted)

| branch | head | reason |
|---|---|---|
| `data/nba-injury-reports` | `bdb1608` | no PR; touched in the last 24 h (diff vs main empty) |
| `rescue/mac-w120-2-20261205` | `b6c01a2` | no PR; 1 commit / 30 files not on main (UNIQUE) |
| `session/20261205T213106Z-w1475-gap-burn` | `5a7c061` | closed #737, no landed comment; 3 commits not on main (UNIQUE) |
| `session/20261206T223751Z-w150-1-stepback` | `1da1bc8` | closed #749, no landed comment; 3 commits not on main (UNIQUE) |
| `session/20261208T052445Z-w152-3-nhl-xg` | `366cb49` | closed #759, no landed comment; 6 commits not on main (UNIQUE) |
| `session/20261216T032137Z-w160-3-mlb-board-draws` | `088134a` | open PR #800 |
| `session/20261219T045247Z-w165-4-big-lock` | `7aa7f63` | open PR #824 |
| `session/20261219T064144Z-w166-2-nfl-rfq` | `fbfc6d3` | open PR #832 |
| `session/20261219T064150Z-w166-3-exec-costs` | `f87144c` | open PR #831 |
| `session/20261219T064230Z-w166-4-nba-props-shape` | `a146473` | open PR #829 |
| `session/w141-6-kv-cache-parked` | `e10d1c5` | open PR #686 |
| `session/w153-5-pin-bump` | `b4378d7` | closed #769, no landed comment; 1 commit not on main (UNIQUE) |
| `w120-2-candidate-arms` | `1406f0e` | PR #540 merged but the branch head differs from the merged head; 5 commits not on main (UNIQUE, post-merge) |
| `w166-5-nhl-engine` | `02dd815` | open PR #828 |
| `w166-land-all` | `85e35dc` | open PR #833 |
