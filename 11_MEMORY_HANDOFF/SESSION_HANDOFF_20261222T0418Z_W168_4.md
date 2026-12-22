<!-- session-meta
task_id: W168.4
tier: STANDARD
timestamp: 2026-12-22T04:18:25Z
commit: e629dd4
one_line_summary: W168.4: availability now moves to the right teammates (NFL) and the NBA engine takes a playing probability; both help, both still behind the mid, challenger only
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D1
gap_delta: two challenger availability inputs scored (NFL -0.0079 [-0.0247,+0.0033] vs base, n=3,227; NBA -0.0072 [-0.0100,-0.0045], n=16,863); no route changed
pattern_sweep: "absent = No" assumption checked for NFL and NBA props (Kalshi settles a non-appearance at a fair price); the NFL backup-QB passing rule has the same overshoot and is unchanged
surface_delta: 0 (no live component, defaults unchanged)
-->

# W168.4 handoff (availability, DEPTH D1)

Full tables, rules as fit and method: `12_EXPLORATORY/availability_pit/RESULT_W168_4.md`.

**NFL** (29 games, n=3,227, log loss): base 0.4543, w167_3 0.4605, w168_4 0.4463, mid 0.4171. w168_4 minus base -0.0079 [-0.0247, +0.0033]. Rule: vacated targets / carries move to teammates by position (lambda fit on 2019-2025 + 2026 wk1-9) times own share.

**NBA** (93 games, Nov 10-24, n=16,863): without 0.5227, with 0.5155, level control 0.5171, mid 0.4798. With minus without -0.0072 [-0.0100, -0.0045]; with minus level -0.0016 [-0.0035, +0.0003]; on the 7,606 moved markets -0.0061 [-0.0099, -0.0021]. Points -0.0143, rebounds -0.0039, assists -0.0045, threes -0.0060 (with minus without). Rule: out 0, confirmed starter 1, projected / day-to-day measured; vacated volume times lambda (min .113, pts .216, reb .199, ast .257, 3s .181) by own share.

**Read:** most of the NBA gain is a general lift on an engine that prices yes too low (0.359 against 0.417 observed). That low level is the next defect.

**Not verified:** NBA after Nov 24; no PAM in the NBA means; no NFL snap data; NFL "absent" = missing stat row; neither input wired live; no fills or net per arm.

**Window:** nothing to run or install. `prop_shapes.py` not edited.
