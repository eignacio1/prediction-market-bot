"""W176.2: one row per game from the event store, walk-forward pre-game means, and the segment table (fit seasons only).

Run: python3 fit.py <store_dir> <games_out.parquet>. Writes segment_table.json and segments.json beside this file.
"""
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nba_engine import rest_of_game as R  # noqa: E402

FIT, TEST, K = (2023, 2024, 2025), 2026, 0.04
MARKS = (2160, 1440, 720, 360, 120, 0)
REG_PREFIX = ("002", "004", "005")          # regular season, playoffs, play-in


def games(store: Path) -> pd.DataFrame:
    rows = []
    for yr in FIT + (TEST,):
        sch = pd.read_parquet(store / f"raw/schedule/schedule_{yr}.parquet")
        sch = sch[sch.game_id.str[:3].isin(REG_PREFIX)].set_index("game_id")
        d = pd.read_parquet(store / f"raw/pbp/pbp_{yr}.parquet",
                            columns=["game_id", "order_index", "period", "seconds_remaining", "score_home", "score_away"])
        d = d[d.game_id.isin(sch.index)].sort_values(["game_id", "order_index"])
        for c in ("score_home", "score_away"):
            d[c] = pd.to_numeric(d[c], errors="coerce")
        d = d.dropna(subset=["score_home", "score_away"])
        for gid, g in d.groupby("game_id", sort=False):
            per, sec = g.period.to_numpy(), g.seconds_remaining.to_numpy()
            h, a = np.maximum.accumulate(g.score_home.to_numpy()), np.maximum.accumulate(g.score_away.to_numpy())
            left = np.where(per <= 4, (4 - per) * 720 + sec, -1)      # regulation seconds left; -1 = overtime
            s = sch.loc[gid]
            row = dict(season=yr, game_id=gid, date=s.game_date, home=s.home_team_abbreviation, away=s.away_team_abbreviation)
            for mark in MARKS:
                at = np.flatnonzero(left >= mark)
                if at.size == 0:
                    break
                row[f"h{mark}"], row[f"a{mark}"] = h[at[-1]], a[at[-1]]
            else:
                row.update(hf=h[-1], af=a[-1], n_ot=max(int(per.max()) - 4, 0))
                ends = [(h[per <= p][-1], a[per <= p][-1]) for p in range(4, int(per.max()) + 1)]
                row["ot"] = [[float(y[0] - x[0]), float(y[1] - x[1])] for x, y in zip(ends, ends[1:])]
                if row["hf"] != row["af"] and row["hf"] + row["af"] == s.home_pts + s.away_pts:
                    rows.append(row)
    g = pd.DataFrame(rows).sort_values(["date", "game_id"]).reset_index(drop=True)
    return rate(g)


def rate(g: pd.DataFrame) -> pd.DataFrame:
    """Walk-forward means, updated only after each game. Home edge and league total come from the fit seasons."""
    tr = g[g.season != TEST]
    hfa, base = float((tr.hf - tr.af).mean()), float((tr.hf + tr.af).mean())
    mr, tr_ = defaultdict(float), defaultdict(float)
    ms, ts = [], []
    for r in g.itertuples():
        m = mr[r.home] - mr[r.away] + hfa
        t = base + tr_[r.home] + tr_[r.away]
        ms.append(m), ts.append(t)
        em, et = r.hf - r.af - m, r.hf + r.af - t
        mr[r.home] += K * em
        mr[r.away] -= K * em
        tr_[r.home] += K * et
        tr_[r.away] += K * et
    g["m"], g["t"] = ms, ts
    return g


def fit_table(g: pd.DataFrame) -> dict:
    m, t = g.m.to_numpy(), g.t.to_numpy()
    mark = {2880: (np.zeros(len(g)), np.zeros(len(g)))}
    mark.update({k: (g[f"h{k}"].to_numpy(), g[f"a{k}"].to_numpy()) for k in MARKS})
    dm = [(mark[e][0] - mark[e][1]) - (mark[s][0] - mark[s][1]) for s, e in R.BLOCKS]
    dt = [(mark[e][0] + mark[e][1]) - (mark[s][0] + mark[s][1]) for s, e in R.BLOCKS]
    w = np.array([np.dot(d, m) / np.dot(m, m) for d in dm])
    w = w / w.sum()
    u = np.array([d.mean() for d in dt])
    u = u / u.sum()
    blocks = []
    for i, (start, end) in enumerate(R.BLOCKS):
        x, s = mark[start][0] - mark[start][1], mark[start][0] + mark[start][1]
        sx, st = x - w[:i].sum() * m, s - u[:i].sum() * t
        em, et = dm[i] - w[i] * m, dt[i] - u[i] * t
        beta = float(np.dot(em, sx) / np.dot(sx, sx)) if i else 0.0
        gamma = float(np.dot(et, st - st.mean()) / np.dot(st - st.mean(), st - st.mean())) if i else 0.0
        rm, rt = em - beta * sx, et - gamma * st
        b = dict(start=start, end=end, w=float(w[i]), u=float(u[i]), beta=beta, gamma=gamma, var_m=float(np.var(rm)),
                 var_t=float(np.var(rt)), cov=float(np.cov(rm, rt, bias=True)[0, 1]))
        if start in R.LATE:
            which = R.bucket(start, x)
            sign = np.where(x == 0, 1.0, np.sign(x))
            b["pools"] = [dict(lead=np.round((sign * em)[which == j], 3).tolist(), total=np.round(et[which == j], 3).tolist())
                          for j in range(len(R.LATE[start]) + 1)]
        blocks.append(b)
    ots = [p for o in g.ot for p in o]
    return dict(fit_seasons=list(FIT), n_games=len(g), mean_total=float(t.mean()), p_ot=float((g.n_ot > 0).mean()),
                ot_points=float(np.sum(ots) / (g.n_ot > 0).sum()), ot=ots, blocks=blocks,
                walk=walk_variances(g))


def walk_variances(g: pd.DataFrame) -> dict:
    """The plain walk's variance per minute, margin and total, fitted at the ends of Q1, half and Q3."""
    fm, ft, taus = [], [], []
    for mark in (2160, 1440, 720):
        left = mark / 60.0
        h, a = g[f"h{mark}"], g[f"a{mark}"]
        hr, ar = g.h0, g.a0
        fm.append(((hr - ar) - (h - a) - g.m * left / 48.0) ** 2 / left)
        ft.append(((hr + ar) - (h + a) - g.t * left / 48.0) ** 2 / left)
    return dict(sigma2_margin=float(np.mean(np.concatenate(fm))), sigma2_total=float(np.mean(np.concatenate(ft))))


def measure(g: pd.DataFrame, table: dict) -> dict:
    """What the game does by segment, against what one variance per minute says it should."""
    out = {"segments": [], "late": [], "carry": {}}
    s2m, s2t = table["walk"]["sigma2_margin"], table["walk"]["sigma2_total"]
    mark = {2880: (0, 0)}
    mark.update({k: (g[f"h{k}"], g[f"a{k}"]) for k in MARKS})
    names = ("Q1", "Q2", "Q3", "Q4 12:00-6:00", "Q4 6:00-2:00", "Q4 last 2:00")
    for name, (s, e), b in zip(names, R.BLOCKS, table["blocks"]):
        mins = (s - e) / 60.0
        dm = (mark[e][0] - mark[e][1]) - (mark[s][0] - mark[s][1])
        dt = (mark[e][0] + mark[e][1]) - (mark[s][0] + mark[s][1])
        out["segments"].append(dict(segment=name, minutes=mins, points_per_min=float(np.mean(dt) / mins),
                                    margin_sd=float(np.std(dm - b["w"] * g.m)), walk_margin_sd=float(np.sqrt(s2m * mins)),
                                    total_sd=float(np.std(dt - b["u"] * g.t)), walk_total_sd=float(np.sqrt(s2t * mins)),
                                    margin_pull=b["beta"], total_pull=b["gamma"]))
    for start, labels in ((360, ("0-5", "6-14", "15+")), (120, ("0", "1-3", "4-8", "9+"))):
        x = mark[start][0] - mark[start][1]
        which = R.bucket(start, x.to_numpy())
        mins = start / 60.0
        dm = (g.h0 - g.a0) - x
        dt = (g.h0 + g.a0) - (mark[start][0] + mark[start][1])
        for j, label in enumerate(labels):
            sel = which == j
            out["late"].append(dict(from_clock=f"{int(mins)}:00", margin=label, games=int(sel.sum()),
                                    points_per_min=float(dt[sel].mean() / mins),
                                    margin_sd=float(np.std((dm - g.m * mins / 48)[sel])), walk_margin_sd=float(np.sqrt(s2m * mins)),
                                    total_sd=float(np.std((dt - g.t * mins / 48)[sel])), walk_total_sd=float(np.sqrt(s2t * mins)),
                                    lead_change_mean=float((np.sign(x) * dm)[sel].mean())))
    for key, hh, full, pre in (("margin", g.h1440 - g.a1440, g.h0 - g.a0, g.m), ("total", g.h1440 + g.a1440, g.h0 + g.a0, g.t)):
        first, second = hh - pre / 2, (full - hh) - pre / 2
        out["carry"][key] = dict(slope=float(np.polyfit(first, second, 1)[0]), corr=float(np.corrcoef(first, second)[0, 1]))
    return out


def main() -> None:
    store, out = Path(sys.argv[1]), Path(sys.argv[2])
    g = games(store)
    g.to_parquet(safe_out(out))
    fit = g[g.season.isin(FIT)].reset_index(drop=True)
    table = fit_table(fit)
    table["data_sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:16]
                            for p in sorted(store.glob("raw/pbp/*.parquet"))}
    safe_out(HERE / "segment_table.json").write_text(json.dumps(table, separators=(",", ":")))
    safe_out(HERE / "segments.json").write_text(json.dumps(measure(fit, table), indent=1))
    print(g.groupby("season").size().to_dict())
    print(json.dumps(measure(fit, table), indent=1))
    print({k: table[k] for k in ("p_ot", "ot_points", "walk", "mean_total")})


if __name__ == "__main__":
    main()
