"""W182.2: strength, unlisted-scratch and totals terms, the totals ruler, one judgement each. Rule: SPEC.md.

Usage (python3.11): judge.py <cache dir of Wave 181: minutes.pkl, build.pkl>
Writes JUDGE.json (with the fitted weights) and totals_ruler.csv.gz. Nothing passed, so no weights go to data/reference.
"""
from __future__ import annotations

import json
import pickle
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (HERE.parent, HERE.parent / "nba_180", HERE.parent / "nba_price_179", ROOT / "src"):
    sys.path.insert(0, str(p))
import team as T  # noqa: E402  (Wave 180: table(), by_date, SHIPPED)
from _fence import safe_out  # noqa: E402
from prediction_market_bot.quant.multiplicity import holm  # noqa: E402

JUDGE = (2023, 2024, 2025)
TOTAL_FORM = 1.005                       # data/reference/season_shift_weights.json, total
PRIOR_GAMES, LAST_GAMES = 20, 10         # declared strength term
N01 = NormalDist()
MARGIN_TERMS = ["strength", "unlisted"]
TOTAL_TERMS = ["one", "pace", "missing", "b2b", "late", "blowout"]


def rms(x) -> float:
    return float(np.sqrt(np.nanmean(np.asarray(x, float) ** 2)))


def days(a: str, b: str) -> int:
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


# ---------------------------------------------------------------- base table

def base_table() -> pd.DataFrame:
    d = T.table()
    d["shipped"] = d.eng_margin + sum(d[c] * w for c, w in T.SHIPPED.items())
    s = pd.read_csv(HERE.parent / "nba_team_form" / "shift.csv.gz", dtype={"game_id": str})
    ft = dict(zip(s.game_id.str.replace(r"\.0$", "", regex=True).str.lstrip("0"), s.shift_total))
    d["shipped_total"] = d.eng_total + TOTAL_FORM * d.key.map(ft).fillna(0.0)
    g = pd.read_csv(HERE.parent / "nba_180" / "team_games.csv.gz", dtype={"key": str})
    g["key"] = g.key.str.lstrip("0")
    g = g.set_index("key")
    d["new_players"] = d.key.map(g.new_players)
    assert np.allclose(d.shipped, d.key.map(g.shipped_179_1)), "shipped price differs from Wave 180's file"
    return d


# ---------------------------------------------------------------- step 2

def strength(d: pd.DataFrame, prior: float = PRIOR_GAMES, last_n: float = LAST_GAMES) -> tuple:
    """(home minus away strength, home minus away win share), each from earlier dates only."""
    out, wins = np.zeros(len(d)), np.zeros(len(d))
    season, cur, prev = None, {}, {}
    for _day, rows in d.groupby("date", sort=True):
        s = int(rows.season.iloc[0])
        if s != season:
            prev = {t: v[0] / v[1] for t, v in cur.items() if v[1]}
            season, cur = s, {}

        def value(t):
            tot, n, _w = cur.get(t, (0.0, 0, 0))
            return (tot + last_n * prev.get(t, 0.0)) / (n + last_n + prior)

        def share(t):
            _tot, n, w = cur.get(t, (0.0, 0, 0))
            return (w + 5.0) / (n + 10.0)

        for r in rows.itertuples():
            out[r.Index] = value(r.home) - value(r.away)
            wins[r.Index] = share(r.home) - share(r.away)
        for r in rows.itertuples():
            miss = r.margin - r.shipped
            for t, m, won in ((r.home, miss, r.margin > 0), (r.away, -miss, r.margin < 0)):
                tot, n, w = cur.get(t, (0.0, 0, 0))
                cur[t] = (tot + m, n + 1, w + int(won))
    return out, wins


# ---------------------------------------------------------------- step 3

def candidates(d: pd.DataFrame, minutes: dict) -> pd.DataFrame:
    """One row per (team game, rotation player not on the report at four hours): features known then, and whether they sat."""
    actual = {(gid.lstrip("0"), team): mins for _s, _d, gid, team, mins in minutes["played"]}
    who = {(k[0].lstrip("0"), k[1]): v for k, v in minutes["who"].items() if k[2] == 240}
    states = pd.read_csv(HERE.parent / "nba_season_stakes" / "states.csv.gz", dtype={"game_id": str})
    state = {}
    for r in states.itertuples():
        key = str(r.game_id).split(".")[0].lstrip("0")
        state[(key, r.home)], state[(key, r.away)] = r.home_state, r.away_state
    hist, team_dates, last_team, season, out = defaultdict(list), defaultdict(list), {}, None, []
    for day, rows in d.groupby("date", sort=True):
        s = int(rows.season.iloc[0])
        if s != season:
            season, hist, team_dates, last_team = s, defaultdict(list), defaultdict(list), {}
        for r in rows.itertuples():
            for side, team in ((1, r.home), (-1, r.away)):
                v = who.get((r.key, team))
                if not v or not v["report"]:
                    continue
                before = team_dates[team]
                b2b = bool(before) and days(before[-1], day) == 1
                for name, p in v["players"].items():
                    h = hist[(team, name)]
                    if p["status"] != "Unreported" or not h or last_team.get(name) != team or days(h[-1][0], day) > 30:
                        continue
                    m10 = sum(m for _d, m in h[-10:]) / len(h[-10:])
                    if m10 < 15:
                        continue
                    seen = {dd for dd, _m in h}
                    back = any(dd not in seen for dd in before if dd > h[0][0] and days(dd, day) <= 14)
                    got = actual.get((r.key, team))
                    out.append(dict(row=r.Index, season=s, date=day, side=side, name=name, share=m10 / 240,
                                    one=1.0, b2b=float(b2b), load=sum(m for dd, m in h if days(dd, day) <= 7) / 100,
                                    out=float(state.get((r.key, team)) == "SHUT DOWN"),
                                    locked=float(state.get((r.key, team)) == "SAFE"),
                                    back=float(back), late=float(day[5:7] in ("02", "03", "04")),
                                    sat=np.nan if not got else float(got.get(name, 0.0) <= 0)))
        for r in rows.itertuples():
            for team in (r.home, r.away):
                got = actual.get((r.key, team))
                if not got:
                    continue
                team_dates[team].append(day)
                for name, m in got.items():
                    if m > 0:
                        hist[(team, name)].append((day, m))
                        last_team[name] = team
    return pd.DataFrame(out)


FEATURES = ["one", "b2b", "load", "out", "locked", "back", "late"]


def logistic(x: np.ndarray, y: np.ndarray, ridge: float = 1.0) -> np.ndarray:
    w, pen = np.zeros(x.shape[1]), np.r_[0.0, np.full(x.shape[1] - 1, ridge)]
    for _ in range(30):
        p = 1 / (1 + np.exp(-x @ w))
        h = (x * (p * (1 - p))[:, None]).T @ x + np.diag(pen)
        step = np.linalg.solve(h, x.T @ (y - p) - pen * w)
        w += step
        if np.abs(step).max() < 1e-8:
            break
    return w


def scratch_term(d: pd.DataFrame, c: pd.DataFrame) -> tuple:
    """home minus away expected rotation share sitting unlisted. Each season's chances come from fits on the other judged seasons."""
    c = c.copy()
    info = {}
    for s in sorted(c.season.unique()):
        tr = c[c.season.isin(JUDGE) & (c.season != s) & c.sat.notna()]
        w = logistic(tr[FEATURES].to_numpy(float), tr.sat.to_numpy(float))
        k = c.season == s
        c.loc[k, "p"] = 1 / (1 + np.exp(-c.loc[k, FEATURES].to_numpy(float) @ w))
    full = c[c.season.isin(JUDGE) & c.sat.notna()]
    w = logistic(full[FEATURES].to_numpy(float), full.sat.to_numpy(float))
    info["coefficients"] = {f: round(float(v), 3) for f, v in zip(FEATURES, w)}
    info["candidates"] = int(len(c))
    info["sat_rate"] = round(float(c.sat.mean()), 4)
    for f in FEATURES[1:]:
        if f != "load":
            info[f"sat_rate_{f}"] = [round(float(c.sat[c[f] == 1].mean()), 4), int((c[f] == 1).sum())]
    known = c[c.sat.notna()]
    info["calibration_by_fifth"] = [[round(float(g.p.mean()), 4), round(float(g.sat.mean()), 4)]
                                    for _q, g in known.groupby(pd.qcut(known.p, 5, labels=False, duplicates="drop"))]
    v = (c.side * c.p * c.share).groupby(c.row).sum()
    return v.reindex(d.index).fillna(0.0).to_numpy(float), w, info


# ---------------------------------------------------------------- step 4

def totals_ruler(d: pd.DataFrame) -> tuple:
    r = pd.read_csv(HERE.parent / "tree_refit_nba" / "rows_w173_1.csv.gz")
    r = r[(r.family == "total") & (r.band == "T3") & (r.date < "2026-11-01")].copy()
    r["z"] = [N01.inv_cdf(float(np.clip((b + a) / 2, 0.02, 0.98))) for b, a in zip(r.bid, r.ask)]
    groups = {g: x for g, x in r.groupby("game") if len(x) >= 3}
    slopes = [np.polyfit(x.strike, x.z, 1)[0] for x in groups.values()]
    sigma = float(np.median([-1 / s for s in slopes if s < 0]))
    index = {(row.date, row.away, row.home): row.Index for row in d.itertuples()}
    out = np.full(len(d), np.nan)
    for g, x in groups.items():
        i = index.get((str(x.date.iloc[0])[:10], g[7:10], g[10:13]))
        if i is not None:
            out[i] = float(np.mean(x.strike + sigma * x.z))
    return out, sigma, len(groups)


# ---------------------------------------------------------------- step 5

def total_terms(d: pd.DataFrame, minutes: dict, pg: pd.DataFrame) -> None:
    who = {(k[0].lstrip("0"), k[1]): v for k, v in minutes["who"].items() if k[2] == 240}
    side = pg.groupby([pg.game_id.str.lstrip("0"), "side"]).poss.sum() / 5
    poss = side.groupby(level=0).mean().to_dict()
    pace, missing = np.zeros(len(d)), np.zeros(len(d))
    season, tot, league_last = None, {}, None
    seen: list = []
    for _day, rows in d.groupby("date", sort=True):
        s = int(rows.season.iloc[0])
        if s != season:
            league_last = float(np.mean(seen)) if seen else 100.0
            season, tot, seen = s, {}, []
        league = (sum(seen) + 300 * league_last) / (len(seen) + 300)

        def rel(t):
            v, n = tot.get(t, (0.0, 0))
            return (v + 10 * league) / (n + 10) - league

        for r in rows.itertuples():
            pace[r.Index] = rel(r.home) + rel(r.away)
            for t in (r.home, r.away):
                v = who.get((r.key, t))
                if v and v["players"]:
                    missing[r.Index] += next(iter(v["players"].values()))["vacated"] / 240
        for r in rows.itertuples():
            if r.key in poss:
                seen.append(poss[r.key])
                for t in (r.home, r.away):
                    v, n = tot.get(t, (0.0, 0))
                    tot[t] = (v + poss[r.key], n + 1)
    d["one"], d["pace"], d["missing"] = 1.0, pace, missing
    d["b2b"] = d.home_b2b + d.away_b2b
    d["late"] = d.date.str[5:7].isin(["02", "03", "04"]).astype(float)
    d["blowout"] = d.shipped.abs()


# ---------------------------------------------------------------- fit and judge

def fit(tr: pd.DataFrame, actual: str, base: str, cols: list) -> np.ndarray:
    return np.linalg.lstsq(tr[cols].to_numpy(float), (tr[actual] - tr[base]).to_numpy(float), rcond=None)[0]


def walked(d: pd.DataFrame, actual: str, base: str, cols: list) -> np.ndarray:
    """Price with the terms added. A judged season is fit on the other two; 2025-26 on all three."""
    out = d[base].to_numpy(float).copy()
    for s in sorted(d.season.unique()):
        k = (d.season == s).to_numpy()
        tr = d[d.season.isin(JUDGE) & (d.season != s)]
        out[k] += d.loc[k, cols].to_numpy(float) @ fit(tr, actual, base, cols)
    return out


def judge(d, actual, base_price, new_price, mask) -> dict:
    x = (d[actual] - new_price) ** 2 - (d[actual] - base_price) ** 2
    x, dates = x[mask], d.date[mask]
    boot = T.by_date(dates, x)
    lo, hi = np.quantile(boot, [0.025, 0.975])
    return dict(games=int(len(x)), dmse=round(float(x.mean()), 3), ci95=[round(float(lo), 3), round(float(hi), 3)],
                mde=round(float(2.8 * boot.std()), 3), p=float(min(1.0, 2 * min((boot >= 0).mean(), (boot <= 0).mean()))),
                rmse_base=round(rms((d[actual] - base_price)[mask]), 3), rmse_new=round(rms((d[actual] - new_price)[mask]), 3))


def main(cache: str) -> None:
    d = base_table()
    assert d.date.max() < "2026-11-01", "seal"
    minutes = pickle.loads((Path(cache) / "minutes.pkl").read_bytes())
    pg = pickle.loads((Path(cache) / "build.pkl").read_bytes())["pg"]
    out: dict = dict(games=len(d))

    d["strength"], d["record"] = strength(d)
    c = candidates(d, minutes)
    d["unlisted"], w_sit, out["scratch_model"] = scratch_term(d, c)
    total_terms(d, minutes, pg)
    d["kalshi_total"], sigma, out["ruler_total_games"] = totals_ruler(d)
    out["ruler_total_sigma"] = round(sigma, 2)

    j = d.season.isin(JUDGE).to_numpy()
    feb = d.date.str[5:7].isin(["02", "03", "04"]).to_numpy()
    k26 = (d.season == 2026).to_numpy()

    # step 2 description: the miss seen from the side our price favours, and from the better record
    fav = np.sign(d.shipped) * (d.margin - d.shipped)
    out["miss_by_rating"] = {str(b): [round(float(x.mean()), 3), int(len(x))] for b, x in
                             fav[j].groupby(pd.cut(d.shipped.abs()[j], [0, 2, 4, 6, 9, 40]), observed=True)}
    better = np.sign(d.record) * (d.margin - d.shipped)
    out["miss_by_record_gap"] = {str(b): [round(float(x.mean()), 3), int(len(x))] for b, x in
                                 better[j].groupby(pd.cut(d.record.abs()[j], [0, .1, .2, .3, 1]), observed=True)}

    # margin: declared pair, then each alone, a level shift, and every other version tried
    d["new_margin"] = walked(d, "margin", "shipped", MARGIN_TERMS)
    variants = {"declared_strength_and_unlisted": MARGIN_TERMS, "strength_alone": ["strength"], "unlisted_alone": ["unlisted"],
                "level_shift": ["one"], "record_gap": ["record"]}
    for k in (10, 40):
        d[f"strength_{k}"] = strength(d, prior=k)[0]
        variants[f"strength_prior_{k}"] = [f"strength_{k}"]
    season_dates = d.groupby("season").date.transform("min")
    played = np.array([max(0, days(a, b)) for a, b in zip(season_dates, d.date)]) / 2.1    # games a team has played, about
    d["stretch"] = d.shipped * played / (played + 20)
    variants["stretch_grows_with_games"] = ["stretch"]
    cells = c.groupby(["season", "late"]).sat.mean()
    month = [np.mean([cells.get((t, lt), np.nan) for t in JUDGE if t != s]) for s, lt in zip(c.season, c.late)]
    d["unlisted_month"] = (c.side * np.array(month) * c.share).groupby(c.row).sum().reindex(d.index).fillna(0.0)
    variants["unlisted_month_average"] = ["strength", "unlisted_month"]
    out["margin_variants"] = {n: judge(d, "margin", d.shipped, walked(d, "margin", "shipped", cols), j)
                              for n, cols in variants.items()}

    # total: declared set, the level shift it must beat, each term alone on top of the shift
    d["new_total"] = walked(d, "total", "shipped_total", TOTAL_TERMS)
    d["shift_total"] = walked(d, "total", "shipped_total", ["one"])
    tv = {"declared": TOTAL_TERMS, "level_shift": ["one"], **{f"shift_and_{c_}": ["one", c_] for c_ in TOTAL_TERMS[1:]}}
    out["total_variants"] = {n: judge(d, "total", d.shipped_total, walked(d, "total", "shipped_total", cols), j)
                             for n, cols in tv.items()}

    heads = dict(margin=judge(d, "margin", d.shipped, d.new_margin, j), total=judge(d, "total", d.shipped_total, d.new_total, j))
    adj = holm([heads["margin"]["p"], heads["total"]["p"]])
    for n, a in zip(heads, adj):
        heads[n]["p_holm"] = round(float(a["p_adj"]), 4)
    out["judged"] = heads
    out["total_over_level_shift"] = judge(d, "total", d.shift_total, d.new_total, j)
    for n, a, b, nw in (("margin", "margin", d.shipped, d.new_margin), ("total", "total", d.shipped_total, d.new_total)):
        out[f"{n}_from_feb"] = judge(d, a, b, nw, j & feb)
        out[f"{n}_2025_26_beside"] = judge(d, a, b, nw, k26)
        out[f"{n}_by_season"] = {int(s): judge(d, a, b, nw, (d.season == s).to_numpy())["dmse"] for s in JUDGE}
    out["margin_new_players_rmse"] = [round(rms((d.margin - d.new_players)[j]), 3), round(rms((d.margin - d.new_players)[k26]), 3)]

    # distance to Kalshi by month, 2025-26 (beside, never a verdict)
    month26 = d.date.str[:7]
    for n, actual, ours, new, k in (("margin", "margin", "shipped", "new_margin", "kalshi_margin"),
                                    ("total", "total", "shipped_total", "new_total", "kalshi_total")):
        m = d[k26 & d[k].notna().to_numpy()]
        rows = {}
        for key, x in [*m.groupby(month26[m.index]), ("all", m)]:
            rows[key] = dict(games=len(x), ours=round(rms(x[actual] - x[ours]), 3), new=round(rms(x[actual] - x[new]), 3),
                             kalshi=round(rms(x[actual] - x[k]), 3), dist=round(rms(x[ours] - x[k]), 3),
                             dist_new=round(rms(x[new] - x[k]), 3), lean=round(float((x[ours] - x[k]).mean()), 3))
        out[f"{n}_vs_kalshi_by_month"] = rows

    # where the totals are furthest apart: the widest tenth against the rest
    m = d[d.kalshi_total.notna()].copy()
    m["gap"] = m.shipped_total - m.kalshi_total
    wide = m.gap.abs() >= m.gap.abs().quantile(0.9)
    cols = ["pace", "missing", "b2b", "late", "blowout"]
    out["total_furthest_tenth"] = {n: dict(games=int(len(x)), lean=round(float(x.gap.mean()), 2),
                                           **{col: round(float(x[col].mean()), 3) for col in cols})
                                   for n, x in (("furthest", m[wide]), ("rest", m[~wide]))}
    m[["key", "date", "away", "home", "total", "shipped_total", "new_total", "kalshi_total", "gap"]].round(2).to_csv(
        safe_out(HERE / "totals_ruler.csv.gz"), index=False)

    full = d[j]
    weights = dict(
        note="W182.2 CHALLENGER, NOT FOR USE: neither side beat the shipped price held out. Fit 2022-23 to 2024-25.",
        margin={c_: round(float(v), 4) for c_, v in zip(MARGIN_TERMS, fit(full, "margin", "shipped", MARGIN_TERMS))},
        total={c_: round(float(v), 4) for c_, v in zip(TOTAL_TERMS, fit(full, "total", "shipped_total", TOTAL_TERMS))},
        strength=dict(prior_games=PRIOR_GAMES, last_season_games=LAST_GAMES),
        sit={f: round(float(v), 4) for f, v in zip(FEATURES, w_sit)})
    out["weights"] = weights
    safe_out(HERE / "JUDGE.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
