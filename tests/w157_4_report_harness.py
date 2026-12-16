"""W157.4: run scripts/demo_fill_forward_report.main on a SYNTHETIC fixture tree (build_report_fixture.py) with a fake client; print sha256 of
every file it writes and its peak RSS. Never point it at box output (COMMON_RULES_W157 rule 3). Not a test (pytest does not collect it)."""
import hashlib
import json
import os
import resource
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
FX = Path(sys.argv[1]).resolve()
os.chdir(FX)
import demo_fill_forward_report as rpt  # noqa: E402

NOW = datetime(2026, 12, 9, 11, 30, tzinfo=timezone.utc)


class _Dt(datetime):
    @classmethod
    def now(cls, tz=None):
        return NOW


class FakeClient:
    """Deterministic stand-in for the demo API: an order GET answers from a hash of its id; markets resolve from a hash of the ticker."""
    def has_signing_key(self):
        return True

    def _get(self, path, authenticated=False):
        h = int(hashlib.sha256(path.encode()).hexdigest()[:8], 16)
        if path.startswith("/portfolio/orders/"):
            filled = h % 3 == 0
            return True, {"order": {"status": "executed" if filled else "canceled", "fill_count": 1 if filled else 0, "side": "yes", "action": "buy",
                                    "yes_price": 40 + h % 20, "taker_fill_cost_dollars": 0.5 if filled else 0, "last_update_time": "2026-12-09T10:00:00Z"}}
        if path.startswith("/markets/"):
            return True, {"market": {"result": "yes" if h % 2 else "no", "status": "finalized"}}
        return False, None


rpt.datetime = _Dt
rpt.MARKOUT_DIR = FX / "markouts"
from prediction_market_bot.c5_execution import kalshi_client as kc, shadow_flat_stake as sfs  # noqa: E402
kc.KalshiMarketClient.from_env = classmethod(lambda cls: FakeClient())
sfs.demo_host_ok = lambda: True
from prediction_market_bot import t4_fill_status as tf  # noqa: E402
tf._load_dotenv_if_needed = lambda p: None
outp = FX / "exp_output" / "FORWARD_TEST" / "demo_fill_forward_report.json"
import contextlib, io  # noqa: E402
with contextlib.redirect_stdout(io.StringIO()):   # the summary line is synthetic here, but nothing of it is printed
    rc = rpt.main(["--log", str(FX / "logs" / "demo_fill_log.jsonl"), "--out", str(outp), "--env-file", str(FX / "demo_fill.env"), "--no-act"])
rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
files = {str(p.relative_to(FX)): hashlib.sha256(p.read_bytes()).hexdigest()
         for p in (outp, outp.with_name("demo_fill_forward_cache.json"))}
print(json.dumps({"rc": rc, "files": files, "rss_mb": round(rss / (1e6 if sys.platform == "darwin" else 1e3), 1)}))
