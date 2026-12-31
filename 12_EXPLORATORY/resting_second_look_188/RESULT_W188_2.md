# W188.2: waiting for our price on unders, the second look

2026-12-31 (UTC). SHADOW research. No order of any kind, nothing installed, $0 spent. Rule, sample and tests: `SPEC.md`, committed before any price, with two amendments before the score. Judged once.

## Verdict

| Question | Games | Orders | Filled (worst / best) | Worth per order | Error | 90% lower bound | p after Holm | Halves | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Q1: baseball total bases and home run unders | | | | | | | 1.0 (entered) | | **not run, data terms** |
| Q2: football receptions, receiving yards and rushing yards unders | 224 | 1,441 | 68% / 80% | **+0.29c** | 1.44c | -1.57c | 0.842 | +1.25c / +0.92c | **short** |

Neither question passed. No choices file, no declaration text for a forward record.

- **Short** means too few games to show a 2c effect: it needs about 722 games, and there were 224. The test could show about +3.6c. A gain of one or two cents is not ruled out.
- At the best place in line the same orders are worth -1.04c [-3.14, +0.94]. The gain at the worst place is not steady under the fill assumption.
- **The halves are not a split of the games.** Each kind is cut by date separately (162 and 100 games), so one game can sit in both, and both halves can exceed the whole.
- **Baseball:** the operator stopped it (MLB's terms bar scripted collection). Total bases unders, the one near miss of 186.4, stays unjudged.

## Beside the verdict, never judged

| Kind, under | Games | Orders | Filled | Worth, c (90% range) | Halves, c | Played only, c | At the ask, c |
|---|---|---|---|---|---|---|---|
| Receptions (from 11-01) | 113 | 317 | 63% | +2.84 (-0.52, +6.17) | +5.63 / -0.81 | +2.25 | -0.38 |
| Receiving yards | 214 | 838 | 69% | -1.20 (-3.36, +0.93) | -3.54 / +1.73 | -1.29 | -5.40 |
| Rushing yards | 149 | 286 | 73% | +1.00 (-2.17, +4.37) | +4.84 / -4.10 | +0.93 | -3.16 |

Overs: receptions -2.26c (-4.72, +0.14), receiving yards +0.97c (-0.32, +2.25), rushing yards -0.66c (-3.25, +1.91).

Players who did not play: 69 under orders, 37 filled. They change no kind's sign.

Price ranges are in `RESULT.json`. The largest (rushing yards, mid 35-50c, +5.63c; 15-35c, -8.16c) are two of nine cells and point opposite ways.

## Does "retail overpays for the over" hold in three sports?

**Not shown.** A resting under passed on one past NBA season (184.3, points and threes). Baseball has no judged pass (186.4) and was not run here. Football is +0.29c and short. None of these tests measures the over being overpriced directly.

## Decisions counted

One football slate, 2026-10-04 (14 games, 179 quoted markets, in sample): the wait arm would rest on **0 before and 0 after**. Choices changed: none. NBA is untouched.

## What travelled

- **Down:** `decision_trees/lessons/resting_nfl_w188_2.jsonl`, 12 rows (3 kinds and their price ranges), all `passed: false`, so the wait arm never answers on them. Receptions replaces 186.4's September-October row as the newest.
- **Across:** the line above.
- **Back up:** the cost lessons now hold rushing yards and receiving yards, which had no resting row from this season.

## Checks

- 240 games, 5,894 markets, no 404; 641 markets have no one-minute row and get no order.
- 200 drawn markets against nflverse: 191 compared, 0 differ; 9 without a box row did not play.
- Kalshi calls: 5,961 of 20,000. Raw data 29 MB in `_raw/` (this Mac only, not committed). That includes one MLB schedule file and 245 box scores pulled before the stop, which nothing reads.

## Not verified

- Queue place and depth: fills are a proxy (a print through our price), and no order of ours exists.
- 186.4's statsapi-based numbers were not re-checked.
- Box scores for the 200 drawn came from nflverse only, one source.
