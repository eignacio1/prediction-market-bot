"""W163.5: fit the NHL engine ONCE on seasons before 2026-27 and write models/nhl_engine_board_v1.json (+ .sha256).
Usage: python3 fit_frozen.py <store_root> [out_json]   (store_root = exp_output/NHL_EVENTS; needs seasons 2021-2025). Off the box; never run in production."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.nhl_engine import frozen as F  # noqa: E402

if __name__ == "__main__":
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else F.ARTIFACT
    b = F.fit_artifact(sys.argv[1], out)
    print(out, b["sha256"], b["training_window"], b["fit"]["k"], b["fit"]["p_home_ot"], b["fit"]["tie_odds"], b["period_shares"])
