
## W144.5 — disk and the box's memory (plumbing)
- Built a way to shrink the biggest disk eater (the four NBA props logs) by packing days older than 3 into compressed files, with every row and its order proven identical. The loggers themselves were not touched.
- Made the box's read jobs wait up to 40 seconds if the box is short on memory, and say so in their result. This part is already working.
- The disk-saving part is merged but NOT on the box yet, so nothing has shrunk. The "disk growth falls from about 0.33 to about 0.02 percent a day" figure is my projection, not a measurement; please don't treat the four approved installs as unblocked until a 24-hour before/after is read.
- Two slips of mine, both fixed: I first wrote "all tests pass" when the full run had unrelated failures (MLB, a library mismatch on this Mac), and I briefly pushed merge-conflict junk into the decision log. No real money involved.
- Pillar moved: plumbing only.
# Operator digest — 2026-12-05

- Built the test that lets us tell whether paying the spread to get filled actually helps: half the games (picked by a fixed hash) would pay it, the other half keep waiting as today.
- Fixed a trap in the old switch that would have cut every order's wait from 60 s to 20 s, including the momentum orders that make money waiting.
- Both are OFF. With the switch off, orders are identical to before; I proved it on a 32-order replay.
- Nothing is switched and no real money is involved. The brief expects more fills but worse profit per fill.
- Your call after Tuesday's Look 2 (12-08): approve the switch, with a start time. Request text is in the handoff.
- Before any switch: wire the Look 3 exclusion and build the A/B reader (not done).
