"""W189.4, after the judge: the same judged arms sliced by how many listed men were out. Nothing is fitted or chosen from this.
python shortlist.py -> SHORTLIST.txt"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE), str(HERE.parent.parent / "src")]
from _fence import safe_out  # noqa: E402
from cause import load  # noqa: E402
from fit import apply, arm, by_game  # noqa: E402
from judge import context, draws  # noqa: E402

if __name__ == "__main__":
    rule = json.loads((HERE / "RULE.json").read_text())  # ledger-read-ok: fit.py's own table
    rule["named"] = {int(k): v for k, v in rule["named"].items()}
    out: list = ["after the judge, read only. rule+trim against today (neither switch), squared points error, change [90% by game]"]
    for season in (2026, 2027):
        y = context(apply(arm(load((season,)), "main"), rule, True))
        a, b = draws(y, "m0", "mu0_", False, False), draws(y, "min1", "p_", False, True)
        gone = y.listed - y.n
        real = y.y_points.to_numpy()
        for label, m in (("0-2 out", gone <= 2), ("3-4 out", (gone >= 3) & (gone <= 4)), ("5+ out", gone >= 5)):
            for who, w in (("all", m), ("stars", m & y.star.astype(bool))):
                w = (w & y.played.astype(bool)).to_numpy()
                e = (b.points.to_numpy() - real) ** 2 - (a.points.to_numpy() - real) ** 2
                mu, lo, hi = by_game(e[w], y.gid.astype(str).to_numpy()[w])
                out.append(f"  {season} {label:8}{who:6} n {int(w.sum()):6}  {mu:+.3f} [{lo:+.3f},{hi:+.3f}]  drawn - happened: today "
                           f"{(a.points.to_numpy() - real)[w].mean():+.2f}, rule {(b.points.to_numpy() - real)[w].mean():+.2f}")
    safe_out(HERE / "SHORTLIST.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))
