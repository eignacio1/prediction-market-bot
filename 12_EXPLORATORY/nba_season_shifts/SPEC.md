# W178.4 SPEC: one join, a light late pass, a nightly score

Written 2026-12-24, before any code, pull or score.

## Expert sheet
- **Expert:** the engineer who runs a pricing desk's overnight jobs. Rejects switches that can disagree, a job that fits only on a good
  night, and a scoreboard that can quietly miss a game.
- **Method (METHODS_LIBRARY):** M9 (one step per process, peak memory measured, streamed reads), M10 (off is byte-identical, shown by a
  test that can fail), M12 (every input stamped; missing is named, never zero-filled silently). Toolbox: `quant/inference` cluster bootstrap,
  `quant/variance` games_needed for the draft forward test.
- **Outside check (10 min):** nothing market-specific found; kept from it: a natural key per row so a rerun cannot double a line, and missing
  records listed by name.
- **Failure modes checked:** measured on a Mac and trusted on the box; a game absent from the score with no line; a provider error that
  reads as "no effect"; the same game written twice.

## The join
Order in `engine_v4_pam.means`: v4 matchup, who-plays factors (already in the row), PAM, then `row["season_margin"]` / `row["season_total"]`.
`season_shifts.apply` calls form, stakes, value in that order, each `shift(home, away, game_date, as_of, inputs)`, multiplies by its weight
in `data/reference/season_shift_weights.json` (all 0) and sums. Order does not change the sum.

| Missing | Effect |
|---|---|
| `PM_NBA_SEASON_SHIFTS` not `on` | nothing runs, nothing is added or written: byte-identical |
| switch on, who-plays off or could not build the game | no shift; the plain board is built and its stamp says why |
| a provider module absent, raises, or returns a non-finite number | that piece adds 0; `why` names it and the error type; the others still apply |
| weights file absent or unreadable | every weight 0; `why` says so |

The late pass re-uses the morning's shifts (they are on the saved row); only who-plays is re-read.

## Residuals
`data/reference/nba_residuals_2026_27.csv`: October 20 to December 23, `eng_*` = server's frozen engine with who-plays factors from the
morning's injury report. After that the morning producer writes one `eng` line per game on the box, and the reader joins the final score
from the box store. No tracked file is written on the box and no new cron is needed for the append.

## The nightly score's exact line
One per game in `exp_output/ENGINE_VS_KALSHI/games.jsonl`, one per night in `nights.jsonl`, both append-only and keyed (a rerun skips what
is written). Every scheduled game gets a game line or a `missing` reason. The night line Earl reads:

`NBA <date>: <n> of <N> games scored. Winner/spread/total Brier x100, us <a> vs Kalshi <b> (plain engine <c>, +who plays <d>, +shifts <e>).
Margin error <f> pts (plain <g>), total error <h>. Missing: <game reason, ...>.`

Price time: the last Kalshi quote at or before tip minus 60 minutes, at most 30 minutes older; our price uses the news known at that minute.

## Bar
Off identical; both jobs under 90 MB peak on Linux; ten 2025-26 nights match `engine_vs_kalshi.py` to 0.001; one readable nightly line.
