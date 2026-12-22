# W169.3 — NBA level correction, `nba_level_w169_3` (challenger; default "none", nothing applies it)

One log-odds offset per key, fitted on game dates to 2026-11-30, scored on 12-01..12-20, books at most 10c wide. Differences are log loss with a
90% game-clustered bootstrap; negative favours the first. Run: `level_w169_3.py` → `level_w169_3.json`. Spread excludes the sealed dates (12-14 on).
This is an exploratory look on stored prices, not a fill.

## Props (112 later games)
| stat | offset | n | log loss raw / level / mid | level − raw | level − mid |
|---|---|---|---|---|---|
| points | +0.647 | 5091 | .5820 / .5485 / .5130 | −.0335 [−.0414, −.0254] | +.0355 [+.0268, +.0447] |
| rebounds | +0.266 | 5589 | .4878 / .4839 / .4755 | −.0040 [−.0074, −.0004] | +.0084 [+.0033, +.0138] |
| assists | +0.379 | 4323 | .4525 / .4438 / .4314 | −.0087 [−.0134, −.0036] | +.0124 [+.0072, +.0178] |
| threes | +0.418 | 5667 | .4753 / .4629 / .4552 | −.0123 [−.0176, −.0073] | +.0078 [+.0024, +.0132] |
| all | — | 20670 | .5002 / .4857 / .4699 | −.0145 [−.0181, −.0108] | +.0157 [+.0118, +.0198] |

Mean price for yes over all props: .352 raw, .414 corrected, .409 mid; observed .413. The level is fixed; the engine is still behind the mid on every stat.

## Game families (raw engine, fit ≤ 11-30) — not adopted
| family | offset | test n / games | level − raw | level − mid |
|---|---|---|---|---|
| moneyline | 0.000 | 224 / 112 | 0 | +.0021 [−.0281, +.0317] |
| spread | +0.037 | 1900 / 60 | +.0015 [+.0003, +.0027] | +.0164 [−.0079, +.0405] |
| total | −0.340 | 3136 / 112 | +.0046 [−.0092, +.0182] | +.0174 [+.0019, +.0326] |
| team_total | −0.269 | 4256 / 112 | +.0029 [−.0052, +.0112] | +.0128 [+.0019, +.0239] |

## Re-score by the 167.4 rule (anchored engine + offset fitted on anchored prices, vs anchored generic, vs mid)
| family | engine / generic / mid | engine − generic | engine − mid | route now | frozen |
|---|---|---|---|---|---|
| moneyline | .6515 / .6439 / .6620 | +.0076 [−.0101, +.0249] | −.0105 [−.0276, +.0051] | generic routed | generic routed |
| spread | .4533 / .4425 / .4504 | +.0108 [−.0008, +.0215] | +.0029 [−.0047, +.0098] | generic PROVISIONAL (<100 games) | generic routed |
| total | .4738 / .4662 / .4582 | +.0076 [−.0033, +.0188] | +.0156 [+.0054, +.0250] | generic routed | generic routed |
| team_total | .4596 / .4503 / .4502 | +.0093 [+.0017, +.0166] | +.0094 [+.0036, +.0153] | generic routed | generic routed |

No family changes arm. The rows are a new key, `w169_3_level_rescore`, in `../board_anchor/result_w167_4_nba.json`; the frozen rows and
`game_routes.py` are unchanged (the pin test re-derives the frozen rows from the stored tables, so they are not overwritten).

## Skips
6 games had no roster; 2530 quoted prop legs were players outside the producer's rotation.
