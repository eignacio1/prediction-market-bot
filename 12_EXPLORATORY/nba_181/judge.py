"""W181.1 step 4, judged once: form, stakes, back-to-back, player worth and the late-season piece refitted together, leave one season
out over 2022-23 to 2025-26, against today's four pieces at their committed weights. Squared margin error, 95% by date."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "nba_180"))
import late as L  # noqa: E402
import team as T  # noqa: E402
import late_season as LS  # noqa: E402
from prediction_market_bot.quant.multiplicity import holm  # noqa: E402

SEASONS = L.SEASONS
BASE = T.BASE
NEW = BASE + ["worth", "late"]


def adjusted(who: dict, info: dict, tables: dict) -> dict:
    """The minutes function's shares with the late factor on starters, rescaled so each team still sums to what it did."""
    out = {}
    for (key, team, lead), v in who.items():
        if lead != 60 or (key, team) not in info:
            continue
        s, day, share, b2b = info[(key, team)]
        players = v["players"]
        f = {n: LS.factor(tables[s], day, share, b2b, p["season"]) for n, p in players.items()}
        total = sum(p["share"] for p in players.values())
        raw = {n: p["share"] * f[n] for n, p in players.items()}
        k = total / sum(raw.values()) if sum(raw.values()) else 1.0
        out[(key, team, lead)] = dict(v, players={n: dict(p, share=raw[n] * k) for n, p in players.items()})
    return out


def solve(tr, cols):
    return T.lstsq(tr, cols)


def held_out(d, cols, pool):
    """Predicted margin correction for every game, weights from the other seasons in ``pool``."""
    pred = pd.Series(np.nan, index=d.index)
    for s in pool:
        tr, te = d[d.season.isin([x for x in pool if x != s])], d[d.season == s]
        pred.loc[te.index] = te[cols].to_numpy(float) @ solve(tr, cols)
    return pred


def main() -> None:
    m = pickle.loads((HERE / "cache" / "minutes.pkl").read_bytes())
    info = {}
    r = L.rows(info)
    fit_on = lambda seasons: LS.fit((None if pd.isna(c) else c, e, p) for c, e, p in  # noqa: E731
                                    r[r.season.isin(seasons)][["cell", "expected", "played"]].itertuples(index=False))
    loso_tables = {s: fit_on([x for x in SEASONS if x != s]) for s in SEASONS}
    past_tables = {s: fit_on([x for x in SEASONS if x < s]) if s > SEASONS[0] else {} for s in SEASONS}
    d = T.table()
    d = d[d.season.isin(SEASONS)].copy()
    T.walk(d, m)
    d["worth"] = d.worth_players
    for name, tables in (("late", loso_tables), ("late_past", past_tables)):
        e = d.copy()
        T.walk(e, dict(who=adjusted(m["who"], info, tables), played=m["played"]))
        d[name] = e.worth_players - d.worth
    d["res"] = d.margin - d.eng_margin
    today = d.res - sum(T.SHIPPED[k] * d[k] for k in BASE)
    err = {"today": today, "new": d.res - held_out(d, NEW, SEASONS), "no_late": d.res - held_out(d, BASE + ["worth"], SEASONS),
           "new_past": d.res - held_out(d.assign(late=d.late_past), NEW, SEASONS), "no_worth": d.res - held_out(d, BASE, SEASONS)}
    se = {k: v ** 2 for k, v in err.items()}
    months = pd.to_datetime(d.date).dt.month
    windows = {"all": d.season > 0, "from 1 Feb": months.isin([2, 3, 4])}
    pairs = [("new", "today"), ("new", "no_late"), ("new_past", "no_late"), ("no_late", "no_worth"), ("no_worth", "today")]
    out = {"games": {k: int(v.sum()) for k, v in windows.items()}, "smallest_visible_gain_squared_points": {}, "results": {}}
    dists = {(w, a, b): T.by_date(d.date[sel] + d.season[sel].astype(str), (se[a] - se[b])[sel].to_numpy()) for w, sel in windows.items() for a, b in pairs}
    for w in windows:                                  # printed before any result
        out["smallest_visible_gain_squared_points"][w] = {f"{a} - {b}": round(2.8 * float(np.std(dists[(w, a, b)])), 2) for a, b in pairs[:2]}
    print("smallest visible gain (squared points):", json.dumps(out["smallest_visible_gain_squared_points"]))
    looks = {}
    for w, sel in windows.items():
        row = {"rmse": {k: round(float(np.sqrt(v[sel].mean())), 3) for k, v in se.items()}}
        for a, b in pairs:
            q = dists[(w, a, b)]
            row[f"{a} - {b}"] = [round(float(x), 3) for x in ((se[a] - se[b])[sel].mean(), *np.quantile(q, [0.025, 0.975]))]
        out["results"][w] = row
    for name, w, a, b in (("new vs today, all", "all", "new", "today"), ("new vs today, from Feb", "from 1 Feb", "new", "today"),
                          ("late piece own, from Feb", "from 1 Feb", "new", "no_late")):
        looks[name] = float(min(1.0, 2 * min(np.mean(dists[(w, a, b)] >= 0), np.mean(dists[(w, a, b)] <= 0))))
    out["looks_p"] = looks
    out["looks_holm"] = dict(zip(looks, holm(list(looks.values()))))
    out["by_season"] = {int(s): {k: round(float((se[k] - se["today"])[d.season == s].mean()), 3) for k in ("new", "no_late")} for s in SEASONS}
    # distance to Kalshi by month, 2025-26 (beside, never the pass rule)
    k = d[(d.season == 2026) & d.kalshi_margin.notna()]
    gap = pd.DataFrame(dict(month=pd.to_datetime(k.date).dt.month,
                            today=((k.eng_margin + k.res - err["today"][k.index]) - k.kalshi_margin).abs(),
                            new=((k.eng_margin + k.res - err["new"][k.index]) - k.kalshi_margin).abs()))
    out["gap_to_kalshi"] = {str(i): {c: round(float(v), 2) for c, v in row.items()} for i, row in gap.groupby("month")[["today", "new"]].mean().iterrows()}
    out["gap_to_kalshi"]["all"] = {c: round(float(gap[c].mean()), 2) for c in ("today", "new")}
    out["weights_all_seasons"] = {c: round(float(v), 3) for c, v in zip(NEW, solve(d, NEW))}
    out["weights_by_held_out_season"] = {int(s): {c: round(float(v), 3) for c, v in zip(NEW, solve(d[d.season != s], NEW))} for s in SEASONS}
    out["late_table"] = {c: round(v, 3) for c, v in sorted(fit_on(SEASONS).items())}
    T.safe_out(HERE / "JUDGE.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
