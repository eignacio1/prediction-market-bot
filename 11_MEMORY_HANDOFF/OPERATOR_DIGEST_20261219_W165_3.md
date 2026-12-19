# Operator digest — W165.3 (2026-12-19)

Four overnight checks that came back empty are fixed in the code. Nothing has been run on the server yet, so none of it is proven.

- NBA dry run: it was reading a folder nothing writes to. Pointed at the right one.
- NFL dry run: the price archive doesn't run before Saturday afternoon, so overnight there was nothing fresh to read. The test run now accepts older prices and labels their age. The live run still has this hole; logged as GG-2161, and it needs a cron line from the next block.
- Board-anchor runs: they were silently running out of memory. They now print why they stop.
- Props/parlays: it was given an hour on a 15-minute clock. It now works in chunks across nights.

No real money involved. PR #825 is waiting for the window to merge it.
