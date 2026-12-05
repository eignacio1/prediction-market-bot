# Rescue copy of the Mac's root checkout, 2026-12-05 (SW-10)

The Mac's root checkout (`~/Documents/Claude/Projects/Prediction Markets`) sat on branch `w120-2-candidate-arms`, 1,105 commits behind
origin/main, with 5 local commits that never reached main and 23 uncommitted files from older sessions.

- `patches/`: the 5 commits as `git format-patch` output (W125.1 close, W139.2 x2, W142.5 x2). These are the two "vanished" blocks
  (W139.2, W142.5): their terminals committed here and never pushed. Both were re-issued and their work is on main (W139.2's test and
  handoff, W142.5's handoff; W142.5's D6 change superseded by W143.1).
- `uncommitted/`: the 23 uncommitted / untracked files, paths kept (list in `uncommitted_list.txt`). Most have since landed on main in
  later versions; this copy is for reference only. Not included: exp_output/KALSHI_HISTORY/raw/ (793 MB data), "Claude outputs/",
  12_EXPLORATORY/12_EXPLORATORY/, _strategic_sync.bundle.

This branch is never merged. Nothing in the Mac checkout was changed or deleted.
