"""W184.2 step 2: the NBA bundle on the server's usual case (no injury report), none on v all on. Rule: SPEC.md.

    PYTHONPATH=src python 12_EXPLORATORY/switch_on_184/together_nba.py <NBA_EVENTS root> <nba_181 cache dir>
none  = the fallback price (TOTAL_V2 and PACE_FOLLOW do nothing without who-plays)
alone = NO_REPORT: nobody ruled out, season pieces at their committed weights
all   = alone, the total moved .659 toward the new total model (its ``level`` column), players on possessions and points per possession"""
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
for p in (EXP / "nba_181", EXP / "one_game_183"):
    sys.path.insert(0, str(p))
import morning as M  # noqa: E402
import tables as TB  # noqa: E402
from prediction_market_bot.nba_engine import follow_game as FG  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

W_TOTAL_V2 = 0.659


def safe_out(path):   # local copy of 12_EXPLORATORY/_fence.safe_out; writes only inside this folder
    p = Path(path).resolve()
    if HERE != p and HERE not in p.parents:
        raise PermissionError(f"refusing to write outside {HERE}: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def prices(root: Path, cache: Path) -> pd.DataFrame:
    """nba_181/morning.py's build, keeping the total as well as the margin."""
    M.CACHE = cache
    real = M.R.V3.game_means
    kept = []

    def both(*a, **k):
        got = real(*a, **k)
        if sys._getframe(1).f_code is M.prices.__code__:     # the three pricing calls, not the training's
            kept.append(got[1])
        return got

    M.R.V3.game_means = both
    d = M.prices(root)
    M.R.V3.game_means = real
    assert len(kept) == 3 * len(d), (len(kept), len(d))
    d["t_old"], d["t_blind"] = kept[0::3], kept[1::3]     # per game: old, blind, informed
    return d


def look(diff: pd.Series, date: pd.Series) -> list:
    by = {k: list(v) for k, v in pd.Series(diff.values).groupby(pd.to_datetime(date).dt.strftime("%Y-%m-%d").values)}
    return [round(float(v), 4) for v in cluster_bootstrap(by)]


def main(root: str, cache: str) -> None:
    d = prices(Path(root), Path(cache))
    t = M.T.table()
    t["game_id"] = t.game_id.astype(str).str.zfill(10)
    d["game_id"] = d.game_id.astype(str).str.zfill(10)
    d = d.merge(t[["game_id", "date", "home", "away", "form", "stakes", "home_b2b", "away_b2b"]], on="game_id")
    sw = json.loads((HERE.parents[1] / "data" / "reference" / "season_shift_weights.json").read_text())
    w, rp = sw["weights"], sw["rest_points"]
    season_m = (w["margin"]["form"] * d.form + w["margin"]["stakes"] * d.stakes
                + w["margin"]["rest"] * (rp["home_b2b"] * d.home_b2b + rp["away_b2b"] * d.away_b2b))
    s = pd.read_csv(EXP / "nba_team_form" / "shift.csv.gz", dtype={"game_id": str})
    s["game_id"] = s.game_id.str.split(".").str[0].str.zfill(10)
    r = pd.read_csv(EXP / "nba_total_182" / "pred.csv.gz", dtype={"game_id": str})[["game_id", "y", "level", "pa"]]
    d = d.merge(s[["game_id", "shift_total"]], on="game_id", how="left").merge(r, on="game_id")
    d["m_none"], d["m_alone"] = d.old, d.blind + season_m
    d["m_all"] = d.m_alone                                  # TOTAL_V2 and PACE_FOLLOW never touch the margin
    d["t_none"] = d.t_old
    d["t_alone"] = d.t_blind + w["total"]["form"] * d.shift_total.fillna(0)
    d["t_all"] = d.t_alone + W_TOTAL_V2 * (d.level - d.t_alone)
    judged = d.season.isin((2023, 2024, 2025))
    out = {"games": {"judged": int(judged.sum()), "beside 2025-26": int((d.season == 2026).sum())}, "game": {}, "players": {}}
    for lab, k in (("judged", judged), ("beside 2025-26", d.season == 2026)):
        q, got = d[k], {}
        for what, y, c in (("margin", q.margin, "m"), ("total", q.y, "t")):
            se = {v: (y - q[f"{c}_{v}"]) ** 2 for v in ("none", "alone", "all")}
            got[what] = {"rmse": {v: round(float(e.mean() ** .5), 3) for v, e in se.items()},
                         "all - none": look(se["all"] - se["none"], q.date), "all - alone": look(se["all"] - se["alone"], q.date)}
        out["game"][lab] = got

    p, _, _ = TB.load(f"{root}/raw/player_box", f"{root}/raw/team_box")
    tb = TB.rd(f"{root}/raw/team_box")
    tb["game_id"] = tb.game_id.astype(str).str.zfill(10)
    tm = tb.groupby("game_id").agg(ps=("field_goals_attempted", "sum"), oreb=("rebounds_offensive", "sum"), to=("turnovers", "sum"),
                                   fta=("free_throws_attempted", "sum"), mn=("minutes", lambda x: TB.mins(x).max() / 5))
    tb = tb[["game_id", "team_tricode", "points"]].rename(columns={"team_tricode": "team"}).join(tm, on="game_id")
    tb["pace"] = (tb.ps - tb.oreb + tb.to + .44 * tb.fta) / 2 / tb.mn * 48          # as tables.load: both teams' possessions per 48
    sides = pd.concat([d.assign(team=d.home, **{v: (d[f"t_{v}"] + d[f"m_{v}"]) / 2 for v in ("none", "alone", "all")}),
                       d.assign(team=d.away, **{v: (d[f"t_{v}"] - d[f"m_{v}"]) / 2 for v in ("none", "alone", "all")})])
    sides = sides[["game_id", "season", "date", "team", "none", "alone", "all", "pa"]].copy()
    sides = sides.merge(tb[["game_id", "team", "points", "pace"]].rename(columns={"points": "pts"}), on=["game_id", "team"]).sort_values("date")
    gr = sides.groupby(["season", "team"])
    sides["usual"] = gr.pts.transform(lambda x: x.shift().expanding(FG.MIN_GAMES).mean())
    sides["usual_pa"] = gr.pace.transform(lambda x: x.shift().expanding(FG.MIN_GAMES).mean())
    sides = sides.dropna(subset=["usual", "usual_pa"])
    clip = lambda x: x.clip(*FG.CAP)  # noqa: E731
    p = p.drop(columns=["season", "date"], errors="ignore").merge(sides, on=["game_id", "team"]).sort_values("date")
    g = p.groupby(["season", "person_id"])
    p["m"] = g["min"].transform(lambda x: x.shift().expanding(FG.MIN_GAMES).mean())
    for c in TB.S:
        p["avg"] = g[c].transform(lambda x: x.shift().expanding(FG.MIN_GAMES).mean())
        q = p[(p.m >= 20) & (p.avg > .3)].copy()
        pred = {v: q.avg * clip(q[v] / q.usual) ** FG.B[c] for v in ("none", "alone", "all")}
        if c in FG.B_PACE:
            a, b = FG.B_PACE[c]
            pred["all"] = q.avg * clip(q.pa / q.usual_pa) ** a * clip((q["all"] / q.pa) / (q.usual / q.usual_pa)) ** b
        for lab, k in (("judged", q.season.isin((2023, 2024, 2025))), ("beside 2025-26", q.season == 2026)):
            se = {v: (q[c][k] - x[k]) ** 2 for v, x in pred.items()}
            out["players"].setdefault(lab, {})[c] = {"n": int(k.sum()), "mse none": round(float(se["none"].mean()), 4),
                                                     "all - none": look(se["all"] - se["none"], q.date[k]),
                                                     "all - alone": look(se["all"] - se["alone"], q.date[k])}
    safe_out(HERE / "TOGETHER_NBA.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])
