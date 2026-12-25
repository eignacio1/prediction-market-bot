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
