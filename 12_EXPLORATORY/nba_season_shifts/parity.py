"""W178.4 step 2: the server's frozen engine against the shared table's ``eng_margin`` on 100 games of 2025-26.

The two differ by construction: the server uses frozen coefficients and its own team ratings; ``season_table.csv.gz`` uses coefficients fitted
on the other seasons and the research fold's ratings. Over 1 point of mean absolute difference stops the step.

Usage (repo root): PYTHONPATH=src:scripts python3 12_EXPLORATORY/nba_season_shifts/parity.py <NBA_EVENTS/raw> <W177.1 cache>"""
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from prediction_market_bot.nba_engine import board_draws_nba as B, engine_v4 as V4, live as L, live_v3 as L3

HERE = Path(__file__).resolve().parent
JOINED = HERE.parent / "nba_joined_run"
N, SEED = 100, 20261224


def main(raw: str, cache: str) -> None:
    art = L3.load_frozen(L3.FROZEN)
    p, centers = V4.build_model(art, V4.load_frozen(L3.V4_FROZEN, art))
    tg = V4.game_stats(L.load_history(raw))
    tg = tg[tg["season_type"] == "regular-season"] if "season_type" in tg else tg
    lg, ids = V4.league_ref(tg, 2026), L.abbr_id_map(raw)
    honest = pickle.loads((Path(cache) / "honest.pkl").read_bytes())
    honest.index = honest.index.astype(str)
    table = pd.read_csv(JOINED / "season_table.csv.gz", dtype={"game_id": str})
    pick = table[table.season == 2026].sample(N, random_state=SEED).sort_values(["date", "game_id"])
    model, rows = B.MeansModel(p, centers, None), []
    for r in pick.itertuples():
        cut = pd.Timestamp(f"{r.date}T07:05:00Z")
        h, a = ids[r.home], ids[r.away]
        gm = L.game_means(L.team_rating(tg, h, 2026, cut), L.team_rating(tg, a, 2026, cut))
        x = V4.matchup_x(V4.profile_asof(tg, h, 2026, cut), V4.profile_asof(tg, a, 2026, cut), lg)
        out = {k: float(v) for k, v in honest.loc[r.game_id].items() if k in p.shift_margin or k in p.shift_total} if r.game_id in honest.index else {}
        m, t = B.team_means(model, B.MeansInput({**gm, **x, **out}, {}, "no_pam_artifact"))[:2]
        plain = B.team_means(model, B.MeansInput({**gm, **x}, {}, "no_pam_artifact"))[0]
        rows.append((m - r.eng_margin, t - r.eng_total, plain - r.eng_margin, len(out)))
    d = np.array(rows, float)
    for i, name in enumerate(("margin, with who-plays factors", "total, with who-plays factors", "margin, plain (no absences)")):
        print(f"{name}: mean {d[:, i].mean():+.3f}, mean |diff| {np.abs(d[:, i]).mean():.3f}, p90 |diff| {np.quantile(np.abs(d[:, i]), .9):.3f}, max {np.abs(d[:, i]).max():.3f}")
    print(f"games {len(d)}, with absence factors {int((d[:, 3] > 0).sum())}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
