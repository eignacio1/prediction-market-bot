# W188.5 — baseball rehearsal: stopped at the data terms (2026-12-30)

**No rehearsal was run. No game was priced, no row was written, no code changed.**

## The terms line
MLB's terms, as far as they could be seen, allow personal, non-commercial use and bar automated collection
without written permission. On that reading our scripted use is not allowed, so the block stopped (its own rule).

How sure: not confirmed at the source. `gdx.mlb.com/components/copyright.txt` answered with a network filter's
"site blocked" page (403), and mlb.com, milb.com and statsapi.mlb.com dropped the connection from this Mac.
What is above comes from web search excerpts, mostly a MiLB.com copy of the terms, with no effective date seen.

## The decision (operator)
| Choice | What follows |
|---|---|
| Ask MLB Advanced Media for written permission ($0) | baseball waits for the answer; March is the limit |
| Read the terms on another network and accept the use | the block reruns as written |
| Replace the source with a permitted free one | none identified yet; the slate and posted lineups are the hard part |

The same answer covers what already runs: `mlb_features_sync.yml` collects daily, `mlb_games_cache_sync.yml`
in season, and the engine's pitch store came from Baseball Savant (terms not read). GG-2219.

## Also found
This Mac's current network blocks MLB. March item 1 (refresh the event store on the Mac) fails on it too.

## March list (all due 2027-03-18; replaces 181.8's; opening day unverified: 181.8 says 2027-03-25, the W188.5 block says March 24)
| # | What | State | Owner | Date |
|---|---|---|---|---|
| 0 | Data terms: read at the source and decide | **open, holds 1, 3, 4** | operator (window brings it) | next window |
| 1 | Refresh the event store off the server, rebuild tables | open | window | 2027-03-18 |
| 2 | Approve and freeze EXP-MLBCH27; hitter lines version 1 or 2 | draft covers version 1 | operator | 2027-03-18 |
| 3 | Posted lineups and starters into the runner's store (single dates) | open; not tested from the server | window | 2027-03-18 |
| 4 | A future date's games and day or night into the runner | open | window | 2027-03-18 |
| 5 | Lineups and starters before posted (`morning`) | done; not timed on the server | window | timing 2027-03-18 |
| 6 | Ratings and starter change as of each day; morning game price through version 1 | open; needs no new collection to build | window | 2027-03-18 |
| 7 | Frozen 2027 coefficients | done | - | - |
| 8 | Park changes for 2027 | open | window | 2027-03-18 |
| 9 | Scheduling install (**the one install that needs Earl**), after server memory is green | open | operator | by 2027-03-18 |
| 10 | Hitter rates as one new declared version | R&D | window | not needed for March |

## If it resumes
Not started: the slate connector, the daily file and its builder, the morning price in `produce_mlb`, the
rehearsal and its tests. Read before building: `adapters.from_mlb` needs `starter_ks`, which
`pa_rates_v2.simulate_scenarios` does not return, and `board_draws_produce.py` still answers idle for baseball.

LIBRARY: M10 - a block that depends on a source's terms reads them before it is written into a wave.

## Expert sheet
Written at close, not before the term search, which was the only step run.
- Discipline: getting a model into production (M10); data licensing decides which sources it may use.
- Terms: source terms, automated collection, commercial use, written permission.
- Method: read the terms before building. Rejected: build from the stored files first, which spends the block on a source that may be barred.
- Evidence standard: the terms at their source. Not met; search excerpts only.
- Reference class: a sportsbook's data desk clears a feed's licence before wiring it in.
- Failure modes: stating terms from memory; getting around the network block; treating "public" as "allowed".
- Data: excerpts (have), the source pages (lack).
