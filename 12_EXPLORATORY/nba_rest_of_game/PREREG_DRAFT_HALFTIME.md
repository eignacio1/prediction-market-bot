# DRAFT, not frozen: NBA half-time winner leaf (H-NBA-HALF-2)

Status: DRAFT for Earl. Nothing is logging. No rows exist. No orders, Kelly 0. Freezing it is a separate, named act.

## Where it comes from (post hoc, so it can only be tested forward)
W176.2, 164 games of 2025-26: the half-time winner mid moved AWAY from the engine's price (slope of move on gap -0.63 [-1.20, -0.06];
sign(gap) x move -1.52c [-3.58, +0.71]). "Move toward the engine" is closed (H-NBA-HALF-1). The opposite direction was seen after looking.

## Claim
From the half-time minute to the end of Q3 the winner mid moves in the direction away from the engine's price (the arm is momentum:
side with the market against the engine).

## Leaf and population
NBA moneyline, T4 half time. Every regular-season and playoff game with a two-sided winner quote (spread <= 10c) at the half-time minute,
from the freeze date on. One row a game, home side. Gap = engine home-win price - mid. Engine: `rest_of_game.draw_rest`, table frozen by
`table_id`, pre-game means = last pre-tip Kalshi mids (as in `price.py`), `sd_margin=None`.

## Measure
Primary: mean of -sign(gap) x (mid at end of Q3 - mid from a different quote at least 2 minutes after the half-time minute), game-clustered
90% interval. SUPPORTED only if wholly above 0. Reported beside, not the verdict: one settled bet a game at the ask net of fee, away from
the engine; the same measure for the plain walk.

## Size and look
One look at 600 usable games, none before. Move SD in W176.2 was 16.7c, so 600 games see about 1.7c (80% power, 90% two-sided).

## Modal outcome
Not supported. The point estimate (about 1.5c) is below what 600 games see, and smaller than a half-spread plus the taker fee (about
2 to 3c), so even a supported result would say NO BET as a taker; it would only matter to a resting order.

## Before it can be frozen
No runner reads a live NBA score and clock into this engine or logs a half-time row. That runner, its registry entry and its memory cost
come first. It also needs a T4 half-time (boundary) cell for NBA_MONEYLINE; none is seeded.
