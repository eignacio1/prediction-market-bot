# Box task `proof_scoreboard_read` — 20261223T065619Z_proof_scoreboard_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T065619Z_proof_scoreboard_read.toml`
- note: SW-12 overnight read
- ran: 2026-12-23T06:59:34Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=400M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/proof_scoreboard.py`

```
[mem-wait] waited 0s; MemAvailable=467MB floor=250MB max_wait=40s
# PROOF scoreboard, 2026-12-23
66 live / frozen / CONFIRM hypotheses. With an n so far: 25. With a next-look date: 27. With a modal outcome: 40.
`<=N games` is an upper bound (games with a settled row since the start). `—` = not carried here; read the pre-registration. Cell-level P1/P2: scripts/distance_to_optimum.py.

| ID | status | population start | n so far | n needed | next look | pre-registered modal outcome |
|---|---|---|---|---|---|---|
| H-ROUTER-2 | LOOKING | — | — | e-process, no fixed n | weekly | NO_BET on essentially every forward row through NFL 2026-27 |
| H-POOLED-1 | PRE-REGISTERED | 2026-12-14 | <=85 games | 587 games with a position | first Tue on/after each of 5 look sizes | no boundary crossed at any look (~6 in 10) |
| EXP-W117.1 | COLLECTING | 2026-11-18 | — | 100 resolved orders and 20 games, per arm and option | at judged n (est. 2027-02-14) | none written in the pre-registration |
| EXP-W119.3 | COLLECTING | 2026-11-18 | — | 100 resolved orders and 20 games, per option | at judged n (est. 2027-02-14) | none written in the pre-registration |
| H-EXEC-4 | COLLECTING | — | — | see amendment | after Look 3 (12-17: CONTINUE) | — |
| H-EXEC-5 | PRE-REGISTERED | not started (challenger OFF) | — | 2,108 orders/arm (fill rate); 15,462 fills/arm (net) | — | — |
| H-DEPTH-NBA-S1..S5 | COLLECTING | 2026-11-10 | <=284 games | 238 games (best leaf, S2) | est. 2027-05-22 | — |
| H-DEPTH-NBA-S6 | PRE-REGISTERED | 2026-12-04 | <=108 games | see PREREG (held-out bar) | 2027-01-15 | no leaf reaches the held-out bar in 2026-27 |
| H-DEPTH-NBA-S7 | PRE-REGISTERED | not started (splits flag OFF) | — | see PREREG | 2027-01-15 (leaf counts only) | no leaf but possibly none_top_out reaches the bar in 2026-27 |
| EXP-NBAMATCHUP-001 | PRE-REGISTERED | not started (flag OFF) | — | 238 games per leaf | 2027-03-01 (descriptive) | — |
| H-DEPTH-NHL-1 | COLLECTING | — | — | ~370 games | — | — |
| H-INPLAY-NHL-1 | COLLECTING | 12-04 (NHL in-play runner live) | — | 40 games and 300 priceable rows per cell | at judged n | model does not beat the market |
| EXP-NHLINPLAY-002 | COLLECTING | 2026-12-05 | — | 40 games and 300 priceable rows per cell | at judged n | does not beat the mid net of cost |
| EXP-NHLINPLAY-003 | PRE-REGISTERED | not started (built OFF) | — | 40 games and 300 FLOW rows | at judged n | FLOW indistinguishable from ARITH; neither beats mid net of cost |
| H-INPLAY-NFL-1 | COLLECTING | — | — | 40 games and 300 rows per cell | 2026-12-15 (est.) **date passed** | model does not beat the mid net of cost |
| H-INPLAY-NFL-2 | CODE-READY, NO ROWS | not started (code ready) | — | 40 games and 300 rows per cell | at judged n | does not beat the mid |
| EXP-NFLINPLAY-003 | CODE-READY, NO ROWS | not started (switch OFF) | — | 40 games and 300 priceable rows per cell | at judged n | does not beat the mid net of cost |
| EXP-NFLCOMBO-001 | PRE-REGISTERED | not started (writer not installed) | — | 250 rows per leaf from 40 games | 2027-11-16 at earliest | coverage only, P~0.95 |
| EXP-NFLCOMBO-002 | PRE-REGISTERED | not started (writer not installed) | — | 250 rows per leaf from 40 games | 2027-11-16 at earliest | coverage only, P~0.95 |
| EXP-NFLCOMBO-003 | PRE-REGISTERED | not started (writer not installed) | — | 250 rows per leaf from 40 games | 2027-11-16 at earliest | coverage only, P~0.95 |
| EXP-NBACOMBO-002 | PRE-REGISTERED | 2026-12-04 | — | 250 rows per leaf from 40 games | at judged n | coverage only, P~0.9 |
| EXP-NBAMULTI-001 | PRE-REGISTERED | not started (flag OFF) | — | 250 rows per leaf from 40 slate-days | at judged n | coverage only, P~0.9 |
| EXP-NBAPROPS-001 | COLLECTING | 2026-11-20 | — | — | — | — |
| H-PROPS-SHAPE-1 | BUILT-OFF 12-21 | not started (built OFF 12-21) | — | 184 games | at judged n | fill rate well under half; E2 interval spans zero |
| H-DEPTH-PAM-4 | PRE-REGISTERED | 2026-27 games after freeze | — | see PREREG (n*) | at n* | SUPPORTED, small (gamma 0.4-0.7) |
| H-DEPTH-PAM-5 | FROZEN | 2026-11-28 | <=160 games | 1,100 games | end of 2026-27 | see PREREG section 6 |
| H-DEPTH-PAM-6 | PRE-REGISTERED | 2026-27 games after freeze | — | 219 QB-games per leaf (2,626 total) | end of 2027 (descriptive) | — |
| H-DEPTH-PAM-7 | PRE-REGISTERED | 2026-12-01 | <=134 games | 1,717 side / 1,073 total games; 716 player-games per leaf | not in 2026-27 | not yet judged through 2026-27 |
| H-DEPTH-PAM-8 | PRE-REGISTERED | 2026-11-30 | <=0 games | 1,073 games per leaf | not in 2026-27 | no leaf-arm earned |
| H-DEPTH-NFL-COV-1 | PRE-REGISTERED | 2026-12-04 | <=45 games | 1,073 totals / 1,717 sides per leaf | not in 2026-27 | not yet judged through 2026-27 |
| H-DEPTH-PAM-WR-1 | PRE-REGISTERED | 2026-12-05 | <=44 games | 1,073 team-games per leaf | not in 2026-27 | not yet judged through 2026-27 |
| H-DEPTH-ARCH-1 | PRE-REGISTERED | 2026-12-01 | <=134 games | 1,717 side / 1,073 total games; 716 player-games per leaf | not in 2026-27 | not yet judged through 2026-27 |
| H-DEPTH-NFL-1 | COLLECTING on box rows | — | — | — | — | — |
| EXP-NFLD1-001 | PRE-REGISTERED 12-01, fl | not started (flag OFF) | — | 595 games per leaf | end of 2027 regular season (descriptive) | — |
| EXP-POTEVID-001 | PRE-REGISTERED 12-03, fl | not started (flag OFF) | — | 30 games, 5 winners per node | at judged n | 0 families earn in 2026-27 |
| EXP-041 | COLLECTING | 2026-10-22 | <=131 games | 500 games | at judged n | NOT DISTINGUISHABLE ~85% |
| EXP-045 (also E05) | COLLECTING | — | — | 165 games / judged n 429 / 442 / 337 (spread / total / team total) | 2027-01-12 / 2027-01-12 (look 1, UNDERPOWERED; modal outcome not distinguishable ~85%) | NOT DISTINGUISHABLE ~85% |
| EXP-047 | COLLECTING | 2026-11-10 | — | per family, see PREREG | at judged n | engine WORSE than market (~0.8 per family) |
| MLB-2027 | PRE-REGISTERED | 2027 season | — | 10 held-out games per leaf | weekly in season | — |
| EXP-MLBENGINE-SPLIT-2027 | PRE-REGISTERED 2026-11-2 | 2027-03-01 | — | see PREREG | 2027-04-13 to 05-25; moneyline 06-15 | NOT DISTINGUISHABLE |
| EXP-038 (+W111.1 addendum) (also EXP-036 / 037 / 038) | COLLECTING | 2026-10-06 / 2026-10-02 | — | 150 games per cell, then 400 / per cell, see each PREREG | at 150; second at 400 or 2027-01-31 / at judged n | SHADOW (interval spans zero) / SHADOW (interval spans zero) at first look |
| EXP-040 (also EXP-039 / 040) | COLLECTING | 2026-10-12 | — | 300 player-games / 040: 300 player-games | at judged n | net edge vs market negative to zero / 040: net edge vs market negative to zero |
| EXP-043 (also EXP-042 / 043) | COLLECTING | 2026-10-28 | — | H-B 7,535 games; H-A 284 and 61 / per cell, see PROOF_CALENDAR.md | 2027-01-31 (descriptive) / at judged n | H-B undecided; H-A FAIL or undecided / 042: regress to zero; 043: undecided |
| EXP-044b (also EXP-044 / 044b / 044c, E07) | COLLECTING | 2026-10-28 | 27-38 games per cell at the last read (11-06 calendar); verdict needs 1,200 | 300 full / 1,200 PASS games / 300 / 1,200 games | 2027-01-31; verdict 2027-04-20 / 2027-01-31 descriptive; 2027-04-20 verdict / 2027-01-31 descriptive, 2027-04-20 verdict (the frozen pre-registrations; the 11-13 to 11-25 dates came from a superseded calendar, corrected 12-22 SW-12) | undecided or FAIL vs market / UNDECIDED, then FAIL or UNDECIDED |
| EXP-044c (also EXP-044 / 044b / 044c, E08) | COLLECTING | 2026-10-30 / 2026-10-28 | 10-12 games at the last read (11-06 calendar); verdict needs 1,200 per family | 300 full / 1,200 PASS games / 300 / 1,200 games | 2027-01-31; verdict 2027-04-20 / 2027-01-31 descriptive; 2027-04-20 verdict / 2027-01-31 descriptive, 2027-04-20 verdict (the frozen pre-registrations; the 11-13 to 11-25 dates came from a superseded calendar, corrected 12-22 SW-12) | undecided or FAIL vs market / UNDECIDED, then FAIL or UNDECIDED |
| THIN-MARKET | COLLECTING | 2026-10-20 | — | 400 strikes across 60 games | at judged n | no fill-adjusted edge (P~0.7) |
| BLEND-TEST | COLLECTING | 2026-11-06 | — | 4 O'Brien-Fleming looks | NBA window 2026-12-29 to 2027-02-15 | INCONCLUSIVE ~55%, NO MOVE ~30%, MOVE ~15% |
| EXP-MLBSIM-001 | COLLECTING | — | — | held-out 2026 report | — | beats naive, trails market on moneyline |
| W107.3 threshold | COLLECTING | — | — | — | — | — |
| NHL-TOTALS | COLLECTING | — | — | — | — | — |
| EXP-W119.1-NHL-GOALIE-ST | COLLECTING | — | — | — | — | — |
| LEAF-KEY-FAV-FWD | PRE-REGISTERED | 2026-12-05 | <=149 games | 15 position-games per leaf and arm | at judged n | — |
| LEAF-MAP-V2-FWD | PRE-REGISTERED | 2026-12-04 | <=153 games | 15 games per leaf | at judged n | — |
| LEAF-MAP-V2-FWD / POT | PRE-REGISTERED | 2026-12-05 | — | 15 games per leaf | at judged n | — |
| E12 | ACCRUING | — | about 210 judged of 2,500 | — | projected 2028-04, or not reached | — |
| E15 | ACCRUING | — | 0 judged | — | judged games begin 2027-03-01 | — |
| R03 | ACCRUING | — | 117 games (second half) | — | forward rows from ~2027-03-25 | — |
| R04 | ACCRUING | — | 30 games (second half) | — | forward rows from ~2027-03-25 | — |
| L01 | ACCRUING | — | differs from the original run in every cell | — | forward rows from ~2027-03-25 (MLB); NFL KXNFLTOTAL during the season | — |
| L02 | ACCRUING | — | 40,520 settled first snapshots; 32 games in best cell | — | MLB from ~2027-03-25 | — |
| X04 | ACCRUING | — | 41 games | — | post-fix rows (epoch 2026-11-06T01:03:42Z) | — |
| X05 | ACCRUING | — | not stated | — | post-fix rows | — |
| DESK-WHEN | CONFIRM | 2026-12-23 | — | see the three H-DESK rows | 2027-01-05 | pass on price saving in each (see the three H-DESK rows) |
| H-DESK-LATE-1 | CONFIRM | 2026-12-23 | 0 games | 77 / 153 / 229 games | 2027-01-05 (then 01-19, 01-26) | pass at look 2 (~4 in 10); no pass ~2 in 10 |
| H-DESK-MID-1 | CONFIRM | 2026-12-23 | 0 games | 32 / 48 games | 2027-01-05 (then 01-19) | pass at look 1 (~5 in 10); no pass ~2 in 10 |
| H-DESK-LATE-MLB-1 | CONFIRM | 2027 season | 0 games | 170 games | 2027-04-27 (if logging restarts) | pass at the one look (~8 in 10) |

Not listed (Part II rows not live): PARKED 18, NO 16, ROUTED 16, DRAFT 9, RULED_OUT 9, EXPLORED 9, STATED 8, NOT SUPPORTED 7, SUPPORTED 6, PROVISIONAL 6, SUPERSEDED 4, UNTESTED 4, UNDERPOWERED 3, HYPOTHESIS 3, EXPLORATORY 2, RETRO 2, IN_SAMPLE 2, other 2, WORKING 1, RESULT 1, BUILT 1, FINAL 1, SPECIFIED 1, NBA 1, UNRESOLVED 1.

```
