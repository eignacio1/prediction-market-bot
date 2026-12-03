"""W138.1 step 4: W137.1's power calendar (scripts/w137_1_split_calendar.py, unchanged) re-run at other games-per-week rates.
Run: PYTHONPATH=src python3 12_EXPLORATORY/evidence_rate/funnel_calendar.py
Rates: 8.24 = today (H-EXEC-2 filled FADE games, power_ledger); 19 = NBA/spread FADE games with an order SENT per week, mean of 11-13..12-03
(arm_funnel_read 20261203T045524Z, w1-w3: 22, 11, 24) - judgeable only if CLV licenses unfilled orders (H-MEAS-1), so conditional."""
import contextlib, importlib.util, io, pathlib
spec = importlib.util.spec_from_file_location("cal", pathlib.Path(__file__).resolve().parents[2] / "scripts" / "w137_1_split_calendar.py")
cal = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(cal)
for R in (8.24, 19.0):
    cal.R = R
    print(f"--- {R} games/wk")
    for mu in (0.05, 0.10):
        for f in (1/2, 1/4, 1/8):
            print(f"mu={mu:.2f} share={f:.3f}  unpooled {cal.d(cal.unpooled(mu, f)):28s} pooled {cal.d(cal.pooled(mu, f))}")
