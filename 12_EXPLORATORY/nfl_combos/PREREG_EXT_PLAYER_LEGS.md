# COMBO arm pre-registration EXTENSION - NFL player legs (W134.4, EXP-NFLCOMBO-002)

**Last reviewed:** 2026-11-30. A separate extension to `PREREG.md` (EXP-NFLCOMBO-001), which is **not edited**. Committed before any NFL combo row exists
(the writer is still NOT installed; `nfl_combo_shadow_install` awaits the operator's approval by name). Measures: BREADTH B4 (priced share of the
parlay family) and DEPTH (joint pricing of player legs). 0 surface added.

## What is added
Player legs priced from the **same game draw** as the game legs. Each combo is `sum over board support of p(point) * prod over legs P(leg | point)`;
legs are independent only GIVEN the (home margin, total) draw, so the game-level correlation (shootout lifts every passer, receiver and TD) is kept.
Per stat the player count is NegBin: `log mu = b0 + b1*log(rate+eps) + b2*log((own+3)/25) + b3*log((opp+3)/25)`, `rate` the point-in-time,
recency-weighted (half-life 6 games), shrunk (k=4, to the position-group prior) per-game rate from nflverse player weeks, at least 3 prior games.
Fitted 2019-2024 (top-k per team-game), frozen as `models/nfl_player_layer_v1.json`, sha256 `80359181bc496e1d16243c28ba128f4b2978c0baa3712a3312dbdd1ced2381fc`, verified on load (mismatch refuses).
Series: KXNFLPASSYDS, PASSTDS, PASSATT, PASSCOMP, PASSINT, RSHYDS, RSHATT, RECYDS, REC, RRYDS, TD. Strike N means >= N (as in EXP-NFLCOMBO-001).

## The gate (fixed before the first fit ran; a stat that fails stays unpriced)
On 2025 rows, game marginalised over a Gaussian around the closing lines (margin sd 13.5, total sd 10, 5x5 Gauss-Hermite), five strikes per row:
ECE (10 equal-count bins) <= 0.015 + 0.5/sqrt(n per bin) AND |mean predicted - mean observed| <= 0.01 + 1.5*sqrt(0.2/n rows).

| Stat | Gate | topk | 2025 rows | ECE (limit) | mean gap (limit) |
|---|---|---|---|---|---|
| PASSATT | ENABLED | 1 | 544 | 0.0347 (0.0455) | 0.0129 (0.0388) |
| PASSCOMP | ENABLED | 1 | 544 | 0.0375 (0.0455) | 0.0244 (0.0388) |
| PASSINT | ENABLED | 1 | 544 | 0.0404 (0.0819) | 0.011 (0.0388) |
| PASSTDS | DISABLED | 1 | 544 | 0.0557 (0.0622) | -0.0541 (0.0388) |
| PASSYDS | DISABLED | 1 | 544 | 0.0507 (0.0453) | 0.0033 (0.0388) |
| REC | ENABLED | 5 | 2720 | 0.0183 (0.0306) | 0.0183 (0.0229) |
| RECYDS | DISABLED | 5 | 2720 | 0.0412 (0.0286) | -0.0354 (0.0229) |
| RRYDS | ENABLED | 4 | 2176 | 0.0242 (0.0302) | -0.0131 (0.0244) |
| RSHATT | ENABLED | 3 | 1632 | 0.0242 (0.0334) | -0.007 (0.0266) |
| RSHYDS | DISABLED | 3 | 1632 | 0.041 (0.0325) | -0.032 (0.0266) |
| TD | ENABLED | 8 | 4352 | 0.0075 (0.0319) | -0.0042 (0.0202) |

Disabled stats keep reason `player_stat_gate_failed_<stat>`, counted, never guessed. **Hypothesis closed (EXP-NFLCOMBO-002, parked for R&D):**
"the v1 yardage / passing-TD model is calibrated on 2025". A v2 needs a fresh holdout (2026 weeks played).

## Never priced (unchanged reasons)
`...PROT` variants (semantics unidentified), first TD, half / quarter markets, precise totals/props, any player not uniquely found in nflverse or inactive
more than 4 weeks (`player_not_found`, `player_ambiguous`, `player_cold_start`, `player_inactive_recent`).

## Flags and scoring
Every combo with a priced player leg carries `teammate_residual_correlation_unmodelled`, `same_player_cross_stat_unmodelled`, `availability_unchecked`,
`opponent_defense_unmodelled`. **Rows with these flags are excluded from the EXP-NFLCOMBO-001 scored rows** (its frozen filter is "no flags"). They are
logged and counted for coverage; scoring them is a further extension, not made here. Judged n for any such look: the EXP-NFLCOMBO-001 value (250 per leaf,
>= 40 games), unchanged. No population frozen by PREREG.md is edited.

## Not verified
No stored 2025 boards (the gate marginalises over a Gaussian, not real board draws); anytime-TD scope (rush + rec only) vs Kalshi's rules; jersey number is not
in the data (ambiguity -> unpriced); Kalshi combo fee multiplier; moneyline tie rule.
