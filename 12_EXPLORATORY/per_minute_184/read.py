"""W184.4: the one read of 2024-25 and 2025-26, then the distance to Kalshi. Writes RESULT.json and ceiling.csv.
PYTHONPATH=src python read.py <NBA_EVENTS raw> <rows180.pkl>"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import fit as F
from _fence import safe_out
import tonight as T
from prediction_market_bot.nba_engine import props_v2 as V
from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2

SV = F.SV
QUOTES = F.ROOT / "12_EXPLORATORY" / "nba_props_tree_182"


def judged(j: pd.DataFrame, s: str, coef: dict, k: int, minutes, form_only=None) -> np.ndarray:
    """(v2 rate x minutes x v2's opponent term + star increment) x the tries multiplier."""
    base = np.maximum(j[f"rate_{s}"] * minutes * np.exp(consts["b_b"][s] * j[f"xopp_{s}"]) + j[f"inc_{s}"], V.MU_FLOOR)
    c = form_only or coef
    f = 1 + c["a"] * j[f"d5_{s}_{k}"] + c["b"] * j[f"d10_{s}_{k}"]
    for n in ("opp", "vac"):
        f = f + c.get(n, 0.0) * j[f"{n}_{s}"]
    f = f + c.get("rest", 0.0) * j["b2b"] + c.get("level", 0.0)
    return (base * np.clip(f, SV.LO, SV.HI)).to_numpy()


def main(raw: Path, rows_path: Path) -> None:
    global consts
    consts = json.loads(Path(V2.PC.REFERENCE / "nba_props_v2_2025_26.json").read_text())
    fitted = json.loads((F.HERE / "FIT.json").read_text())
    tonight = json.loads((F.HERE / "TONIGHT.json").read_text())
    d = T.terms(F.walk(F.box(raw, (2024, 2025, 2026))), raw)
    d["g"] = d.game_id.astype(str).str.lstrip("0")
    rows = pd.read_pickle(rows_path)
    rows = rows[rows.season.isin((2025, 2026))].assign(g=lambda r: r.game.astype(str).str.lstrip("0"))
    extra = [c for c in d.columns if c[:2] in ("d5", "d1") or c[:4] in ("opp_", "vac_")] + ["b2b", "min"]
    j = rows.merge(d[["g", "person_id"] + extra].rename(columns={"min": "min_real"}), left_on=["g", "player"],
                   right_on=["g", "person_id"], how="left")
    assert len(j) == len(rows) and j.min_real.notna().all(), int(j.min_real.isna().sum())
    fit_all = F.walk(F.box(raw, (2021,) + F.FIT))
    out = {"rows": len(j), "games": int(j.g.nunique()), "stats": {}, "coef": {}}
    for s in SV.STATS:
        k = fitted["form"][s]["k"]
        coef = tonight[s]["final_coef"]
        out["coef"][s] = dict(coef, k=k)
        form = fitted["coef"][s]
        t = fit_all[fit_all[f"rate_{s}"].notna()]
        base = np.maximum((t[f"rate_{s}"] * t["min"]).to_numpy(), 0.05)
        level = float(F.solve(t[F.COL[s]].to_numpy(), base, np.ones((len(t), 1)))[0])
        y = j[f"y_{s}"].to_numpy(float)
        res = {}
        for mins_name, mins in (("expected_minutes", j.min_if), ("real_minutes", j.min_real)):
            m = {"v2": judged(j, s, {}, k, mins, {"a": 0.0, "b": 0.0}),
                 "v2_level": judged(j, s, {}, k, mins, {"a": 0.0, "b": 0.0, "level": level}),
                 "v2_form": judged(j, s, {}, k, mins, form),
                 "judged": judged(j, s, coef, k, mins)}
            if mins_name == "expected_minutes":
                m.update(shared=j[f"C2_{s}"].to_numpy(), season_mean=j[f"plain_{s}"].to_numpy())
            err = {a: (y - v) ** 2 for a, v in m.items()}
            res[mins_name] = {"miss_sq": {a: round(float(e.mean()), 4) for a, e in err.items()},
                              "form_minus_v2": F.clustered(err["v2_form"] - err["v2"], j.g),
                              "level_minus_v2": F.clustered(err["v2_level"] - err["v2"], j.g),
                              "judged_minus_form": F.clustered(err["judged"] - err["v2_form"], j.g),
                              "judged_minus_v2": F.clustered(err["judged"] - err["v2"], j.g)}
            if mins_name == "expected_minutes":
                res["BAR_judged_minus_shared"] = F.clustered(err["judged"] - err["shared"], j.g)
                res["v2_minus_shared"] = F.clustered(err["v2"] - err["shared"], j.g)
                res["by_season_judged_minus_shared"] = {int(x): F.clustered((err["judged"] - err["shared"])[j.season == x],
                                                                            j.g[j.season == x]) for x in (2025, 2026)}
                res["by_season_judged_minus_v2"] = {int(x): F.clustered((err["judged"] - err["v2"])[j.season == x],
                                                                        j.g[j.season == x]) for x in (2025, 2026)}
                check = float(np.abs(m["v2"] - j[f"v2_{s}"]).max())
                res["v2_rebuild_max_gap"] = round(check, 6)
        out["stats"][s] = res
        j[f"mult_{s}"] = judged(j, s, coef, k, j.min_if) / judged(j, s, {}, k, j.min_if, {"a": 0.0, "b": 0.0})

    import importlib.util
    spec = importlib.util.spec_from_file_location("b182", QUOTES / "build.py")
    b182 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b182)
    q = b182.read()
    q["g"] = q.game.astype(str).str.lstrip("0")
    q["player"] = q.player.astype("int64")
    q = q.merge(j[j.season == 2026][["g", "player"] + [f"mult_{s}" for s in SV.STATS]], on=["g", "player"], how="inner")
    q = q[q.mid240.notna() & q.mean_exp.notna() & q.over.notna()].copy()
    q["mult"] = [getattr(r, f"mult_{r.stat}") for r in q.itertuples()]
    q["new"] = [V.at_least(r.mean_exp * r.mult, r.nb_size, int(r.strike + 0.5)) for r in q.itertuples()]
    k = {}
    for name, part in (("all", q), ("tight_under_6c", q[q.spread240 < 0.06]), ("wide_6c_plus", q[q.spread240 >= 0.06])):
        o = part.over.astype(float).to_numpy()
        row = {"quotes": int(len(part)), "games": int(part.g.nunique())}
        for a in ("v2", "new"):
            row[a] = {"rms_to_mid240": round(float(np.sqrt(((part[a] - part.mid240) ** 2).mean())), 5),
                      "brier": round(float(((part[a] - o) ** 2).mean()), 5)}
        row["kalshi_brier_mid240"] = round(float(((part.mid240 - o) ** 2).mean()), 5)
        row["brier_new_minus_v2"] = F.clustered((((part.new - o) ** 2) - ((part.v2 - o) ** 2)).to_numpy() * 1000, part.g)
        row["sq_to_mid_new_minus_v2_x1000"] = F.clustered(
            (((part.new - part.mid240) ** 2) - ((part.v2 - part.mid240) ** 2)).to_numpy() * 1000, part.g)
        k[name] = row
    out["kalshi_2025_26"] = k
    safe_out(F.HERE / "RESULT.json").write_text(json.dumps(out, indent=1) + "\n")
    c = pd.DataFrame(fitted["ceiling_2023_24"]).drop(columns="rows").T
    c.to_csv(safe_out(F.HERE / "ceiling.csv"), index_label="stat")
    print(json.dumps(out))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
