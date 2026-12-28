"""W184.4 step 5, the bar "on the shared game's own player means": both sets of means as the board uses them, each following the game
(``follow_game``) and each team's points held to the engine's team points the way ``joint.simulate_team`` splits them (a player's
expected points are cut only when the named players add past 97% of the team's). Same declared version, same 2024-25 and 2025-26 rows,
nothing chosen from it. A team-game's named players are those who played. Writes JOINT_CHECK.json.
PYTHONPATH=../../src python joint_check.py <NBA_EVENTS raw> <rows180.pkl>"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import fit as F
from _fence import safe_out
import read as R
import tonight as T
from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code
from prediction_market_bot.nba_engine import follow_game as FG, joint as J
from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2

SV = F.SV
SEASONS = (2025, 2026)


def main(raw: Path, rows_path: Path) -> None:
    R.consts = json.loads(Path(V2.PC.REFERENCE / "nba_props_v2_2025_26.json").read_text())
    tonight = json.loads((F.HERE / "TONIGHT.json").read_text())
    fitted = json.loads((F.HERE / "FIT.json").read_text())
    d = T.terms(F.walk(F.box(raw, (2024,) + SEASONS)), raw)
    d["g"] = d.game_id.astype(str).str.lstrip("0")
    s = pd.read_csv(F.ROOT / "12_EXPLORATORY" / "nba_joined_run" / "season_table.csv.gz", dtype={"game_id": str})
    e = pd.concat([s.assign(team=s.home, exp=(s.eng_total + s.eng_margin) / 2), s.assign(team=s.away, exp=(s.eng_total - s.eng_margin) / 2)])
    e["g"], e["team_k"] = e.game_id.str.lstrip("0"), e.team.map(kalshi_code)
    rows = pd.read_pickle(rows_path)
    rows = rows[rows.season.isin(SEASONS)].assign(g=lambda r: r.game.astype(str).str.lstrip("0"))
    extra = [c for c in d.columns if c[:2] in ("d5", "d1") or c[:4] in ("opp_", "vac_")] + ["b2b", "team_id"]
    j = rows.merge(d[["g", "person_id"] + extra], left_on=["g", "player"], right_on=["g", "person_id"], how="left")
    own = d.groupby(["season", "date", "g", "team_id"], as_index=False).points.sum().sort_values("date")
    own["own"] = own.groupby(["season", "team_id"]).points.transform(lambda x: x.shift().expanding(FG.MIN_GAMES).mean())
    ids = set(d.team_id)
    abbr = {}
    for season in SEASONS:
        sch = pd.read_parquet(raw / "schedule" / f"schedule_{season}.parquet")
        for side in ("home", "away"):
            abbr.update({(str(g).lstrip("0"), t): kalshi_code(a)
                         for g, t, a in zip(sch.game_id, sch[f"{side}_team_id"], sch[f"{side}_team_abbreviation"]) if t in ids})
    own["team_k"] = [abbr.get((g, t)) for g, t in zip(own.g, own.team_id)]
    m = own.merge(e[["g", "team_k", "exp"]], on=["g", "team_k"], how="inner")
    j = j.merge(m[["g", "team_id", "exp", "own"]], on=["g", "team_id"], how="left")
    ratio = np.array([FG.ratio(x, y if pd.notna(y) else None) if pd.notna(x) else 1.0 for x, y in zip(j.exp, j.own)])
    out = {"rows": len(j), "rows_with_a_game_level": int((ratio != 1).sum()), "stats": {}}
    for st in SV.STATS:
        k = fitted["form"][st]["k"]
        means = {"shared": j[f"C2_{st}"].to_numpy(float), "price_v2": j[f"v2_{st}"].to_numpy(float),
                 "new": R.judged(j, st, tonight[st]["final_coef"], k, j.min_if)}
        err = {}
        for name, v in means.items():
            v = v * ratio ** FG.B[st]
            if st == "points":
                named = pd.Series(v, index=j.index).groupby([j.g, j.team_id]).transform("sum")
                cap = np.where(j.exp.notna(), np.minimum(1.0, j.exp / (named + J.JointParams.rest_floor * j.exp)), 1.0)
                out.setdefault("share_of_rows_cut", {})[name] = round(float(np.mean(cap < 1)), 4)
                out.setdefault("mean_points_error", {})[name] = round(float(np.mean(v * cap - j[f"y_{st}"])), 3)
                v = v * cap
            err[name] = (j[f"y_{st}"].to_numpy(float) - v) ** 2
        out["stats"][st] = {"miss_sq": {n: round(float(x.mean()), 4) for n, x in err.items()},
                            "new_minus_shared": F.clustered(err["new"] - err["shared"], j.g),
                            "new_minus_price_v2": F.clustered(err["new"] - err["price_v2"], j.g)}
    safe_out(F.HERE / "JOINT_CHECK.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
