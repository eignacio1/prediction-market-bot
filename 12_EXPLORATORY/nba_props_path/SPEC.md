# W176.4 SPEC: NBA player props, who is out, end to end

**Last reviewed:** 2026-12-23. Written before any code, pull or score in this folder. Measure: DEPTH D6 (SW-12 goal 3).

## Expert sheet
1. Discipline: player-prop pricing from the injury report. Terms: ruled out, usage rate (USG%), with/without (WOWY) split, rung (N+ points), void/fair settlement.
2. Method: measured teammate response by stat x PAM family x minutes role, net of no-absence drift, shrunk to the stat pool; price test by paired quote moves (M7, M5). Rejected: equal or fixed shares of a missing star's shots (the 35/25/20/20 heuristics found online are assumptions, not fits).
3. Evidence: fit 2024-25, check 2025-26; cluster by game; 95% bootstrap interval above zero for the move, and net after ask and fee above zero, before any side.
4. Reference class: EXP-047-C2 shares (points 1, reb .26, ast .31, threes .27); H-EDGE-3 (game winner repriced inside a minute, about 0.5c left).
5. Failure modes: (a) role or "sat" read from the box of the night; (b) price taken before the news was public; (c) trailing-mean regression read as absorption.
6. Have: free player box / play-by-play releases, ESPN box cache, official injury PDFs, Kalshi quote history. Lack: exact minute of the news (slots), 2024-25 PAM records (rebuilt from frozen fit_params, fitted 2022-2025: class boundaries saw 2024-25). Proxy: report slot for news time.

Web search 12-23 (two queries): practitioner guides only, no published validation of a redistribution method and no academic study of teammate-prop underreaction.
https://www.oddsshopper.com/articles/betting-101/how-to-make-your-own-nba-projections ·
https://fantasyteamadvice.com/nba/usage-rate · https://www.actionnetwork.com/education/how-injuries-affect-betting-lines-a-guide-to-market-movement

## Step 2: the share table (2024-25 fit, 2025-26 check)
- Trailing values use only that player's earlier games for that team (last 10 played, at least 5).
- Missing star: trailing USG% >= 24 and >= 24 min, did not play, and played one of the team's previous 5 games (older absences are already in the teammates' baselines).
- Teammate: played (a sit voids), trailing values present. Role from trailing minutes: starter >= 28, rotation 18-28, bench < 18. PAM family: creator / wing / big / role / unknown, as of the game date.
- C2 prediction: base + lambda_stat x base / sum(active bases) x sum(missing bases).
- Cell factor k: (residual in out games minus residual in no-out games) / (missing x teammate share), ratio of sums, shrunk to the stat's pooled k with 200 pseudo-rows. New prediction: base + drift_cell + k_cell x share x missing.
- Judge 2025-26 once: squared error, new vs C2, per stat, clustered by game.

## Step 3: price test (POINTS only; frozen here before the pull)
- 2025-26, games before 2026-05-01. Seed 1764. About 150 out games (a missing star listed Out at a report slot, not Out at the earlier slot or first slot of the day) and about 150 games with nobody of that class out.
- News slot S. Quote 1 = S + 1 h, quote 2 = S + 1 h 10 m, last = last two-sided quote before tip. Control games get S drawn from the out games' hours-before-tip.
- Five teammates per game (highest trailing minutes, not Out at S). Rung: the listed rung closest to trailing mean points (chosen before any quote).
- p_table = P(points >= rung) from a negative binomial: mean = prediction, dispersion fit on 2024-25.
- Primary: per teammate (mid_last - mid_2) x sign(p_table - mid_1); mean per game; out games minus control games; cluster bootstrap.
- Beside: settled value - mid_2 in the table's direction; net of buying that side at quote 2's ask, fee from quant/money.py; log loss of p_C2 and p_table.
- A side is earned only if the primary interval and the net interval both sit above zero. Otherwise no bet, candidate arms logged.
- At most 1,800 Kalshi calls, 45 minutes. No game inside any frozen forward population is used (2025-26 only).
- Power, stated before the pull: with a per-game sd near 2c the difference is resolved to about 0.6c, below the ~3c round cost; a move smaller than that cannot pay anyway.

## Step 4
`decision_trees/props_context_data.py` (box paths, bounded memory), switch `PM_PROPS_CONTEXT` default OFF, logged only (GG-2079), never drops a row. H-PROPS-SHAPE-1 files and EXP-NBAPROPS-002 eligibility, side, size and price are not touched.

**Added at step 4 (2026-12-23):** the box's API-NBA games keep no free throws or turnovers, so a trailing window containing one uses a shots-only usage rate (`usg_basis: "shots"`). On 2024-25 it finds 91% of the same outs and 95% of its picks are right (`usg_basis.py`, `results_usg_basis.json`). The share table itself is not refit.
