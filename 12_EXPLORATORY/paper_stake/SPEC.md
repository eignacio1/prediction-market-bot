# W177.4: paper stake sized by evidence

**Last reviewed:** 2026-12-24. EXPLORATORY. Paper only: no order, no `kelly_fraction`, no box change. Committed before any code.

## Expert sheet
1. Discipline: position sizing under parameter uncertainty (fractional Kelly with a shrunk edge, limits on correlated loss).
2. Define: net edge (win probability less price and fee), shrunk edge and its spread, evidence step, worst 1% of a game / a night.
3. Method: posterior of the leaf's net (normal prior), Kelly x m²/(m²+s²) x a fraction set by evidence step, then game and night limits. Rejected: plain Kelly on the measured edge (winner's curse, no uncertainty).
4. Evidence standard: four planted worlds, 2,000 seasons each, evidence learned from separate draws, pass rule below fixed first.
5. Reference class: Baker & McHale 2013 (shrink Kelly under estimation error, full Kelly never optimal) https://econpapers.repec.org/RePEc:inm:ordeca:v:10:y:2013:i:3:p:189-199 ; MacLean, Thorp, Ziemba 2010 (fractional Kelly); 10-minute search, nothing newer seen.
6. Failure modes here: sizing on a leaf picked for looking best; win-heavy leaves with no sample spread; many strikes of one game counted as independent bets.
7. Have: forward looks file, 1,305 priced NBA games, W173.7 planted slates. Lack: fills, any proven record of reasons. Proxy: theoretical net at the touch.

## What the size depends on
Edge after costs, how sure we are of it, the price, and what else the night holds on that game. Bankroll written against: **$1,000 paper**, a unit and not a claim.

## The rule
For a row bought at cost `c` (price + taker fee), its leaf's unseen-games mean `x` over `g` games with standard error `se`:
- `se` is floored at `sqrt(c(1-c)/g)` (as `evidence_gate`: a leaf where everything won has no sample spread).
- Prior on a leaf's true net: N(0, 0.02²). Source of 2c: W174.1 found mid bias under 1c on the big price bands and the planted worlds are +2c / +4c, so +4c is a two-sigma leaf.
- Posterior `m = x τ²/(τ²+se²)`, `s² = τ² se²/(τ²+se²)`. Certainty factor `u = m²/(m²+s²)` (the hedge for error shared by every bet on a leaf).
- Stake = `λ u m/(1-c)` of bankroll (`m/(1-c)` is Kelly for a binary contract).

| Step | Meaning | Size | Derivation |
|---|---|---|---|
| NONE | unrouted or NO_BET | $0 | no evidence, no bet |
| MEASURING | routed arm, no positive unseen result | $1 floor | the flat demo stake: the price of measuring |
| UNSEEN | arm positive on unseen games (>= 10) | λ = 0.26 | at fraction λ of Kelly the chance of ever losing half is about 0.5^(2/λ-1); λ=0.26 makes it 1% |
| JUDGED | forward look: 90% lower bound > 0 and BH-rejected | λ = 0.46 | the same formula at 10%, ADR-0048's ruin tolerance |

UNSEEN and JUDGED are never below the floor. Larger ticket: 5x the floor or more needs JUDGED, at least two `reasons` on the pick's side and none against; otherwise clipped to $4. A missing `reasons` field is unknown, so it does not qualify. These reason counts are a draft, not fitted.

## Limits (one pass over a night; the row carries the size before limits)
- Game: worst-1% loss <= $5.00 (W176.6's game limit), from `slate_exposure.game_worst_usd`. Over it: the game's stakes scale down.
- Night: worst-1% loss <= $100. Derivation: a 180-night season has about 1.8 worst-1% nights and reaches five with probability 3.6%; five such nights must not lose half ($500 / 5).

## Proof in known worlds
W173.7's slates (real price ladders, same-game dependence). Per slate, three separate outcome draws teach the evidence: fit (picks RIDE or FADE per leaf), unseen, forward. Then 50 betting seasons; 40 slates = 2,000 seasons. Worlds: fair; +2c and +4c on 18 leaves; wrong leaves (history has +4c on one set, the betting seasons are fair there and +4c on another). Rules: flat $1; plain Kelly on the measured net of all history (night total capped at the bankroll); half of that; this rule. Stakes that are fractions compound night by night. Reported: mean log growth, mean P&L, median and 95th-percentile worst drawdown, chance of ever losing half.
Diagnostics (not part of the pass): the rule with true edges known (oracle) and with 4x the history.

**Pass rule.** In +4c: growth above flat AND median worst drawdown no worse than flat. In fair: mean P&L not below flat's by more than 2 Monte Carlo standard errors. Fail on either: flat stays the paper rule and the report says by how much the evidence is too weak.

## Real history
`tree_refit_nba/rows_w173_1.csv.gz`, walked month by month: each month is sized only from earlier months (arm chosen on the older half of them, unseen on the newer half). No forward look exists on these games, so JUDGED cannot occur. Outcomes all predate 2026-11-01.

## Not used
`conviction.Trust` needs an engine probability and settled history; neither is in these rows or in the row path. `leaf_map.json` edges are not read. `risk.py` limits are not read.
