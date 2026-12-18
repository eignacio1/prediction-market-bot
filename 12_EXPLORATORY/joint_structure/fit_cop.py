"""W161.4 item 3, NBA: calibrate the copula targets (joint.JointParams.cop) on TRAIN dates only. Iterates target <- target + (realised - draws) for the three pairs
(points x rebounds, points x assists, rebounds x assists) in the SAME jittered normal-score metric the atlas reports, so the discreteness attenuation is on both sides.
Run: PYTHONPATH=src python3 fit_cop.py <cache.pkl> <out.json> [n_train]"""
import json, pickle, sys, time
from dataclasses import replace
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import fit_nba as F
from prediction_market_bot.nba_engine import joint as J

KEYS = ("pts_x_reb", "pts_x_ast", "reb_x_ast")

if __name__ == "__main__":
    data = pickle.load(open(sys.argv[1], "rb"))
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 130
    pgs, _ = F.prep(data, n, "train", 1500)
    base = J.JointParams()
    r0, z0, br0 = F.evaluate(pgs, base)
    real = {k: r0[k]["real"] for k in KEYS}
    print("base", {k: (round(r0[k]["draws"], 3), round(real[k], 3)) for k in KEYS}, flush=True)
    tgt = np.array([max(real[k], 0.0) for k in KEYS]) + 0.05
    hist = []
    for it in range(8):
        p = replace(base, cop=tuple(float(x) for x in tgt))
        r, zv, br = F.evaluate(pgs, p)
        got = np.array([r[k]["draws"] for k in KEYS])
        err = np.array([real[k] for k in KEYS]) - got
        hist.append(dict(it=it, cop=tgt.tolist(), draws=got.tolist(), real=[real[k] for k in KEYS], dbrier=float(np.mean([abs(br[s] - br0[s]) for s in br]))))
        print(it, [round(x, 3) for x in tgt], "draws", [round(x, 3) for x in got], "err", [round(x, 3) for x in err], "max|dBrier|", round(max(abs(br[s] - br0[s]) for s in br), 5), flush=True)
        if np.abs(err).max() < 0.01:
            break
        tgt = np.clip(tgt + 0.9 * err, -0.95, 0.95)
    json.dump(dict(cop=tgt.tolist(), history=hist, n_train_games=len(pgs), base_draws={k: r0[k]["draws"] for k in KEYS}, real=real), open(safe_out(sys.argv[2]), "w"), indent=1)
