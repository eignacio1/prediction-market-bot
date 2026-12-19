# Digest, W166.2 (2026-12-19)

- We measured how our NFL player-prop model prices combos inside one game (a QB with his receiver, a receiver's catches with his yards). It under-prices them by 4-14 cents on the dollar because it treats those players as unrelated when they aren't.
- I built a correction and tested it on games it was not tuned on: it closes about half to all of the gap on four of the pairs, and made one pair worse (reported, not hidden).
- Nothing is switched on. No pricing changes, no real money, no orders.
- NOT done: the test of how often Kalshi's demo answers combo price requests. The tool for it is still waiting in open PRs #817 / #827; once those merge, it is one run.
