"""W179.1: the server's 2026-27 residual file again, priced with the season coefficients (``data/reference/nba_coeffs_2027.json``)
instead of the frozen ones, so form reads leftovers of the same engine it is added to. Everything else is W178.4's builder, unchanged.
Same arguments as ``nba_season_shifts/build_residuals.py``; the finals are inputs, nothing is fitted or judged."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "nba_season_shifts"))
sys.path.insert(0, str(HERE.parent))
import build_residuals as BR  # noqa: E402
from prediction_market_bot.nba_engine import engine_v2 as V, engine_v3 as V3, season_shifts as SS  # noqa: E402

params, centers, sha = SS.load_coeffs()
_load = BR.BS.NbaBoxSource._load


def season_load(self):
    c = _load(self)
    c["p"], c["centers"] = V.V2Params(**params), V3.Centers(centers)
    return c


BR.BS.NbaBoxSource._load = season_load
print("season coefficients", sha[:12])
BR.main(*sys.argv[1:6])
