# W170.1 — is Kalshi's price systematically wrong anywhere? EXPLORATORY

Run 2026-12-22. Look-back on settled markets. Not a verdict, not pre-registered, no capital, kelly 0.

## Answer

- **Props (NFL, NBA, NHL pooled) are priced almost exactly right.** At 6 h, 2 h and 30 min the realized rate is within 0.7¢ of the mid in every price bucket (506 to 660 games). Murphy reliability at 30 min is 0.00001. No favourite-longshot bias to ride or fade there at these horizons.
- **One cell clears the block's bar** (BH q=0.10 on net after the touch and fee): NFL team totals, mid 0.9-1, 2 h before start, buy YES.
- **That cell does not hold up under a further check.** A 2 h quote exists almost only for late-window NFL games, and those games went over heavily in this stretch, at every price level. It reads as a run of high-scoring games, not a price bias. It is registered as DESK-FLB for a forward test, not for trading.

## Net survivor (1 of 1,642 net tests)

| family | bucket | horizon | side | n | games | mean mid | realized | net per contract [95% CI] | net at mid | p |
|---|---|---|---|---|---|---|---|---|---|---|
| NFL_TEAMTOTAL | 0.9-1 | 2h | YES | 148 | 33 | 0.952 | 0.993 | +0.031 [+0.017, +0.039] | +0.038 | 2.4e-05 |

### Robustness the block asked for

- **Month:** November +0.025 (n=85, 18 games); December +0.039 (n=63, 15 games). Both positive.
- **Sport / series:** NFL team totals only. The same bucket pooled over NFL, NBA and NHL team totals is not a survivor: net -0.007 at 2 h (395 games), -0.003 at 30 min (460 games). NBA and NHL are negative at 24 h, 2 h and 30 min.
- **Touch, not mid:** positive at the touch.

### Further checks (chosen after seeing the result; `robustness.py`)

- **Game selection.** NFL capture runs 17:05-23:45Z, so only later kickoffs have a 2 h quote. NFL team totals, all buckets, 30 min: games with a 2 h quote realized **+7.7¢** above mid (32 games); the other games **-2.1¢** (65 games). NFL game totals: +13.7¢ against -3.7¢. The gap is already there at 24 h.
- **Direction, not favourite-longshot.** In the 2 h games the 0-0.1 bucket also resolved YES more often than priced (30 min: +4.2¢). Favourite-longshot bias predicts the opposite at that end.
- **The p-value is too small.** The cell lost once in 148 rungs, and a cluster t-test is unreliable with almost no failures. One rung per game gives 33 of 33 YES at a mean mid of 0.951. If the mid is right, that happens with probability about 0.19.
- **What is left:** at 30 min the other 65 games still show the top bucket at +2.1¢ (se 1.0) and the bottom at -2.2¢ (se 1.3). That is the favourite-longshot shape, about 1.7 to 2 standard errors, in a split chosen after the fact. A lead only.

## Calibration survivors (realized against mid, 3 of 821 tests)

| family | bucket | horizon | n | games | realized - mid [95% CI] | net YES | read |
|---|---|---|---|---|---|---|---|
| NFL_TEAMTOTAL | 0.9-1 | 2h | 148 | 33 | +0.041 [+0.027, +0.049] | +0.031 | the net survivor |
| NFL_TEAMTOTAL | 0.9-1 | 30m | 425 | 97 | +0.027 [+0.012, +0.039] | +0.018 | positive at the touch, did not pass net BH |
| NFL_TOTAL | 0.4-0.6 | 2h | 157 | 33 | +0.280 [+0.145, +0.400] | +0.257 | game selection: +0.08 (not significant) at 24 h and 30 min on 90 and 97 games; did not pass net BH |

## Murphy decomposition, pooled families at 30 min

| family | n | games | Brier | reliability | resolution |
|---|---|---|---|---|---|
| props | 130,221 | 660 | 0.149 | 0.00001 | 0.072 |
| team total | 17,813 | 750 | 0.153 | 0.00007 | 0.095 |
| total | 13,939 | 750 | 0.153 | 0.00010 | 0.095 |
| spread | 11,260 | 605 | 0.153 | 0.00016 | 0.038 |
| game winner | 1,498 | 749 | 0.219 | 0.00029 | 0.027 |

Every horizon and the MLB cells are in `results.json`. MLB 2026 postseason has 5 to 22 games, too few to read.

## What was measured

- **Rows:** 510,294 (market x horizon); 501,335 used; 8,959 dropped for a spread over 0.10. 219,159 settled markets, 179,352 with a two-sided quote at some horizon.
- **Set:** NFL, NBA, NHL game lines and props settled since 2026-11-06; MLB 2026 postseason in its own `MLB_` families.
- **Price:** archive mid at 24 h, 6 h, 2 h, 30 min before the real start (Kalshi `/milestones`), last capture no more than 1 h stale.
- **Outcome:** Kalshi public settled-market result, classified by `kalshi_results.classify`. Voids and scalar results dropped.
- **Net:** buy YES or NO at mid plus half the spread, taker fee from `exec_backfill` (at 100 contracts).
- **Family count:** sport x series and pooled families, one BH pass for calibration and one for net. Testable cell: at least 20 games and at least 5 expected wins and 5 expected losses.
- **Sealed:** every NFL/NBA spread and NHL puck line game from 2026-12-14 dropped before being kept (66, 29, 18 markets). Test: `tests/test_w170_1_calibration_seal.py`.

## Not verified / limits

- **6 h and 2 h are thin for NFL** (9 and 33 games) because of capture hours. 30 min also misses late night games.
- **Clustering is by game only.** A high-scoring weekend moves many games together, so intervals are too narrow.
- **One NFL season, about seven weeks.** Nothing here says the pattern, or its absence, lasts.
- **Fills:** quoted touch only; depth and fill probability not measured. Maker orders not measured.
- **Selection:** markets with no two-sided quote are missing, which likely drops many far tails.
- **Start times** come from Kalshi milestones and were not cross-checked against league schedules.
- **LEAF-MAP-FWD:** this reads outcomes of games since 11-06 at market level, as the block asks. It scores no frozen arm; that test's first look was 12-05.
- Literature was read as search excerpts, not full texts.

## Against the literature

Published Kalshi work finds a favourite-longshot bias, stronger for takers, mostly across all categories and often far from expiry. Sports near the start look much flatter here for props.

Sources:
- [Bürgi, Deng & Whelan, Makers and Takers (ifo)](https://www.ifo.de/en/cesifo/publications/2026/working-paper/makers-and-takers-economics-kalshi-prediction-market)
- [CEPR column on the same work](https://cepr.org/index%2Ephp/voxeu/columns/economics-kalshi-prediction-market)
- [GWU working paper 2026-001](https://www2.gwu.edu/~forcpgm/2026-001.pdf)
- [Le 2026, calibration varies by domain](https://arxiv.org/html/2602.19520v1)
- [Prices, Probabilities, and Parlays](https://arxiv.org/pdf/2607.14430)
- [Whelan, Betfair maker/taker](https://www.karlwhelan.com/Papers/Betfair.pdf)
- [Page & Clemen 2013](https://people.duke.edu/~clemen/bio/Published%20Papers/45.PredictionMarkets-Page&Clemen-EJ-2013.pdf)

## Methods and their failure modes

- **M1 reliability / Murphy:** no model is fitted, so no fit-date scoring; rungs clustered by game; judged net at the touch; price is one a bet could get (before start, not the close).
- **M4 BH:** all cells defined before results and all counted; one look. The survivor is reported with the family count.
- **M7 favourite-longshot:** checked both tails for a mechanism; the survivor fails it (both ends move the same way).

## Rebuild

```
python builder.py <PRICE_ARCHIVE dir>   # needs network for Kalshi public reads; about 20 min; caches in cache/
python measure.py                                   # results.json, charts/
python robustness.py
```

## Add-on (a): SW-10's earned leaf, `L|NFL|NFL_SPREAD|T3|4|down`
Leaf: NFL spread, 15-60 min before kickoff, favoured side >= 80c (in practice NO, YES <= 0.20), YES mid fell >= 0.5c.

**Still earning? Not on the games since its look.** Source: box `earned_leaf_read`, as of 2026-12-17 04:21Z (the latest).

| Sample | games | rows | net per contract | 90% interval |
|---|---|---|---|---|
| Frozen look (to 12-05) | 39 | 116 | +0.0750 | [+0.0448, +0.1041] |
| Since the look (descriptive, not a second look) | 18 | 37 | -0.0832 | [-0.2236, +0.0576] |
| All, row-weighted (derived from the two rows) | 57 | 153 | +0.0367 | not computed |

The mirrored decay watch has not alarmed (E against zero 0.80, alarm at 10): that reads "not shown to have faded", never "confirmed". Demo: 14 taker orders since 12-08, all 14 with a venue fill (box `e1_restated_read`, 12-17); their P&L was not read.

**Same effect as this study?** Same price bucket (buckets 0-0.1 and 0.1-0.25, horizon 30m), but the bucket alone does not carry it. NFL spread, YES <= 0.20, buying NO, games before the 12-14 seal:

| Sample | n | games | realized - mid (95% half-width) | NO at the touch |
|---|---|---|---|---|
| 24h, all | 844 | 76 | -0.029 (0.036) | +0.015 |
| 2h, all | 291 | 26 | -0.005 (0.060) | -0.007 |
| 30m, all | 888 | 80 | -0.028 (0.036) | +0.016 |
| 30m, before the 12-05 look cut | 602 | 54 | -0.048 (0.037) | +0.036 |
| 30m, after the cut to 12-13 | 286 | 26 | +0.013 (0.080) | -0.025 |
| 30m, pre-cut, mid fell >= 0.5c from 2h (proxy) | 21 | 9 | -0.111 (0.024) | +0.098 |
| 30m, pre-cut, did not fall | 181 | 18 | -0.003 (0.081) | -0.009 |

Read: the unconditional bucket leans the leaf's way before the cut and the other way after, and is not a BH survivor. The gain sits where the favourite firmed. The last two rows are post hoc, use a proxy for the leaf's move (2h to 30m, not the previous shadow row; only late-window games have a 2h quote) and the 21-row row has no losses, so its interval is far too narrow.

## Add-on (b): draft pre-registration
`PREREG_H-FLB-TT-1.md` (DRAFT, not frozen), scorer `scorer_flb.py`, read-only key `flb_confirm_read`. Forward from 2026-12-23, effect +0.0154 (half), looks at 350 / 700 / 1,050 games. **Recommendation: do not freeze it as it stands.** At the judged effect it needs about 11 seasons at the current capture, about 4 if every game had a 2 h quote.
