"""W141.3: weeks until an S6 leaf meets the router-v2 rule (P(net>0)>=0.90, path e-value>=10) at its REAL share of NBA games
(leaf_shares.json), judged alone vs pooled to the parent. Reuses scripts/w137_1_split_calendar.py's unpooled / pooled unchanged.
Run: PYTHONPATH=src python3 12_EXPLORATORY/nba_rest_density/calendar.py"""
import contextlib, datetime as dt, importlib.util, io, json, pathlib

root = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("cal", root / "scripts" / "w137_1_split_calendar.py")
cal = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):       # the module prints its own table on import
    spec.loader.exec_module(cal)
sh = json.loads((pathlib.Path(__file__).parent / "leaf_shares.json").read_text())
start = dt.date(2026, 12, 4)
fmt = lambda w: "none within 104 weeks" if w is None else f"{w}w ({start + dt.timedelta(weeks=w)})"
print("leaf                          share   mu     alone                      pooled")
for split in ("rest@side", "density@total"):
    for leaf, (n, f) in sh[split].items():
        if leaf in ("unknown", "neither_b2b", "normal_density"):
            continue
        for mu in (0.05, 0.10):
            print(f"{split+'='+leaf:30s}{f:.3f}  {mu:.2f}  {fmt(cal.unpooled(mu, f)):27s}{fmt(cal.pooled(mu, f))}")
