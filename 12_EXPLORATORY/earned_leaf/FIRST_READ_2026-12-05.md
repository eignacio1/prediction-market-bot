# First box read of the earned-leaf watch (W146.1), 2026-12-05T17:25Z

Source: box task `earned_leaf_read` (`04_EXECUTION/BOX_TASKS/results/20261205T1725Z_earned_leaf_read.md`), box at 86d1dc0b. Pre-registration: `PREREG_DECAY_WATCH_W146_1.md` (unchanged). Values as printed.

| Item | Result |
|---|---|
| Baseline reconciles with the recorded look | **Yes**: 39 games, 116 rows, mean +0.0750 (the look stands; nothing recomputed) |
| Post-look games | **0**. The next NFL slate is Thu 12-10. Both watches sit at E = 1.0, no increments, no alarm. Nothing is "confirmed"; there is no data yet |
| Side mix of the 116 leaf rows | 114 NO, 2 YES-favoured (the fit was all NO) |
| Closing-line value | **Not measurable.** All 116 leaf rows are their ticker's last shadow row, so no later quote exists. The PREREG's expectation that CLV would be positive cannot be tested from shadow rows. GG-2058 |
| Capacity at the far touch (paper, taker) | Median touch 12,832 contracts per position (p25 2,328; p75 21,759); 13.0 qualifying games a week; 2.97 positions a game. **Median size: $22.2k to $37.2k a week; careful (p25) size: $4.0k to $6.8k a week**; 5.18 regular-season weeks left |
| Peak RSS of the read | 21.8 MB (bound 60 MB), 28,002 lines scanned, 3,344 NFL spread rows kept |

## Read the capacity number carefully
It is the **market's** ceiling at the touch, not what the bot may take. It assumes taking the whole touch on every position. `c4_risk_engine/risk.py` caps single-event exposure at $500, and demo orders are one flat stake, so the bot-side number is far smaller. I did not check that the size field is in contracts rather than dollars (the shadow runner stores `*_size_fp` as a float); the 12.8k median is large enough that this should be confirmed before the number is quoted anywhere.
