# DRAFT, not frozen — H-NHL-PLAYER-1: NHL player points, goals and assists, pooled (W175.2)

**Status:** DRAFT for the window. No forward row exists. Nothing here is a capital rule; Kelly 0.

- **Question.** On NHL player ladders, do contracts our price marks above the ask plus fee settle above that cost?
- **Population.** `nhl_player_goals`, `nhl_player_points`, `nhl_player_assists`, bands T1-T3, pooled; the stat is a stratum. Only rows written after the freeze, with the
  switch on and the player in the draws. One entry per contract (the first decision row). Games from the 2026-27 regular season.
- **Arm (entry rule).** Fade arm: buy the side whose draws probability exceeds its ask plus the exact fee. Held to settlement. A player who never enters is dropped
  (Kalshi resolves at a fair price).
- **Statistic.** Mean net per contract after entry price and fee, 90% interval clustered by game (`quant/inference.py cluster_bootstrap`).
- **Looks.** Game counts 150 / 300 / 450 settled games with an entry, O'Brien-Fleming, alpha 0.05; no score read below a look. These counts are ASSUMED, not derived:
  at sd 0.40 a contract, 10 entries a game and a design effect of 2, the standard error at 300 games is about 1.0c. The window recomputes them from the first
  month's counts (not outcomes) before freezing.
- **Modal outcome expected.** Interval spans zero or sits below it: the layer's mean price is within 1.1c of the mid and has no information the market lacks.
- **Consequence.** A crossing is a candidate arm (own pre-registration for stakes, ADR-0076). Otherwise: "hypothesis closed (H-NHL-PLAYER-1, parked for R&D)".
- **Not included.** Combos (GG-2155), saves, assists shape calibration (unmeasured: no assists quotes in the collected file).
