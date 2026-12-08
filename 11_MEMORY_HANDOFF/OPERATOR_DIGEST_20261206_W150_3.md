# Operator Digest — W150.3 (2026-12-06)

**Pillar moved:** PROOF. No money at risk; nothing placed.

- **Your 12-06 call on the earned-leaf taker orders is now proved, not just promised.** I ran the real Look 3 export with six taker orders mixed in. All six were counted and left out, and every other row came out identical. Look 2 was not touched.
- **Look 2 (12-08) should fit the size limit; Look 3 (12-15) probably won't.** I built a paged export and a count-only size check as backups. Neither has run: the box doesn't have them until the 12-08 deploy, and the size check can't run before 04Z.
- **One limit:** the paged export only returns page 1 until someone adds a line per extra page.
- **Needs a decision before about 12-13:** the Look 3 export has the same size limit and no paged version. Its projected size is about 62 KB against a 52 KB limit. That's a projection, not a measurement.
- Logged one low-severity gap (GG-2064): which reports will mix taker fills into the normal NFL numbers after the flip. Nothing is wrong today.
