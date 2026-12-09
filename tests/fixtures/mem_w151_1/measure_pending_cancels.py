"""W153.1: peak RSS of the sweeper's read path on a fixture log, plus a digest of what it returns (equality gate).

    python tests/fixtures/mem_w151_1/measure_pending_cancels.py <log.jsonl> [--import-only] [--reference] [--heap]

Prints one JSON line: ru_maxrss MB after import / after pending_cancels, the pending order ids, and a sha of the whole returned dict.
macOS ru_maxrss is bytes, Linux KB; the box is Linux, so the absolute numbers are Mac-fixture numbers (box RSS NOT verified).
"""
from __future__ import annotations

import hashlib
import json
import os
import resource
import sys
import tracemalloc
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
os.environ["BOT_ENV"] = "paper"


def rss_mb() -> float:
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(r / (1e6 if sys.platform == "darwin" else 1e3), 1)


log = Path(sys.argv[1])
os.environ["DEMO_FILL_POLICY_LOG"] = str(log)
import demo_cancel_sweeper as sw  # noqa: E402  the real script: its imports are part of the resident floor
from prediction_market_bot.c5_execution import demo_fill_policy as pol  # noqa: E402

imp = rss_mb()
if "--import-only" in sys.argv:
    print(json.dumps({"import_mb": imp}))
    raise SystemExit
if "--reference" in sys.argv:
    sys.path.insert(0, str(Path(__file__).parent))
    from pending_cancels_reference import pending_cancels_reference  # noqa: E402
    fn = lambda: pending_cancels_reference(log)  # noqa: E731
else:
    fn = pol.pending_cancels
heap_peak = 0.0
if "--heap" in sys.argv:  # tracemalloc inflates RSS; use it in its own run, never for the RSS number
    tracemalloc.start()
got = fn()
if "--heap" in sys.argv:
    heap_peak = tracemalloc.get_traced_memory()[1] / 1e6
    tracemalloc.stop()
sha = hashlib.sha256(json.dumps(got, sort_keys=True).encode()).hexdigest()
print(json.dumps({"import_mb": imp, "peak_mb": rss_mb(), "heap_peak_mb": round(heap_peak, 1), "n_pending": len(got),
                  "pending": sorted(got), "sha": sha, "overdue_pending": sw.overdue_pending()}))
