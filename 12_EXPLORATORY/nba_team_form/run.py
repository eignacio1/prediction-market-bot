"""W178.1: fit, judge once, write shift.csv.gz, results.json. Usage: python run.py <NBA event store raw dir>.

The filter is the live module's own code (nba_engine/team_form.py). Every setting and coefficient is fitted on seasons other than the one scored.
"""
from __future__ import annotations

import itertools
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out                                                    # noqa: E402
from prediction_market_bot.nba_engine import team_form as T                      # noqa: E402
from prediction_market_bot.nba_engine.temporal_evolution import asof_ew          # noqa: E402

SEED, DRAWS = 20261224, 4000
TRAIN_ON = {2023: (2024, 2025), 2024: (2023, 2025), 2025: (2023, 2024), 2026: (2023, 2024, 2025)}
PRE = (2023, 2024, 2025)
GRID = dict(p0=(1.0, 1.5, 2.5, 4.0), q=(0.0, 0.15, 0.3, 0.6), mult=(1.0, 2.0, 4.0), w=(0.0, 0.33, 0.67, 1.0), jump=(0.0, 1.0, 2.0, 4.0))
OFF = dict(mult=1.0, w=1.0, jump=0.0)
VERSIONS = {"filter": (), "filter+a": ("mult",), "filter+b": ("w",), "filter+c": ("jump",), "F-all": ("mult", "w", "jump")}
HALFLIVES = (4.0, 8.0, 16.0, 32.0, 64.0)


def mmss(x):
    x = str(x or "")
    if ":" not in x:
        return 0.0
    m, s = x.split(":")[:2]
    return float(m) + float(s) / 60.0


def load(raw):
    d = pd.read_csv(ROOT / "12_EXPLORATORY/nba_joined_run/season_table.csv.gz")
    d = d.sort_values(["date", "game_id"]).reset_index(drop=True)
    seasons = {}
    for season, g in d.groupby("season"):
        p = pd.read_parquet(Path(raw) / "player_box" / ("player_box_%d.parquet" % season))
        p["gid"] = p.game_id.astype(int)
        p["min"] = [mmss(x) for x in p.minutes]
        p = p[(p["min"] > 0) & p.gid.isin(g.game_id)]
        day = dict(zip(g.game_id, g.date))
        threes = [(day[r.gid], r.gid, r.team_tricode, int(r.person_id), float(r.three_pointers_made), float(r.three_pointers_attempted))
                  for r in p.itertuples()]
        minutes = [(day[r.gid], r.team_tricode, int(r.person_id), r.min) for r in p.itertuples()]
        luck = T.luck_points(threes)
        dates = defaultdict(list)
        for r in g.itertuples():
            rh, ra = T.sides(r.eng_margin, r.eng_total, r.margin, r.total)
            dates[r.date].append((r.game_id, r.home, r.away, rh, ra, luck.get((r.game_id, r.home), 0.0), luck.get((r.game_id, r.away), 0.0)))
        var = np.concatenate([[x[3] for v in dates.values() for x in v], [x[4] for v in dates.values() for x in v]]).var()
        seasons[season] = dict(table=g, dates=dict(dates), jumps=T.trade_jumps(minutes), var=var,
                               games_with_box=int(p.gid.nunique()))
    return d, seasons


def run_filter(sd, settings, obs_var):
    """Raw (margin, total) shift for every game of one season, each read before its date's results."""
    dl = T.deadline_for(min(sd["dates"]))
    f = T.Filter(obs_var=obs_var, deadline=dl, jumps=sd["jumps"], **settings)
    out = {}
    for date in sorted(sd["dates"]):
        for gid, home, away, *_ in sd["dates"][date]:
            out[gid] = f.raw_shift(home, away, date)
        f.update_date(date, sorted(sd["dates"][date], key=lambda x: str(x[0])))
    return np.array([out[g] for g in sd["table"].game_id])


def l25_raw(sd):
    hist, out = defaultdict(list), {}
    for date in sorted(sd["dates"]):
        for gid, home, away, *_ in sd["dates"][date]:
            out[gid] = T.l25(hist, home, away)
        for gid, home, away, rh, ra, *_ in sorted(sd["dates"][date], key=lambda x: str(x[0])):
            hist[home].append(rh - ra)
            hist[away].append(ra - rh)
    return np.array([out[g] for g in sd["table"].game_id])


def ew_raw(sd, halflife):
    g = sd["table"]
    res = (g.margin - g.eng_margin).to_numpy()
    rows = defaultdict(list)                                  # team -> [(row, sign)]
    for i, r in enumerate(g.itertuples()):
        rows[r.home].append((i, 1.0))
        rows[r.away].append((i, -1.0))
    val = {}
    for team, v in rows.items():
        ew = asof_ew([res[i] * s for i, s in v], halflife)
        for (i, _), e in zip(v, ew):
            val[(i, team)] = 0.0 if np.isnan(e) else float(e)
    return np.array([val[(i, r.home)] - val[(i, r.away)] for i, r in enumerate(g.itertuples())])


def beta(x, y):
    den = float(x @ x)
    return float(x @ y) / den if den else 0.0


def resid(seasons, s, col):
    g = seasons[s]["table"]
    return (g[col] - g["eng_" + col]).to_numpy()


def fit_on(seasons, train, raws):
    """raws: season -> {key: (n,) or (n,2) raw shift}. Picks the key with the least squared margin error on ``train``."""
    best = None
    y = np.concatenate([resid(seasons, s, "margin") for s in train])
    for key in raws[train[0]]:
        x = np.concatenate([raws[s][key] if raws[s][key].ndim == 1 else raws[s][key][:, 0] for s in train])
        b = beta(x, y)
        sse = float(((y - b * x) ** 2).sum())
        if best is None or sse < best[0]:
            best = (sse, key, b)
    return best[1], best[2]


def boot(diff_by_date):
    """Mean per game of a paired squared-error difference, date-clustered 95% interval."""
    sums = np.array([v.sum() for v in diff_by_date])
    ns = np.array([len(v) for v in diff_by_date])
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(sums), size=(DRAWS, len(sums)))
    draws = sums[idx].sum(1) / ns[idx].sum(1)
    return float(sums.sum() / ns.sum()), float(np.quantile(draws, .025)), float(np.quantile(draws, .975)), float(draws.std())


def score(d, delta, mask):
    x = d[mask].assign(delta=delta[mask])
    groups = [g.delta.to_numpy() for _, g in x.groupby("date")]
    mean, lo, hi, se = boot(groups)
    return dict(n=int(mask.sum()), change=round(mean, 3), lo=round(lo, 3), hi=round(hi, 3), se=round(se, 3),
                by_season={int(s): round(float(g.delta.mean()), 3) for s, g in x.groupby("season")})


def main(raw):
    d, seasons = load(raw)
    obs = {s: float(np.mean([seasons[t]["var"] for t in TRAIN_ON[s]])) for s in seasons}
    keys = list(itertools.product(*GRID.values()))
    names = list(GRID)

    # raw filter output for every setting; R depends on the training set, so it is computed per (scored season's R, season run)
    cache = {}

    def raws_for(scored, season):
        k = (scored, season)
        if k not in cache:
            cache[k] = {key: run_filter(seasons[season], dict(zip(names, key)), obs[scored]) for key in keys}
        return cache[k]

    shifts = {v: {} for v in list(VERSIONS) + ["l25", "ew"]}
    chosen = {v: {} for v in shifts}
    l25s = {s: {"l25": l25_raw(seasons[s])} for s in seasons}
    ews = {s: {h: ew_raw(seasons[s], h) for h in HALFLIVES} for s in seasons}
    for scored in seasons:
        train = TRAIN_ON[scored]
        allraw = {s: raws_for(scored, s) for s in set(train) | {scored}}
        for v, free in VERSIONS.items():
            allowed = [k for k in keys if all(dict(zip(names, k))[n] == OFF[n] for n in OFF if n not in free)]
            sub = {s: {k: allraw[s][k] for k in allowed} for s in allraw}
            key, bm = fit_on(seasons, train, sub)
            xt = np.concatenate([allraw[s][key][:, 1] for s in train])
            bt = beta(xt, np.concatenate([resid(seasons, s, "total") for s in train]))
            out = allraw[scored][key]
            shifts[v][scored] = np.column_stack([bm * out[:, 0], bt * out[:, 1]])
            chosen[v][scored] = dict(zip(names, key), beta_margin=round(bm, 4), beta_total=round(bt, 4), obs_var=round(obs[scored], 3))
        for v, src in (("l25", l25s), ("ew", ews)):
            key, b = fit_on(seasons, train, src)
            shifts[v][scored] = np.column_stack([b * src[scored][key], np.zeros(len(src[scored][key]))])
            chosen[v][scored] = dict(key=key, beta_margin=round(b, 4))
        del cache
        cache = {}
        print("fitted", scored, chosen["F-all"][scored], flush=True)

    d = d.sort_values(["season", "date", "game_id"]).reset_index(drop=True)
    order = np.concatenate([seasons[s]["table"].game_id.to_numpy() for s in sorted(seasons)])
    assert (d.game_id.to_numpy() == order).all()
    stacked = {v: np.vstack([shifts[v][s] for s in sorted(seasons)]) for v in shifts}
    em = (d.margin - d.eng_margin).to_numpy()
    et = (d.total - d.eng_total).to_numpy()
    pre = d.season.isin(PRE).to_numpy()
    gp, seen = np.zeros(len(d)), defaultdict(int)
    for i, r in enumerate(d.itertuples()):
        gp[i] = (seen[(r.season, r.home)] + seen[(r.season, r.away)]) / 2
        seen[(r.season, r.home)] += 1
        seen[(r.season, r.away)] += 1
    out = dict(games_with_box={int(s): seasons[s]["games_with_box"] for s in seasons}, chosen=chosen, versions={})
    for v, sh in stacked.items():
        dm = (em - sh[:, 0]) ** 2 - em ** 2
        dt_ = (et - sh[:, 1]) ** 2 - et ** 2
        out["versions"][v] = dict(margin=score(d, dm, pre), margin_late=score(d, dm, pre & (gp >= 50)),
                                  margin_early=score(d, dm, pre & (gp < 50)), margin_2026=score(d, dm, ~pre))
        if v not in ("l25", "ew"):
            out["versions"][v]["total"] = score(d, dt_, pre)
            out["versions"][v]["total_2026"] = score(d, dt_, ~pre)
    paired = (em - stacked["F-all"][:, 0]) ** 2 - (em - stacked["l25"][:, 0]) ** 2
    out["F-all_minus_l25"] = dict(pre=score(d, paired, pre), season_2026=score(d, paired, ~pre))

    f, l = out["versions"]["F-all"]["margin"], out["versions"]["l25"]["margin"]
    passes = f["hi"] < 0 and sum(x < 0 for x in f["by_season"].values()) >= 2
    ships = "F-all" if passes and f["change"] < l["change"] else "l25"
    out["pass_rule"] = dict(F_all_passes=bool(passes), l25_change=l["change"], ships=ships)

    k = d.kalshi_margin.notna().to_numpy() & ~pre
    out["rmse_2026_with_kalshi"] = dict(n=int(k.sum()), kalshi=rmse(d.margin[k] - d.kalshi_margin[k]), engine=rmse(em[k]),
                                        **{v: rmse(em[k] - stacked[v][k, 0]) for v in ("l25", "F-all")})

    sh = stacked[ships]
    pd.DataFrame(dict(game_id=d.game_id, shift_margin=sh[:, 0].round(4), shift_total=sh[:, 1].round(4))).to_csv(
        safe_out("nba_team_form/shift.csv.gz"), index=False, compression={"method": "gzip", "mtime": 0})
    out["live"] = dict(ships=ships, obs_var=chosen["F-all"][2026]["obs_var"],
                       settings={n: chosen["F-all"][2026][n] for n in names},
                       beta_margin=chosen["F-all"][2026]["beta_margin"], beta_total=chosen["F-all"][2026]["beta_total"],
                       beta_l25=chosen["l25"][2026]["beta_margin"])
    safe_out("nba_team_form/results.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["pass_rule"]))
    for v, r in out["versions"].items():
        print(v, {k_: (x["change"], x["lo"], x["hi"], x["by_season"]) for k_, x in r.items()})
    print(out["F-all_minus_l25"], out["rmse_2026_with_kalshi"], out["live"], sep="\n")


def rmse(x):
    return round(float(np.sqrt(np.mean(np.square(x)))), 3)


if __name__ == "__main__":
    main(sys.argv[1])
