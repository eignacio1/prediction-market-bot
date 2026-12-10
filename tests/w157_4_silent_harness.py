"""W157.4: run silent_arms.compute on a fixture tree at a fixed clock and print the result's sha256 + peak RSS (own process; ru_maxrss).
Applies when: measuring silent_arms before / after a read-path change. Doesn't: run in pytest (tests/test_w157_4_silent_arms_stream.py wraps it)."""
import hashlib
import json
import resource
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from prediction_market_bot.pregame_shadow import silent_arms as sa  # noqa: E402

fx = Path(sys.argv[1])
now = datetime(2026, 12, 9, 20, 0, tzinfo=timezone.utc)
res = sa.compute(fx, now=now)
blob = json.dumps(res, sort_keys=True, default=str)
rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
rss_mb = rss / 1e6 if sys.platform == "darwin" else rss / 1e3
print(json.dumps({"sha": hashlib.sha256(blob.encode()).hexdigest(), "rss_mb": round(rss_mb, 1),
                  "status": {a["key"]: a["status"] for a in res["arms"]}}))
