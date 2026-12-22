# Operator Digest — 2026-12-22

- W166.LAND (auto): Wave 166 landing: #830 merged; #828 #829 #831 #832 integrated into ONE PR #833 (CI green not yet seen); box steps NOT run (window runs them at 04:05Z); branch sweep deleted 8, kept 15.

**W167.4: which game markets our engines earn (PROOF).** We now have a measured route for all 12 (NFL, NBA, NHL by spread, total, moneyline, team total). The engine beats a simple stand-in model in 5, but beats the market price in none. NBA uses the stand-in on all four; NFL spreads ride the market. These are probability scores only: no orders, no fills, no money. The work is in PR #841, waiting to be merged.
## W167.2: orders on player props (PR #837, not merged yet)
- Built the practice-money order stream for props priced by the new shape models. It is switched off and no real money is involved.
- Today it would place no orders: two faults in the NFL simulation (players filed under the wrong ID, no kickoff time) block every one.
- With both faults patched in a throwaway copy, one NFL game would get about 150 orders.
- North star: breadth. Nothing moves until those two faults are fixed.
- W167.5 (auto): NBA props engine was losing mostly on the player's mean; fix gains on points and threes, still behind the market, routes unchanged
