# W176.4 RESULT — NBA player props, input to settled row, and the teammate question

**2026-12-23.** Spec and expert sheet: `SPEC.md`. EXPLORATORY: no pre-registration, no order, Kelly 0.

## 1. Who gets a missing star's points (held out)
Shares fitted on 2024-25 (7,047 teammate rows with a star out), judged on 2025-26 (7,196 rows, 616 games). Squared error of predicted
points, lower is better; differences are clustered by game, 95% interval. Full table: `results_share.json`, `SHARE_TABLE.json`.

| Rule | Points error | New rule minus this rule |
|---|---|---|
| New: measured share by role and vacated-usage bucket | 40.378 | — |
| What was there (C2: share in proportion to usage) | 45.798 | -5.42 [-6.29, -4.57] |
| One pooled share for everyone | 41.880 | -1.50 [-1.93, -1.09] |
| Role only | 40.361 | +0.02 [-0.10, +0.15] |

- The gain is role. Player type added nothing beyond role.
- Bias: the new rule is +0.06 points; C2 is -1.25.
- Other stats, new minus C2: rebounds -0.22 [-0.30, -0.15], assists -0.047 [-0.093, -0.003], threes -0.007 [-0.021, +0.006].
- Points shares run from about 0.8-1.3 of an equal share for bench players, 0.4-0.7 for rotation players, 0.3-0.65 for starters.
- Caveats: the pooled and role-only columns were added after the first look; the C2 column is our reconstruction of the old rule; the
  player-type fit had seen 2024-25.

## 2. Are his teammates' lines right? (price test)
Points, 2025-10-21 to 12-21: 854 player-games sampled in 198 games, **only 62 had a usable quote** (19 with a star out in 15 games, 43
control in 24 games). One rung per player, quoted 60 and 70 minutes after the injury report slot and again before tip.
`results_price.json`, `price_rows.jsonl`.

- **Primary (mid moves toward the table, out games minus control): +0.0057 [-0.048, +0.065]. Not cleared.** 15 out games, 24 control.
- Taking the table's side at the ask, after fee, out games: -0.180 per contract [-0.423, +0.051].
- The books were wide: 31c [17, 47] on teammates of the missing star, 10c [6, 16] on control games.
- Verdict: hypothesis closed (H-PROPS-OUT-1, parked for R&D). Underpowered, so this does not say the lines are right.

**The arm rule:** when a star or key teammate is listed out, the row says `arm: NO_BET` and logs `candidate_arms` (ride, fade, and the
table's side for model and rest). Nothing reads them to order. No pre-registration draft was earned.

**Coverage.** Of the 854 sampled, 377 had no market, 315 no event, 66 no quote and 34 were empty. Early in 2025-26 Kalshi listed points
props for only about 1-5 players a game. January-April 2026 is missing: the official injury reports could not be fetched (GG-2174).

## 3. One contract through the seven layers
`trace.py` -> `trace.json`. The pick is by rule: the tightest quote among the price test's teammate-out rows.
`KXNBAPTS-25DEC19PHINYK-PHITMAXEY0-30` (Maxey 30+ points; Embiid and Watford out).

| Layer | Value | File and function |
|---|---|---|
| 1 price | table mean 31.72 points, p 0.512; old-rule mean 35.78, p 0.616 | `price.py` `predictions`, `p_over` |
| 2 market | 0.57 bid / 0.60 ask | `price.py` `quote_at`, Kalshi 1-minute candles |
| 3 factors | creator, star, neutral defence, underdog, out = Embiid + Watford, 22.1 points vacated, table shift +1.62, `star_out` true, `mate_out` full | `props_context_data.py` `NbaContext.context` |
| 4 arm | NO_BET; candidates: ride, fade, model yes, rest yes | `props_context_data.py` `_no_bet` |
| 5 leaf net | -0.180 [-0.423, +0.051] per contract | `price.py` `score` |
| 6 size | 0 contracts, Kelly 0 | arm; CLAUDE.md Hard Rule 2 |
| 7 order / fill | none; a take would have cost 0.447 | `quant/money.py` `fee_k007` |
| settled | yes (1.0) | Kalshi settlement, pulled by `price.py` |

- Layer 1 here is the share table's price, not the serving forecaster's. The table is not wired into any forecaster.
- The table mean and the model candidate disagree: the table's absolute price says "no" at 0.585, while the shift from the absence says
  "yes". The candidate logs the shift. Neither has earned a side.
- The box store for the trace is built from the NBA event store in the live box's format, not read from the live box.
- **The two definitions of "teammate out" differ.** Over the 19 teammate-out rows with quotes, all had `star_out` true but only 9 had
  `mate_out` = key_out (top scorer or top minutes). Both now carry the no-bet rule, and both are on the row.

**Missing layers for rebounds, assists, threes:** 1 has a share table but no serving price from it (threes showed no gain over the old
rule); 2 no historical quotes pulled; 3 present; 4 NO_BET with "not run for this stat"; 5 none; 6 and 7 none; settled rows exist in the
live stream but no score has been computed from them here.

## 4. Proof on saved open slates
`proof.py` -> `proof_1223.json`, `proof_1221.json`. Box scores: 438 games of 2026-27 from the script's own `refresh()`.

| Slate | Points / rebounds / assists / threes | `mate_out` known | Peak memory |
|---|---|---|---|
| 12-23 (tonight) | 731 / 806 / 644 / 814 = 2,995 | 0 of 2,995: no lineup or injury rows for the date in the repo | 191 MB |
| 12-21 | 518 / 566 / 428 / 566 = 2,079 | 1,956 of 2,079 | 190 MB |

- 12-21: `star_out` true 953, false 1,003, unknown 123; NO_BET 1,136.
- Other unknowns, 12-23: player type 262 no record + 83 name not matched; role 83; usage trend 165; minutes role 165. Opponent defence
  and favourite were known on every row.
- Each slate is scored at each market's last quote before tip. The 12-21 lineup rows are stamped 23:29Z, so earlier rows would be
  unknown.
- The cached official reports the box keeps were not available on this machine.
- Memory is under the 200 MB limit with little room. This is the hook plus a line-by-line read of the slate file, not the whole props
  run.

## 5. Limits
- `star_out` does not separate tonight's news from a weeks-old absence, which the price already holds.
- The NBA box path was checked against a real ESPN box pull (column names match). The NFL and NHL context loaders were not run on real
  stores.
- Box games from the API-NBA source have no free throws or turnovers; rows then say `usg_basis: shots` (finds 91% of the same outs).
- The Kalshi pull spaced calls 1.0 s apart, not the queue's 1.5 s (about 350 calls, cap 1,800), and cached in this worktree's
  `exp_output/`, not the main checkout's.
