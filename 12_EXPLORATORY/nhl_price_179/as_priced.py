"""W179.3: the judged shift as the price actually moves. ``python3 as_priced.py`` writes AS_PRICED.md from joined_shift.npz.

join.py tests the margin shift ``dm`` itself. The live price moves the two goal rates by (dm, dt), and the expected margin of the score
distribution moves by a little less than dm (ties and overtime). Both are reported; the pass rule is the one join.py wrote."""
import numpy as np
import pandas as pd

from common import HERE, fmt, kalshi_margin, losses, market, ruler, safe_out
from form import judge, yardstick
from join import rates


def main():
    y = yardstick().reset_index(drop=True)
    z = np.load(HERE / "joined_shift.npz")
    assert (z["game_id"] == y.game_id.to_numpy()).all()
    mar = losses(y)[3]
    moved = losses(y, *rates(y, z["dm"], z["dt"]))[3] - mar
    res = (y.final_h - y.final_a).to_numpy() - mar
    pooled, per, ok = judge(y, (res - moved) ** 2 - res ** 2)
    w0, w1 = losses(y)[0], losses(y, *rates(y, z["dm"], z["dt"]))[0]
    change = pd.Series(w1 - w0).groupby(y.season.to_numpy()).mean()
    y["mar"] = mar
    k = market(y)
    k["km"] = kalshi_margin(k)
    where = pd.Series(np.arange(len(y)), index=y.game_id).loc[k.game_id].to_numpy()
    r = ruler(k, k.mar.to_numpy(), moved[where])
    slope = float(z["dm"] @ moved / (z["dm"] @ z["dm"]))
    out = ["# W179.3: the judged shift as priced", "",
           f"- the price's expected margin moves {slope:.3f} of the tested margin shift",
           f"- margin squared error against results: {fmt(pooled, 4)}; by season " + ", ".join(f"{s} {c[0]:+.4f}" for s, c in per)
           + f"; pass rule {'PASS' if ok else 'FAIL'}",
           f"- distance to Kalshi, 2025-26, {r['games']} games, rms goals of margin: {r['rms_before']:.4f} before, {r['rms_after']:.4f} after "
           f"(slope {r['slope']:+.2f}, t {r['t']:+.1f})",
           "- winner log loss, judged minus today, by season: " + ", ".join(f"{s} {c:+.4f}" for s, c in change.items())]
    safe_out(HERE / "AS_PRICED.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
