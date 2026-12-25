"""W181.4: export the NFL combination trees, check the export equals the judged fit, and name the combinations.

python name.py <table_dir>   (writes compound_nfl.json and COMBOS.csv beside this file)
"""
from __future__ import annotations

import collections
import json
import pickle
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402  (writes stay inside 12_EXPLORATORY)

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from prediction_market_bot.decision_trees import compound  # noqa: E402


def export(models, facts, rounds):
    out = dict(base={}, trees={}, facts=facts)
    for stat, m in models.items():
        out["base"][stat] = float(m._baseline_prediction[0, 0])
        out["trees"][stat] = [[dict(leaf=float(n["value"])) if n["is_leaf"] else
                               dict(fact=facts[n["feature_idx"]], at=float(n["num_threshold"]), missing_left=bool(n["missing_go_to_left"]),
                                    left=int(n["left"]), right=int(n["right"])) for n in p[0].nodes] for p in m._predictors[:rounds]]
    return out


def paths(nodes, i=0, said=()):
    n = nodes[i]
    if "leaf" in n:
        yield said, n["leaf"]
        return
    yield from paths(nodes, n["left"], said + ((n["fact"], "<=", n["at"]),))
    yield from paths(nodes, n["right"], said + ((n["fact"], ">", n["at"]),))


def main():
    t, split, m1, m2, models = pickle.load(open(Path(sys.argv[1]) / "fitted.pkl", "rb"))["nfl"]
    picked = json.loads((HERE / "JUDGE.json").read_text())["nfl"]["picked"]
    facts, rounds = picked["facts"], picked["combo_trees"][2]
    model = export(models, facts, rounds)
    safe_out(HERE / "compound_nfl.json").write_text(json.dumps(model, separators=(",", ":")) + "\n")
    d = m2 - m1
    again = np.array([compound.correction(s, dict(zip(facts, v)))[0] for s, v in zip(t.stat, t[facts].to_numpy(float))])
    print("export differs from the judged correction by at most", float(np.abs(again - d).max()))
    assert np.abs(again - d).max() < 1e-9

    miss, rows = t.z - m1, []
    for stat in sorted(models):
        weight, cuts = collections.defaultdict(float), collections.defaultdict(list)
        for nodes in model["trees"][stat]:
            for said, value in paths(nodes):
                if len({f for f, _, _ in said}) < 2:
                    continue
                key = tuple(sorted((f, side) for f, side, _ in said))
                col = t[t.stat == stat]
                hit = np.all([(col[f] <= a) if side == "<=" else (col[f] > a) for f, side, a in said], axis=0)
                weight[key] += abs(value) * hit.sum()
                cuts[key].append({(f, side): a for f, side, a in said})
        for key in sorted(weight, key=weight.get, reverse=True)[:3]:
            said = [(f, side, float(np.median([c[(f, side)] for c in cuts[key]]))) for f, side in key]
            hit = (t.stat == stat).to_numpy(copy=True)
            for f, side, a in said:
                hit &= ((t[f] <= a) if side == "<=" else (t[f] > a)).to_numpy()
            J = hit & np.isin(t.season, split["judge"])
            shift = float(d[J].mean())
            row = dict(stat=stat, when=" and ".join(f"{f[2:]} {side} {a:.3g}" for f, side, a in said), player_games=int(J.sum()),
                       share_of_stat=round(float(J.sum() / ((t.stat == stat) & t.season.isin(split["judge"])).sum()), 3),
                       per_game_day=round(float(J.sum() / t.date[np.isin(t.season, split["judge"])].nunique()), 1),
                       said_shift_sd=round(shift, 3), said_cents=round(shift / 0.025, 1))
            for name, seasons in (("2022_23_fit", (2022, 2023)), ("2024", (2024,)), ("2025", (2025,)), ("2026", (2026,))):
                k = hit & np.isin(t.season, seasons)
                row["seen_" + name] = round(float(miss[k].mean()), 3) if k.sum() else None
            rows.append(row)
    table = pd.DataFrame(rows)
    table.to_csv(safe_out(HERE / "COMBOS.csv"), index=False)
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
