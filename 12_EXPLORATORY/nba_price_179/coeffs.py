"""W179.1 step 2: the server's coefficients from the recipe that was tested (season_table.py), one file per target season.

``coeffs_2027.json`` (live: fitted on 2022-23..2025-26) and ``coeffs_2026_fold.json`` (fitted without 2025-26: the parity test's coefficients).
Usage (repo root): PYTHONPATH=src:scripts python3 <this> <NBA_EVENTS root> <cache>"""
from __future__ import annotations

import hashlib
import json
import pickle
import sys
from dataclasses import asdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "nba_joined_run"))
import season_table as ST  # noqa: E402

R = ST.R


def main(root: str, cache: str) -> None:
    cache = Path(cache)
    F = pickle.loads((cache / "factors.pkl").read_bytes())[0]
    F = F[F.season >= 2023].dropna(subset=R.SV.COLS)
    tg = R.SA.load(Path(root) / "raw")
    tg = tg[tg["season_type"] == "regular-season"]
    gt, gtr, _ = R.fold(F, tg)
    fr4 = pickle.loads((cache / "v4frame.pkl").read_bytes())
    seen = gtr[gtr.season != 2026]
    jobs = {2027: (R.pd.concat([seen, gt]), fr4[fr4.season <= 2026]), 2026: (seen, fr4[fr4.season <= 2025])}
    for target, (tr, tr4) in jobs.items():
        full, c = R.SV.train_variant(tr, F, R.SV.VARIANTS["v3_all"])
        p4, c4 = R.VP.v4_params(tr4)
        p = R.V.V2Params(**{**full.__dict__, "shift_margin": {**full.shift_margin, **p4.shift_margin}, "shift_total": {**full.shift_total, **p4.shift_total}})
        art = dict(recipe="W179.1: nba_joined_run/season_table.py one season forward", target_season=target,
                   train_seasons=sorted(int(s) for s in tr.season.unique()), n_train_games=int(len(tr)), params=asdict(p),
                   centers={k: float(v) for k, v in {**c.mean, **c4.mean}.items()})
        art["sha256"] = hashlib.sha256(json.dumps(art, sort_keys=True, indent=1).encode()).hexdigest()
        name = "coeffs_2027.json" if target == 2027 else "coeffs_2026_fold.json"
        R_out = ST.safe_out(HERE / name)
        R_out.write_text(json.dumps(art, sort_keys=True, indent=1) + "\n")
        print(name, art["train_seasons"], art["n_train_games"], art["sha256"][:12], "hca %.3f tbias %.3f" % (p.hca, p.tbias))


if __name__ == "__main__":
    main(*sys.argv[1:3])
