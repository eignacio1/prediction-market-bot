
## W144.5 — disk and the box's memory (plumbing)
- Built a way to shrink the biggest disk eater (the four NBA props logs) by packing days older than 3 into compressed files, with every row and its order proven identical. The loggers themselves were not touched.
- Made the box's read jobs wait up to 40 seconds if the box is short on memory, and say so in their result. This part is already working.
- The disk-saving part is merged but NOT on the box yet, so nothing has shrunk. The "disk growth falls from about 0.33 to about 0.02 percent a day" figure is my projection, not a measurement; please don't treat the four approved installs as unblocked until a 24-hour before/after is read.
- Two slips of mine, both fixed: I first wrote "all tests pass" when the full run had unrelated failures (MLB, a library mismatch on this Mac), and I briefly pushed merge-conflict junk into the decision log. No real money involved.
- Pillar moved: plumbing only.
