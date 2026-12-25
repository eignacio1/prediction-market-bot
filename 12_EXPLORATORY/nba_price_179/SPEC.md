# W179.1 — the NBA price, finished (SPEC, written before any new code or score)

## Expert sheet
- Discipline: head of NBA pricing the week before a model goes live. Rejects two versions of one number, and a weight fitted on a column the server does not feed.
- Terms: table price = `season_table.csv.gz` eng_margin/eng_total (injury report 60 min before tip); server price = `board_draws` path; joined = price + weighted season shifts; live = offline means |difference| <= 0.05 points on margin and total, every one of 50 games.
- Method: parity by one-input substitution (M10), then least squares with separate margin and total weights, leave one season out, date-clustered bootstrap (M2). Rejected: a constant added to the server total (hides the cause).
- Evidence: judged seasons 2022-23..2024-25; 2025-26 printed, never judged. Tree: one primary, game-clustered, detectable effect printed first.
- Reference class: a rating model taken live; train-serve skew. Web search 12-24, one query: nothing better found for parity or joint weights (ESPN BPI keeps available vs full-strength ratings apart).
- Likely failures here: (1) double counting absences (news column already holds them); (2) look-ahead: table price on quotes older than the injury report; (3) live silently returning 0 (APPLY False, no who_out, values as_of gate).
- Have: event store, season table, three shift files, saved quotes. Lack: Kalshi margin before 2025-26; injury report as of 24h/6h/2h in the table. Proxy: none.

## Step 3 — weights (declared)
Piece is kept on a side (margin, total) only if its joint judge-season coefficient's 90% date-clustered bootstrap interval excludes 0 (else 0), then the kept set is refit and passes only if the judge squared-error difference interval is below 0. Live weight = fit on 2022-23..2024-25. Totals are also judged on the sum (mean error by season). Margin and total are separate.

## Step 4 — gap (declared)
896 games with Kalshi margin. Gap = MSE(joined) - MSE(Kalshi), split by month, players out, back-to-back, team; each cell's share of the total gap. Description only, no verdict.

## Step 5 — tree (declared)
W173.1's rows, grid, costs, dates, arms and shrinkage. One added split `price_gap` under the same flip rule: our P(favourite side) minus the favourite mid, bins `<-0.05`, `-0.05..-0.02`, `-0.02..0.02`, `0.02..0.05`, `>0.05`.
- Only T3 (1h) rows get a bin; the table price uses the report at tip-60, so T1/T2/H2 rows are `unknown` (no split).
- P from the joined margin/total, normal approximation with the engine's own surfaces (`engine_v2.raw_prob`), SDs = residual SD of the joined price on 2022-23..2024-25.
- Fit rows: games before 2026-03-01. Primary: net per contract of the routed tree (tree + splits) on the judge games 03-01..04-12 joining `season_table` on date, away, home. 90% game-clustered bootstrap; detectable = 2.486*sd/sqrt(n) printed before the net. One look. Label: second use of these judge games.
- W173.1's always-one-arm rows recomputed on the same games.

## Seals
Nothing from a game on or after 2026-11-01 fits, chooses or judges anything. Everything ships OFF.

## Amendment 1 (Earl's add-in, 2026-12-24; written before the code it governs)

1. **No betting test.** Step 5 above is removed. No bet, arm or tree is asked about. "Bets the new price opens" is reported as not tested.
2. **Second ruler.** RMS of (our margin − `kalshi_margin`) over the 896 games of 2025-26 that carry it (all before 2026-11-01; margin only,
   the table has no Kalshi total). Kalshi's price is never a feature and never a fitting target for any weight we ship. The pass rule stays
   the one against results; the ruler is reported beside it for every version.
3. **What is left.** (our joined margin − Kalshi's) is ranked against: the same team again and again (its earlier leftovers), who is out,
   rest / back-to-back, time of season, size of the favourite. Each gets a size in points and a date-clustered t. Anything built from that
   ranking is fitted against **results** on 2022-23..2024-25 and graded on 2025-26 both ways (results, ruler).

## Step 2 (declared): the server's number
The server gets a coefficient file made by the **tested recipe** one season forward (every earlier season, W177.1 no-look-ahead factors,
v3 `v3_all` + v4 ridge), loaded only under `PM_NBA_SEASON_SHIFTS=on`. The frozen v3 / v4 artifacts are not edited. Parity is a committed
test: the server's own functions, fed the 2025-26 fold's coefficients and pinned inputs, give the table's number within 0.05.

## Amendment 2 (step 4 build, written after the gap table and before this fit)
Seen on the 896 games: `which team` 2.07 pts (t 9.1), `back to back` 0.74 pts (home-only −1.59, away-only +1.43 against Kalshi). The team margin
has no rest input. **Declared version:** two flags, home on a back-to-back and away on a back-to-back (played the calendar day before),
fitted by least squares on results jointly with form and stakes, on margin and on total separately. Same keep and pass rule as step 3.
Also run and listed, not shipped on this read: (a) stretch of our joined margin, (b) team rating from this season's margins.
