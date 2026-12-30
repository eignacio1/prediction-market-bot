"""W185.4 step 2: 184.2's three, 184.4's player switch, and both, on the same held-out player-games. Rule: SPEC.md.

    PYTHONPATH=src python 12_EXPLORATORY/nba_as_one_185/together.py <NBA_EVENTS root> <nba_181 cache dir> <rows180.pkl>
none  = what the second price does with no injury report and every new switch off: C2 player means, points ratio follow
three = 184.2's: a price without a report, the new total, points and rebounds on the pace follow
tries = 184.4's player means alone, on the none game
all   = both (the declared bundle)
Player-games of 2024-25 and 2025-26 (those who played); each team's points held to the variant's team points as ``joint`` does."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
for p in (EXP, EXP / "switch_on_184", EXP / "per_minute_184"):
    sys.path.insert(0, str(p))
import together_nba as TN  # noqa: E402
from _fence import safe_out  # noqa: E402
import fit as F  # noqa: E402
import read as R  # noqa: E402
import tonight as T  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code  # noqa: E402
from prediction_market_bot.nba_engine import follow_game as FG, joint as J  # noqa: E402
from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

SV = F.SV
SEASONS = (2025, 2026)
VARIANTS = ("none", "three", "tries", "all")


def look(diff, date) -> list:
    by = {k: list(v) for k, v in pd.Series(np.asarray(diff)).groupby(np.asarray(date))}
    return [round(float(v), 4) for v in cluster_bootstrap(by)]


def clip(x):
    return np.clip(x, *FG.CAP)


def sides_table(root: Path, cache: Path) -> pd.DataFrame:
    """One row per team-game: the variant's expected team points, tonight's possessions and the team's usual points and pace."""
    d = TN.prices(root, cache)
    t = TN.M.T.table()
    t["game_id"] = t.game_id.astype(str).str.zfill(10)
    d["game_id"] = d.game_id.astype(str).str.zfill(10)
    d = d.merge(t[["game_id", "date", "home", "away", "form", "stakes", "home_b2b", "away_b2b"]], on="game_id")
    sw = json.loads((HERE.parents[1] / "data" / "reference" / "season_shift_weights.json").read_text())
    w, rp = sw["weights"], sw["rest_points"]
    season_m = (w["margin"]["form"] * d.form + w["margin"]["stakes"] * d.stakes
                + w["margin"]["rest"] * (rp["home_b2b"] * d.home_b2b + rp["away_b2b"] * d.away_b2b))
    s = pd.read_csv(EXP / "nba_team_form" / "shift.csv.gz", dtype={"game_id": str})
    s["game_id"] = s.game_id.str.split(".").str[0].str.zfill(10)
    r = pd.read_csv(EXP / "nba_total_182" / "pred.csv.gz", dtype={"game_id": str})[["game_id", "level", "pa"]]
    r["game_id"] = r.game_id.str.zfill(10)
    d = d.merge(s[["game_id", "shift_total"]], on="game_id", how="left").merge(r, on="game_id")
    d["m_none"], d["m_three"] = d.old, d.blind + season_m
    d["t_none"] = d.t_old
    base = d.t_blind + w["total"]["form"] * d.shift_total.fillna(0)
    d["t_three"] = base + TN.W_TOTAL_V2 * (d.level - base)
    cols = ["game_id", "season", "date", "team", "pa", "exp_none", "exp_three"]
    out = pd.concat([d.assign(team=d.home, **{f"exp_{v}": (d[f"t_{v}"] + d[f"m_{v}"]) / 2 for v in ("none", "three")}),
                     d.assign(team=d.away, **{f"exp_{v}": (d[f"t_{v}"] - d[f"m_{v}"]) / 2 for v in ("none", "three")})])[cols]
    tb = TN.TB.rd(f"{root}/raw/team_box")
    tb["game_id"] = tb.game_id.astype(str).str.zfill(10)
    tm = tb.groupby("game_id").agg(ps=("field_goals_attempted", "sum"), oreb=("rebounds_offensive", "sum"), to=("turnovers", "sum"),
                                   fta=("free_throws_attempted", "sum"), mn=("minutes", lambda x: TN.TB.mins(x).max() / 5))
    tb = tb[["game_id", "team_tricode", "points"]].rename(columns={"team_tricode": "team", "points": "pts"}).join(tm, on="game_id")
    tb["pace"] = (tb.ps - tb.oreb + tb.to + .44 * tb.fta) / 2 / tb.mn * 48
    out = out.merge(tb[["game_id", "team", "pts", "pace"]], on=["game_id", "team"]).sort_values("date")
    g = out.groupby(["season", "team"])
    out["usual"] = g.pts.transform(lambda x: x.shift().expanding(FG.MIN_GAMES).mean())
    out["usual_pa"] = g.pace.transform(lambda x: x.shift().expanding(FG.MIN_GAMES).mean())
    out["team_k"] = out.team.map(kalshi_code)
    return out


def main(root: str, cache: str, rows_path: str) -> None:
    raw = Path(root) / "raw"
    sides = sides_table(Path(root), Path(cache))
    R.consts = json.loads(Path(V2.PC.REFERENCE / "nba_props_v2_2025_26.json").read_text())
    tonight = json.loads((F.HERE / "TONIGHT.json").read_text())
    fitted = json.loads((F.HERE / "FIT.json").read_text())
    d = T.terms(F.walk(F.box(raw, (2024,) + SEASONS)), raw)
    d["g"] = d.game_id.astype(str).str.lstrip("0")
    rows = pd.read_pickle(rows_path)
    rows = rows[rows.season.isin(SEASONS)].assign(g=lambda r: r.game.astype(str).str.lstrip("0"))
    extra = [c for c in d.columns if c[:2] in ("d5", "d1") or c[:4] in ("opp_", "vac_")] + ["b2b", "team_id"]
    j = rows.merge(d[["g", "person_id"] + extra], left_on=["g", "player"], right_on=["g", "person_id"], how="left")
    abbr, ids = {}, set(d.team_id)
    for season in SEASONS:
        sch = pd.read_parquet(raw / "schedule" / f"schedule_{season}.parquet")
        for side in ("home", "away"):
            abbr.update({(str(g).lstrip("0"), t): kalshi_code(a)
                         for g, t, a in zip(sch.game_id, sch[f"{side}_team_id"], sch[f"{side}_team_abbreviation"]) if t in ids})
    j["team_k"] = [abbr.get((g, t)) for g, t in zip(j.g, j.team_id)]
    sides["g"] = sides.game_id.str.lstrip("0")
    j = j.merge(sides.assign(gdate=sides.date)[["g", "team_k", "gdate", "exp_none", "exp_three", "usual", "usual_pa", "pa", "pts"]], on=["g", "team_k"], how="inner")
    j = j.dropna(subset=["usual", "usual_pa"]).reset_index(drop=True)
    date = pd.to_datetime(j.gdate).dt.strftime("%Y-%m-%d")
    out = {"rows": len(j), "rows_before_join": len(rows), "games": int(j.g.nunique()), "stats": {}, "team_sum": {}}
    for st in SV.STATS:
        k = fitted["form"][st]["k"]
        old = j[f"C2_{st}"].to_numpy(float)
        new = R.judged(j, st, tonight[st]["final_coef"], k, j.min_if)
        err = {}
        for v in VARIANTS:
            exp = j.exp_three if v in ("three", "all") else j.exp_none
            mean = new if v in ("tries", "all") else old
            f = clip(exp / j.usual) ** FG.B[st]
            if v in ("three", "all") and st in FG.B_PACE:
                a, b = FG.B_PACE[st]
                f = clip(j.pa / j.usual_pa) ** a * clip((exp / j.pa) / (j.usual / j.usual_pa)) ** b
            val = np.asarray(mean * f, dtype=float)
            if st == "points":
                named = pd.Series(val).groupby([j.g, j.team_id]).transform("sum")
                cap = np.minimum(1.0, exp / (named + J.JointParams.rest_floor * exp))
                val = val * cap.to_numpy()
                side = pd.DataFrame({"g": j.g, "t": j.team_id, "v": val, "y": j[f"y_{st}"]}).groupby(["g", "t"])[["v", "y"]].sum()
                out["team_sum"][v] = {"rows_cut": round(float(np.mean(np.asarray(cap) < 1)), 4),
                                      "named_minus_actual": round(float((side.v - side.y).mean()), 3),
                                      "named_abs_miss": round(float((side.v - side.y).abs().mean()), 3)}
            err[v] = (j[f"y_{st}"].to_numpy(float) - val) ** 2
        out["stats"][st] = {"miss_sq": {v: round(float(e.mean()), 4) for v, e in err.items()},
                            "all - three": look(err["all"] - err["three"], date),
                            "all - tries": look(err["all"] - err["tries"], date),
                            "tries - none": look(err["tries"] - err["none"], date),
                            "three - none": look(err["three"] - err["none"], date),
                            "by_season all - three": {int(s): look((err["all"] - err["three"])[j.season == s], date[j.season == s])
                                                      for s in SEASONS}}
    safe_out(HERE / "TOGETHER.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main(*sys.argv[1:4])
