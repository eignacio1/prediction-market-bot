# W176.6 - one permit per demo order (SPEC)

## Expert sheet
- Discipline: head of pre-trade risk. Terms: permit (PROVEN / MEASURING(test) / NONE + reason), game key (sport + ticker game code), game worst-1% (mean of the worst 1% of one game's open tickets, in dollars).
- Chosen: one pure gate every path calls before submit; unmeasured pairs add at full stake (worst-case link). Rejected: ticket-count cap per game (ten hedged tickets and ten copies count the same) and pairs assumed independent (understates the night).
- Evidence standard: PROVEN only through `evidence_gate.gate` on a committed evidence file; no file, no PROVEN. Reference class: the FIA 2024 automated-trading controls paper - limits enforced automatically, before the order, at more than one level of aggregation, with named owners (https://fia.org/sites/default/files/2024-07/FIA_WP_AUTOMATED%20TRADING%20RISK%20CONTROLS_FINAL_0.pdf). Read from the search summary only; nothing newer found that changes the method.
- Failure modes here: (1) a side door (an order path with no call); (2) the permit silently removing a frozen test's orders; (3) a cap that binds nothing because exemptions cover the whole flow. All three are reported in the RESULT.
- Data: measured player and team links (joint_structure, nfl_joint_structure). Lack: order logs (on the box), prop-to-winner links, NFL player roles from a ticker. Proxy: NFL passer-receiver uses the WR1 link, the largest measured.

## Permits
| Permit | Granted by | Expires | Game cap |
|---|---|---|---|
| PROVEN | the evidence gate on `decision_trees/order_permit_evidence.json` (absent today) | the file's `expires` date | applies |
| MEASURING(id) | an entry in `decision_trees/order_permit_tests.toml` whose stream and scope match | its `ends` date or `max_games` distinct games, whichever is first | applies, unless the entry says `cap_exempt` (frozen tests) |
| NONE | everything else | - | no order (switch `on`) |

## Bad input
No game key, side not yes/no, price outside (0,1), stake not a positive number, unknown stream, unreadable budget file, unreadable order log, or any error inside the check: NONE. Under `on` there is no order. Under `log` and `off` the order goes as before.

## Switch
`PM_ORDER_PERMIT` = off (default) / log / on. An unknown value reads as off. off: the call returns at once. log: writes one line to `order_permit/permits.jsonl`, changes nothing. on: NONE means no order.

## Open bets
Every order already submitted on the same game key, read from the order logs of the streams. Filled or not (an upper bound). No result is read.
