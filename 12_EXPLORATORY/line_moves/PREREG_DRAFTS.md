# DRAFT — NOT FROZEN. W170.4 DESK-MOVE follow-ups

Freezing is the strategic window's call. Nothing below accrues until a frozen copy is committed. Kelly 0, no orders.
Both populations are MLB, so neither can accrue before the 2027 season (April 2027). Only games starting after the freeze commit count.

## H-MOVE-WAIT-1 (outcome-free)

- **Claim.** After a mid move of 2 ticks or more over 6 h, seen 6 to 24 h before first pitch, waiting to 0-2 h lowers price plus fee on
  the side RIDE would have bought.
- **Cells.** KXMLBF3 and KXMLBF5SPREAD. KXMLBTEAMTOTAL is left to H-DESK-LATE-MLB-1.
- **Opportunity.** Per ticker, the first qualifying snapshot (`line_moves.moves_of`, k=2, window 6h, bucket h6_24); later price = the
  first snapshot within 2 h of first pitch. A ticker without a later snapshot is dropped and counted.
- **Statistic.** d = (price + fee at the move snapshot) − (price + fee at the later snapshot), same side. The result cancels.
- **Inference.** Game-clustered bootstrap. One look per cell at 170 games. Pass: the one-sided 97.5% lower bound of d is above 0
  (two cells, Bonferroni from 0.05). Otherwise the hypothesis is closed, parked for R&D.
- **Explore values (basis, not evidence).** F3 d +1.9¢ [+1.6, +2.2], 351 games. F5 run line d +1.0¢ [+0.7, +1.3], 360 games.
- **Modal outcome: pass.** A pass says waiting is cheaper. It does not say the side held makes money, and it does not show the move
  matters: without a move d is +1.3¢ and +0.5¢ in the same cells (`wait_after_move.py`).

## H-MOVE-FADE-1 (needs outcomes)

- **Claim.** In MLB first-3-innings winner, after a move of 4 ticks or more over 1 h seen 6 to 24 h before first pitch, fading the move
  nets more than riding and nets above zero.
- **Cell.** KXMLBF3 / k4 / 1h / h6_24.
- **Statistic.** net(fade) − net(ride), and net(fade). No outcome-free form exists: the two policies hold different sides.
- **Inference.** Game-clustered bootstrap, one look at 550 games, one-sided 0.05. Pass needs both lower bounds above 0.
- **Explore values.** Difference +3.0¢ [+0.5, +5.4], own net −5.6¢ [−7.6, −3.6], median spread 8¢. At spreads of 4¢ or less the
  difference is +1.2¢ [−3.6, +6.0] on 281 games.
- **Modal outcome: hypothesis closed.** The own-net condition would need a swing of more than 5.6¢ from the explore value.

## Forward key

`desk_move_read` (a read-only box key, the same shape as `desk_confirm_read`). Not wired: wire it, with its scorer, in the freeze commit.
