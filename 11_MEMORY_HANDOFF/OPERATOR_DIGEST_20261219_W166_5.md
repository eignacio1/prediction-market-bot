# Operator digest, 2026-12-19, W166.5 (NHL engine on the box)

- The NHL engine now builds real game prices on the box: 9 of 9 games on tonight's slate, well inside the memory budget.
- Not done yet: scoring the NHL engine against the market. The tools are built and tested but can only run on the box after PR #828 merges (its checks were still running).
- Found and fixed a bug that made every "board" row, for every sport, route to no-bet because it had no start time. Fixed for NHL; NBA and NFL still need the same one-line stamp.
- Nothing real-money, nothing running unattended, Kelly 0.
- Needs you: nothing decided; just the merge of #828.
