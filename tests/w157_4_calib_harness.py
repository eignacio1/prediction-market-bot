"""W157.4: calibration_engine.run on a SYNTHETIC fixture (build_calib_fixture.py) at a fixed clock; prints sha256 of the whole result and peak RSS."""
import hashlib
import json
import resource
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.pregame_shadow import calibration_engine as ce  # noqa: E402

fx = Path(sys.argv[1])
res = ce.run(fx, now=datetime(2026, 12, 9, 13, 49, tzinfo=timezone.utc), persist=False)
blob = json.dumps(res, sort_keys=True, default=str)
rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print(json.dumps({"sha": hashlib.sha256(blob.encode()).hexdigest(), "cells": len(res["cells"]),
                  "status": sorted({c["status"] for c in res["cells"]}), "rss_mb": round(rss / (1e6 if sys.platform == "darwin" else 1e3), 1)}))
