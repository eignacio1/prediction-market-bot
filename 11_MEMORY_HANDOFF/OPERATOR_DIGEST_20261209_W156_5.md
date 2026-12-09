# Operator digest, 2026-12-09 (W156.5)
- **Moved:** DEPTH. The 12 NBA player-prop cells were getting no credit for "we looked at the market price" because only placed orders carried a price. Skipped ones now carry it too. Counts only; nothing ordered or priced differently.
- **Also built:** a read-only report on whether the prop demo orders write, fill and cross the book like game orders. Not run yet; it runs after 04Z.
- **Found:** prop orders are priced off the production book, same as game orders. Logged as a line on the open fill gap; the order path is untouched and the call is yours.
- **Needs you:** nothing. No real money.
- **Not verified:** nothing has run on the box; CI on the PR was still pending.
