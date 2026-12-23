# PREREG: H-POOLED-1, MODEL_FADE pooled across the handicap-line families (W155.3, B-198(b)) - FROZEN

**FROZEN 2026-12-09.** **Last reviewed:** 2026-12-09. Approved by the strategic window under the operator's 2026-12-08 22:14 PT delegation
(`DECISION_LOG` row 2026-12-09 "Wave 155 window decisions", item 1): a new test; no frozen test's population or measure changes.
Drafted W154.4 (`PREREG_DRAFT_POOLED_1.md`, kept unchanged beside this file); audited independently in W155.3 (fixes below); numbers from `POWER_TABLE.md`
(`power_table.py`, committed files only). Serves DOCTRINE §1 "unit of testing" (B-198, ruled 12-08 19:44 PT) and HYPOTHESIS_DOCTRINE I.6.
**No forward row was read to write this.** Any change after this line is a dated amendment at the bottom, never an edit.

**F (first scored game start) = 2026-12-14T00:00Z.** F guard: F is 2026-12-14 only if this file is on origin/main before 2026-12-14T00:00Z; otherwise F is
the first Monday after the merge, every look moves with it, and that is recorded as the first amendment (the scorer's `F` and the block below change together).

```json
{"hypothesis": "H-POOLED-1", "F_utc": "2026-12-14T00:00:00Z",
 "families": {"NFL": "NFL_SPREAD", "NBA": "NBA_SPREAD", "NHL": "NHL_PUCK_LINE"},
 "n_looks": [118, 235, 353, 470, 587], "boundaries_z": [4.23, 2.89, 2.30, 1.96, 1.74],
 "look_weekday": "Tuesday", "look_hour_utc": 10, "bootstrap": {"n": 2000, "seed": 111, "level": 0.90}}
```
`scripts/pooled_1_look.py` holds the same constants; `tests/test_w155_3_pooled_1_look.py` fails if the two differ.

## 1. The mechanism
**H-POOLED-1.** On every shadow row of the three in-season handicap-line families (NFL_SPREAD, NBA_SPREAD, NHL_PUCK_LINE), the MODEL_FADE arm
(`retro_route.arm_nets`: buy the side whose model probability `p_yes` beats the taker price plus the exact fee; the fade arm's entry rule, DOCTRINE §1) has
a pooled net per contract above zero after costs, held to settlement. An **arm rule pooled across leaves**, tested once, sequentially, with its effect and date stated below.
Chosen over (B) RIDE after a down-move (sd unmeasured, 0.15 to 0.37, decision date anywhere from 12-25 to 02-19, no backward support) and (C) no bet on a ticker's first
row (a spread cost, not a route). A's sd is the only one committed.

**What counts against it, stated plainly.** The three families were picked from W110.5's held-out leads, a selection, and the NHL puck line carried the backward
+0.023 (NHL +0.088 over 66 games, NFL +0.002 over 28, NBA -0.032 over 67; row-pooled, see §3). **That lead did not reproduce forward:** LEAF-MAP-FWD scored the NHL puck-line
MODEL_FADE family lead once on 2026-12-05 (committed `LEAF_MAP_FORWARD_LOOKS.json`, FAM|NHL|NHL_PUCK_LINE): 169 games, mean -0.0353, 90% [-0.0778, +0.0057], hypothesis closed
(LEAF-MAP-FWD, parked for R&D). A real net of +0.01 is crossed 20% of the time. The test is built to find out, not to confirm.

## 2. Rule, unit, rows (all frozen)
- **Rows:** settled shadow rows (`PREGAME_SHADOW/settled`) of the three families (sport and market_type exactly as in the block) with `start_time_utc` >= F. The scorer reads
  `start_time_utc` first and drops every earlier row unread. **Pre-game rows only:** `ts_utc` strictly before `start_time_utc` (an in-play or later row is dropped and counted).
  All bands, all alt and main lines, NFL regular season and playoffs alike; void or postponed games never settle and never count; a push (`y` = 0.5) counts as logged.
- **Dedupe:** as `retro_route.dedupe`: one row per (market_ticker, run_id), first seen wins, in ledger files sorted by name (deterministic), rows with no `y` or an uncrossed/one-sided
  quote dropped before keying. Different run_ids of one ticker are different snapshots and all count.
- **Position:** one deduped row with a positive expected net: YES at the ask or NO at 1 - bid (the taker touch), only if the model net after the exact Kalshi taker fee is positive
  (`money.fee`, per 1-contract order, series from the ticker, prelive, rounded up to a centicent); realised net = `side_net` on the settled `y`, held to settlement.
  Paper rows at the touch, **not fills** (GG-527). Kelly 0, demo only, no order.
- **Unit: the game.** Per-game statistic = the mean net over that game's MODEL_FADE positions. A game enters when all its rows are settled, or 48 h after its start (unsettled
  rows then dropped). A game with no position is counted and reported and carries no weight. Pooled statistic = the equal-weight mean over games with a position.
- **Judged arm: MODEL_FADE only.** No RIDE, FADE or MOMENTUM net, no per-leaf and no per-family mean is computed or printed at any look (§6).

## 3. Looks, boundaries, decision date
- One-sided alpha 0.05, 80% power. z = mean / (s / sqrt(n)), s the running sd of the game means. A boundary is crossed when z >= its boundary. Interval at every look: 90% game-clustered
  bootstrap (seed 111), reported, not a boundary.
- **Five looks at the first n_k = 118 / 235 / 353 / 470 / 587 games with a position, in start order** (ties by game id). Look k uses **exactly those n_k games; a late read adds none.**
  Lan-DeMets O'Brien-Fleming-type spending a(t) = 2(1 - Phi(1.96 / sqrt t)); boundaries frozen at the equal-step values to 2 dp: **z = 4.23, 2.89, 2.30, 1.96, 1.74** (audit: exact recursion
  gives 4.229, 2.888, 2.298, 1.960, 1.739; at the realised fractions n_k/587 the values differ by at most 0.011 z). They are normal boundaries applied to a running-sd z; the t-tail
  inflation is about 0.001 of alpha or less and is accepted.
- **Dates are rules, not guesses.** Look k opens at **10:00 UTC on the first Tuesday on or after the UTC day the n_k-th game (start order) started**, and only once n_k settled games with
  a position exist; it is read once, in order, and no number is read in between (HYPOTHESIS_DOCTRINE I.6). The scorer refuses before that moment and refuses a second read.
  Expected (power-table rates, 12-05 box read; NFL drops out after 01-10): 12-22, 12-29, 01-12, 01-19, 01-26; the NHL Christmas pause, games with no position and settlement lag
  can add a week (look 1 is tight at 118 settled by 12-22).
- **Detectable effect:** +0.03 net per contract at 80% power at look 5 (587 games; exact n_max 583.7). By look: 0.135, 0.070, 0.048, 0.037, 0.030. At the ~1,741 games the three seasons
  reach: +0.017 fixed-sample. P(cross) at a true net of 0 / +0.01 / +0.023 / +0.03 / +0.05: 5% / 21% / 61% / 80% / 99% (exact recursion 5.0 / 20.7 / 61.4 / 80.2 / 99.4).
- **sd, honestly labelled:** 0.287 is the row-pooled, game-clustered scale from three committed held-out tables; **the equal-weight per-game sd of this statistic is not measured.** A
  10 to 15% higher sd needs 21 to 32% more games (710 to 775) and moves look 5 to about 02-02. n_max may be re-planned only before F, from the equal-weight sd on pre-11-12 held-out games
  (`TO RUN` in the handoff); after F it is fixed.
- **Decision date = look 5 by rule**, expected about 2027-01-26 (realistic 01-26 to 02-02); latest 2027-04-13 (the first Tuesday on or after NBA's regular-season end 04-12). If 587 games
  are not reached by then the verdict is UNDECIDED with n, sd and the smallest net that n could see.
- No futility stop and no early stop for harm: a losing look routes the arm away in these leaves; it does not end the logging.

## 4. Modal expected outcome (stated before the data)
**No boundary crossed at any look** (about 6 in 10, a judgement, not data). Prior over the true pooled net: 0 (35%), +0.01 (30%), +0.023 (20%), +0.03 or more (15%); the NHL forward read above
moved weight to zero. P(cross) about 0.33. Expected z at look 5 if no crossing: between 0.5 and 1.7.

## 5. Reading the result (a routing result, not a verdict on a market)
- **Boundary crossed:** MODEL_FADE on handicap lines is a candidate pooled routing rule. A stake proposal needs its own PREREG and the ADR-0076 gates; none here. Kelly stays 0.
- **Not crossed at the decision date:** "MODEL_FADE routed to ride / no bet in these leaves; hypothesis closed (H-POOLED-1, parked for R&D)". Nothing else closes: no cell, market or arm. Never "no edge".
- **UNDECIDED:** printed with n, sd and the smallest net n could see.

## 6. Overlap and multiplicity (disclosed here and in LEAF-MAP-FWD's record)
This re-tests, inside a pool and under its own PREREG, a hypothesis already closed at LEAF-MAP-FWD look 1 (NHL puck-line MODEL_FADE; numbers in §1). **The rows are disjoint:** that read
covers games from 2026-11-12 to about 12-05, this test games from F. LEAF-MAP-FWD also scored leaf-level MODEL_FADE leaves in NBA_SPREAD and NFL_SPREAD (committed look artifact); same
mechanism, different rows. One primary test at alpha 0.05, not pooled into LEAF-MAP-FWD's BH (116 tests, q 0.10). **Until LEAF-MAP-FWD's pending leaves are scored, every look prints the pooled
MODEL_FADE statistic and counts only: nothing per leaf, no RIDE / FADE / MOMENTUM net, no per-family mean.** This PREREG reads none of LEAF-MAP-FWD, LEAF-MAP-V2-FWD, LEAF-KEY-FAV-FWD, H-EXEC-4,
H-DEPTH-NHL-1 or any other COMMON_RULES rule-3 test's rows, and no row from 11-12 to F.

## 7. Secondary measure: closing-line value (early warning only, never a boundary)
CLV per position (`quant/closing_line.py`; `scripts/clv_family_read.py`) pooled per family x arm, never per leaf, may be read beside the primary at a look. **It never crosses a boundary and never
changes the decision** (GG-2075, ruled by the window 12-09). H-MEAS-1 (RESULT 11-23) licenses 1 of 50 family cells, MLB period F3 only; none of NFL / NBA / NHL spread_main or spread_alt is licensed.
A CLV that disagrees in sign with the net is reported, not acted on.

## 8. Tooling and what is not here
- `scripts/pooled_1_look.py`: `--counts` (safe any time: games, positions per family, each look's n and opening moment; no outcome number is computed in that mode) and `--look` (window task on a look
  date: refuses unless now >= the look's moment and n >= n_k, writes `looks/LOOK_<k>.json` once by exclusive create, a second run exits non-zero). Allowlisted box task: counts only. Built OFF: nothing
  runs it on a schedule; no cron, service or switch (Hard Rule 14).
- **Engine version:** `p_yes` as logged. A re-versioned engine in any of the three families mid-test is a dated amendment, not a silent change.
- **Not verified at freeze:** the scorer has run on fixtures only; whether every shadow row of the three families carries `p_yes` and a pre-game `ts_utc`; real games per week; the equal-weight sd.

## Amendments

### Amendment 1, 2026-12-23: hockey is counted (operator ruling 09:12 PT, verbatim: "Yes count hockey.")
- **What was wrong (GG-2169):** section 2 names three families and one folder, `PREGAME_SHADOW/settled`. NHL rows are never written there: quotes go to `data/shadow/nhl/NHL_PUCK_LINE_*.jsonl` and
  results to `settled/` beside them as `outcome`, with no quote. The scorer therefore counted no NHL game.
- **The change:** the scorer also reads those two files and joins them on (market_ticker, run_id). `y` is the logged `outcome`. Everything else is unchanged: F, families, looks, boundaries, dates,
  pre-game rule, dedupe, position rule, unit, 48 h rule, interval, the MODEL_FADE-only print rule.
- **Blind:** written before any look. No look file exists, and no net of this test, pooled or by family, was read by the window or shown to the operator before the ruling. Known beforehand and not hidden: the
  earlier NHL puck-line result in section 1 (-0.0353, LEAF-MAP-FWD, 12-05), which argues against the choice made here, not for it; and game counts (`forward_look_ledger_read` 12-23: 95 games without NHL,
  168 with).
- **Effect on dates:** with hockey the 118th game may already have started, so Look 1 may open at once. The rule in section 3 stands: exactly the first 118 games in start order, read once.
