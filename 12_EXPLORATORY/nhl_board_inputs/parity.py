"""W163.5 parity: the box-style upcoming row (placeholder + game_features over the kept seasons) vs the one-shot frame, for FINISHED 2026-27 games.

(a) EXACT: one-shot frame over the SAME kept seasons [2025, 2026] with the same frozen xG models == row_for at as_of = tip - 1 min. Max abs diff must be ~0.
(b) HISTORY: the same game's lam from the full 2022-2026 frame (the fit's own pipeline) vs the box's two-season row: what the shorter history costs.
Usage: python3 parity.py <store_root> [n_games]"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.nhl_engine import frozen as F, inputs as I, model as M  # noqa: E402


def one_shot(root, seasons, fz, xg_oot=False):
    g, ev, bx = F.read_tables(root, seasons)
    g = F.finished(g)
    ev = ev[ev["game_id"].isin(g["game_id"])]
    sh = I.shots(ev)
    sx = I.xg_by_season(sh, min(seasons) + 1) if xg_oot else F.xg_apply(sh, fz.xg)
    g = g[g["season"].isin(sx["season"].unique())] if xg_oot else g
    sx = sx[sx["game_id"].isin(g["game_id"])]
    tg = I.team_game_table(g, sx, ev[ev["game_id"].isin(g["game_id"])])
    return g, I.game_features(tg, I.previous_starter_gsax(g, bx, sx))


def main(root, n=60):
    fz = F.load_frozen()
    g, fr = one_shot(root, [2025, 2026], fz)
    u = F.UpcomingRows(root, fz, [2025, 2026])
    done = g[(g["season"] == 2026) & (g["game_type"] == 2)].sort_values("start_time_utc")
    pick = done.iloc[:: max(1, len(done) // n)]
    cols = [c for c in fr.columns if c not in ("game_id", "start")]
    worst = 0.0
    rows = []
    for _, m in pick.iterrows():
        tip = pd.Timestamp(m["start_time_utc"]).to_pydatetime()
        row, _ = u.row_for(m, tip - pd.Timedelta(minutes=1), tip)
        ref = fr[fr["game_id"] == m["game_id"]]
        d = float(np.nanmax(np.abs(row[cols].to_numpy(float) - ref[cols].to_numpy(float))))
        worst = max(worst, d)
        rows.append((m["game_id"], tip, d))
    print(f"(a) exact: {len(rows)} finished 2026-27 games, max abs diff over {len(cols)} feature columns = {worst:.3e}")
    # (b) history
    g5, full = one_shot(root, [2021, 2022, 2023, 2024, 2025, 2026], fz, xg_oot=True)
    ids = [r[0] for r in rows]
    a = full[full["game_id"].isin(ids)].sort_values("game_id").reset_index(drop=True)
    b = fr[fr["game_id"].isin(ids)].sort_values("game_id").reset_index(drop=True)
    la, lb = M.Fitted.rates(fz.fit, a), M.Fitted.rates(fz.fit, b)
    dh, da = la[0] - lb[0], la[1] - lb[1]
    tot = (la[0] + la[1]) - (lb[0] + lb[1])
    print(f"(b) history: n={len(a)}  lam_h diff mean {dh.mean():+.4f} sd {dh.std():.4f} max|.| {np.abs(dh).max():.4f}; lam_a mean {da.mean():+.4f} "
          f"max|.| {np.abs(da).max():.4f}; total mean {tot.mean():+.4f} max|.| {np.abs(tot).max():.4f}  (lam level ~ {la[0].mean():.3f})")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 60)
