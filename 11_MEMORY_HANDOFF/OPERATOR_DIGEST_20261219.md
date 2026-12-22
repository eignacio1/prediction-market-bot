
## W165.4 — memory gate and NBA props (plain English)
- The job we thought was unprotected (the 01:25 NBA player-points run) was already protected, and NBA is in season, so I left it running. Why two big jobs still overlapped that night is unproven; I couldn't look at the box. I made the protection stricter and covered one more heavy job.
- Install the new board producer tonight? **No.** It needs one clean evening read-back first, and the producer and challenger must take the same protection themselves.
- NBA player props: none of the engine's pricing shapes beat the market's own price. Points, assists and threes: ride the market. Rebounds is the one worth watching. Only 92 end-of-season games were reachable in the hour allowed, so treat it as a first look. No real money at risk.
# Operator Digest — 2026-12-19

- W164.4 (auto): W164.4: NHL props shape test (451 games, PR #823) - mid not beaten; generic Poisson suffices, engine shape adds nothing

## W166.1 — player-prop pricing now uses what we measured
Four waves of tests showed which pricing shape fits each player stat best. Until now none of it was used. Today it became a fixed table: for each sport and stat, which shape prices the ladder, with the evidence on every row. NFL receiving yards and receptions and NHL goals and points are solid; NFL rushing and passing yards and all four NBA stats are provisional on thin samples. NBA stays "ride the market" everywhere. The new pricing is wired into the paper-only challenger, off by default. Still zero real money at risk. Waiting on: the change (PR 830) landing, then two box runs to see real prop rows. One call for you: I made up the rule for "solid" versus "provisional" because the wave header wasn't on disk; say if you want it different.
- W166.4 (auto): W166.4: NBA props scorer + 2026-27 universe + 2 box keys; rebounds engine shape holds on 84 games (rides market); box run TO RUN
