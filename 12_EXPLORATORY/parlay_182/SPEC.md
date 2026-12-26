# W182.5 SPEC: hockey pairs, three legs that matter, a nightly parlay log (EXPLORATORY; written 2026-12-25 before any score or code)

## Expert sheet
- Discipline: same-game parlay pricing (dependence between binary legs), run as a book's parlay desk would. Would reject: three legs multiplied when two are the same man; a "we beat it" claim from mid prices; a link on top of a wrong single.
- Terms: link = Gaussian-copula correlation between two legs' YES events; cents = joint minus product per $1.
- Method: as 181.6 (`parlay_181/fit.py`): one rho per (sport, stat pair, relation), maximum likelihood on history with each leg's own frequency; shrunk by family; game-clustered bootstrap. Three legs: the nearest valid matrix of the pair rhos. Rejected: constant lift (breaks at Frechet bounds); pricing hockey pairs from simulated draws (needs two switches that are off).
- Evidence: held-out log loss against multiplying, clustered by game. Reference class: retail SGPs, priced with margin.
- Failure modes checked: (1) multiplying same-game legs; (2) who is picked (players known before the game, zeros kept); (3) a wrong single hiding in the joint (realised marginals on both sides); (4) random sets carrying no link (three legs now need a 1c pair); (5) sets sharing players counted as independent (cluster by game).
- Library: METHODS M6 (joint prices from pair links, clustered combo calibration), M1, M3, M10. No new web search: 181.6 did it today on the same question.

## Lead numbers re-measured first
The 12 accepted pairs and one judged number from `parlay_181/judge.json`, rebuilt with `history.py` + `fit.py`.

## Hockey (declared before scoring)
- Four pairs, no others judged: points x points teammates; points x own team winning; points x game total; goals x game total.
- Fit on 2022-23, 2023-24, 2024-25 (season labels 2022-2024). Judge once on 2025-26 (label 2025), all regular season, all before the 2026-11-01 seal. The 2026 files are never opened.
- A leg's rows: skaters with 4 or more prior games in the data, known before the game, zero games kept. points = goals + assists from the box. Win = final score including overtime and shootout; total = both final scores (whether Kalshi's total counts the shootout goal is not verified).
- Lines = those people bought (`bought.json` lines), weighted by count. Pre-game p (bucketing only): trailing frequency for players; trailing goals for team legs. Marginals in judging = realised frequency of (series, line, bucket) in the judged season.
- ACCEPTED iff at least 200 games and the upper end of the 90% interval (ours minus product, mean log loss per pair instance, bootstrap by game) is below 0. Otherwise REFUSED with its number.

## Three legs that matter (declared before scoring)
- Sets of three legs of one game where all three pairs are accepted pairs (what `price()` can build) and at least one has a link of 1c or more. Kinds ranked by `bought.json`, then the rest.
- Seasons and rhos as 181.6 (leave one season out; NFL, NBA; hockey fitted 2022-24, judged 2025).
- Verdict per sport: PROVEN iff at least 200 games and the upper end of the 90% interval of ours minus product is below 0. Else three legs stay "unproven" with our number beside.
- Reported beside, never the verdict: ours against "price the strong pair, multiply the third". Cut first if time runs short.
- Four legs are not tested: "unproven".

## Runner (`scripts/run_parlay_log.py`, logging only, no order code)
Tickets of 2-4 legs traded since the last pass or showing an ask. Per ticket: price paid, each leg's bid/ask at the trade minute, our price, the independent price, fee (.07 rate, NOT verified), a status per pair and per ticket, refusals counted by reason. Legs in different games are independent in our price and the row says so. A leg that is not a sport or cannot be named: status only. No trade and no ask: counted, not logged. Saved draws are not read. Prints bytes, seconds, peak memory (bar 150 MB, under 1 MB a night).
