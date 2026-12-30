# W188.2 parked 2026-12-30T23:58Z: operator travelling. Nothing scored; no settlement, fill or worth read.

Done: SPEC committed before any code (e53bb6c0). Football listings pulled; football quotes partly pulled
(236 games saved in _raw/NFL, 5894 Kalshi calls of 20,000). collect.py and judge.py written; judge.py never run.

Resume, from this folder (every step skips what is already saved):
1. python3 collect.py nfl            (finishes football)
2. python3 collect.py box            (failed: statsapi.mlb.com dropped the TLS connection from this Mac on 12-30, curl too;
                                      no saved copy on the Mac. If it still refuses, do not route around it: baseball stops, registered as a gap.)
3. list-mlb, plan-mlb (the gate), commit USED_BASEBALL.csv, then mlb. Never run the nfl and mlb pulls together (shared call counter).
4. python3.11 judge.py exists, then check; dated power amendment in SPEC.md and commit; then judge.py score, once.
5. RESULT_W188_2.md, lessons rows, HYPOTHESIS_DOCTRINE own rows, slate before/after, handoff (travelled:, LIBRARY:), prepush, one push, PR.
_raw is on this Mac only (git-ignored): keep this worktree.
