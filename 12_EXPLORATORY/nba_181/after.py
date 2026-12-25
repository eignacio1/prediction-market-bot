"""W181.1, AFTER the judge (an extra look, labelled so in the result): the late piece is out, so what would ship is the four pieces
and player worth refitted. That against today, the same way, plus its distance to Kalshi."""
import json
import pickle

import numpy as np
import pandas as pd

import judge as J  # noqa: E402  (run from this folder)

T, SEASONS, HERE = J.T, J.SEASONS, J.HERE


def main() -> None:
    m = pickle.loads((HERE / "cache" / "minutes.pkl").read_bytes())
    d = T.table()
    d = d[d.season.isin(SEASONS)].copy()
    T.walk(d, m)
    d["worth"] = d.worth_players
    d["res"] = d.margin - d.eng_margin
    cols = J.BASE + ["worth"]
    today = d.res - sum(T.SHIPPED[k] * d[k] for k in J.BASE)
    ship = d.res - J.held_out(d, cols, SEASONS)
    diff = ship ** 2 - today ** 2
    months = pd.to_datetime(d.date).dt.month
    out = {}
    for w, sel in {"all": d.season > 0, "from 1 Feb": months.isin([2, 3, 4])}.items():
        q = T.by_date(d.date[sel] + d.season[sel].astype(str), diff[sel].to_numpy())
        out[w] = dict(ship_minus_today=[round(float(x), 3) for x in (diff[sel].mean(), *np.quantile(q, [0.025, 0.975]))],
                      p=round(float(2 * min(np.mean(q >= 0), np.mean(q <= 0))), 4))
    out["weights"] = {c: round(float(v), 3) for c, v in zip(cols, J.solve(d, cols))}
    k = d[(d.season == 2026) & d.kalshi_margin.notna()]
    gap = pd.DataFrame(dict(month=pd.to_datetime(k.date).dt.month,
                            engine=(k.eng_margin - k.kalshi_margin).abs(),
                            today=(k.eng_margin + k.res - today[k.index] - k.kalshi_margin).abs(),
                            ship=(k.eng_margin + k.res - ship[k.index] - k.kalshi_margin).abs()))
    out["gap_to_kalshi"] = {str(i): {c: round(float(v), 2) for c, v in r.items()} for i, r in gap.groupby("month").mean().iterrows()}
    out["gap_to_kalshi"]["all"] = {c: round(float(gap[c].mean()), 2) for c in ("engine", "today", "ship")}
    out["games_with_kalshi"] = {str(i): int(v) for i, v in gap.month.value_counts().sort_index().items()}
    T.safe_out(HERE / "AFTER.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
