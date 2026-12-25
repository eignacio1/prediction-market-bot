"""W180.4: paired per-game differences on 2026 and the games each 2027 comparison needs (DRAFT pre-registration).

usage: PYTHONPATH=src /usr/bin/python3 12_EXPLORATORY/mlb_180/power.py SIM_DIR SIM_179_DIR"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import judge as j  # noqa: E402
import score  # noqa: E402
from prediction_market_bot.quant.variance import games_needed  # noqa: E402


def main(sim: Path) -> None:
    tab = pd.read_csv(j.PRICE / "season_table_mlb.csv.gz")
    tab = tab[tab.game_date < "2026-11-01"].reset_index(drop=True)
    _, te, preds, _, _ = j.games(tab, sim, j.schedule())
    ym, yt = (te.home_runs - te.away_runs).to_numpy(float), (te.home_runs + te.away_runs).to_numpy(float)
    se = {n: (ym - m) ** 2 + (yt - t) ** 2 for n, (m, t) in preds.items()}
    rows = [(f"games: challenger - {n}", se["declared"] - se[n]) for n in ("engine_as_is", "level_shift", "no_park")]
    real = score.outcomes(pd.read_parquet(score.T / "pa.parquet"))
    f, o = (score.hitter_frame(j.load(sim, v, 2026), real) for v in ("full", "old"))
    for line in j.LINES:
        y = f["y_" + line].to_numpy()
        d = j.loss(f["p_" + line].to_numpy(), y) - j.loss(o["p_" + line].to_numpy(), y)
        rows.append((f"hitters {line}: challenger - engine", f.assign(d=d).groupby("game_pk").d.mean().to_numpy()))
    for name, d in rows:
        mean, sd = float(np.mean(d)), float(np.std(d, ddof=1))
        n = [games_needed(sd, 1, 0.0, abs(mean) * k) for k in (1.0, 0.5)]
        print(f"{name}: games {len(d)} mean {mean:+.5f} sd {sd:.5f} need_at_2026_effect {n[0]:.0f} need_at_half {n[1]:.0f}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
