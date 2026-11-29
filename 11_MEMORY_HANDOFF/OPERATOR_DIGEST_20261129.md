
## W132.2 — main's tests are green again (plumbing)
Main had been failing its test suite since 11-26 because one NBA note had no source cited and its rendered copy was stale. Fixed the data (no test weakened); full suite and the docs check are green on the latest commit. The Wave 131 close-out files are filed and the state notes updated. No change to money, models or orders. Not re-checked: the box. Note: about 100 old unmerged session branches exist; your call on routing them.
# Operator digest 2026-11-29 — W132.3 (DEPTH)
- The NBA player-stat test now has what it needs on the box: the player-type classifications, built from public box scores, are in the repo. Players the system can't classify are now counted in every run, not hidden.
- The frozen scorer for this test is built and tested on made-up data only. It refuses to give a verdict until 1,100 games are in, so nothing real was scored.
- Not yet seen: whether the box has pulled this, and how many rows it logged. I'll check after the next NBA game window.
- Known weakness: the classifications are from last season, so new players show as unclassified until they're rebuilt.
- Pillar: DEPTH. This is a measurement of an input, not money. Zero real money at risk.
