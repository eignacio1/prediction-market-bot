# Operator Digest — 2026-12-19

- W164.4 (auto): W164.4: NHL props shape test (451 games, PR #823) - mid not beaten; generic Poisson suffices, engine shape adds nothing

## W166.1 — player-prop pricing now uses what we measured
Four waves of tests showed which pricing shape fits each player stat best. Until now none of it was used. Today it became a fixed table: for each sport and stat, which shape prices the ladder, with the evidence on every row. NFL receiving yards and receptions and NHL goals and points are solid; NFL rushing and passing yards and all four NBA stats are provisional on thin samples. NBA stays "ride the market" everywhere. The new pricing is wired into the paper-only challenger, off by default. Still zero real money at risk. Waiting on: the change (PR 830) landing, then two box runs to see real prop rows. One call for you: I made up the rule for "solid" versus "provisional" because the wave header wasn't on disk; say if you want it different.
