# W177.4 worlds: 40 slates x 50 seasons = 2000 seasons per world, $1,000 paper

| world | rule | staked $ | mean P&L $ | log growth | median worst DD | 95th worst DD | P(lose half) |
|---|---|---|---|---|---|---|---|
| fair | flat | 37,944 | -2510.0 | ruin in 99% | 245.5% | 371.9% | 100.0% |
| fair | kelly | 46,966 | -782.0 | -2.0378 | 88.0% | 98.7% | 94.7% |
| fair | half | 23,483 | -537.7 | -0.8933 | 62.2% | 85.7% | 67.8% |
| fair | rule | 4,662 | -235.1 | -0.2703 | 24.1% | 32.1% | 0.0% |
| fair | oracle (diag) | 4,597 | -235.3 | -0.2707 | 24.2% | 32.1% | 0.0% |
| fair | rule_4x (diag) | 4,622 | -235.5 | -0.2709 | 24.2% | 32.2% | 0.0% |
| fair | flat_lim (diag) | 4,597 | -235.3 | -0.2707 | 24.2% | 32.1% | 0.0% |
| fair | nofloor (diag) | 2,217 | -103.9 | -0.1124 | 11.9% | 22.9% | 0.0% |
| plus2 | flat | 37,944 | -2240.0 | ruin in 96% | 212.3% | 374.4% | 99.6% |
| plus2 | kelly | 47,000 | +209.3 | -0.0528 | 39.7% | 83.6% | 23.2% |
| plus2 | half | 23,500 | +91.9 | +0.0277 | 21.2% | 55.2% | 4.8% |
| plus2 | rule | 4,682 | -189.2 | -0.2123 | 19.8% | 28.5% | 0.0% |
| plus2 | oracle (diag) | 4,560 | -130.5 | -0.1428 | 14.7% | 24.1% | 0.0% |
| plus2 | rule_4x (diag) | 4,639 | -162.4 | -0.1802 | 17.6% | 26.7% | 0.0% |
| plus2 | flat_lim (diag) | 4,511 | -203.6 | -0.2301 | 21.1% | 29.6% | 0.0% |
| plus2 | nofloor (diag) | 3,153 | +12.1 | +0.0088 | 5.5% | 13.2% | 0.0% |
| plus4 | flat | 37,944 | -1994.8 | ruin in 92% | 192.6% | 340.1% | 99.5% |
| plus4 | kelly | 47,000 | +4772.1 | +1.4016 | 18.2% | 49.5% | 1.5% |
| plus4 | half | 23,500 | +1314.2 | +0.7501 | 9.3% | 26.8% | 0.1% |
| plus4 | rule | 4,782 | -125.4 | -0.1381 | 15.1% | 24.9% | 0.0% |
| plus4 | oracle (diag) | 4,556 | -62.4 | -0.0683 | 9.9% | 20.4% | 0.0% |
| plus4 | rule_4x (diag) | 4,591 | -74.2 | -0.0810 | 10.7% | 21.0% | 0.0% |
| plus4 | flat_lim (diag) | 4,516 | -187.2 | -0.2100 | 19.9% | 28.7% | 0.0% |
| plus4 | nofloor (diag) | 3,467 | +175.4 | +0.1557 | 2.8% | 8.3% | 0.0% |
| wrong4 | flat | 37,944 | -2506.9 | ruin in 98% | 247.4% | 383.6% | 99.9% |
| wrong4 | kelly | 47,000 | -797.3 | -1.8616 | 83.1% | 97.2% | 98.0% |
| wrong4 | half | 23,500 | -554.4 | -0.8724 | 57.2% | 80.8% | 68.2% |
| wrong4 | rule | 4,858 | -241.3 | -0.2792 | 24.9% | 33.9% | 0.0% |
| wrong4 | oracle (diag) | 4,463 | -155.8 | -0.1745 | 18.0% | 28.6% | 0.0% |
| wrong4 | rule_4x (diag) | 4,663 | -236.4 | -0.2725 | 24.5% | 32.9% | 0.0% |
| wrong4 | flat_lim (diag) | 4,549 | -234.3 | -0.2699 | 24.3% | 33.5% | 0.0% |
| wrong4 | nofloor (diag) | 3,392 | -154.7 | -0.1709 | 16.5% | 26.1% | 0.0% |

## Pass rule (declared in SPEC before the run)
- +4c growth above flat: True (rule -0.1381; flat lost the whole bankroll in 92% of seasons)
- +4c median worst drawdown no worse than flat: True (15.07% v 192.62%)
- fair: P&L minus flat +2275.0 (2 SE 115.5): True
- VERDICT: PASS

Armable leaves per slate, truly good v not, by the step the rule gave them: fair: not 176.0, not_judged 0.1, not_measuring 151.9, not_unseen 24.0; plus2: good 15.6, good_judged 0.3, good_measuring 4.8, good_unseen 10.5, not 160.4, not_judged 0.1, not_measuring 139.2, not_unseen 21.1; plus4: good 16.8, good_judged 2.0, good_measuring 2.5, good_unseen 12.3, not 159.2, not_judged 0.1, not_measuring 135.8, not_unseen 23.4; wrong4: good 8.8, good_measuring 7.7, good_unseen 1.1, not 167.2, not_judged 1.4, not_measuring 131.4, not_unseen 34.5

Bets per season and the rule's step counts: fair: 37944 bets, measuring 34014, unseen 3922, judged 8; plus2: 37944 bets, measuring 32089, unseen 5780, judged 76; plus4: 37944 bets, measuring 30811, unseen 6483, judged 650; wrong4: 37944 bets, measuring 31003, unseen 6429, judged 513
