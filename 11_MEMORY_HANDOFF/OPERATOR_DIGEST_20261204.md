# Operator Digest — 2026-12-04

- W139.2 (auto): W139.2 answered GG-2022: export dropped held-out game counts on unscored leaves; fixed export, arms byte-identical, frozen map untouched.

**W142.5 — honest D6 count.** The "fully wired" count used to treat a cell as proven once it had enough games logged. It now needs a leaf that actually makes money after fees in held-out data (on paper, since we're shadow logging). On the frozen map that takes 23 cells down to 17, and most of those 17 still have a range that includes zero. Decision for you: should the bar be "makes money on the average" (17) or "clearly makes money even at the low end" (0)? No real money moved.
