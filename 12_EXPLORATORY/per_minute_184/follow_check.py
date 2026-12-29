"""W184.4 step 5: on the board the players also follow the game (GG-2192). Does the multiplier still help on top of that, and does its
opponent part count pace twice? 2023-24 only (fit side), coefficients fitted on 2021-22 and 2022-23. Writes FOLLOW_CHECK.json.
PYTHONPATH=../../src python follow_check.py <NBA_EVENTS raw> <rows180.pkl>"""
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
from prediction_market_bot.nba_engine import follow_game as FG
from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2

SV = F.SV


def main(raw: Path, rows_path: Path) -> None:
    R.consts = json.loads(Path(V2.PC.REFERENCE / "nba_props_v2_2025_26.json").read_text())
    fitted = json.loads((F.HERE / "FIT.json").read_text())
    tonight = json.loads((F.HERE / "TONIGHT.json").read_text())
    d = T.terms(F.walk(F.box(raw, (2021,) + F.FIT)), raw)
    d["g"] = d.game_id.astype(str).str.lstrip("0")
    s = pd.read_csv(F.ROOT / "12_EXPLORATORY" / "nba_joined_run" / "season_table.csv.gz", dtype={"game_id": str})
    e = pd.concat([s.assign(team=s.home, exp=(s.eng_total + s.eng_margin) / 2), s.assign(team=s.away, exp=(s.eng_total - s.eng_margin) / 2)])
    e["g"] = e.game_id.str.lstrip("0")
    rows = pd.read_pickle(rows_path)
    rows = rows[rows.season == 2024].assign(g=lambda r: r.game.astype(str).str.lstrip("0"))
    extra = [c for c in d.columns if c[:2] in ("d5", "d1") or c[:4] in ("opp_", "vac_")] + ["b2b", "team_id"]
    j = rows.merge(d[["g", "person_id"] + extra], left_on=["g", "player"], right_on=["g", "person_id"], how="left")
    # the team's expected points over its average so far, by team-game
    raw_team = d.groupby(["season", "date", "g", "team_id"], as_index=False).points.sum().sort_values("date")
    raw_team["own"] = raw_team.groupby(["season", "team_id"]).points.transform(lambda x: x.shift().expanding(FG.MIN_GAMES).mean())
    from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code
    sch = pd.read_parquet(raw / "schedule" / "schedule_2024.parquet", columns=["game_id", "home_team_id", "home_team_abbreviation",
                                                                               "away_team_id", "away_team_abbreviation"])
    abbr = {}
    for side in ("home", "away"):
        abbr.update({(str(g).lstrip("0"), t): kalshi_code(a) for g, t, a in zip(sch.game_id, sch[f"{side}_team_id"], sch[f"{side}_team_abbreviation"]) if t in set(d.team_id)})
    raw_team["team"] = [abbr.get((g, t)) for g, t in zip(raw_team.g, raw_team.team_id)]
    raw_team["team_k"] = raw_team.team
    e["team_k"] = e.team.map(kalshi_code)
    m = raw_team.merge(e[["g", "team_k", "exp"]], on=["g", "team_k"], how="inner")
    j = j.merge(m[["g", "team_id", "exp", "own"]], on=["g", "team_id"], how="left")
    ratio = np.array([FG.ratio(x, y if pd.notna(y) else None) if pd.notna(x) else 1.0 for x, y in zip(j.exp, j.own)])
    out = {"rows": len(j), "rows_with_a_game_level": int((ratio != 1).sum()), "stats": {}}
    for st in SV.STATS:
        k = fitted["form"][st]["k"]
        kept = tonight[st]["kept"]
        _e, _g, c = T.score(d, st, k, kept)                   # fitted 2021-22, 2022-23
        coef = dict(zip(["a", "b"] + kept, c))
        y = j[f"y_{st}"].to_numpy(float)
        follow = ratio ** FG.B[st]
        v2 = R.judged(j, st, {}, k, j.min_if, {"a": 0.0, "b": 0.0})
        full = R.judged(j, st, coef, k, j.min_if)
        jj = j.copy()
        w = np.maximum(jj[f"rate_{st}"] * jj.min_if, 1e-9)
        for t in ("opp",):
            tot = (jj[f"{t}_{st}"] * w).groupby([jj.g, jj.team_id]).transform("sum") / w.groupby([jj.g, jj.team_id]).transform("sum")
            jj[f"{t}_{st}"] = jj[f"{t}_{st}"] - tot            # only who on the team gains, never the team's level
        centred = R.judged(jj, st, coef, k, jj.min_if)
        form = R.judged(j, st, {}, k, j.min_if, {"a": coef["a"], "b": coef["b"]})
        err = {n: (y - v * follow) ** 2 for n, v in (("v2", v2), ("form", form), ("full", full), ("centred", centred))}
        mix = float(np.mean((y - j[f"C2_{st}"].to_numpy() * follow) ** 2))
        out["stats"][st] = {"miss_sq": dict({n: round(float(v.mean()), 4) for n, v in err.items()}, shared_followed=round(mix, 4)),
                            "full_minus_v2": F.clustered(err["full"] - err["v2"], j.g),
                            "centred_minus_v2": F.clustered(err["centred"] - err["v2"], j.g),
                            "centred_minus_full": F.clustered(err["centred"] - err["full"], j.g),
                            "v2_without_follow": round(float(np.mean((y - v2) ** 2)), 4)}
    safe_out(F.HERE / "FOLLOW_CHECK.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
