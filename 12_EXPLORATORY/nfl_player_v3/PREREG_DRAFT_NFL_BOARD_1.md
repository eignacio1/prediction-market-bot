# PREREG DRAFT: H-NFL-BOARD-1, router(engine p) vs router(serving p) on the existing NFL cells (W160.5, B-198(b))

**DRAFT FOR EARL. NOT FROZEN. NO FORWARD ROW IS LOGGED OR READ AGAINST IT.** Drafted 2026-12-15. **Last reviewed:** 2026-12-15.
Freezes only when approved by name (window under the 12-08 delegation; a change of what SERVES a cell is Earl's). Then committed as `PREREG_NFL_BOARD_1.md` with the first-game date F.
Reads no forward row of any COMMON_RULES_W160 rule-3 test (no NFL row from 2026-11-12 00:25Z, no KXNFLTOTAL row after 2026-10-27). Serves DOCTRINE §1 unit of testing (B-198).

## 1. Mechanism
**H-NFL-BOARD-1.** On the four NFL game families (moneyline, spread, game total, team total), the arm chosen by the router when fed the **board_v3 engine p** earns
more pooled net per contract, after costs, held to settlement, than the arm chosen when fed the **serving p** (what serves each cell today; unchanged by this test).
Both routers run on the SAME games and the SAME quotes (160.1's dual-p routing record), so the statistic is a paired per-game difference d = net(router(engine)) - net(router(serving)).
Pooled across all four families and every leaf, tested once, one-sided alpha 0.05, 80% power. Engine p enters the router and nothing else: no order, Kelly 0, demo only.

## 2. Power, honestly (the binding constraint)
- NFL games left: weeks 16-18 are 14-16 games a week; **about 45 games**: if approved so that F = 2026-12-22, the regular season (ends 01-10) leaves **~45 games** (Dec 22-Jan 10: 3 slates), and the postseason adds 13 (to 2027-02-14).
- **sd of d is NOT measured.** The committed NFL spread table gives sd of one router's net per game = **0.288 over 28 games** (POOLED_1 §1). d's sd = 0.288 * sqrt(2(1 - rho)); rho between the two routers' nets is unknown (they share quotes and mostly share arms).
- Smallest |d| per contract detectable at 80% power, one-sided 0.05, ~ 2.5 * sd_d / sqrt(n):

| rho (unmeasured) | sd_d | n = 45 (reg. season) | n = 58 (through the postseason) | games needed for +0.03 |
|---|---|---|---|---|
| 0.5 | 0.288 | **0.107** | 0.095 | 576 |
| 0.8 | 0.182 | 0.068 | 0.060 | 231 |
| 0.9 | 0.129 | 0.048 | 0.042 | 115 |

- **So this season cannot decide +0.03. It can decide only a large effect (+0.05 to +0.11) and only if the routers are highly correlated.** The pre-registered reading at the decision date is therefore mostly UNDECIDED with these numbers printed; the test is drafted because (a) a second look at next season's 285 games carries over unchanged (alpha spent by one-sided sequential boundary, five looks at 20/40/60/80/100% of n_max = 231, the rho = 0.8 case), and (b) a measured rho from the first ~20 paired games (printed, not tested) sets the real n_max.
- **Decision date: 2027-01-12 (first Tuesday after the regular season) for look 1 and the postseason read 2027-02-16; if n < the look's n, UNDECIDED with n, sd_d and the smallest detectable |d| printed.** Hard stop 2027-02-16 (this season's last NFL game 02-14). Continues next season on the same rule.

## 3. Rule, unit, rows
- Rows: NFL game-family shadow rows with start >= F, settled, deduped as `retro_route.dedupe`, carrying BOTH `p_yes_serving` and `p_yes_engine` (160.1's ledger). A game missing either p is counted and excluded, never imputed.
- Position per router: its chosen arm (ride / fade / momentum / no bet) at the taker touch, exact fee, held to settlement, **paper rows at the touch, not fills (GG-527)**. Unit: the game (mean over its positions; no position = 0, counted).
- Report beside, no boundary: per-arm nets of each router, share of games where the two routers pick different arms (this is the whole effect: if it is small the test says so), engine vs serving Brier last.

## 4. Modal outcome (before the data)
**UNDECIDED at 2027-02-16 (about 8 in 10).** Prior over the true paired difference: 0 (45%), +0.01 to +0.03 (40%), +0.05 or more (15%); with the crossing probabilities above, P(cross this season) is about 0.12.

## 5. Reading
Crossed: engine p is a candidate to serve the family (a stake or a serving change needs Earl and its own PREREG). Not crossed: "router(engine) vs router(serving) hypothesis closed for 2026-27 (H-NFL-BOARD-1, parked for R&D, continues 2027)". Nothing closes: no cell, market or arm. Never "no edge".

## 6. Not in this draft / open for Earl
- Not built: the dual-p ledger and runner are 160.1's (default OFF, memory-gated: the window switches on). The NFL engine's p for the four families needs `PM_NFL_ENGINE_V3` ON in that runner; **v3 has no 2026-27 game-family p on file today.**
- Earl decides: (a) approval by name and F; (b) whether to run a test that cannot decide this season (alternative: skip to a shadow log only and freeze the test in August 2027 with a measured rho); (c) whether "serving p" for moneyline is the EXP-036 price or the router v2 price (this draft: whatever 160.1's record labels `serving`).
- Not verified: rho, sd_d; the claim that 45 games remain (box schedule not read); that both p's exist for the same quote.
