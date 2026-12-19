"""W166.2 item 3: fit w166_2_nfl_a on TRAIN = 2025 REG, check on HELD-OUT = 2026 REG to date (weeks 1-15). One parameter at a time, each chosen to minimise |parlay lift error| of the pair it targets on train.
Run: PYTHONPATH=src python3 fit.py <cache> --out result_fit.json"""
import argparse, json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import atlas as AT  # noqa: E402
import atlas_lib as A  # noqa: E402

TARGET = {  # parameter -> (pair that selects it, grid)
    "s_team": ("QB_passyds_x_WR1_recyds", [0.0, 0.2, 0.3, 0.4, 0.5, 0.7]),
    "s_player": ("WR1_rec_x_WR1_recyds_(same_player)", [0.4, 0.6, 0.8, 1.0, 1.3]),
}
SCRIPT = {  # (stat, kind) -> pair that selects it
    ("RSHYDS", "g_margin"): ("RB1_rushyds_x_margin", [0.1, 0.2, 0.3]),
    ("RECYDS", "g_total"): ("WR1_recyds_x_team_total", [0.2, 0.3, 0.4, 0.5]),
    ("TD", "g_total"): ("RB1_anytime_td_x_team_total", [0.2, 0.3, 0.4, 0.5]),
}


def evaluate(layer, w, g, spec, n=2000, n_boot=300):
    tgs = list(AT.team_games(layer, w, g, n=n, seed=0, spec=spec))
    return A.summarize(list(AT.units_of(tgs)), n_boot), len(tgs)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cache"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    layer, w, g = AT.load(a.cache)
    gtr, gho = g[g.season == 2025], g[g.season == 2026]
    spec = dict(s_team=0.0, s_player=0.0, g_margin={}, g_total={})
    audit = {}
    def err(res, pair): return abs(res[pair]["parlay_lift_err_c"])
    for par, (pair, grid) in TARGET.items():
        rows = []
        for v in grid:
            sp = {**spec, par: v}
            res, _ = evaluate(layer, w, gtr, sp)
            rows.append((v, err(res, pair), res[pair]["rho_draws"], res[pair]["rho_real"])); print(par, rows[-1], flush=True)
        spec[par] = min(rows, key=lambda r: r[1])[0]; audit[par] = rows
    for (stat, kind), (pair, grid) in SCRIPT.items():
        rows = []
        for v in grid:
            sp = {**spec, "g_margin": dict(spec["g_margin"]), "g_total": dict(spec["g_total"])}
            sp[kind][stat] = v
            res, _ = evaluate(layer, w, gtr, sp)
            rows.append((v, err(res, pair), res[pair]["rho_draws"], res[pair]["rho_real"])); print(stat, kind, rows[-1], flush=True)
        best = min(rows, key=lambda r: r[1])[0]
        spec[kind][stat] = best; audit[f"{kind}:{stat}"] = rows
    # TD x total also moves WR1 TD (same stat key): RECYDS script g_total applies to WR1 yards; TD one is shared by both roles
    out = dict(spec=spec, audit=audit)
    for name, gg in (("train_2025", gtr), ("heldout_2026", gho)):
        for lab, sp in (("base", None), ("w166_2_nfl_a", spec)):
            res, ntg = evaluate(layer, w, gg, sp, n=4000, n_boot=1000)
            out[f"{name}__{lab}"] = dict(n_team_games=ntg, pairs=res)
    from _fence import safe_out
    safe_out(a.out).write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(spec))
    for name in ("train_2025", "heldout_2026"):
        for k, v in out[f"{name}__base"]["pairs"].items():
            b, c = v, out[f"{name}__w166_2_nfl_a"]["pairs"][k]
            print(f"{name:13s} {k:38s} real={b['rho_real']:+.3f} draws {b['rho_draws']:+.3f}->{c['rho_draws']:+.3f}  liftErr_c {b['parlay_lift_err_c']:+.2f} -> {c['parlay_lift_err_c']:+.2f} [{c['parlay_lift_err_lo90_c']:+.2f},{c['parlay_lift_err_hi90_c']:+.2f}]")
