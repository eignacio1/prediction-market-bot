# Operator digest — 2026-12-05

- Built the test that lets us tell whether paying the spread to get filled actually helps: half the games (picked by a fixed hash) would pay it, the other half keep waiting as today.
- Fixed a trap in the old switch that would have cut every order's wait from 60 s to 20 s, including the momentum orders that make money waiting.
- Both are OFF. With the switch off, orders are identical to before; I proved it on a 32-order replay.
- Nothing is switched and no real money is involved. The brief expects more fills but worse profit per fill.
- Your call after Tuesday's Look 2 (12-08): approve the switch, with a start time. Request text is in the handoff.
- Before any switch: wire the Look 3 exclusion and build the A/B reader (not done).
