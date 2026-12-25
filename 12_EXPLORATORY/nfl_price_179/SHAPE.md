# The shape test: 2869 games, 2016 to 2026-11-01 (closing line as centre)

D = actual squared miss / the board's variance. 1.00 is right; above 1 the board is too narrow.

| test | scored on | games | D | sd off | p | p Holm | verdict | D other | D fav pts | D dog pts | corr board / seen | 17+ board / seen | v2 D |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| overall | margin | 2869 | 0.916 | -4.3% | 0.002 | 0.008 | holds | 1.152 | 0.997 | 1.057 | -0.074 / +0.042 | 26.7% / 25.2% | 0.885 |
| S1 favourite 10+ | margin | 349 | 0.930 | -3.6% | 0.288 | 0.444 | holds | 1.075 | 0.994 | 1.003 | -0.076 / +0.000 | 40.4% / 39.0% | 0.882 |
| S2 total under 40 | total | 287 | 1.347 | +16.1% | 0.003 | 0.010 | FAILS | 1.100 | 1.121 | 1.314 | -0.086 / +0.016 | 24.0% / 26.8% | 1.032 |
| S3 backup QB | margin | 747 | 0.939 | -3.1% | 0.222 | 0.444 | holds | 1.197 | 1.037 | 1.080 | -0.078 / +0.045 | 27.5% / 28.9% | 0.883 |
| S4 wind 15+ | total | 204 | 1.188 | +9.0% | 0.114 | 0.343 | holds | 0.911 | 1.082 | 0.996 | -0.076 / +0.043 | 27.1% / 26.5% | 0.946 |

| winning margin | board | seen | p | p Holm | board_v2 |
|---|---|---|---|---|---|
| 3 | 9.53% | 14.81% | 0.0000 | 0.0000 | 14.72% |
| 6 | 4.69% | 6.87% | 0.0000 | 0.0000 | 5.97% |
| 7 | 9.28% | 8.54% | 0.1726 | 0.3452 | 9.23% |
| 10 | 6.22% | 4.67% | 0.0006 | 0.0017 | 5.52% |
| 14 | 5.26% | 5.05% | 0.6170 | 0.6170 | 4.73% |

2026 only (not in the simulator's fit): overall D 0.821 (n 108); S1 favourite 10+ D 0.600 (n 6); S2 total under 40 D 0.985 (n 13); S3 backup QB D 1.052 (n 13); S4 wind 15+ D nan (n 0)

Playoffs 1999 to January 2026, margin: n 309, D 1.051, sd off +2.5%, p 0.586.
