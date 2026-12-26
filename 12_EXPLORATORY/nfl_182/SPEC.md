# W182.3 - the NFL simulated game: our centre, right links (SPEC, committed before any code, pull or score)

## Expert sheet

**Who:** head of NFL simulation at a syndicate (stated role, not a real person).

**What they do:**
- Allocate inside the simulated game: team volume first, then players compete for it (shares that vary game to game), so teammates are
  substitutes and a back's carries carry both his yards and his touchdown.
- Judge a joint model pair class by pair class against history (simulated P(both) - P(a)P(b) against the measured one), at median lines.
- Change the dependence without moving a single price that was already right (keep each player's own distribution, change only who
  rises with whom).
- Read a re-weighted second opinion only with its effective number of games beside it.

**What they reject:**
- A joint price from games where two receivers both have big days because a team factor is too strong.
- A link fix that moves singles.
- Our own total sold as information (it adds nothing to the close, t -0.5, so the total stays the market's).
- Tuning on the seasons that judge.

**Numbers they would use** (measured links, cents, 2021-25, `12_EXPLORATORY/parlay_181/links.json`, 1,359 games): receivers mates -0.53,
opponents +0.50; passer x own receiver +5.06; passer x own receiver's touchdown +2.00; back's rushing yards x his touchdown +6.54;
touchdowns mates -0.49, opponents +0.33; receiving yards x opponent's touchdown +0.52.

**Web search (12-25, one query, standard):** sportsbook pages only (same game parlay pricing from leg odds plus a correlation
adjustment); no method source found. Methods come from METHODS_LIBRARY M6/M7 and this repo's 181.6 measurements.

## Declared before any score

**Links.** Eight pair classes, legs built as `parlay_181/history.py` builds them (passer, top 4 receivers by trailing yards, top 2
rushers, sportsbook-like lines), link = mean of P(both) - P(a)P(b) over pairs, standard error clustered by game:
RECYDSxRECYDS mates, RECYDSxRECYDS opps, PASSYDSxRECYDS mates, PASSYDSxTD mates, RSHYDSxTD same, TDxTD mates, TDxTD opps, RECYDSxTD opps.

**Layer measured.** What the server runs since 12-26: `draws_adapter.nfl_game_draws` with `PM_NFL_PLAYER_USAGE` and `PM_NFL_SIM_V4` on
(the v3 play-by-play player tap), closing spread and total, point-in-time roster and usage table per week, no weather or matchup book
(stand-in, stated in the result). Not the analytic `player_layer.py` layer 181.6 measured. If GG-2189's numbers (receiver mates 6.1c,
back x his touchdown 1.0c) do not reproduce on this layer, the result says so in its first line.

**"Inside its range":** |simulated - history| <= max(0.75c, 3 x history's se) on the 2024-25 games. History's range is measured on the same
2024-25 games' outcomes against the same legs; the 2021-25 number is reported beside it.

**Fit 2021-2023 only. Judge 2024-2025 once.** REG and playoff games of those seasons with a spread line; nothing on or after 2026-11-01.

**Mechanisms allowed** (chosen on 2021-23; every version tried is listed with its number; one declared version is judged):
(a) per-draw share noise for targets (kappa_rec) and carries (kappa_rush), Dirichlet around today's shares, so teammates compete and a
back's workload moves his yards and his touchdown together; (b) a goal-line carry / target share for touchdowns; (c) a team passing
day (one per-draw passing multiplier) if receivers-to-passer is too weak; (d) marginal-preserving reorder: each player stat keeps today's
exact values and only takes the order (ranks) of the changed simulation, so singles cannot move.

**Singles bar:** each player's own price moves < 0.5c on average; any that do not are named.

**Log loss (step 5):** the accepted pairs (mates PASSYDSxRECYDS, PASSYDSxTD, RECYDS mates, RECYDSxTD opps, RSHYDSxTD, TDxTD mates, and
TDxTD opps, RECYDS opps) priced from the games against P(a) x P(b), with a game-clustered interval.

**Own centre (step 6):** same draws re-weighted to our margin (PM_NFL_GAME_RATING's number, numeric) and the market's total; rows in
`exp_output/BOARD_OWN_CENTRE/` only; switch `PM_NFL_OWN_CENTRE`, OFF; each row carries the effective number of games. Link fix switch
`PM_NFL_LINKS`, OFF, byte-identical when off. Logging only: no order, no install, Kelly 0.

**Bar:** >= 6 of 8 links inside range with singles held; our-centre rows for one full replayed slate. Reported separately.
