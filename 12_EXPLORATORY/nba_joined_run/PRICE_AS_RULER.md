# Kalshi price as the ruler (window, 2026-12-24, 896 games of 2025-26, exploratory)

A game result carries about 14.9 points of noise around our price; Kalshi price sits 4.6 points from ours. Grading a model change against the price needs about a tenth of the games. Same form factor, same games: t 4.3 against results, 13.7 against the price. Matching the price is the floor, not a win: beating it is a separate question. 2025-26 has been looked at before.

```
896 sd result-eng 14.86 sd kalshi-eng 4.6 info ratio 10.5
vs RESULT coef [ 1.14  0.97  0.96 -0.45] t [ 4.3  2.9  1.2 -0.9] R2 0.034
vs KALSHI coef [ 0.95  1.1   0.21 -0.08] t [13.7 12.7  1.  -0.6] R2 0.317
rms gap to kalshi before/after join 4.59 3.82
date  2025-12  2026-01  2026-02  2026-03  2026-04
tgt      3.07     3.16     4.97     5.19     6.96
left     2.89     2.84     4.33     4.00     5.57
left ~ eng_margin [ 0.09 -0.27] [ 5.1 -2.1] 0.028
corr of leftover with same team last 5 leftovers 0.4 1702
{'WAS': -3.3, 'SAC': -2.9, 'BKN': -2.1, 'MEM': -2.0, 'LAL': 1.7, 'IND': 1.8, 'CLE': 2.1, 'DEN': 2.2}
result-kalshi on our disagreement coef,t 0.11 0.9
```
