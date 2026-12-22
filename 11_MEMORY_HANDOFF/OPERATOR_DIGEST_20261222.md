# Operator Digest — 2026-12-22

- W166.LAND (auto): Wave 166 landing: #830 merged; #828 #829 #831 #832 integrated into ONE PR #833 (CI green not yet seen); box steps NOT run (window runs them at 04:05Z); branch sweep deleted 8, kept 15.

## W167.2: orders on player props (PR #837, not merged yet)
- Built the practice-money order stream for props priced by the new shape models. It is switched off and no real money is involved.
- Today it would place no orders: two faults in the NFL simulation (players filed under the wrong ID, no kickoff time) block every one.
- With both faults patched in a throwaway copy, one NFL game would get about 150 orders.
- North star: breadth. Nothing moves until those two faults are fixed.
