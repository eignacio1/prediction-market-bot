"""W141.5 step 2: W137.1's power calendar (scripts/w137_1_split_calendar.py, unchanged; only R and mu are set) at the games/week the
H-EXEC-5 rule would give. Run: PYTHONPATH=src python3 12_EXPLORATORY/placement_decision/placement_calendar.py
R today 8.24 = H-EXEC-2 FADE filled games / wk (power ledger). Ratio from data/placement_brief_read_20261204.json, NBA FADE+MODEL_FADE
(edge arms, the only arms the rule crosses): games with a fill / wk, rule 33.36 vs today 14.07 -> x2.37 -> R = 19.5.
Cost-adjusted mu: a crossed fill gives up ~3.4c against a touch fill (touch fills +2.0c vs the close, crossing -1.4c vs the close,
same read), so mu 0.10 -> 0.066, 0.05 -> 0.016. Dates run from 2026-12-02 like W137.1 (its `today`)."""
import contextlib, importlib.util, io, pathlib
spec = importlib.util.spec_from_file_location("cal", pathlib.Path(__file__).resolve().parents[2] / "scripts" / "w137_1_split_calendar.py")
cal = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(cal)
RATIO = 33.36 / 14.07
for label, R, shift in (("today", 8.24, 0.0), ("rule, same net", round(8.24 * RATIO, 1), 0.0), ("rule, cost-adjusted", round(8.24 * RATIO, 1), 0.034)):
    cal.R = R
    print(f"--- {label}: {R} games/wk")
    for mu in (0.05, 0.10):
        m = round(mu - shift, 3)
        for f in (1/2, 1/4, 1/8):
            print(f"mu={m:.3f} share={f:.3f}  unpooled {cal.d(cal.unpooled(m, f)):28s} pooled {cal.d(cal.pooled(m, f))}")
