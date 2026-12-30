# Session Handoff — 2026-12-30T18:00Z — W187.1

<!-- session-meta
task_id: W187.1
tier: STANDARD
timestamp: 2026-12-30T18:00:00Z
commit: 43917b14
one_line_summary: W187.1: NBA second price fits (217 MB, 12 games); trim helps every miss but stars' 25+ bar fails, stays OFF
gg_touched: GG-2212, GG-2217
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NBA)
gap_delta: peak 287.1 to 214.7 MB on 6 games, 287.3 to 217.3 on 12 (Mac, mem_trace.py); stars points squared miss 64.051 to 60.044 (JUDGE.txt, not switched on)
travelled: nothing decides differently (every switch OFF; 12-28 replay changed no choice). The memory cut reaches the NBA bundle under PM_BOARD_LOW_MEM. Next: three floor and tie tolerance to the bundle; the tie tolerance to every sport's prop rows.
pattern_sweep: exact float comparison of two prices (GG-2212): fixed at prop_decision in board_draws/challenger.py; other sports read the same function. The trim's three call sites (day path, who-plays, late pass) all carry the switch, tested.
surface_delta: 0
-->

## RESULT
- **Trim: bar not passed.** 2026-27 points miss 35.181 to 34.107 (-1.074 [-1.225, -0.923]); stars 64.051 to 60.044. Stars' 25+ 24.5 to 29.0 against 36.5 happened (bar: within 3). 20+ 45.8 to 51.1 against 59.4. 30+ 11.5 to 14.3 against 18.5. `PM_NBA_TRIM_CENTRE` stays OFF.
- **Memory:** 214.7 MB at 6 games, 217.3 at 12 (cloned), rows identical.
- **12-28 replay:** 1,556 rows, 888 moved, no choice changed; team totals, spreads, winners unmoved; 873 of 924 pairs moved (mean 1.70c, max 8.0c). Jokic and Denver win .280 to .318 (example only, switches off).
- **Rebound sides do move** (27): they route on the engine, unlike what the block said.
All in `12_EXPLORATORY/nba_live_187/RESULT_W187_1.md`.

## METHODS
M2 and M10: one judge run, paired squared miss, same random draws, interval by game. Threes traced on fit seasons: the price was not high; the draw was low.
LIBRARY: M2 - before correcting a bias, check that the judge that measured it carries only terms the live price has.

## TO RUN
1. `bundle_nba_dry` — server peak with the memory cut (old bundle 296.8 of 300).

## OPEN FOR THE WINDOW
- Add `PM_NBA_THREE_FLOOR` (passed on fit seasons; not judged alone on 2026-27) and `PM_PROP_TIE_TOL` to `deploy/board_switches_184.env`? I left the file as it was.
- Centred trim passed rebounds and assists; keeping points on today's trim needs a second minutes draw. Not built.
- Stars' draw 1.2 points under price: GG-2217.
- Seen at session start: Mac storage red (48 GB free, 78 copies); two GitHub Actions last runs failed (GG-2196).

## NOT VERIFIED
Server memory. Identity needs PYTHONHASHSEED=0. Research walk v live price on Jokic 19.86 v 19.40. Judge team draws are stand-ins; 113 short boxes imputed. Truth check compared by script. Long star on a minutes limit. Football and hockey trims: text search only. `tests/test_copies.py` fails here as on main (GG-2215).
