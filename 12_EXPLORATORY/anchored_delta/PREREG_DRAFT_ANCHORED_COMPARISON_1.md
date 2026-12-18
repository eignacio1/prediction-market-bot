# PREREG DRAFT — H-ANCHOR-CMP-1: router(anchored p + the engine-vs-market delta split) vs router(serving p), pooled (W161.5)

> **SUPERSEDED 2026-12-18 (W162.4) by `PREREG_FINAL_H-ANCHOR-CMP-1.md`** (one merged test; arms fixed from pre-floor rows; sd, boundary and date re-derived). Kept as written for the record.

**DRAFT FOR EARL, brought by the window at wave close. NOT FROZEN. NO FORWARD ROW EXISTS OR WAS READ.** Written 2026-12-17. **Last reviewed:** 2026-12-17.
It REPLACES the comparison in `PREREG_DRAFT_NBA_BOARD_1.md` / `NHL_BOARD_1` / `NFL_BOARD_1` (router(raw engine p) vs router(serving p)), as the W161 shape memo holds (approve nothing that gap 1 obsoletes). It is written beside them, not over them: the window decides which to freeze.

## 1. Hypothesis (one test; a loss closes only this test: "hypothesis closed (EXP-id, parked for R&D)")
**H-ANCHOR-CMP-1.** Routing each liquid game market with `p_anchored` (the engine's draws reweighted to the quotes at decision time, `board_draws/anchor.py`) AND the pre-registered delta split below earns more **net per contract, after costs, held out, game-clustered** than routing the same market with `p_serving`, through the same router, quote and costs. Only the `p` and the split differ.
**The split (one mechanism, B-198):** key 1 = RAW engine p minus devigged market p, in the five bins of `delta_split.py` (<-0.05, -0.05..-0.02, |d|<=0.02, 0.02..0.05, >0.05). The anchored p equals the market on a liquid leg, so it carries no signal there; the raw delta is the signal, the anchored p is the price for everything the market does not quote. The split's arm per bin is fixed at freeze from the first look, not from this draft. Key 2 (anchored p minus a retail quote on illiquid legs and parlays) is **counts only here**: it is the pot-of-gold key and gets its own test once quotes are logged.

## 2. Unit, level, pooling
Mechanism level: ONE pooled contrast over every row where the two routes differ in arm or side, pooled across NBA / NFL / NHL families that have both a serving price and a quote; family is a stratum. Unit = game. Rows where both routes agree add 0 to the contrast and are counted. Statistic: mean over games of the per-game mean of net(route on anchored+split) - net(route on serving). Sequential, one look per 100 new games after the first. Brier / log loss reported last, never the verdict.

## 3. What was measured (exploratory, report only; 397 admissible NBA games, 2026-02-11 .. 2026-04-12, real quotes at tip - 1 h)
| quantity | value |
|---|---|
| route(raw engine p) mean net per game, FADE entries via `net_edge`, taker fee | -0.054 |
| route(serving p, EXP-038) mean net per game | -0.058 |
| contrast engine - serving, per game | +0.0035, 90% game-clustered [-0.029, +0.035] |
| **sd of the per-game contrast** | **0.391** (the NBA draft assumed 0.189 to 0.30: it understates) |
| games where the two routes differ | 135 of 397 |
| bin engine << market (< -0.05): 164 games, all entered | -0.082 per game [-0.124, -0.037] |
| bin engine >> market (> 0.05): 160 games, all entered | -0.057 per game [-0.109, -0.007] |
| three inner bins (73 games) | spans zero (n 18 / 18 / 37, 15 / 18 / 2 entries) |
Reading, no verdict: entering against the quote on the raw engine delta, in either direction, nets below zero after costs in the two outer bins; routed to ride / no bet in those leaves. The anchored contrast's own sd is NOT measured (161.2's `anchor()` had not landed): 0.391 is the raw-engine bound.
**Not measured here:** spread / total deltas (no real quote cache; 161.2's candles), NFL, NHL, any anchored p.

## 4. Detectable effect and decision date
n needed for 80% power, one-sided 0.05, sd 0.391: effect 0.06 -> 263 games; 0.05 -> 379; 0.04 -> 591; 0.03 -> 1,051. NBA volume 49 games a week from 2027-01-04 (ASSUMED start; ASSUMED season end 2027-04-12, not verified): 263 games ~ 2027-02-10; 379 ~ 2027-02-27; 591 ~ 2027-03-29; 1,051 ~ 2027-06-03 (**past the regular season**). By season end (~686 games) the MDE is **0.037**. If the sd of the anchored contrast is 0.30, MDE at 686 games is 0.028.
**Decision date: the first sequential look with n >= 379 games (detectable 0.05 at sd 0.391), no later than the last regular-season game; a smaller true effect than 0.037 is "not judged this season", printed at freeze.** If logging starts after 2027-02-15, n >= 379 is not reachable and the draft says so at freeze.
Per split bin (not a test unit): the outer bins hold ~40% of games each, 40 entries a week pooled at 49 games a week; at sd 0.365 per entry, effect 0.05 needs 331 entries (~8 weeks), 0.03 needs 918 (~23 weeks). A single bin is reported, never judged.

## 5. Pre-registered modal outcome (P3)
The pooled interval spans zero. Reason: both routes lose after costs on the one family measured (-0.054 / -0.058), the difference between them is +0.0035 with an interval of +-0.03, and anchoring moves the price toward the market the router already trades against.

## 6. Preconditions before it can freeze
161.2's `anchor()` lands with its acceptance test; 161.3's producer logs raw `p_engine`, `p_anchored`, `p_serving`, quotes and `anchor_status` per row; the sd of the anchored contrast and n are re-derived at the freeze commit (section 3 and 4 replaced by those numbers); spread / total delta bins re-measured on 161.2's quote cache; the split's per-bin arms fixed from the first look.
Guardrails: Kelly 0, `orders: false`, demo only, $0; frozen EXP-036/037/038/039/047/045 and every rule-3 test untouched.
